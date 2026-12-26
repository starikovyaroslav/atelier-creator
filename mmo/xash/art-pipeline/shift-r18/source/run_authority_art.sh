#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)";P="$ROOT/hive-r18";V58="$ROOT/hive-r17/hive-shift-v58-r17-queue-resident-checked-dist";Q="$P/qa-r18"
test "$(sha256sum "$V58/hive-build-manifest.json"|cut -d' ' -f1)" = 59c3c71e3ead6929f0b510e462306332dcf8e3f65c07a2a197bd5a30093fc62e
test "$(sha256sum "$Q/hive-build-manifest.json"|cut -d' ' -f1)" = 7f18db0d4432be81bd35d72c14eb10f0535007c1c11b41b79cb73ad04371ea8b
export HIVE_RELATIVE_DIAGNOSTIC=1 CHROMIUM_PATH="$ROOT/hive-resume/browser/runtime/chromium" HIVE_STAGE_PROOF="$P/stage-r18.proof.json"
for v in baseline candidate; do
  if [ "$v" = baseline ]; then ST="$V58";export HIVE_CANDIDATE=0;else ST="$Q";export HIVE_CANDIDATE=1;fi
  OUT="$P/actual-r18-$v";mkdir -p "$OUT";python -m http.server 18889 --bind 127.0.0.1 --directory "$ST" >"$OUT/server.log" 2>&1 & S=$!;trap 'kill "$S" 2>/dev/null||true' EXIT
  HIVE_URL=http://127.0.0.1:18889/ HIVE_OUT="$OUT" timeout 600 node "$P/check_authority_art.mjs" 2>&1 | tee "$OUT/run.log"
  kill "$S" 2>/dev/null||true;wait "$S" 2>/dev/null||true;trap - EXIT
done
