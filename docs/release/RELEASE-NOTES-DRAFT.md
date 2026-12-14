# Quantum Preflight Core: release notes (draft)

Prepared with AI assistance on 14 December 2026. **Draft: nothing has been released.** There is no release tag, M4 is not accepted, and PR #7 is not merged. These notes are written for the case where the maintainer decides to publish a release before the outstanding human and independent reviews are done. They say plainly which reviews have not happened, and the release makes no claim that depends on them.

## What this is

Quantum Preflight Core is an open-source AI skill. It helps people:
- find cryptography in a codebase that a future quantum computer could break;
- plan changes;
- apply changes they approve;
- record what was checked.

It is an educational and engineering assistance tool ([DISCLAIMER.md](../../DISCLAIMER.md)), released under the MIT licence. It is a fork of DrCintas/quantum-safe, with upstream attribution kept ([NOTICE.md](../../NOTICE.md)).

**Included in Core:**
- a read-only scanner;
- an authenticated TLS probe for hosts the user approves;
- an evidence record in the frozen shared contract (schemas, 92 examples and a semantic truth table);
- report generation;
- guidance for common stacks and infrastructure.

Advanced capabilities and specialist agents are not included.

## What this release does not claim

- It does not claim that Quantum Preflight, or any system it is used on, is quantum-safe.
- It is not certified by anyone.
- It has **not** had an independent qualified security review.
- Its guidance and policy registry have **not** been reviewed by an independent qualified person. The implementer's own source pre-checks exist (below) and are not reviews.
- It does not claim that every platform or route works. Untested routes are listed as unclaimed or pending.
- Its parity with the upstream skill is partial: 49 rows pass, 39 are partial and 1 is pending ([CROSSWALK.md](../evidence/crosswalk/CROSSWALK.md)).

## Reviews and checks that have not happened

| Item | What it would establish | State |
| --- | --- | --- |
| H-04 guidance review (233 items) | Guidance claims match primary sources | Not performed; no reviewer named. Implementer pre-check: [H04-PRECHECK.md](../acceptance/H04-PRECHECK.md) |
| H-08 policy registry review (15 entries) | Registry entries match their sources | Not performed; no reviewer named. Implementer pre-check: [H08-PRECHECK.md](../acceptance/H08-PRECHECK.md) |
| H-09 distribution, first-time use, no-capability behaviour, route matrix | The package installs and is usable on the claimed routes | Not performed |
| Host checks (H-09 Part D) | Detection works on real projects in a host session | Not performed; fixtures built |
| NFR-04 independent re-time | Scanner overhead within 1.5x, measured independently | Internal timings only (1.31x to 1.35x); independent re-time not done |
| U18 review, QA-08 verifier review, QA-09 decision, QA-10 qualified review of a C3 change, QA-12 parity confirmation | The release conditions C15 to C18 and C20 | Not performed |
| NFR-06 readability, NFR-08 dependency review | Reports readable without colour; no runtime dependency beyond stdlib, Bash, OpenSSL | Not performed |
| Independent qualified security review | Independent assessment of the tool's security | Not performed; no reviewer identified |

## Known guidance issues found by the implementer's pre-checks

These issues are not corrected in this release. The independent reviews would decide each correction.

- **Policy registry `nsa-cnsa-2-faq`, and the CNSA 2.0 line in the algorithm guidance:**
  - The entry cites CNSA 2.0 FAQ version 2.0 (April 2024), and both the entry and the guidance follow its per-category table.
  - The current version 2.1 (December 2024) gives general dates instead. For national security systems, new acquisitions must be CNSA 2.0 compliant by 1 January 2027, and CNSA 2.0 is mandated by 31 December 2031.
- **Node guidance:**
  - Hybrid TLS by default comes with OpenSSL 3.5. Node 24 has it from 24.5.0, and Node 22 also has it from 22.20.0. Check `process.versions.openssl`.
- **JVM guidance:**
  - JDK 27 was released on 15 September 2026, not in October.
  - Bouncy Castle's post-quantum TLS (BCJSSE) arrived in 1.81, not 1.79.
- **Other-stack guidance:**
  - libsodium 1.0.22 adds ML-KEM-768 and X-Wing. The guidance says it has no ML-KEM.
- **Partly confirmed:** 37 guidance items and 4 registry entries were only partly confirmed. 141 guidance items, mostly headings and advice, were not checked. The pre-check documents list each one.

## What has been checked

- **Automated tests, run in CI on every change:**
  - the upstream suite (49 tests, unmodified) and the Quantum Preflight suite;
  - shared-contract validation;
  - samples in Python and Node;
  - runtime scenarios on Go, JDK 17, 21 and 25 (Temurin), and Rust with rustls and aws-lc-rs;
  - TLS loopback probes on Linux and macOS.
- **Windows:**
  - TLS loopback was recorded under MSYS2.
  - Native Windows (Schannel) TLS is unclaimed.
- **Implementation reviews by Haboque, recorded on GitHub:**
  - M1 approved (with conditions), M2 and M3 accepted;
  - IG, D-JDK21 and the Phase 07 documentation accepted;
  - M4 not accepted.
  
  These are implementation reviews, not security reviews.
- **The JVM results:** they were observed on the named Temurin and Ubuntu builds only. No JDK 17 or 21 JSSE hybrid TLS capability is established.

## Platforms

| Route | State |
| --- | --- |
| Claude Code plugin and manual copy | Install checked in CI; host session evidence (H-09) pending |
| Claude app ZIP upload | Pending; unclaimed unless the maintainer records an upload |
| Generic Agent Skills hosts | Unclaimed for this release (D-U02) |
| Native Windows TLS (Schannel) | Unclaimed (D-U26W) |

## Before relying on it

Treat findings and recommendations as starting points:
- verify them against current vendor documentation;
- test changes on disposable data first;
- get qualified review before changing production or critical systems.

Report security issues as described in [SECURITY.md](../../SECURITY.md).

Prepared with AI assistance.
