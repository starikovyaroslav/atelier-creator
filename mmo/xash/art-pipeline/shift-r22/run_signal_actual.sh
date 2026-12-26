#!/bin/bash
set -euo pipefail
test "${HIVE_RENDERER_GRANTED:-0}" = 1 || { echo 'explicit exclusive renderer grant missing';exit 3; }
ROOT="$(cd "$(dirname "$0")/.."&&pwd)";R="$ROOT/hive-r22-signal";MODE="${1:?art-base/art-candidate/full}";Q="${2:?stage}";OUT="${3:?out}";PROOF="${4:?proof}";test ! -e "$OUT";mkdir -p "$OUT";expected=$(python -c 'import json,sys;print(json.load(open(sys.argv[1]))["manifest"])' "$PROOF");test "$(sha256sum "$Q/hive-build-manifest.json"|cut -d' ' -f1)" = "$expected"
PORT="${HIVE_R22_PORT:-18889}";python -m http.server "$PORT" --bind 127.0.0.1 --directory "$Q" >"$OUT/server.log" 2>&1&S=$!;trap 'kill "$S" 2>/dev/null||true' EXIT
export HIVE_MODE="$MODE" HIVE_SOLO_URL="http://127.0.0.1:$PORT/" HIVE_ARRIVAL_ARTIFACTS="$OUT" CHROMIUM_PATH="$ROOT/hive-resume/browser/runtime/chromium" HIVE_HALL_BSP="$Q/xash/shift/hive_shift_vii_art.bsp" HIVE_RUNTIME_FILE="$Q/xash/runtime/hive.js" HIVE_TRANSPORT_PROFILE="$Q/xash/transport/material-packs.json" HIVE_STAGE="$Q" R22_STAGE_PROOF="$PROOF" HIVE_SLOW_SOFTWARE=1
timeout 1000 node "$R/work/source/mmo/xash/check_signal_actual.mjs" 2>&1|tee "$OUT/run.log"
