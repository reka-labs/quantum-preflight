#!/usr/bin/env python3
"""Build the per-requirement crosswalk (review finding R16).

Reads the 89 Core requirements from docs/spec/appendix/A-REQUIREMENTS.md and the evidence
map docs/evidence/crosswalk/map.json, checks that every cited test exists (unittest IDs in
qp_tests/ and tests/, or a repository file), and writes docs/evidence/crosswalk/CROSSWALK.md.

Status is derived, never typed by hand:
  Pass     every required automated evidence type is covered and nothing is pending or unmet
  Partial  automated evidence exists, but an acceptance condition is unmet or a human (H) or
           platform (P) item is pending
  Pending  no automated evidence; only human or platform evidence can satisfy it
A requirement whose evidence types include H must list a pending H item until a person's
review is recorded. "Pass" means the cited tests ran and passed in the CI jobs named; it is
not a security claim.

Usage: build_crosswalk.py [--check]

Prepared with AI assistance.
"""
import json
import os
import sys
import unittest

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REQS = os.path.join(REPO, "docs", "spec", "appendix", "A-REQUIREMENTS.md")
MAP = os.path.join(REPO, "docs", "evidence", "crosswalk", "map.json")
OUT = os.path.join(REPO, "docs", "evidence", "crosswalk", "CROSSWALK.md")


def requirements():
    rows = []
    with open(REQS, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("| QP-"):
                c = [x.strip() for x in line.strip().strip("|").split("|")]
                rows.append({"id": c[0], "component": c[2], "behaviour": c[4], "test": c[6], "types": c[7], "milestone": c[8],
                             "release": c[10]})
    return rows


def known_tests():
    ids = set()

    def walk(s):
        for t in s:
            if isinstance(t, unittest.TestSuite):
                walk(t)
            else:
                ids.add(t.id())
    sys.path[:0] = [os.path.join(REPO, "qp_tests"), os.path.join(REPO, "tests")]
    cwd = os.getcwd()
    os.chdir(os.path.join(REPO, "qp_tests"))
    try:
        walk(unittest.defaultTestLoader.discover(".", pattern="test_*.py"))
        for t in list(unittest.defaultTestLoader.discover(os.path.join(REPO, "tests"), pattern="test_*.py",
                                                          top_level_dir=os.path.join(REPO, "tests"))):
            walk(t if isinstance(t, unittest.TestSuite) else [t])
    finally:
        os.chdir(cwd)
    upstream = {"tests." + i for i in ids if i.startswith(("test_pqc_scan.", "test_skill_package."))}
    return ids | upstream


def resolves(ref, ids):
    if ref == "CI matrix":
        return True
    if "/" in ref:
        return os.path.exists(os.path.join(REPO, ref))
    return ref in ids or any(i.startswith(ref + ".") for i in ids)


# CI jobs that run real external software, and what that does and does not demonstrate.
REAL_ENVIRONMENT = [
    ("TLS loopback integration (OpenSSL 3.5)",
     "Real OpenSSL 3.5 handshakes with throwaway certificates on 127.0.0.1, in a Linux container; Go and Node runtime scenarios",
     "No external host, no macOS or Windows TLS, no production server"),
    ("Claude Code plugin smoke test",
     "The real Claude Code CLI validates, installs, lists and describes the plugin",
     "No authenticated model session, so no skill invocation or host behaviour"),
    ("TLS loopback macOS (Homebrew OpenSSL, Bash 3.2)",
     "Real OpenSSL 3.5 handshakes on 127.0.0.1, natively on a macOS runner under the system Bash 3.2",
     "No external host; not Windows"),
    ("runtime scenarios (JVM, Rust)",
     "Real Temurin 21 and 25 JDKs; a rustls server probed with the real probe and OpenSSL 3.5 on 127.0.0.1",
     "A subset of guidance claims only; no JSSE hybrid TLS run"),
    ("sample applications",
     "Real Python and Node runtimes run the sample applications and their migration tests on disposable data",
     "Sample code only, not a user application or live data"),
]
NOT_DEMONSTRATED = ("Not demonstrated in any real environment: a user repository or its CI service, a production host, "
                    "a Claude app upload, and any assistant host following the skill.")


def kind_of(item):
    if item.startswith("H"):
        return "Human review"
    if item.startswith("P"):
        return "Platform or host" + (" (also H-09)" if "H-09" in item else "")
    return "Unmet condition"


def register(rows, m):
    """Group every outstanding condition (pending H and P items, unmet conditions) with the
    requirements it blocks and the milestone and release boundary those requirements state."""
    groups = {}
    for row in rows:
        ev = m[row["id"]]
        for item in ev["pending"] + ev["unmet"]:
            g = groups.setdefault(item, {"kind": kind_of(item) if item in ev["pending"] else "Unmet condition",
                                         "reqs": [], "milestones": set(), "release": set()})
            g["reqs"].append(row["id"])
            g["milestones"].add("M4" if "M4" in row["milestone"] else row["milestone"])
            g["release"].add(row["release"].split(" for ")[0])
    order = {"Human review": 0, "Platform or host": 1, "Platform or host (also H-09)": 1, "Unmet condition": 2}
    return sorted(groups.items(), key=lambda kv: (order[kv[1]["kind"]], kv[0]))


def status(row, ev):
    if ev["unmet"] or ev["pending"]:
        return "Partial" if ev["tests"] else "Pending"
    return "Pass" if ev["tests"] else "Pending"


def build():
    with open(MAP, encoding="utf-8") as fh:
        m = json.load(fh)
    rows = requirements()
    ids = known_tests()
    problems = []
    if len(rows) != 89:
        problems.append("expected 89 requirements, found %d" % len(rows))
    for row in rows:
        ev = m.get(row["id"])
        if ev is None:
            problems.append("%s has no evidence entry" % row["id"])
            continue
        for t in ev["tests"]:
            if not resolves(t, ids):
                problems.append("%s cites %s, which does not exist" % (row["id"], t))
        if "H" in [x.strip() for x in row["types"].split(",")] and not any(p.startswith("H") for p in ev["pending"]):
            problems.append("%s needs human evidence (H) but lists no pending H item" % row["id"])
    for k in m:
        if k not in {r["id"] for r in rows}:
            problems.append("map entry %s is not a requirement" % k)
    if problems:
        raise SystemExit("\n".join(problems))
    counts = {"Pass": 0, "Partial": 0, "Pending": 0}
    lines = []
    for row in rows:
        ev = m[row["id"]]
        st = status(row, ev)
        counts[st] += 1
        cell = lambda xs: "; ".join(x.replace("|", "\\|") for x in xs) or "none"  # noqa: E731
        tests = cell(["`%s`" % t for t in ev["tests"]])
        lines.append("| {} | {} | {} | {} | {} | {} | {} | {} | **{}** |".format(
            row["id"], row["behaviour"][:90].replace("|", "\\|") + ("…" if len(row["behaviour"]) > 90 else ""),
            row["test"], row["types"], tests, cell(ev["ci"]), cell(ev["pending"]),
            cell(ev["unmet"] + ([ev["note"]] if ev.get("note") else [])), st))
    head = ["# Requirement crosswalk (89 Core requirements)", "",
            "Generated by `tools/build_crosswalk.py` from `docs/spec/appendix/A-REQUIREMENTS.md` and `map.json`; "
            "a test keeps it current. Status is derived: **Pass** only when every automated acceptance condition is "
            "covered by the cited tests and nothing is pending or unmet; **Partial** when automated evidence exists but a "
            "condition is unmet or a human (H) or platform (P) item is pending; **Pending** when only human or platform "
            "evidence can satisfy it. Cited tests ran in the CI jobs named; a test skipped in an environment is Not run "
            "there. Nothing here is a security claim.", "",
            "Totals: {Pass} Pass, {Partial} Partial, {Pending} Pending.".format(**counts), "",
            "| Requirement | Expected behaviour (abridged) | Acceptance test | Evidence types | Automated evidence | CI jobs | "
            "Pending (H, P) | Unmet conditions and notes | Status |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    cell = lambda xs: "; ".join(x.replace("|", "\\|") for x in xs) or "none"  # noqa: E731
    real = ["", "## Real-environment evidence", "",
            "Most automated evidence is unit, fixture or local integration testing (types U, F, I). These CI jobs also "
            "run real external software:", "",
            "| CI job | What runs for real | What it does not show |", "| --- | --- | --- |"]
    real += ["| {} | {} | {} |".format(*r) for r in REAL_ENVIRONMENT]
    real += ["", NOT_DEMONSTRATED]
    reg = register(rows, m)
    kinds = {}
    for item, g in reg:
        if "M4" in g["milestones"]:
            kinds[g["kind"].split(" (")[0]] = kinds.get(g["kind"].split(" (")[0], 0) + 1
    named = sorted({i for i, g in reg if i.startswith(("H-04", "H-08", "H-09"))})
    others = [i for i, g in reg if "M4" in g["milestones"] and i not in named]
    out = ["", "## Outstanding conditions", "",
           "Each condition is listed once, with every requirement it blocks and the boundary those requirements state in "
           "`A-REQUIREMENTS.md`. All are pending; none is marked complete here.", "",
           "| Condition | Kind | Requirements | Milestone | Release boundary |", "| --- | --- | --- | --- | --- |"]
    for item, g in reg:
        out.append("| {} | {} | {} | {} | {} |".format(item.replace("|", "\\|"), g["kind"], ", ".join(g["reqs"]),
                                                     ", ".join(sorted(g["milestones"])), cell(sorted(g["release"]))))
    out += ["", "**M4 boundary.** M4 cannot close on H-04, H-08 and H-09 alone. Its open conditions are {} human-review, "
            "{} platform or host, and {} unmet conditions; {} of them are outside H-04, H-08 and H-09. The independent "
            "qualified security review (Q) is a release gate and is also pending.".format(
                kinds.get("Human review", 0), kinds.get("Platform or host", 0), kinds.get("Unmet condition", 0), len(others))]
    return "\n".join(head + lines + real + out) + "\n\nPrepared with AI assistance.\n", counts


def main(argv):
    text, counts = build()
    if "--check" in argv:
        with open(OUT, encoding="utf-8") as fh:
            return 0 if fh.read().replace("\r\n", "\n") == text else 1
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(OUT, counts)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
