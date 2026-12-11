"""Characterisation of the pinned upstream TLS probe (AT-PAR-U25-BASE, U26-BASE).

Runs the untouched upstream check_tls.sh against a test-only OpenSSL stand-in,
so no network is used. These tests record upstream behaviour, including the
defects the audit found (D1 hang, unauthenticated PASS, any ML-KEM group
accepted). They are characterisation, not endorsement: M3 replaces this
behaviour under DEV-02, so from M3 these tests run against the byte-identical
upstream snapshot only.

POSIX only: Windows has no evidence here (the justified replacement is the
M3 portable probe unit tests). Prepared with AI assistance.
"""
import os
import shutil
import subprocess
import unittest

import _support as S

FAKE = os.path.join(S.HERE, "baseline", "fake_openssl.sh")
BASH = shutil.which("bash")


@unittest.skipIf(os.name == "nt" or not BASH, "POSIX shell probe characterisation")
class UpstreamProbe(unittest.TestCase):
    def run_probe(self, mode, *args, timeout=20):
        env = dict(os.environ, OPENSSL=FAKE, FAKE_MODE=mode)
        p = subprocess.run([BASH, S.PROBE_SNAPSHOT] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env=env, timeout=timeout)
        return p.returncode, p.stdout.decode()

    def test_pass(self):
        code, out = self.run_probe("pass", "localhost:8443")
        self.assertEqual(code, 0)
        self.assertIn("RESULT: PASS", out)

    def test_unauthenticated_pass_is_characterised(self):
        # Upstream reads protocol text only: an untrusted or mismatched certificate still passes.
        for mode in ("untrusted", "hostname_mismatch"):
            self.assertEqual(self.run_probe(mode, "localhost:8443")[0], 0, mode)

    def test_any_mlkem_group_passes_is_characterised(self):
        self.assertEqual(self.run_probe("wrong_pq_group", "localhost:8443")[0], 0)

    def test_pq_refused(self):
        self.assertEqual(self.run_probe("pq_refused", "localhost:8443")[0], 1)

    def test_classical_refused_warns(self):
        code, out = self.run_probe("classical_refused", "localhost:8443")
        self.assertEqual(code, 1)
        self.assertIn("RESULT: WARN", out)

    def test_classical_tls12_temp_key(self):
        self.assertEqual(self.run_probe("classical_tls12", "localhost:8443")[0], 0)

    def test_unreachable(self):
        self.assertEqual(self.run_probe("unreachable", "localhost:8443")[0], 3)

    def test_usage_errors(self):
        self.assertEqual(self.run_probe("pass")[0], 2)
        self.assertEqual(self.run_probe("pass", "--help")[0], 2)
        self.assertEqual(self.run_probe("pass", "--bogus", "x")[0], 2)
        self.assertEqual(self.run_probe("pass", "http://x/")[0], 2)

    def test_servername_without_value_hangs_is_characterised(self):
        # Audit finding D1: the pinned probe loops forever. Bounded here; fixed in M3 (TS-09).
        with self.assertRaises(subprocess.TimeoutExpired):
            self.run_probe("pass", "localhost:8443", "--servername", timeout=3)


if __name__ == "__main__":
    unittest.main()
