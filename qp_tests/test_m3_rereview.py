"""Re-review of Phase 06 remediation, finding R07 (M3): classification precedence.

A non-zero s_client exit status means the handshake was not shown to have completed,
so no TLS version or group in the output may turn it into protocol_below_minimum or
authenticated. Order: execution error, timeout, local error, conflicting output, then
exit status, then version, verification, identity and group. Synthetic s_client
output goes through the whole probe via the test stand-in; each case asserts the
expected outcome, peer response and exit code. Prepared with AI assistance.
"""
import os
import shutil
import tempfile
import unittest

import _support as S  # noqa: F401
import test_m3_remediation as rem

POSIX = rem.POSIX
probe, check_doc, offers, HS = rem.probe, rem.check_doc, rem.offers, rem.HS

TLS12_HYBRID = HS.format(proto="TLSv1.2", verify="Verification: OK", group="Peer Temp Key: X25519, 253 bits")
TLS13_HYBRID = HS.format(proto="TLSv1.3", verify="Verification: OK", group="Negotiated TLS1.3 group: X25519MLKEM768")
REFUSAL = ("Connecting to 127.0.0.1\n80DB:error:0A000410:SSL routines:ssl3_read_bytes:ssl/tls alert handshake failure:"
           "ssl/record/rec_layer_s3.c:918:SSL alert number 40\n")
REFUSED_TCP = "Connecting to 127.0.0.1\n80EB:error:8000006F:system library:BIO_connect:Connection refused\nconnect:errno=111\n"


@unittest.skipUnless(POSIX, "Bash probe")
class R07Precedence(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="qp-r07rr-")
        self.addCleanup(shutil.rmtree, self.d, True)

    def hybrid(self, text, rc):
        path = os.path.join(self.d, "hybrid.out")
        with open(path, "w") as fh:
            fh.write(text)
        code, out, err = probe("h:443", "--format", "json", env={"FAKE_RAW_HYBRID": path, "FAKE_RC_HYBRID": str(rc)})
        doc = check_doc(self, out)
        return code, offers(doc)["hybrid_only"], doc

    # 1 and 2: handshake output with exit status 1
    def test_tls12_output_with_exit_1_is_indeterminate(self):
        code, o, _ = self.hybrid(TLS12_HYBRID, 1)
        self.assertEqual(o["outcome"], "indeterminate")
        self.assertEqual(o["peer_response"], "yes")
        self.assertIn("status 1", o.get("reason", ""))
        self.assertEqual(code, 1)

    def test_tls13_output_with_exit_1_is_indeterminate(self):
        code, o, _ = self.hybrid(TLS13_HYBRID, 1)
        self.assertEqual(o["outcome"], "indeterminate")
        self.assertEqual(o["peer_response"], "yes")
        self.assertEqual(code, 1)

    def test_below_minimum_versions_with_nonzero_exit_are_indeterminate(self):
        for proto in ("TLSv1", "TLSv1.1", "SSLv3"):
            for rc in (1, 2):
                with self.subTest(proto=proto, rc=rc):
                    text = HS.format(proto=proto, verify="Verification: OK", group="Peer Temp Key: ECDH, prime256v1, 256 bits")
                    _, o, _ = self.hybrid(text, rc)
                    self.assertEqual(o["outcome"], "indeterminate")

    # 3: the same output with exit status 0
    def test_exit_0_keeps_the_version_rules(self):
        code, o, _ = self.hybrid(TLS12_HYBRID, 0)
        self.assertEqual(o["outcome"], "protocol_below_minimum")
        self.assertEqual(o["peer_response"], "yes")
        code, o, _ = self.hybrid(TLS13_HYBRID, 0)
        self.assertEqual((code, o["outcome"]), (0, "authenticated"))

    # 4: process error without handshake output
    def test_error_without_handshake_output(self):
        code, o, doc = self.hybrid("40F7:error:0A000126:SSL routines::unexpected eof while reading\n", 1)
        self.assertEqual((o["outcome"], o["peer_response"]), ("indeterminate", "unknown"))
        code, o, doc = self.hybrid("", 1)
        self.assertEqual((o["outcome"], o["peer_response"]), ("indeterminate", "unknown"))
        self.assertNotIn(o["outcome"], ("negotiation_refused", "protocol_below_minimum", "authenticated"))

    def test_s_client_that_cannot_execute_is_a_local_error(self):
        for rc in (126, 127):
            with self.subTest(rc=rc):
                path = os.path.join(self.d, "x.out")
                with open(path, "w") as fh:
                    fh.write("cannot execute\n")
                code, out, err = probe("h:443", "--format", "json",
                                       env={"FAKE_RAW_HYBRID": path, "FAKE_RC_HYBRID": str(rc)})
                self.assertEqual(code, 2, err)

    # 5: timeout after partial handshake output
    def test_timeout_after_partial_output_is_never_refusal(self):
        partial = "Connecting to 127.0.0.1\nCONNECTION ESTABLISHED\nProtocol version: TLSv1.2\n"
        for rc in (124, 137):
            with self.subTest(rc=rc):
                code, o, _ = self.hybrid(partial, rc)
                self.assertEqual(o["outcome"], "indeterminate")
                self.assertIn("timed out", o.get("reason", ""))
                _, o, _ = self.hybrid(partial + REFUSAL, rc)
                self.assertEqual(o["outcome"], "indeterminate")

    # 6: output and process status contradict each other
    def test_refusal_alert_with_exit_0_is_indeterminate(self):
        code, o, _ = self.hybrid(REFUSAL, 0)
        self.assertEqual((o["outcome"], o["peer_response"]), ("indeterminate", "yes"))
        code, o, _ = self.hybrid(REFUSAL, 1)
        self.assertEqual(o["outcome"], "negotiation_refused")

    def test_transport_error_with_exit_0_is_indeterminate(self):
        code, o, _ = self.hybrid(REFUSED_TCP, 0)
        self.assertEqual(o["outcome"], "indeterminate")
        code, o, _ = self.hybrid(REFUSED_TCP, 1)
        self.assertEqual(o["outcome"], "transport_failure")

    def test_handshake_and_refusal_together_are_indeterminate(self):
        for rc in (0, 1):
            with self.subTest(rc=rc):
                _, o, _ = self.hybrid(TLS12_HYBRID + REFUSAL, rc)
                self.assertEqual(o["outcome"], "indeterminate")


if __name__ == "__main__":
    unittest.main()
