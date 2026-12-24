#!/usr/bin/env bash
# Build only the upstream GPL PrimeXT compiler (no client/game/SDK).
# Prerequisites: source checkouts next to each other, cmake>=3.19 and GCC.
# The outputs are tools, not part of the web game or distributed binaries.
set -euo pipefail
root="${1:?workspace containing hive-primext, hive-cgltf, hive-miniz}"
here="$(cd "$(dirname "$0")" && pwd)"
cd "$root"
test "$(git -C hive-primext rev-parse HEAD)" = a17cb63cd8e7d77af941fe4650f9a1c10e9f5c45
test "$(git -C hive-cgltf rev-parse HEAD)" = 360db1a95480fe102ae9c69b27c5d101167ff5ba
test "$(git -C hive-miniz rev-parse HEAD)" = 293d4db1b7d0ffee9756d035b9ac6f7431ef8492
cp -n hive-primext/CMakeLists.txt hive-primext/CMakeLists.upstream.txt
cp "$here/PrimeXT-compiler-only.cmake" hive-primext/CMakeLists.txt
cmake -S hive-primext -B hive-primext-build -DCMAKE_BUILD_TYPE=Release
cmake --build hive-primext-build --target pxstudiomdl -j4
