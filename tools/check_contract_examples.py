#!/usr/bin/env python3
"""Check every contract example: valid examples must pass the schemas and the
semantic rules; each invalid example must fail for exactly its recorded rule
(EXPECTED.json: the first rule must be among the errors, and every error
must be in the listed set).

Requires the development-only jsonschema package for the schema layer. If it
is missing the run fails rather than silently skipping.

Prepared with AI assistance.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import contract_check as cc  # noqa: E402

SCHEMAS = os.path.join(HERE, "..", "docs", "spec", "schemas")
EX = os.path.join(SCHEMAS, "examples")


def classify(path):
    doc = json.load(open(path, encoding="utf-8"))
    kind, sem = cc.check(doc)
    sch = cc.schema_errors(SCHEMAS, doc, kind)
    return sch, sem


def main():
    from jsonschema import Draft202012Validator
    for n in ("legacy-json", "json-v2", "tls-probe", "policy-registry"):
        Draft202012Validator.check_schema(json.load(open(os.path.join(SCHEMAS, n + ".schema.json"), encoding="utf-8")))
    print("meta-schema: 4/4 pass")
    bad = 0
    valid = sorted(glob.glob(os.path.join(EX, "valid", "*.json")))
    for p in valid:
        sch, sem = classify(p)
        ok = not sch and not sem
        bad += not ok
        print("%s valid   %s%s" % ("OK  " if ok else "FAIL", os.path.basename(p), "" if ok else "  " + "; ".join(sch + sem)[:300]))
    expected = json.load(open(os.path.join(EX, "invalid", "EXPECTED.json"), encoding="utf-8"))
    for name, rule in sorted(expected.items()):
        sch, sem = classify(os.path.join(EX, "invalid", name))
        rules = rule if isinstance(rule, list) else [rule]
        rule = rules[0]
        if rule == "SCHEMA":
            ok = bool(sch)
            why = sch[:1]
        else:
            # Schema-valid, and rejected by the named semantic rule.
            got = {e.split(":", 1)[0].split()[-1] for e in sem}
            ok = not sch and rule in got and got <= set(rules)
            why = sch[:1] + sem[:2]
        bad += not ok
        print("%s invalid %-50s expects %-15s %s" % ("OK  " if ok else "FAIL", name, "+".join(rules), "" if ok else "; ".join(why)[:300]))
    n_tt = cc.truth_table(open(os.devnull, "w"))
    print("valid %d, invalid %d, truth-table rows %d, mismatches %d" % (len(valid), len(expected), n_tt, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
