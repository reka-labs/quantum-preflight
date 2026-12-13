"""OpenSSL 4 output compatibility for the TLS classifier (QP-PAR-U26 platform evidence).

The Windows MSYS2 evidence run (platform-evidence run 48970412474) used OpenSSL 4.1.1, which
reports a peer refusal as "...:tls alert handshake failure:...:SSL alert number 40", where
OpenSSL 3.x writes "ssl/tls alert handshake failure". The classifier recognised only the 3.x
prefix, so a real refusal became indeterminate (failing closed). The line below is copied
from that run's diagnostic step. The R07 rules (exit status and contradictions) still apply.
Prepared with AI assistance.
"""
import os
import shutil
import tempfile
import unittest

import _support as S  # noqa: F401
import test_m3_remediation as rem

POSIX = rem.POSIX
probe, check_doc, offers, HS = rem.probe, rem.check_doc, rem.offers, rem.HS

OPENSSL4_REFUSAL = ("100000000A000000:error:0A000410:SSL routines:ssl3_read_bytes:tls alert handshake failure:"
                    "ssl/record/rec_layer_s3.c:921:SSL alert number 40\n")
OPENSSL3_REFUSAL = ("80DB:error:0A000410:SSL routines:ssl3_read_bytes:ssl/tls alert handshake failure:"
                    "ssl/record/rec_layer_s3.c:918:SSL alert number 40\n")


@unittest.skipUnless(POSIX, "Bash probe")
class OpenSSL4Alerts(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="qp-ossl4-")
        self.addCleanup(shutil.rmtree, self.d, True)

    def classical(self, text, rc):
        path = os.path.join(self.d, "c.out")
        with open(path, "w") as fh:
            fh.write(text)
        code, out, _ = probe("h:443", "--format", "json", env={"FAKE_RAW_CLASSICAL": path, "FAKE_RC_CLASSICAL": str(rc)})
        return offers(check_doc(self, out))["classical_only"]

    def test_openssl4_refusal_is_recognised(self):
        o = self.classical("Connecting to 127.0.0.1\n" + OPENSSL4_REFUSAL, 1)
        self.assertEqual((o["outcome"], o["peer_response"]), ("negotiation_refused", "yes"))
        self.assertIn("tls alert handshake failure", o["reason"])

    def test_openssl3_refusal_unchanged(self):
        o = self.classical("Connecting to 127.0.0.1\n" + OPENSSL3_REFUSAL, 1)
        self.assertEqual(o["outcome"], "negotiation_refused")

    def test_r07_rules_still_apply_to_openssl4_output(self):
        o = self.classical(OPENSSL4_REFUSAL, 0)  # refusal reported with exit 0: contradiction
        self.assertEqual((o["outcome"], o["peer_response"]), ("indeterminate", "yes"))
        hs = HS.format(proto="TLSv1.3", verify="Verification: OK", group="Negotiated TLS1.3 group: X25519")
        o = self.classical(hs + OPENSSL4_REFUSAL, 1)  # handshake reported with a refusal: contradiction
        self.assertEqual(o["outcome"], "indeterminate")

    def test_alert_without_peer_number_is_not_a_refusal(self):
        o = self.classical("100000000A000000:error:0A000410:SSL routines::tls alert handshake failure\n", 1)
        self.assertEqual(o["outcome"], "indeterminate")


if __name__ == "__main__":
    unittest.main()
