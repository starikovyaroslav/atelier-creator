#!/bin/bash
set -euo pipefail
test "${HIVE_RENDERER_GRANTED:-0}" = 1 || { echo 'explicit exclusive renderer grant missing';exit 3; }
ROOT="$(cd "$(dirname "$0")/.."&&pwd)";R="$ROOT/hive-r24-ivo";Q="$R/qa-r24-v64";OUT="${1:?new output directory}";PROOF="$R/stage-r24-v64.proof.json";test ! -e "$OUT";mkdir -p "$OUT";test "$(sha256sum "$Q/hive-build-manifest.json"|cut -d' ' -f1)" = "$(python -c 'import json,sys;print(json.load(open(sys.argv[1]))["manifest"])' "$PROOF")"
PORT="${HIVE_R24_PORT:-18895}";python -m http.server "$PORT" --bind 127.0.0.1 --directory "$Q" >"$OUT/server.log" 2>&1&S=$!;trap 'kill "$S" 2>/dev/null||true' EXIT
SEED="$ROOT/hive-r23/actual-share-v2/actual-six-event-import.json";SEEDPROOF="$ROOT/hive-r23/actual-share-v2/actual-six-event-import.proof.json"
export HIVE_MODE=share HIVE_SOLO_URL="http://127.0.0.1:$PORT/" HIVE_ARRIVAL_ARTIFACTS="$OUT" CHROMIUM_PATH="$ROOT/hive-resume/browser/runtime/chromium" HIVE_HALL_BSP="$Q/xash/shift/hive_shift_vii_art.bsp" HIVE_RUNTIME_FILE="$Q/xash/runtime/hive.js" HIVE_TRANSPORT_PROFILE="$Q/xash/transport/material-packs.json" HIVE_STAGE="$Q" R23_STAGE_PROOF="$PROOF" R23_IMPORT="$SEED" R23_IMPORT_PROOF="$SEEDPROOF" HIVE_SLOW_SOFTWARE=1
timeout 850 node "$R/check_r24_actual.mjs" 2>&1|tee "$OUT/run.log"
