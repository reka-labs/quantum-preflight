#!/usr/bin/env python3
"""Build the M1 golden corpus (WP1.4) under qp_tests/corpus/.

Synthetic files only: no real keys, secrets or hosts. EXPECTED.json states,
independently of any scanner run, which rule (with severity) each positive
fixture must produce and which rule each negative fixture must not produce.
The recorded oracle output (qp_tests/golden/) comes from the pinned upstream
snapshot and is compared separately.

Prepared with AI assistance.
"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "qp_tests", "corpus")

# rule id -> list of (relative path, content, expected severity) positives
POSITIVE = {
    "prestandard-pq": [("rules/prestandard_pq.py", 'KEM_NAME = "kyber768"\n', "critical")],
    "jwt-alg-none": [("rules/jwt_alg_none.py", 'claims = jwt.decode(raw, algorithms=["none"])\n', "critical")],
    "legacy-tls": [("rules/legacy_tls.py", "ctx = ssl.SSLContext(ssl.PROTOCOL_TLSv1)\n", "critical")],
    "weak-cipher-des": [("rules/weak_cipher_des.py", "from Crypto.Cipher import DES3\n", "critical")],
    "weak-cipher-rc4": [("rules/weak_cipher_rc4.py", "stream = ARC4.new(k)\n", "critical")],
    "ecb-mode": [("rules/ecb_mode.py", "box = AES.new(k, AES.MODE_ECB)\n", "critical")],
    "ssh-dss": [("rules/ssh_dss/ssh_config", "HostKeyAlgorithms ssh-dss\n", "critical")],
    "weak-hash-md5": [("rules/weak_hash_md5_cache.py", "etag = hashlib.md5(body).hexdigest()\n", "low"),
                      ("rules/weak_hash_md5_security.py", "stored = hashlib.md5(password).hexdigest()\n", "critical")],
    "weak-hash-sha1": [("rules/weak_hash_sha1_checksum.py", "digest = hashlib.sha1(blob).hexdigest()\n", "low"),
                       ("rules/weak_hash_sha1_security.py", 'mac = hmac.new(k, msg, "sha1")\n', "critical")],
    "rsa-encryption": [("rules/rsa_encryption.py", "ct = pub.encrypt(m, padding.OAEP(mgf=mgf, algorithm=alg, label=None))\n", "high")],
    "ecdh-dh": [("rules/ecdh_dh.py", "eph = X25519PrivateKey.generate()\n", "high")],
    "tls-groups-pinned": [("rules/tls_groups/nginx.conf", "ssl_ecdh_curve X25519:prime256v1;\n", "high")],
    "ssh-kex-pinned": [("rules/ssh_kex/sshd_config", "KexAlgorithms curve25519-sha256\n", "high")],
    "godebug-pq-off": [("rules/godebug/Dockerfile", "ENV GODEBUG=tlsmlkem=0\n", "high")],
    "pgp-encrypt": [("rules/pgp_encrypt.sh", "gpg --encrypt --recipient ops@example.org backup.tar\n", "high")],
    "private-key-inline": [("rules/private_key_inline.yaml", "tls_key: |\n  -----BEGIN PRIVATE KEY-----\n  SYNTHETIC-NOT-A-KEY\n  -----END PRIVATE KEY-----\n", "high")],
    "rsa-keys-signatures": [("rules/rsa_keys_signatures.py", "key = rsa.generate_private_key(public_exponent=65537, key_size=2048)\n", "medium")],
    "ec-signatures": [("rules/ec_signatures.py", "key = ec.generate_private_key(curve)\n", "medium")],
    "dsa": [("rules/Dsa.java", 'Signature s = Signature.getInstance("SHA256withDSA");\n', "medium")],
    "cert-or-key-generation": [("rules/cert_generation.sh", "openssl req -new -x509 -key k.pem -out c.pem\n", "medium")],
    "kms-asymmetric-spec": [("rules/kms.tf", 'customer_master_key_spec = "RSA_2048"\n', "medium")],
    "pq-prototype-lib": [("rules/pq_prototype_lib.py", "import oqs\n", "medium")],
    "insecure-random": [("rules/insecure_random.py", "def make_reset():\n    reset_code = random.randint(0, 999999)\n", "medium")],
    "cbc-unauthenticated": [("rules/cbc_unauthenticated.py", "box = AES.new(k, AES.MODE_CBC, iv)\n", "low")],
    "aes-128": [("rules/aes_128.py", 'MODE = "aes-128-gcm"\n', "low")],
    "pq-present": [("rules/pq_present.py", 'GROUP = "X25519MLKEM768"\n', "info")],
}

# rule id -> list of (relative path, content) near misses that must NOT produce that rule
NEGATIVE = {
    "prestandard-pq": [("neg/prestandard_pq.py", 'KEM_NAME = "ml-kem-768"\n')],
    "jwt-alg-none": [("neg/jwt_alg_none.py", 'claims = jwt.decode(raw, algorithms=["ES256"])\n')],
    "legacy-tls": [("neg/legacy_tls.py", "ctx.options |= ssl.OP_NO_TLSv1\n")],
    "weak-cipher-des": [("neg/weak_cipher_des.py", 'description = "design notes"\n')],
    "weak-cipher-rc4": [("neg/weak_cipher_rc4.py", "rc40_count = 3\n")],
    "ecb-mode": [("neg/ecb_mode.py", "box = AES.new(k, AES.MODE_GCM)\n")],
    "ssh-dss": [("neg/ssh_dss/ssh_config", "HostKeyAlgorithms ssh-ed25519\n")],
    "weak-hash-md5": [("neg/weak_hash_md5.py", "md5sum_tool_version = 2\n")],
    "weak-hash-sha1": [("neg/weak_hash_sha1.py", 'digest = hashlib.sha256(blob).hexdigest()\n')],
    "rsa-encryption": [("neg/rsa_encryption.py", "ct = aead.encrypt(nonce, m, aad)\n")],
    "ecdh-dh": [("neg/ecdh_dh.py", 'GROUPS = "X25519MLKEM768:X25519"\n')],
    "tls-groups-pinned": [("neg/tls_groups/nginx.conf", "ssl_ecdh_curve X25519MLKEM768:X25519;\n")],
    "ssh-kex-pinned": [("neg/ssh_kex/sshd_config", "KexAlgorithms mlkem768x25519-sha256,curve25519-sha256\n")],
    "godebug-pq-off": [("neg/godebug/Dockerfile", "ENV GODEBUG=tlsmlkem=1\n")],
    "pgp-encrypt": [("neg/pgp_encrypt.sh", "gpg --verify release.sig release.tar\n")],
    "private-key-inline": [("neg/private_key_inline.yaml", "tls_cert: |\n  -----BEGIN CERTIFICATE-----\n  SYNTHETIC\n  -----END CERTIFICATE-----\n")],
    "rsa-keys-signatures": [("neg/rsa_keys_signatures.py", "key = mldsa.generate_private_key()\n")],
    "ec-signatures": [("neg/ec_signatures.py", "key = mldsa65.generate()\n")],
    "dsa": [("neg/Dsa.java", 'Signature s = Signature.getInstance("ML-DSA-65");\n')],
    "cert-or-key-generation": [("neg/cert_generation.sh", "openssl version\n")],
    "kms-asymmetric-spec": [("neg/kms.tf", 'customer_master_key_spec = "SYMMETRIC_DEFAULT"\n')],
    "pq-prototype-lib": [("neg/pq_prototype_lib.py", "import ossaudiodev\n")],
    "insecure-random": [("neg/insecure_random.py", "def jitter():\n    delay = random.random()\n")],
    "cbc-unauthenticated": [("neg/cbc/nginx.conf", "ssl_ciphers aes-256-cbc;\n")],
    "aes-128": [("neg/aes_128.py", 'MODE = "aes-256-gcm"\n')],
    "pq-present": [("neg/pq_present.py", 'GROUP = "X25519"\n')],
}

MANIFEST_FILE = {"npm": "package.json", "python": "requirements.txt", "go": "go.mod", "rust": "Cargo.toml",
                 "java": "pom.xml", "ruby": "Gemfile", "php": "composer.json", "dotnet": "App.csproj"}
JAVA_CONCRETE = {r"bcprov[\w.-]*": "bcprov-jdk18on", r"bcpkix[\w.-]*": "bcpkix-jdk18on", r"jjwt[\w.-]*": "jjwt-api"}


def manifest(eco, name):
    if eco == "npm":
        return '{\n  "dependencies": {\n    "%s": "1.0.0"\n  }\n}\n' % name
    if eco == "python":
        return "%s==1.0.0\n" % name
    if eco == "go":
        return "module example.org/app\n\nrequire (\n\t%s v1.0.0\n)\n" % name
    if eco == "rust":
        return '[package]\nname = "app"\n\n[dependencies]\n%s = "1"\n' % name
    if eco == "java":
        return "<project>\n  <dependencies>\n    <dependency>\n      <artifactId>%s</artifactId>\n    </dependency>\n  </dependencies>\n</project>\n" % name
    if eco == "ruby":
        return "source 'https://rubygems.org'\ngem '%s'\n" % name
    if eco == "php":
        return '{\n  "require": {\n    "%s": "^1.0"\n  }\n}\n' % name
    if eco == "dotnet":
        return '<Project>\n  <ItemGroup>\n    <PackageReference Include="%s" Version="1.0.0" />\n  </ItemGroup>\n</Project>\n' % name
    raise ValueError(eco)


# Prose mentions that must not count as declared dependencies (upstream regression).
PROSE = {
    "npm": '{\n  "description": "migrated away from node-rsa"\n}\n',
    "python": "# we removed pycrypto long ago\nrequests==2.0.0\n",
    "go": "module example.org/app\n\n// golang.org/x/crypto was dropped in 2024\n",
    "rust": '[package]\nname = "app"\ndescription = "no longer uses ring or rsa"\n',
    "java": "<project>\n  <description>bcprov was removed</description>\n</project>\n",
    "ruby": "source 'https://rubygems.org'\n# rbnacl removed\ngem 'rails'\n",
    "php": '{\n  "description": "replaced phpseclib/phpseclib"\n}\n',
    "dotnet": "<Project>\n  <!-- SSH.NET removed -->\n</Project>\n",
}


# Upstream behaviour recorded as observed, not endorsed. Each is a candidate
# defect for a later, recorded change; M1 preserves it.
CHARACTERISED = {
    "go": {"id": "UP-01", "rule": "dependency", "title": "Crypto dependency: golang.org/x/crypto",
           "note": "Upstream counts a module path mentioned in a go.mod comment as a declared dependency"},
}


def load_dependencies():
    """Read DEPENDENCIES from the pinned snapshot without importing it."""
    sys.path.insert(0, os.path.join(HERE, "..", "qp_tests", "baseline", "upstream_snapshot"))
    import pqc_scan  # noqa: E402  (snapshot, byte-identical to the pinned upstream)
    return pqc_scan.DEPENDENCIES


def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def main():
    shutil.rmtree(ROOT, ignore_errors=True)
    expected = {"positive": [], "negative": [], "dependency": [], "dependency_negative": [], "characterised": []}
    for rule, items in POSITIVE.items():
        for rel, content, sev in items:
            write(rel, content)
            expected["positive"].append({"path": rel, "rule": rule, "severity": sev})
    for rule, items in NEGATIVE.items():
        for rel, content in items:
            write(rel, content)
            expected["negative"].append({"path": rel, "rule": rule})
    deps = load_dependencies()
    n = 0
    for eco, items in deps.items():
        for i, (name, sev, _note) in enumerate(items, 1):
            concrete = JAVA_CONCRETE.get(name, name)
            slug = re.sub(r"[^A-Za-z0-9]+", "-", concrete).strip("-").lower()
            rel = "manifests/%s/%02d-%s/%s" % (eco, i, slug, MANIFEST_FILE[eco])
            write(rel, manifest(eco, concrete))
            expected["dependency"].append({"path": rel, "ecosystem": eco, "signal": name.replace("\\", ""),
                                           "title": "Crypto dependency: " + name.replace("\\", ""), "severity": sev})
            n += 1
        rel = "manifests/%s/prose/%s" % (eco, MANIFEST_FILE[eco])
        write(rel, PROSE[eco])
        if eco in CHARACTERISED:
            expected["characterised"].append(dict(CHARACTERISED[eco], path=rel, ecosystem=eco))
        else:
            expected["dependency_negative"].append({"path": rel, "ecosystem": eco})
    with open(os.path.join(ROOT, "..", "corpus-expected.json"), "w", encoding="utf-8") as fh:
        json.dump(expected, fh, indent=2)
        fh.write("\n")
    print("rules %d (positives %d, negatives %d); dependency signals %d" % (
        len(POSITIVE), len(expected["positive"]), len(expected["negative"]), n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
