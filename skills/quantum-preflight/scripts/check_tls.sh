#!/usr/bin/env bash
# pqc-scan: ignore-file
# check_tls.sh - authenticated check of hybrid post-quantum TLS key exchange.
# Part of the Quantum Preflight agent skill (derived from the `quantum-safe` skill). Read-only: opens TLS handshakes, sends no data.
#
# Usage: check_tls.sh HOST[:PORT] [--servername NAME] [--also-p384]
#                     [--policy transitional|strict] [--ca-file FILE] [--format text|json]
#   HOST may be a name, IPv4, or [IPv6]. PORT defaults to 443.
#   Set OPENSSL=/path/to/openssl to choose the binary (needs OpenSSL 3.5+).
#
# Offers: default, hybrid-only (X25519MLKEM768), classical-only (X25519:P-256),
#   and with --also-p384 the optional SecP384r1MLKEM1024 (never affects the exit).
# A result counts only if the certificate chain and the identity verify
#   (system trust, or exclusively the --ca-file you give; no fallback).
#
# Exit: 0 the selected policy is satisfied
#       1 the server was reached but the policy is not satisfied
#       2 usage error or local problem (OpenSSL, CA file, no time limit available)
#       3 no primary offer reached the server
# Quantum Preflight (MIT, see NOTICE.md): outcome and exit contract QALIS DEV-02.

set -u

VERSION="2.0.0.dev0"
PER_OFFER=15
DEADLINE=90
CA_MAX_BYTES=1048576

usage() { sed -n '3,20p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2; }
die_usage() { printf 'error: %s\n' "$1" >&2; exit 2; }

[ $# -ge 1 ] || usage
TARGET=""
SNI=""
SNI_EXPLICIT=0
ALSO_P384=0
POLICY="transitional"
CA_FILE=""
FORMAT="text"
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage ;;
    --servername)
      if [ $# -lt 2 ] || [ -z "$2" ] || [ "${2#-}" != "$2" ]; then die_usage "--servername needs a value"; fi
      [[ "$2" =~ ^[A-Za-z0-9._:-]+$ ]] || die_usage "--servername must be a host name or IP address"
      SNI="$2"; SNI_EXPLICIT=1; shift 2 ;;
    --also-p384) ALSO_P384=1; shift ;;
    --policy)
      [ $# -ge 2 ] || die_usage "--policy needs a value"
      case "$2" in transitional|strict) POLICY="$2" ;; *) die_usage "--policy must be transitional or strict" ;; esac
      shift 2 ;;
    --ca-file)
      if [ $# -lt 2 ] || [ -z "$2" ]; then die_usage "--ca-file needs a value"; fi
      CA_FILE="$2"; shift 2 ;;
    --format)
      [ $# -ge 2 ] || die_usage "--format needs a value"
      case "$2" in text|json) FORMAT="$2" ;; *) die_usage "--format must be text or json" ;; esac
      shift 2 ;;
    -*) die_usage "unknown option" ;;
    *) [ -z "$TARGET" ] || die_usage "only one target is allowed"; TARGET="$1"; shift ;;
  esac
done
[ -n "$TARGET" ] || usage

if [[ "$TARGET" =~ ^\[([0-9a-fA-F:.]+)\](:([0-9]+))?$ ]]; then
  HOST="${BASH_REMATCH[1]}"; PORT="${BASH_REMATCH[3]:-443}"; CONNECT="[$HOST]:$PORT"
elif [[ "$TARGET" =~ ^([A-Za-z0-9._-]+)(:([0-9]+))?$ ]]; then
  HOST="${BASH_REMATCH[1]}"; PORT="${BASH_REMATCH[3]:-443}"; CONNECT="$HOST:$PORT"
else
  die_usage "expected HOST[:PORT]"
fi
if ! [[ "$PORT" =~ ^[0-9]{1,5}$ ]] || [ "$PORT" -lt 1 ] || [ "$PORT" -gt 65535 ]; then die_usage "port must be 1 to 65535"; fi
[ -n "$SNI" ] || SNI="$HOST"
# Reference identity (R06): the name or address the certificate must match. An explicit
# --servername is always the reference identity, also for an IP target; otherwise the
# target host is. An IP reference is checked with -verify_ip and sends no SNI (RFC 6066);
# a name is sent as SNI and checked with -verify_hostname.
REFID="$HOST"; [ "$SNI_EXPLICIT" -eq 1 ] && REFID="$SNI"
REFID_IS_IP=0
if [[ "$REFID" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]] || [[ "$REFID" == *:* ]]; then REFID_IS_IP=1; fi
if [ -n "${QP_PROBE_DEADLINE_SECONDS:-}" ]; then  # may only lower the total deadline
  [[ "$QP_PROBE_DEADLINE_SECONDS" =~ ^[0-9]+$ ]] || die_usage "QP_PROBE_DEADLINE_SECONDS must be a whole number"
  [ "$QP_PROBE_DEADLINE_SECONDS" -lt "$DEADLINE" ] && DEADLINE="$QP_PROBE_DEADLINE_SECONDS"
fi

# ---------------------------------------------------------------- output helpers
json_str() {  # JSON string literal; control characters escaped
  local s="$1" out="" c i
  for (( i = 0; i < ${#s}; i++ )); do
    c="${s:i:1}"
    # shellcheck disable=SC1003  # the backslash branch is a literal backslash, escaped for JSON
    case "$c" in
      '"') out+='\"' ;;
      '\') out+='\\' ;;
      $'\n') out+='\n' ;; $'\r') out+='\r' ;; $'\t') out+='\t' ;;
      *) if [[ "$c" < ' ' ]]; then out+="$(printf '\\u%04x' "'$c")"; else out+="$c"; fi ;;
    esac
  done
  printf '"%s"' "$out"
}
json_or_null() { if [ -n "$1" ]; then json_str "$1"; else printf 'null'; fi; }
clean_line() { printf '%s' "$1" | tr -d '\000-\010\013-\037\177' | cut -c1-200; }

RUN_ID="probe-$(od -An -N6 -tx1 /dev/urandom 2>/dev/null | tr -d ' \n')"
[ "$RUN_ID" != "probe-" ] || RUN_ID="probe-$$-$RANDOM"
RUN_TIME="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
START=$SECONDS
TMPD=""
OSSL=""
OSSL_VERSION=""
OSSL_SOURCE=""
TRUST_KIND="system"
[ -z "$CA_FILE" ] || TRUST_KIND="ca_file"  # the requested trust mode is reported even if preflight fails (R08)
TRUST_DIGEST=""

# shellcheck disable=SC2317,SC2329  # invoked by the traps below
cleanup() {
  # Background jobs are the timer processes themselves (timeout forwards the signal to
  # OpenSSL; under perl, the job is OpenSSL), so no helper such as pkill is needed.
  local pids p
  pids="$(jobs -p 2>/dev/null || true)"
  for p in $pids; do kill -TERM "$p" 2>/dev/null || true; done
  [ -z "$TMPD" ] || rm -rf "$TMPD"
}
trap cleanup EXIT
trap 'cleanup; exit 130' INT
trap 'cleanup; exit 143' TERM

# Offer state, indexed 0 default, 1 hybrid_only, 2 classical_only, 3 p384_hybrid.
# Indexed arrays keep the probe compatible with Bash 3.2 (the macOS /bin/bash).
OFFERS=(default hybrid_only classical_only p384_hybrid)
GROUPS_FOR=("" "X25519MLKEM768" "X25519:P-256" "SecP384r1MLKEM1024")
OUT=(not_run not_run not_run not_run); PEER=(no no no no); VER=("" "" "" ""); GRP=("" "" "" "")
CHAIN=("" "" "" ""); IDENT=("" "" "" ""); WHY=("" "" "" "not selected")
D=0; H=1; C=2; P=3

emit_error() {  # preflight error: exit 2, error document in JSON mode
  local reason="$1" i
  for i in 0 1 2 3; do
    [ "${OUT[$i]}" = "unsupported_local" ] || { OUT[i]="not_run"; WHY[i]="preflight failed"; }
    PEER[i]="no"
  done
  if [ "$FORMAT" = "json" ]; then
    printf '{\n  "schema_version": "1.0",\n  "run": {"run_id": %s, "tool_version": %s, "time": %s},\n' \
      "$(json_str "$RUN_ID")" "$(json_str "$VERSION")" "$(json_str "$RUN_TIME")"
    printf '  "status": "error",\n  "error": {"kind": "preflight", "reason": %s},\n' "$(json_str "$reason")"
    printf '  "target": null,\n  "openssl_version": null,\n'
    print_trust_json
    printf '  "policy": %s,\n' "$(json_str "$POLICY")"
    print_offers_json
    printf '  "aggregate": {"satisfied": false, "exit_code": 2, "primary_reached": "no", "reasons": [%s]}\n}\n' \
      "$(json_str "preflight: $reason")"
  fi
  printf 'error: %s\n' "$reason" >&2
  exit 2
}

print_trust_json() {
  if [ "$TRUST_KIND" = "ca_file" ]; then
    printf '  "trust": {"kind": "ca_file", "digest": %s},\n' "$(json_or_null "$TRUST_DIGEST")"
  else
    printf '  "trust": {"kind": "system"},\n'
  fi
}

print_offers_json() {
  local i sep
  printf '  "offers": [\n'
  for i in 0 1 2 3; do
    sep=","; [ "$i" -eq 3 ] && sep=""
    printf '    {"offer": %s, "primary": %s, "groups_offered": %s, "outcome": %s, "peer_response": %s' \
      "$(json_str "${OFFERS[$i]}")" "$([ "$i" -eq 3 ] && echo false || echo true)" "$(json_str "${GROUPS_FOR[$i]}")" \
      "$(json_str "${OUT[$i]}")" "$(json_str "${PEER[$i]}")"
    printf ', "tls_version": %s, "negotiated_group": %s' "$(json_or_null "${VER[$i]}")" "$(json_or_null "${GRP[$i]}")"
    printf ', "chain_verified": %s, "identity_verified": %s' "${CHAIN[$i]:-null}" "${IDENT[$i]:-null}"
    [ -z "${WHY[$i]}" ] || printf ', "reason": %s' "$(json_str "${WHY[$i]}")"
    printf '}%s\n' "$sep"
  done
  printf '  ],\n'
}

# ---------------------------------------------------------------- preflight
TMPD="$(mktemp -d 2>/dev/null)" || { TMPD=""; emit_error "cannot create a private temporary directory"; }
chmod 700 "$TMPD"
if command -v timeout >/dev/null 2>&1; then
  TIMER=(timeout -k 2)
elif command -v perl >/dev/null 2>&1; then
  TIMER=(perl -e 'alarm shift @ARGV; exec @ARGV or exit 127')
else
  emit_error "no time-limit mechanism (timeout or perl) is available; the probe will not run unbounded"
fi
GRACE=0  # subprocess limits use the whole budget; the wall-clock bound is the deadline plus timeout's 2 s kill grace

remaining() { echo $((DEADLINE - (SECONDS - START))); }

# Every subprocess runs under one total budget (R08): its limit is the smaller of its own
# cap and what is left of the deadline, and it runs as a background job so an interrupt
# stops it promptly. bounded_to FILE CAP CMD... writes stdout to FILE; status 124 means
# the time limit (or the total deadline) was reached.
bounded_to() {
  local file="$1" cap="$2" left
  shift 2
  left=$(( $(remaining) - GRACE ))
  [ "$left" -gt 0 ] || return 124
  [ "$cap" -le "$left" ] || cap="$left"
  "${TIMER[@]}" "$cap" "$@" </dev/null >"$file" 2>/dev/null &
  wait "$!"
}
deadline_error() { emit_error "the total deadline of ${DEADLINE} s was reached during $1"; }

ossl_ok() {  # OpenSSL 3.5 or later (not LibreSSL); status 124 if the check ran out of time
  local v rc
  bounded_to "$TMPD/version" 10 "$1" version; rc=$?
  [ "$rc" -ne 124 ] || return 124
  [ "$rc" -eq 0 ] || return 1
  v="$(head -n1 "$TMPD/version")"
  [[ "$v" =~ ^OpenSSL\ ([0-9]+)\.([0-9]+) ]] || return 1
  local major="${BASH_REMATCH[1]}" minor="${BASH_REMATCH[2]}"
  [ "$major" -gt 3 ] || { [ "$major" -eq 3 ] && [ "$minor" -ge 5 ]; } || return 1
  OSSL_VERSION="$(printf '%s' "$v" | cut -d' ' -f1-2)"
}
if [ -n "${OPENSSL:-}" ]; then
  # An explicit choice is honoured exactly: never silently replaced by another binary.
  ossl_ok "$OPENSSL"; rc=$?
  [ "$rc" -ne 124 ] || deadline_error "the OpenSSL version check"
  [ "$rc" -ne 0 ] || OSSL="$OPENSSL"
  [ -n "$OSSL" ] || emit_error "the OpenSSL named by OPENSSL is not OpenSSL 3.5 or later"
  OSSL_SOURCE="OPENSSL environment variable"
else
  for c in openssl /opt/homebrew/opt/openssl@3/bin/openssl /usr/local/opt/openssl@3/bin/openssl \
           /opt/homebrew/bin/openssl /usr/local/bin/openssl /usr/bin/openssl; do
    command -v "$c" >/dev/null 2>&1 || continue
    ossl_ok "$c"; rc=$?
    [ "$rc" -ne 124 ] || deadline_error "OpenSSL discovery"
    if [ "$rc" -eq 0 ]; then OSSL="$c"; break; fi
  done
  [ -n "$OSSL" ] || emit_error "OpenSSL 3.5 or later not found (set OPENSSL=/path/to/openssl)"
  OSSL_SOURCE="discovered on this system"
fi

bounded_to "$TMPD/kems" 10 "$OSSL" list -kem-algorithms; rc=$?
[ "$rc" -ne 124 ] || deadline_error "the OpenSSL group check"
KEMS="$(cat "$TMPD/kems" 2>/dev/null || true)"
group_supported() {
  case "$1" in
    X25519MLKEM768) printf '%s' "$KEMS" | grep -qi 'X25519MLKEM768' ;;
    SecP384r1MLKEM1024) printf '%s' "$KEMS" | grep -qi 'SecP384r1MLKEM1024' ;;
    *) return 0 ;;
  esac
}
if ! group_supported X25519MLKEM768; then
  OUT[H]="unsupported_local"; WHY[H]="local OpenSSL cannot offer X25519MLKEM768"
  emit_error "local OpenSSL cannot offer X25519MLKEM768"
fi

file_id() {  # device:inode:size:mtime:type of the file a path names now (GNU or BSD stat)
  stat -L -c '%d:%i:%s:%Y:%F' -- "$1" 2>/dev/null || stat -L -f '%d:%i:%z:%m:%HT' -- "$1" 2>/dev/null
}

if [ -n "$CA_FILE" ]; then
  # TS-04: the file is checked by path, copied once under a time limit (so a file swapped
  # for a FIFO cannot block the probe), and the same file is checked again after the copy.
  # The copy is read twice and both reads must agree. Every later step, including the
  # digest and OpenSSL's trust store, uses the retained copy only. Residual races (a
  # change and a change back between the checks) are mitigated, not eliminated.
  [ -e "$CA_FILE" ] || emit_error "CA file not found"
  if [ -p "$CA_FILE" ] || [ -S "$CA_FILE" ] || [ -b "$CA_FILE" ] || [ -c "$CA_FILE" ]; then
    emit_error "CA file is not a regular file"
  fi
  [ -f "$CA_FILE" ] || emit_error "CA file is not a regular file"
  [ -r "$CA_FILE" ] || emit_error "CA file cannot be read"
  [ -s "$CA_FILE" ] || emit_error "CA file is empty"
  ID_BEFORE="$(file_id "$CA_FILE")" || emit_error "CA file cannot be checked"
  case "$ID_BEFORE" in *":regular file"|*":regular empty file"|*":Regular File") ;; *) emit_error "CA file is not a regular file" ;; esac
  SIZE_BEFORE="$(printf '%s' "$ID_BEFORE" | cut -d: -f3)"
  [[ "$SIZE_BEFORE" =~ ^[0-9]+$ ]] || emit_error "CA file cannot be checked"
  [ "$SIZE_BEFORE" -le "$CA_MAX_BYTES" ] || emit_error "CA file exceeds 1 MiB"
  bounded_to "$TMPD/ca.pem" 10 head -c $((CA_MAX_BYTES + 1)) -- "$CA_FILE"; rc=$?
  [ "$rc" -ne 124 ] || emit_error "CA file could not be read within the time limit"
  [ "$rc" -eq 0 ] || emit_error "CA file cannot be read"
  bounded_to "$TMPD/ca.check" 10 head -c $((CA_MAX_BYTES + 1)) -- "$CA_FILE"; rc=$?
  [ "$rc" -eq 0 ] || emit_error "CA file could not be read again within the time limit"
  ID_AFTER="$(file_id "$CA_FILE")" || emit_error "CA file changed while it was read"
  { [ "$ID_BEFORE" = "$ID_AFTER" ] && cmp -s "$TMPD/ca.pem" "$TMPD/ca.check"; } || emit_error "CA file changed while it was read"
  [ "$(wc -c < "$TMPD/ca.pem" | tr -d ' ')" = "$SIZE_BEFORE" ] || emit_error "CA file changed while it was read"
  bounded_to "$TMPD/x509.out" 10 "$OSSL" x509 -in "$TMPD/ca.pem" -noout; rc=$?
  [ "$rc" -ne 124 ] || deadline_error "the CA file check"
  if ! grep -q -- '-----BEGIN CERTIFICATE-----' "$TMPD/ca.pem" || [ "$rc" -ne 0 ]; then
    emit_error "CA file contains no valid certificate"
  fi
  bounded_to "$TMPD/dgst.out" 10 "$OSSL" dgst -sha256 -r "$TMPD/ca.pem"; rc=$?
  [ "$rc" -ne 124 ] || deadline_error "the CA file digest"
  TRUST_DIGEST="sha256:$(cut -d' ' -f1 < "$TMPD/dgst.out")"
  [[ "$TRUST_DIGEST" =~ ^sha256:[0-9a-f]{64}$ ]] || { TRUST_DIGEST=""; emit_error "cannot compute the CA file digest"; }
fi

# ---------------------------------------------------------------- handshakes
canon_group() {  # canonical group name from s_client text; exact aliases only (R07)
  local g
  g="$(printf '%s' "$1" | sed -E 's/^(ECDH|DH), *//; s/, *[0-9]+ bits$//; s/ +$//')"
  case "$g" in
    prime256v1|secp256r1|P-256) echo "P-256" ;;
    secp384r1|P-384) echo "P-384" ;;
    secp521r1|P-521) echo "P-521" ;;
    X25519|x25519) echo "X25519" ;;
    X448|x448) echo "X448" ;;
    *) printf '%s' "$g" ;;  # reported as is; an unknown name never matches a named allowlist entry
  esac
}

in_allowlist() {  # offer-index group version
  case "$1" in
    0) [[ "$2" =~ ^[A-Za-z0-9_-]+$ ]] ;;
    1) [ "$2" = "X25519MLKEM768" ] && [ "$3" = "TLSv1.3" ] ;;
    2) { [ "$2" = "X25519" ] || [ "$2" = "P-256" ]; } ;;
    3) [ "$2" = "SecP384r1MLKEM1024" ] && [ "$3" = "TLSv1.3" ] ;;
  esac
}

lines_of() { printf '%s\n' "$1" | sed -En "$2" | sed '/^$/d' | sort -u; }  # portable ERE (GNU and BSD sed)
count_of() { if [ -z "$1" ]; then echo 0; else printf '%s\n' "$1" | wc -l | tr -d ' '; fi; }

classify() {  # offer index, s_client output, exit status. Fails closed (R07).
  # Precedence: execution error, timeout, local error, conflicting output, exit status,
  # then version, verification, identity and group. A non-zero exit means the handshake
  # was not shown to complete, so no version or group in the output can override it.
  local o="$1" out="$2" rc="$3" proto group gl vok verr alert desc refusal=0 connerr=0
  if [ "$rc" -eq 126 ] || [ "$rc" -eq 127 ]; then
    OUT[o]="unsupported_local"; PEER[o]="no"; WHY[o]="s_client could not be run (status $rc)"; return
  fi
  if [ "$rc" -eq 124 ] || [ "$rc" -eq 137 ] || [ "$rc" -eq 142 ]; then
    # A timeout is never evidence of refusal (DEV-02).
    if printf '%s' "$out" | grep -Eq 'CONNECTION ESTABLISHED|Protocol version|Verification|alert'; then
      OUT[o]="indeterminate"; PEER[o]="unknown"; WHY[o]="timed out after a partial response"
    else
      OUT[o]="transport_failure"; PEER[o]="no"; WHY[o]="timed out before any TLS response"
    fi
    return
  fi
  if printf '%s' "$out" | grep -Eqi 'SSL_CONF_cmd|Failed to set groups|unknown group|Error with command|no suitable key share|no protocols available|no ciphers available|unknown option|Error setting|unable to load'; then
    OUT[o]="unsupported_local"; PEER[o]="no"; WHY[o]="local OpenSSL could not make this offer"; return
  fi
  proto="$(lines_of "$out" 's/^Protocol version: *//p')"
  gl="$(lines_of "$out" 's/^Negotiated TLS1.3 group: *//p')"
  [ -n "$gl" ] || gl="$(lines_of "$out" 's/^(Server|Peer) Temp Key: *//p')"
  vok="$(printf '%s\n' "$out" | grep -c '^Verification: OK *$' || true)"
  verr="$( { printf '%s\n' "$out" | sed -n 's/^Verification error: *//p'; printf '%s\n' "$out" | sed -n 's/^verify error:\(num=[0-9]*:\)\{0,1\}//p'; } | sed '/^$/d' | sort -u)"
  # OpenSSL 3.x prints "ssl/tls alert ...", OpenSSL 4.x prints "tls alert ...".
  alert="$(printf '%s\n' "$out" | grep -Eio '(ssl/tls|sslv3|tlsv1[0-9.]*|tls) alert [a-z ]+' | head -n1)"
  if [ -n "$alert" ]; then
    desc="$(printf '%s' "$alert" | tr '[:upper:]' '[:lower:]' | sed -E 's/^[^ ]+ alert //; s/ +$//')"
    # Only an alert the peer sent (OpenSSL prints its number) that rejects the offered
    # parameters counts as a refusal. Anything else, such as a request for a client
    # certificate, is not attributable to the offer.
    if printf '%s' "$out" | grep -q 'SSL alert number' && \
       case "$desc" in "handshake failure"|"insufficient security"|"protocol version") true ;; *) false ;; esac; then
      refusal=1
    fi
  fi
  if printf '%s' "$out" | grep -Eqi 'connection refused|no route to host|network is unreachable|name or service not known|nodename nor servname|getaddrinfo|could not resolve|connect:errno'; then
    connerr=1
  fi
  if [ "$(count_of "$proto")" -gt 1 ] || [ "$(count_of "$gl")" -gt 1 ]; then
    OUT[o]="indeterminate"; PEER[o]="yes"; WHY[o]="conflicting handshake output"; return
  fi
  if [ -n "$proto" ]; then
    PEER[o]="yes"
    case "$proto" in
      SSLv3|TLSv1|TLSv1.1|TLSv1.2|TLSv1.3) VER[o]="$proto" ;;
      *) OUT[o]="indeterminate"; WHY[o]="$(clean_line "unrecognised protocol version: $proto")"; return ;;
    esac
    group=""; [ -z "$gl" ] || group="$(canon_group "$gl")"
    GRP[o]="$group"
    if [ "$refusal" -eq 1 ]; then
      OUT[o]="indeterminate"; WHY[o]="$(clean_line "handshake output together with a peer $alert")"; return
    fi
    if [ "$connerr" -eq 1 ]; then  # a connection error contradicts a handshake, whatever the exit status
      OUT[o]="indeterminate"; WHY[o]="handshake output together with a connection error"; return
    fi
    if [ "$rc" -ne 0 ]; then
      OUT[o]="indeterminate"; WHY[o]="handshake output, but s_client ended with status $rc"; return
    fi
    case "$proto" in
      SSLv3|TLSv1|TLSv1.1) OUT[o]="protocol_below_minimum"; WHY[o]="completed at $proto"; return ;;
    esac
    if { [ "$o" -eq 1 ] || [ "$o" -eq 3 ]; } && [ "$proto" != "TLSv1.3" ]; then
      OUT[o]="protocol_below_minimum"; WHY[o]="hybrid offer completed at $proto"; return
    fi
    if [ "$vok" -gt 0 ] && [ -n "$verr" ]; then
      OUT[o]="indeterminate"; WHY[o]="conflicting verification output"; return
    fi
    if [ -n "$verr" ]; then
      if printf '%s\n' "$verr" | grep -Evq 'hostname mismatch|IP address mismatch|email address mismatch'; then
        CHAIN[o]=false; IDENT[o]=""; OUT[o]="trust_failure"
        WHY[o]="$(clean_line "chain not verified: $(printf '%s\n' "$verr" | head -n1)")"; return
      fi
      CHAIN[o]=true; IDENT[o]=false; OUT[o]="identity_failure"
      WHY[o]="$(clean_line "certificate does not match the reference identity $REFID: $(printf '%s\n' "$verr" | head -n1)")"; return
    fi
    if [ "$vok" -eq 0 ]; then
      OUT[o]="indeterminate"; WHY[o]="verification result not reported"; return
    fi
    CHAIN[o]=true; IDENT[o]=true
    if [ -z "$group" ]; then
      OUT[o]="indeterminate"; WHY[o]="negotiated group not reported"; return
    fi
    if ! in_allowlist "$o" "$group" "$proto"; then
      OUT[o]="indeterminate"; WHY[o]="$(clean_line "unexpected group: $group")"; return
    fi
    OUT[o]="authenticated"; WHY[o]=""
    return
  fi
  if [ -n "$alert" ]; then
    if [ "$refusal" -eq 1 ] && [ "$rc" -ne 0 ]; then
      OUT[o]="negotiation_refused"; PEER[o]="yes"; WHY[o]="$(clean_line "peer $alert in response to this offer")"; return
    fi
    if [ "$refusal" -eq 1 ]; then
      OUT[o]="indeterminate"; PEER[o]="yes"; WHY[o]="$(clean_line "peer $alert reported, but s_client ended with status 0")"; return
    fi
    OUT[o]="indeterminate"; PEER[o]="yes"; WHY[o]="$(clean_line "alert not attributable to this offer: $alert")"; return
  fi
  if [ "$connerr" -eq 1 ]; then
    if [ "$rc" -eq 0 ]; then
      OUT[o]="indeterminate"; PEER[o]="unknown"; WHY[o]="connection error reported, but s_client ended with status 0"; return
    fi
    OUT[o]="transport_failure"; PEER[o]="no"; WHY[o]="no connection to the target"; return
  fi
  OUT[o]="indeterminate"; PEER[o]="unknown"; WHY[o]="no parseable handshake result"
}

handshake() {  # offer index
  local i="$1" o="$1" groups="${GROUPS_FOR[$1]}" left per out rc
  local -a args=(s_client -connect "$CONNECT" -brief)
  if [ "$REFID_IS_IP" -eq 1 ]; then args+=(-verify_ip "$REFID"); else args+=(-servername "$REFID" -verify_hostname "$REFID"); fi
  if [ "$TRUST_KIND" = "ca_file" ]; then args+=(-CAfile "$TMPD/ca.pem" -no-CApath -no-CAstore); fi
  [ -z "$groups" ] || args+=(-groups "$groups")
  left=$(( $(remaining) - GRACE ))
  if [ "$left" -le 0 ]; then
    OUT[o]="not_run"; PEER[o]="no"; WHY[o]="total deadline of ${DEADLINE} s reached"; return
  fi
  per=$PER_OFFER; [ "$left" -lt "$per" ] && per="$left"
  # Run as a background job and wait: a trap can interrupt `wait`, so SIGINT and
  # SIGTERM stop the probe and its children promptly (TS-09 cleanup).
  "${TIMER[@]}" "$per" "$OSSL" "${args[@]}" </dev/null >"$TMPD/out.$i" 2>&1 &
  wait "$!"; rc=$?
  out="$(cat "$TMPD/out.$i")"
  classify "$o" "$out" "$rc"
}

handshake 0
handshake 1
handshake 2
if [ "$ALSO_P384" -eq 1 ]; then
  if group_supported SecP384r1MLKEM1024; then
    handshake 3
  else
    OUT[P]="unsupported_local"; WHY[P]="local OpenSSL cannot offer SecP384r1MLKEM1024"
  fi
fi

# Step 1 of the exit procedure (DEV-02): a primary offer the local OpenSSL could not make
# is a local error (exit 2), also when it is found during a handshake rather than in
# preflight. No completed document is emitted.
for i in 0 1 2; do
  if [ "${OUT[$i]}" = "unsupported_local" ]; then
    emit_error "local OpenSSL could not make the ${OFFERS[$i]} offer"
  fi
done

# ---------------------------------------------------------------- evaluation (SPEC 7.2)
auth_ok() { [ "${OUT[$1]}" = "authenticated" ]; }
why() { [ -z "${WHY[$1]}" ] || printf ' (%s)' "${WHY[$1]}"; }
REACHED="no"
for i in 0 1 2; do
  case "${OUT[$i]}" in
    authenticated|negotiation_refused|trust_failure|identity_failure|protocol_below_minimum) REACHED="yes" ;;
    indeterminate) [ "${PEER[$i]}" = "yes" ] && REACHED="yes" ;;
  esac
done
REASONS=()
auth_ok $H || REASONS+=("hybrid: hybrid-only offer ${OUT[$H]}$(why $H)")
if [ "$POLICY" = "transitional" ]; then
  auth_ok $C || REASONS+=("classical: classical-only offer ${OUT[$C]}$(why $C)")
  case "${OUT[$D]}" in
    trust_failure|identity_failure|protocol_below_minimum) REASONS+=("default: default offer ${OUT[$D]}$(why $D)") ;;
  esac
else
  [ "${OUT[$C]}" = "negotiation_refused" ] || \
    REASONS+=("classical: strict needs an explicit refusal of the classical-only offer; got ${OUT[$C]}")
  if ! { auth_ok $D && case "${GRP[$D]}" in X25519MLKEM768|SecP256r1MLKEM768|SecP384r1MLKEM1024) true ;; *) false ;; esac; }; then
    REASONS+=("default: strict needs the default offer authenticated with a hybrid group; got ${OUT[$D]} ${GRP[$D]}")
  fi
fi
if [ "$REACHED" = "no" ]; then EXIT=3; SAT=false
elif [ ${#REASONS[@]} -eq 0 ]; then EXIT=0; SAT=true
else EXIT=1; SAT=false
fi

# ---------------------------------------------------------------- report
if [ "$FORMAT" = "json" ]; then
  printf '{\n  "schema_version": "1.0",\n  "run": {"run_id": %s, "tool_version": %s, "time": %s},\n' \
    "$(json_str "$RUN_ID")" "$(json_str "$VERSION")" "$(json_str "$RUN_TIME")"
  printf '  "status": "completed",\n  "target": {"host": %s, "port": %s' "$(json_str "$HOST")" "$PORT"
  [ "$REFID" = "$HOST" ] || printf ', "servername": %s' "$(json_str "$REFID")"
  printf '},\n  "openssl_version": %s,\n' "$(json_str "$OSSL_VERSION")"
  print_trust_json
  printf '  "policy": %s,\n' "$(json_str "$POLICY")"
  print_offers_json
  printf '  "aggregate": {"satisfied": %s, "exit_code": %s, "primary_reached": %s, "reasons": [' "$SAT" "$EXIT" "$(json_str "$REACHED")"
  sep=""
  for r in ${REASONS[@]+"${REASONS[@]}"}; do printf '%s%s' "$sep" "$(json_str "$r")"; sep=", "; done
  printf ']}\n}\n'
else
  trust_text="system trust"; [ "$TRUST_KIND" = "system" ] || trust_text="CA file only ($TRUST_DIGEST)"
  printf 'Target: %s (identity %s)   %s (%s)   Trust: %s   Policy: %s\n\n' "$CONNECT" "$REFID" "$OSSL_VERSION" "$OSSL_SOURCE" "$trust_text" "$POLICY"
  for i in 0 1 2 3; do
    detail="${VER[$i]:+${VER[$i]} }${GRP[$i]}"
    printf '%-15s %s%s%s\n' "${OFFERS[$i]}:" "${OUT[$i]}" "${detail:+ $detail}" "${WHY[$i]:+ ($(clean_line "${WHY[$i]}"))}"
  done
  echo
  case "$EXIT" in
    0) echo "RESULT: PASS ($POLICY) - policy satisfied for the offers tested, with verified chain and identity." ;;
    3) echo "RESULT: NOT REACHED - no primary offer produced a server response. This does not prove the server is down." ;;
    *) echo "RESULT: FAIL ($POLICY) - the server was reached but the policy is not satisfied:" ;;
  esac
  for r in ${REASONS[@]+"${REASONS[@]}"}; do printf '  - %s\n' "$(clean_line "$r")"; done
  [ "$EXIT" -ne 0 ] || [ "$POLICY" = strict ] || echo "Note: this attests only to the offers tested, not to universal downgrade resistance."
fi
exit "$EXIT"
