"""Shared paths for Quantum Preflight's own tests (qp_tests). Prepared with AI assistance."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))
TOOLS = os.path.join(REPO, "tools")
SNAPSHOT_DIR = os.path.join(HERE, "baseline", "upstream_snapshot")
SCANNER = os.path.join(REPO, "skills", "quantum-preflight", "scripts", "pqc_scan.py")
PROBE = os.path.join(REPO, "skills", "quantum-preflight", "scripts", "check_tls.sh")
PROBE_SNAPSHOT = os.path.join(SNAPSHOT_DIR, "check_tls.sh")
CORPUS = os.path.join(HERE, "corpus")

SCRIPTS = os.path.dirname(SCANNER)
for _p in (TOOLS, SCRIPTS):
    if _p not in sys.path:
        sys.path.insert(0, _p)
