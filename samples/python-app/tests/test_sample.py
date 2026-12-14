"""Sample-app tests (U19 to U24, U28): agility, fail-closed, readers before writers,
metadata tamper, wrong keys, per-key algorithm allowlist, both-signatures policy,
staged re-encryption, rollback and backup recovery. Throwaway keys only.
Prepared with AI assistance."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from qp_sample import reencrypt  # noqa: E402
from qp_sample.crypto import CryptoError, Keyring, Policy, open_, seal, sign, verify  # noqa: E402


def keyring():
    k = Keyring()
    k.new_symmetric("k-old", "a128gcm")
    k.new_symmetric("k-new", "a256gcm")
    k.new_signing("s-ed", "ed25519")
    k.new_signing("s-ml", "mldsa65")
    return k


class Agility(unittest.TestCase):
    def setUp(self):
        self.k = keyring()
        self.old = Policy(write_alg="a128gcm")
        self.new = Policy()

    def test_round_trip_new_format(self):
        env = seal(b"hello", self.k, self.new)
        self.assertTrue(env.startswith("v1.a256gcm.k-new."))
        self.assertEqual(open_(env, self.k, self.new), b"hello")

    def test_readers_before_writers(self):
        legacy = seal(b"legacy", self.k, self.old)
        self.assertEqual(open_(legacy, self.k, self.new), b"legacy")  # new reader accepts old data

    def test_disallowed_and_unknown_algorithms_fail_closed(self):
        legacy = seal(b"legacy", self.k, self.old)
        strict = Policy(read_allow=frozenset({"a256gcm"}))
        with self.assertRaises(CryptoError):
            open_(legacy, self.k, strict)
        with self.assertRaises(CryptoError):
            open_(legacy.replace("a128gcm", "rot13", 1), self.k, self.new)

    def test_metadata_tamper_fails(self):
        env = seal(b"x", self.k, self.new)
        for forged in (env.replace("k-new", "k-old", 1), env.replace("a256gcm", "a128gcm", 1)):
            with self.assertRaises(CryptoError):
                open_(forged, self.k, self.new)

    def test_ciphertext_tamper_and_wrong_key_fail(self):
        env = seal(b"x", self.k, self.new)
        head, ct = env.rsplit(".", 1)
        with self.assertRaises(CryptoError):
            open_(head + "." + ("A" if ct[0] != "A" else "B") + ct[1:], self.k, self.new)
        other = keyring()
        with self.assertRaises(CryptoError):
            open_(env, other, self.new)


class Signatures(unittest.TestCase):
    def setUp(self):
        self.k = keyring()
        self.p = Policy()

    def test_dual_sign_and_verify(self):
        sigs = sign(b"release", self.k, self.p)
        self.assertEqual([s["alg"] for s in sigs], ["ed25519", "mldsa65"])
        verify(b"release", sigs, self.k, self.p)

    def test_old_classical_signature_still_verifies_under_any(self):
        old = [s for s in sign(b"m", self.k, self.p) if s["alg"] == "ed25519"]
        verify(b"m", old, self.k, self.p)

    def test_both_policy_rejects_a_single_signature(self):
        single = [s for s in sign(b"m", self.k, self.p) if s["alg"] == "mldsa65"]
        with self.assertRaises(CryptoError):
            verify(b"m", single, self.k, Policy(signature_policy="both"))

    def test_algorithm_confusion_and_per_key_allowlist(self):
        sigs = sign(b"m", self.k, self.p)
        confused = [dict(sigs[0], kid="s-ml")]  # claims ed25519 with the ML-DSA key
        with self.assertRaises(CryptoError):
            verify(b"m", confused, self.k, self.p)
        with self.assertRaises(CryptoError):
            verify(b"m", [dict(sigs[0], alg="rs256")], self.k, self.p)

    def test_tampered_message_fails(self):
        with self.assertRaises(CryptoError):
            verify(b"other", sign(b"m", self.k, self.p), self.k, self.p)

    def test_signature_sizes_recorded(self):
        import base64
        sig = [s for s in sign(b"m", self.k, self.p) if s["alg"] == "mldsa65"][0]["sig"]
        self.assertEqual(len(base64.urlsafe_b64decode(sig + "==")), 3309)  # FIPS 204 ML-DSA-65


class Reencryption(unittest.TestCase):
    def setUp(self):
        self.k = keyring()
        self.old = Policy(write_alg="a128gcm")
        self.new = Policy()
        self.store = reencrypt.Store({"r%02d" % i: seal(b"data-%d" % i, self.k, self.old) for i in range(10)})
        self.original = {k: v["data"] for k, v in self.store.rows.items()}

    def test_dry_run_changes_nothing(self):
        out = reencrypt.run(self.store, self.k, self.new, {}, dry_run=True)
        self.assertEqual(out["to_reencrypt"], 10)
        self.assertEqual({k: v["data"] for k, v in self.store.rows.items()}, self.original)

    def test_idempotent_and_resumable(self):
        cp = {}
        with self.assertRaises(RuntimeError):
            reencrypt.run(self.store, self.k, self.new, cp, fail_after=4)
        self.assertEqual(reencrypt.plan(self.store, self.new)["to_reencrypt"], 6)
        out = reencrypt.run(self.store, self.k, self.new, cp)
        self.assertEqual(out["changed"], 6)
        self.assertEqual(reencrypt.run(self.store, self.k, self.new, cp)["changed"], 0)
        for i, row in enumerate(sorted(self.store.rows)):
            self.assertEqual(open_(self.store.rows[row]["data"], self.k, self.new), b"data-%d" % i)

    def test_rollback_restores_old_data(self):
        reencrypt.run(self.store, self.k, self.new, {})
        self.assertEqual(reencrypt.rollback(self.store), 10)
        self.assertEqual({k: v["data"] for k, v in self.store.rows.items()}, self.original)

    def test_backup_recovery_after_commit_needs_old_key_until_expiry(self):
        reencrypt.run(self.store, self.k, self.new, {})
        backups = {k: v["backup"] for k, v in self.store.rows.items()}
        reencrypt.commit(self.store)
        for rid, env in backups.items():  # an external backup taken before the job still opens
            self.assertTrue(open_(env, self.k, self.new).startswith(b"data-"))


if __name__ == "__main__":
    unittest.main()
