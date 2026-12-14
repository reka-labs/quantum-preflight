#!/usr/bin/env python3
# pqc-scan: ignore-file
"""qp_report.py - assemble and render a Quantum Preflight assessment report.

Part of the Quantum Preflight agent skill (derived from the `quantum-safe` skill). Python 3.9+, standard library only. Read-only
except for the --out file you name.

assemble   Combine one scanner json-v2 document (optional), any number of probe JSON
           documents, and the skill's own assessment data (meta JSON) into one
           json-v2 `assessment` report. Nothing is invented: runs, coverage, findings
           and probe results are copied as produced; one evidence record is added per
           probe run. The result is checked with qp_contract before it is written.
           With a policy registry (the bundled one by default), every policy_refs entry
           is checked: a missing, draft, superseded or out-of-date entry gives a warning
           and a limitation labelling that finding "not supported by current policy".
policy     Check the policy registry against a date: list entries that cannot support a
           recommendation (draft, superseded or past review_by); exit 1 when any entry is
           past review_by.
render     Write a Markdown summary of an assessment report (coverage, TLS results,
           evidence records, risks, limitations) for QUANTUM_SAFE.md.

Usage
  qp_report.py assemble --meta META.json [--scan SCAN.json] [--probe PROBE.json ...] [--out FILE]
                       [--registry REGISTRY.json] [--as-of YYYY-MM-DD]
  qp_report.py policy [--registry REGISTRY.json] [--as-of YYYY-MM-DD]
  qp_report.py render REPORT.json

meta JSON (written by the assistant):
  {"assessment": {...}, "capabilities": [...], "approvals": [...], "records": [...],
   "changes": [...], "session": "s1", "probe_approvals": {"<probe run_id>": "<approval id>"},
   "annotations": {"<finding id>": {"tier": "Q1", "owner": {"kind": "self"},
                                    "disposition": "hybrid", "policy_refs": ["nist-ir-8547"]}},
   "context_confirmations": {"<finding id>": "<review or verification record id>"}}
  Annotations add only those four fields to existing findings; scanner fields are never changed.
  Tier and disposition must fit QALIS section 6: Q0 migrate (broken now only), Q1 hybrid or
  migrate, Q2 migrate or agile-wait, Q3 agile-wait, Q4 leave (only with a context
  confirmation); a tier always needs a disposition and a disposition always needs a tier; an external owner keeps its tier with
  disposition external, and only an external owner may have it.
  records: meta may not add scan or probe records. Test, verification, rollback and review
  records may cite a run of this report (run_id) as their evidence, if not dated before it. A migration
  decision (migrate, hybrid, agile-wait) without a current policy reference is labelled
  "not supported by current policy". meta's policy_snapshot must match the registry used.

Exit codes
  0  report assembled (or rendered) and the contract checks pass
  1  the inputs do not form a valid report; the reasons are printed on stderr
  2  usage error or unreadable input
"""
import argparse
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qp_contract  # noqa: E402

PROBE_RESULT = {0: ("Pass", None), 1: ("Fail", "policy not satisfied"),
                3: ("Partial", "no primary offer reached the server; this is not proof it is down")}


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def probe_run(doc, approval_id):
    params = ["<target>", "--policy", doc["policy"], "--format", "json"]
    if doc["trust"]["kind"] == "ca_file":
        params += ["--ca-file", "<ca-file>"]
    if doc["offers"][3]["outcome"] != "not_run" or doc["offers"][3].get("reason") != "not selected":
        params.append("--also-p384")
    run = {"run_id": doc["run"]["run_id"], "kind": "probe", "tool": {"name": "check_tls", "version": doc["run"]["tool_version"]},
           "time": doc["run"]["time"], "parameters": params, "probe_result": doc}
    if approval_id:
        run["approval_id"] = approval_id
    return run


def probe_record(doc, session):
    code = doc["aggregate"]["exit_code"]
    result, reason = PROBE_RESULT.get(code, ("Not run", "probe did not complete"))
    assert result == qp_contract.probe_record_result(doc)
    rec = {"record_id": "rec-" + doc["run"]["run_id"], "kind": "probe",
           "check": "TLS policy {} on {}:{}".format(doc["policy"], doc["target"]["host"], doc["target"]["port"]),
           "run_id": doc["run"]["run_id"], "time": doc["run"]["time"], "level": "E1", "proves": "environment",
           "maker": {"role": "probe", "session": session}, "independence": "none", "result": result,
           "artefact": "probe:" + doc["run"]["run_id"]}
    if reason:
        rec["reason"] = reason
    return rec


DEFAULT_REGISTRY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references",
                                "policy-registry.json")
ANNOTATION_KEYS = ("tier", "owner", "disposition", "policy_refs")
NOT_SUPPORTED = "not supported by current policy"


def entry_problems(registry, as_of):
    """Map entry ID to a problem string for entries that cannot support a recommendation."""
    out = {}
    for e in registry.get("entries", []):
        if e.get("status") != "current":
            out[e["id"]] = "entry {} is {}".format(e["id"], e.get("status"))
        elif e.get("review_by", "") < as_of:
            out[e["id"]] = "entry {} was due for review on {}".format(e["id"], e["review_by"])
    return out


DECISIONS = ("migrate", "hybrid", "agile-wait")  # migration decisions: policy-dependent (R14)


def policy_labels(findings, registry, as_of):
    """Return (warnings, limitations) for findings whose policy references are not current.
    A raw scanner observation needs no reference. A migration decision (an annotated
    disposition of migrate, hybrid or agile-wait) is policy-dependent: without a current
    reference it is labelled "not supported by current policy" (R14)."""
    ids = {e["id"] for e in registry.get("entries", [])}
    problems = entry_problems(registry, as_of)
    warnings, limits = [], []
    for f in findings:
        if f.get("disposition") in DECISIONS and not f.get("policy_refs"):
            why = "decision {} cites no policy entry".format(f["disposition"])
            warnings.append("finding {}: {}".format(f["id"], why))
            limits.append("Finding {}: {} ({}).".format(f["id"], NOT_SUPPORTED, why))
        for ref in f.get("policy_refs", []):
            why = "entry {} is not in registry {}".format(ref, registry.get("registry_version")) if ref not in ids \
                else problems.get(ref)
            if why:
                warnings.append("finding {} cites {}: {}".format(f["id"], ref, why))
                limits.append("Finding {}: {} ({}).".format(f["id"], NOT_SUPPORTED, why))
    return warnings, limits


TIER_DISPOSITIONS = {"Q0": ("migrate",), "Q1": ("hybrid", "migrate"), "Q2": ("migrate", "agile-wait"),
                     "Q3": ("agile-wait",), "Q4": ("leave",)}
BROKEN_NOW = frozenset({"weak-hash-md5", "weak-hash-sha1", "weak-cipher-des", "weak-cipher-rc4", "ecb-mode",
                        "cbc-unauthenticated", "legacy-tls", "jwt-alg-none", "ssh-dss", "insecure-random",
                        "private-key-inline", "prestandard-pq"})


def check_tiers(findings, confirmations, records):
    """QALIS section 6 (R12): a tiered finding has a disposition that fits its tier, and a disposition needs a tier; an
    external owner keeps its tier and always has disposition external, and only an external
    owner may have it; Q0 means broken now; Q4 (leave) needs a recorded context confirmation;
    a reference to an algorithm is never treated as verified readiness. A finding with no
    tier, disposition or owner is an unclassified observation and is left as it is."""
    recs = {r["record_id"]: r for r in records}
    for f in findings:
        tier, disp, owner = f.get("tier"), f.get("disposition"), (f.get("owner") or {}).get("kind")
        if not (tier or disp or owner):
            continue
        fid = f["id"]
        if disp and not tier:  # D-R12b: a disposition is chosen by tier; an external owner keeps its real tier
            raise ValueError("finding {}: disposition {} needs a tier".format(fid, disp))
        if owner == "external":
            if disp != "external":
                raise ValueError("finding {}: an external owner needs disposition external (got {})".format(
                    fid, disp or "none"))
        elif disp == "external":
            raise ValueError("finding {}: disposition external needs an external owner".format(fid))
        elif tier and not disp:
            raise ValueError("finding {}: tier {} needs a disposition".format(fid, tier))
        elif tier and disp not in TIER_DISPOSITIONS[tier]:
            raise ValueError("finding {}: disposition {} does not fit tier {}".format(fid, disp, tier))
        observed = f.get("source") == "observed"
        if tier == "Q0" and observed and f["rule"] not in BROKEN_NOW:
            raise ValueError("finding {}: Q0 means broken now, and {} is not".format(fid, f["rule"]))
        if f.get("rule") == "pq-present" and tier in ("Q0", "Q4"):
            raise ValueError("finding {}: a reference to a post-quantum algorithm is not verified readiness".format(fid))
        if tier == "Q4" or disp == "leave":
            rid = confirmations.get(fid)
            if not rid or rid not in recs or recs[rid]["kind"] not in ("review", "verification"):
                raise ValueError("finding {}: Q4 or leave needs a recorded context confirmation "
                                 "(context_confirmations -> a review or verification record)".format(fid))


EVIDENCE_KINDS = ("test", "verification", "rollback", "review")  # may cite the run that produced their evidence


_TIME = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d+))?(Z|[+-]\d\d:\d\d)$")


def _when(value, what):
    """An RFC 3339 date-time as an aware datetime (any fraction length, Python 3.9 too)."""
    m = _TIME.match(str(value))
    if not m:
        raise ValueError("{} has an unreadable time {}".format(what, value))
    base = datetime.datetime.fromisoformat(m.group(1) + ("+00:00" if m.group(3) == "Z" else m.group(3)))
    return base + datetime.timedelta(microseconds=int((m.group(2) or "0")[:6].ljust(6, "0")))


def check_meta_records(meta_records, runs):
    """R10. Tool results come only from tool documents: metadata may not add a scan or probe
    record, so it cannot invent, restate or override one. Evidence records (test,
    verification, rollback, review) may cite the run that produced their evidence: the run
    must be one of this report's runs, and the record cannot predate it. Change, revision
    and approval consistency is checked by the contract on the assembled report."""
    byrun = {r["run_id"]: r for r in runs}
    for r in meta_records:
        rid, kind = r.get("record_id"), r.get("kind")
        if kind in ("scan", "probe"):
            raise ValueError("record {} is a {} record; scan and probe records come only from the scanner and "
                             "probe documents".format(rid, kind))
        if not r.get("run_id"):
            continue
        run = byrun.get(r["run_id"])
        if run is None:
            raise ValueError("record {} cites run {}, which is not one of this report's runs".format(rid, r["run_id"]))
        if kind not in EVIDENCE_KINDS:
            raise ValueError("record {} of kind {} cites run {}; only {} records may cite a tool run".format(
                rid, kind, r["run_id"], ", ".join(EVIDENCE_KINDS)))
        if _when(r.get("time"), "record " + str(rid)) < _when(run.get("time"), "run " + run["run_id"]):
            raise ValueError("record {} predates run {}, which it cites as evidence".format(rid, r["run_id"]))


def annotate(findings, annotations):
    by_id = {f["id"]: f for f in findings}
    for fid, ann in annotations.items():
        if fid not in by_id:
            raise ValueError("annotation for unknown finding {}".format(fid))
        extra = set(ann) - set(ANNOTATION_KEYS)
        if extra:
            raise ValueError("annotation for {} may set only {}; got {}".format(fid, ", ".join(ANNOTATION_KEYS),
                                                                           ", ".join(sorted(extra))))
        by_id[fid].update(ann)


def assemble(meta, scan=None, probes=(), registry=None, as_of=None, warnings=None):
    """Build the assessment report. Policy warnings, if any, are appended to `warnings`."""
    session = meta.get("session", "session-1")
    runs, records = [], []
    if scan is not None:
        if scan.get("profile") != "scanner" or len(scan.get("runs", [])) != 1:
            raise ValueError("--scan must be one scanner json-v2 document (pqc_scan.py --format json-v2)")
        runs.append(scan["runs"][0])
        records += scan.get("records", [])
        coverage, findings, suppressions = scan["coverage"], scan["findings"], scan["suppressions"]
    else:
        coverage = {"status": "not_examined", "counts": {k: 0 for k in qp_contract.CLASSES}, "changed_during_scan": False}
        findings, suppressions = [], []
    approvals_for = meta.get("probe_approvals", {})
    for doc in probes:
        if doc.get("status") != "completed":
            raise ValueError("probe run {} did not complete ({}); record it as a limitation instead".format(
                doc.get("run", {}).get("run_id"), (doc.get("error") or {}).get("reason", "error")))
        runs.append(probe_run(doc, approvals_for.get(doc["run"]["run_id"])))
        records.append(probe_record(doc, session))
    check_meta_records(meta.get("records", []), runs)
    # The assistant may add inferred or user-reported findings; observed ones come only from runs.
    findings = [dict(f) for f in findings] + [f for f in meta.get("findings", []) if f.get("source") != "observed"]
    annotate(findings, meta.get("annotations", {}))
    check_tiers(findings, meta.get("context_confirmations", {}), meta.get("records", []))
    if registry is not None:
        snap = meta["assessment"].get("policy_snapshot") or {}
        if snap.get("registry_version") is not None and (snap.get("registry_version"), snap.get("reviewed")) != (
                registry.get("registry_version"), registry.get("reviewed")):
            raise ValueError("policy_snapshot {} does not match the registry used ({}, reviewed {})".format(
                snap.get("registry_version"), registry.get("registry_version"), registry.get("reviewed")))
        found, limits = policy_labels(findings, registry, as_of or datetime.date.today().isoformat())
        if limits:
            meta = dict(meta, assessment=dict(meta["assessment"],
                                              limitations=list(meta["assessment"].get("limitations", [])) + limits))
        if warnings is not None:
            warnings.extend(found)
    report = {"schema_version": "2.0", "profile": "assessment", "runs": runs, "coverage": coverage,
              "suppressions": suppressions, "findings": findings,
              "records": records + meta.get("records", []), "assessment": meta["assessment"],
              "capabilities": meta.get("capabilities", [])}
    if meta.get("approvals"):
        report["approvals"] = meta["approvals"]
    if meta.get("changes"):
        report["changes"] = meta["changes"]
    counts = {s: 0 for s in ("critical", "high", "medium", "low", "info")}
    for f in report["findings"]:
        counts[f["severity"]] += 1
    report["summary"] = counts  # always recomputed from the findings (SR-V5)
    return report


def policy_report(registry, as_of):
    """Exit status 1 only when an entry is past review_by (the registry needs a person to
    re-check sources). Draft and superseded entries are listed: they cannot support a
    recommendation, but recording them is correct (for example, a standard not yet final)."""
    problems = entry_problems(registry, as_of)
    overdue = [e["id"] for e in registry.get("entries", []) if e.get("review_by", "") < as_of]
    lines = ["Registry {} (reviewed {}), checked against {}: {} entries, {} past review, {} cannot support a "
             "recommendation.".format(registry.get("registry_version"), registry.get("reviewed"), as_of,
                                      len(registry.get("entries", [])), len(overdue), len(problems))]
    lines += ["- {}: {}".format(k, v) for k, v in sorted(problems.items())]
    return lines, bool(overdue)


def _md(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def render(report):
    a = report["assessment"]
    cov = report["coverage"]
    c = cov["counts"]
    out = ["## Assessment record", "",
           "Mode: {} · Intensity: {} · Policy registry: {}".format(
               a["mode"], a["intensity"], a["policy_snapshot"]["registry_version"] or
               "unavailable ({})".format(a["policy_snapshot"].get("unavailable_reason", "no reason given"))), "",
           "### Coverage", "",
           "Status: **{}** · examined {} · header inspected {} · skipped {} · suppressed {} · unreadable {} · "
           "links not followed {} · excluded subtrees {}".format(cov["status"], c["examined"], c["header_inspected"],
                                                               c["skipped"], c["suppressed"], c["unreadable"],
                                                               c["link_not_followed"], c["excluded_subtree"]), ""]
    caps = report.get("capabilities", [])
    out += ["### What could be done here", ""]
    if caps:
        out += ["| Capability | State | Scope | Evidence |", "|---|---|---|---|"]
        out += ["| {} | {} | {} | {} |".format(c["flag"], c["state"], _md(c["scope"]), _md(c["evidence"])) for c in caps]
    else:
        out.append("No capabilities were checked (learn mode, or none recorded).")
    out.append("")
    sup = report.get("suppressions", [])
    out += ["### Suppressions", ""]
    if sup:
        out += ["Suppression is not risk acceptance.", "", "| Scope | Source | Reason | Owner | Expiry |", "|---|---|---|---|---|"]
        out += ["| {} | {} | {} | {} | {} |".format(_md(x["scope"]), x["source"], _md(x.get("reason") or "not given"),
                                                 _md(x["owner"]), _md(x["expiry"])) for x in sup]
    else:
        out.append("None.")
    out.append("")
    if cov["status"] == "not_examined":
        out += ["No repository content was examined in this assessment. Findings come from what was supplied or reported.", ""]
    probes = [r for r in report["runs"] if r["kind"] == "probe"]
    if probes:
        out += ["### TLS checks", ""]
        for r in probes:
            d = r["probe_result"]
            out += ["`{}:{}` · policy {} · trust {} · exit {}".format(d["target"]["host"], d["target"]["port"], d["policy"],
                                                                      d["trust"]["kind"], d["aggregate"]["exit_code"]), "",
                    "| Offer | Outcome | TLS | Group | Note |", "|---|---|---|---|---|"]
            for o in d["offers"]:
                out.append("| {} | {} | {} | {} | {} |".format(o["offer"], o["outcome"], o.get("tls_version") or "",
                                                              o.get("negotiated_group") or "", _md(o.get("reason", ""))))
            out += [""] + ["- " + _md(x) for x in d["aggregate"]["reasons"]] + [""]
    out += ["### Evidence records", "", "| Record | Kind | Check | Result | Level | Independence |", "|---|---|---|---|---|---|"]
    for r in report["records"]:
        out.append("| {} | {} | {} | {} | {} | {} |".format(r["record_id"], r["kind"], _md(r["check"]), r["result"],
                                                           r["level"], r["independence"]))
    out.append("")
    if a.get("risks"):
        out += ["### Risk decisions", "", "| Risk | Owner role | Decision | Reason | Review by |", "|---|---|---|---|---|"]
        for r in a["risks"]:
            out.append("| {} | {} | {} | {} | {} |".format(r["id"], _md(r["owner_role"]), r["decision"], _md(r["reason"]),
                                                          r["review_date"]))
        out.append("")
    out += ["### Limitations", ""] + ["- " + _md(x) for x in a.get("limitations", [])] + [
        "- Protections enforced by tools: " + (", ".join(a["protections"]["enforced"]) or "none"),
        "- Protections that are advisory (depend on the assistant and host): " + (", ".join(a["protections"]["advisory"]) or "none"), ""]
    return "\n".join(out) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description="Assemble or render a Quantum Preflight assessment report.")
    sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("assemble")
    a.add_argument("--meta", required=True)
    a.add_argument("--scan")
    a.add_argument("--probe", action="append", default=[])
    a.add_argument("--out")
    a.add_argument("--registry", default=DEFAULT_REGISTRY)
    a.add_argument("--as-of")
    pol = sub.add_parser("policy")
    pol.add_argument("--registry", default=DEFAULT_REGISTRY)
    pol.add_argument("--as-of")
    r = sub.add_parser("render")
    r.add_argument("report")
    args = p.parse_args(argv)
    if not args.cmd:
        p.print_usage(sys.stderr)
        return 2
    as_of = getattr(args, "as_of", None) or datetime.date.today().isoformat()
    if getattr(args, "as_of", None):
        try:
            datetime.date.fromisoformat(args.as_of)
        except ValueError:
            sys.stderr.write("error: --as-of must be a date in the form YYYY-MM-DD\n")
            return 2
    warnings = []
    try:
        if args.cmd == "policy":
            registry = _load(args.registry)
            _, errors = qp_contract.check(registry)
            if errors:
                for e in errors:
                    sys.stderr.write("invalid: {}\n".format(qp_contract_clean(e)))
                return 1
            lines, stale = policy_report(registry, as_of)
            sys.stdout.write("\n".join(lines) + "\n")
            return 1 if stale else 0
        if args.cmd == "assemble":
            registry = _load(args.registry) if args.registry else None
            scan = _load(args.scan) if args.scan else None
            probes = [_load(x) for x in args.probe]
            # Inputs are validated (structure, then semantics) before they are combined (R09).
            inputs = ([("--scan", scan, "json-v2")] if scan is not None else []) + \
                     [("--probe", d, "tls-probe") for d in probes]
            bad = []
            for name, d, kind in inputs:
                bad += ["{} input: {}".format(name, e) for e in qp_contract.full_check(d, kind)[1]]
            if bad:
                for e in bad:
                    sys.stderr.write("invalid: {}\n".format(qp_contract_clean(e)))
                return 1
            report = assemble(_load(args.meta), scan, probes, registry, as_of, warnings)
        else:
            report = _load(args.report)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.stderr.write("error: {}\n".format(qp_contract_clean(str(exc))))
        return 2 if isinstance(exc, OSError) else 1
    kind, errors = qp_contract.full_check(report, "json-v2" if isinstance(report, dict) and report.get(
        "schema_version") == "2.0" else None)
    if kind != "json-v2" or report.get("profile") != "assessment" or errors:
        for e in errors or ["not an assessment report"]:
            sys.stderr.write("invalid: {}\n".format(qp_contract_clean(e)))
        return 1
    for w in warnings:
        sys.stderr.write("warning: {}\n".format(qp_contract_clean(w)))
    text = json.dumps(report, indent=2) + "\n" if args.cmd == "assemble" else render(report)
    if args.cmd == "assemble" and args.out:
        # Written to a temporary file and moved into place only after every check passed,
        # so an invalid run never creates or replaces the output (R09).
        tmp = "{}.tmp-{}".format(args.out, os.getpid())
        try:
            with open(tmp, "w", encoding="utf-8") as fh:
                fh.write(text)
            os.replace(tmp, args.out)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    else:
        sys.stdout.write(text)
    return 0


def qp_contract_clean(s):
    return "".join(ch if ch >= " " or ch == "\t" else "\\x%02x" % ord(ch) for ch in s)


if __name__ == "__main__":
    sys.exit(main())
