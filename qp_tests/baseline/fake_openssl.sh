#!/usr/bin/env bash
# Test-only OpenSSL stand-in for characterising the pinned upstream probe's
# decision logic offline. Never contacts a network. Behaviour is set by
# FAKE_MODE. Synthetic output only. Prepared with AI assistance.
if [ "${1:-}" = version ]; then echo "OpenSSL 3.5.4 30 Sep 2025 (test stand-in)"; exit 0; fi
groups=""; prev=""
for a in "$@"; do [ "$prev" = -groups ] && groups="$a"; prev="$a"; done
ok13() { echo "CONNECTION ESTABLISHED"; echo "Protocol version: TLSv1.3"; echo "Ciphersuite: TLS_AES_256_GCM_SHA384"; echo "Negotiated TLS1.3 group: $1"; }
ok12() { echo "CONNECTION ESTABLISHED"; echo "Protocol version: TLSv1.2"; echo "Ciphersuite: ECDHE-RSA-AES256-GCM-SHA384"; echo "Server Temp Key: $1, 253 bits"; }
alert() { echo "40C7:error:0A000410:SSL routines:ssl3_read_bytes:ssl/tls alert handshake failure"; }
case "${FAKE_MODE:-}" in
  pass) case "$groups" in X25519MLKEM768) ok13 X25519MLKEM768;; *) ok13 X25519;; esac ;;
  untrusted) echo "Verification error: self-signed certificate"
             case "$groups" in X25519MLKEM768) ok13 X25519MLKEM768;; *) ok13 X25519;; esac ;;
  hostname_mismatch) echo "Verification error: hostname mismatch"
             case "$groups" in X25519MLKEM768) ok13 X25519MLKEM768;; *) ok13 X25519;; esac ;;
  pq_refused) case "$groups" in X25519MLKEM768) alert;; *) ok13 X25519;; esac ;;
  classical_refused) case "$groups" in X25519:P-256) alert;; *) ok13 X25519MLKEM768;; esac ;;
  classical_tls12) case "$groups" in X25519MLKEM768) ok13 X25519MLKEM768;; *) ok12 X25519;; esac ;;
  unreachable) echo "connect:errno=111"; echo "40C7:error:8000006F:system library:BIO_connect:Connection refused"; exit 1 ;;
  wrong_pq_group) case "$groups" in X25519MLKEM768) ok13 SecP256r1MLKEM768;; *) ok13 X25519;; esac ;;
  *) echo "unknown FAKE_MODE" >&2; exit 1 ;;
esac
exit 0
