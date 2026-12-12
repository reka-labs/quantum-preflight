"""M1 baseline tests: import integrity, assertion manifest, golden corpus,
same-platform differential and recorded golden outputs.

These protect the frozen upstream contract. A change to an upstream file or
assertion fails here unless it is recorded as an adaptation with its label,
reason and before/after hashes. Prepared with AI assistance.
"""
import hashlib
import json
import os
import subprocess
import sys
import unittest

import _support as S
import build_assertion_manifest
import differential


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def sha(path, want=None):
    """SHA-256 of the file. Git checkouts on Windows may convert LF to CRLF in
    text files; if the raw hash differs and the file is text (no NUL byte),
    the LF-normalised content is compared instead. Binary files are never
    normalised."""
    with open(os.path.join(S.REPO, path), "rb") as fh:
        data = fh.read()
    raw = hashlib.sha256(data).hexdigest()
    if want is None or raw == want or b"\x00" in data:
        return raw
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


class ImportIntegrity(unittest.TestCase):
    def setUp(self):
        self.m = load_json(os.path.join(S.REPO, "docs", "evidence", "m1", "import-manifest.json"))
        self.adapted = {a["path"]: a for a in self.m["adaptations"]}

    def test_pinned_commit(self):
        self.assertEqual(self.m["commit"], "bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc")

    def test_every_imported_file_matches_or_is_recorded(self):
        for rec in self.m["files"]:
            path = rec["path"]
            if path is None:
                continue
            if path in self.adapted:
                a = self.adapted[path]
                self.assertEqual(a["before_sha256"], rec["sha256"], path)
                self.assertEqual(sha(path, a["after_sha256"]), a["after_sha256"], "%s changed again after its recorded adaptation" % path)
                for k in ("label", "reason", "requirement"):
                    self.assertTrue(a.get(k), "%s adaptation needs %s" % (path, k))
            else:
                self.assertEqual(sha(path, rec["sha256"]), rec["sha256"], "%s differs from the pinned upstream without a recorded adaptation" % path)

    @unittest.skipIf(os.name == "nt", "POSIX file modes")
    def test_executable_bits(self):
        for rec in self.m["files"]:
            if rec["path"] and rec["path"] not in self.adapted:
                self.assertEqual(os.access(os.path.join(S.REPO, rec["path"]), os.X_OK), rec["executable"], rec["path"])

    def test_snapshot_is_never_adapted(self):
        pinned = {r["upstream_path"]: r["sha256"] for r in self.m["files"]}
        for name in ("pqc_scan.py", "check_tls.sh"):
            want = pinned["skills/quantum-safe/scripts/" + name]  # keyed by the upstream path
            self.assertEqual(sha(os.path.join("qp_tests", "baseline", "upstream_snapshot", name), want), want, name)


class AssertionManifest(unittest.TestCase):
    def test_upstream_assertions_unchanged_or_recorded(self):
        m = load_json(build_assertion_manifest.OUT)
        adapted = {a["test"] for a in m["adaptations"]}
        now = {(t["suite"], t["test"]): t for t in build_assertion_manifest.extract()}
        then = {(t["suite"], t["test"]): t for t in m["entries"]}
        self.assertEqual(set(now), set(then), "upstream tests added or removed")
        self.assertEqual(len(now), 49)
        for key, t in then.items():
            if key[1] in adapted:
                continue
            self.assertEqual(now[key]["assertion_calls"], t["assertion_calls"], key)
            self.assertEqual(now[key]["source_sha256"], t["source_sha256"], key)

    def test_adapted_methods_match_their_recorded_state(self):
        """R01: an adapted method is pinned too. Its adaptation records the method's source
        hash and assertion calls after the approved change, so any later edit to that
        method fails here until it is recorded again. The upstream inventory in `entries`
        is never rewritten."""
        m = load_json(build_assertion_manifest.OUT)
        now = {(t["suite"], t["test"]): t for t in build_assertion_manifest.extract()}
        upstream = {(t["suite"], t["test"]): t for t in m["entries"]}
        for a in m["adaptations"]:
            key = (a["suite"], a["test"])
            self.assertIn(key, upstream, "adaptation names an unknown upstream test: %s" % (key,))
            for k in ("label", "reason", "after_source_sha256", "after_assertion_calls"):
                self.assertIn(k, a, "%s adaptation needs %s" % (key, k))
            self.assertEqual(now[key]["source_sha256"], a["after_source_sha256"], key)
            self.assertEqual(now[key]["assertion_calls"], a["after_assertion_calls"], key)
            # Re-review R01: a record must describe a real change. A method identical to the
            # pinned upstream is unchanged and may not be listed as adapted.
            self.assertNotEqual(a["after_source_sha256"], upstream[key]["source_sha256"],
                                "%s is recorded as adapted but matches the pinned upstream" % (key,))
            removed = len(upstream[key]["assertion_calls"]) - len(a["after_assertion_calls"])
            if removed > 0:
                self.assertTrue(a.get("assertions_removed_reason"),
                                "%s removes %d upstream assertion(s) without a recorded reason" % (key, removed))


    def test_adaptation_records_match_actual_differences(self):
        """Re-review R01: the adaptations array lists exactly the upstream test methods whose
        source differs from the pinned upstream, no more and no fewer."""
        m = load_json(build_assertion_manifest.OUT)
        now = {(t["suite"], t["test"]): t for t in build_assertion_manifest.extract()}
        differs = {(e["suite"], e["test"]) for e in m["entries"]
                   if now[(e["suite"], e["test"])]["source_sha256"] != e["source_sha256"]}
        recorded = {(a["suite"], a["test"]) for a in m["adaptations"]}
        self.assertEqual(recorded, differs)


class GoldenCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        out = subprocess.run([sys.executable, S.SCANNER, S.CORPUS, "--format", "json"],
                             stdout=subprocess.PIPE, check=True).stdout
        cls.findings = json.loads(out.decode("utf-8"))["findings"]
        cls.expected = load_json(os.path.join(S.HERE, "corpus-expected.json"))

    def at(self, path):
        return [f for f in self.findings if f["path"] == path]

    def test_every_rule_has_a_positive(self):
        self.assertEqual(len({p["rule"] for p in self.expected["positive"]}), 26)

    def test_positives(self):
        for p in self.expected["positive"]:
            hits = [f for f in self.at(p["path"]) if f["rule"] == p["rule"]]
            self.assertTrue(hits, p)
            self.assertEqual(hits[0]["severity"], p["severity"], p)

    def test_negatives(self):
        for p in self.expected["negative"]:
            self.assertFalse([f for f in self.at(p["path"]) if f["rule"] == p["rule"]], p)

    def test_dependency_signals(self):
        self.assertEqual(len(self.expected["dependency"]), 68)
        for p in self.expected["dependency"]:
            deps = [f for f in self.at(p["path"]) if f["rule"] == "dependency"]
            self.assertEqual([(f["title"], f["severity"]) for f in deps], [(p["title"], p["severity"])], p["path"])

    def test_prose_is_not_a_dependency(self):
        for p in self.expected["dependency_negative"]:
            self.assertFalse([f for f in self.at(p["path"]) if f["rule"] == "dependency"], p)

    def test_characterised_upstream_behaviour(self):
        # Observed upstream behaviour, preserved in M1 and not endorsed.
        for p in self.expected["characterised"]:
            self.assertTrue([f for f in self.at(p["path"]) if f["rule"] == p["rule"] and f["title"] == p["title"]], p)


class Differential(unittest.TestCase):
    def test_candidate_matches_snapshot_on_this_platform(self):
        # Exit codes must match exactly; stdout may differ only by the named allowances
        # (differential.ALLOWANCES), each tied to an approved DEV or fix.
        unexplained, used = differential.compare_adapted(verbose=False)
        self.assertEqual(unexplained, [])
        self.assertTrue(used <= set(differential.ALLOWANCES), used)

    def test_snapshot_matches_recorded_golden(self):
        diffs = differential.golden_differences(detail=True)
        self.assertEqual(diffs, [], "\n".join(d for d in diffs)[:4000])


if __name__ == "__main__":
    unittest.main()
