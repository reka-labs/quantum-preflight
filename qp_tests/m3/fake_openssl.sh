#!/usr/bin/env bash
# Test-only OpenSSL stand-in for the M3 probe tests. Never touches a network.
# Each offer's behaviour is a truth-table partition name from the environment:
#   FAKE_DEFAULT, FAKE_HYBRID, FAKE_CLASSICAL, FAKE_P384   (default: authenticated)
#   FAKE_SLEEP_DEFAULT ... seconds to sleep before answering that offer
#   FAKE_LOG   file that records each invocation (and the SHA-256 of any -CAfile)
#   FAKE_VERSION, FAKE_KEMS to simulate old or limited OpenSSL builds
#   FAKE_RAW_<OFFER>, FAKE_RC_<OFFER>: print this file as the s_client output and exit with that status
#   FAKE_SLEEP_VERSION, FAKE_SLEEP_LIST, FAKE_SLEEP_X509: delay preflight commands
# Prepared with AI assistance.
[ -z "${FAKE_LOG:-}" ] || printf '%s\n' "$*" >> "$FAKE_LOG"
[ -z "${FAKE_PIDFILE:-}" ] || [ "${1:-}" = s_client ] || echo "$$ $1" >> "$FAKE_PIDFILE.pre"
case "${1:-}" in version) [ -z "${FAKE_SLEEP_VERSION:-}" ] || sleep "$FAKE_SLEEP_VERSION" ;; list) [ -z "${FAKE_SLEEP_LIST:-}" ] || sleep "$FAKE_SLEEP_LIST" ;; x509) [ -z "${FAKE_SLEEP_X509:-}" ] || sleep "$FAKE_SLEEP_X509" ;; esac
case "${1:-}" in
  version) echo "${FAKE_VERSION:-OpenSSL 3.5.4 30 Sep 2025 (test stand-in)}"; exit 0 ;;
  list) printf '%s\n' "${FAKE_KEMS:-  X25519MLKEM768 @ default
  SecP256r1MLKEM768 @ default
  SecP384r1MLKEM1024 @ default}"; exit 0 ;;
  x509)  # accept any file that has a complete PEM certificate block
    f=""; prev=""; for a in "$@"; do [ "$prev" = -in ] && f="$a"; prev="$a"; done
    grep -q -- '-----BEGIN CERTIFICATE-----' "$f" && grep -q -- '-----END CERTIFICATE-----' "$f"; exit $? ;;
  dgst)
    f="${*: -1}"
    if command -v sha256sum >/dev/null 2>&1; then h="$(sha256sum "$f" | cut -d' ' -f1)"; else h="$(shasum -a 256 "$f" | cut -d' ' -f1)"; fi
    echo "$h *$f"; exit 0 ;;
  s_client) ;;
  *) echo "fake: unsupported command $1" >&2; exit 1 ;;
esac
groups=""; ca=""; prev=""
for a in "$@"; do
  [ "$prev" = -groups ] && groups="$a"
  [ "$prev" = -CAfile ] && ca="$a"
  prev="$a"
done
if [ -n "$ca" ] && [ -n "${FAKE_LOG:-}" ]; then
  if command -v sha256sum >/dev/null 2>&1; then h="$(sha256sum "$ca" | cut -d' ' -f1)"; else h="$(shasum -a 256 "$ca" | cut -d' ' -f1)"; fi
  echo "CAFILE-SHA256 $h" >> "$FAKE_LOG"
fi
case "$groups" in
  "") offer=DEFAULT ;; X25519MLKEM768) offer=HYBRID ;; X25519:P-256) offer=CLASSICAL ;; SecP384r1MLKEM1024) offer=P384 ;;
  *) echo "fake: unexpected groups $groups" >&2; exit 1 ;;
esac
part_var="FAKE_$offer"; nap_var="FAKE_SLEEP_$offer"
part="${!part_var:-}"
nap="${!nap_var:-0}"
[ -n "${FAKE_PIDFILE:-}" ] && echo $$ >> "$FAKE_PIDFILE"
[ "$nap" = 0 ] || sleep "$nap"
raw_var="FAKE_RAW_$offer"; rc_var="FAKE_RC_$offer"
if [ -n "${!raw_var:-}" ]; then  # synthetic s_client output from a file, with a chosen exit status
  cat "${!raw_var}"; exit "${!rc_var:-0}"
fi
if [ -z "$part" ]; then
  case "$offer" in DEFAULT|HYBRID) part=authenticated_hybrid ;; CLASSICAL) part=authenticated_classical_1.3 ;; P384) part=authenticated_p384 ;; esac
fi
hs() {  # version group verification
  echo "Connecting to 127.0.0.1"; echo "CONNECTION ESTABLISHED"; echo "Protocol version: $1"
  echo "Ciphersuite: TLS_AES_256_GCM_SHA384"; echo "Peer certificate: CN=localhost"
  if [ "$3" = OK ]; then echo "Verification: OK"; else echo "Verification error: $3"; fi
  if [ "$1" = TLSv1.3 ]; then echo "Negotiated TLS1.3 group: $2"; else echo "Peer Temp Key: $2"; fi
  echo DONE
}
case "$offer:$part" in
  *:authenticated_hybrid) hs TLSv1.3 X25519MLKEM768 OK ;;
  *:authenticated_p384) hs TLSv1.3 SecP384r1MLKEM1024 OK ;;
  *:authenticated_classical_1.3) hs TLSv1.3 X25519 OK ;;
  *:authenticated_classical_1.2) hs TLSv1.2 "ECDH, prime256v1, 256 bits" OK ;;
  DEFAULT:indeterminate_peer_yes) echo "CONNECTION ESTABLISHED"; echo "Protocol version: TLSv1.3"; echo "Protocol version: TLSv1.2"; echo "Verification: OK" ;;
  HYBRID:indeterminate_peer_yes) hs TLSv1.3 SecP256r1MLKEM768 OK ;;
  *:indeterminate_peer_yes) hs TLSv1.3 X448 OK ;;
  *:indeterminate_peer_unknown) echo "Connecting to 127.0.0.1"; echo "40F7:error:0A000126:SSL routines::unexpected eof while reading"; exit 1 ;;
  *:negotiation_refused) echo "Connecting to 127.0.0.1"; echo "80DB:error:0A000410:SSL routines:ssl3_read_bytes:ssl/tls alert handshake failure:ssl/record/rec_layer_s3.c:918:SSL alert number 40"; exit 1 ;;
  *:trust_failure) hs TLSv1.3 X25519MLKEM768 "unable to get local issuer certificate" ;;
  *:identity_failure) hs TLSv1.3 X25519MLKEM768 "hostname mismatch" ;;
  HYBRID:protocol_below_minimum) hs TLSv1.2 "X25519, 253 bits" OK ;;
  *:protocol_below_minimum) hs TLSv1.1 "ECDH, prime256v1, 256 bits" OK ;;
  *:transport_failure) echo "Connecting to 127.0.0.1"; echo "80EB:error:8000006F:system library:BIO_connect:Connection refused"; echo "connect:errno=111"; exit 1 ;;
  *:silent) exit 1 ;;
  *) echo "fake: unknown partition $part" >&2; exit 1 ;;
esac
exit 0
