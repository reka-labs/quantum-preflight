#!/usr/bin/env python3
"""Build the H-04 source-to-topic checklist (WP4.5; QP-PAR-U20 to U22, U24, U27, U32 to U41).

Scope: U32 to U41 from the start, and U20, U21, U22, U24 and U27 since maintainer decision
D-H04 (12 December 2026), because H-04's definition covers their topics (SSH, JOSE and JWE,
external IdP, internal PKI, firmware and boot).

For each guidance file it lists every topic (heading) and every line that states a
checkable fact: a version number, a default, an identifier or a date. Each item gets a
review cell that starts as "pending". The checklist is the input to the human review
H-04; it is not the review. A test keeps the generated file in step with the references,
so a guidance edit without a refreshed checklist fails CI. Review verdicts recorded in
the existing file are carried over when the item text is unchanged.

Usage: build_guidance_checklist.py [--check]

Prepared with AI assistance.
"""
import hashlib
import os
import re
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REFS = os.path.join(REPO, "skills", "quantum-preflight", "references")
OUT = os.path.join(REPO, "docs", "evidence", "m4", "H04-GUIDANCE-CHECKLIST.md")

SCOPE = "U20 to U22, U24, U27, U32 to U41"
FILES = [
    ("U20", "Crypto-agility module", [("../SKILL.md", "### 3. Crypto module"), ("crypto-module.md", None)]),
    ("U21", "Key exchange", [("../SKILL.md", "### 4. Key exchange")]),
    ("U22", "Encryption at rest", [("../SKILL.md", "### 5. Data at rest"), ("data-at-rest.md", None)]),
    ("U24", "Signatures, tokens, PKI, firmware, SSH keys", [("../SKILL.md", "### 7. Signatures"),
                                                          ("tokens-certs-signing.md", None)]),
    ("U27", "SSH checks and runtime guidance", [("testing.md", "## TLS verification", True),
                                                ("testing.md", "## SSH verification", True),
                                                ("testing.md", "## Size and compatibility checks")]),
    ("U32", "New project defaults", "../SKILL.md", "## New project"),
    ("U33", "Algorithm guidance", "algorithms.md", None),
    ("U34", "Go", "stacks/go.md", None),
    ("U35", "Python", "stacks/python.md", None),
    ("U36", "Node and browser", "stacks/node.md", None),
    ("U37", "JVM", "stacks/java.md", None),
    ("U38", ".NET", "stacks/dotnet.md", None),
    ("U39", "Rust", "stacks/rust.md", None),
    ("U40", "PHP, Ruby, C/C++, mobile, edge", "stacks/other.md", None),
    ("U41", "Infrastructure boundaries", "infrastructure.md", None),
]
RUNTIME = {
    "U20": "samples/python-app and samples/node-app: algorithm identifiers, authenticated metadata, unknown identifiers fail closed",
    "U21": "samples/node-app: Node TLS server with X25519MLKEM768 first, probed end to end; SSH and app-level KEM not run",
    "U22": "samples/python-app: staged re-encryption dry run, resume and rollback on disposable data",
    "U24": "samples/python-app: per-key algorithm allowlist and algorithm-confusion tests; PKI, firmware and SSH keys not run",
    "U27": "TLS: the probe loopback CI jobs (platforms and results in the crosswalk row QP-PAR-U26); SSH: none in this repository",
    "U32": "Python and Node samples start from library defaults (samples/); fallback blocked by DEV-01 in SKILL.md",
    "U34": "qp_tests/test_m4_guidance.py GoRuntime: Go default server negotiates X25519MLKEM768; a hard-coded curve list and GODEBUG=tlsmlkem=0 remove it",
    "U35": "samples/python-app: pyca/cryptography 51.0.1, AES-256-GCM envelopes, ML-DSA-65 and Ed25519 signatures",
    "U36": "samples/node-app: Node TLS server with X25519MLKEM768 first, probed end to end; browser side not run",
    "U37": "qp_tests/test_m4_runtime.py JvmRuntime: JDK 25 ML-KEM-768 and ML-DSA-65 work (asserted); JDK 17 and 21 observed (Ubuntu and Temurin 21.0.13.1 have both; the LTS line was corrected under D-JDK21 and JavaGuidanceClaims guards it); JSSE hybrid TLS not run",
    "U39": "qp_tests/test_m4_runtime.py RustRuntime: rustls with aws-lc-rs negotiates X25519MLKEM768; the ring provider and an explicit classical kx_groups list do not; aws-lc-rs ML-KEM-768 round trip",
}
FACT = re.compile(r"\b\d+\.\d+(?:\.\d+)?\+?\b|\bdefault|\bJDK \d+|\bGo 1\.\d+|\b20\d\d\b|`[A-Za-z0-9_.:-]*(?:MLKEM|ML-KEM|ML-DSA|SLH-DSA|mlkem|mldsa)[A-Za-z0-9_.:-]*`", re.I)


def items(text, start, code=False):
    """Topics and checkable facts. With code=True, each non-empty line of a fenced block is also
    an item (kind "command"), for sections whose instructions are commands (U27 manual checks)."""
    lines = text.splitlines()
    if start:
        level = len(start) - len(start.lstrip("#"))
        i = next(n for n, l in enumerate(lines) if l.startswith(start))
        j, infence = len(lines), False
        for n in range(i + 1, len(lines)):
            line = lines[n]
            if line.startswith("```"):
                infence = not infence
                continue
            hashes = len(line) - len(line.lstrip("#"))
            if not infence and 0 < hashes <= level and line[hashes:].startswith(" "):
                j = n
                break
        lines = lines[i:j]
    out, fence = [], False
    for line in lines:
        if line.startswith("```"):
            fence = not fence
            continue
        s = line.strip()
        if not s:
            continue
        if fence and code:
            out.append(("command", s))
            continue
        if s.startswith("#"):
            out.append(("topic", s.lstrip("#").strip()))
        elif not fence and FACT.search(s):
            out.append(("fact", s))
    return out


def cell(s, n=160):
    s = s.replace("|", "\\|")
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def previous_verdicts():
    keep = {}
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"\| (U\d\d-[0-9a-f]{8}) \|.*\| ([^|]+) \|$", line.rstrip("\n"))
                if m and m.group(2).strip() != "pending":
                    keep[m.group(1)] = m.group(2).strip()
    return keep


def item_id(req, text):
    return "%s-%s" % (req, hashlib.sha256(text.encode()).hexdigest()[:8])


def sections():
    """(requirement, title, named sources, [(item id, kind, full text)]) for each requirement in scope.
    Shared with tools/build_h04_handoff.py so both documents list the same items."""
    result = []
    for entry in FILES:
        req, title = entry[0], entry[1]
        sources = entry[2] if len(entry) == 3 else [(entry[2], entry[3])]
        rows, named = [], []
        for src in sources:
            rel, start, code = (tuple(src) + (False,))[:3]
            path = os.path.normpath(os.path.join(REFS, rel))
            with open(path, encoding="utf-8") as fh:
                rows += items(fh.read(), start, code)
            named.append("`skills/quantum-preflight/%s`%s" % (
                os.path.relpath(path, os.path.join(REPO, "skills", "quantum-preflight")).replace(os.sep, "/"),
                " (section %s)" % start.lstrip("# ") if start else ""))
        seen, unique = set(), []
        for row in rows:
            if row not in seen:
                seen.add(row)
                unique.append(row)
        result.append((req, title, named, [(item_id(req, t), k, t) for k, t in unique]))
    return result


def build():
    keep = previous_verdicts()
    out = ["# H-04 guidance checklist (QP-PAR-%s)" % SCOPE, "",
           "Generated by `tools/build_guidance_checklist.py` from the guidance files. Do not edit item text by hand; "
           "regenerate after a guidance change. A reviewer records a verdict in the last column "
           "(`confirmed <source>`, `corrected in <commit>` or `not verifiable`) with their name in the review record below.", "",
           "This checklist is the input to the human review H-04, which is **pending**. Rows marked `pending` have not been "
           "checked by a person. Runtime scenarios are automated evidence for a subset of claims only.", "",
           "## Review record", "", "| Reviewer | Date | Scope | Result |", "| --- | --- | --- | --- |",
           "| pending | | %s | |" % SCOPE, ""]
    total = 0
    for req, title, named, rows in sections():
        out += ["## %s %s" % (req, title), "",
                "Source: %s" % "; ".join(named),
                "", "Runtime scenario: %s" % RUNTIME.get(req, "none in this repository; source review only"), "",
                "| Item | Kind | Text | Review |", "| --- | --- | --- | --- |"]
        for iid, kind, s in rows:
            out.append("| %s | %s | %s | %s |" % (iid, kind, cell(s), keep.get(iid, "pending")))
            total += 1
        out.append("")
    out.insert(2, "Items: %d. Prepared with AI assistance." % total)
    out.insert(3, "")
    return "\n".join(out) + "\n"


def main(argv):
    text = build()
    if "--check" in argv:
        with open(OUT, encoding="utf-8") as fh:
            return 0 if fh.read().replace("\r\n", "\n") == text else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(OUT, text.count("\n| U"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
