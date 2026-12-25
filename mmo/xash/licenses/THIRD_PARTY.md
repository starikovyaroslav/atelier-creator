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

## Shift VII native cast and art candidate

- Microsoft Rocketbox, MIT (copyright (c) 2020 Microsoft): pinned source
  https://github.com/microsoft/Microsoft-Rocketbox/tree/0943055db6ec570bcef9f2c8b41c9e5467c808f9.
  The four retargeted and recolored roles are Fire_Male_04 (Rem),
  Construction_Male_04 (Ivo), Security_Male_01 (gate steward) and
  Chef_Female_01 (ration worker). Full original permission and copyright
  notice is in ROCKETBOX-MIT.txt. Exact source records and derived model
  hashes are in mmo/xash/art-pipeline/rocketbox-worker.provenance.json and
  rocketbox-distinct-role-candidates.proof.json; the packaged cast manifest
  records the exact native model bytes and source role.
- The data used in this project was obtained from mocap.cs.cmu.edu.
  The database was created with NSF funding EIA-0196217. The recorded
  human walk take 07_04 and turn take 69_17 are retargeted in-game clips;
  the original recording data is not redistributed. The source permits
  use in products but not direct resale of motion data:
  https://mocap.cs.cmu.edu/; https://mocap.cs.cmu.edu/search.php?subjectnumber=7;
  https://mocap.cs.cmu.edu/search.php?subjectnumber=69.
  MotionBuilder BVH conversion by Bruce Hahne, mirrored in
  https://github.com/una-dinosauria/cmu-mocap/tree/master/data.
  Source BVH SHA-256: 07_04
  320fceb9f8269b8d44f5142385e98e236eccc24cee3728d8227a4933abb82564;
  69_17 0e95314b76aa94fdb56e600995b19b84572820f55485ddae03221bf828897ee0.
- Quaternius Universal Animation Library Standard (CC0), noncombat clips
  retargeted to resident rigs; https://quaternius.com/packs/universalanimationlibrary.html.
  Original source and hashes are in docs/ATELIER_R3_ASSET_PIPELINE.md and
  mmo/xash/art-pipeline/rocketbox-native-motion.proof.json.
- Poly Haven (CC0), industrial materials and gallery/shrine prop sources:
  https://polyhaven.com/license. Pinned exact source-file hashes are in
  mmo/xash/art-pipeline/polyhaven-*.provenance.json; derived native models
  and textures are inventoried in this distribution. Source conversion
  tools are not shipped with the game.

## Normalized cast candidate (later release only)

- The ration worker replacement uses the same pinned Microsoft Rocketbox
  MIT edition, `Medical_Female_01` (source FBX SHA-256
  `e5aeed027bfc6da910fcc4fc5c3eaabc8881541c60673b9466e908f9513e9618`),
  with original short tunic/hair/face topology, a new muted workwear
  material, measured small cloth clearance and corrected Studio weight
  quantization. The original Chef_Female_01 remains part of previous
  builds; both source roles are covered by ROCKETBOX-MIT.txt.
- The ration worker's captured 90 degree turn uses the same MIT source
  library's female `f_turn_left_90.max.fbx` take, SHA-256
  `240d68bd4ef3ab65a7307256fb733b16bd66b8e2c0e6a437d412cd157e1096c9`,
  original 30 FPS recording sampled into 57 native frames at 24 FPS.
  The source actor remains in-place with native actor yaw; the recorded
  source head/hand rotation delta is calibrated to its neutral rig.
  Exact pinned source-file hashes, original MIT notice, measured motion
  and native visual receipts are in
  `mmo/xash/art-pipeline/rocketbox-ration-uniform-r2-native.proof.json`.

## Tithe warehouse cast: Mara R6

- Mara uses Microsoft Rocketbox `Construction_Female_01` (MIT, copyright
  (c) 2020 Microsoft), pinned revision `0943055db6ec570bcef9f2c8b41c9e5467c808f9`.
  The full permission notice remains in `ROCKETBOX-MIT.txt`. The derived
  material is original warehouse workwear; the native model retains the
  licensed body/face/rig. Quaternius Universal Animation Library Standard
  (CC0) and CMU mocap takes 07_04 and 69_17 are retargeted in-game clips;
  the original CMU recording data is not redistributed. The database was
  created with NSF funding EIA-0196217 (https://mocap.cs.cmu.edu/).
  Source-file hashes, rigid transform/skin checks, authored conversion
  scripts and actual native role integration receipts are in
  `mmo/xash/art-pipeline/tithe-mara-r6/`. The prior candidate provenance
  wording remains unchanged in the byte-exact tested role manifest;
  the release receipt records the later actual acceptance.

## Tithe warehouse cast: registry clerk (V31)

- Registry clerk uses Microsoft Rocketbox `Business_Male_05` (MIT,
  copyright (c) 2020 Microsoft), pinned revision
  `0943055db6ec570bcef9f2c8b41c9e5467c808f9`. Full permission notice:
  `ROCKETBOX-MIT.txt`. Independent original charcoal cloth and oxblood
  collar; original source body, face, hands and rig preserved.
- Quaternius Universal Animation Library Standard (CC0) and CMU mocap
  takes 07_04 and 69_17 are retargeted to this distinct rigid body;
  the original CMU recording data is not redistributed. The database
  was created with NSF funding EIA-0196217 (https://mocap.cs.cmu.edu/).
  Source hashes, exact generated native role asset, rigid skin
  and movement checks, and actual native integration acceptance are in
  `mmo/xash/art-pipeline/tithe-clerk-rigid/`. Original candidate provenance
  in tested manifest remains unchanged; release receipt records acceptance.

## Tithe warehouse cast: shift worker (V32)

- Shift worker uses Microsoft Rocketbox `Construction_Male_06` (MIT,
  copyright (c) 2020 Microsoft), pinned revision
  `0943055db6ec570bcef9f2c8b41c9e5467c808f9`. Full permission notice:
  `ROCKETBOX-MIT.txt`. Independent muted workwear material; original
  source face, hand UV texture islands, anatomy, helmet and attached tool belt
  preserved (source helmet colors changed).
- Quaternius Universal Animation Library Standard (CC0) and CMU mocap
  takes 07_04 and 69_17 are retargeted to this distinct rigid body;
  the original CMU recording data is not redistributed. The database
  was created with NSF funding EIA-0196217 (https://mocap.cs.cmu.edu/).
  Source hashes, exact generated native role asset, rigid skin
  and movement checks, and actual normal patrol/diagnostic acceptance are in
  `mmo/xash/art-pipeline/tithe-worker-rigid/`. Original candidate provenance
  in tested manifest remains unchanged; release receipt records acceptance.

## Tithe warehouse cast: upper watchman (V35)

- Watchman uses Microsoft Rocketbox `Fire_Male_03` (MIT, copyright (c)
  2020 Microsoft), pinned revision `0943055db6ec570bcef9f2c8b41c9e5467c808f9`.
  Full permission notice: `ROCKETBOX-MIT.txt`. Independent original
  muted grey/bronze institutional uniform and noncombat service markings;
  original face, gloves/shoe UV regions, helmet/collar geometry, rig and
  proportions preserved.
- Quaternius Universal Animation Library Standard (CC0) and CMU mocap
  takes 07_04 and 69_17 are retargeted to this distinct rigid body;
  the original CMU recording data is not redistributed. The database
  was created with NSF funding EIA-0196217 (https://mocap.cs.cmu.edu/).
  Source hashes, exact generated native role asset, rigid skin and
  helmet-contact checks, and actual normal patrol/turn acceptance are in
  `mmo/xash/art-pipeline/tithe-watchman-rigid/`. Original candidate
  provenance in tested manifest remains unchanged; release receipt
  records acceptance.

## Tithe warehouse cast: Sari · original felinid (V38)

- Existing original Atelier Sari merchant character, source body and
  official MakeHuman marker rig and weights CC0 1.0, pinned revision
  `a8bc2d54ff0ac92e78ff71431b1023eda42bf482`; exact source notices in
  `atelier/v10/src/assets/LICENSE-CC0.txt`.
- titleknown, Catgirl ears (CC0):
  https://static.makehumancommunity.org/assets/assetpacks/animal01.html .
- JALdMIC, Feline ears v2 / Furry mouth feline v4 (CC-BY):
  https://static.makehumancommunity.org/assets/assetpacks/animal02.html .
- Elvaerwyn, Cat tail as clothes 1 (CC-BY):
  https://static.makehumancommunity.org/assets/assetpacks/bodyparts03.html .
- Nyloseth, Yellow cat eyes (CC0):
  https://static.makehumancommunity.org/assets/assetpacks/system_eye_materials02.html .
- Existing original morph fitting, palette/texture changes and source
  authored secondary tail waveform are retained in the native derivative;
  exact source geometry, rigid 8-bone tail, pinned Xash draw-budget split
  and body-specific skin corrections are documented. The CC-BY source pack
  entries do not identify a version. Original names and source links are
  retained here.
- Quaternius Universal Animation Library Standard (CC0) and CMU mocap
  takes 07_04 and 69_17 are retargeted to the distinct rigid body;
  the original CMU recording data is not redistributed. The database
  was created with NSF funding EIA-0196217 (https://mocap.cs.cmu.edu/).
- Exact source hashes, generated model, draw-budget/rigid-skin evidence,
  original ear/tail attachment and actual native role acceptance in
  `mmo/xash/art-pipeline/tithe-sari-original/`. No original raw captures
  or unrelated music are redistributed.

- Arrakis surveyor: independent original Construction_Male_03 role body from the same pinned Microsoft Rocketbox MIT source (source and full MIT copyright in ROCKETBOX-MIT.txt). New desert clothing/helmet/tool material authored separately, actual noncombat Quaternius CC0 and CMU 07_04 / 69_17 derived retarget. No raw captures, franchise art or protected music in release. Exact role manifest and source proof in mmo/xash/art-pipeline/arrakis-surveyor.

- Arrakis waterkeeper: independent original Gardener_Male_01, pinned Microsoft Rocketbox MIT (ROCKETBOX-MIT.txt). Original face, alpha hair, boots and gloves; independently authored desert garment palette. CC0 UAL Quaternius and CMU 07_04 / 69_17 noncombat rigid retarget. Technical proof in mmo/xash/art-pipeline/arrakis-waterkeeper. No protected music.

- Arrakis guide: independent original Fire_Female_02 body and f_walk_neutral / f_turn_left_90 from pinned MIT Microsoft Rocketbox release 0943055db6ec570bcef9f2c8b41c9e5467c808f9. Original authored female motions with exact source anatomical directions and measured root trajectory, role-specific native rigid clearance; original suit/helmet/respirator adapted with independently authored desert canvas and smoked opaque visor. Source hashes and native proof in mmo/xash/art-pipeline/arrakis-guide. Full MIT copyright ROCKETBOX-MIT.txt. No raw capture or copied franchise art/music bundled.

- Arrakis R5 native desert materials derive from original Poly Haven CC0 photographs, independently graded/composed into periodic macro materials and native palette/lightmaps. Official asset license https://polyhaven.com/license. Source pages:
  - https://polyhaven.com/a/sand_01 (Rob Tuytel)
  - https://polyhaven.com/a/dry_ground_01 (Rob Tuytel)
  - https://polyhaven.com/a/aerial_beach_01 (Rob Tuytel)
  - https://polyhaven.com/a/worn_rock_natural_01 (Rob Tuytel, Dimitrios Savva)
  - https://polyhaven.com/a/clay_plaster (Amal Kumar)
  Exact publisher MD5, SHA256, author provenance and deterministic material source in mmo/xash/art-pipeline/arrakis-r5. No copied franchise textures. Native TGA normal maps are ancillary, not native PBR.
