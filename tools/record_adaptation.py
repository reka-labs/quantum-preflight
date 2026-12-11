#!/usr/bin/env python3
"""Refresh after_sha256 for already-recorded adaptations in the import manifest.

An adaptation must first be added by hand with its label, reason and requirement;
this tool only updates the hash after further edits to the same file, so the
integrity test keeps tracking the current content. It never adds an adaptation.

Usage: record_adaptation.py PATH [PATH...]

Prepared with AI assistance.
"""
import hashlib
import json
import os
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MANIFEST = os.path.join(REPO, "docs", "evidence", "m1", "import-manifest.json")


def main(paths):
    with open(MANIFEST, encoding="utf-8") as fh:
        m = json.load(fh)
    known = {a["path"]: a for a in m["adaptations"]}
    for p in paths:
        if p not in known:
            print("not a recorded adaptation: %s (add it by hand with label, reason and requirement)" % p)
            return 1
        with open(os.path.join(REPO, p), "rb") as fh:
            known[p]["after_sha256"] = hashlib.sha256(fh.read().replace(b"\r\n", b"\n")).hexdigest()
        print("%s -> %s" % (p, known[p]["after_sha256"][:12]))
    with open(MANIFEST, "w", encoding="utf-8") as fh:
        json.dump(m, fh, indent=2)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
