"""Staged, resumable, idempotent re-encryption job for the sample app.

Pattern only, for disposable test data: the job never runs as a side effect of a
code change. Each record moves old -> staged (new ciphertext, verified by decrypting it)
-> committed, keeping the old ciphertext as a backup until the batch is committed.
Rollback restores the backup. Prepared with AI assistance.
"""
from typing import Dict

from .crypto import CryptoError, Keyring, Policy, algorithm_of, open_, seal


class Store:
    """Minimal record store: {id: {"data": envelope, "backup": envelope or None}}."""

    def __init__(self, records: Dict[str, str]):
        self.rows = {k: {"data": v, "backup": None} for k, v in records.items()}


def plan(store: Store, policy: Policy) -> Dict[str, int]:
    todo = [k for k, r in store.rows.items() if algorithm_of(r["data"]) != policy.write_alg]
    return {"total": len(store.rows), "to_reencrypt": len(todo)}


def run(store: Store, keys: Keyring, policy: Policy, checkpoint: dict, dry_run: bool = False,
        fail_after: int = -1) -> Dict[str, int]:
    """Re-encrypt records not yet on the writer algorithm. `checkpoint` persists progress so a
    crashed run resumes; `fail_after` simulates a crash for tests."""
    if dry_run:
        return dict(plan(store, policy), changed=0)
    changed = 0
    for rid in sorted(store.rows):
        if rid in checkpoint.get("done", ()):
            continue
        row = store.rows[rid]
        if algorithm_of(row["data"]) == policy.write_alg:
            checkpoint.setdefault("done", []).append(rid)
            continue
        if changed == fail_after:
            raise RuntimeError("simulated crash")
        plaintext = open_(row["data"], keys, policy)
        new = seal(plaintext, keys, policy)
        if open_(new, keys, policy) != plaintext:  # verify before switching
            raise CryptoError("verification of new ciphertext failed")
        row["backup"], row["data"] = row["data"], new
        checkpoint.setdefault("done", []).append(rid)
        changed += 1
    return dict(plan(store, policy), changed=changed)


def commit(store: Store) -> None:
    for row in store.rows.values():
        row["backup"] = None


def rollback(store: Store) -> int:
    restored = 0
    for row in store.rows.values():
        if row["backup"] is not None:
            row["data"], row["backup"] = row["backup"], None
            restored += 1
    return restored
