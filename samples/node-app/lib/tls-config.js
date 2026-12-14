// TLS server settings for the sample app: hybrid X25519MLKEM768 first, classical
// fallback kept, TLS 1.2 minimum. Requires Node built with OpenSSL 3.5+.
// Prepared with AI assistance.
'use strict';

function serverOptions({ key, cert }) {
  return { key, cert, minVersion: 'TLSv1.2', ecdhCurve: 'X25519MLKEM768:X25519:P-256' };
}

module.exports = { serverOptions };
