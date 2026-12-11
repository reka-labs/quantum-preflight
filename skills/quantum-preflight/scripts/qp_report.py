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
render     Write a Markdown summary of an assessment report (coverage, TLS results,
           evidence records, risks, limitations) for QUANTUM_SAFE.md.

Usage
  qp_report.py assemble --meta META.json [--scan SCAN.json] [--probe PROBE.json ...] [--out FILE]
  qp_report.py render REPORT.json

meta JSON (written by the assistant):
  {"assessment": {...}, "capabilities": [...], "approvals": [...], "records": [...],
   "changes": [...], "session": "s1", "probe_approvals": {"<probe run_id>": "<approval id>"}}

Exit codes
  0  report assembled (or rendered) and the contract checks pass
  1  the inputs do not form a valid report; the reasons are printed on stderr
  2  usage error or unreadable input
"""
import argparse
import json
import os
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
    rec = {"record_id": "rec-" + doc["run"]["run_id"], "kind": "probe",
           "check": "TLS policy {} on {}:{}".format(doc["policy"], doc["target"]["host"], doc["target"]["port"]),
           "run_id": doc["run"]["run_id"], "time": doc["run"]["time"], "level": "E1", "proves": "environment",
           "maker": {"role": "probe", "session": session}, "independence": "none", "result": result,
           "artefact": "probe:" + doc["run"]["run_id"]}
    if reason:
        rec["reason"] = reason
    return rec


def assemble(meta, scan=None, probes=()):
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
    # The assistant may add inferred or user-reported findings; observed ones come only from runs.
    findings = findings + [f for f in meta.get("findings", []) if f.get("source") != "observed"]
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
    r = sub.add_parser("render")
    r.add_argument("report")
    args = p.parse_args(argv)
    if not args.cmd:
        p.print_usage(sys.stderr)
        return 2
    try:
        if args.cmd == "assemble":
            report = assemble(_load(args.meta), _load(args.scan) if args.scan else None, [_load(x) for x in args.probe])
        else:
            report = _load(args.report)
    except (OSError, ValueError, KeyError) as exc:
        sys.stderr.write("error: {}\n".format(qp_contract_clean(str(exc))))
        return 2 if isinstance(exc, OSError) else 1
    kind, errors = qp_contract.check(report)
    if kind != "json-v2" or report.get("profile") != "assessment" or errors:
        for e in errors or ["not an assessment report"]:
            sys.stderr.write("invalid: {}\n".format(qp_contract_clean(e)))
        return 1
    text = json.dumps(report, indent=2) + "\n" if args.cmd == "assemble" else render(report)
    if args.cmd == "assemble" and args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


def qp_contract_clean(s):
    return "".join(ch if ch >= " " or ch == "\t" else "\\x%02x" % ord(ch) for ch in s)


if __name__ == "__main__":
    sys.exit(main())
