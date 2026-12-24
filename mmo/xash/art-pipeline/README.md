# Ready-asset pipeline probes (not release)
Install Blender 4.3+ (already available in QA). Fetch the pinned historical
CC0 GLTF mirror, verify exact file SHA256 in ATELIER_R3_ASSET_PIPELINE.md,
then run Blender native importer:
`blender -b -t 2 --python mmo/xash/art-pipeline/inspect_ual_blender.py -- /path/AnimationLibrary_Godot_Standard.gltf /tmp/ual-report.json`
No game data, no proprietary models, no original assets bundled by this
script. Actual retargeted playback and weighted Studio format are separate
gates. User asked to use existing rig/animations; do not reimplement
locomotion curves.
