# Independent security review: scope brief

Prepared with AI assistance on 14 December 2026. This brief is for a security firm, a funded audit programme or a qualified independent reviewer considering a review of Quantum Preflight Core. No such review has taken place (decision D-SEC).

## The project in one paragraph

Quantum Preflight is an MIT-licensed AI agent skill that helps developers find quantum-vulnerable cryptography in their code and plan careful migrations. It is a fork of DrCintas/quantum-safe. It runs inside an agent host such as Claude Code, on the user's own machine. It has three kinds of executable part:
- a read-only scanner (Python standard library only);
- an authenticated TLS probe (Bash and OpenSSL 3.5+);
- an evidence assembler and validator.

Everything else is instructions and guidance for the agent. The threat model is in [THREAT-MODEL.md](THREAT-MODEL.md).

## Scope

| Area | Files | Size (lines) | Questions for the reviewer |
| --- | --- | --- | --- |
| Scanner | `skills/quantum-preflight/scripts/pqc_scan.py` | 1,806 | Can crafted project content make it read outside the root, write anything, use the network, hang, or exhaust memory within the stated limits? Are partial results always reported as partial? |
| TLS probe | `skills/quantum-preflight/scripts/check_tls.sh` | 529 | Can the target, server name, CA file or environment inject arguments or commands? Can a hostile server cause a false pass, a hang beyond the deadline, or local side effects? Is certificate verification ever bypassed? |
| Evidence tools | `skills/quantum-preflight/scripts/qp_report.py`, `qp_contract.py` | 1,142 | Can a crafted record pass validation while contradicting its evidence? Any unsafe file handling? |
| Agent instructions | `skills/quantum-preflight/SKILL.md`, `references/agents-rules.md` | 238, plus 1,144 lines of references | Do the approval classes and "never" rules hold up against prompt injection from scanned content? Is any instruction likely to lead an agent to unsafe actions (custom cryptography, touching secrets, unapproved network use)? |
| Distribution | `.claude-plugin/`, `tools/package_skill.py`, `.github/workflows/` | small | Supply-chain risks in installation from the marketplace and in CI |

Out of scope: users' applications, OpenSSL and Python themselves, the agent host's sandbox, and the factual accuracy of the guidance (covered by the open H-04 and H-08 reviews).

## How to run it

1. Clone `https://github.com/reka-labs/quantum-preflight` and check out the commit under review.
2. Run the upstream tests: `python3 -m unittest discover -s tests`.
3. Run the project tests: `cd qp_tests && python3 -m unittest discover -s . -p "test_*.py"`.
   - TLS loopback tests need `QP_OPENSSL_35=/path/to/openssl-3.5`.
   - JVM tests need `QP_JAVA_17`, `QP_JAVA_21` and `QP_JAVA_25`.
4. Use the disposable fixtures under `qp_tests/` and `tools/host_fixtures.py`. Use loopback targets only.

CI configuration is in `.github/workflows/ci.yml`. The acceptance pack in `docs/acceptance/` lists every claim and its evidence.

## What we ask for

- A report with findings, severity, reproduction steps and suggested fixes. Coordinate disclosure through [SECURITY.md](../../SECURITY.md) before anything is published.
- A statement of the reviewer's qualification and independence: no employment, contract or financial relationship with REKA or its partners.
- The exact commit reviewed and the review dates.

On completion, the release notes and README will name the reviewer and link the report, replacing the "no independent security audit" statement.

## Contact

Through the private channel in [SECURITY.md](../../SECURITY.md), or a GitHub issue titled "Security review offer" (with no vulnerability details).

Prepared with AI assistance.
