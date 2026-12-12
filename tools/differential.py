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
CANDIDATE = os.path.join(REPO, "skills", "quantum-safe", "scripts", "pqc_scan.py")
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
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
