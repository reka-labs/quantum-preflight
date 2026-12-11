#!/usr/bin/env python3
# pqc-scan: ignore-file
"""qp_contract.py - Quantum Preflight shared-contract checker.

Standard library only. Shipped with the skill so an assembled report can be checked
before it is shown or saved; also used by the test suite (tools/contract_check.py). Checks the semantic rules that JSON Schema cannot
express (SPECIFICATION sections 7.2, 8.2, 8.3 and 9):

  SR-V1 to SR-V12  json-v2 reports
  SR-T1 to SR-T6   TLS probe documents, including the normative exit oracle
  SR-P1 to SR-P3   policy registry

It also emits the full TLS truth table (Appendix B, section B5).

These checks establish internal consistency of a document. They cannot
establish that a tool really ran, that a reviewer is competent, that an
artefact is authentic, that no secret exists anywhere, or that a real TLS
deployment is correct.

It also validates structure against the frozen JSON Schemas with a small standard-library
validator (structural_errors) that implements exactly the keywords those schemas use, so
the skill can refuse a structurally invalid report without any third-party package (R09).

Usage:
  qp_contract.py FILE...             check structure and semantics (kind from content)
  qp_contract.py --schemas DIR FILE  also run the jsonschema package (development only)
  qp_contract.py --truth-table       print the B5 truth table as CSV

Prepared with AI assistance.
"""
import csv
import datetime
import itertools
import json
import os
import re
import sys


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)

# ---------------------------------------------------------------- TLS oracle

HYBRID_REQUIRED = "X25519MLKEM768"
P384_HYBRID = "SecP384r1MLKEM1024"
DEFAULT_HYBRID_GROUPS = frozenset({"X25519MLKEM768", "SecP256r1MLKEM768", "SecP384r1MLKEM1024"})
CLASSICAL_GROUPS = frozenset({"X25519", "P-256"})
TLS_OK = ("TLSv1.2", "TLSv1.3")
REACHED = frozenset({"authenticated", "negotiation_refused", "trust_failure",
                     "identity_failure", "protocol_below_minimum"})
OFFER_ORDER = ("default", "hybrid_only", "classical_only", "p384_hybrid")
REASON_ORDER = ("preflight", "hybrid", "classical", "default")


def _auth(o, groups=None, versions=TLS_OK):
    return (o.get("outcome") == "authenticated"
            and o.get("chain_verified") is True and o.get("identity_verified") is True
            and o.get("tls_version") in versions
            and (groups is None or o.get("negotiated_group") in groups))


def evaluate(offers, policy, preflight_ok=True):
    """Normative four-step procedure (SPEC 7.2). offers: dict by offer name.

    Returns (primary_reached, satisfied, exit_code, reason_keys)."""
    d, h, c = offers["default"], offers["hybrid_only"], offers["classical_only"]
    # Step 1: local capability or preflight failure.
    if not preflight_ok or any(o.get("outcome") == "unsupported_local" for o in (d, h, c)):
        return False, False, 2, ["preflight"]
    # Step 2: primary reachability.
    reached = any(o.get("outcome") in REACHED
                  or (o.get("outcome") == "indeterminate" and o.get("peer_response") == "yes")
                  for o in (d, h, c))
    failed = []
    if not _auth(h, {HYBRID_REQUIRED}, ("TLSv1.3",)):
        failed.append("hybrid")
    if policy == "transitional":
        if not _auth(c, CLASSICAL_GROUPS):
            failed.append("classical")
        if d.get("outcome") in ("trust_failure", "identity_failure", "protocol_below_minimum"):
            failed.append("default")
    elif policy == "strict":
        if c.get("outcome") != "negotiation_refused":
            failed.append("classical")
        if not _auth(d, DEFAULT_HYBRID_GROUPS):
            failed.append("default")
    else:
        raise ValueError("unknown policy")
    if not reached:
        return False, False, 3, failed
    if not failed:
        return True, True, 0, []
    return True, False, 1, failed


# ------------------------------------------------------------ common helpers

ABS_PATH = re.compile(r"^(/|~|[A-Za-z]:[\\/]|\\\\)")


class Report:
    def __init__(self):
        self.errors = []

    def err(self, rule, msg):
        self.errors.append("%s: %s" % (rule, msg))


def _dup(ids):
    seen, dups = set(), set()
    for i in ids:
        (dups if i in seen else seen).add(i)
    return sorted(dups)


def _date(s):
    return datetime.date.fromisoformat(s)


# ------------------------------------------------------------- probe checks

def check_probe(doc, rep, prefix=""):
    offers = {o["offer"]: o for o in doc.get("offers", [])}
    if tuple(o["offer"] for o in doc.get("offers", [])) != OFFER_ORDER:
        rep.err(prefix + "SR-T1", "offers must be exactly default, hybrid_only, classical_only, p384_hybrid")
        return
    agg = doc["aggregate"]
    status = doc["status"]
    # SR-T2: authenticated validity per offer.
    for name, o in offers.items():
        if o["outcome"] != "authenticated":
            continue
        ok = {
            "default": _auth(o),
            "hybrid_only": _auth(o, {HYBRID_REQUIRED}, ("TLSv1.3",)),
            "classical_only": _auth(o, CLASSICAL_GROUPS),
            "p384_hybrid": _auth(o, {P384_HYBRID}, ("TLSv1.3",)),
        }[name]
        if not ok:
            rep.err(prefix + "SR-T2", "%s is authenticated with a version or group outside its allowlist; "
                    "an unexpected group is indeterminate with peer_response yes" % name)
    # SR-T6: error documents.
    if status == "error":
        if any(o["outcome"] not in ("not_run", "unsupported_local") for o in offers.values()):
            rep.err(prefix + "SR-T6", "error document has an attempted offer")
        if agg["exit_code"] != 2 or agg["primary_reached"] != "no" or agg["satisfied"]:
            rep.err(prefix + "SR-T6", "error document must have exit 2, primary_reached no, not satisfied")
        if not agg["reasons"] or not agg["reasons"][0].startswith("preflight:"):
            rep.err(prefix + "SR-T6", "error document reasons must start with a preflight reason")
        return
    # Completed: a primary not_run is only legitimate after the total deadline.
    for name in OFFER_ORDER[:3]:
        o = offers[name]
        if o["outcome"] == "not_run" and "deadline" not in o.get("reason", ""):
            rep.err(prefix + "SR-T4", "%s is not_run in a completed run without a deadline reason" % name)
    if doc["trust"]["kind"] == "ca_file" and not doc["trust"].get("digest"):
        rep.err(prefix + "SR-T6", "completed CA-file probe needs the digest of the validated bytes")
    # SR-T3, SR-T4, SR-T5: recompute from offers only.
    reached, sat, code, keys = evaluate(offers, doc["policy"])
    if code == 2:
        rep.err(prefix + "SR-T4", "a required offer is unsupported_local: this must be an error document")
        return
    if (agg["primary_reached"] == "yes") != reached:
        rep.err(prefix + "SR-T3", "primary_reached %s but offers give %s" % (agg["primary_reached"], reached))
    if agg["satisfied"] != sat or agg["exit_code"] != code:
        rep.err(prefix + "SR-T4", "aggregate says exit %s satisfied %s; offers give exit %s satisfied %s"
                % (agg["exit_code"], agg["satisfied"], code, sat))
    got = [r.split(":", 1)[0] for r in agg["reasons"]]
    if got != keys:
        rep.err(prefix + "SR-T4", "reasons %s; expected keys in fixed order %s" % (got, keys))


# ---------------------------------------------------------- json-v2 checks

CLASSES = ("examined", "header_inspected", "skipped", "suppressed", "unreadable",
           "link_not_followed", "excluded_subtree")


def check_v2(doc, rep, canaries=()):
    runs = doc.get("runs", [])
    records = doc.get("records", [])
    approvals = doc.get("approvals", [])
    findings = doc.get("findings", [])
    changes = doc.get("changes", [])
    byrun = {r["run_id"]: r for r in runs}
    byrec = {r["record_id"]: r for r in records}
    byap = {a["id"]: a for a in approvals}
    bych = {c["change_id"]: c for c in changes}
    # SR-V1 unique identifiers.
    for label, ids in (("run_id", [r["run_id"] for r in runs]), ("record_id", [r["record_id"] for r in records]),
                       ("approval id", [a["id"] for a in approvals]), ("finding id", [f["id"] for f in findings]),
                       ("change_id", [c["change_id"] for c in changes])):
        for d in _dup(ids):
            rep.err("SR-V1", "duplicate %s %s" % (label, d))
    if rep.errors:
        return  # References are ambiguous once identifiers repeat; later rules would only cascade.
    # SR-V2 observed findings need a scanner run with an examined-content digest.
    for f in findings:
        if f.get("source") != "observed":
            continue
        run = byrun.get(f.get("run_id"))
        if run is None:
            rep.err("SR-V2", "finding %s names unknown run %s" % (f["id"], f.get("run_id")))
        elif run["kind"] != "scanner":
            rep.err("SR-V2", "finding %s is observed from a non-scanner run" % f["id"])
        elif not (run.get("provenance") or {}).get("content_digest"):
            rep.err("SR-V2", "finding %s is observed but run %s has no content digest; "
                    "use source unknown or inferred" % (f["id"], run["run_id"]))
    # SR-V3 Pass records, SR-V4 independence. A record bound to a tool run must agree with
    # that run's own result, and a tool run has at most one record (R10).
    per_run = {}
    for r in records:
        if r.get("run_id") in byrun:
            per_run.setdefault(r["run_id"], []).append(r["record_id"])
            run = byrun[r["run_id"]]
            want = {"scanner": "scan", "probe": "probe"}[run["kind"]]
            if r["kind"] != want:
                rep.err("SR-V3", "record %s kind %s does not match run kind %s" % (r["record_id"], r["kind"], run["kind"]))
            elif run["kind"] == "probe":
                expected = probe_record_result(run["probe_result"])
                if r["result"] != expected:
                    rep.err("SR-V3", "record %s says %s but probe run %s gives %s" % (r["record_id"], r["result"],
                                                                                    run["run_id"], expected))
            elif r["result"] == "Pass" and doc["coverage"]["status"] != "complete":
                rep.err("SR-V3", "record %s says Pass but scanner coverage is %s" % (r["record_id"], doc["coverage"]["status"]))
    for rid, recs in per_run.items():
        if len(recs) > 1:
            rep.err("SR-V3", "run %s has more than one record (%s); tool results cannot be restated" % (rid, ", ".join(recs)))
    for r in records:
        if r.get("run_id") and r["run_id"] not in byrun:
            rep.err("SR-V3", "record %s names unknown run" % r["record_id"])
        if r["result"] == "Pass":
            run = byrun.get(r.get("run_id"))
            if run is None:
                rep.err("SR-V3", "Pass record %s has no existing run" % r["record_id"])
            elif r["kind"] in ("scan", "probe") and run["kind"] != {"scan": "scanner", "probe": "probe"}[r["kind"]]:
                rep.err("SR-V3", "record %s kind %s does not match run kind %s" % (r["record_id"], r["kind"], run["kind"]))
        ind, mk, vf = r["independence"], r["maker"], r.get("verifier") or {}
        if ind == "separate_role_same_session" and (vf.get("session") != mk["session"] or vf.get("role") == mk["role"]):
            rep.err("SR-V4", "record %s claims a separate role in the same session but session or role does not match the claim" % r["record_id"])
        if ind == "separate_session" and vf.get("session") == mk["session"]:
            rep.err("SR-V4", "record %s claims a separate session but the verifier names the maker's session" % r["record_id"])
        if ind in ("human", "qualified_human") and not vf.get("person"):
            rep.err("SR-V4", "record %s claims human review without a named person" % r["record_id"])
    # SR-V5 summary.
    counts = {}
    for f in findings:
        counts[f["severity"]] = counts.get(f["severity"], 0) + 1
    for sev, n in doc["summary"].items():
        if counts.get(sev, 0) != n:
            rep.err("SR-V5", "summary %s is %s but findings give %s" % (sev, n, counts.get(sev, 0)))
    # SR-V6 ledger reconciliation.
    cov = doc["coverage"]
    tally = dict.fromkeys(CLASSES, 0)
    for e in cov.get("entries", []):
        tally[e["class"]] += 1
    if cov["status"] != "not_examined":
        for k in CLASSES:
            if cov["counts"].get(k) != tally[k]:
                rep.err("SR-V6", "count %s is %s but the ledger has %s entries" % (k, cov["counts"].get(k), tally[k]))
        incomplete = cov["counts"].get("unreadable") or cov.get("changed_during_scan") or cov.get("limits_reached")
        if cov["status"] == "complete" and incomplete:
            rep.err("SR-V6", "coverage complete with unreadable, changed or limited entries")
        if cov["status"] == "partial" and not incomplete:
            rep.err("SR-V6", "coverage partial without a recorded cause")
    # SR-V7 embedded probe identity, and probe semantics.
    for r in runs:
        if r["kind"] != "probe":
            continue
        pr = r["probe_result"]
        if (pr["run"]["run_id"], pr["run"]["tool_version"], pr["run"]["time"]) != (r["run_id"], r["tool"]["version"], r["time"]):
            rep.err("SR-V7", "probe run %s does not match its embedded probe result identity" % r["run_id"])
        sub = Report()
        check_probe(pr, sub, prefix="run %s " % r["run_id"])
        rep.errors.extend(sub.errors)
    # SR-V8 approvals: binding, single use, no replay.
    used_targets = {}
    for a in approvals:
        if a["state"] != "used":
            continue
        ub = a["used_by"]
        key = (ub["kind"], ub["id"])
        target = {"run": byrun, "change": bych, "record": byrec}[ub["kind"]].get(ub["id"])
        if target is None:
            rep.err("SR-V8", "approval %s used by unknown %s %s" % (a["id"], ub["kind"], ub["id"]))
            continue
        if key in used_targets:
            rep.err("SR-V8", "approvals %s and %s both claim %s %s" % (used_targets[key], a["id"], *key))
        used_targets[key] = a["id"]
        # The approval's class must match what it was used for (R10).
        fits = {"probe": ub["kind"] == "run" and target.get("kind") == "probe",
                "change_set": ub["kind"] == "change",
                "command": ub["kind"] == "record" and target.get("kind") in ("test", "rollback", "verification", "other")
                and not target.get("run_id"),
                "publish": ub["kind"] == "record" and target.get("kind") in ("review", "other") and not target.get("run_id"),
                "scratch": ub["kind"] == "record" and not target.get("run_id")}[a["class"]]
        if not fits:
            rep.err("SR-V8", "approval %s (%s) cannot be used by %s %s" % (a["id"], a["class"], ub["kind"], ub["id"]))
    links = []
    for r in runs:
        if r.get("approval_id"):
            links.append(("run", r["run_id"], r["approval_id"]))
        elif r["kind"] == "probe":
            rep.err("SR-V8", "probe run %s names no approval" % r["run_id"])
    for c in changes:
        if c.get("approval_id"):
            links.append(("change", c["change_id"], c["approval_id"]))
        elif c["class"] != "C4":
            rep.err("SR-V8", "change %s names no change-set approval" % c["change_id"])
    for kind, oid, aid in links:
        a = byap.get(aid)
        if a is None:
            rep.err("SR-V8", "%s %s names unknown approval %s" % (kind, oid, aid))
            continue
        if a["state"] != "used" or a["used_by"] != {"kind": kind, "id": oid}:
            rep.err("SR-V8", "%s %s relies on approval %s that is not used by it (stale, unused or replayed)" % (kind, oid, aid))
            continue
        if kind == "run":
            run = byrun[oid]
            if a["class"] != "probe":
                rep.err("SR-V8", "probe run %s needs a probe approval" % oid)
            else:
                t = run["probe_result"].get("target") or {}
                if a["scope"]["target"] != "%s:%s" % (t.get("host"), t.get("port")):
                    rep.err("SR-V8", "probe run %s target is outside approval %s scope" % (oid, aid))
        else:
            ch = bych[oid]
            if a["class"] != "change_set":
                rep.err("SR-V8", "change %s needs a change_set approval" % oid)
                continue
            if a["session"] != ch["session"]:
                rep.err("SR-V8", "change %s session differs from approval %s session" % (oid, aid))
            if a.get("revision") != ch["pre_revision"] and a.get("content_digest") != ch["pre_revision"]:
                rep.err("SR-V8", "approval %s was granted for a different pre-action revision than change %s" % (aid, oid))
            allowed = {p["path"] for p in a["scope"]["paths"]}
            if not set(ch["paths"]) <= allowed:
                rep.err("SR-V8", "change %s touches paths outside approval %s" % (oid, aid))
    # SR-V9 change completion.
    for c in changes:
        recs = [r for r in records if r.get("change_id") == c["change_id"]]
        for r in recs:
            if c["class"] != "C4" and c["post_revision"] and r["evidence_revision"] != c["post_revision"]:
                rep.err("SR-V9", "record %s is for evidence %s, not change %s revision %s"
                        % (r["record_id"], r["evidence_revision"], c["change_id"], c["post_revision"]))
        for r in records:
            if r.get("change_id") and r["change_id"] not in bych:
                rep.err("SR-V9", "record %s names unknown change" % r["record_id"])
        if c["status"] != "complete":
            continue

        def has(kind, pred=lambda r: True):
            return any(r["kind"] == kind and r["result"] == "Pass" and pred(r) for r in recs)
        if any(r["kind"] == "test" and r["result"] == "Fail" for r in recs):
            rep.err("SR-V9", "change %s is complete with a failing test record" % c["change_id"])
        if c["class"] != "C4":
            if not has("test"):
                rep.err("SR-V9", "change %s is complete without a passing test record" % c["change_id"])
            if not has("verification", lambda r: r["independence"] != "none"):
                rep.err("SR-V9", "change %s is complete without independent verification" % c["change_id"])
        if c["class"] in ("C3", "C4"):
            if not has("rollback"):
                rep.err("SR-V9", "change %s is complete without a passing rollback record" % c["change_id"])
            if not has("review", lambda r: r["independence"] == "qualified_human"):
                rep.err("SR-V9", "change %s is complete without qualified human review" % c["change_id"])
        if c["class"] == "C4" and not (c.get("outcome") or {}).get("recorded_by_person"):
            rep.err("SR-V9", "C4 change %s is complete without a person-recorded outcome" % c["change_id"])
    # SR-V10 unavailable policy snapshot only for learn mode or chat-only.
    asm = doc.get("assessment")
    if asm and asm["policy_snapshot"]["registry_version"] is None and not (asm["mode"] == "learn" or not runs):
        rep.err("SR-V10", "policy snapshot unavailable outside learn mode or chat-only work")
    # SR-V11 profile shape beyond the schema.
    if doc["profile"] == "scanner" and changes:
        rep.err("SR-V11", "scanner profile cannot hold changes")
    # SR-V12 field-aware privacy: path-like fields and seeded canaries.
    fields = []
    for r in runs:
        fields += [("run %s parameter" % r["run_id"], p) for p in r["parameters"]]
    fields += [("record %s artefact" % r["record_id"], r["artefact"]) for r in records if r.get("artefact")]
    fields += [("finding %s path" % f["id"], f["path"]) for f in findings]
    fields += [("ledger path", e["path"]) for e in cov.get("entries", [])]
    fields += [("suppression scope", s["scope"]) for s in doc.get("suppressions", [])]
    for c in changes:
        fields += [("change %s path" % c["change_id"], p) for p in c["paths"]]
    for where, val in fields:
        if ABS_PATH.match(val):
            rep.err("SR-V12", "%s is an absolute path" % where)
    blob = json.dumps(doc)
    for canary in canaries:
        if canary in blob:
            rep.err("SR-V12", "seeded canary value present in the report")


# ---------------------------------------------------------- registry checks

def probe_record_result(pr):
    """The record result a completed probe document supports (shared by the report
    assembler and SR-V3): Pass only when the selected policy is satisfied."""
    if pr.get("status") != "completed":
        return "Not run"
    return {0: "Pass", 1: "Fail", 3: "Partial"}.get(pr["aggregate"]["exit_code"], "Not run")


def check_registry(doc, rep):
    for d in _dup([e["id"] for e in doc["entries"]]):
        rep.err("SR-P1", "duplicate entry id %s" % d)
    for e in doc["entries"]:
        if _date(e["review_by"]) <= _date(e["retrieved"]):
            rep.err("SR-P2", "entry %s review_by is not after retrieved" % e["id"])
        s = e.get("section", "").strip()
        if not s or (s.lower().startswith("not applicable") and len(s) <= len("not applicable:")):
            rep.err("SR-P3", "entry %s needs a section or a not-applicable reason" % e["id"])


# --------------------------------------------------- stdlib structural check

SCHEMA_NAMES = ("legacy-json", "json-v2", "tls-probe", "policy-registry")
BUNDLED_SCHEMAS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "schemas")
_SUPPORTED = {"type", "properties", "const", "required", "enum", "if", "then", "else", "additionalProperties",
              "description", "items", "minimum", "maximum", "allOf", "anyOf", "not", "format", "maxLength",
              "minLength", "minItems", "maxItems", "pattern", "prefixItems", "contains", "minContains",
              "maxContains", "$ref", "$schema", "$id", "title"}
_RFC3339 = re.compile(r"^\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(\.\d+)?([Zz]|[+-]\d{2}:\d{2})$")


def _same(a, b):
    """JSON equality: booleans are not numbers, and 1 equals 1.0."""
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    return type(a) is type(b) and a == b


def _is_type(v, t):
    return {"null": v is None, "boolean": isinstance(v, bool), "object": isinstance(v, dict),
            "array": isinstance(v, list), "string": isinstance(v, str),
            "integer": isinstance(v, int) and not isinstance(v, bool) or (isinstance(v, float) and v.is_integer()),
            "number": isinstance(v, (int, float)) and not isinstance(v, bool)}[t]


def _format_ok(fmt, v):
    if not isinstance(v, str):
        return True
    if fmt == "date-time":
        if not _RFC3339.match(v):
            return False
        try:
            datetime.datetime.fromisoformat(v.replace("Z", "+00:00").replace("z", "+00:00").replace("t", "T"))
        except ValueError:
            return False
        return True
    if fmt == "date":
        try:
            return bool(re.match(r"^\d{4}-\d{2}-\d{2}$", v)) and bool(datetime.date.fromisoformat(v))
        except ValueError:
            return False
    if fmt == "uri":
        return bool(re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:[^\s]+$", v))
    return True


class _Validator:
    def __init__(self, schemas):
        self.schemas = schemas

    def errors(self, inst, sch, path="", out=None, limit=50):
        out = [] if out is None else out
        self._v(inst, sch, path, out, limit)
        return out

    def ok(self, inst, sch):
        return not self._v(inst, sch, "", [], 1)

    def _v(self, inst, sch, path, out, limit):
        if len(out) >= limit:
            return out
        if sch is True or sch == {}:
            return out
        if sch is False:
            out.append("%s: not allowed" % (path or "/"))
            return out
        unknown = set(sch) - _SUPPORTED
        if unknown:
            raise ValueError("unsupported schema keywords %s" % sorted(unknown))
        add = out.append
        if "$ref" in sch:
            name = sch["$ref"].split("/")[-1].replace(".schema.json", "")
            self._v(inst, self.schemas[name], path, out, limit)
        if "type" in sch:
            types = sch["type"] if isinstance(sch["type"], list) else [sch["type"]]
            if not any(_is_type(inst, t) for t in types):
                add("%s: expected %s" % (path or "/", "/".join(types)))
                return out
        if "const" in sch and not _same(inst, sch["const"]):
            add("%s: must be %s" % (path or "/", json.dumps(sch["const"])))
        if "enum" in sch and not any(_same(inst, e) for e in sch["enum"]):
            add("%s: not one of the allowed values" % (path or "/"))
        if "format" in sch and not _format_ok(sch["format"], inst):
            add("%s: not a valid %s" % (path or "/", sch["format"]))
        if isinstance(inst, str):
            if "minLength" in sch and len(inst) < sch["minLength"]:
                add("%s: shorter than %d" % (path or "/", sch["minLength"]))
            if "maxLength" in sch and len(inst) > sch["maxLength"]:
                add("%s: longer than %d" % (path or "/", sch["maxLength"]))
            if "pattern" in sch and not re.search(sch["pattern"], inst):
                add("%s: does not match the required pattern" % (path or "/"))
        if _is_type(inst, "number"):
            if "minimum" in sch and inst < sch["minimum"]:
                add("%s: below %s" % (path or "/", sch["minimum"]))
            if "maximum" in sch and inst > sch["maximum"]:
                add("%s: above %s" % (path or "/", sch["maximum"]))
        if isinstance(inst, dict):
            for k in sch.get("required", []):
                if k not in inst:
                    add("%s: missing required %s" % (path or "/", k))
            props = sch.get("properties", {})
            for k, v in inst.items():
                if k in props:
                    self._v(v, props[k], "%s/%s" % (path, k), out, limit)
                elif "additionalProperties" in sch:
                    ap = sch["additionalProperties"]
                    if ap is False:
                        add("%s: unexpected property %s" % (path or "/", k))
                    else:
                        self._v(v, ap, "%s/%s" % (path, k), out, limit)
        if isinstance(inst, list):
            if "minItems" in sch and len(inst) < sch["minItems"]:
                add("%s: fewer than %d items" % (path or "/", sch["minItems"]))
            if "maxItems" in sch and len(inst) > sch["maxItems"]:
                add("%s: more than %d items" % (path or "/", sch["maxItems"]))
            prefix = sch.get("prefixItems", [])
            for i, item in enumerate(inst):
                if i < len(prefix):
                    self._v(item, prefix[i], "%s/%d" % (path, i), out, limit)
                elif "items" in sch:
                    self._v(item, sch["items"], "%s/%d" % (path, i), out, limit)
            if "contains" in sch:
                n = sum(1 for item in inst if self.ok(item, sch["contains"]))
                lo, hi = sch.get("minContains", 1), sch.get("maxContains")
                if n < lo or (hi is not None and n > hi):
                    add("%s: contains %d matching items (allowed %s to %s)" % (path or "/", n, lo, hi if hi is not None else "any"))
        for sub in sch.get("allOf", []):
            self._v(inst, sub, path, out, limit)
        if "anyOf" in sch and not any(self.ok(inst, sub) for sub in sch["anyOf"]):
            add("%s: matches none of the allowed forms" % (path or "/"))
        if "not" in sch and self.ok(inst, sch["not"]):
            add("%s: matches a forbidden form" % (path or "/"))
        if "if" in sch:
            if self.ok(inst, sch["if"]):
                if "then" in sch:
                    self._v(inst, sch["then"], path, out, limit)
            elif "else" in sch:
                self._v(inst, sch["else"], path, out, limit)
        return out


def load_schemas(schema_dir=None):
    d = schema_dir or BUNDLED_SCHEMAS
    return {n: load_json(os.path.join(d, n + ".schema.json")) for n in SCHEMA_NAMES}


def structural_errors(doc, kind=None, schemas=None):
    """Structural validation against the frozen schemas, standard library only (R09).
    Returns a list of "SCHEMA <path>: <problem>" strings; empty when the document is valid."""
    kind = kind or kind_of(doc)
    if kind is None:
        return ["SCHEMA /: unrecognised document"]
    schemas = schemas or load_schemas()
    return ["SCHEMA " + e for e in _Validator(schemas).errors(doc, schemas[kind])]


def full_check(doc, kind=None, canaries=()):
    """Structure first; semantic rules only on a structurally valid document."""
    errs = structural_errors(doc, kind)
    if errs:
        return kind or kind_of(doc), errs
    return check(doc, canaries)


# ------------------------------------------------------------------- driver

def kind_of(doc):
    if doc.get("schema_version") == "2.0":
        return "json-v2"
    if "offers" in doc:
        return "tls-probe"
    if "entries" in doc and "registry_version" in doc:
        return "policy-registry"
    if set(doc) == {"version", "root", "stats", "summary", "findings"}:
        return "legacy-json"
    return None


def check(doc, canaries=()):
    rep = Report()
    k = kind_of(doc)
    try:
        if k == "json-v2":
            check_v2(doc, rep, canaries)
        elif k == "tls-probe":
            check_probe(doc, rep)
        elif k == "policy-registry":
            check_registry(doc, rep)
        elif k is None:
            rep.err("KIND", "unrecognised document")
    except (KeyError, TypeError, IndexError, AttributeError, ValueError) as exc:
        # The semantic layer assumes a structurally valid document.
        rep.err("STRUCTURE", "semantic checks stopped on a structurally invalid document (%r)" % (exc,))
    return k, rep.errors


def schema_errors(schema_dir, doc, kind):
    from jsonschema import Draft202012Validator, FormatChecker
    from referencing import Registry, Resource
    names = ["legacy-json", "json-v2", "tls-probe", "policy-registry"]
    schemas = {n: load_json(os.path.join(schema_dir, n + ".schema.json")) for n in names}
    res = [(s["$id"], Resource.from_contents(s)) for s in schemas.values()]
    res.append(("tls-probe.schema.json", Resource.from_contents(schemas["tls-probe"])))
    v = Draft202012Validator(schemas[kind], registry=Registry().with_resources(res), format_checker=FormatChecker())
    return ["SCHEMA %s: %s" % ("/".join(map(str, e.absolute_path)), e.message[:160]) for e in v.iter_errors(doc)]


SAMPLE = {
    "authenticated_hybrid": {"outcome": "authenticated", "peer_response": "yes", "tls_version": "TLSv1.3", "negotiated_group": "X25519MLKEM768", "chain_verified": True, "identity_verified": True},
    "authenticated_classical_1.3": {"outcome": "authenticated", "peer_response": "yes", "tls_version": "TLSv1.3", "negotiated_group": "X25519", "chain_verified": True, "identity_verified": True},
    "authenticated_classical_1.2": {"outcome": "authenticated", "peer_response": "yes", "tls_version": "TLSv1.2", "negotiated_group": "P-256", "chain_verified": True, "identity_verified": True},
    "indeterminate_peer_yes": {"outcome": "indeterminate", "peer_response": "yes"},
    "indeterminate_peer_unknown": {"outcome": "indeterminate", "peer_response": "unknown"},
    "negotiation_refused": {"outcome": "negotiation_refused", "peer_response": "yes"},
    "trust_failure": {"outcome": "trust_failure", "peer_response": "yes"},
    "identity_failure": {"outcome": "identity_failure", "peer_response": "yes"},
    "protocol_below_minimum": {"outcome": "protocol_below_minimum", "peer_response": "yes"},
    "transport_failure": {"outcome": "transport_failure", "peer_response": "no"},
    "not_run_deadline": {"outcome": "not_run", "peer_response": "no"},
}
PARTITIONS = {
    "default": ["authenticated_hybrid", "authenticated_classical_1.3", "authenticated_classical_1.2",
                "indeterminate_peer_yes", "indeterminate_peer_unknown", "negotiation_refused", "trust_failure",
                "identity_failure", "protocol_below_minimum", "transport_failure", "not_run_deadline"],
    "hybrid_only": ["authenticated_hybrid", "indeterminate_peer_yes", "indeterminate_peer_unknown",
                    "negotiation_refused", "trust_failure", "identity_failure", "protocol_below_minimum",
                    "transport_failure", "not_run_deadline"],
    "classical_only": ["authenticated_classical_1.3", "authenticated_classical_1.2", "indeterminate_peer_yes",
                       "indeterminate_peer_unknown", "negotiation_refused", "trust_failure", "identity_failure",
                       "protocol_below_minimum", "transport_failure", "not_run_deadline"],
}


def truth_table(out):
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["default", "hybrid_only", "classical_only", "transitional_exit", "transitional_reasons",
                "strict_exit", "strict_reasons"])
    n = 0
    for d, h, c in itertools.product(PARTITIONS["default"], PARTITIONS["hybrid_only"], PARTITIONS["classical_only"]):
        offers = {"default": SAMPLE[d], "hybrid_only": SAMPLE[h], "classical_only": SAMPLE[c]}
        row = [d, h, c]
        for pol in ("transitional", "strict"):
            _, _, code, keys = evaluate(offers, pol)
            row += [code, " ".join(keys)]
        w.writerow(row)
        n += 1
    return n


def main(argv):
    if argv[:1] == ["--truth-table"]:
        truth_table(sys.stdout)
        return 0
    schema_dir = None
    if argv[:1] == ["--schemas"]:
        schema_dir, argv = argv[1], argv[2:]
    bad = 0
    for path in argv:
        doc = load_json(path)
        kind, errs = check(doc)
        errs = (structural_errors(doc, kind) if kind else []) + errs
        if schema_dir and kind:
            errs = schema_errors(schema_dir, doc, kind) + errs
        print("%s %s %s" % ("FAIL" if errs else "OK  ", kind, path))
        for e in errs:
            print("     " + e)
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
