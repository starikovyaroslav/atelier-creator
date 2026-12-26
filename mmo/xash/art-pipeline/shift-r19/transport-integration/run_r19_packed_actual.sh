#!/usr/bin/env bash
set -euo pipefail
test "${HIVE_RENDERER_GRANTED:-0}" = 1 || { echo "Explicit exclusive renderer grant missing"; exit 3; }
ROOT="$(cd "$(dirname "$0")/../.." && pwd)";P="$ROOT/hive-r19-archive-v6"
MODE="${1:?full/art-base/art-candidate}";Q="${2:?exact packed stage}";OUT="${3:?fresh output}";PROOF="${4:?packed candidate proof or accepted-parent proof path}"
HARN="${HIVE_R19_HARNESS:?exact packed source harness path}"
test ! -e "$OUT";mkdir -p "$OUT"
if test "$MODE" = art-base; then
 test -n "${HIVE_EXPECTED_PARENT_MANIFEST:-}" || exit 3
 EXPECTED="$HIVE_EXPECTED_PARENT_MANIFEST"
else
 EXPECTED="$(python -c 'import json,sys;print(json.load(open(sys.argv[1]))["manifest"])' "$PROOF")"
fi
test "$(sha256sum "$Q/hive-build-manifest.json"|cut -d' ' -f1)" = "$EXPECTED"
PORT="${HIVE_R19_PORT:-18889}";python -m http.server "$PORT" --bind 127.0.0.1 --directory "$Q" >"$OUT/server.log" 2>&1 & S=$!;trap 'kill "$S" 2>/dev/null||true' EXIT
export HIVE_MODE="$MODE" HIVE_SOLO_URL="http://127.0.0.1:$PORT/" HIVE_ARRIVAL_ARTIFACTS="$OUT" CHROMIUM_PATH="$ROOT/hive-resume/browser/runtime/chromium" HIVE_HALL_BSP="$Q/xash/shift/hive_shift_vii_art.bsp" HIVE_RUNTIME_FILE="$Q/xash/runtime/hive.js" HIVE_TRANSPORT_PROFILE="$Q/xash/transport/material-packs.json" HIVE_SLOW_SOFTWARE=1 R19_STAGE_PROOF="$PROOF"
timeout 1000 node "$HARN" 2>&1|tee "$OUT/run.log"
