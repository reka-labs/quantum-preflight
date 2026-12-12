#!/usr/bin/env python3
# pqc-scan: ignore-file
"""
pqc_scan.py - read-only inventory of quantum-vulnerable and legacy cryptography.

Part of the Quantum Preflight agent skill (derived from the `quantum-safe` skill). Python 3.9+, standard library only.

What it does
  Walks a source tree and reports candidate uses of RSA, ECDH/X25519/DH, ECDSA/EdDSA/DSA,
  legacy ciphers/hashes/TLS versions, pre-standard post-quantum names, TLS/SSH settings that
  pin classical-only groups, crypto dependencies, and key material present in the repo.
  It also reports post-quantum algorithms that are already in use (info).

What it never does
  Modify files, make network calls, print private-key contents, or print secret values.
  Matched lines are redacted (long base64/hex runs and key=value secrets) and truncated.

Findings are candidates for human/agent review, not verdicts.
A file whose first five lines contain the ignore marker as a comment is skipped
(this file has it on line 2). A marker elsewhere has no effect (DEV-05).

Quantum Preflight changes (MIT, see NOTICE.md): scan-root containment, bounded
key-header reads, context-aware redaction, a coverage ledger, header markers,
explicit configuration inputs, resource limits, output sanitisation and the
json-v2 format. Legacy JSON keeps the upstream five keys; root is "." unless
--absolute-root is given.

Usage
  python3 pqc_scan.py [PATH] [--format markdown|json|json-v2|text] [--include-tests]
                      [--include-docs] [--include-vendor]
                      [--fail-on critical|high|medium|low|never] [--max-per-rule N]
                      [--ignore-file FILE | --no-ignore] [--follow-in-root-symlinks]
                      [--absolute-root] [--legacy-ignore-marker]

Exit codes
  0  no finding other than info at or above --fail-on (default: never fail)
  1  at least one finding other than info at or above --fail-on
  2  usage error or local input error
Exit 0 does not establish complete coverage.
"""

import argparse
import datetime
import fnmatch
import hashlib
import json
import os
import re
import stat
import sys
import uuid
from typing import Set, Dict, List, Optional, Pattern, Tuple

__version__ = "2.0.0.dev0"

SEVERITY_ORDER = {"critical": 4, "high": 3, "medium": 2, "low": 1, "info": 0}

# --------------------------------------------------------------------------------------
# File classification
# --------------------------------------------------------------------------------------

CODE_EXT = {
    ".py", ".pyi", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".mts", ".cts", ".go",
    ".java", ".kt", ".kts", ".scala", ".groovy", ".clj", ".cs", ".fs", ".vb", ".rs", ".rb",
    ".php", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".m", ".mm", ".swift",
    ".dart", ".ex", ".exs", ".erl", ".lua", ".pl", ".pm", ".sh", ".bash", ".zsh", ".ps1",
    ".vue", ".svelte", ".astro", ".sol", ".zig", ".nim", ".r", ".jl",
}
CONFIG_EXT = {
    ".conf", ".cfg", ".cnf", ".ini", ".yaml", ".yml", ".toml", ".json", ".xml",
    ".properties", ".tf", ".hcl", ".tfvars", ".env.example", ".j2", ".tpl", ".service",
    ".gradle", ".plist", ".config",
}
CONFIG_NAMES = {
    "dockerfile", "containerfile", "nginx.conf", "httpd.conf", "apache2.conf", "ssl.conf",
    "haproxy.cfg", "caddyfile", "sshd_config", "ssh_config", "openssl.cnf", "makefile",
    "procfile", "jenkinsfile", "vagrantfile", "docker-compose.yml", "docker-compose.yaml",
}
DOC_EXT = {".md", ".mdx", ".rst", ".txt", ".adoc"}

KEY_EXT = {".pem", ".key", ".crt", ".cer", ".der", ".p8", ".p12", ".pfx", ".jks",
           ".keystore", ".ppk", ".pub", ".csr", ".asc", ".gpg"}
PRIVATE_KEY_NAMES = {"id_rsa", "id_dsa", "id_ecdsa", "id_ed25519", "id_ecdsa_sk", "id_ed25519_sk"}

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "bower_components", "jspm_packages", "dist",
    "build", "out", "target", ".next", ".nuxt", ".svelte-kit", ".output", "coverage",
    ".nyc_output", "__pycache__", ".venv", "venv", "env", ".env", ".tox", ".nox",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", ".gradle", ".idea", ".vscode",
    ".terraform", "Pods", "DerivedData", ".cache", ".parcel-cache", ".turbo", ".yarn",
    "site-packages", ".dart_tool", ".pub-cache", "obj",
}
VENDOR_DIRS = {"vendor", "third_party", "third-party", "thirdparty", "external", "deps", "Godeps"}
TEST_DIRS = {"test", "tests", "__tests__", "spec", "specs", "testdata", "test-data",
             "fixtures", "__fixtures__", "mocks", "__mocks__", "testing", "e2e"}
TEST_FILE_RE = re.compile(
    r"(_test\.go|\.test\.[cm]?[jt]sx?|\.spec\.[cm]?[jt]sx?|^test_.*\.py|_test\.py|Tests?\.java|"
    r"Tests?\.kt|Tests?\.cs|_spec\.rb|Test\.php|_test\.rs)$"
)
SKIP_FILES = {
    "package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb",
    "poetry.lock", "pipfile.lock", "uv.lock", "pdm.lock", "cargo.lock", "go.sum",
    "composer.lock", "gemfile.lock", "packages.lock.json", "podfile.lock", "pubspec.lock",
    "mix.lock", "flake.lock", "quantum_safe.md", "claude.md", "agents.md", ".pqcignore",
}
SKIP_FILE_RE = re.compile(r"(\.min\.(js|css)|\.map|\.snap|\.svg|\.lock)$", re.IGNORECASE)
ENV_FILE_RE = re.compile(r"^\.env(\..+)?$|^.+\.env$", re.IGNORECASE)
ENV_SAFE_RE = re.compile(r"\.(example|sample|template|dist|defaults)$", re.IGNORECASE)

MAX_FILE_BYTES = 1_500_000
MAX_ENTRIES = 500_000          # discovered entries per scan (resource limit)
MAX_DEPTH = 100                # directory depth below the root (resource limit)
HEADER_READ_BYTES = 64         # key files: at most the first line, this many bytes (TS-02)
IGNORE_MAX_BYTES = 1024 * 1024  # explicit and implicit ignore files (TS-04)
IGNORE_MAX_ENTRIES = 10_000
IGNORE_MAX_LINE = 4096

# --------------------------------------------------------------------------------------
# Rules
# --------------------------------------------------------------------------------------

PQ_LINE = re.compile(r"(?i)ml-?kem|mlkem|sntrup761|x-?wing|ml-?dsa|mldsa|slh-?dsa|slhdsa")
SECURITY_CONTEXT = re.compile(
    r"(?i)sign|verif|passw|passwd|pwd|hmac|token|secret|auth|cert|credential|integrity|"
    r"digest_?auth|salt|nonce|session|csrf|otp|api_?key|private"
)
RANDOM_CONTEXT = re.compile(
    r"(?i)token|secret|key|nonce|salt|passw|otp|session|csrf|\biv\b|uuid|reset|invite"
)
# TLS 1.2 cipher-suite strings (ECDHE-RSA-AES128-GCM-SHA256, TLS_ECDHE_..._WITH_...) are not key usage.
CIPHER_LINE = re.compile(
    r"(?i)ssl_?ciphers|ciphersuites?|cipher_?suites?|cipherString|-AES\d|_WITH_|:!|"
    r"-CHACHA20|\bkx_groups\b"
)
PQ_OR_CIPHER = re.compile(PQ_LINE.pattern + "|" + CIPHER_LINE.pattern[4:], re.IGNORECASE)
IGNORE_FILE_MARKER = "pqc-scan: ignore-file"


class Rule:
    def __init__(
        self,
        rule_id: str,
        severity: str,
        category: str,
        title: str,
        pattern: str,
        advice: str,
        applies_to: Tuple[str, ...] = ("code", "config"),
        flags: int = 0,
        suppress_if: Optional[Pattern] = None,
        escalate_if: Optional[Pattern] = None,
        escalate_to: Optional[str] = None,
        require_context: Optional[Pattern] = None,
        redact_match: bool = False,
        negation_aware: bool = False,
    ):
        self.id = rule_id
        self.severity = severity
        self.category = category
        self.title = title
        self.regex = re.compile(pattern, flags)
        # Whole-file prefilter (MULTILINE so "^" anchors still work) lets most rules skip most files.
        self.prefilter = re.compile(pattern, flags | re.MULTILINE)
        self.hints: Tuple[str, ...] = ()
        self.advice = advice
        self.applies_to = applies_to
        self.suppress_if = suppress_if
        self.escalate_if = escalate_if
        self.escalate_to = escalate_to
        self.require_context = require_context
        self.redact_match = redact_match
        self.negation_aware = negation_aware


I = re.IGNORECASE

RULES: List[Rule] = [
    # ---------------- critical: broken today ----------------
    Rule("prestandard-pq", "critical", "pq-prestandard",
         "Pre-standard post-quantum name (Kyber/Dilithium/SPHINCS+/Falcon draft)",
         r"\b(?:x25519kyber768\w*|kyber(?:512|768|1024)?|dilithium[235]?|sphincs(?:\+|plus)?)\b",
         "Pre-standard versions are not interoperable with FIPS 203/204/205. Replace with "
         "ML-KEM / ML-DSA / SLH-DSA and plan dual-read for data made with the draft.",
         ("code", "config", "manifest"), I),
    Rule("jwt-alg-none", "critical", "signature",
         "JWT 'none' algorithm accepted or used",
         r"""\balg(?:orithms?)?["']?\s*(?:[:=]|===?|!==?|==)\s*\[?\s*["']none["']|["']none["']\s*(?:===?|==)\s*\w*\.?alg\b""",
         "Remove 'none'. Verifiers must use an explicit allow-list per key.", ("code", "config"), I),
    Rule("legacy-tls", "critical", "protocol",
         "Legacy TLS/SSL version enabled or referenced (SSLv2/3, TLS 1.0/1.1)",
         r"\b(?:SSLv[23]|TLSv1(?:\.[01])?(?![.\d_])|TLSv1_1|VersionTLS1[01]|PROTOCOL_TLSv1(?:_1)?\b|"
         r"PROTOCOL_SSLv[23]\b|SslProtocols\.(?:Tls|Tls11|Ssl3|Ssl2)\b|TLS1_VERSION|TLS1_1_VERSION|"
         r"SSL3_VERSION)",
         "Require TLS 1.2+ (TLS 1.3 needed for hybrid ML-KEM groups).", ("code", "config"),
         negation_aware=True),
    Rule("weak-cipher-des", "critical", "symmetric",
         "DES / 3DES",
         r"(?:\b3des\b|\btriple_?des\b|\bdes-?ede3?\b|\bdesede\b|\bdes-(?:cbc|ecb|cfb|ofb)\b|"
         r"\bEVP_des_|crypto/des\b|\bDES\.Create\b|\bTripleDES\b|[\"']DES/|\bDES3\b|"
         r"Cipher\s+import\s+DES\b|\bDESCryptoServiceProvider\b)",
         "Replace with AES-256-GCM or ChaCha20-Poly1305; keep a decrypt-only legacy path for old data.",
         ("code", "config"), I),
    Rule("weak-cipher-rc4", "critical", "symmetric", "RC4 / ARC4",
         r"\b(?:rc4|arc4|arcfour)\b|\bEVP_rc4\b",
         "Replace with AES-256-GCM or ChaCha20-Poly1305.", ("code", "config"), I),
    Rule("ecb-mode", "critical", "symmetric", "ECB mode (or Java 'AES' default = ECB)",
         r"(?:\bMODE_ECB\b|\bmodes\.ECB\(|/ECB/|\bCipherMode\.ECB\b|\baes-\d{3}-ecb\b|\bEVP_aes_\d+_ecb\b|"
         r"\bNewECB\w*|Cipher\.getInstance\(\s*\"AES\"\s*\))",
         "Use an AEAD mode: AES-256-GCM (or GCM-SIV) / ChaCha20-Poly1305.", ("code", "config"), I),
    Rule("ssh-dss", "critical", "signature", "ssh-dss (DSA) SSH keys/algorithms",
         r"\bssh-dss\b", "Remove DSA SSH keys and algorithms.", ("code", "config", "keyfile"), I),
    Rule("weak-hash-md5", "low", "hash", "MD5 (critical if used for security)",
         r"(?<![A-Za-z0-9_])md5(?![0-9a-z])|\bEVP_md5\b",
         "Fine for cache keys/ETags/checksums. For signatures, passwords, MACs or integrity "
         "against attackers: use SHA-384/SHA-512/SHA3 (HMAC-SHA-256 for MACs, argon2id for passwords).",
         ("code", "config"), I, escalate_if=SECURITY_CONTEXT, escalate_to="critical"),
    Rule("weak-hash-sha1", "low", "hash", "SHA-1 (critical if used for security)",
         r"(?<![A-Za-z0-9_])sha[-_]?1(?![0-9])|hmac[-_]?sha1(?![0-9])|\bEVP_sha1\b",
         "Fine for git object IDs and non-security checksums. For signatures, certificates, "
         "passwords or new MACs: use SHA-384+ (HMAC-SHA-256+).",
         ("code", "config"), I, escalate_if=SECURITY_CONTEXT, escalate_to="critical"),

    # ---------------- high: harvest-now-decrypt-later exposure ----------------
    Rule("rsa-encryption", "high", "key-transport",
         "RSA encryption / key wrapping (quantum-vulnerable confidentiality)",
         r"(?:publicEncrypt|privateDecrypt|EncryptOAEP|DecryptOAEP|EncryptPKCS1v15|DecryptPKCS1v15|"
         r"padding\.OAEP|PKCS1_OAEP|PKCS1_v1_5|\bRSA-OAEP(?:-\d+)?\b|\bRSA1_5\b|RSA/ECB/|RSA/NONE/|"
         r"RSAEncryptionPadding|RSA_public_encrypt|RSA_private_decrypt|openssl_public_encrypt|"
         r"openssl_private_decrypt|\bOaep::new|Pkcs1v15Encrypt|\bpublic_encrypt\b|\bprivate_decrypt\b|"
         r"RSAES_OAEP_SHA_(?:1|256)|RSA_DECRYPT_OAEP\w*|RSA_OAEP_\d+)",
         "Harvest-now-decrypt-later risk. Move to hybrid ML-KEM-768 (+X25519) + AES-256-GCM, or "
         "symmetric KMS envelope encryption. Keep RSA decrypt for old data until re-encrypted.",
         ("code", "config"), I),
    Rule("ecdh-dh", "high", "key-exchange",
         "ECDH / X25519 / DH / ECIES / sealed boxes (quantum-vulnerable key agreement)",
         r"(?:(?-i:\bECDHE?\b)|ECDH-ES|createECDH|ECDiffieHellman|KeyAgreement\.getInstance|"
         r"\bX25519\b|\bX448\b|x25519_dalek|\bcurve25519\b|crypto_box(?:_seal|_easy|_open)?\b|"
         r"crypto_scalarmult|\bSealedBox\b|sealed_?box|nacl\.public|nacl/box|"
         r"\bdiffieHellman\b|createDiffieHellman|(?-i:\bDHE\b)|ecdh\.(?:P256|P384|P521|X25519)|"
         r"ring::agreement|\bECIES\b|\bXDH\b|EVP_PKEY_X25519|EVP_PKEY_DH\b|ECDH_compute_key|"
         r"DH_compute_key|X25519PrivateKey|X25519PublicKey|ec\.ECDH|DHKEM|tweetnacl.*\bbox\b|"
         r"\bnacl\.box\b|sodium_crypto_box|RbNaCl::Box|KEY_AGREEMENT)",
         "Harvest-now-decrypt-later risk. Use hybrid ML-KEM (X25519MLKEM768 in TLS; library hybrid "
         "KEM / HPKE PQ suite / X-Wing for app-level encryption).",
         ("code", "config"), I, suppress_if=PQ_OR_CIPHER),
    Rule("tls-groups-pinned", "high", "tls-config",
         "TLS curve/group list set without a hybrid ML-KEM group",
         r"(?:ssl_ecdh_curve|\becdhCurve\b|\becdh_curves?\b|set_ecdh_curve|CurvePreferences|"
         r"curvePreferences|jdk\.tls\.namedGroups|setNamedGroups|SSL_CTX_set1_(?:curves|groups)(?:_list)?|"
         r"ssl-default-(?:bind|server)-curves|SSLOpenSSLConfCmd\s+(?:Groups|Curves)|\bkx_groups\b|"
         r"ssl-ecdh-curve|\bset_groups\b|DEFAULT_ECDH_CURVE|\bssl_groups\b|"
         r"(?-i:^\s*Groups\s*=\s*[\w:-]*(?:X25519|X448|P-\d{3}|secp|prime|ffdhe)))",
         "Put X25519MLKEM768 first (keep X25519 fallback), or remove the override so the PQ-capable "
         "library default applies.",
         ("code", "config"), I, suppress_if=re.compile(r"(?i)mlkem|\bauto\b")),
    Rule("ssh-kex-pinned", "high", "ssh-config",
         "SSH KexAlgorithms pinned without a post-quantum hybrid",
         r"\bKexAlgorithms\b|\bkex_algorithms\b",
         "Delete the pin (OpenSSH 10+ defaults to mlkem768x25519-sha256) or put "
         "mlkem768x25519-sha256,sntrup761x25519-sha512 first.",
         ("code", "config"), I, suppress_if=re.compile(r"(?i)mlkem|sntrup")),
    Rule("godebug-pq-off", "high", "tls-config", "Go GODEBUG disables post-quantum TLS",
         r"tls(?:secp)?mlkem\s*=\s*0|tlskyber\s*=\s*0",
         "Remove it so Go's default hybrid ML-KEM key exchange applies.", ("code", "config")),
    Rule("pgp-encrypt", "high", "key-transport", "PGP/GPG public-key encryption",
         r"(?:\bgpg2?\s+[^\n]*(?:--encrypt\b|\s-e\b|--recipient\b)|openpgp\.encrypt\b|"
         r"\bpgp\.encrypt\b|gpg\.encrypt\b|encrypt_file\()",
         "Archives/backups encrypted to RSA/ECC PGP keys are harvest-now targets. Use symmetric KMS "
         "keys or an OpenPGP implementation with ML-KEM composite encryption.",
         ("code", "config"), I),
    Rule("private-key-inline", "high", "secret",
         "Private key material embedded in a file (value not shown)",
         r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED |PGP )?PRIVATE KEY(?: BLOCK)?-----",
         "Do not read or print it. Tell the user: move it to a secret manager and rotate it.",
         ("code", "config", "doc"), 0, redact_match=True),

    # ---------------- medium: signatures / authentication ----------------
    Rule("rsa-keys-signatures", "medium", "signature",
         "RSA keys / signatures (high if the key is used for encryption)",
         r"(?:generateKeyPair(?:Sync)?\(\s*[\"']rsa|rsa\.GenerateKey|rsa\.generate_private_key|"
         r"\bRSA\.generate\b|\bRSA\.Create\b|RSACryptoServiceProvider|"
         r"KeyPairGenerator\.getInstance\(\s*\"RSA\"|SignPKCS1v15|SignPSS|\bSHA\d+with(?:RSA|RSAandMGF1)\b|"
         r"\bRSASSA|\bRS(?:256|384|512)\b|\bPS(?:256|384|512)\b|\brsa-sha2-\d+\b|\bRSA_sign\b|"
         r"EVP_PKEY_RSA\b|OPENSSL_KEYTYPE_RSA|RsaPrivateKey|from\s+Crypto\.PublicKey\s+import\s+RSA|"
         r"OpenSSL::PKey::RSA|new\s+NodeRSA|RSASignaturePadding|ring::signature::RSA|"
         r"SecurityAlgorithms\.Rsa|JWSAlgorithm\.(?:RS|PS)\d+|SignatureAlgorithm\.(?:RS|PS)\d+|"
         r"\bssh-rsa\b|openssl\s+genrsa|\bRSA_\d{4}\b|-newkey\s+rsa)",
         "Signatures: plan ML-DSA-65 behind an algorithm ID (verify both, then sign new). "
         "If this key encrypts/wraps data, treat it as high (harvest-now risk).",
         ("code", "config", "keyfile"), I, suppress_if=PQ_OR_CIPHER),
    Rule("ec-signatures", "medium", "signature",
         "ECDSA / EdDSA / named curves (quantum-vulnerable signatures)",
         r"(?:\bECDSA\b|\becdsa\.|\bES(?:256|384|512)K?\b|\bEdDSA\b|\bEd25519\b|\bEd448\b|ed25519_dalek|"
         r"Ed25519PrivateKey|ec\.generate_private_key|generateKeyPair(?:Sync)?\(\s*[\"'](?:ec|ed25519|ed448)[\"']|"
         r"KeyPairGenerator\.getInstance\(\s*\"(?:EC|Ed25519|Ed448|EdDSA)\"|\bSHA\d+withECDSA\b|"
         r"ECDsa\.Create|\bsecp256k1\b|\bsecp256r1\b|\bprime256v1\b|\bsecp384r1\b|\bsecp521r1\b|"
         r"\bP-(?:256|384|521)\b|\bcrypto_sign(?:_detached|_keypair)?\b|nacl\.signing|"
         r"require\(\s*[\"']elliptic[\"']\s*\)|from\s+[\"']elliptic[\"']|SecurityAlgorithms\.Ecdsa|"
         r"JWSAlgorithm\.(?:ES\d+|EdDSA)|SignatureAlgorithm\.ES\d+|\becdsa-sha2-nistp\d+\b|"
         r"\bssh-ed25519\b|EVP_PKEY_EC\b|OPENSSL_KEYTYPE_EC|\bECC_NIST_P\d+\b|\bECC_SECG_P256K1\b|"
         r"openssl\s+ecparam)",
         "Plan ML-DSA-65 (SLH-DSA for long-lived roots) behind an algorithm ID; verify both, sign new. "
         "Short-lived auth signatures are lower priority than key exchange.",
         ("code", "config", "keyfile"), I, suppress_if=PQ_OR_CIPHER),
    Rule("dsa", "medium", "signature", "DSA signatures (deprecated)",
         r"(?<![-_A-Za-z0-9])DSA(?![-_A-Za-z0-9])|crypto/dsa\b|\bdsa\.GenerateKey|\bSHA\d*withDSA\b|"
         r"dsa\.generate_private_key",
         "DSA is deprecated (FIPS 186-5). Move to ML-DSA (or Ed25519/ECDSA as an interim behind an algorithm ID).",
         ("code", "config"), 0, suppress_if=re.compile(r"(?i)(?:ml|slh|ec|ed|fn)-?dsa")),
    Rule("cert-or-key-generation", "medium", "pki",
         "Certificate / key generation commands or APIs",
         r"(?:x509\.CreateCertificate|X509v3CertificateBuilder|x509\.CertificateBuilder\(|"
         r"openssl\s+req\s|ssh-keygen\s+[^\n]*-t\s*(?:rsa|ecdsa|ed25519|dsa)\b|"
         r"CertificateRequest\(|cfssl\s+gencert|step\s+certificate\s+create)",
         "Check the key algorithm. Internal PKI you control can move to ML-DSA (root first); public "
         "WebPKI certs stay RSA/ECDSA for now (TODO(pqc)).",
         ("code", "config"), I, suppress_if=PQ_LINE),
    Rule("kms-asymmetric-spec", "medium", "kms",
         "Cloud KMS asymmetric key spec (high if used for ENCRYPT_DECRYPT / KEY_AGREEMENT)",
         r"(?:customer_master_key_spec|key_spec|KeySpec|keySpec|algorithm)\s*[=:]\s*[\"']?"
         r"(?:RSA_\d+|ECC_\w+|RSA_DECRYPT_\w+|RSA_SIGN_\w+|EC_SIGN_\w+)",
         "Use symmetric KMS keys for data encryption; ML-DSA key specs for signing where the KMS offers them.",
         ("code", "config"), I),
    Rule("pq-prototype-lib", "medium", "library",
         "liboqs / oqs-provider (research/prototyping library)",
         r"(?:\bliboqs\w*|oqs-?provider|open-quantum-safe|^\s*import\s+oqs\b|^\s*from\s+oqs\b)",
         "liboqs states it is not recommended for production. Use OpenSSL 3.5+, BoringSSL/AWS-LC, "
         "or your language's standard library for production.",
         ("code", "config", "manifest"), I),
    Rule("insecure-random", "medium", "randomness",
         "Non-cryptographic RNG used near security-sensitive values",
         r"(?:Math\.random\(\)|\brandom\.(?:random|randint|choice|choices|getrandbits|randrange)\(|"
         r"new\s+Random\(|java\.util\.Random\b|\brand\.(?:Intn|Int|Read|Seed)\(|\"math/rand(?:/v2)?\"|"
         r"\bmt_rand\(|\brand\(\)|\bsrand\(|\bRandom\.new\b|System\.Random\b)",
         "Use the OS CSPRNG (crypto/rand, secrets, crypto.randomBytes/getRandomValues, SecureRandom, "
         "RandomNumberGenerator).",
         ("code",), 0, require_context=RANDOM_CONTEXT),

    # ---------------- low ----------------
    Rule("cbc-unauthenticated", "low", "symmetric",
         "CBC mode (no built-in integrity; padding-oracle risk unless MAC'd)",
         r"(?:\baes-\d{3}-cbc\b|/CBC/|\bMODE_CBC\b|\bmodes\.CBC\(|\bCipherMode\.CBC\b|\bEVP_aes_\d+_cbc\b|NewCBC(?:En|De)crypter)",
         "Not a quantum issue. Use an AEAD (AES-256-GCM / ChaCha20-Poly1305) for new data; keep a "
         "decrypt-only path for old records.", ("code", "config"), I, suppress_if=CIPHER_LINE),
    Rule("aes-128", "low", "symmetric", "AES-128 (fine today; AES-256 for new/long-lived data, CNSA 2.0)",
         r"(?:\baes-?128\w*|\bAES_128\w*|\bAes128\w*|EVP_aes_128_\w+|bit_length\s*=\s*128|"
         r"keySize\s*[:=]\s*128\b|key_size\s*=\s*128\b|\bA128(?:GCM|CBC-HS256|KW)\b)",
         "Not broken by quantum computers in practice. Use AES-256 for new code and long-lived data.",
         ("code", "config"), I, suppress_if=CIPHER_LINE),

    # ---------------- info: post-quantum already present ----------------
    Rule("pq-present", "info", "pq",
         "Post-quantum algorithm already referenced",
         r"(?:\bml-?kem(?:-?(?:512|768|1024))?\b|\bmlkem\w*|\bml-?dsa(?:-?(?:44|65|87))?\b|\bmldsa\w*|"
         r"\bslh-?dsa[\w-]*|\bx-?wing\b|sntrup761\w*|X25519MLKEM768|SecP256r1MLKEM768|SecP384r1MLKEM1024)",
         "Good. Confirm the library is vetted and that classical fallback/dual-read is intentional.",
         ("code", "config", "manifest"), I),
]

# Literal keywords (lowercase). Every possible match of a rule contains at least one of its hints,
# so a line/file without any hint can skip that rule's (slow, case-insensitive) regex entirely.
# tests/test_pqc_scan.py verifies that hints never change results.
RULE_HINTS = {
    "prestandard-pq": ("kyber", "dilithium", "sphincs"),
    "jwt-alg-none": ("none",),
    "legacy-tls": ("sslv", "tlsv1", "versiontls1", "protocol_", "sslprotocols", "tls1_", "ssl3_"),
    "weak-cipher-des": ("3des", "triple", "des-", "desede", "evp_des", "crypto/des", "des.create",
                        "des/", "des3", "import des", "descryptoserviceprovider"),
    "weak-cipher-rc4": ("rc4", "arcfour"),
    "ecb-mode": ("ecb", "getinstance("),
    "ssh-dss": ("ssh-dss",),
    "weak-hash-md5": ("md5",),
    "weak-hash-sha1": ("sha1", "sha-1", "sha_1"),
    "rsa-encryption": ("encrypt", "decrypt", "oaep", "pkcs1", "rsa"),
    "ecdh-dh": ("ecdh", "x25519", "x448", "curve25519", "crypto_box", "scalarmult", "sealed", "nacl",
                "diffie", "dhe", "agreement", "ecies", "xdh", "evp_pkey_dh", "dh_compute", "dhkem", "box"),
    "tls-groups-pinned": ("curve", "groups"),
    "ssh-kex-pinned": ("kex",),
    "godebug-pq-off": ("tlsmlkem", "tlssecpmlkem", "tlskyber"),
    "pgp-encrypt": ("gpg", "pgp", "encrypt_file"),
    "private-key-inline": ("private key",),
    "rsa-keys-signatures": ("rsa", "signpkcs1", "signpss", "rs256", "rs384", "rs512", "ps256", "ps384", "ps512"),
    "ec-signatures": ("ecdsa", "es256", "es384", "es512", "eddsa", "ed25519", "ed448", "ec.generate", "'ec'",
                      '"ec"', "secp", "prime256", "p-256", "p-384", "p-521", "crypto_sign", "nacl.signing",
                      "elliptic", "nistp", "evp_pkey_ec", "keytype_ec", "ecc_", "ecparam"),
    "dsa": ("dsa",),
    "cert-or-key-generation": ("x509", "certificate", "openssl", "ssh-keygen", "cfssl"),
    "kms-asymmetric-spec": ("rsa_", "ecc_", "ec_sign"),
    "pq-prototype-lib": ("oqs", "open-quantum-safe"),
    "insecure-random": ("random", "rand.", "math/rand", "mt_rand", "rand(", "srand("),
    "aes-128": ("128",),
    "cbc-unauthenticated": ("cbc",),
    "pq-present": ("kem", "dsa", "wing", "sntrup"),
}
for _r in RULES:
    _r.hints = RULE_HINTS.get(_r.id, ())

# Dependencies: (ecosystem manifests, regex for package name, severity, note)
DEP_MANIFESTS = {
    "npm": {"package.json"},
    "python": {"requirements.txt", "requirements-dev.txt", "requirements.in", "pyproject.toml",
               "pipfile", "setup.py", "setup.cfg", "environment.yml"},
    "go": {"go.mod"},
    "rust": {"cargo.toml"},
    "java": {"pom.xml", "build.gradle", "build.gradle.kts", "libs.versions.toml"},
    "ruby": {"gemfile", "*.gemspec"},
    "php": {"composer.json"},
    "dotnet": {"*.csproj", "*.fsproj", "*.vbproj", "packages.config", "directory.packages.props"},
}

DEPENDENCIES = {
    "npm": [
        ("node-rsa", "medium", "Classical RSA only; move RSA use behind the crypto module, plan ML-KEM/ML-DSA."),
        ("ursa", "medium", "Unmaintained RSA library; replace with node:crypto."),
        ("elliptic", "medium", "Classical ECC; has had signature-malleability CVEs; prefer node:crypto."),
        ("eccrypto", "high", "ECIES encryption (harvest-now risk); move to hybrid ML-KEM."),
        ("tweetnacl", "medium", "X25519/Ed25519 only; box() is harvest-now exposed."),
        ("libsodium-wrappers", "medium", "crypto_box / sealed boxes are harvest-now exposed; no ML-KEM."),
        ("crypto-js", "low", "Discontinued; passphrase AES uses an MD5-based KDF. Use node:crypto/WebCrypto."),
        ("node-forge", "low", "Pure-JS crypto; prefer native node:crypto for new code."),
        ("jsonwebtoken", "info", "Check alg (RS/ES/PS = classical); no ML-DSA support known."),
        ("jose", "info", "Check alg values and whether the installed version supports ML-DSA (RFC 9964)."),
        ("openpgp", "info", "Check whether v6 + PQC (ML-KEM composite) encryption is available/used."),
        ("crystals-kyber", "critical", "Pre-standard Kyber; not FIPS 203 ML-KEM."),
        ("pqc-kyber", "critical", "Pre-standard Kyber; not FIPS 203 ML-KEM."),
        ("@noble/post-quantum", "info", "Pure-JS PQ; review audit status for the algorithms used; pin versions."),
        ("@noble/curves", "info", "Classical ECC (secp256k1/P-256/ed25519/x25519); check uses."),
        ("@noble/ed25519", "info", "Ed25519 signatures (classical)."),
    ],
    "python": [
        ("pycrypto", "critical", "Dead project with known vulnerabilities; use pyca/cryptography."),
        ("pycryptodome", "info", "Check RSA/ECC/ECB/DES uses; no ML-KEM/ML-DSA."),
        ("pycryptodomex", "info", "Check RSA/ECC/ECB/DES uses; no ML-KEM/ML-DSA."),
        ("rsa", "medium", "Pure-Python RSA; replace with pyca/cryptography; plan ML-KEM/ML-DSA."),
        ("ecdsa", "medium", "Pure-Python ECDSA (timing side channels per its README); use pyca/cryptography."),
        ("pynacl", "medium", "X25519/Ed25519; Box/SealedBox are harvest-now exposed."),
        ("cryptography", "info", "ML-KEM/ML-DSA need >=48 with OpenSSL 3.5+ (>=47 on AWS-LC/BoringSSL)."),
        ("pyopenssl", "info", "Check TLS context options and key types."),
        ("pyjwt", "info", "Check algorithms; RS/ES/PS/EdDSA are classical."),
        ("python-jose", "info", "Check algorithms; consider maintained alternatives (joserfc, authlib)."),
        ("paramiko", "info", "Check KEX support for mlkem768x25519-sha256 / sntrup761."),
        ("m2crypto", "info", "Check algorithms; consider pyca/cryptography."),
        ("liboqs-python", "medium", "Prototype-only library (liboqs)."),
        ("kyber-py", "critical", "Educational pure-Python Kyber/ML-KEM; not for production."),
        ("dilithium-py", "critical", "Educational pure-Python Dilithium/ML-DSA; not for production."),
        ("pqcrypto", "medium", "Check provenance and maintenance; prefer pyca/cryptography >=48."),
    ],
    "go": [
        ("golang.org/x/crypto", "info", "Check ssh, nacl/box, curve25519, ed25519 uses."),
        ("github.com/golang-jwt/jwt", "info", "Check SigningMethod (RS/ES/PS/EdDSA are classical)."),
        ("github.com/cloudflare/circl", "info", "Has PQ (ML-KEM/ML-DSA/X-Wing); prefer stdlib crypto/mlkem, crypto/mldsa where available."),
        ("github.com/open-quantum-safe/liboqs-go", "medium", "Prototype-only library (liboqs)."),
    ],
    "rust": [
        ("rsa", "medium", "Classical RSA (and had the Marvin timing issue); plan ML-KEM/ML-DSA."),
        ("x25519-dalek", "high", "X25519 key agreement (harvest-now risk); hybrid with ML-KEM."),
        ("ed25519-dalek", "medium", "Ed25519 signatures (classical)."),
        ("p256", "medium", "Classical P-256."),
        ("p384", "medium", "Classical P-384."),
        ("k256", "medium", "Classical secp256k1."),
        ("ring", "info", "ring has no ML-KEM; rustls PQ needs the aws-lc-rs provider."),
        ("aws-lc-rs", "info", "Provides ML-KEM (and ML-DSA in recent versions)."),
        ("jsonwebtoken", "info", "Check algorithms; RS/ES/PS/EdDSA are classical."),
        ("crypto_box", "high", "X25519 box encryption (harvest-now risk)."),
        ("pqcrypto", "medium", "Check provenance/maintenance; prefer aws-lc-rs."),
        ("oqs", "medium", "Prototype-only library (liboqs)."),
    ],
    "java": [
        (r"bcprov[\w.-]*", "info", "Bouncy Castle: has ML-KEM/ML-DSA/SLH-DSA in recent versions; check version and uses."),
        (r"bcpkix[\w.-]*", "info", "Bouncy Castle PKIX: check certificate key algorithms."),
        (r"jjwt[\w.-]*", "info", "Check SignatureAlgorithm (RS/ES/PS = classical)."),
        (r"nimbus-jose-jwt", "info", "Check JWSAlgorithm; check ML-DSA support in installed version."),
        (r"java-jwt", "info", "Check Algorithm (RSA/ECDSA = classical)."),
        (r"jsch", "info", "Check KEX support for PQ hybrids."),
        (r"liboqs-java", "medium", "Prototype-only library (liboqs)."),
    ],
    "ruby": [
        ("rbnacl", "medium", "X25519/Ed25519; Box is harvest-now exposed."),
        ("jwt", "info", "Check algorithms (RS/ES/PS/EdDSA are classical)."),
        ("ed25519", "medium", "Ed25519 signatures (classical)."),
        ("net-ssh", "info", "Check KEX support for PQ hybrids."),
    ],
    "php": [
        ("phpseclib/phpseclib", "info", "Check RSA/EC uses."),
        ("firebase/php-jwt", "info", "Check algorithms (RS/ES = classical)."),
        ("lcobucci/jwt", "info", "Check signers (RSA/ECDSA = classical)."),
        ("paragonie/sodium_compat", "medium", "crypto_box / sealed boxes are harvest-now exposed."),
    ],
    "dotnet": [
        ("BouncyCastle.Cryptography", "info", "Check version for ML-KEM/ML-DSA; check uses."),
        ("Portable.BouncyCastle", "low", "Old BC fork; move to BouncyCastle.Cryptography."),
        ("System.IdentityModel.Tokens.Jwt", "info", "Check SecurityAlgorithms (Rsa*/Ecdsa* = classical)."),
        ("jose-jwt", "info", "Check algorithms."),
        ("SSH.NET", "info", "Check KEX support for PQ hybrids."),
    ],
}

# --------------------------------------------------------------------------------------
# Redaction
# --------------------------------------------------------------------------------------

_SECRET_KEY = re.compile(
    r"(?i)\b([\w.-]*(?:secret|passw(?:or)?d|pwd|token|api[_-]?key|private[_-]?key|access[_-]?key|"
    r"client[_-]?secret|credential|auth[_-]?key|signing[_-]?key|encryption[_-]?key)[\w.-]*)"
    r"((?:\\?[\"'])?\s*[:=]\s*)"
)
# Same keys as _SECRET_KEY, anchored on the keyword instead of a leading word run, so one
# search over a whole file stays linear (NFR-04). It matches a superset of _SECRET_KEY's
# assignments, so it can only mask more, never less.
_SECRET_KEY_SCAN = re.compile(
    r"(?i)(?:secret|passw(?:or)?d|pwd|token|api[_-]?key|private[_-]?key|access[_-]?key|"
    r"credential|auth[_-]?key|signing[_-]?key|encryption[_-]?key)[\w.-]*"
    r"(?:\\?[\"'])?\s*[:=]\s*"
)
_UNQUOTED = re.compile(r"[^\"'`\s,;}]+")
_LONG_BLOB = re.compile(r"[A-Za-z0-9+/_=-]{40,}")
_HEX_BLOB = re.compile(r"\b[0-9a-fA-F]{32,}\b")
_LITERALS = {"none", "null", "true", "false", "undefined"}
_CODE_PREFIX_WORDS = {"new", "await", "self", "this", "typeof", "yield"}
_DOTTED_REF = re.compile(r"[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+")
_CALL_AFTER = re.compile(r"\s*[A-Za-z_$][\w$.]*\s*\(")


_SAFE_REF_EXPR = re.compile(
    r"(?:(?:new|await|typeof|yield)\s+)?(?:self\.|this\.)?[A-Za-z_$][\w$]*"
    r"(?:\.[A-Za-z_$][\w$]*|\((?:[^()\"'`]|\([^()\"'`]*\))*\))*")
_END_OF_VALUE = re.compile(r"\s*(?:[,;)\]}]\s*)*(?:(?:#|//)[^\"'`]*)?$")
_AFTER_LITERAL = re.compile(r"\s*(?:$|[,;)\]}]|#|//|/\*)")
_ABS_PATH = re.compile(
    r"(?<![\w.:/\\-])(?:/(?:[^\s\"'`/<>|;,()]+/)+[^\s\"'`<>|;,()]*"
    r"|/(?:tmp|home|Users|root|var|etc|opt|private|mnt|srv|usr)\b[^\s\"'`<>|;,()]*"
    r"|[A-Za-z]:[\\/][^\s\"'`<>|;,]*|\\\\[^\s\"'`<>|;,]+)")


def _safe_code_value(value: str, rest: str) -> bool:
    """In source code only: the whole value is kept when it is clearly a reference (a
    call without literal arguments, a dotted reference, or `new X(...)`-style) and nothing
    but closing punctuation or a comment follows. Anything else is masked to the end of
    the line (TS-01, R02)."""
    m = _SAFE_REF_EXPR.match(rest)
    if not m or not _END_OF_VALUE.match(rest[m.end():]):
        return False
    expr = m.group(0)
    return "(" in expr or "." in expr


def _quoted_end(rest: str) -> Optional[int]:
    """Index just past the closing quote of a literal at the start of rest, or None if
    the literal is not closed on this line (ambiguous)."""
    if rest[:3] in ('"""', "'''"):
        q = rest[:3]
    else:
        q = rest[:2] if rest[:1] == "\\" else rest[:1]
    i, esc = len(q), False
    while i < len(rest):
        if rest.startswith(q, i) and not esc:
            return i + len(q)
        c = rest[i]
        esc = (c == "\\" and not esc)
        i += 1
    return None


def _redact(line: str, kind: Optional[str] = None) -> Optional[str]:
    """Mask secret-shaped values, failing closed (TS-01, R02). A closed literal is masked;
    when anything other than closing punctuation or a comment follows it (concatenation,
    formatting, a second operand), the rest of the line is masked too. An unquoted value
    is kept only when it is a literal null or boolean in code, or a clear reference;
    otherwise it is masked to the end of the line. Returns None when a secret literal is
    not closed on this line; callers then print a rule-only snippet."""
    out, pos = [], 0
    for m in _SECRET_KEY.finditer(line):
        if m.start() < pos:
            continue
        vstart = m.end()
        out.append(line[pos:vstart])
        rest = line[vstart:]
        if (rest[:1] and rest[:1] in "\"'`") or rest[:2] in ("\\\"", "\\'"):
            end = _quoted_end(rest)
            if end is None:
                return None
            q = rest[:3] if rest[:3] in ('"""', "'''") else (rest[:2] if rest[:1] == "\\" else rest[:1])
            out.append(q + "[REDACTED]" + q)
            pos = vstart + end
            if not _AFTER_LITERAL.match(line[pos:]):
                out.append(" [REDACTED]")
                pos = len(line)
                break
            continue
        if rest[:1] in "fFrRbBuU" and rest[1:2] in "\"'" or rest[:2].lower() in ("rb", "br", "fr", "rf") and rest[2:3] in "\"'":
            out.append("[REDACTED]")  # prefixed literal (f-string, raw, bytes): mask the rest
            pos = len(line)
            break
        mv = _UNQUOTED.match(rest)
        if not mv:
            if rest.strip() == "" or rest.lstrip()[:1] in "([{":
                out.append("[REDACTED]" if rest.strip() else rest)
                pos = len(line)
                break
            pos = vstart
            continue
        value = mv.group(0)
        tail = rest[len(value):]
        literal = value.lower() in _LITERALS and kind != "config" and _END_OF_VALUE.match(tail)
        if literal or (kind == "code" and _safe_code_value(value, rest)):
            out.append(rest.rstrip("\n"))
            pos = len(line)
            break
        out.append("[REDACTED]")
        pos = len(line)
        break
    out.append(line[pos:])
    text = "".join(out)
    text = _LONG_BLOB.sub("[REDACTED]", text)
    text = _HEX_BLOB.sub("[REDACTED]", text)
    return _ABS_PATH.sub("[path]", text)


_YAML_BLOCK = re.compile(r"[|>][+-]?\d*[+-]?\s*(?:#.*)?$")


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" \t"))


def secret_continuation_lines(lines: List[str], kind: str) -> Set[int]:
    """Line numbers (1-based) that continue a secret-valued assignment from an earlier
    line: an unclosed literal (including triple-quoted strings and template literals), a
    trailing backslash, an open bracket, or a YAML block or plain multi-line scalar. A
    finding on such a line gets a rule-only snippet, because the value cannot be told
    apart from code there (TS-01, R02). Only lines holding a secret-shaped key start a
    continuation, and they are found with one search over the joined text (NFR-04)."""
    masked: Set[int] = set()
    n_lines = len(lines)
    text = "\n".join(lines)
    last = {}
    idx, at, line_start = 0, 0, 0
    for m in _SECRET_KEY_SCAN.finditer(text):
        idx += text.count("\n", at, m.start())  # matches come in order, so counting is incremental
        at = m.start()
        line_start = text.rfind("\n", 0, at) + 1
        last[idx] = m.end() - line_start  # the last key on each line decides
    resume = 0
    for idx in sorted(last):
        if idx < resume:
            continue
        line = lines[idx]
        state = _continuation_state(line, line[last[idx]:], kind)
        i = idx + 1
        while state is not None and i < n_lines:
            nxt = lines[i]
            if state[0] == "indent":
                if nxt.strip() == "" or _indent(nxt) > state[1]:
                    masked.add(i + 1)
                    i += 1
                    continue
                break
            masked.add(i + 1)
            i += 1
            if state[0] == "quote":
                if _close_quote(nxt, state[1]) is not None:
                    state = None
            elif state[0] == "backslash":
                if not nxt.rstrip().endswith("\\"):
                    state = None
            else:
                depth = state[1] + _bracket_delta(nxt)
                state = ("bracket", depth) if depth > 0 else None
        resume = i
    return masked


def _continuation_state(line: str, rest: str, kind: str):
    stripped = rest.strip()
    q = rest[:3] if rest[:3] in ('"""', "\'\'\'") else rest[:1]
    if q and q in ('"""', "\'\'\'", '"', "'", "`") and _quoted_end(rest) is None:
        return ("quote", q)
    if kind == "config" and (stripped == "" or _YAML_BLOCK.match(stripped) or stripped[:1] not in "[{"):
        return ("indent", _indent(line))
    if line.rstrip().endswith("\\"):
        return ("backslash",)
    if _bracket_delta(rest) > 0:
        return ("bracket", _bracket_delta(rest))
    return None


def _close_quote(line: str, q: str) -> Optional[int]:
    i, esc = 0, False
    while i < len(line):
        if line.startswith(q, i) and not esc:
            return i
        esc = (line[i] == "\\" and not esc)
        i += 1
    return None


def _bracket_delta(text: str) -> int:
    return sum(text.count(c) for c in "([{") - sum(text.count(c) for c in ")]}")


_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def clean(s: str) -> str:
    """Escape control characters and line breaks so scanned data cannot forge output lines."""
    s = s.replace("\r", "\\r").replace("\n", "\\n")
    return _CONTROL.sub(lambda m: "\\x%02x" % ord(m.group(0)), s)


def _finish_snippet(out: Optional[str], rule_id: str, max_len: int = 180) -> str:
    if out is None:
        return "[redacted: rule {}]".format(rule_id)
    out = clean(out).strip()
    if len(out) > max_len:
        out = out[: max_len - 1] + "…"
    return out


def redact(line: str, max_len: int = 180, kind: Optional[str] = None) -> str:
    out = _redact(line, kind)
    if out is None:
        return "[REDACTED]"
    out = clean(out).strip()
    if len(out) > max_len:
        out = out[: max_len - 1] + "…"
    return out


# --------------------------------------------------------------------------------------
# Scanning
# --------------------------------------------------------------------------------------


class Finding:
    __slots__ = ("rule", "severity", "category", "title", "path", "line", "snippet", "advice")

    def __init__(self, rule, severity, category, title, path, line, snippet, advice):
        self.rule = rule
        self.severity = severity
        self.category = category
        self.title = title
        self.path = clean(path)
        self.line = line
        self.snippet = clean(snippet)
        self.advice = advice

    def as_dict(self) -> Dict:
        return {k: getattr(self, k) for k in self.__slots__}


class ConfigError(Exception):
    """A local input error in a configuration input (exit 2)."""


def _inside(path: str, root: str) -> bool:
    try:
        return os.path.commonpath([os.path.normcase(path), os.path.normcase(root)]) == os.path.normcase(root)
    except ValueError:  # different drives on Windows
        return False


def _is_devnull(path: str) -> bool:
    return os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(os.devnull))


def _read_regular(path: str, limit: int) -> bytes:
    """Open a regular file without following a final link where supported and without
    blocking on FIFOs or devices; read at most limit + 1 bytes."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ConfigError("not a regular file")
        chunks, n = [], 0
        while n <= limit:
            b = os.read(fd, min(65536, limit + 1 - n))
            if not b:
                break
            chunks.append(b)
            n += len(b)
        return b"".join(chunks)
    finally:
        os.close(fd)


def _read_first_line(path: str, limit: int) -> bytes:
    """Read one byte at a time up to the first newline or limit bytes, whichever comes
    first, so no byte after the first line is ever read (TS-02)."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ConfigError("not a regular file")
        out = bytearray()
        while len(out) < limit:
            b = os.read(fd, 1)
            if not b or b == b"\n":
                break
            out += b
        return bytes(out)
    finally:
        os.close(fd)


def load_ignore_input(root: str, ignore_file: Optional[str], no_ignore: bool = False,
                      warn=None) -> Tuple[List[Tuple[str, Optional[int]]], Dict[str, Optional[str]]]:
    """TS-04. Returns (entries, record). record is {"kind": ..., "digest": ...} for
    provenance; it never contains a path. Raises ConfigError for invalid explicit input."""
    warn = warn or (lambda msg: None)
    if no_ignore:
        return [], {"kind": "no_ignore", "digest": None}
    if ignore_file is not None and _is_devnull(ignore_file):
        return [], {"kind": "null_ignore", "digest": None}
    root_real = os.path.realpath(root)
    if ignore_file is None:
        path, kind = os.path.join(root, ".pqcignore"), "implicit_ignore"
        try:
            st = os.lstat(path)
        except (FileNotFoundError, NotADirectoryError):
            # The usual case: no implicit configuration, no entries (upstream behaviour).
            return [], {"kind": kind, "digest": None}
        except OSError:
            raise ConfigError(".pqcignore exists but cannot be checked")
        target = os.path.realpath(path)
        is_link = stat.S_ISLNK(st.st_mode) or bool(
            getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))
        if (is_link or os.path.normcase(target) != os.path.normcase(os.path.join(root_real, ".pqcignore"))) \
                and not _inside(target, root_real):
            raise ConfigError(".pqcignore resolves outside the scan root")
        if not (stat.S_ISREG(st.st_mode) or is_link):
            raise ConfigError(".pqcignore is not a regular file")
        path = target
    else:
        kind = "explicit_ignore"
        if not os.path.lexists(ignore_file):
            warn("warning: ignore file not found; no ignore entries are used")
            return [], {"kind": kind, "digest": None}
        lexical = os.path.abspath(ignore_file)
        parent_resolved = os.path.join(os.path.realpath(os.path.dirname(lexical)), os.path.basename(lexical))
        target = os.path.realpath(ignore_file)
        # "Lexically inside" is judged against the root as given and as resolved, so a
        # root reached through an ancestor link (for example /var -> /private/var) is
        # handled the same way on every platform.
        lexically_inside = _inside(lexical, os.path.abspath(root)) or _inside(parent_resolved, root_real)
        if lexically_inside and not _inside(target, root_real):
            raise ConfigError("ignore file inside the root resolves outside it")
        path = target
    try:
        data = _read_regular(path, IGNORE_MAX_BYTES)
    except ConfigError as exc:
        raise ConfigError("ignore file is not a regular file") from exc
    except OSError:
        raise ConfigError("ignore file cannot be read")
    if len(data) > IGNORE_MAX_BYTES:
        raise ConfigError("ignore file exceeds 1 MiB")
    text = data.decode("utf-8", errors="replace")
    if "\ufffd" in text:
        warn("warning: ignore file has invalid UTF-8; replaced as upstream does")
    entries: List[Tuple[str, Optional[int]]] = []
    broad = 0
    for raw in text.splitlines():
        if len(raw) > IGNORE_MAX_LINE:
            raise ConfigError("ignore file has a line longer than 4096 characters")
        item = raw.split("#", 1)[0].strip()
        if not item:
            continue
        m = re.match(r"^(.*?):(\d+)$", item)
        entries.append((m.group(1), int(m.group(2))) if m else (item, None))
        if (m.group(1) if m else item) in ("*", "**", "*/*", "/"):
            broad += 1
        if len(entries) > IGNORE_MAX_ENTRIES:
            raise ConfigError("ignore file has more than 10,000 entries")
    if broad:
        warn("warning: {} broad ignore pattern(s) suppress whole trees".format(broad))
    return entries, {"kind": kind, "digest": "sha256:" + hashlib.sha256(data).hexdigest()}


def load_ignore(root: str, ignore_file: Optional[str]) -> List[Tuple[str, Optional[int]]]:
    """Upstream-compatible wrapper."""
    return load_ignore_input(root, ignore_file)[0]


def pattern_scope(pattern: str) -> str:
    """How an ignore pattern is shown in reports (TS-10, R05). Relative patterns are shown
    as written; an absolute, home-relative, drive or UNC pattern, or one that steps out
    with '..', is shown only as an opaque digest so no local path is disclosed."""
    p = pattern.replace("\\", "/")
    if p.startswith(("/", "~")) or re.match(r"^[A-Za-z]:", p) or "/../" in "/" + p + "/" or _ABS_PATH.search(pattern):
        return "opaque-pattern:sha256:" + hashlib.sha256(pattern.encode("utf-8", "replace")).hexdigest()[:16]
    return pattern


def is_ignored(rel: str, line: Optional[int], ignores: List[Tuple[str, Optional[int]]]) -> bool:
    for pattern, pline in ignores:
        if fnmatch.fnmatch(rel, pattern) or rel == pattern or rel.startswith(pattern.rstrip("/") + "/"):
            if pline is None or pline == line:
                return True
    return False


def classify(name: str) -> Optional[str]:
    lower = name.lower()
    if lower in SKIP_FILES or SKIP_FILE_RE.search(lower):
        return None
    if ENV_FILE_RE.match(name):
        # .env.example / .env.sample etc. are committed templates (no real values): scan as config.
        return "config" if ENV_SAFE_RE.search(name) else "envfile"
    if lower in PRIVATE_KEY_NAMES:
        return "keyfile"
    _, ext = os.path.splitext(lower)
    if ext in KEY_EXT:
        return "keyfile"
    for eco, names in DEP_MANIFESTS.items():
        for n in names:
            if fnmatch.fnmatch(lower, n):
                return "manifest:" + eco
    if lower.startswith("requirements") and lower.endswith(".txt"):
        return "manifest:python"
    if ext in CODE_EXT:
        return "code"
    if lower in CONFIG_NAMES or ext in CONFIG_EXT or lower.startswith("dockerfile") \
            or lower.endswith("_config") or lower.startswith("nginx") and ext in {".conf", ""}:
        return "config"
    if ext in DOC_EXT:
        return "doc"
    return None


# Header directive line forms per recognised file class (Appendix B, section B6).
_HASH = ("#",)
_SLASH = ("//", "/*")
_DIRECTIVE_BY_EXT = {}
for _e in (".py", ".pyi", ".sh", ".bash", ".zsh", ".rb", ".pl", ".pm", ".r", ".jl", ".nim", ".ex", ".exs", ".ps1",
           ".yaml", ".yml", ".toml", ".cfg", ".cnf", ".conf", ".config", ".properties", ".tf", ".tfvars", ".hcl",
           ".service", ".env.example"):
    _DIRECTIVE_BY_EXT[_e] = _HASH
for _e in (".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx", ".go", ".java", ".kt", ".kts", ".scala",
           ".groovy", ".gradle", ".c", ".h", ".cc", ".cpp", ".cxx", ".hh", ".hpp", ".cs", ".m", ".mm", ".swift",
           ".rs", ".dart", ".php", ".sol", ".zig", ".fs", ".adoc"):
    _DIRECTIVE_BY_EXT[_e] = _SLASH
_DIRECTIVE_BY_EXT.update({".ini": ("#", ";"), ".clj": (";",), ".erl": ("%",), ".lua": ("--",), ".vb": ("'",),
                          ".vue": ("<!--",), ".svelte": ("<!--",), ".astro": ("<!--",), ".xml": ("<!--",),
                          ".plist": ("<!--",), ".md": ("<!--",), ".mdx": ("<!--",), ".j2": ("{#",),
                          ".tpl": ("{#",), ".rst": ("..",)})


def _directive_forms(rel: str) -> Tuple[str, ...]:
    name = os.path.basename(rel).lower()
    if name in CONFIG_NAMES or name.startswith("dockerfile") or name.endswith("_config") or name.startswith(".env"):
        return _HASH
    if name.endswith(".env.example") or name in ("pipfile", "gemfile") or name.endswith(".gemspec") or \
            (name.startswith("requirements") and name.endswith((".txt", ".in"))):
        return _HASH
    if name == "go.mod":
        return ("//",)
    return _DIRECTIVE_BY_EXT.get(os.path.splitext(name)[1], ())


_SHELL_EXT = {".sh", ".bash", ".zsh"}
_YAML_EXT = {".yaml", ".yml"}
_HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][\w]*)\1")


def _lex_header(lines: List[str], forms: Tuple[str, ...], rel: str) -> bool:
    """True if the ignore marker sits in a genuine comment in these header lines (DEV-05,
    R03). Strings (including triple-quoted strings, template literals and literals that
    continue across lines), heredocs and YAML block scalars are content, not comments. A
    comment counts only when it starts its line, or is a block comment that began on an
    earlier header line at the start of that line. A block comment that opened after code
    keeps that fact across lines, so a marker inside its continuation is not a directive.
    Anything the lexer cannot place is treated as content, so it does not suppress findings."""
    name = os.path.basename(rel).lower()
    ext = os.path.splitext(name)[1]
    hashy = "#" in forms
    slashy = "//" in forms
    triple = ('"""', "\'\'\'")
    quotes = triple + (("`",) if slashy or ext in _SHELL_EXT else ()) + ('"', "'")
    # None | ("str", q) | ("block", eligible) | ("heredoc", word) | ("yaml", indent)
    state = None
    for line in lines:
        if state and state[0] == "heredoc":
            if line.strip() == state[1]:
                state = None
            continue
        if state and state[0] == "yaml":
            if line.strip() == "" or _indent(line) > state[1]:
                continue
            state = None
        first = len(line) - len(line.lstrip())
        i, code_seen = 0, False
        while i < len(line):
            if state and state[0] == "str":
                j = _close_quote(line[i:], state[1])
                if j is None:
                    i = len(line)
                    break
                i += j + len(state[1])
                state, code_seen = None, True
                continue
            if state and state[0] == "block":
                j = line.find("*/", i)
                seg = line[i:] if j < 0 else line[i:j]
                if IGNORE_FILE_MARKER in seg and state[1] and not code_seen:
                    return True
                if j < 0:
                    i = len(line)
                    break
                i, state = j + 2, None
                continue
            ch = line[i]
            if slashy and line.startswith("/*", i):
                if i == first and not code_seen:
                    state = ("block", True)
                    i += 2
                    continue
                j = line.find("*/", i + 2)
                if j < 0:
                    state = ("block", False)  # opened after code: never a header directive
                    code_seen = True
                    i = len(line)
                    break
                i = j + 2
                continue
            if (slashy and line.startswith("//", i)) or (hashy and ch == "#"):
                if i == first and not code_seen and IGNORE_FILE_MARKER in line[i:]:
                    return True
                break
            if not hashy and not slashy:
                for f in forms:
                    if line.startswith(f, i) and i == first and IGNORE_FILE_MARKER in line[i:]:
                        return True
            q = next((x for x in quotes if line.startswith(x, i)), None)
            if q:
                state, code_seen = ("str", q), True
                i += len(q)
                continue
            if not ch.isspace():
                code_seen = True
            i += 1
        if state and state[0] == "str" and state[1] in ('"', "'") and ext not in _SHELL_EXT | _YAML_EXT \
                and not line.rstrip().endswith("\\"):
            state = ("unknown",)  # an unclosed one-line literal: fail closed for the rest
        if state and state[0] == "unknown":
            return False
        if state is None and ext in _SHELL_EXT:
            h = _HEREDOC.search(line.split("#", 1)[0])
            if h:
                state = ("heredoc", h.group(2))
        if state is None and ext in _YAML_EXT:
            body = line.split(" #", 1)[0].rstrip()
            if re.search(r"(?:^|[:\-])\s*[|>][+-]?\d*[+-]?$", body):
                state = ("yaml", _indent(line))
    return False


def marker_position(text: str, rel: str) -> Optional[str]:
    """'header' if the ignore marker is a comment directive in the first five physical
    lines (BOM ignored, shebang is line 1); 'elsewhere' if the marker text appears but not
    as a header directive; None if absent (DEV-05). Comment context is decided by a small
    lexer, so a marker inside a string, docstring, template literal, heredoc or YAML block
    is content (R03)."""
    if IGNORE_FILE_MARKER not in text:
        return None
    forms = _directive_forms(rel)
    if not forms:
        return "elsewhere"
    lines = text.lstrip("\ufeff").splitlines()[:5]
    if os.path.splitext(rel.lower())[1] in (".md", ".mdx"):
        fenced, kept = False, []
        for line in lines:
            if line.lstrip().startswith(("```", "~~~")):
                fenced = not fenced
                kept.append("")
                continue
            kept.append("" if fenced else line)
        lines = kept
    return "header" if _lex_header(lines, forms, rel) else "elsewhere"


class ScanResult:
    """Everything one scan observed. scan() returns the upstream (findings, stats) pair."""

    def __init__(self):
        self.findings: List[Finding] = []
        self.stats = {"files_scanned": 0, "skipped_test_dirs": 0, "skipped_test_files": 0,
                      "skipped_vendor_dirs": 0, "skipped_large_or_binary": 0, "env_files_not_read": 0}
        self.ledger: List[Dict[str, str]] = []
        self.suppressions: List[Dict[str, str]] = []
        self.limits_reached: List[str] = []
        self.changed = False
        self.examined: List[Tuple[str, str]] = []  # (relative path, sha256 of bytes examined)
        self.markers_elsewhere = 0
        self.config_inputs: List[Dict[str, Optional[str]]] = []
        self.root_was_link = False
        self.entries = 0

    def note(self, rel: str, cls: str, reason: Optional[str] = None):
        e = {"path": clean(rel), "class": cls}
        if reason:
            e["reason"] = reason
        self.ledger.append(e)

    def counts(self) -> Dict[str, int]:
        c = {k: 0 for k in ("examined", "header_inspected", "skipped", "suppressed", "unreadable",
                            "link_not_followed", "excluded_subtree")}
        for e in self.ledger:
            c[e["class"]] += 1
        return c

    def status(self) -> str:
        c = self.counts()
        return "partial" if (c["unreadable"] or self.changed or self.limits_reached) else "complete"


def _is_link(entry) -> bool:
    if entry.is_symlink():
        return True
    if getattr(entry, "is_junction", None) and entry.is_junction():
        return True
    try:
        attrs = getattr(entry.stat(follow_symlinks=False), "st_file_attributes", 0)
    except OSError:
        return False
    return bool(attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


def walk(root_real: str, res: ScanResult, include_tests: bool, include_vendor: bool, include_docs: bool,
         follow_links: bool):
    """Contained walk (TS-03, DEV-03). Yields (full, rel, kind) for files to handle and
    records every other discovered entry in the ledger exactly once."""
    visited = {os.path.normcase(root_real)}
    stack = [(root_real, "", 0)]
    while stack:
        dirpath, rel_dir, depth = stack.pop()
        # Enumeration is bounded too (R04): read at most the remaining entry budget plus
        # one, so a very wide directory is never materialised in full. Within a directory
        # that overflows, which entries fit depends on the order the OS returns them.
        budget = MAX_ENTRIES - res.entries
        overflow = None
        try:
            with os.scandir(dirpath) as it:
                entries = []
                for e in it:
                    if len(entries) >= budget:
                        overflow = e
                        break
                    entries.append(e)
            entries.sort(key=lambda e: e.name)
        except OSError:
            res.note(rel_dir or ".", "unreadable", "directory cannot be listed")
            continue
        subdirs = []
        for e in entries:
            res.entries += 1
            rel = (rel_dir + "/" + e.name) if rel_dir else e.name
            full = os.path.join(dirpath, e.name)
            target = None
            if _is_link(e):
                if not follow_links:
                    res.note(rel, "link_not_followed", "links are not followed (use --follow-in-root-symlinks)")
                    continue
                target = os.path.realpath(full)
                if not _inside(target, root_real):
                    res.note(rel, "link_not_followed", "target outside the scan root")
                    continue
                if not os.path.exists(target):
                    res.note(rel, "link_not_followed", "dangling link")
                    continue
            try:
                st = os.stat(target) if target else e.stat(follow_symlinks=False)
            except OSError:
                res.note(rel, "unreadable", "cannot stat")
                continue
            if stat.S_ISDIR(st.st_mode):
                d = e.name
                if d in SKIP_DIRS or (d.startswith(".") and d not in {".github", ".gitlab", ".circleci", ".devcontainer", ".ssh", ".config"}):
                    res.note(rel, "excluded_subtree", "tooling or hidden directory")
                    continue
                if not include_vendor and d in VENDOR_DIRS:
                    res.stats["skipped_vendor_dirs"] += 1
                    res.note(rel, "excluded_subtree", "vendor directory (use --include-vendor)")
                    continue
                if not include_tests and d.lower() in TEST_DIRS:
                    res.stats["skipped_test_dirs"] += 1
                    res.note(rel, "excluded_subtree", "test directory (use --include-tests)")
                    continue
                real = os.path.normcase(target or os.path.realpath(full))
                if real in visited:
                    res.note(rel, "link_not_followed", "directory already visited (cycle)")
                    continue
                if depth + 1 > MAX_DEPTH:
                    if "max_depth" not in res.limits_reached:
                        res.limits_reached.append("max_depth")
                    res.note(rel, "excluded_subtree", "depth limit reached")
                    continue
                visited.add(real)
                subdirs.append((target or full, rel, depth + 1))
                continue
            if not stat.S_ISREG(st.st_mode):
                res.note(rel, "skipped", "not a regular file (not opened)")
                continue
            kind = classify(e.name)
            if kind is None:
                lower = e.name.lower()
                if lower in ("claude.md", "agents.md", "quantum_safe.md"):
                    res.suppressions.append({"scope": clean(rel), "source": "basename_exclusion",
                                             "owner": "unknown", "expiry": "unknown"})
                    res.note(rel, "suppressed", "basename exclusion")
                else:
                    res.note(rel, "skipped", "not a recognised file type")
                continue
            if kind == "doc" and not include_docs:
                res.note(rel, "skipped", "documentation (use --include-docs)")
                continue
            if not include_tests and TEST_FILE_RE.search(e.name):
                res.stats["skipped_test_files"] += 1
                res.note(rel, "skipped", "test file (use --include-tests)")
                continue
            yield (target or full), rel, kind
        if overflow is not None:
            if "max_entries" not in res.limits_reached:
                res.limits_reached.append("max_entries")
            res.entries += 1
            first = (rel_dir + "/" + overflow.name) if rel_dir else overflow.name
            try:
                is_dir = overflow.is_dir(follow_symlinks=False)
            except OSError:
                is_dir = False
            res.note(first, "excluded_subtree" if is_dir else "skipped",
                     "entry limit reached; this and later entries were not examined")
            for _, rel_pending, _ in subdirs + stack:
                res.note(rel_pending, "excluded_subtree", "entry limit reached; directory not walked")
            return
        for item in reversed(subdirs):
            stack.append(item)


def read_text_bounded(path: str, res: ScanResult) -> Tuple[Optional[str], Optional[str], Optional[bytes]]:
    """Returns (text, problem, data). problem is 'large', 'binary', 'unreadable' or None.
    Reads at most MAX_FILE_BYTES + 1 bytes even if the file grows after its size check."""
    try:
        before = os.lstat(path)
        if before.st_size > MAX_FILE_BYTES:
            return None, "large", None
        data = _read_regular(path, MAX_FILE_BYTES)
        after = os.lstat(path)
    except ConfigError:
        return None, "unreadable", None
    except OSError:
        return None, "unreadable", None
    if (after.st_size, after.st_mtime_ns) != (before.st_size, before.st_mtime_ns) or len(data) != before.st_size:
        res.changed = True
    if len(data) > MAX_FILE_BYTES:
        return None, "large", None
    if b"\x00" in data[:8192]:
        return None, "binary", None
    return data.decode("utf-8", errors="replace"), None, data


def read_text(path: str) -> Optional[str]:
    """Upstream-compatible wrapper."""
    return read_text_bounded(path, ScanResult())[0]


def pem_label(path: str) -> Optional[str]:
    """Return only the PEM/SSH type label from the first line, reading at most 64 bytes and
    stopping at the first newline (TS-02). Never returns key material."""
    return pem_label_checked(path)[0]


def pem_label_checked(path: str) -> Tuple[Optional[str], bool]:
    """(label, read_ok). read_ok is False when the header could not be read, so the
    ledger can record the file as unreadable rather than inspected (R04)."""
    try:
        head = _read_first_line(path, HEADER_READ_BYTES)
    except (OSError, ConfigError):
        return None, False
    return _label_from_head(head), True


def _label_from_head(head: bytes) -> Optional[str]:
    text = head.decode("ascii", errors="replace")
    m = re.search(r"-----BEGIN ([A-Z0-9 ]{3,40})-----", text)
    if m:
        return m.group(1)
    m = re.match(r"(ssh-(?:rsa|dss|ed25519)|ecdsa-sha2-nistp\d+|sk-[\w@.-]+)\s", text + " ")
    if m:
        return m.group(1)
    return None


KEY_NOT_OPENED_EXT = {".p12", ".pfx", ".jks", ".keystore", ".der", ".gpg", ".ppk", ".p8"}


def keyfile_opens(rel: str) -> bool:
    """Whether key-file handling reads the header. Private keys by name and binary
    containers are never opened (TS-02)."""
    name = os.path.basename(rel).lower()
    return name not in PRIVATE_KEY_NAMES and os.path.splitext(name)[1] not in KEY_NOT_OPENED_EXT


def scan_keyfile(full: str, rel: str, label: Optional[str] = None, read: bool = True) -> List[Finding]:
    name = os.path.basename(rel).lower()
    _, ext = os.path.splitext(name)
    if read:
        label = pem_label(full) if keyfile_opens(rel) else None
    if name in PRIVATE_KEY_NAMES or (label and "PRIVATE KEY" in label) or ext in {".ppk", ".p8"}:
        return [Finding("private-key-file", "high", "secret", "Private key file in the repository (not read)",
                        rel, None, label or ext or name,
                        "Do not open or print it. Tell the user: remove from the repo, move to a secret "
                        "manager, rotate the key, and purge it from git history if it was committed.")]
    if ext in {".p12", ".pfx", ".jks", ".keystore"}:
        return [Finding("keystore-file", "high", "secret", "Keystore file in the repository (not read)",
                        rel, None, ext,
                        "May contain private keys. Do not open it. Tell the user to move it to a secret "
                        "manager and rotate if it is real.")]
    if label:
        sev = "critical" if label == "ssh-dss" else "info"
        return [Finding("key-material-file", sev, "pki", "Certificate / public key file",
                        rel, None, label,
                        "Check its algorithm (e.g. `openssl x509 -noout -text -in FILE | grep 'Public Key Algorithm'`). "
                        "Public WebPKI certs stay RSA/ECDSA for now; internal PKI can plan ML-DSA.")]
    return []


# Per-ecosystem line templates; {n} is the (escaped or regex) package name.
DEP_TEMPLATES = {
    "npm": r"\"{n}\"\s*:",
    "python": r"(?:^|[\s\"'\[,(])(?:{n})\s*(?:\[|[<>=!~;@]|[\"',\])]|$)",
    "go": r"(?:^|\s)(?:{n})(?:/v\d+)?(?:\s|$)",
    "rust": r"^\s*(?:\[[\w.-]*dependencies\.)?\"?(?:{n})\"?\s*[=\]]",
    "java": r"<artifactId>\s*(?:{n})\s*</artifactId>|[\"'][\w.-]+:(?:{n})(?::|[\"'])",
    "ruby": r"^\s*(?:gem|spec\.add_(?:runtime_|development_)?dependency)\s*\(?\s*[\"'](?:{n})[\"']",
    "php": r"\"(?:{n})\"\s*:",
    "dotnet": r"(?:Include|id)\s*=\s*\"(?:{n})\"",
}

# When a rule on the left matches a line, the rules on the right are not reported for that line.
SUPERSEDES = {
    "private-key-inline": {"*"},
    "tls-groups-pinned": {"ecdh-dh", "ec-signatures"},
    "ssh-kex-pinned": {"ecdh-dh", "ec-signatures"},
    "kms-asymmetric-spec": {"rsa-keys-signatures", "ec-signatures"},
    "rsa-encryption": {"rsa-keys-signatures", "weak-hash-sha1"},  # OAEP's hash is part of the RSA finding
    "ecdh-dh": {"ec-signatures"},  # a curve name on a key-agreement line is not a signature
    "prestandard-pq": {"pq-present"},
}


def scan_manifest(text: str, rel: str, eco: str) -> List[Finding]:
    found: List[Finding] = []
    lines = text.splitlines()
    template = DEP_TEMPLATES[eco]
    for name, sev, note in DEPENDENCIES.get(eco, []):
        is_regex = any(ch in name for ch in "\\[]*+")
        body = name if is_regex else re.escape(name)
        rx = re.compile(template.replace("{n}", body), re.IGNORECASE)
        for i, line in enumerate(lines, 1):
            if rx.search(line):
                r = _redact(line, "config")
                snippet = redact(line, kind="config") if r is not None else "[redacted: rule dependency]"
                found.append(Finding("dependency", sev, "dependency", "Crypto dependency: " + name.replace("\\", ""),
                                     rel, i, snippet, note))
                break
    return found


def _first_match(rule: Rule, line: str):
    if not rule.negation_aware:
        return rule.regex.search(line)
    for m in rule.regex.finditer(line):
        before = line[max(0, m.start() - 3):m.start()]
        if before.endswith(("-", "!", "NO_", "no_", "No_")):
            continue  # e.g. "-TLSv1", "!SSLv3", "OP_NO_TLSv1" disable the protocol
        return m
    return None


def scan_text(text: str, rel: str, kind: str, marker: str = "header") -> List[Finding]:
    """marker: 'header' honours only a header directive (DEV-05); 'legacy' honours the
    marker anywhere; 'none' ignores markers (the caller already decided)."""
    findings: List[Finding] = []
    pos = marker_position(text, rel) if marker != "none" else None
    if pos == "header" or (pos and marker == "legacy"):
        return findings
    lines = text.splitlines()
    continuation = secret_continuation_lines(lines, kind) if _SECRET_KEY.search(text) else set()
    if kind == "doc":  # opt-in (--include-docs): apply code/config rules to prose and snippets
        applicable = [r for r in RULES if {"code", "config", "doc"} & set(r.applies_to)]
    else:
        applicable = [r for r in RULES if kind in r.applies_to]
    lower = text.lower()
    applicable = [r for r in applicable if not r.hints or any(h in lower for h in r.hints)]
    # Rules without hints fall back to a whole-file regex check.
    applicable = [r for r in applicable if r.hints or r.prefilter.search(text)]
    if not applicable:
        return findings
    for i, line in enumerate(lines, 1):
        if len(line) > 4000:
            line = line[:4000]
        hits: List[Finding] = []
        low = line.lower()
        for rule in applicable:
            if rule.hints and not any(h in low for h in rule.hints):
                continue
            m = _first_match(rule, line)
            if not m:
                continue
            if rule.suppress_if is not None and rule.suppress_if.search(line):
                continue
            if rule.require_context is not None:
                window = "\n".join(lines[max(0, i - 3):i])  # this line + 2 above (e.g. the function name)
                if not rule.require_context.search(window):
                    continue
            sev = rule.severity
            if rule.escalate_if is not None and rule.escalate_to and rule.escalate_if.search(line):
                sev = rule.escalate_to
            if rule.redact_match:
                snippet = m.group(0)
            elif i in continuation:
                snippet = "[redacted: rule {}]".format(rule.id)
            else:
                snippet = _finish_snippet(_redact(line, kind), rule.id)
            hits.append(Finding(rule.id, sev, rule.category, rule.title, rel, i, snippet, rule.advice))
        if len(hits) > 1:
            ids = {h.rule for h in hits}
            dropped = set()
            for winner, losers in SUPERSEDES.items():
                if winner in ids:
                    dropped |= (ids - {winner}) if "*" in losers else losers
            hits = [h for h in hits if h.rule not in dropped]
        findings.extend(hits)
    return findings


def scan_detailed(root: str, include_tests: bool = False, include_vendor: bool = False,
                  include_docs: bool = False, ignore_file: Optional[str] = None, no_ignore: bool = False,
                  follow_links: bool = False, legacy_marker: bool = False, warn=None) -> ScanResult:
    res = ScanResult()
    root_abs = os.path.abspath(root)
    root_real = os.path.realpath(root_abs)
    res.root_was_link = os.path.normcase(root_real) != os.path.normcase(root_abs)
    ignores, rec = load_ignore_input(root_abs, ignore_file, no_ignore, warn)
    res.config_inputs.append(rec)
    source = {"implicit_ignore": "pqcignore", "explicit_ignore": "explicit_ignore_file"}.get(rec["kind"])
    for pattern, line in ignores:
        shown = pattern_scope(pattern)
        res.suppressions.append({"scope": clean(shown if line is None else "{}:{}".format(shown, line)),
                                 "source": source or "pqcignore", "owner": "unknown", "expiry": "unknown"})
    path_ignores = [(p, l) for p, l in ignores if l is None]
    for full, rel, kind in walk(root_real, res, include_tests, include_vendor, include_docs, follow_links):
        if is_ignored(rel, None, path_ignores):
            res.note(rel, "suppressed", "ignore file entry")
            continue
        if kind == "envfile":
            res.stats["env_files_not_read"] += 1
            res.note(rel, "skipped", "environment file (not read)")
            res.findings.append(Finding("env-file", "info", "secret", "Environment file present (not read)",
                                        rel, None, os.path.basename(rel),
                                        "Not scanned to avoid exposing secrets. Check by hand which keys/algorithms "
                                        "it configures, without printing values."))
            continue
        if kind == "keyfile":
            res.stats["files_scanned"] += 1
            label = None
            if keyfile_opens(rel):
                label, ok = pem_label_checked(full)
                if ok:
                    res.note(rel, "header_inspected", "key file: first line only")
                else:
                    res.note(rel, "unreadable", "key file header cannot be read")
            else:
                res.note(rel, "skipped", "private key or key container (not opened)")
            res.findings.extend(scan_keyfile(full, rel, label, read=False))
            continue
        text, problem, data = read_text_bounded(full, res)
        if text is None:
            if problem == "unreadable":
                res.note(rel, "unreadable", "cannot be read")
            else:
                res.stats["skipped_large_or_binary"] += 1
                if problem == "large":
                    # A text file over the byte limit was not inspected: a limit was reached (R04).
                    if "max_bytes" not in res.limits_reached:
                        res.limits_reached.append("max_bytes")
                    res.note(rel, "skipped", "over the byte limit (not examined)")
                else:
                    res.note(rel, "skipped", "binary file")
            continue
        res.stats["files_scanned"] += 1
        pos = marker_position(text, rel)
        suppressed = pos == "header" or (pos == "elsewhere" and legacy_marker)
        if pos == "elsewhere" and not legacy_marker:
            res.markers_elsewhere += 1
        if kind.startswith("manifest:"):
            eco = kind.split(":", 1)[1]
            deps = scan_manifest(text, rel, eco)
            dep_lines = {f.line for f in deps}
            res.findings.extend(deps)
            if not suppressed:
                res.findings.extend(f for f in scan_text(text, rel, "manifest", marker="none") if f.line not in dep_lines)
        elif not suppressed:
            res.findings.extend(scan_text(text, rel, kind, marker="none"))
        if suppressed:
            res.suppressions.append({"scope": clean(rel), "source": "header_marker" if pos == "header" else "legacy_marker",
                                     "owner": "unknown", "expiry": "unknown"})
            res.note(rel, "suppressed", "ignore marker")
        else:
            res.note(rel, "examined")
        res.examined.append((rel, hashlib.sha256(data).hexdigest()))
    res.findings = [f for f in res.findings if not is_ignored(f.path, f.line, ignores)]
    res.findings.sort(key=lambda f: (-SEVERITY_ORDER[f.severity], f.rule, f.path, f.line or 0))
    res.ledger.sort(key=lambda e: e["path"])
    return res


def scan(root: str, include_tests: bool = False, include_vendor: bool = False,
         include_docs: bool = False, ignore_file: Optional[str] = None) -> Tuple[List[Finding], Dict[str, int]]:
    res = scan_detailed(root, include_tests, include_vendor, include_docs, ignore_file)
    return res.findings, res.stats


# --------------------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------------------


def summarize(findings: List[Finding]) -> Dict[str, int]:
    counts = {s: 0 for s in SEVERITY_ORDER}
    for f in findings:
        counts[f.severity] += 1
    return counts


def _md_escape(s: str) -> str:
    return s.replace("|", "\\|").replace("`", "'")


def _top_reasons(res: "ScanResult", n: int = 5) -> List[str]:
    tally: Dict[str, int] = {}
    for e in res.ledger:
        if e["class"] not in ("examined",) and e.get("reason"):
            k = "{}: {}".format(e["class"].replace("_", " "), e["reason"])
            tally[k] = tally.get(k, 0) + 1
    return ["{} ({})".format(k, v) for k, v in sorted(tally.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]


def coverage_markdown(res: "ScanResult") -> List[str]:
    c = res.counts()
    out = ["## Coverage and suppressions", "",
           "Coverage: **{}** · examined {} · header inspected {} · skipped {} · suppressed {} · unreadable {} · "
           "links not followed {} · excluded subtrees {}".format(
               res.status(), c["examined"], c["header_inspected"], c["skipped"], c["suppressed"], c["unreadable"],
               c["link_not_followed"], c["excluded_subtree"]), ""]
    if res.limits_reached:
        out += ["Limits reached: {}. Coverage is partial.".format(", ".join(res.limits_reached)), ""]
    reasons = _top_reasons(res)
    if reasons:
        out += ["Top reasons: " + "; ".join(_md_escape(r) for r in reasons) + ".", ""]
    out += ["Exit 0 does not establish complete coverage.", ""]
    return out


def coverage_line(res: "ScanResult") -> str:
    c = res.counts()
    return "coverage: {}; examined {}; skipped {}; suppressed {}; unreadable {}".format(
        res.status(), c["examined"], c["skipped"], c["suppressed"], c["unreadable"])


def render_markdown(findings: List[Finding], stats: Dict[str, int], root: str, max_per_rule: int,
                    res: Optional["ScanResult"] = None) -> str:
    counts = summarize(findings)
    out = ["# Post-quantum crypto inventory (pqc_scan {})".format(__version__), ""]
    out.append("Root: `{}` · files scanned: {}".format(clean(root), stats["files_scanned"]))
    out.append("")
    out.append("| critical | high | medium | low | info |")
    out.append("|---|---|---|---|---|")
    out.append("| {critical} | {high} | {medium} | {low} | {info} |".format(**counts))
    out.append("")
    skipped = []
    if stats["skipped_test_dirs"] or stats["skipped_test_files"]:
        skipped.append("{} test dirs / {} test files (use --include-tests)".format(
            stats["skipped_test_dirs"], stats["skipped_test_files"]))
    if stats["skipped_vendor_dirs"]:
        skipped.append("{} vendor dirs (use --include-vendor)".format(stats["skipped_vendor_dirs"]))
    if stats["skipped_large_or_binary"]:
        skipped.append("{} large/binary files".format(stats["skipped_large_or_binary"]))
    if skipped:
        out.append("Skipped: " + "; ".join(skipped) + ".")
        out.append("")
    out.append("Findings are candidates. Open each location and confirm before changing anything.")
    out.append("")
    if not findings:
        out.append("_No findings._")
        out.append("")
        if res is not None:
            out += coverage_markdown(res)
        return "\n".join(out).rstrip("\n") + "\n"

    by_rule: Dict[Tuple[str, str], List[Finding]] = {}
    order: List[Tuple[str, str]] = []
    for f in findings:
        key = (f.severity, f.rule if f.rule != "dependency" else "dependency")
        if key not in by_rule:
            by_rule[key] = []
            order.append(key)
        by_rule[key].append(f)

    current_sev = None
    for key in order:
        sev, rule = key
        items = by_rule[key]
        if sev != current_sev:
            out.append("## {}".format(sev.upper()))
            out.append("")
            current_sev = sev
        title = items[0].title if rule != "dependency" else "Crypto dependencies"
        out.append("### {} — `{}` ({})".format(_md_escape(title), rule, len(items)))
        out.append("")
        if rule != "dependency":
            out.append("> " + _md_escape(items[0].advice))
            out.append("")
        out.append("| Location | Match |" + (" Note |" if rule == "dependency" else ""))
        out.append("|---|---|" + ("---|" if rule == "dependency" else ""))
        for f in items[:max_per_rule]:
            loc = "{}:{}".format(f.path, f.line) if f.line else f.path
            row = "| `{}` | `{}` |".format(_md_escape(loc), _md_escape(f.snippet))
            if rule == "dependency":
                row += " {} |".format(_md_escape(f.title.replace("Crypto dependency: ", "") + " — " + f.advice))
            out.append(row)
        if len(items) > max_per_rule:
            out.append("")
            out.append("_…and {} more (use --format json for all)._".format(len(items) - max_per_rule))
        out.append("")
    if res is not None:
        out += coverage_markdown(res)
    return "\n".join(out) + "\n"


def render_text(findings: List[Finding], stats: Dict[str, int], max_per_rule: int,
                res: Optional["ScanResult"] = None) -> str:
    counts = summarize(findings)
    lines = ["pqc_scan {}: {} files; critical={critical} high={high} medium={medium} low={low} info={info}".format(
        __version__, stats["files_scanned"], **counts)]
    per_rule: Dict[str, int] = {}
    for f in findings:
        per_rule[f.rule] = per_rule.get(f.rule, 0) + 1
        if per_rule[f.rule] > max_per_rule:
            continue
        loc = "{}:{}".format(f.path, f.line) if f.line else f.path
        lines.append("[{}] {} {} :: {}".format(f.severity.upper(), f.rule, loc, f.snippet))
    if res is not None:
        lines.append(coverage_line(res))
    return "\n".join(lines) + "\n"


def render_json_v2(res: ScanResult, argv: List[str]) -> Dict:
    run_id = "scan-" + uuid.uuid4().hex[:12]
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    digest = hashlib.sha256("".join("{}\t{}\n".format(r, h) for r, h in sorted(res.examined)).encode()).hexdigest()
    params: List[str] = []
    for a in argv:  # paths are never recorded (SR-V12)
        prev = params[-1] if params else ""
        if prev == "--ignore-file":
            params.append("<ignore-file>")
        elif prev in ("--format", "--fail-on", "--max-per-rule") or a.startswith("-"):
            params.append(clean(a.split("=", 1)[0] + ("=<value>" if "=" in a and a.startswith("--ignore-file") else a[len(a.split("=", 1)[0]):])))
        else:
            params.append("<root>")
    findings = []
    for n, f in enumerate(res.findings, 1):
        d = f.as_dict()
        d.update({"id": "f-%04d" % n, "run_id": run_id, "source": "observed",
                  "confidence": "high" if f.rule in ("dependency", "private-key-file", "keystore-file",
                                                     "key-material-file", "env-file", "private-key-inline") else "medium"})
        findings.append(d)
    status = res.status()
    rec = {"record_id": "rec-" + run_id, "kind": "scan", "check": "scanner run", "run_id": run_id, "time": now,
           "level": "E1", "proves": "component", "maker": {"role": "scanner", "session": run_id},
           "independence": "none", "result": "Pass" if status == "complete" else "Partial",
           "artefact": "stdout:json-v2"}
    if status != "complete":
        rec["reason"] = "coverage partial: " + ", ".join(
            (["unreadable entries"] if res.counts()["unreadable"] else []) + (["entries changed during the scan"] if res.changed else [])
            + ["limit " + l for l in res.limits_reached])
    cov = {"status": status, "counts": res.counts(), "changed_during_scan": res.changed, "entries": res.ledger}
    if res.limits_reached:
        cov["limits_reached"] = res.limits_reached
    return {"schema_version": "2.0", "profile": "scanner",
            "runs": [{"run_id": run_id, "kind": "scanner", "tool": {"name": "pqc_scan", "version": __version__},
                      "time": now, "parameters": params,
                      "provenance": {"vcs": "unavailable", "revision": None, "dirty": None,
                                     "content_digest": "sha256:" + digest,
                                     "config_inputs": [c for c in res.config_inputs]}}],
            "coverage": cov, "suppressions": res.suppressions, "findings": findings,
            "summary": summarize(res.findings), "records": [rec]}


def _positive_int(value: str) -> int:
    try:
        n = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be an integer")
    if n < 1:
        raise argparse.ArgumentTypeError("must be >= 1")
    return n


def _stderr(msg: str):
    sys.stderr.write(clean(msg) + "\n")


class _QuietParser(argparse.ArgumentParser):
    """argparse echoes rejected values in its error messages; those can be local paths or
    secrets typed by mistake. Errors name the problem without the value (TS-10, R05)."""

    def error(self, message):
        message = re.sub(r"(invalid choice:)\s*'(?:[^'\\]|\\.)*'", r"\1 [value]", message)
        message = re.sub(r"(invalid choice:)\s*(?!\[value\])\S+", r"\1 [value]", message)
        message = re.sub(r"(invalid [\w-]+ value:)\s*'(?:[^'\\]|\\.)*'", r"\1 [value]", message)
        message = re.sub(r"(unrecognized arguments:).*", r"\1 [values not shown]", message)
        self.print_usage(sys.stderr)
        sys.stderr.write(clean("{}: error: {}".format(self.prog, _ABS_PATH.sub("[path]", message))) + "\n")
        sys.exit(2)


def main(argv: Optional[List[str]] = None) -> int:
    p = _QuietParser(prog="pqc_scan.py",
                     description="Read-only inventory of quantum-vulnerable and legacy cryptography.")
    p.add_argument("path", nargs="?", default=".", help="project root (default: .)")
    p.add_argument("--format", choices=["markdown", "json", "json-v2", "text"], default="markdown")
    p.add_argument("--include-tests", action="store_true", help="also scan test dirs/files")
    p.add_argument("--include-vendor", action="store_true", help="also scan vendor/third_party dirs")
    p.add_argument("--include-docs", action="store_true", help="also scan .md/.rst/.txt docs")
    p.add_argument("--fail-on", choices=["critical", "high", "medium", "low", "never"], default="never",
                   help="exit 1 if any finding other than info is at or above this severity (default: never)")
    p.add_argument("--max-per-rule", type=_positive_int, default=40,
                   help="rows per rule in markdown/text output (>= 1); json and json-v2 are never truncated")
    p.add_argument("--ignore-file", help="explicit ignore file (default: <root>/.pqcignore)")
    p.add_argument("--no-ignore", action="store_true", help="use no ignore entries")
    p.add_argument("--follow-in-root-symlinks", action="store_true",
                   help="follow links whose targets resolve inside the scan root")
    p.add_argument("--absolute-root", action="store_true",
                   help="print the absolute root in json and markdown (discloses a local path)")
    p.add_argument("--legacy-ignore-marker", action="store_true",
                   help="deprecated: honour the ignore marker anywhere in a file")
    p.add_argument("--version", action="version", version=__version__)
    argv = list(sys.argv[1:] if argv is None else argv)
    args = p.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        try:  # never crash on characters the console code page cannot encode (UP-02)
            sys.stdout.reconfigure(errors="backslashreplace")
        except (AttributeError, ValueError, OSError):
            pass

    if args.no_ignore and args.ignore_file:
        _stderr("error: --no-ignore cannot be combined with --ignore-file")
        return 2
    if not os.path.isdir(args.path):
        _stderr("error: the scan path is not a directory")
        return 2
    if args.absolute_root:
        _stderr("warning: --absolute-root prints the absolute local path of the scan root")
    if args.legacy_ignore_marker:
        _stderr("warning: --legacy-ignore-marker is deprecated; markers anywhere in a file are honoured and listed")

    try:
        res = scan_detailed(args.path, args.include_tests, args.include_vendor, args.include_docs,
                            args.ignore_file, args.no_ignore, args.follow_in_root_symlinks,
                            args.legacy_ignore_marker, warn=_stderr)
    except ConfigError as exc:
        _stderr("error: " + str(exc))
        return 2
    findings, stats = res.findings, res.stats
    root_shown = os.path.abspath(args.path) if args.absolute_root else "."
    if res.root_was_link:
        _stderr("note: the scan root is a link; it was resolved once and its target scanned")
    if res.markers_elsewhere:
        _stderr("note: {} file(s) contain the ignore marker outside the header; it has no effect there".format(
            res.markers_elsewhere))
    if res.limits_reached:
        _stderr("warning: scan limited ({}); coverage is partial".format(", ".join(res.limits_reached)))

    if args.format == "json":
        json.dump({"version": __version__, "root": root_shown, "stats": stats,
                   "summary": summarize(findings), "findings": [f.as_dict() for f in findings]},
                  sys.stdout, indent=2)
        sys.stdout.write("\n")
        _stderr(coverage_line(res) + "; suppressions {}".format(len(res.suppressions)))
    elif args.format == "json-v2":
        json.dump(render_json_v2(res, argv), sys.stdout, indent=2)
        sys.stdout.write("\n")
    elif args.format == "text":
        sys.stdout.write(render_text(findings, stats, args.max_per_rule, res))
    else:
        sys.stdout.write(render_markdown(findings, stats, root_shown, args.max_per_rule, res))

    if args.fail_on != "never":
        threshold = SEVERITY_ORDER[args.fail_on]
        if any(SEVERITY_ORDER[f.severity] >= threshold and f.severity != "info" for f in findings):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
