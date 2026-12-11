// Node sample tests: agility (fail closed, readers before writers, tamper) and an
// end-to-end check that the sample TLS server negotiates X25519MLKEM768, verified by the
// Quantum Preflight probe with a throwaway CA. Loopback only. Prepared with AI assistance.
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const tls = require('node:tls');
const { execFileSync, spawnSync } = require('node:child_process');
const c = require('../lib/crypto');
const { serverOptions } = require('../lib/tls-config');

const PROBE = path.join(__dirname, '..', '..', '..', 'skills', 'quantum-preflight', 'scripts', 'check_tls.sh');

function ring() {
  const r = c.keyring();
  c.addKey(r, 'k-old', 'a128gcm');
  c.addKey(r, 'k-new', 'a256gcm');
  return r;
}
const NEW = { writeAlg: 'a256gcm', readAllow: ['a128gcm', 'a256gcm'] };
const OLD = { writeAlg: 'a128gcm', readAllow: ['a128gcm'] };

test('round trip and readers before writers', () => {
  const r = ring();
  assert.strictEqual(c.open(c.seal(Buffer.from('hi'), r, NEW), r, NEW).toString(), 'hi');
  assert.strictEqual(c.open(c.seal(Buffer.from('old'), r, OLD), r, NEW).toString(), 'old');
});

test('disallowed algorithm, metadata tamper and wrong key fail closed', () => {
  const r = ring();
  const env = c.seal(Buffer.from('x'), r, NEW);
  assert.throws(() => c.open(c.seal(Buffer.from('x'), r, OLD), r, { writeAlg: 'a256gcm', readAllow: ['a256gcm'] }), c.CryptoError);
  assert.throws(() => c.open(env.replace('k-new', 'k-old'), r, NEW), c.CryptoError);
  assert.throws(() => c.open(env, ring(), NEW), c.CryptoError);
});

const OPENSSL = process.env.QP_OPENSSL_35;
const nodeHasHybrid = (() => { const [a, b] = process.versions.openssl.split('.').map(Number); return a > 3 || (a === 3 && b >= 5); })();

test('sample TLS server negotiates X25519MLKEM768, verified by the probe', { skip: !(OPENSSL && nodeHasHybrid) && 'needs QP_OPENSSL_35 and Node with OpenSSL 3.5+' }, async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'qp-node-'));
  const run = (...a) => execFileSync(OPENSSL, a, { cwd: d, stdio: 'ignore' });
  run('req', '-x509', '-newkey', 'ec', '-pkeyopt', 'ec_paramgen_curve:P-256', '-nodes', '-keyout', 'ca.key', '-out', 'ca.pem',
      '-days', '2', '-subj', '/CN=QP Sample CA', '-addext', 'basicConstraints=critical,CA:TRUE', '-addext', 'keyUsage=critical,keyCertSign');
  run('req', '-newkey', 'ec', '-pkeyopt', 'ec_paramgen_curve:P-256', '-nodes', '-keyout', 'leaf.key', '-out', 'leaf.csr', '-subj', '/CN=localhost');
  fs.writeFileSync(path.join(d, 'ext.cnf'), 'subjectAltName=DNS:localhost\nbasicConstraints=CA:FALSE\nextendedKeyUsage=serverAuth\n');
  run('x509', '-req', '-in', 'leaf.csr', '-CA', 'ca.pem', '-CAkey', 'ca.key', '-CAcreateserial', '-out', 'leaf.pem', '-days', '2', '-extfile', 'ext.cnf');
  const server = tls.createServer(serverOptions({ key: fs.readFileSync(path.join(d, 'leaf.key')), cert: fs.readFileSync(path.join(d, 'leaf.pem')) }),
    (s) => s.end('ok'));
  await new Promise((res) => server.listen(0, '127.0.0.1', res));
  const port = server.address().port;
  try {
    const p = await new Promise((resolve) => {
      const child = require('node:child_process').spawn('bash', [PROBE, `localhost:${port}`, '--ca-file', path.join(d, 'ca.pem'), '--format', 'json'],
        { env: { ...process.env, OPENSSL } });
      let out = '';
      child.stdout.on('data', (b) => { out += b; });
      child.on('close', (code) => resolve({ code, out }));
    });
    const doc = JSON.parse(p.out);
    assert.strictEqual(p.code, 0, JSON.stringify(doc.aggregate));
    assert.strictEqual(doc.offers[1].outcome, 'authenticated');
    assert.strictEqual(doc.offers[1].negotiated_group, 'X25519MLKEM768');
    assert.strictEqual(doc.offers[2].outcome, 'authenticated'); // classical clients still connect
  } finally {
    server.close();
    fs.rmSync(d, { recursive: true, force: true });
  }
});
