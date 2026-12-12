"""H-04 runtime scenarios for the JVM (QP-PAR-U37) and Rust (QP-PAR-U39) guidance.

Each test checks a definite claim in references/stacks/java.md or rust.md against a
real runtime. TLS claims are probed with the real check_tls.sh and OpenSSL 3.5 on
127.0.0.1 with throwaway certificates; no external hosts. Claims that depend on a
vendor's release notes (for example JDK LTS backports of the JSSE hybrid group) are
not asserted. These scenarios are automated evidence for a subset of claims only; the
H-04 human review of the guidance is still required. Prepared with AI assistance.

Environment: QP_OPENSSL_35 (OpenSSL 3.5+), cargo for Rust; QP_JAVA_17, QP_JAVA_21 and QP_JAVA_25
(paths to `java`) for the JVM. A test whose runtime is not provided is Not run.
"""
import json
import os
import shutil
import socket
import subprocess
import tempfile
import time
import unittest

import _support as S
import test_m3_probe as m3

POSIX, OPENSSL_35 = m3.POSIX, m3.OPENSSL_35
probe, check_doc = m3.probe, m3.check_doc
CARGO = os.environ.get("QP_CARGO") or shutil.which("cargo")
JAVA_17 = os.environ.get("QP_JAVA_17")
JAVA_21 = os.environ.get("QP_JAVA_21")
JAVA_25 = os.environ.get("QP_JAVA_25")
H04 = os.path.join(S.HERE, "h04")
RUST_SRC = os.path.join(H04, "rust_tls")
JVM_SRC = os.path.join(H04, "jvm", "PqScenario.java")


@unittest.skipUnless(POSIX and OPENSSL_35 and CARGO, "needs Bash, QP_OPENSSL_35 and cargo (Rust scenario, U39)")
class RustRuntime(unittest.TestCase):
    """rust.md: X25519MLKEM768 needs rustls with the aws-lc-rs provider; ring has no ML-KEM; an
    explicit kx_groups list without the hybrid group removes it; aws-lc-rs has ML-KEM-768."""

    @classmethod
    def setUpClass(cls):
        m3.LoopbackIntegration.setUpClass.__func__(cls)
        target = os.environ.get("CARGO_TARGET_DIR") or os.path.join(cls.d, "target")
        env = dict(os.environ, CARGO_TARGET_DIR=target)
        subprocess.run([CARGO, "build", "--release", "--locked", "-q"], cwd=RUST_SRC, env=env, check=True)
        cls.bin = os.path.join(target, "release", "qp-rust-tls")
        lock = open(os.path.join(RUST_SRC, "Cargo.lock"), encoding="utf-8").read()
        cls.versions = {n: lock.split('name = "%s"\nversion = "' % n)[1].split('"')[0] for n in ("rustls", "aws-lc-rs")}
        print("\nH-04 Rust scenario: %s; %s" % (subprocess.run([CARGO, "--version"], stdout=subprocess.PIPE)
                                                .stdout.decode().strip(), json.dumps(cls.versions)))

    @classmethod
    def tearDownClass(cls):
        m3.LoopbackIntegration.tearDownClass.__func__(cls)
        for p in cls.procs:
            if p.stdout:
                p.stdout.close()

    def server(self, *args):
        p = subprocess.Popen([self.bin, "serve", "--cert", "leaf.pem", "--key", "leaf.key"] + list(args), cwd=self.d,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.procs.append(p)
        port = int(p.stdout.readline().decode().strip())
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        return port

    def run_probe(self, port):
        code, out, err = probe("localhost:%d" % port, "--ca-file", self.ca, "--format", "json",
                               env={"OPENSSL": OPENSSL_35}, fake=False, timeout=120)
        return code, check_doc(self, out)

    def test_aws_lc_rs_provider_offers_the_hybrid_group(self):
        code, doc = self.run_probe(self.server("--provider", "aws-lc-rs"))
        self.assertEqual(doc["offers"][1]["outcome"], "authenticated")
        self.assertEqual(doc["offers"][1]["negotiated_group"], "X25519MLKEM768")
        self.assertEqual(doc["offers"][2]["outcome"], "authenticated")  # classical clients still served
        print("\nrustls aws-lc-rs default offer negotiated: %s" % doc["offers"][0].get("negotiated_group"))

    def test_ring_provider_has_no_hybrid_group(self):
        code, doc = self.run_probe(self.server("--provider", "ring"))
        self.assertEqual(code, 1)
        self.assertNotEqual(doc["offers"][1]["outcome"], "authenticated")
        self.assertEqual(doc["offers"][2]["outcome"], "authenticated")

    def test_explicit_classical_kx_groups_remove_the_hybrid_group(self):
        code, doc = self.run_probe(self.server("--provider", "aws-lc-rs", "--classical-only"))
        self.assertEqual(code, 1)
        self.assertNotEqual(doc["offers"][1]["outcome"], "authenticated")
        self.assertEqual(doc["offers"][2]["outcome"], "authenticated")

    def test_aws_lc_rs_ml_kem_768_round_trip(self):
        out = json.loads(subprocess.run([self.bin, "kem"], stdout=subprocess.PIPE, check=True).stdout)
        self.assertEqual(out, {"algorithm": "ML-KEM-768", "ciphertext_bytes": 1088, "shared_secret_bytes": 32,
                               "secrets_match": True})


def jvm(java):
    p = subprocess.run([java, JVM_SRC], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    if p.returncode != 0:
        raise AssertionError(p.stderr.decode("utf-8", "replace"))
    return json.loads(p.stdout)


class JvmRuntime(unittest.TestCase):
    """java.md: the KEM API with ML-KEM and ML-DSA via KeyPairGenerator and Signature are in
    JDK 24+ (asserted on JDK 25). The JDK 21 claim is observed, not asserted (see below)."""

    @unittest.skipUnless(JAVA_25, "set QP_JAVA_25 to a JDK 25 java (JVM scenario, U37)")
    def test_jdk25_has_ml_kem_and_ml_dsa(self):
        out = jvm(JAVA_25)
        print("\nH-04 JVM scenario (JDK 25): %s" % json.dumps(out))
        self.assertGreaterEqual(out["feature"], 25)
        self.assertTrue(out["ml_kem"]["available"])
        self.assertEqual(out["ml_kem"]["ciphertext_bytes"], 1088)
        self.assertEqual(out["ml_kem"]["shared_secret_bytes"], 32)
        self.assertTrue(out["ml_kem"]["secrets_match"])
        self.assertTrue(out["ml_dsa"]["available"])
        self.assertTrue(out["ml_dsa"]["verified"])
        self.assertFalse(out["ml_dsa"]["tampered_verified"])
        self.assertTrue(out["ml_kem"]["provider"])
        self.assertTrue(out["ml_dsa"]["provider"])

    def observe_lts(self, java, feature):
        out = jvm(java)
        print("\nH-04 JVM scenario (JDK %d, %s): %s" % (feature, out.get("vendor"), json.dumps(out)))
        self.assertEqual(out["feature"], feature)
        if out["ml_kem"]["available"]:
            self.assertEqual((out["ml_kem"]["ciphertext_bytes"], out["ml_kem"]["shared_secret_bytes"]), (1088, 32))
            self.assertTrue(out["ml_kem"]["secrets_match"])
        if out["ml_dsa"]["available"]:
            self.assertTrue(out["ml_dsa"]["verified"])
            self.assertFalse(out["ml_dsa"]["tampered_verified"])
        return out

    @unittest.skipUnless(JAVA_21, "set QP_JAVA_21 to a JDK 21 java (JVM scenario, U37)")
    def test_jdk21_observation(self):
        """Availability on JDK 21 depends on vendor and update (decision D-JDK21): ML-KEM and
        ML-DSA arrived in October 2026 updates (Oracle JDK 21.0.13, OpenJDK 21u 21.0.13), and
        an Ubuntu build and Eclipse Temurin 21.0.13.1 were checked to have them. So this records
        what the given JDK 21 offers and checks that whatever it offers works; it asserts no
        availability for JDK 21 in general."""
        self.observe_lts(JAVA_21, 21)

    @unittest.skipUnless(JAVA_17, "set QP_JAVA_17 to a JDK 17 java (JVM scenario, U37)")
    def test_jdk17_observation(self):
        """As for JDK 21: Oracle JDK 17.0.21 release notes list JEP 496 and 497; other JDK 17
        builds are recorded as found, not assumed."""
        self.observe_lts(JAVA_17, 17)


JAVA_MD = os.path.join(S.REPO, "skills", "quantum-preflight", "references", "stacks", "java.md")


class JavaGuidanceClaims(unittest.TestCase):
    """Decision D-JDK21: the JDK 17 and 21 guidance is qualified by vendor and update, and does
    not imply JSSE hybrid TLS on those versions."""

    @classmethod
    def setUpClass(cls):
        with open(JAVA_MD, encoding="utf-8") as fh:
            cls.text = fh.read()
        cls.lines = cls.text.splitlines()

    def test_no_blanket_lts_claim(self):
        import re
        bad = re.compile(r"(JDK )?(17|21)\b[^.\n|]*\b(have|has|with) none of the built-in", re.I)
        self.assertEqual([l for l in self.lines if bad.search(l)], [])

    def test_lts_statements_name_vendor_and_update(self):
        for needle in ("Oracle JDK 21.0.13 and 17.0.21", "OpenJDK 21u 21.0.13", "depends on the vendor and the exact update",
                       "NoSuchAlgorithmException"):
            with self.subTest(needle=needle):
                self.assertIn(needle, self.text)

    def test_no_jsse_hybrid_claim_for_jdk_17_or_21(self):
        row = next(l for l in self.lines if l.startswith("| JSSE TLS 1.3 hybrid"))
        self.assertIn("Not listed in the release notes of the JDK 21.0.13 or 17.0.21 updates", row)
        self.assertIn("first half of 2027", row)
        self.assertIn("Do not assume JSSE hybrid TLS on JDK 17 or 21", self.text)
        for l in self.lines:
            if "X25519MLKEM768" in l and ("JDK 21" in l or "JDK 17" in l):
                with self.subTest(line=l[:80]):
                    self.assertRegex(l, r"Not listed|Do not assume|first half of 2027")

if __name__ == "__main__":
    unittest.main()
