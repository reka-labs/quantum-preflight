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
ALSO_P384=0
POLICY="transitional"
CA_FILE=""
FORMAT="text"
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage ;;
    --servername)
      if [ $# -lt 2 ] || [ -z "$2" ] || [ "${2#-}" != "$2" ]; then die_usage "--servername needs a value"; fi
      SNI="$2"; shift 2 ;;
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
  HOST="${BASH_REMATCH[1]}"; PORT="${BASH_REMATCH[3]:-443}"; CONNECT="[$HOST]:$PORT"; HOST_IS_IP=1
elif [[ "$TARGET" =~ ^([A-Za-z0-9._-]+)(:([0-9]+))?$ ]]; then
  HOST="${BASH_REMATCH[1]}"; PORT="${BASH_REMATCH[3]:-443}"; CONNECT="$HOST:$PORT"; HOST_IS_IP=0
  [[ "$HOST" =~ ^[0-9.]+$ ]] && HOST_IS_IP=1
else
  die_usage "expected HOST[:PORT]"
fi
if ! [[ "$PORT" =~ ^[0-9]{1,5}$ ]] || [ "$PORT" -lt 1 ] || [ "$PORT" -gt 65535 ]; then die_usage "port must be 1 to 65535"; fi
[ -n "$SNI" ] || SNI="$HOST"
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
bounded() { local s="$1"; shift; "${TIMER[@]}" "$s" "$@"; }

remaining() { echo $((DEADLINE - (SECONDS - START))); }

ossl_ok() {  # OpenSSL 3.5 or later (not LibreSSL)
  local v
  v="$(bounded 15 "$1" version 2>/dev/null | head -n1)" || return 1
  [[ "$v" =~ ^OpenSSL\ ([0-9]+)\.([0-9]+) ]] || return 1
  local major="${BASH_REMATCH[1]}" minor="${BASH_REMATCH[2]}"
  [ "$major" -gt 3 ] || { [ "$major" -eq 3 ] && [ "$minor" -ge 5 ]; } || return 1
  OSSL_VERSION="$(printf '%s' "$v" | cut -d' ' -f1-2)"
}
if [ -n "${OPENSSL:-}" ]; then
  # An explicit choice is honoured exactly: never silently replaced by another binary.
  ossl_ok "$OPENSSL" && OSSL="$OPENSSL"
  [ -n "$OSSL" ] || emit_error "the OpenSSL named by OPENSSL is not OpenSSL 3.5 or later"
  OSSL_SOURCE="OPENSSL environment variable"
else
  for c in openssl /opt/homebrew/opt/openssl@3/bin/openssl /usr/local/opt/openssl@3/bin/openssl \
           /opt/homebrew/bin/openssl /usr/local/bin/openssl /usr/bin/openssl; do
    command -v "$c" >/dev/null 2>&1 || continue
    if ossl_ok "$c"; then OSSL="$c"; break; fi
  done
  [ -n "$OSSL" ] || emit_error "OpenSSL 3.5 or later not found (set OPENSSL=/path/to/openssl)"
  OSSL_SOURCE="discovered on this system"
fi

KEMS="$(bounded 15 "$OSSL" list -kem-algorithms 2>/dev/null || true)"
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

if [ -n "$CA_FILE" ]; then
  TRUST_KIND="ca_file"
  [ -e "$CA_FILE" ] || emit_error "CA file not found"
  if [ -p "$CA_FILE" ] || [ -S "$CA_FILE" ] || [ -b "$CA_FILE" ] || [ -c "$CA_FILE" ]; then
    emit_error "CA file is not a regular file"
  fi
  [ -f "$CA_FILE" ] || emit_error "CA file is not a regular file"
  [ -r "$CA_FILE" ] || emit_error "CA file cannot be read"
  [ -s "$CA_FILE" ] || emit_error "CA file is empty"
  head -c $((CA_MAX_BYTES + 1)) -- "$CA_FILE" > "$TMPD/ca.pem" 2>/dev/null || emit_error "CA file cannot be read"
  [ "$(wc -c < "$TMPD/ca.pem")" -le "$CA_MAX_BYTES" ] || emit_error "CA file exceeds 1 MiB"
  if ! grep -q -- '-----BEGIN CERTIFICATE-----' "$TMPD/ca.pem" || \
     ! bounded 15 "$OSSL" x509 -in "$TMPD/ca.pem" -noout 2>/dev/null; then
    emit_error "CA file contains no valid certificate"
  fi
  TRUST_DIGEST="sha256:$(bounded 15 "$OSSL" dgst -sha256 -r "$TMPD/ca.pem" | cut -d' ' -f1)"
  [[ "$TRUST_DIGEST" =~ ^sha256:[0-9a-f]{64}$ ]] || emit_error "cannot compute the CA file digest"
fi

# ---------------------------------------------------------------- handshakes
canon_group() {  # canonical group name from s_client text
  case "$1" in
    *prime256v1*|*secp256r1*|*P-256*) echo "P-256" ;;
    *secp384r1*|*P-384*) echo "P-384" ;;
    *secp521r1*|*P-521*) echo "P-521" ;;
    *) printf '%s' "$1" | sed -E 's/^(ECDH|DH), *//; s/,.*$//; s/ +$//' ;;
  esac
}

in_allowlist() {  # offer-index group version
  case "$1" in
    0) [ -n "$2" ] ;;
    1) [ "$2" = "X25519MLKEM768" ] && [ "$3" = "TLSv1.3" ] ;;
    2) { [ "$2" = "X25519" ] || [ "$2" = "P-256" ]; } ;;
    3) [ "$2" = "SecP384r1MLKEM1024" ] && [ "$3" = "TLSv1.3" ] ;;
  esac
}

classify() {  # offer index, s_client output, exit status
  local o="$1" out="$2" rc="$3" nproto ngroup proto group gl verify alert
  nproto="$(printf '%s\n' "$out" | grep -c '^Protocol version:' || true)"
  proto="$(printf '%s\n' "$out" | sed -n 's/^Protocol version: *//p' | sort -u)"
  gl="$(printf '%s\n' "$out" | sed -n 's/^Negotiated TLS1.3 group: *//p')"
  [ -n "$gl" ] || gl="$(printf '%s\n' "$out" | sed -En 's/^(Server|Peer) Temp Key: *(.*)$/\2/p')"
  ngroup="$(printf '%s\n' "$gl" | sed '/^$/d' | sort -u | wc -l | tr -d ' ')"
  group=""; [ -z "$gl" ] || group="$(canon_group "$(printf '%s\n' "$gl" | head -n1)")"
  verify="$(printf '%s\n' "$out" | sed -n 's/^Verification\( error\)\{0,1\}: *//p' | head -n1)"
  alert="$(printf '%s\n' "$out" | grep -Eio '(ssl/tls|sslv3|tlsv1[0-9.]*) alert [a-z ]+' | head -n1)"
  if [ "$rc" -eq 124 ] || [ "$rc" -eq 137 ] || [ "$rc" -eq 142 ]; then
    if printf '%s' "$out" | grep -Eq 'CONNECTION ESTABLISHED|Protocol version|Verification|alert'; then
      OUT[o]="indeterminate"; PEER[o]="unknown"; WHY[o]="timed out after a partial response"
    else
      OUT[o]="transport_failure"; PEER[o]="no"; WHY[o]="timed out before any TLS response"
    fi
    return
  fi
  if printf '%s' "$out" | grep -Eqi 'SSL_CONF_cmd|Failed to set groups|unknown group'; then
    OUT[o]="unsupported_local"; PEER[o]="no"; WHY[o]="local OpenSSL rejected the group list"; return
  fi
  if [ "$nproto" -gt 1 ] && [ "$(printf '%s\n' "$proto" | wc -l | tr -d ' ')" -gt 1 ] || [ "${ngroup:-0}" -gt 1 ]; then
    OUT[o]="indeterminate"; PEER[o]="yes"; WHY[o]="conflicting handshake output"; return
  fi
  if [ -n "$proto" ]; then
    PEER[o]="yes"; VER[o]="$proto"; GRP[o]="$group"
    case "$proto" in
      SSLv3|TLSv1|TLSv1.1) OUT[o]="protocol_below_minimum"; WHY[o]="completed at $proto"; return ;;
    esac
    if { [ "$o" -eq 1 ] || [ "$o" -eq 3 ]; } && [ "$proto" != "TLSv1.3" ]; then
      OUT[o]="protocol_below_minimum"; WHY[o]="hybrid offer completed at $proto"; return
    fi
    case "$verify" in
      OK) CHAIN[o]=true; IDENT[o]=true ;;
      *"hostname mismatch"*|*"IP address mismatch"*|*"email address mismatch"*)
        CHAIN[o]=true; IDENT[o]=false; OUT[o]="identity_failure"
        WHY[o]="$(clean_line "certificate does not match the reference identity: $verify")"; return ;;
      "") OUT[o]="indeterminate"; WHY[o]="verification result not reported"; return ;;
      *) CHAIN[o]=false; IDENT[o]=""; OUT[o]="trust_failure"; WHY[o]="$(clean_line "chain not verified: $verify")"; return ;;
    esac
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
    OUT[o]="negotiation_refused"; PEER[o]="yes"; WHY[o]="$(clean_line "peer $alert in response to this offer")"; return
  fi
  if printf '%s' "$out" | grep -Eqi 'connection refused|no route to host|network is unreachable|name or service not known|nodename nor servname|getaddrinfo|could not resolve|connect:errno'; then
    OUT[o]="transport_failure"; PEER[o]="no"; WHY[o]="no connection to the target"; return
  fi
  OUT[o]="indeterminate"; PEER[o]="unknown"; WHY[o]="no parseable handshake result"
}

handshake() {  # offer index
  local i="$1" o="$1" groups="${GROUPS_FOR[$1]}" left per out rc
  local -a args=(s_client -connect "$CONNECT" -brief)
  if [ "$HOST_IS_IP" -eq 1 ]; then args+=(-verify_ip "$HOST"); else args+=(-servername "$SNI" -verify_hostname "$SNI"); fi
  if [ "$TRUST_KIND" = "ca_file" ]; then args+=(-CAfile "$TMPD/ca.pem" -no-CApath -no-CAstore); fi
  [ -z "$groups" ] || args+=(-groups "$groups")
  left="$(remaining)"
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
  [ "$SNI" = "$HOST" ] || printf ', "servername": %s' "$(json_str "$SNI")"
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
  printf 'Target: %s (identity %s)   %s (%s)   Trust: %s   Policy: %s\n\n' "$CONNECT" "$SNI" "$OSSL_VERSION" "$OSSL_SOURCE" "$trust_text" "$POLICY"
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
