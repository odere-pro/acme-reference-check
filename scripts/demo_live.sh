#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo"
out="${DEMO_OUT:-$repo/site/demo}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export AUDIT_HMAC_KEY="${AUDIT_HMAC_KEY:-demo-key-not-a-secret}"
export AUDIT_HMAC_KEY_ID="${AUDIT_HMAC_KEY_ID:-k-demo}"
mkdir -p "$out"

check() {
  echo "\$ uv run refgap check data/synthetic/$1 ${2/$work/<tmp>}"
  uv run refgap check "data/synthetic/$1" --audit "$work/audit.jsonl" $2
}

uv run refgap check data/synthetic/bundle-01.json --audit "$work/audit.jsonl" > /dev/null
echo "demo-live: model warm"

{ check bundle-08.json ""; check bundle-06.json ""; } > "$out/step-1.txt"
check bundle-17.json "" > "$out/step-2.txt"
check bundle-19.json "" > "$out/step-3.txt"
sed 's/11434/9/' models.yaml > "$work/models-off.yaml"
check bundle-08.json "--models $work/models-off.yaml" > "$out/step-4.txt"
{ echo "\$ make demo-check"; make --no-print-directory demo-check; grep -h '^- pass^5\|^- Date' eval/RESULTS.md; } > "$out/step-5.txt"

grep -q '"degraded": true' "$out/step-4.txt"
echo "demo-live: 5 of 5 steps saved in $out"
