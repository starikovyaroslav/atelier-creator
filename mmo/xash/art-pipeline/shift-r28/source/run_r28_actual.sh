#!/usr/bin/env bash
set -euo pipefail
test "${HIVE_RENDERER_GRANTED:-0}" = 1 || { echo 'Exclusive renderer grant required'; exit 3; }
R="$(cd "$(dirname "$0")/.."&&pwd)"; P="$R/hive-r28-weigh";MODE="${1:?art-base/art-candidate/full}";Q="${2:?exact stage}";OUT="${3:?fresh output}";EXPECTED="${4:?exact manifest SHA}"
test ! -e "$OUT";test "$(sha256sum "$Q/hive-build-manifest.json"|cut -d' ' -f1)" = "$EXPECTED";mkdir -p "$OUT"
PORT="${HIVE_R28_PORT:-18919}";python -m http.server "$PORT" --bind 127.0.0.1 --directory "$Q" >"$OUT/server.log" 2>&1 & S=$!;trap 'kill "$S" 2>/dev/null||true' EXIT
export HIVE_MODE="$MODE" HIVE_SOLO_URL="http://127.0.0.1:$PORT/" HIVE_ARRIVAL_ARTIFACTS="$OUT" CHROMIUM_PATH="$R/hive-resume/browser/runtime/chromium" HIVE_DIST_MANIFEST="$Q/hive-build-manifest.json" HIVE_TRANSPORT_PROFILE="$Q/xash/transport/material-packs.json" HIVE_SLOW_SOFTWARE=1 R28_IMPORT="$R/hive-resume/import-actual-legal-decision-r2.json" R28_PROVENANCE="$R/hive-resume/import-actual-legal-decision-r2.provenance.json"
timeout 700 node "$P/check_r28_actual.mjs" 2>&1|tee "$OUT/run.log"
