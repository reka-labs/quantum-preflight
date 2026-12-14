"""Crypto-agility module for the disposable Python sample app.

Demonstrates the Quantum Preflight migration patterns with library primitives only
(pyca/cryptography). It assembles no cryptographic construction of its own: AES-GCM,
Ed25519 and ML-DSA-65 are library calls, and the format below only labels and
authenticates which algorithm and key were used.

Envelope: ``v1.<alg>.<kid>.<nonce b64>.<ciphertext b64>``. The header
``v1.<alg>.<kid>`` is passed as AES-GCM associated data, so changing the algorithm ID
or key ID makes decryption fail (authenticated metadata).

Synthetic sample code for tests; not for production use. Prepared with AI assistance.
"""
import base64
import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives.asymmetric import ed25519, mldsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

SYMMETRIC = {"a128gcm": 16, "a256gcm": 32}  # algorithm ID -> key length in bytes
SIGNATURE = ("ed25519", "mldsa65")


class CryptoError(Exception):
    """Every failure is the same exception: callers fail closed."""


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def _unb64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


@dataclass
class Policy:
    write_alg: str = "a256gcm"
    read_allow: frozenset = frozenset({"a128gcm", "a256gcm"})
    signature_write: tuple = ("ed25519", "mldsa65")  # sign with both during transition
    signature_policy: str = "any"  # "any" allowed algorithm, or "both"
    signature_allow: frozenset = frozenset(SIGNATURE)


@dataclass
class Keyring:
    """Symmetric keys and signing keys, each bound to exactly one algorithm (per-key allowlist)."""
    symmetric: Dict[str, tuple] = field(default_factory=dict)  # kid -> (alg, key)
    signing: Dict[str, tuple] = field(default_factory=dict)  # kid -> (alg, private key)

    def new_symmetric(self, kid: str, alg: str) -> None:
        self.symmetric[kid] = (alg, AESGCM.generate_key(bit_length=SYMMETRIC[alg] * 8))

    def new_signing(self, kid: str, alg: str) -> None:
        key = ed25519.Ed25519PrivateKey.generate() if alg == "ed25519" else mldsa.MLDSA65PrivateKey.generate()
        self.signing[kid] = (alg, key)

    def current_kid(self, alg: str) -> str:
        kids = [k for k, (a, _) in self.symmetric.items() if a == alg]
        if not kids:
            raise CryptoError("no key for the configured writer algorithm")
        return sorted(kids)[-1]


def seal(plaintext: bytes, keys: Keyring, policy: Policy) -> str:
    alg = policy.write_alg
    kid = keys.current_kid(alg)
    header = "v1.%s.%s" % (alg, kid)
    nonce = os.urandom(12)
    ct = AESGCM(keys.symmetric[kid][1]).encrypt(nonce, plaintext, header.encode())
    return "%s.%s.%s" % (header, _b64(nonce), _b64(ct))


def open_(envelope: str, keys: Keyring, policy: Policy) -> bytes:
    try:
        version, alg, kid, nonce, ct = envelope.split(".")
    except ValueError:
        raise CryptoError("malformed envelope")
    if version != "v1" or alg not in SYMMETRIC or alg not in policy.read_allow:
        raise CryptoError("algorithm not allowed for reading")
    bound = keys.symmetric.get(kid)
    if bound is None or bound[0] != alg:
        raise CryptoError("unknown key or key not bound to this algorithm")
    try:
        return AESGCM(bound[1]).decrypt(_unb64(nonce), _unb64(ct), ("v1.%s.%s" % (alg, kid)).encode())
    except (InvalidTag, ValueError):
        raise CryptoError("decryption failed")


def sign(message: bytes, keys: Keyring, policy: Policy) -> List[dict]:
    out = []
    for alg in policy.signature_write:
        kid = sorted(k for k, (a, _) in keys.signing.items() if a == alg)[-1]
        out.append({"alg": alg, "kid": kid, "sig": _b64(keys.signing[kid][1].sign(message))})
    return out


def verify(message: bytes, signatures: List[dict], keys: Keyring, policy: Policy) -> None:
    """Fail closed unless the policy is met. 'any': at least one allowed, valid signature.
    'both': a valid signature for every allowed algorithm."""
    valid = set()
    for s in signatures:
        alg, kid = s.get("alg"), s.get("kid")
        if alg not in policy.signature_allow:
            raise CryptoError("signature algorithm not allowed")
        bound = keys.signing.get(kid)
        if bound is None or bound[0] != alg:
            raise CryptoError("signature names a key that is not bound to that algorithm")
        try:
            bound[1].public_key().verify(_unb64(s["sig"]), message)
        except (InvalidSignature, ValueError, KeyError):
            raise CryptoError("invalid signature")
        valid.add(alg)
    if policy.signature_policy == "both":
        if valid != set(policy.signature_allow):
            raise CryptoError("policy requires every allowed signature")
    elif not valid:
        raise CryptoError("no valid signature")


def algorithm_of(envelope: str) -> Optional[str]:
    parts = envelope.split(".")
    return parts[1] if len(parts) == 5 else None
