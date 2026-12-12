# Acknowledgements and provenance

Quantum Preflight is a REKA Labs initiative building upon the open-source project [DrCintas/quantum-safe](https://github.com/DrCintas/quantum-safe), created and maintained by **Dr. Alvaro Cintas (@DrCintas)**.

Upstream copyright notice: Copyright (c) 2026 dr_cintas.

Upstream licence: MIT. The exact upstream licence text was inspected at [bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc](https://github.com/DrCintas/quantum-safe/blob/bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc/LICENSE), the latest observed upstream commit on 10 December 2026. This is the provisional baseline for the upcoming feature audit; record any approved baseline changes explicitly. The copyright notice and permission notice are retained in LICENSE.

Upstream code is imported unchanged from that commit (milestone M1): `.claude-plugin/`, `skills/quantum-safe/` and `tests/`, plus the upstream README, images and CI workflow under `upstream/`. A byte-identical snapshot of the scanner and probe is kept for comparison under `qp_tests/baseline/upstream_snapshot/`. `docs/evidence/m1/import-manifest.json` records every imported file's SHA-256 and upstream blob ID, and every later change is recorded there as an adaptation with its reason. In milestone M4 the skill folder was renamed from `skills/quantum-safe/` to `skills/quantum-preflight/` and the plugin to `quantum-preflight`; the import manifest maps each renamed path to its upstream path, and the upstream skill name remains credited in the plugin description and script headers. Any future vendored files must retain applicable notices and comply with their licences. No upstream endorsement, partnership or independent review is implied.

Original contributions by REKA and community contributors are intended to be licensed under MIT unless explicitly identified otherwise and approved. Before publishing new material, confirm rights, licence compatibility and absence of confidential content. Third-party marks remain their owners' property.
