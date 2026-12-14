#!/usr/bin/env python3
"""NFR-04 paired timings: adapted scanner versus the pinned upstream snapshot (AT-NFR-04).

Builds a synthetic tree (corpus copies plus generated source files), then alternates runs of
the upstream snapshot and the adapted scanner on the same machine, legacy JSON for both and
json-v2 for the adapted scanner. Prints medians and spread. The 1.5x figure is an engineering
target reviewed by a person, not a pass or fail gate (SPEC NFR-04).

Method: one synthetic tree is built once and used for every run. Each of the three
measurements (upstream legacy, adapted legacy, adapted json-v2) is warmed up twice
before timing. Each round runs all three once, in an order that rotates from round to
round so no measurement always runs first. Every run must exit 0 or 1 (findings); any
other status stops the harness. Raw per-run timings are included in the output.

Usage: nfr04_timing.py [--rounds N] [--files N] [--adapted PATH] [--label TEXT]

Prepared with AI assistance.
"""
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
UPSTREAM = os.path.join(REPO, "qp_tests", "baseline", "upstream_snapshot", "pqc_scan.py")
ADAPTED = os.path.join(REPO, "skills", "quantum-preflight", "scripts", "pqc_scan.py")
CORPUS = os.path.join(REPO, "qp_tests", "corpus")
LINES = ["import hashlib, os", "def f(x):", "    h = hashlib.md5(x).hexdigest()", "    k = rsa.generate_private_key(65537, 2048)",
         "    token = os.environ.get('TOKEN')", "    return AES.new(key, AES.MODE_GCM)", "# plain comment line", "x = [i for i in range(10)]"]


def build(root, files):
    shutil.copytree(CORPUS, os.path.join(root, "corpus"))
    for i in range(files):
        d = os.path.join(root, "src", "pkg%03d" % (i // 50))
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "mod%04d.py" % i), "w") as fh:
            fh.write("\n".join(LINES * 25) + "\n")


def once(script, root, fmt):
    t = time.perf_counter()
    p = subprocess.run([sys.executable, script, root, "--format", fmt], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=False)
    elapsed = time.perf_counter() - t
    if p.returncode not in (0, 1):
        raise SystemExit("%s --format %s exited %d" % (script, fmt, p.returncode))
    return elapsed


def tree_size(root):
    n = size = 0
    for base, _, files in os.walk(root):
        for f in files:
            n += 1
            size += os.path.getsize(os.path.join(base, f))
    return n, size


def main(argv):
    rounds = int(argv[argv.index("--rounds") + 1]) if "--rounds" in argv else 15
    files = int(argv[argv.index("--files") + 1]) if "--files" in argv else 1500
    adapted = argv[argv.index("--adapted") + 1] if "--adapted" in argv else ADAPTED
    label = argv[argv.index("--label") + 1] if "--label" in argv else ""
    jobs = [("upstream_legacy", UPSTREAM, "json"), ("adapted_legacy", adapted, "json"),
            ("adapted_json_v2", adapted, "json-v2")]
    d = tempfile.mkdtemp(prefix="qp-nfr04-")
    try:
        build(d, files)
        n_files, n_bytes = tree_size(d)
        for _ in range(2):
            for _, script, fmt in jobs:
                once(script, d, fmt)  # warm-up, not timed
        raw = {name: [] for name, _, _ in jobs}
        for r in range(rounds):
            for k in range(len(jobs)):
                name, script, fmt = jobs[(r + k) % len(jobs)]
                raw[name].append(round(once(script, d, fmt), 4))
    finally:
        shutil.rmtree(d, True)
    up, ad, v2 = raw["upstream_legacy"], raw["adapted_legacy"], raw["adapted_json_v2"]

    def stats(xs):
        return {"median_s": round(statistics.median(xs), 3), "min_s": round(min(xs), 3), "max_s": round(max(xs), 3),
                "stdev_s": round(statistics.pstdev(xs), 3)}
    out = {"label": label, "rounds": rounds, "synthetic_files": files,
           "fixture": {"files": n_files, "bytes": n_bytes, "description": "corpus copy plus generated Python modules"},
           "warm_up": "two untimed runs of each measurement; order rotates per round",
           "python": platform.python_version(), "platform": platform.platform(), "machine": platform.machine(),
           "cpu_count": os.cpu_count(),
           "upstream_legacy": stats(up), "adapted_legacy": stats(ad), "adapted_json_v2": stats(v2),
           "ratio_legacy_median": round(statistics.median(ad) / statistics.median(up), 2),
           "ratio_json_v2_median": round(statistics.median(v2) / statistics.median(up), 2),
           "paired_ratio_legacy_median": round(statistics.median([a / u for a, u in zip(ad, up)]), 2),
           "paired_ratio_json_v2_median": round(statistics.median([a / u for a, u in zip(v2, up)]), 2),
           "raw_s": raw,
           "target": "adapted within 1.5x upstream (engineering target, reviewed by a person)"}
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
