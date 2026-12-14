# Maintainer decisions log (Phase 06 acceptance)

Prepared with AI assistance. Decisions are recorded by Haziq Faris, research and architecture maintainer. A maintainer decision is not a review outcome: the implementation reviewer may still challenge any of them.

| ID | Decision | Date | Status | Where it is applied |
| --- | --- | --- | --- | --- |
| D-R05 | A missing implicit `.pqcignore` gives no warning; an implicit file that exists but cannot be checked, is not a regular file, or resolves outside the root exits 2 | 11 December 2026 | Decided | `pqc_scan.py` (M2) |
| D-R10 | A rule goes into the frozen contract only if all 92 examples keep their verdicts; other rules are enforced by the assembler | 11 December 2026 | Decided | `qp_report.py` (IG) |
| D-R07 | Output that contradicts the exit status is `indeterminate`: a refusal alert or a connection error with exit 0, and a handshake reported with a refusal alert or a connection error. s_client exit 126 or 127 is a local error (exit 2) | 12 December 2026 | Confirmed; the R07 correction was accepted in review | `check_tls.sh` (M3) |
| D-R10b | An evidence record may not predate the run it cites | 12 December 2026 | Approved | `qp_report.py` (IG) |
| D-R12b | A disposition needs a tier (the external disposition included) | 12 December 2026 | Approved and implemented (`e45fad4`) | `qp_report.py` and the oracle in `test_m4_remediation.py` (M4) |
| D-H04 | The H-04 checklist also covers U20, U21, U22, U24 and U27 | 12 December 2026 | Approved and implemented (`5fca936`) | `tools/build_guidance_checklist.py`, `H04-GUIDANCE-CHECKLIST.md` |
| D-U26W | Windows platform evidence for U26 is the loopback suite under MSYS2 (OpenSSL in MSYS2 on a Windows runner). Native Windows TLS (Schannel) is unclaimed | 12 December 2026 | Approved | CI job `TLS loopback Windows (MSYS2 OpenSSL)` (M3) |
| D-NFR04 | The independent NFR-04 re-time measures the accepted scanner first; the `json.dumps` output optimisation is a separate, later change with its own re-time | 12 December 2026 | Approved | [NFR04-RETIMING-PLAN.md](NFR04-RETIMING-PLAN.md) |
| D-MERGE | PRs #4 to #7 are merged in order with merge commits (not squash), so `a599bbf` and the reviewed history stay on `main` | 12 December 2026 | Approved; merges themselves are pending reviews | Maintainer action |
| D-JDK21 | Correct the Java LTS guidance now, qualified by vendor and update; do not imply JSSE hybrid TLS on JDK 17 or 21 | 12 December 2026 | Resolved; correction accepted (see below) | `references/stacks/java.md`; `test_m4_runtime.JavaGuidanceClaims` |
| D-QA10 | A C3 change to a sample application in this repository counts as "a real C3 or C4 change" for QA-10 and IF-VERIFY, if a qualified person independent of the maker reviews it against the shared contract's evidence rules. Claims stay limited to what was shown: a sample application, not a user's project. C4 stays prepared-only | 13 December 2026 | Decided (maintainer instruction in chat to adopt the implementer's recommendation) | C18; QA-10 and IF-VERIFY evidence. The qualified review itself is still pending |
| D-U02 | Generic Agent Skills hosts are declared unclaimed for this release (offline layout checks only; no host claim). The Claude app ZIP upload is performed by the maintainer in the H-09 Part A session on the final-name package; if it has not been done when M4 is reviewed, it is recorded as pending and unclaimed and U02 makes no claim for that route | 13 December 2026 | Decided (maintainer instruction in chat to adopt the implementer's recommendation) | C19; H-09 Part E route matrix |
| D-REVIEW | Human reviews that check public facts or first use are open to anyone who is not an author of the material reviewed: H-04 (C06, C21), H-08 (C05), U18 (C15), the first-time-user review (C08), the NFR-04 re-time (C11), the readability and dependency reviews (NFR-06, NFR-08) and the QA-08 verifier review (C16). A contribution counts when it is filed through the review issue forms with primary sources (or raw outputs), the contributor's GitHub handle and date, and a statement that they did not author the material; a maintainer checks the cited source or output before recording it. The record names the contributor's handle, not a qualification. Qualified reviews stay qualified: QA-10 and IF-VERIFY (C18) and the independent security review (M05) need a person who states a relevant qualification and independence, and remain open gaps until one does | 14 December 2026 | Decided (maintainer instruction in chat) | CONDITIONS.md owners; REGISTER.md; issue forms; CONTRIBUTING.md |
| D-SEC | Until an independent security review is done, README, SECURITY.md and release notes state in one line that Quantum Preflight has not had an independent security audit, with the threat model and the reporting route. The gap is closed by an independent audit (funded or commissioned) of the scope in `docs/security/REVIEW-BRIEF.md`; community findings are recorded as community review, not as an audit | 14 December 2026 | Decided (maintainer instruction in chat) | README.md; SECURITY.md; docs/security/; release notes |
| D-PREVIEW | A public preview is offered before M4 acceptance through a `preview` branch that points at reviewed or CI-passing commits of `impl/ig-m4`, installable as a Claude Code marketplace with `reka-labs/quantum-preflight#preview`. The preview is labelled as such everywhere, makes no claim that depends on a pending review, and does not change the merge rules: #7 still merges only after M4 is accepted, and `main` stays the M1 to M3 state until then | 14 December 2026 | Decided (maintainer instruction in chat) | README.md; plugin version `2.0.0-preview.1`; release notes |

## D-JDK21 resolution

**Problem.** `references/stacks/java.md` said that most production apps run JDK 17 or 21, "which have none of the built-in PQ features". Runtime evidence and vendor release notes contradict that for current updates.

**Before.**
- Table rows: ML-KEM and ML-DSA "JDK 24+"; JSSE hybrid "JDK 27 (Oct 2026). Oracle announced backports to LTS releases (JDK 25 first) ...".
- LTS line: "most production apps run JDK 17 or 21, which have none of the built-in PQ features."

**After.**
- **ML-KEM and ML-DSA rows:** "JDK 24+. Backported to some October 2026 LTS updates: Oracle JDK 21.0.13 and 17.0.21, and OpenJDK 21u 21.0.13", with the tested builds named. The `KEM` API is in JDK 21 and Java SE 17 MR 1. Earlier updates have neither algorithm; other vendors and updates should be checked.
- **JSSE hybrid row:** "Not listed in the release notes of the JDK 21.0.13 or 17.0.21 updates; Oracle's August 2026 roadmap expects JDK 21 and 17 in the first half of 2027."
- **LTS line:** availability depends on the vendor and the exact update. Check `java -version` and probe with `KeyPairGenerator.getInstance("ML-KEM-768")` and `("ML-DSA-65")`. Do not assume JSSE hybrid TLS on JDK 17 or 21. The options, and recording the vendor and version, are kept.
- **Headings:** "ML-KEM (JDK 24+, or an LTS update that has it)", and the same for ML-DSA. Code samples are unchanged.

**Primary sources** (retrieved 12 December 2026, UTC, unless stated):

| Source | What it shows |
| --- | --- |
| Oracle, JDK 21.0.13 Release Notes, https://www.oracle.com/java/technologies/javase/21-0-13-relnotes.html (release date 20 October 2026) | Fixes include JDK-8298390 "Implement JEP 496" (ML-KEM), JDK-8298387 "Implement JEP 497" (ML-DSA), JDK-8345533 "Switch ML-DSA implementation to FIPS 204 final", and JDK-8347938 (new private key encodings). No JEP 527, hybrid key exchange or X25519MLKEM768 |
| Oracle, JDK 17.0.21 Release Notes, https://www.oracle.com/java/technologies/javase/17-0-21-relnotes.html (release date 20 October 2026; stored copy retrieved 10 December 2026) | The same JEP 496 and 497 implementations. No JEP 527 |
| OpenJDK 21u 21.0.13 release notes generated from the JDK bug system, https://builds.shipilev.net/backports-monitor/release-notes-21.0.13.txt (generated 12 December 2026) | JDK-8298390 and JDK-8298387 among the 21.0.13 fixed issues; JEP section "None"; no JEP 527 |
| Oracle Java blog, "Post-Quantum Cryptography in Long-Term Support JDK Releases", A. Garcia-Ribeyro, 6 August 2026, https://blogs.oracle.com/java/post-quantum-cryptography-in-long-term-support-jdk-releases | Roadmap: ML-KEM and ML-DSA expected for JDK 21 and 17 in October 2026; JEP 527 hybrid TLS for JDK 21 and 17 expected in H1 2027. Covers Oracle JDK only |
| OpenJDK JEP 496 and JEP 497, https://openjdk.org/jeps/496, https://openjdk.org/jeps/497 | Delivered in JDK 24 |

**Tested behaviour** (`test_m4_runtime.JvmRuntime`, CI job "runtime scenarios (JVM, Rust)" and local runs):

| Runtime | ML-KEM-768 (provider) | ML-DSA-65 (provider) | JSSE hybrid TLS |
| --- | --- | --- | --- |
| Eclipse Temurin 21.0.13.1+2-LTS (CI run 48992850854, 12 December 2026) | Works: 1088-byte ciphertext, 32-byte secret (SunJCE) | Works: verifies, tampering detected (SUN) | Not tested |
| Ubuntu OpenJDK 21.0.13.1+1-Ubuntu (local, 12 December 2026) | Works (SunJCE) | Works (SUN) | Not tested |
| Eclipse Temurin 25.0.5.1+2-LTS (CI run 48992850854) | Works, asserted | Works, asserted | Not tested |
| Eclipse Temurin 17.0.21.1+2 (CI run 48992850854) | Works: 1088-byte ciphertext, 32-byte secret (SunJCE) | Works: verifies, tampering detected (SUN) | Not tested |

**Not concluded.**
- The observations are not generalised to every JDK 21 or 17 distribution or update.
- Nothing establishes JSSE hybrid TLS on JDK 21 or 17.
- For JDK 17: Oracle JDK 17.0.21 is supported by its release notes and Temurin 17.0.21.1 by test; other JDK 17 builds and updates are not.

**Regression guard.** `test_m4_runtime.JavaGuidanceClaims` fails if the blanket claim returns, if the vendor and update qualifiers disappear, or if a line ties X25519MLKEM768 to JDK 17 or 21 without the "not listed", "do not assume" or "first half of 2027" qualification. Against the previous text it failed 6 checks (`docs/evidence/acceptance/djdk21-guidance-test-before.txt`).

**H-04.** The six changed U37 checklist items were regenerated with new IDs and remain `pending`, as does the review record. The H-04 reviewer still reviews U37, including these lines.

**Acceptance.** The reviewer Haboque accepted the Java LTS guidance correction (`46ff9b2a3dbdf4f43aa1cc46093cd0a517cfc0dd`) and its evidence commit (`ee091f1e113d11ba202bfeacfa49c8c4ec7c3068`) in review [6317236716](https://github.com/reka-labs/quantum-preflight/pull/7#pullrequestreview-6317236716) on PR #7, at head `b551e757ed8abfff3d760aa95ace6c200c3c1222` (13 December 2026). D-JDK21 stays closed unless new contradictory vendor or runtime evidence appears. The acceptance covers the correction only: H-04, including the six regenerated U37 items, stays pending until the designated reviewer performs it (handoff: [H04-HANDOFF.md](H04-HANDOFF.md)). The same review does not accept M4.

## Open (need the maintainer)

None. D-QA10 and D-U02 were decided on 13 December 2026 (table above).

## Maintainer actions (not decisions)

- **`contract-v1.0` tag on `a599bbf`.** Pending. The frozen schemas, the 92 examples and the truth table are byte-unchanged since `a599bbf` on every branch, so the tag target is still correct. The ROADMAP requires the tag before the M4 merge. The implementation environment refuses tag creation; the maintainer runs `git tag -a contract-v1.0 a599bbf -m "Quantum Preflight shared contract v1.0" && git push origin contract-v1.0`.
- **Branch protection on `main`.** `main` has no protection or ruleset, so "required reviews and checks" are a convention, not enforced. The recommended ruleset, with the exact command, is in [MAINTAINER-ACTIONS.md](MAINTAINER-ACTIONS.md): one approving review, the 12 CI checks common to #4 to #7, merge commits only, no force-push or deletion.
