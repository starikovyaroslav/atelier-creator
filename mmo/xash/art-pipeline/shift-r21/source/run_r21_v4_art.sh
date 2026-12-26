#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)";OUT="$ROOT/hive-r21/v4/actual-v61-r21-v4";mkdir -p "$OUT"
python -m http.server 18893 --bind 127.0.0.1 --directory "$ROOT/hive-r21/v4/qa-r21-v61" >"$OUT/server.log" 2>&1 & p=$!;trap 'kill "$p" 2>/dev/null||true' EXIT
export HIVE_WORK="$ROOT" HIVE_OUT="$OUT" CHROMIUM_PATH="$ROOT/hive-resume/browser/runtime/chromium"
timeout 600 node "$ROOT/hive-r21/v4/check_r21_v4_art.mjs" 2>&1 | tee "$OUT/run.log"
