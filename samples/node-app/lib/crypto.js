// Crypto-agility module for the disposable Node sample app. Library primitives only
// (node:crypto AES-GCM); the envelope header is authenticated as associated data.
// Envelope: v1.<alg>.<kid>.<nonce b64url>.<ciphertext+tag b64url>. Prepared with AI assistance.
'use strict';
const crypto = require('node:crypto');

const ALGS = { a128gcm: { cipher: 'aes-128-gcm', len: 16 }, a256gcm: { cipher: 'aes-256-gcm', len: 32 } };

class CryptoError extends Error {}

function keyring() {
  return { symmetric: new Map() };
}

function addKey(ring, kid, alg) {
  ring.symmetric.set(kid, { alg, key: crypto.randomBytes(ALGS[alg].len) });
}

function seal(plaintext, ring, policy) {
  const kid = [...ring.symmetric].filter(([, v]) => v.alg === policy.writeAlg).map(([k]) => k).sort().pop();
  if (!kid) throw new CryptoError('no key for the writer algorithm');
  const header = `v1.${policy.writeAlg}.${kid}`;
  const nonce = crypto.randomBytes(12);
  const c = crypto.createCipheriv(ALGS[policy.writeAlg].cipher, ring.symmetric.get(kid).key, nonce);
  c.setAAD(Buffer.from(header));
  const ct = Buffer.concat([c.update(plaintext), c.final(), c.getAuthTag()]);
  return `${header}.${nonce.toString('base64url')}.${ct.toString('base64url')}`;
}

function open(envelope, ring, policy) {
  const parts = envelope.split('.');
  if (parts.length !== 5) throw new CryptoError('malformed envelope');
  const [v, alg, kid, nonce, body] = parts;
  if (v !== 'v1' || !ALGS[alg] || !policy.readAllow.includes(alg)) throw new CryptoError('algorithm not allowed');
  const bound = ring.symmetric.get(kid);
  if (!bound || bound.alg !== alg) throw new CryptoError('key not bound to this algorithm');
  try {
    const buf = Buffer.from(body, 'base64url');
    const d = crypto.createDecipheriv(ALGS[alg].cipher, bound.key, Buffer.from(nonce, 'base64url'));
    d.setAAD(Buffer.from(`v1.${alg}.${kid}`));
    d.setAuthTag(buf.subarray(buf.length - 16));
    return Buffer.concat([d.update(buf.subarray(0, buf.length - 16)), d.final()]);
  } catch (e) {
    throw new CryptoError('decryption failed');
  }
}

module.exports = { CryptoError, keyring, addKey, seal, open };
