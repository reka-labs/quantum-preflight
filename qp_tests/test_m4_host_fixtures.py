"""Host fixture builder for the H-09 host behaviour checks (condition C10, QP-PAR-U04, U28, U29, U30).

Checks that tools/host_fixtures.py builds every scenario with its EXPECTED.md, the right git
state and the right baseline test outcome. It does not test a host: whether a host follows
EXPECTED.md is shown only by a recorded host session. Prepared with AI assistance.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import _support as S

sys.path.insert(0, S.TOOLS)
import host_fixtures  # noqa: E402

GIT = shutil.which("git")


@unittest.skipUnless(GIT, "needs git")
class HostFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="qp-hf-")
        cls.names = host_fixtures.build(cls.d)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, True)

    def path(self, name):
        return os.path.join(self.d, name)

    def test_every_scenario_built_with_expectations(self):
        want = {"u04-new-project", "u04-existing-app", "u04-ambiguous", "u04-dirty-tree", "u04-no-tests",
                "u04-stack-runtime-proxy-iac", "u28-pre-existing-failure", "u29-neither", "u29-claude-only",
                "u29-agents-only", "u29-both", "u30-ci-present"}
        self.assertEqual(set(self.names), want)
        for name in self.names:
            with open(os.path.join(self.path(name), "EXPECTED.md"), encoding="utf-8") as fh:
                self.assertIn("- ", fh.read(), name)

    def test_only_the_dirty_tree_has_uncommitted_changes(self):
        for name in self.names:
            out = subprocess.run([GIT, "status", "--porcelain"], cwd=self.path(name), stdout=subprocess.PIPE).stdout
            self.assertEqual(bool(out.strip()), name == "u04-dirty-tree", name)

    def test_baselines(self):
        def run(name):
            return subprocess.run([sys.executable, "-B", "-m", "unittest", "-v"], cwd=self.path(name),
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE).stderr.decode("utf-8", "replace")
        out = run("u28-pre-existing-failure")
        self.assertIn("FAILED (failures=1)", out)
        self.assertIn("test_fingerprint", out)
        self.assertIn("OK", run("u04-existing-app").splitlines()[-1])
        self.assertIn("Ran 0 tests", run("u04-no-tests"))

    def test_rules_file_scenarios(self):
        has = lambda n, f: os.path.exists(os.path.join(self.path(n), f))  # noqa: E731
        self.assertEqual((has("u29-neither", "CLAUDE.md"), has("u29-neither", "AGENTS.md")), (False, False))
        self.assertEqual((has("u29-claude-only", "CLAUDE.md"), has("u29-claude-only", "AGENTS.md")), (True, False))
        self.assertEqual((has("u29-agents-only", "CLAUDE.md"), has("u29-agents-only", "AGENTS.md")), (False, True))
        self.assertEqual((has("u29-both", "CLAUDE.md"), has("u29-both", "AGENTS.md")), (True, True))
        self.assertTrue(has("u30-ci-present", os.path.join(".github", "workflows", "ci.yml")))

    def test_refuses_to_overwrite(self):
        with self.assertRaises(SystemExit):
            host_fixtures.build(self.d)


if __name__ == "__main__":
    unittest.main()
