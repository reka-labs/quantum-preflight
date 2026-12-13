"""Regression tests for review findings R06 to R08 (PR #7 review 6294782830).

R06 uses real handshakes on 127.0.0.1 with throwaway certificates (needs QP_OPENSSL_35).
R07 feeds synthetic s_client output through the whole probe via the test stand-in.
R08 drives preflight, CA input and interrupts. No external hosts. Prepared with AI assistance.
"""
import json
import os
import shutil
import signal
import subprocess
import tempfile
import time
import unittest

import _support as S  # noqa: F401
import test_m3_probe as m3

POSIX = m3.POSIX
OPENSSL_35 = m3.OPENSSL_35
probe, check_doc = m3.probe, m3.check_doc
HS = ("Connecting to 127.0.0.1\nCONNECTION ESTABLISHED\nProtocol version: {proto}\nCiphersuite: TLS_AES_256_GCM_SHA384\n"
      "Peer certificate: CN=localhost\n{verify}\n{group}\nDONE\n")


def offers(doc):
    return {o["offer"]: o for o in doc["offers"]}


@unittest.skipUnless(POSIX and OPENSSL_35, "needs Bash and QP_OPENSSL_35 (OpenSSL 3.5+)")
class R06ReferenceIdentity(unittest.TestCase):
    """The explicitly requested identity is the one verified, also for IP targets."""

    setUpClass = classmethod(m3.LoopbackIntegration.setUpClass.__func__)
    tearDownClass = classmethod(m3.LoopbackIntegration.tearDownClass.__func__)
    server = m3.LoopbackIntegration.server
    real = m3.LoopbackIntegration.real

    def test_ip_target_with_mismatching_servername_never_passes(self):
        port = self.server()
        code, doc = self.real("127.0.0.1:%d" % port, "--servername", "other.test", "--ca-file", self.ca)
        self.assertEqual(code, 1)
        self.assertFalse(doc["aggregate"]["satisfied"])
        for name in ("default", "hybrid_only", "classical_only"):
            self.assertEqual(offers(doc)[name]["outcome"], "identity_failure", name)
        self.assertEqual(doc["target"].get("servername"), "other.test")

    def test_ip_target_with_matching_servername(self):
        port = self.server()
        code, doc = self.real("127.0.0.1:%d" % port, "--servername", "localhost", "--ca-file", self.ca)
        self.assertEqual(code, 0, doc["aggregate"])
        self.assertEqual(doc["target"].get("servername"), "localhost")

    def test_ip_san_without_override(self):
        port = self.server()
        code, doc = self.real("127.0.0.1:%d" % port, "--ca-file", self.ca)
        self.assertEqual(code, 0, doc["aggregate"])
        self.assertNotIn("servername", doc["target"])

    def test_name_target_with_ip_servername_verifies_ip(self):
        port = self.server()
        code, doc = self.real("localhost:%d" % port, "--servername", "127.0.0.2", "--ca-file", self.ca)
        self.assertEqual(code, 1)
        self.assertEqual(offers(doc)["hybrid_only"]["outcome"], "identity_failure")


@unittest.skipUnless(POSIX, "Bash probe")
class R07Classifier(unittest.TestCase):
    """The classifier fails closed on contradictory, incomplete or unattributable output."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="qp-r07-")
        self.addCleanup(shutil.rmtree, self.d, True)

    def run_hybrid(self, text, rc=0, extra=None):
        path = os.path.join(self.d, "hybrid.out")
        with open(path, "w") as fh:
            fh.write(text)
        env = {"FAKE_RAW_HYBRID": path, "FAKE_RC_HYBRID": str(rc)}
        env.update(extra or {})
        code, out, err = probe("h:443", "--format", "json", env=env)
        return code, out, err

    def hybrid(self, text, rc=0):
        code, out, _ = self.run_hybrid(text, rc)
        doc = check_doc(self, out)
        return code, offers(doc)["hybrid_only"], doc

    def ok(self, proto="TLSv1.3", verify="Verification: OK", group="Negotiated TLS1.3 group: X25519MLKEM768"):
        return HS.format(proto=proto, verify=verify, group=group)

    def test_control_is_authenticated(self):
        code, o, _ = self.hybrid(self.ok())
        self.assertEqual((code, o["outcome"]), (0, "authenticated"))

    def test_unsuccessful_exit_is_not_authenticated(self):
        code, o, _ = self.hybrid(self.ok(), rc=1)
        self.assertNotEqual(o["outcome"], "authenticated")
        self.assertEqual(code, 1)

    def test_conflicting_verification_is_not_authenticated(self):
        text = self.ok(verify="Verification: OK\nVerification error: hostname mismatch")
        code, o, _ = self.hybrid(text)
        self.assertNotEqual(o["outcome"], "authenticated")
        text = self.ok() + "verify error:num=62:hostname mismatch\n"
        code, o, _ = self.hybrid(text)
        self.assertNotEqual(o["outcome"], "authenticated")

    def test_group_aliases_are_exact(self):
        path = os.path.join(self.d, "c.out")
        with open(path, "w") as fh:
            fh.write(self.ok(group="Negotiated TLS1.3 group: not-P-256"))
        code, out, _ = probe("h:443", "--format", "json", env={"FAKE_RAW_CLASSICAL": path})
        c = offers(check_doc(self, out))["classical_only"]
        self.assertEqual(c["outcome"], "indeterminate")
        with open(path, "w") as fh:
            fh.write(self.ok(proto="TLSv1.2", group="Peer Temp Key: ECDH, prime256v1, 256 bits"))
        code, out, _ = probe("h:443", "--format", "json", env={"FAKE_RAW_CLASSICAL": path})
        c = offers(check_doc(self, out))["classical_only"]
        self.assertEqual((c["outcome"], c["negotiated_group"]), ("authenticated", "P-256"))

    def test_unrecognised_protocol_is_not_authenticated(self):
        code, o, _ = self.hybrid(self.ok(proto="TLSv9.9"))
        self.assertEqual(o["outcome"], "indeterminate")
        code, o, _ = self.hybrid(self.ok(proto="nonsense"))
        self.assertEqual(o["outcome"], "indeterminate")

    def test_missing_fields(self):
        code, o, _ = self.hybrid(self.ok(group=""))
        self.assertEqual(o["outcome"], "indeterminate")
        code, o, _ = self.hybrid(self.ok(verify=""))
        self.assertEqual(o["outcome"], "indeterminate")

    def test_unattributable_alert_is_not_refusal(self):
        text = ("Connecting to 127.0.0.1\n40C7:error:0A00045C:SSL routines:ssl3_read_bytes:tlsv13 alert certificate "
                "required:ssl/record/rec_layer_s3.c:918:SSL alert number 116\n")
        code, o, _ = self.hybrid(text, rc=1)
        self.assertNotEqual(o["outcome"], "negotiation_refused")
        self.assertEqual(o["outcome"], "indeterminate")

    def test_attributable_refusal_kept(self):
        text = ("Connecting to 127.0.0.1\n80DB:error:0A000410:SSL routines:ssl3_read_bytes:ssl/tls alert handshake "
                "failure:ssl/record/rec_layer_s3.c:918:SSL alert number 40\n")
        code, o, _ = self.hybrid(text, rc=1)
        self.assertEqual(o["outcome"], "negotiation_refused")

    def test_timeout_is_never_refusal(self):
        code, out, _ = probe("h:443", "--format", "json", "--policy", "strict",
                             env={"QP_PROBE_DEADLINE_SECONDS": "3", "FAKE_SLEEP_CLASSICAL": "8"}, timeout=60)
        c = offers(check_doc(self, out))["classical_only"]
        self.assertNotEqual(c["outcome"], "negotiation_refused")
        self.assertNotEqual(code, 0)

    def test_local_group_failure_mid_run_is_exit_2(self):
        code, out, err = self.run_hybrid("Error with command: \"-groups X25519MLKEM768\"\n"
                                         "40B7:error:0A0000BF:SSL routines::no suitable key share\n", rc=1)
        self.assertEqual(code, 2)
        doc = check_doc(self, out)
        self.assertEqual(doc["status"], "error")
        self.assertEqual(doc["aggregate"]["primary_reached"], "no")


@unittest.skipUnless(POSIX, "Bash probe")
class R08DeadlinesAndCA(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="qp-r08-")
        self.addCleanup(shutil.rmtree, self.d, True)
        self.ca = os.path.join(self.d, "ca.pem")
        with open(self.ca, "w") as fh:
            fh.write("-----BEGIN CERTIFICATE-----\nMIIB\n-----END CERTIFICATE-----\n")

    def test_slow_preflight_is_bounded_by_the_total_deadline(self):
        start = time.time()
        code, out, err = probe("h:443", "--format", "json", "--ca-file", self.ca,
                               env={"QP_PROBE_DEADLINE_SECONDS": "3", "FAKE_SLEEP_VERSION": "30"}, timeout=60)
        self.assertLess(time.time() - start, 3 + 6)
        self.assertEqual(code, 2)
        doc = check_doc(self, out)
        self.assertEqual(doc["trust"]["kind"], "ca_file")

    def test_slow_list_and_x509_bounded(self):
        for var in ("FAKE_SLEEP_LIST", "FAKE_SLEEP_X509"):
            start = time.time()
            code, out, err = probe("h:443", "--format", "json", "--ca-file", self.ca,
                                   env={"QP_PROBE_DEADLINE_SECONDS": "3", var: "30"}, timeout=60)
            self.assertLess(time.time() - start, 3 + 6, var)
            self.assertEqual(code, 2, var)

    def test_early_error_keeps_requested_ca_trust(self):
        code, out, err = probe("h:443", "--format", "json", "--ca-file", self.ca,
                               env={"FAKE_VERSION": "OpenSSL 3.0.13 30 Jan 2024"})
        doc = check_doc(self, out)
        self.assertEqual(code, 2)
        self.assertEqual(doc["trust"], {"kind": "ca_file", "digest": None})

    def test_large_ca_rejected_before_connection(self):
        big = os.path.join(self.d, "big.pem")
        with open(big, "w") as fh:
            fh.write("-----BEGIN CERTIFICATE-----\n" + ("A" * 76 + "\n") * 15000 + "-----END CERTIFICATE-----\n")
        log = os.path.join(self.d, "log")
        code, out, err = probe("h:443", "--format", "json", "--ca-file", big, env={"FAKE_LOG": log})
        self.assertEqual(code, 2)
        with open(log) as fh:
            self.assertNotIn("s_client", fh.read())

    def shim(self, action, when):
        """A test-only `head` placed first on PATH: on its first call for the CA path it runs
        the action before or after the real copy, to simulate a replacement race. The
        probe itself has no test hooks."""
        d = os.path.join(self.d, "shim")
        os.makedirs(d, exist_ok=True)
        real = shutil.which("head")
        with open(os.path.join(d, "head"), "w") as fh:
            fh.write("#!/bin/sh\n"
                     'for a in "$@"; do last="$a"; done\n'
                     'if [ "$last" = "$QP_SHIM_TARGET" ] && [ ! -e "$QP_SHIM_DONE" ]; then\n'
                     '  touch "$QP_SHIM_DONE"\n'
                     '  if [ "$QP_SHIM_WHEN" = before ]; then sh "$QP_SHIM_ACTION"; exec %s "$@"; fi\n'
                     '  %s "$@"; rc=$?; sh "$QP_SHIM_ACTION"; exit $rc\n'
                     "fi\n"
                     'exec %s "$@"\n' % (real, real, real))
        os.chmod(os.path.join(d, "head"), 0o755)
        act = os.path.join(self.d, "action.sh")
        with open(act, "w") as fh:
            fh.write(action)
        return {"PATH": d + os.pathsep + os.environ.get("PATH", ""), "QP_SHIM_ACTION": act, "QP_SHIM_WHEN": when,
                "QP_SHIM_DONE": os.path.join(self.d, "shim.done")}

    def test_ca_replaced_by_fifo_after_checks_does_not_hang(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("mkfifo")
        swap = os.path.join(self.d, "swap.pem")
        shutil.copy(self.ca, swap)
        env = self.shim('rm -f "%s" && mkfifo "%s"\n' % (swap, swap), "before")
        env.update({"QP_SHIM_TARGET": swap, "QP_PROBE_DEADLINE_SECONDS": "8", "FAKE_LOG": os.path.join(self.d, "log")})
        start = time.time()
        code, out, err = probe("h:443", "--format", "json", "--ca-file", swap, env=env, timeout=60)
        self.assertLess(time.time() - start, 8 + 6)
        self.assertEqual(code, 2, err)
        self.assertEqual(check_doc(self, out)["status"], "error")
        with open(env["FAKE_LOG"]) as fh:
            self.assertNotIn("s_client", fh.read())

    def test_ca_changed_during_copy_rejected(self):
        env = self.shim('printf "%%s\\n" "-----BEGIN CERTIFICATE-----" "MIICchanged" "-----END CERTIFICATE-----" > "%s"\n'
                        % self.ca, "after")
        env["QP_SHIM_TARGET"] = self.ca
        code, out, err = probe("h:443", "--format", "json", "--ca-file", self.ca, env=env)
        self.assertEqual(code, 2, err)
        self.assertIn("changed", err)

    def test_interrupt_during_preflight_cleans_up(self):
        e = {k: v for k, v in os.environ.items() if not k.startswith(("FAKE_", "QP_PROBE"))}
        pidfile = os.path.join(self.d, "pids")
        e.update({"OPENSSL": m3.FAKE, "FAKE_SLEEP_LIST": "30", "FAKE_PIDFILE": pidfile})
        p = subprocess.Popen([m3.BASH, S.PROBE, "h:443"], env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        deadline = time.time() + 10
        while time.time() < deadline and "list" not in _read(pidfile + ".pre"):
            time.sleep(0.1)
        self.assertIn("list", _read(pidfile + ".pre"), "preflight did not reach the group check")
        p.send_signal(signal.SIGTERM)
        try:
            p.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            p.communicate()
            self.fail("probe did not stop after SIGTERM during preflight")
        self.assertEqual(p.returncode, 143)
        time.sleep(0.5)
        pid = int([ln for ln in _read(pidfile + ".pre").splitlines() if ln.endswith(" list")][0].split()[0])
        try:
            os.kill(pid, 0)
            alive = True
        except OSError:
            alive = False
        self.assertFalse(alive, "preflight child left running")


def _read(path):
    try:
        with open(path) as fh:
            return fh.read()
    except OSError:
        return ""

if __name__ == "__main__":
    unittest.main()
