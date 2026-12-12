#!/usr/bin/env python3
"""Development entry point for the shared-contract checker.

The checker itself ships with the skill as skills/quantum-preflight/scripts/qp_contract.py,
so the skill and the tests use one implementation. Prepared with AI assistance.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "quantum-preflight", "scripts"))

from qp_contract import *  # noqa: E402,F401,F403
from qp_contract import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
