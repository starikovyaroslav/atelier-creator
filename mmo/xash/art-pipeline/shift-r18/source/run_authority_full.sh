#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)";P="$ROOT/hive-r18";Q="$P/qa-r18";OUT="$P/actual-r18-full"
test "$(sha256sum "$Q/hive-build-manifest.json"|cut -d' ' -f1)" = 48633a4f57b8eabd38a0a55aa3519d9e22524792c03b25bf10582366aace57fa
mkdir -p "$OUT";python -m http.server 18889 --bind 127.0.0.1 --directory "$Q" >"$OUT/server.log" 2>&1 & S=$!;trap 'kill "$S" 2>/dev/null||true' EXIT
export HIVE_SOLO_URL=http://127.0.0.1:18889/ HIVE_ARRIVAL_ARTIFACTS="$OUT" CHROMIUM_PATH="$ROOT/hive-resume/browser/runtime/chromium" HIVE_HALL_BSP="$Q/xash/shift/hive_shift_vii_art.bsp" HIVE_SLOW_SOFTWARE=1 R18_STAGE_PROOF="$P/stage-r18.proof.json" HIVE_CAPTURE_CAST_BEFORE_DIALOGUE=1
timeout 1000 node "$P/work/source/mmo/xash/check_shift_r18_full.mjs" 2>&1 | tee "$OUT/run.log"
