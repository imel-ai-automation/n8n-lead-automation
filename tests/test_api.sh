#!/usr/bin/env bash
set -euo pipefail

if [[ ${1:-} == --local ]]; then
  cd "$(dirname "${BASH_SOURCE[0]}")/.."
  exec python3 -m unittest discover -s tests -v
fi

: "${N8N_WEBHOOK_URL:?Set the production n8n webhook URL.}"
: "${N8N_API_KEY:?Set the webhook API key.}"

body_file=$(mktemp)
trap 'rm -f "$body_file"' EXIT
email="demo-$(date -u +%Y%m%d%H%M%S)-$$@example.com"
valid=$(printf '{"nom":"Sofia Demo","email":"%s","entreprise":"Demo Studio","budget":4500,"besoin":"Qualify incoming leads"}' "$email")

check() {
  local expected=$1 label=$2 payload=$3 actual
  shift 3
  actual=$(curl --silent --show-error --max-time 30 --output "$body_file" \
    --write-out '%{http_code}' --header 'Content-Type: application/json' \
    --data "$payload" "$@" "$N8N_WEBHOOK_URL")
  if [[ $actual != "$expected" ]]; then
    printf 'FAIL %s — expected HTTP %s, got %s\n' "$label" "$expected" "$actual" >&2
    return 1
  fi
  printf 'OK %s — HTTP %s\n' "$label" "$actual"
}

check 403 'Missing API key' "$valid"
check 403 'Incorrect API key' "$valid" -H "X-API-Key: ${N8N_API_KEY}-invalid"
check 400 'Invalid lead data' '{}' -H "X-API-Key: $N8N_API_KEY"
check 201 'New lead' "$valid" -H "X-API-Key: $N8N_API_KEY"
check 409 'Duplicate lead' "$valid" -H "X-API-Key: $N8N_API_KEY"
