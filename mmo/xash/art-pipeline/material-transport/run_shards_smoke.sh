#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)";P="$ROOT/hive-transport-shards";Q="$P/qa-shards";OUT="$P/actual-shards"
test "$(sha256sum "$Q/hive-build-manifest.json"|cut -d' ' -f1)" = c0d3c9d28505b268ac16bedc9551d1848ac611f8f40755c715b671575a515b81
mkdir -p "$OUT";python -m http.server 18889 --bind 127.0.0.1 --directory "$Q" >"$OUT/server.log" 2>&1 & S=$!;trap 'kill "$S" 2>/dev/null||true' EXIT
export HIVE_URL=http://127.0.0.1:18889/ HIVE_OUT="$OUT" HIVE_STAGE="$Q" CHROMIUM_PATH="$ROOT/hive-resume/browser/runtime/chromium"
timeout 1500 node "$P/check_shards_smoke.mjs" 2>&1 | tee "$OUT/run.log"
