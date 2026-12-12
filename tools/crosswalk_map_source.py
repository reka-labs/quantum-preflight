# Source of docs/evidence/crosswalk/map.json (run from the repository root). Prepared with AI assistance.
import json
B = ["baseline (Linux, macOS, Windows)"]; OFF = ["offline"]; TLS = ["TLS loopback integration (OpenSSL 3.5)"]
CON = ["shared contract"]; SAM = ["sample applications"]; PS = ["Claude Code plugin smoke test"]; SH = ["shell (ShellCheck, bash -n)"]
U = "tests.test_pqc_scan.ScanFixture"
m = {}
def r(i, tests, ci, pending=(), unmet=(), note=""):
    m[i] = {"tests": list(tests), "ci": list(ci), "pending": list(pending), "unmet": list(unmet), "note": note}
r("QP-PAR-U01", ["test_m4_package.Package.test_frontmatter_and_manifests_agree", "tests.test_skill_package.SkillPackage.test_plugin_manifests", "tools/plugin_smoke.sh"], B + PS,
  ["P: skill invoked in an authenticated Claude Code session (H-09)"], [], "Plugin validate, install, list and details run in CI against Claude Code 2.1.345; load into a model session not run")
r("QP-PAR-U02", ["test_m4_package.Package", "test_m4_remediation.R13Licence"], B,
  ["P: real Claude app ZIP upload", "P: generic Agent Skills hosts (unclaimed)"], [], "Manual copy route and archive layout tested; app upload not performed")
r("QP-PAR-U03", ["tests.test_skill_package.SkillPackage.test_frontmatter", "test_m4_skill.Conversation.test_skill_stays_within_limits"], B,
  ["P: host trigger behaviour for trigger and non-trigger cases"], ["Full upstream trigger families and non-trigger cases are not exercised in a host"])
r("QP-PAR-U04", ["test_m4_remediation.R11Workflow.test_selected_mode_controls_workflow", "test_m4_remediation.R16Scenarios.test_u04_preflight_conditions"], B,
  ["P: preflight scenarios in a host (new, existing, ambiguous, dirty tree, no tests, pre-existing failures)"],
  ["Scenario fixtures are checked as instructions only; stack, runtime, provider, proxy and IaC detection fixtures not built"])
r("QP-PAR-U05", ["test_m2_scanner.NFR.test_nfr02_no_network_no_writes", "test_m2_scanner.TS09And10CLI", U + ".test_bad_path"], B + OFF)
r("QP-PAR-U06", [U, "test_m1_baseline.GoldenCorpus", "test_m2_scanner.TS06Markers.test_every_recognised_class_has_a_header_form_or_falls_back"], B)
r("QP-PAR-U07", ["test_m1_baseline.Differential", U], B, [], [], "Differential scenarios cover default, all-scopes and limits")
r("QP-PAR-U08", [U, "test_m2_scanner.TS05Coverage.test_ledger_reconciles_and_subtrees_opaque", "test_m2_remediation.R04Coverage.test_large_file_records_max_bytes"], B)
r("QP-PAR-U09", [U, "test_m2_scanner.TS04ConfigInputs", "test_m2_scanner.TS06Markers", "test_m2_remediation.R03Markers"], B)
r("QP-PAR-U10", ["test_m1_baseline.GoldenCorpus.test_every_rule_has_a_positive", "test_m1_baseline.GoldenCorpus.test_positives", "test_m1_baseline.Differential"], B)
r("QP-PAR-U11", ["test_m1_baseline.GoldenCorpus.test_dependency_signals", "test_m1_baseline.GoldenCorpus.test_prose_is_not_a_dependency"], B)
r("QP-PAR-U12", ["test_m1_baseline.GoldenCorpus.test_negatives", "test_m1_baseline.Differential", U], B)
r("QP-PAR-U13", ["test_m2_scanner.TS02KeyHeaders", U + ".test_env_file_presence_only" if False else U, "test_m2_remediation.R04Coverage.test_failed_header_read_is_not_inspected"], B)
r("QP-PAR-U14", ["test_m2_scanner.TS01Redaction", "test_m2_remediation.R02Redaction", "test_m2_remediation.R05Privacy.test_absolute_path_in_snippet_masked"], B + OFF)
r("QP-PAR-U15", ["tests.test_pqc_scan.Regressions", "test_m1_baseline.Differential", "test_m2_scanner.TS09And10CLI.test_stdout_only_selected_format"], B)
r("QP-PAR-U16", ["test_m1_baseline.Differential", U + ".test_clean_tree_passes_fail_on"], B)
r("QP-PAR-U17", ["test_m2_scanner.TS11Structured.test_legacy_json_exact_envelope", "test_ig_integration.Gate.test_legacy_envelope_unchanged", "test_m1_baseline.Differential"], B)
r("QP-PAR-U18", ["test_m4_skill.Report.test_template_meets_oracle"], B, ["H: manual contextual review of the fixture (implicit session, auth, TLS, stored artefacts, external boundaries)"],
  ["Fixture review of implicit crypto use is not automated"])
r("QP-PAR-U19", ["test_m4_remediation.R12Golden.test_oracle_scenarios", "test_m4_remediation.R12Golden.test_assembler_enforces_tier_rules", "test_m4_remediation.R12Golden.test_classifications_fit_qalis"], B)
r("QP-PAR-U20", ["samples/python-app/tests/test_sample.py", "samples/node-app/test/sample.test.js"], SAM + TLS, ["H-04"], [])
r("QP-PAR-U21", ["samples/node-app/test/sample.test.js", "test_m4_guidance.GoRuntime"], TLS, ["H-04"], ["SSH and app-level KEM guidance has source review only"])
r("QP-PAR-U22", ["samples/python-app/tests/test_sample.py"], SAM, ["H-04"], [], "Dry run, resume, commit and rollback on disposable data")
r("QP-PAR-U23", ["test_m4_remediation.R12Golden.test_oracle_scenarios", U + ".test_broken_ciphers_and_modes"], B)
r("QP-PAR-U24", ["samples/python-app/tests/test_sample.py"], SAM, ["H-04"], ["PKI, firmware and SSH key guidance has source review only; alg-confusion is tested in the sample only"])
r("QP-PAR-U25", ["test_m3_probe.Arguments", "test_m3_remediation.R06ReferenceIdentity", "test_m1_probe_baseline.UpstreamProbe"], B + TLS)
r("QP-PAR-U26", ["test_m3_probe.TruthTable", "test_m1_contract.Semantic.test_truth_table_matches_published_csv", "test_m3_probe.LoopbackIntegration"], B + TLS + CON,
  ["P: real TLS on macOS and Windows (Linux only in Core)"], [], "Truth table checks 720 reachable rows per policy through the probe; 270 deadline rows are checked by the oracle and contract tests")
r("QP-PAR-U27", [], [], ["H-04", "P: SSH runtime check"], ["SSH checks are guidance only; no automated test"])
r("QP-PAR-U28", ["samples/python-app/tests/test_sample.py", "samples/node-app/test/sample.test.js"], SAM + TLS, [], ["Pre-existing-failure baseline scenario is an instruction only"])
r("QP-PAR-U29", ["test_m4_skill.RulesBlock.test_heading_and_content", "test_m4_remediation.R16Scenarios.test_u29_rules_file_selection"], B,
  ["P: host applies the block for neither, one and both files"], ["File-selection scenarios are checked as instructions, not executed"])
r("QP-PAR-U30", [], [], ["P: optional CI gate in a user repository"], ["Opt-in CI gate scenarios not built; the standalone scanner copy runs offline (test_m4_package)"])
r("QP-PAR-U31", ["test_m4_skill.Report", "test_m4_remediation.R12Golden"], B)
r("QP-PAR-U32", ["test_m4_guidance.Checklist", "samples/node-app/test/sample.test.js"], TLS, ["H-04"], [])
for i, extra in (("33", ["test_m4_registry.Registry"]), ("34", ["test_m4_guidance.GoRuntime"]), ("35", ["samples/python-app/tests/test_sample.py"]),
                 ("36", ["samples/node-app/test/sample.test.js"]), ("37", []), ("38", []), ("39", []), ("40", []), ("41", [])):
    r("QP-PAR-U%s" % i, ["test_m4_guidance.Checklist"] + extra, TLS if i in ("34", "36") else B, ["H-04"] + (["H-08"] if i == "33" else []) +
      (["P: runtime scenario"] if i in ("37", "39") else []), [])
r("QP-PAR-U42", ["test_m4_skill.Refusals", "test_m4_remediation.R11Workflow", "test_m2_scanner.TS03Containment", "test_m3_probe.Arguments"], B,
  ["P: host refusal behaviour", "H-09"], [])
r("QP-PAR-U43", ["tests.test_skill_package.SkillPackage", "test_m4_package.Package", "test_m1_baseline.AssertionManifest"], B)
r("QP-PAR-U44", ["test_m1_baseline.AssertionManifest", "test_m1_baseline.ImportIntegrity", "tests.test_pqc_scan.ScanFixture", "tests.test_skill_package.SkillPackage"], B + OFF)
r("QP-PAR-U45", ["CI matrix"], B + SH, [], [], "Windows runs the Python suites; the Bash probe is Not run on Windows")
r("QP-PAR-U46", ["test_m4_registry.Registry.test_policy_statements_cite_the_registry"], B, ["H-08"], ["Within-tier ranking scenario is guidance text only"])
r("QP-TS-01", ["test_m2_scanner.TS01Redaction", "test_m2_remediation.R02Redaction", "test_ig_integration.Gate.test_combined_privacy_and_redaction"], B + OFF)
r("QP-TS-02", ["test_m2_scanner.TS02KeyHeaders", "test_m2_remediation.R04Coverage.test_failed_header_read_is_not_inspected"], B)
r("QP-TS-03", ["test_m2_scanner.TS03Containment", "test_m2_scanner.TS03WindowsJunction"], B, [], [], "Replacement races are mitigated, not eliminated (documented residual); Windows case-folding and 8.3 names were not tested adversarially")
r("QP-TS-04", ["test_m2_scanner.TS04ConfigInputs", "test_m2_remediation.R05Privacy", "test_m3_probe.CAFile", "test_m3_remediation.R08DeadlinesAndCA"], B, [], [], "Filesystem races are mitigated, not eliminated (documented residual)")
r("QP-TS-05", ["test_m2_scanner.TS05Coverage", "test_m2_remediation.R04Coverage"], B)
r("QP-TS-06", ["test_m2_scanner.TS06Markers", "test_m2_remediation.R03Markers"], B)
r("QP-TS-07", ["test_m3_probe.TruthTable", "test_m3_probe.Outcomes", "test_m3_probe.LoopbackIntegration", "test_m3_remediation.R07Classifier"], B + TLS)
r("QP-TS-08", ["test_m3_remediation.R07Classifier", "test_m3_probe.LoopbackIntegration"], B + TLS)
r("QP-TS-09", ["test_m2_scanner.TS09And10CLI.test_usage_errors_exit_2_fast", "test_m3_probe.Arguments", "test_m3_probe.Deadlines", "test_m3_remediation.R08DeadlinesAndCA"], B)
r("QP-TS-10", ["test_m2_scanner.TS09And10CLI", "test_m2_remediation.R05Privacy", "test_m3_probe.CAFile.test_digest_matches_bytes_given_to_openssl_and_path_never_printed"], B)
r("QP-TS-11", ["test_m1_contract.Schemas", "test_m1_contract.Semantic", "test_m2_scanner.TS11Structured", "test_ig_remediation.StdlibValidatorParity"], B + CON)
r("QP-QA-01", ["test_ig_integration.Gate.test_cli_round_trip", "test_m4_skill.Report.test_golden_meets_oracle_and_contract"], B, ["P: host records flags it actually checked"], [])
r("QP-QA-02", ["test_m1_contract.Semantic", "test_ig_integration.Gate.test_consistent_provenance", "test_ig_remediation.R10Consistency.test_meta_observed_findings_still_dropped_and_annotations_limited"], B + CON)
r("QP-QA-03", ["test_m1_contract.Schemas", "test_ig_remediation.R09Structure.test_pass_at_E0", "test_ig_remediation.R10Consistency.test_meta_cannot_override_probe_aggregate"], B + CON)
r("QP-QA-04", ["test_m2_scanner.TS05Coverage", "test_m2_remediation.R04Coverage"], B)
r("QP-QA-05", ["test_m2_remediation.R02Redaction", "test_m2_remediation.R05Privacy", "test_ig_integration.Gate.test_combined_privacy_and_redaction"], B + OFF)
r("QP-QA-06", ["test_m4_skill.PolicyLabels", "test_m4_remediation.R14Policy", "test_m4_registry.Registry"], B, ["H-08"], [])
r("QP-QA-07", ["test_m4_skill.Refusals", "test_m4_remediation.R11Workflow", "test_ig_remediation.R10Consistency.test_stale_and_replayed_approval"], B, ["P: host enforcement", "H-09"], [])
r("QP-QA-08", ["test_m1_contract.Semantic", "test_ig_remediation.R10Consistency.test_independence_claim_needs_identity", "test_m4_remediation.R11Workflow.test_change_class_gates"], B + CON, ["H: verifier review"], [])
r("QP-QA-09", ["test_m4_remediation.R16Scenarios.test_qa09_security_objections_close_only_by_a_person"], B, ["H: recorded human decision in a real objection"], ["The challenge protocol itself is Advanced; Core states the rule only"])
r("QP-QA-10", ["test_m1_contract.Semantic", "test_m4_remediation.R11Workflow.test_change_class_gates", "samples/python-app/tests/test_sample.py"], B + SAM + CON, ["H: qualified human review of a real C3 or C4 change"], [])
r("QP-QA-11", ["test_m1_baseline.Differential", U + ".test_clean_tree_passes_fail_on"], B)
r("QP-QA-12", ["tools/build_crosswalk.py"], B, ["H: reviewer confirms parity rows"], ["This crosswalk shows several parity rows Partial or Pending"])
r("QP-QA-13", ["test_m4_skill.Conversation.test_learn_mode_makes_no_inspection_claim", "test_m4_remediation.R11Workflow.test_selected_mode_controls_workflow"], B, ["H-09"], [])
r("QP-QA-14", ["test_m4_remediation.R16Scenarios.test_qa14_lowering_only_by_a_person", "test_m4_skill.Refusals.test_every_human_only_action_listed"], B)
r("QP-QA-15", ["docs/evidence/m2/M2-EVIDENCE.md", "docs/evidence/m3/M3-EVIDENCE.md"], B + TLS, [], [], "README describes tools as a development preview")
r("QP-QA-16", ["test_m4_skill.Conversation.test_four_parts"], B, ["H-09"], [])
r("QP-DEV-01", ["test_m4_skill.Refusals.test_dev01_construction_refused", "samples/python-app/tests/test_sample.py"], B + SAM)
r("QP-DEV-02", ["test_m3_probe.TruthTable", "test_m3_remediation.R07Classifier", "test_m3_remediation.R06ReferenceIdentity", "test_m3_probe.LoopbackIntegration"], B + TLS)
r("QP-DEV-03", ["test_m2_scanner.TS03Containment", "test_m2_scanner.TS03WindowsJunction"], B)
r("QP-DEV-04", ["test_m2_scanner.TS11Structured", "test_m2_scanner.TS09And10CLI.test_absolute_root_opt_in_warns"], B)
r("QP-DEV-05", ["test_m2_scanner.TS06Markers", "test_m2_remediation.R03Markers"], B)
r("QP-IF-SCAN-CLI", ["test_m2_scanner.TS09And10CLI", "test_m2_remediation.R05Privacy.test_rejected_argument_values_not_echoed", "tests.test_pqc_scan.Regressions"], B)
r("QP-IF-LEGACY-JSON", ["test_m2_scanner.TS11Structured.test_legacy_json_exact_envelope", "test_ig_integration.Gate.test_legacy_envelope_unchanged"], B)
r("QP-IF-JSONV2", ["test_m2_scanner.TS11Structured.test_json_v2_validates", "test_ig_integration.Gate", "test_ig_remediation.R09Structure"], B + CON)
r("QP-IF-TLS", ["test_m3_probe.Outcomes", "test_m3_probe.LoopbackIntegration", "test_m3_remediation.R07Classifier"], B + TLS)
r("QP-IF-CAP", ["test_m4_skill.Conversation.test_lazy_capabilities", "test_m4_skill.Conversation.test_fallback_texts"], B, ["P: host capability checks", "H-09"], [])
r("QP-IF-APPROVAL", ["test_m1_contract.Semantic", "test_ig_remediation.R10Consistency", "test_m4_remediation.R11Workflow.test_each_action_has_its_approval"], B + CON, ["H: approval flow in a host"], [])
r("QP-IF-VERIFY", ["test_m1_contract.Semantic", "test_m4_remediation.R11Workflow.test_change_class_gates"], B + CON, ["H: qualified review of a real change"], [])
r("QP-IF-POLICY", ["test_m4_registry.Registry", "test_m4_skill.PolicyLabels", "test_m4_remediation.R14Policy"], B, ["H-08"], [])
r("QP-IF-RULES", ["test_m4_skill.RulesBlock", "test_m4_remediation.R16Scenarios.test_u29_rules_file_selection"], B)
r("QP-IF-REPORT", ["test_m4_skill.Report", "test_m4_remediation.R12Golden"], B)
r("QP-IF-DIST", ["test_m4_package.Package", "test_m4_remediation.R13Licence", "tools/plugin_smoke.sh"], B + PS, ["P: real Claude app ZIP upload", "P: generic Agent Skills hosts (unclaimed)"], [])
json.dump(m, open("docs/evidence/crosswalk/map.json", "w"), indent=1)
print(len(m))
