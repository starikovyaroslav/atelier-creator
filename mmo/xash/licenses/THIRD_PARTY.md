# Atelier · private noncommercial prototype
This is a fan-inspired, owner-only project; do not publicly redistribute,
sell or represent the project as official Warhammer/Dune/Half-Life content.
No Valve original game data, Uplink archive or protected recordings are
included in this distribution. Original game names used for fan context
do not represent a trademark or content licence.
 
- Xash3D FWGS / WebXash: exact WebXash upstream revision
  https://github.com/x8BitRain/webXash/tree/c8ad29e278d18572d24f56aebd51259423180962
  and renderer fork revision
  https://github.com/x8BitRain/xash3d-fwgs/tree/592e3e60d0b6ade50b2b71beb1aa93b2eddb00f4.
  The engine's GPL v3-or-later notices remain; the original renderer patch
  and build scripts are in the project's `mmo/xash/renderer/` directory.
  See GPL-3.0.txt.
- Half-Life SDK: upstream https://github.com/FWGS/hlsdk-portable/tree/371cdf3b28998f4f3278d1eacd1b1250096324cc,
  original Valve HLSDK license included as VALVE-HLSDK-LICENSE.txt. The
  modifications are the source and preparation scripts under
  `mmo/xash/sdk/` in the project repository. Distribution is free only.
- VHLT compiler used to generate original maps; it is not shipped as an
  executable in the distribution.
- Reproducible project source, original textures, maps, asset builders,
  SDK deltas, renderer patch, tests and build notes:
  https://github.com/starikovyaroslav/atelier-creator/tree/feature/hive-production.
  Exact source revision and per-file hashes are recorded in
  hive-build-manifest.json. See docs/HIVE_PRODUCTION_ROADMAP.md and
  docs/HIVE_PRODUCTION_PROGRESS.md.
- New sandstone source: original AI-generated material; derived normal
  map is a luminance height proxy. Existing original models, textures
  and authored content are built by the repository asset pipeline.
  No new soundtrack, external tracks or copied game audio added.
