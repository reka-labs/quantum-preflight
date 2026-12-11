#!/usr/bin/env python3
"""NFR-04 paired timings: adapted scanner versus the pinned upstream snapshot (AT-NFR-04).

Builds a synthetic tree (corpus copies plus generated source files), then alternates runs of
the upstream snapshot and the adapted scanner on the same machine, legacy JSON for both and
json-v2 for the adapted scanner. Prints medians and spread. The 1.5x figure is an engineering
target reviewed by a person, not a pass or fail gate (SPEC NFR-04).

Usage: nfr04_timing.py [--rounds N] [--files N]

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
    subprocess.run([sys.executable, script, root, "--format", fmt], stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, check=False)
    return time.perf_counter() - t


def main(argv):
    rounds = int(argv[argv.index("--rounds") + 1]) if "--rounds" in argv else 15
    files = int(argv[argv.index("--files") + 1]) if "--files" in argv else 1500
    d = tempfile.mkdtemp(prefix="qp-nfr04-")
    try:
        build(d, files)
        once(UPSTREAM, d, "json")
        once(ADAPTED, d, "json")  # warm caches
        up, ad, v2 = [], [], []
        for _ in range(rounds):
            up.append(once(UPSTREAM, d, "json"))
            ad.append(once(ADAPTED, d, "json"))
            v2.append(once(ADAPTED, d, "json-v2"))
    finally:
        shutil.rmtree(d, True)

    def stats(xs):
        return {"median_s": round(statistics.median(xs), 3), "min_s": round(min(xs), 3), "max_s": round(max(xs), 3),
                "stdev_s": round(statistics.pstdev(xs), 3)}
    out = {"rounds": rounds, "synthetic_files": files, "python": platform.python_version(), "platform": platform.platform(),
           "upstream_legacy": stats(up), "adapted_legacy": stats(ad), "adapted_json_v2": stats(v2),
           "ratio_legacy_median": round(statistics.median(ad) / statistics.median(up), 2),
           "ratio_json_v2_median": round(statistics.median(v2) / statistics.median(up), 2),
           "paired_ratio_legacy_median": round(statistics.median([a / u for a, u in zip(ad, up)]), 2),
           "target": "adapted within 1.5x upstream (engineering target, reviewed by a person)"}
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
