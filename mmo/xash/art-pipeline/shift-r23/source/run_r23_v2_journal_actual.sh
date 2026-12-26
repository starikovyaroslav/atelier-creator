#!/bin/bash
set -euo pipefail
test "${HIVE_RENDERER_GRANTED:-0}" = 1 || exit 3
ROOT="$(cd "$(dirname "$0")/.."&&pwd)";R="$ROOT/hive-r23";Q="$R/qa-r23-v63-v2";MODE="${1:?share/keep}";OUT="${2:?output}";PROOF="$R/stage-r23-v63-v2.proof.json";test ! -e "$OUT";mkdir -p "$OUT";test "$(sha256sum "$Q/hive-build-manifest.json"|cut -d' ' -f1)" = "$(python -c 'import json,sys;print(json.load(open(sys.argv[1]))["manifest"])' "$PROOF")"
PORT="${HIVE_R23_PORT:-18894}";python -m http.server "$PORT" --bind 127.0.0.1 --directory "$Q" >"$OUT/server.log" 2>&1&S=$!;trap 'kill "$S" 2>/dev/null||true' EXIT
export HIVE_MODE="$MODE" HIVE_SOLO_URL="http://127.0.0.1:$PORT/" HIVE_ARRIVAL_ARTIFACTS="$OUT" CHROMIUM_PATH="$ROOT/hive-resume/browser/runtime/chromium" HIVE_HALL_BSP="$Q/xash/shift/hive_shift_vii_art.bsp" HIVE_RUNTIME_FILE="$Q/xash/runtime/hive.js" HIVE_TRANSPORT_PROFILE="$Q/xash/transport/material-packs.json" HIVE_STAGE="$Q" R23_STAGE_PROOF="$PROOF" R23_IMPORT="$R/v2-$MODE-genuine-choice-import.json" R23_IMPORT_PROOF="$R/v2-$MODE-genuine-choice-import.proof.json" HIVE_SLOW_SOFTWARE=1
timeout 500 node "$R/work-v2/source/mmo/xash/check_r23_v2_journal_actual.mjs" 2>&1|tee "$OUT/run.log"
