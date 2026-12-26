#!/bin/bash
set -euo pipefail
test "${HIVE_RENDERER_GRANTED:-0}" = 1 || { echo 'explicit exclusive renderer grant missing';exit 3; }
ROOT="$(cd "$(dirname "$0")/.."&&pwd)";R="$ROOT/hive-r29";R="$R/rebase-v68";Q="$R/qa-r29-v68";MODE="${1:?return/retain}";OUT="${2:?new output directory}";PROOF="$R/stage-r29-v68.proof.json";test ! -e "$OUT";mkdir -p "$OUT";test "$(sha256sum "$Q/hive-build-manifest.json"|cut -d' ' -f1)" = "$(python -c 'import json,sys;print(json.load(open(sys.argv[1]))["manifest"])' "$PROOF")"
PORT="${HIVE_R29_PORT:-18896}";python -m http.server "$PORT" --bind 127.0.0.1 --directory "$Q" >"$OUT/server.log" 2>&1&S=$!;trap 'kill "$S" 2>/dev/null||true' EXIT
export HIVE_MODE="$MODE" HIVE_SOLO_URL="http://127.0.0.1:$PORT/" HIVE_ARRIVAL_ARTIFACTS="$OUT" CHROMIUM_PATH="$ROOT/hive-resume/browser/runtime/chromium" HIVE_HALL_BSP="$Q/xash/shift/hive_shift_vii_art.bsp" HIVE_RUNTIME_FILE="$Q/xash/runtime/hive.js" HIVE_TRANSPORT_PROFILE="$Q/xash/transport/material-packs.json" HIVE_STAGE="$Q" R29_STAGE_PROOF="$PROOF" R29_IMPORT="$R/../genuine-witness-ration-import.json" HIVE_SLOW_SOFTWARE=1
timeout 900 node "$R/work/mmo/xash/check_r29_actual.mjs" 2>&1|tee "$OUT/run.log"
