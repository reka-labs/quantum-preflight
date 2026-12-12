"""M4 guidance tests (WP4.5, H-04, QP-PAR-U32 to U41).

- The H-04 checklist is generated from the current guidance (a guidance change without a
  refreshed checklist fails). The checklist is review input; the human review is pending.
- Go runtime scenario for U34 (needs a local Go 1.24+ toolchain and QP_OPENSSL_35): a Go
  crypto/tls server with library defaults is probed on 127.0.0.1 with a throwaway CA, and
  the two overrides the Go guidance tells users to remove are shown to remove the hybrid
  group. No external hosts and no module downloads (GOTOOLCHAIN=local, GOPROXY=off).
Prepared with AI assistance.
"""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest

import _support as S
import test_m3_probe as m3
from test_m3_probe import OPENSSL_35, POSIX, check_doc, probe

sys.path.insert(0, S.TOOLS)
import build_guidance_checklist as bgc  # noqa: E402

GO = shutil.which("go")
GO_SRC = os.path.join(S.HERE, "h04", "go_tls")


class Checklist(unittest.TestCase):
    def test_checklist_matches_guidance(self):
        self.assertEqual(bgc.main(["--check"]), 0, "run tools/build_guidance_checklist.py after changing guidance")

    def test_every_requirement_present_and_review_pending_or_recorded(self):
        with open(bgc.OUT, encoding="utf-8") as fh:
            text = fh.read()
        for n in range(32, 42):
            self.assertIn("## U%d " % n, text)
        # Scope widened by maintainer decision D-H04; the review itself stays pending.
        self.assertIn("| pending | | U20 to U22, U24, U27, U32 to U41 | |", text,
                      "the human review must stay pending until a person records it")


@unittest.skipUnless(POSIX and OPENSSL_35 and GO, "needs Bash, QP_OPENSSL_35 and a local Go toolchain")
class GoRuntime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        m3.LoopbackIntegration.setUpClass.__func__(cls)
        env = dict(os.environ, GOTOOLCHAIN="local", GOPROXY="off", GOFLAGS="-mod=mod", CGO_ENABLED="0")
        cls.bin = os.path.join(cls.d, "gotls")
        subprocess.run([GO, "build", "-o", cls.bin, "."], cwd=GO_SRC, env=env, check=True)
        cls.go_version = subprocess.run([GO, "version"], stdout=subprocess.PIPE).stdout.decode().strip()
        print("\nH-04 Go scenario: %s" % cls.go_version)

    @classmethod
    def tearDownClass(cls):
        m3.LoopbackIntegration.tearDownClass.__func__(cls)
        for p in cls.procs:
            if p.stdout:
                p.stdout.close()

    def go_server(self, *args, env=None):
        e = dict(os.environ)
        e.update(env or {})
        p = subprocess.Popen([self.bin, "-cert", "leaf.pem", "-key", "leaf.key"] + list(args), cwd=self.d,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=e)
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

    def test_defaults_negotiate_hybrid(self):
        code, doc = self.run_probe(self.go_server())
        self.assertEqual(code, 0)
        self.assertEqual(doc["offers"][1]["outcome"], "authenticated")
        self.assertEqual(doc["offers"][1]["negotiated_group"], "X25519MLKEM768")

    def test_hard_coded_curves_remove_hybrid(self):
        code, doc = self.run_probe(self.go_server("-override"))
        self.assertEqual(code, 1)
        self.assertNotEqual(doc["offers"][1]["outcome"], "authenticated")
        self.assertEqual(doc["offers"][2]["outcome"], "authenticated")

    def test_godebug_tlsmlkem_off_removes_hybrid(self):
        code, doc = self.run_probe(self.go_server(env={"GODEBUG": "tlsmlkem=0"}))
        self.assertEqual(code, 1)
        self.assertNotEqual(doc["offers"][1]["outcome"], "authenticated")


if __name__ == "__main__":
    unittest.main()
