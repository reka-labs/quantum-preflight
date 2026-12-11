#!/usr/bin/env python3
"""Build the upstream test assertion manifest (WP1.3).

For every test method in tests/test_pqc_scan.py and tests/test_skill_package.py
it records the suite, class, method, each assertion call with its source text,
and a SHA-256 of the method source. qp_tests/test_assertion_manifest.py fails
if any of this changes without a recorded adaptation.

Usage:
  build_assertion_manifest.py            print the manifest
  build_assertion_manifest.py --write    write docs/evidence/m1/assertion-manifest.json

Prepared with AI assistance.
"""
import ast
import hashlib
import json
import os
import sys


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
SUITES = ("tests/test_pqc_scan.py", "tests/test_skill_package.py")
OUT = os.path.join(REPO, "docs", "evidence", "m1", "assertion-manifest.json")


def extract():
    tests = []
    for suite in SUITES:
        with open(os.path.join(REPO, suite), encoding="utf-8") as fh:
            src = fh.read()
        lines = src.splitlines()
        tree = ast.parse(src)
        for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
            for fn in [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test")]:
                body = "\n".join(lines[fn.lineno - 1:fn.end_lineno])
                asserts = []
                for node in ast.walk(fn):
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                            and node.func.attr.startswith("assert"):
                        asserts.append({"method": node.func.attr,
                                        "source": ast.get_source_segment(src, node).replace("\r\n", "\n")})
                    elif isinstance(node, ast.Assert):
                        asserts.append({"method": "assert", "source": ast.get_source_segment(src, node)})
                asserts.sort(key=lambda a: (a["method"], a["source"]))
                tests.append({"suite": os.path.basename(suite)[:-3], "class": cls.name, "test": fn.name,
                              "assertions": len(asserts), "assertion_calls": asserts,
                              "source_sha256": hashlib.sha256(body.replace("\r\n", "\n").encode()).hexdigest()})
    return tests


def main(argv):
    tests = extract()
    doc = {"upstream_commit": "bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc", "tests": len(tests),
           "assertions": sum(t["assertions"] for t in tests), "entries": tests, "adaptations": []}
    if "--write" in argv:
        if os.path.exists(OUT):
            doc["adaptations"] = load_json(OUT).get("adaptations", [])
        with open(OUT, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=2)
            fh.write("\n")
    print("tests %d, assertion calls %d" % (doc["tests"], doc["assertions"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
