#!/usr/bin/env python3
"""Same-platform differential harness (WP1.5, H-01).

Runs the pinned upstream snapshot scanner and the candidate scanner on the same
inputs with the same interpreter, and compares exit codes and stdout. The only
normalisation is the one SPECIFICATION section 17 allows:
  - the absolute scan-root value is replaced by <ROOT>;
  - CRLF line endings become LF.
Output bytes are decoded with the encoding the child process used (see
child_encoding); that is reading, not normalising.

`record` writes the snapshot's outputs to qp_tests/golden/ so cross-platform
upstream differences can be seen; `compare` checks candidate against snapshot.

Usage:
  differential.py compare [--candidate PATH]
  differential.py record

Prepared with AI assistance.
"""
import json
import os
import subprocess
import sys


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
SNAPSHOT = os.path.join(REPO, "qp_tests", "baseline", "upstream_snapshot", "pqc_scan.py")
CANDIDATE = os.path.join(REPO, "skills", "quantum-preflight", "scripts", "pqc_scan.py")
GOLDEN = os.path.join(REPO, "qp_tests", "golden")

INPUTS = {
    "corpus": os.path.join(REPO, "qp_tests", "corpus"),
    "upstream-sample-app": os.path.join(REPO, "tests", "fixtures", "sample_app"),
}
OPTION_SETS = {
    "default": [],
    "all-scopes": ["--include-tests", "--include-vendor", "--include-docs"],
    "max1": ["--max-per-rule", "1"],
    "fail-high": ["--fail-on", "high"],
    "fail-low": ["--fail-on", "low"],
    "usage-error-fail-info": ["--fail-on", "info"],
}
FORMATS = ("json", "markdown", "text")


def scenarios():
    for iname, root in INPUTS.items():
        for oname, opts in OPTION_SETS.items():
            for fmt in FORMATS:
                yield "%s.%s.%s" % (iname, oname, fmt), root, ["--format", fmt] + opts


_CHILD_ENCODING = None


def child_encoding():
    """Encoding a child Python uses for piped stdout on this platform.

    Upstream writes text and Markdown in that encoding (UTF-8 on Linux and
    macOS; the ANSI code page, for example cp1252, on Windows). Decoding with it
    reads the bytes the way they were written; it is not a content change.
    Recorded as cross-OS upstream difference UP-02."""
    global _CHILD_ENCODING
    if _CHILD_ENCODING is None:
        p = subprocess.run([sys.executable, "-c", "import sys; print(sys.stdout.encoding)"], stdout=subprocess.PIPE)
        _CHILD_ENCODING = p.stdout.decode("ascii").strip() or "utf-8"
    return _CHILD_ENCODING


def run(script, root, args):
    p = subprocess.run([sys.executable, script, root] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out = p.stdout.decode(child_encoding(), "replace").replace("\r\n", "\n")
    absroot = os.path.abspath(root)
    out = out.replace(json.dumps(absroot)[1:-1], "<ROOT>").replace(absroot, "<ROOT>")
    return p.returncode, out


# Approved differences between the pinned upstream and the adapted scanner. Anything
# not listed here is an unexplained difference and fails the comparison.
ALLOWANCES = {
    "A1": "version string (header line and JSON 'version')",
    "A2": "root shown as '.' instead of the absolute path (DEV-04)",
    "A3": "Markdown: 'Coverage and suppressions' section appended (DEV-04)",
    "A4": "text: final 'coverage:' line appended (DEV-04)",
    "A5": "snippet masked more strictly: the adapted snippet equals the upstream one with spans replaced by [REDACTED] or [path], or is a rule-only snippet (TS-01, TS-10)",
}


def _snippet_ok(up, ad, used):
    if up == ad:
        return True
    import re as _re
    if _re.fullmatch(r"\[redacted: rule [\w-]+\]", ad):
        used.add("A5")
        return True
    pattern = ".*?".join(_re.escape(part) for part in _re.split(r"\[REDACTED\]|\[path\]", ad))
    if ("[REDACTED]" in ad or "[path]" in ad) and _re.fullmatch(pattern, up, _re.S):
        used.add("A5")
        return True
    return False


def adapted_differences(fmt, up, ad):
    """Return (unexplained differences, allowances used) between upstream and adapted stdout."""
    import re as _re
    used, bad = set(), []
    if fmt == "json":
        try:
            a, b = json.loads(up), json.loads(ad)
        except ValueError:
            return (["invalid JSON"] if up != ad else []), used
        if list(a) != list(b):
            bad.append("top-level keys differ")
        if a.get("version") != b.get("version"):
            used.add("A1")
        if a.get("root") != b.get("root"):
            if b.get("root") == ".":
                used.add("A2")
            else:
                bad.append("root")
        for k in ("stats", "summary"):
            if a.get(k) != b.get(k):
                bad.append(k)
        fa, fb = a.get("findings", []), b.get("findings", [])
        if len(fa) != len(fb):
            bad.append("finding count %d vs %d" % (len(fa), len(fb)))
        for x, y in zip(fa, fb):
            for k in x:
                if k == "snippet":
                    if not _snippet_ok(x[k], y.get(k), used):
                        bad.append("snippet %s:%s" % (x["path"], x["line"]))
                elif x[k] != y.get(k):
                    bad.append("%s %s:%s" % (k, x["path"], x["line"]))
        return bad, used
    la, lb = up.split("\n"), ad.split("\n")
    if fmt == "markdown" and "## Coverage and suppressions" in lb:
        i = lb.index("## Coverage and suppressions")
        lb = lb[:i]
        while lb and lb[-1] == "":
            lb.pop()
        while la and la[-1] == "":
            la.pop()
        used.add("A3")
    if fmt == "text" and len(lb) >= 2 and lb[-2].startswith("coverage: "):
        lb = lb[:-2] + lb[-1:]
        used.add("A4")
    if len(la) != len(lb):
        return ["line count %d vs %d" % (len(la), len(lb))], used
    for x, y in zip(la, lb):
        if x == y:
            continue
        if x.startswith(("# Post-quantum crypto inventory (pqc_scan", "pqc_scan ")) and \
                _re.sub(r"pqc_scan [\w.]+", "pqc_scan V", x) == _re.sub(r"pqc_scan [\w.]+", "pqc_scan V", y):
            used.add("A1")
            continue
        if x.startswith("Root: `<ROOT>`") and y.startswith("Root: `.`") and x[len("Root: `<ROOT>`"):] == y[len("Root: `.`"):]:
            used.add("A2")
            continue
        cells_a, cells_b = x.split("`"), y.split("`")
        if len(cells_a) == len(cells_b) and all(p == q or _snippet_ok(p, q, used) for p, q in zip(cells_a, cells_b)):
            continue
        tail_a, tail_b = x.split(" :: ", 1), y.split(" :: ", 1)
        if len(tail_a) == 2 and len(tail_b) == 2 and tail_a[0] == tail_b[0] and _snippet_ok(tail_a[1], tail_b[1], used):
            continue
        bad.append("line differs: %s" % x[:80])
    return bad, used


def compare_adapted(candidate=CANDIDATE, verbose=True):
    """Same-platform comparison after the adaptations: exit codes must match exactly and
    stdout may differ only by the listed allowances."""
    unexplained, used_all = [], set()
    for name, root, args in scenarios():
        a, b = run(SNAPSHOT, root, args), run(candidate, root, args)
        if a[0] != b[0]:
            unexplained.append("%s: exit %s vs %s" % (name, a[0], b[0]))
            continue
        bad, used = adapted_differences(args[1], a[1], b[1])
        used_all |= used
        unexplained += ["%s: %s" % (name, d) for d in bad]
    if verbose:
        print("allowances used: %s" % (", ".join(sorted(used_all)) or "none"))
        print("unexplained differences: %d" % len(unexplained))
        for u in unexplained[:20]:
            print("  " + u)
    return unexplained, used_all


def compare(candidate):
    diffs = 0
    n = 0
    for name, root, args in scenarios():
        n += 1
        a = run(SNAPSHOT, root, args)
        b = run(candidate, root, args)
        if a != b:
            diffs += 1
            print("DIFF %s: exit %s vs %s; stdout %s" % (name, a[0], b[0], "same" if a[1] == b[1] else "differs"))
    print("scenarios %d, differences %d" % (n, diffs))
    return diffs


def record():
    os.makedirs(GOLDEN, exist_ok=True)
    codes = {}
    for name, root, args in scenarios():
        code, out = run(SNAPSHOT, root, args)
        codes[name] = code
        with open(os.path.join(GOLDEN, name + ".out"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(out)
    with open(os.path.join(GOLDEN, "exit-codes.json"), "w", encoding="utf-8") as fh:
        json.dump(codes, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print("recorded %d scenarios" % len(codes))


def golden_differences(detail=False):
    """Compare the snapshot on this platform with the recorded golden outputs."""
    import difflib
    codes = load_json(os.path.join(GOLDEN, "exit-codes.json"))
    out = []
    for name, root, args in scenarios():
        code, text = run(SNAPSHOT, root, args)
        with open(os.path.join(GOLDEN, name + ".out"), encoding="utf-8", newline="") as fh:
            want = fh.read().replace("\r\n", "\n")
        if code != codes[name] or text != want:
            if not detail:
                out.append(name)
                continue
            d = list(difflib.unified_diff(want.splitlines(), text.splitlines(), "golden", "this platform", n=0, lineterm=""))
            out.append("%s (exit %s, golden %s, child encoding %s)\n%s" % (name, code, codes[name], child_encoding(), "\n".join(d[:12])))
    return out


def main(argv):
    if argv[:1] == ["record"]:
        record()
        return 0
    if argv[:1] == ["compare"]:
        cand = argv[argv.index("--candidate") + 1] if "--candidate" in argv else CANDIDATE
        return 1 if compare(cand) else 0
    if argv[:1] == ["compare-adapted"]:
        cand = argv[argv.index("--candidate") + 1] if "--candidate" in argv else CANDIDATE
        return 1 if compare_adapted(cand)[0] else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
