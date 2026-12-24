# Ready-asset pipeline probes (not release)
Install Blender 4.3+ (already available in QA). Fetch the pinned historical
CC0 GLTF mirror, verify exact file SHA256 in ATELIER_R3_ASSET_PIPELINE.md,
then run Blender native importer:
`blender -b -t 2 --python mmo/xash/art-pipeline/inspect_ual_blender.py -- /path/AnimationLibrary_Godot_Standard.gltf /tmp/ual-report.json`
No game data, no proprietary models, no original assets bundled by this
script. Actual retargeted playback and weighted Studio format are separate
gates. User asked to use existing rig/animations; do not reimplement
locomotion curves.

## Native compiler (third-party executable; local build only)
Clone the pinned PrimeXT/cgltf/miniz checkouts as named in
build_pxstudiomdl.sh and install CMake/GCC. The wrapper builds the
existing pxstudiomdl target, including its native glTF importer and
weighted Studio support. No client/game modules are needed.
The actual retargeter is pinned Retarget Bake (GPL local tool only),
loaded into Blender by rig_worker_blender.py; actual motion comes
from CC0 UAL, not new procedural curves. Capture original worker
source from the authorized Atelier site with capture_worker_source.mjs,
then produce Blender rig/GLB clips with rig_worker_blender.py and
export_worker_active_clips.py. Inspect clip duration after export.

For the bounded native candidate (tested with the original WASM):
`blender -b -t 3 --python mmo/xash/art-pipeline/export_worker_parts.py -- /path/retarget`
`python mmo/xash/art-pipeline/compile_worker_weighted.py /path/retarget /path/pxstudiomdl --parts`
Do not publish this candidate before the actual native visual/animation gates.

Measured material path: fetch_polyhaven_pack.py downloads official CC0
files; overlay_polyhaven_materials.py --macro builds the approved
structural/detail mix for isolated comparison. Use build_shift_vii.py
--art and the supplied manifest. V1 physical scan repeats failed visual
readability, V2 blend preserved panel framing. Neither is released.
