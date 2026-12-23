#!/usr/bin/env bash
# Run inside approved Emscripten SDK environment (4.0.23). External source
# stays in its own checkout. No engine binaries are committed or republished.
set -euo pipefail
source_dir="$(realpath "$1")"
output="$(realpath -m "$2")"
here="$(cd "$(dirname "$0")" && pwd)"
pin=592e3e60d0b6ade50b2b71beb1aa93b2eddb00f4
test "$(git -C "$source_dir" rev-parse HEAD)" = "$pin"
if git -C "$source_dir" apply --reverse --check "$here/hive-world-normals.patch" >/dev/null 2>&1; then
  echo 'Hive normals patch already present'
else
  git -C "$source_dir" apply --check "$here/hive-world-normals.patch"
  git -C "$source_dir" apply "$here/hive-world-normals.patch"
fi
cd "$source_dir"
EMCC_CFLAGS='-s USE_SDL=2' emconfigure ./waf configure --emscripten
emmake ./waf build --targets ref_webgl2 -j4
mkdir -p "$(dirname "$output")"
cp build/ref/gl/libref_webgl2.wasm "$output"
sha256sum "$output"
