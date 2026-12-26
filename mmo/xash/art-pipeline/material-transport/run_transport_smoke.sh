#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)";P="$ROOT/hive-transport-v59";Q="$P/qa-transport";OUT="$P/actual-transport"
test "$(sha256sum "$Q/hive-build-manifest.json"|cut -d' ' -f1)" = 057ba57ccd2c30d06b68a57139d4e777ee005f68daa7e0fa9a1bf50f00cf49de
mkdir -p "$OUT";python -m http.server 18889 --bind 127.0.0.1 --directory "$Q" >"$OUT/server.log" 2>&1 & S=$!;trap 'kill "$S" 2>/dev/null||true' EXIT
export HIVE_URL=http://127.0.0.1:18889/ HIVE_OUT="$OUT" HIVE_STAGE="$Q" CHROMIUM_PATH="$ROOT/hive-resume/browser/runtime/chromium"
timeout 1500 node "$P/check_transport_smoke.mjs" 2>&1 | tee "$OUT/run.log"
