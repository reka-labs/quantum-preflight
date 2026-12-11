#!/usr/bin/env python3
"""Build the distributable skill archive (WP4.7, QP-IF-DIST).

Writes dist/quantum-preflight-skill-<version>.zip with a single top folder
`quantum-preflight/` (SKILL.md, LICENSE, NOTICE.md, references/, scripts/), suitable for the Claude app
upload route and for manual copies into ~/.claude/skills/ or .claude/skills/. Entries are
sorted with fixed timestamps, so the same sources give the same archive bytes; the
SHA-256 goes to dist/SHA256SUMS. Python bytecode is excluded; executable bits are kept.

A checksum proves integrity against a digest you trust (published with the release),
not who published it.

Usage: package_skill.py [--out DIR]

Prepared with AI assistance.
"""
import hashlib
import json
import os
import stat
import sys
import zipfile

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKILL = os.path.join(REPO, "skills", "quantum-preflight")
EPOCH = (1980, 1, 1, 0, 0, 0)


def files():
    out = []
    for dirpath, dirnames, filenames in os.walk(SKILL):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        for fn in sorted(filenames):
            if fn.endswith((".pyc", ".pyo")) or fn == ".DS_Store":
                continue
            full = os.path.join(dirpath, fn)
            out.append((full, "quantum-preflight/" + os.path.relpath(full, SKILL).replace(os.sep, "/")))
    return sorted(out, key=lambda x: x[1])


def build(out_dir):
    for required in ("LICENSE", "NOTICE.md"):  # MIT notice and attribution travel with every copy (R13)
        if not os.path.isfile(os.path.join(SKILL, required)):
            raise SystemExit("skills/quantum-preflight/%s is missing; the archive would drop the licence" % required)
    with open(os.path.join(REPO, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
        version = json.load(fh)["version"]
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "quantum-preflight-skill-%s.zip" % version)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for full, arc in files():
            info = zipfile.ZipInfo(arc, EPOCH)
            mode = 0o755 if os.access(full, os.X_OK) and not full.endswith((".md", ".json")) else 0o644
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(full, "rb") as fh:
                z.writestr(info, fh.read().replace(b"\r\n", b"\n"))
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    with open(os.path.join(out_dir, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("%s  %s\n" % (digest, os.path.basename(path)))
    return path, digest


def main(argv):
    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(REPO, "dist")
    path, digest = build(out)
    print("%s  %s" % (digest, os.path.relpath(path, REPO)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
