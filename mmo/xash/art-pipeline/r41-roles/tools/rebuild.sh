#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
R="$PWD"; D="${R41_BASE_DIST:?exact V79 donor stage required}"; K="${R41_DONOR_KIT:?exact existing R37B2 donor kit source directory required}"
test "$(sha256sum "$D/hive-build-manifest.json"|cut -d' ' -f1)" = b13042d48e37f199867eade1d8f030a45b9913eca3897d90ac65f302d5e71c8e
mkdir -p work native source proof
for pair in 'sigma tithe-worker'; do set -- $pair; blender -b "$K/$2.blend" -noaudio -P tools/dump_bind.py -- "$R" "$1"; done
python tools/map_native.py; python tools/map_normals.py; python tools/atlas_art.py
for pair in 'sigma tithe-worker'; do set -- $pair; blender -b "$K/$2.blend" -noaudio -P tools/sculpt_blender.py -- "$R" "$1"; done
python tools/export_native.py
sha256sum native/manifest.json native/*.mdl
