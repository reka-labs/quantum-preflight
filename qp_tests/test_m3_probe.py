"""M3 TLS probe tests: TS-04 (CA file), TS-07 (outcomes and exits), TS-08 (parser),
TS-09 (arguments, deadlines, cleanup), TS-10 (privacy), TS-11 (probe JSON), and the
full truth table against the reference oracle.

Unit and fixture tests use a test-only OpenSSL stand-in, so no network is used.
AT-TLS-INT (loopback against a real OpenSSL 3.5+) runs only when QP_OPENSSL_35 names
such a binary; the CI job `tls-integration` sets it. POSIX only: the probe is a Bash
script. Prepared with AI assistance.
"""
import concurrent.futures
import csv
import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest

import _support as S
import contract_check as cc

FAKE = os.path.join(S.HERE, "m3", "fake_openssl.sh")
# QP_TEST_BASH selects the interpreter; CI sets /bin/bash on macOS to test Bash 3.2.
BASH = os.environ.get("QP_TEST_BASH") or shutil.which("bash")
POSIX = os.name != "nt" and BASH
MSYS = sys.platform in ("cygwin", "msys")  # MSYS2 on Windows: POSIX emulation with Windows file semantics
SCHEMAS = os.path.join(S.REPO, "docs", "spec", "schemas")
CSV = os.path.join(S.REPO, "docs", "spec", "appendix", "B5-tls-truth-table.csv")
ENV_KEYS = {"default": "FAKE_DEFAULT", "hybrid_only": "FAKE_HYBRID", "classical_only": "FAKE_CLASSICAL"}


def probe(*args, env=None, timeout=60, fake=True):
    e = {k: v for k, v in os.environ.items() if not k.startswith(("FAKE_", "QP_PROBE"))}
    if fake:
        e["OPENSSL"] = FAKE
    e.update(env or {})
    p = subprocess.run([BASH, S.PROBE] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       env=e, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def check_doc(test, out):
    doc = json.loads(out)
    test.assertEqual(cc.check(doc)[1], [])
    try:
        test.assertEqual(cc.schema_errors(SCHEMAS, doc, "tls-probe"), [])
    except ImportError:
        pass
    return doc


@unittest.skipUnless(POSIX, "Bash probe")
class TruthTable(unittest.TestCase):
    """Every truth-table row the probe can produce (no deadline row) for both policies."""

    def test_probe_matches_oracle_for_every_reachable_partition(self):
        with open(CSV, encoding="utf-8") as fh:
            rows = [r for r in csv.DictReader(fh) if "not_run_deadline" not in
                    (r["default"], r["hybrid_only"], r["classical_only"])]
        self.assertEqual(len(rows), 10 * 8 * 9)

        def one(args):
            row, policy = args
            env = {ENV_KEYS[o]: row[o] for o in ENV_KEYS}
            code, out, err = probe("localhost:8443", "--format", "json", "--policy", policy, env=env)
            doc = json.loads(out)
            keys = " ".join(r.split(":", 1)[0] for r in doc["aggregate"]["reasons"])
            sem = cc.check(doc)[1]
            want = (int(row[policy + "_exit"]), row[policy + "_reasons"])
            return (row["default"], row["hybrid_only"], row["classical_only"], policy), (code, keys), want, sem

        jobs = [(r, p) for r in rows for p in ("transitional", "strict")]
        bad = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            for key, got, want, sem in ex.map(one, jobs):
                if got != want or sem:
                    bad.append((key, got, want, sem[:2]))
        self.assertEqual(bad[:10], [], "%d mismatches" % len(bad))


@unittest.skipUnless(POSIX, "Bash probe")
class Outcomes(unittest.TestCase):
    def test_unexpected_hybrid_group_is_not_authenticated(self):
        code, out, _ = probe("h:443", "--format", "json", env={"FAKE_HYBRID": "indeterminate_peer_yes"})
        doc = check_doc(self, out)
        h = doc["offers"][1]
        self.assertEqual((h["outcome"], h["peer_response"]), ("indeterminate", "yes"))
        self.assertIn("unexpected group", h["reason"])
        self.assertEqual(code, 1)

    def test_tls12_classical_counts(self):
        code, out, _ = probe("h:443", "--format", "json", env={"FAKE_CLASSICAL": "authenticated_classical_1.2"})
        doc = check_doc(self, out)
        self.assertEqual(doc["offers"][2]["negotiated_group"], "P-256")
        self.assertEqual(code, 0)

    def test_hybrid_below_tls13(self):
        code, out, _ = probe("h:443", "--format", "json", env={"FAKE_HYBRID": "protocol_below_minimum"})
        self.assertEqual(json.loads(out)["offers"][1]["outcome"], "protocol_below_minimum")
        self.assertEqual(code, 1)

    def test_optional_offer_never_aggregated(self):
        for p384 in ("authenticated_p384", "negotiation_refused", "transport_failure"):
            code, out, _ = probe("h:443", "--also-p384", "--format", "json", env={"FAKE_P384": p384})
            self.assertEqual(code, 0, p384)
            check_doc(self, out)

    def test_optional_offer_unsupported_locally_is_recorded(self):
        kems = "  X25519MLKEM768 @ default"
        code, out, _ = probe("h:443", "--also-p384", "--format", "json", env={"FAKE_KEMS": kems})
        doc = check_doc(self, out)
        self.assertEqual(doc["offers"][3]["outcome"], "unsupported_local")
        self.assertEqual(code, 0)

    def test_timeout_never_counts_as_refusal(self):
        code, out, _ = probe("h:443", "--policy", "strict", "--format", "json",
                             env={"FAKE_CLASSICAL": "transport_failure"})
        doc = check_doc(self, out)
        self.assertEqual(code, 1)
        self.assertTrue(any(r.startswith("classical:") for r in doc["aggregate"]["reasons"]))

    def test_text_report_states_limits(self):
        code, out, _ = probe("h:443")
        self.assertIn("RESULT: PASS (transitional)", out)
        self.assertIn("only to the offers tested", out)
        code, out, _ = probe("h:443", env={k: "transport_failure" for k in ENV_KEYS.values()})
        self.assertEqual(code, 3)
        self.assertIn("does not prove the server is down", out)


@unittest.skipUnless(POSIX, "Bash probe")
class Arguments(unittest.TestCase):
    def test_usage_errors_exit_2_before_any_openssl_call(self):
        log = tempfile.mktemp(prefix="qp-fake-log-")
        self.addCleanup(lambda: os.path.exists(log) and os.remove(log))
        cases = ([], ["--help"], ["h:443", "--servername"], ["h:443", "--servername", "--also-p384"], ["h:443", "--bogus"],
                 ["h:0"], ["h:70000"], ["h:x"], ["http://h/"], ["a:1", "b:2"], ["h:443", "--policy", "lax"],
                 ["h:443", "--format", "xml"], ["h:443", "--ca-file"])
        for args in cases:
            t = time.time()
            code, out, err = probe(*args, env={"FAKE_LOG": log}, timeout=10)
            self.assertEqual(code, 2, args)
            self.assertEqual(out, "", args)  # usage errors write no JSON or report
            self.assertLess(time.time() - t, 5, args)
        self.assertFalse(os.path.exists(log), "OpenSSL was invoked on a usage error")

    def test_explicit_openssl_is_never_replaced(self):
        # An unsuitable OPENSSL must fail preflight, not fall back to another binary on the machine.
        log = tempfile.mktemp(prefix="qp-fake-log-")
        self.addCleanup(lambda: os.path.exists(log) and os.remove(log))
        code, out, _ = probe("h:443", "--format", "json", env={"FAKE_VERSION": "OpenSSL 3.0.13", "FAKE_LOG": log})
        self.assertEqual(code, 2)
        with open(log) as fh:
            self.assertFalse([l for l in fh if l.startswith("s_client")])

    def test_old_or_missing_openssl_is_a_preflight_error(self):
        code, out, err = probe("h:443", "--format", "json", env={"FAKE_VERSION": "OpenSSL 3.0.13 30 Jan 2024"})
        self.assertEqual(code, 2)
        doc = check_doc(self, out)
        self.assertEqual(doc["status"], "error")
        code, out, err = probe("h:443", "--format", "json", env={"FAKE_VERSION": "LibreSSL 3.3.6"}, timeout=10)
        self.assertEqual(code, 2)
        self.assertEqual(check_doc(self, out)["status"], "error")
        code, out, err = probe("h:443", "--format", "json", env={"PATH": "/nonexistent"}, timeout=10)
        self.assertEqual(code, 2)
        self.assertEqual(check_doc(self, out)["status"], "error")

    def test_required_group_unsupported_locally(self):
        code, out, _ = probe("h:443", "--format", "json", env={"FAKE_KEMS": "  ML-KEM-768 @ default"})
        self.assertEqual(code, 2)
        doc = check_doc(self, out)
        self.assertEqual(doc["offers"][1]["outcome"], "unsupported_local")

    @unittest.skipIf(MSYS, "MSYS2: a PATH of linked tools cannot reproduce the POSIX layout (the probe stops earlier, at its private temporary directory, still with exit 2)")
    def test_no_time_limit_mechanism_exit_2(self):
        bindir = tempfile.mkdtemp(prefix="qp-bin-")
        self.addCleanup(shutil.rmtree, bindir, True)
        for tool in ("sed", "grep", "od", "tr", "date", "head", "wc", "sort", "cut", "mktemp", "chmod", "rm", "cat",
                     "dirname", "basename", "env"):
            src = shutil.which(tool)
            if src:
                os.symlink(src, os.path.join(bindir, tool))
        code, out, err = probe("h:443", "--format", "json", env={"PATH": bindir})
        self.assertEqual(code, 2)
        self.assertIn("time-limit", err)
        self.assertEqual(json.loads(out)["status"], "error")


@unittest.skipUnless(POSIX, "Bash probe")
class Deadlines(unittest.TestCase):
    def test_total_deadline_gives_not_run_never_refusal(self):
        t = time.time()
        code, out, _ = probe("h:443", "--format", "json",
                             env={"QP_PROBE_DEADLINE_SECONDS": "2", "FAKE_SLEEP_DEFAULT": "6"})
        elapsed = time.time() - t
        doc = check_doc(self, out)
        outcomes = [o["outcome"] for o in doc["offers"][:3]]
        self.assertEqual(outcomes[0], "transport_failure")
        self.assertEqual(outcomes[1:], ["not_run", "not_run"])
        self.assertIn("deadline", doc["offers"][1]["reason"])
        self.assertEqual(code, 3)
        self.assertLess(elapsed, 8)

    def test_deadline_cannot_be_raised(self):
        code, _, _ = probe("h:443", env={"QP_PROBE_DEADLINE_SECONDS": "500"})
        self.assertEqual(code, 0)

    def test_interrupt_cleans_up_children(self):
        pidfile = tempfile.mktemp(prefix="qp-pids-")
        self.addCleanup(lambda: os.path.exists(pidfile) and os.remove(pidfile))
        e = {k: v for k, v in os.environ.items() if not k.startswith("FAKE_")}
        e.update({"OPENSSL": FAKE, "FAKE_SLEEP_DEFAULT": "30", "FAKE_PIDFILE": pidfile})
        p = subprocess.Popen([BASH, S.PROBE, "h:443"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=e)
        for _ in range(50):
            if os.path.exists(pidfile):
                break
            time.sleep(0.1)
        time.sleep(0.3)
        p.send_signal(signal.SIGTERM)
        p.wait(timeout=10)
        time.sleep(1)
        with open(pidfile) as fh:
            pids = [int(x) for x in fh.read().split()]
        for pid in pids:
            with self.assertRaises(ProcessLookupError, msg="child %d still running" % pid):
                os.kill(pid, 0)


@unittest.skipUnless(POSIX, "Bash probe")
class CAFile(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="qp-ca-")
        self.addCleanup(shutil.rmtree, self.d, True)
        self.ca = os.path.join(self.d, "ca.pem")
        with open(self.ca, "w") as fh:
            fh.write("-----BEGIN CERTIFICATE-----\nMIIBsynthetic\n-----END CERTIFICATE-----\n")

    def test_digest_matches_bytes_given_to_openssl_and_path_never_printed(self):
        log = os.path.join(self.d, "log")
        code, out, err = probe("h:443", "--ca-file", self.ca, "--format", "json", env={"FAKE_LOG": log})
        doc = check_doc(self, out)
        with open(self.ca, "rb") as fh:
            want = hashlib.sha256(fh.read()).hexdigest()
        self.assertEqual(doc["trust"], {"kind": "ca_file", "digest": "sha256:" + want})
        with open(log) as fh:
            seen = [l.split()[1] for l in fh if l.startswith("CAFILE-SHA256")]
        self.assertEqual(set(seen), {want})
        self.assertEqual(len(seen), 3)
        for text in (out, err, probe("h:443", "--ca-file", self.ca, env={"FAKE_LOG": log})[1]):
            self.assertNotIn(self.d, text)

    @unittest.skipIf(MSYS, "MSYS2: directory symlinks are emulated, so a POSIX ancestor link cannot be created")
    def test_ancestor_link_to_external_file_accepted(self):
        alias = os.path.join(self.d, "alias")
        os.symlink(self.d, alias)
        code, out, _ = probe("h:443", "--ca-file", os.path.join(alias, "ca.pem"), "--format", "json")
        self.assertEqual(code, 0)

    def test_invalid_inputs_exit_2_with_honest_error_document(self):
        empty = os.path.join(self.d, "empty.pem")
        open(empty, "w").close()
        notcert = os.path.join(self.d, "notcert.pem")
        with open(notcert, "w") as fh:
            fh.write("hello\n")
        fifo = os.path.join(self.d, "fifo")
        os.mkfifo(fifo)
        log = os.path.join(self.d, "log")
        for path in (os.path.join(self.d, "missing.pem"), empty, notcert, self.d, fifo):
            t = time.time()
            code, out, err = probe("h:443", "--ca-file", path, "--format", "json", env={"FAKE_LOG": log}, timeout=10)
            self.assertEqual(code, 2, path)
            self.assertLess(time.time() - t, 5, path)
            doc = check_doc(self, out)
            self.assertEqual(doc["trust"]["kind"], "ca_file")
            self.assertEqual(doc["status"], "error")
            self.assertNotIn(self.d, out + err)
        with open(log) as fh:
            self.assertFalse([l for l in fh if l.startswith("s_client")], "connected despite invalid CA input")


# ------------------------------------------------------------------ AT-TLS-INT
OPENSSL_35 = os.environ.get("QP_OPENSSL_35")


@unittest.skipUnless(POSIX and OPENSSL_35, "set QP_OPENSSL_35 to an OpenSSL 3.5+ binary for loopback integration")
class LoopbackIntegration(unittest.TestCase):
    """Real handshakes on 127.0.0.1 with throwaway certificates. No external hosts."""

    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="qp-tls-")
        cls.procs = []
        o = OPENSSL_35

        def run(*a):
            subprocess.run([o] + list(a), check=True, cwd=cls.d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        run("req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-keyout", "ca.key",
            "-out", "ca.pem", "-days", "2", "-subj", "/CN=QP Test CA", "-addext", "basicConstraints=critical,CA:TRUE",
            "-addext", "keyUsage=critical,keyCertSign")
        run("req", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-keyout", "leaf.key",
            "-out", "leaf.csr", "-subj", "/CN=localhost")
        with open(os.path.join(cls.d, "ext.cnf"), "w") as fh:
            fh.write("subjectAltName=DNS:localhost,IP:127.0.0.1\nbasicConstraints=CA:FALSE\nextendedKeyUsage=serverAuth\n")
        run("x509", "-req", "-in", "leaf.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-CAcreateserial", "-out", "leaf.pem",
            "-days", "2", "-extfile", "ext.cnf")
        version = subprocess.run([o, "version"], stdout=subprocess.PIPE).stdout.decode().strip()
        kems = subprocess.run([o, "list", "-kem-algorithms"], stdout=subprocess.PIPE).stdout.decode()
        cls.environment = {"openssl": version, "hybrid_groups": [g for g in ("X25519MLKEM768", "SecP256r1MLKEM768",
                                                                             "SecP384r1MLKEM1024") if g in kems]}
        print("\nAT-TLS-INT environment: %s" % json.dumps(cls.environment))
        cls.ca = os.path.join(cls.d, "ca.pem")

    @classmethod
    def tearDownClass(cls):
        for p in cls.procs:
            p.kill()
            p.wait()
        shutil.rmtree(cls.d, True)

    def server(self, *args):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        p = subprocess.Popen([OPENSSL_35, "s_server", "-accept", "127.0.0.1:%d" % port, "-cert", "leaf.pem",
                              "-key", "leaf.key", "-www", "-quiet"] + list(args), cwd=self.d,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.procs.append(p)
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        return port

    def real(self, *args, env=None):
        e = {"OPENSSL": OPENSSL_35}
        e.update(env or {})
        code, out, err = probe(*args, "--format", "json", env=e, fake=False, timeout=120)
        return code, check_doc(self, out)

    def outcomes(self, doc):
        return [o["outcome"] for o in doc["offers"]]

    def test_trusted_hybrid_and_classical(self):
        port = self.server("-groups", "X25519MLKEM768:X25519:P-256")
        code, doc = self.real("localhost:%d" % port, "--ca-file", self.ca)
        self.assertEqual(code, 0)
        self.assertEqual(self.outcomes(doc)[:3], ["authenticated"] * 3)
        self.assertEqual(doc["offers"][1]["negotiated_group"], "X25519MLKEM768")
        code, doc = self.real("localhost:%d" % port, "--ca-file", self.ca, "--policy", "strict")
        self.assertEqual(code, 1)

    def test_untrusted_with_system_trust(self):
        port = self.server("-groups", "X25519MLKEM768:X25519")
        code, doc = self.real("localhost:%d" % port)
        self.assertEqual(code, 1)
        self.assertEqual(set(self.outcomes(doc)[:3]), {"trust_failure"})

    def test_wrong_identity(self):
        port = self.server("-groups", "X25519MLKEM768:X25519")
        code, doc = self.real("localhost:%d" % port, "--ca-file", self.ca, "--servername", "other.test")
        self.assertEqual(code, 1)
        self.assertEqual(set(self.outcomes(doc)[:3]), {"identity_failure"})

    def test_ip_san(self):
        port = self.server("-groups", "X25519MLKEM768:X25519")
        code, doc = self.real("127.0.0.1:%d" % port, "--ca-file", self.ca)
        self.assertEqual(code, 0)

    def test_tls12_only_server(self):
        port = self.server("-groups", "X25519:P-256", "-no_tls1_3")
        code, doc = self.real("localhost:%d" % port, "--ca-file", self.ca)
        self.assertEqual(code, 1)
        self.assertEqual(doc["offers"][2]["outcome"], "authenticated")
        self.assertEqual(doc["offers"][2]["tls_version"], "TLSv1.2")
        self.assertIn(doc["offers"][1]["outcome"], ("negotiation_refused", "protocol_below_minimum"))

    def test_classical_only_server(self):
        port = self.server("-groups", "X25519:P-256")
        code, doc = self.real("localhost:%d" % port, "--ca-file", self.ca)
        self.assertEqual(code, 1)
        self.assertEqual(doc["offers"][1]["outcome"], "negotiation_refused")

    def test_hybrid_only_server_satisfies_strict(self):
        port = self.server("-groups", "X25519MLKEM768")
        code, doc = self.real("localhost:%d" % port, "--ca-file", self.ca, "--policy", "strict")
        self.assertEqual(self.outcomes(doc)[:3], ["authenticated", "authenticated", "negotiation_refused"])
        self.assertEqual(code, 0)

    def test_p384_hybrid_optional(self):
        port = self.server("-groups", "SecP384r1MLKEM1024:X25519MLKEM768:X25519")
        code, doc = self.real("localhost:%d" % port, "--ca-file", self.ca, "--also-p384")
        self.assertEqual(code, 0)
        self.assertEqual(doc["offers"][3]["outcome"], "authenticated")

    def test_unreachable_port(self):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        code, doc = self.real("localhost:%d" % port, "--ca-file", self.ca)
        self.assertEqual(code, 3)
        self.assertEqual(set(self.outcomes(doc)[:3]), {"transport_failure"})

    def test_silent_server_times_out_without_refusal(self):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        s.listen(16)
        port = s.getsockname()[1]
        conns = []
        stop = threading.Event()

        def accept():
            s.settimeout(0.2)
            while not stop.is_set():
                try:
                    conns.append(s.accept()[0])
                except OSError:
                    pass
        th = threading.Thread(target=accept, daemon=True)
        th.start()
        try:
            t = time.time()
            code, doc = self.real("localhost:%d" % port, "--ca-file", self.ca, env={"QP_PROBE_DEADLINE_SECONDS": "6"})
            self.assertLess(time.time() - t, 12)
        finally:
            stop.set()
            th.join()
            for c in conns:
                c.close()
            s.close()
        self.assertEqual(code, 3)
        self.assertNotIn("negotiation_refused", self.outcomes(doc))


if __name__ == "__main__":
    unittest.main()
