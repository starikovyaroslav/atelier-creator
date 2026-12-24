# R3 rework · Ready solutions instead of homemade approximations

Owner rejected current visual quality, NPC models and motion, light/FX and
lack of industrial-gothic identity (24 Dec 13:05 Nsk). At 13:09 requested
Internet research and existing proven solutions. The old native tests prove
actions work, not visual quality. No visual stage is finished.

## Verified source options, chosen path

- MakeHuman default rig and anatomy already used by the original Atelier
  source mesh: CC0 asset licence, exact mesh revision
  a8bc2d54ff0ac92e78ff71431b1023eda42bf482; use real joint markers and
  source vertex weights instead of guessed garment extents. Source:
  https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md
- Quaternius Universal Animation Library Standard: official pack
  https://quaternius.com/packs/universalanimationlibrary.html and
  https://quaternius.itch.io/universal-animation-library, published CC0.
  Use only verified CC0 release, pin licence/precise file hash, use idle,
  walk, turn and noncombat interaction clips; retarget, do not invent
  hand-animated loops. Blender is available for actual visual preview/SMD
  export. Validate feet contact, pose, heading, time-based motion and
  transitions on clothed humanoids. No reliance on copyrighted game assets.
- FWGS official extended Studio format supports weighted bones, IK and
  procedural bones per release notes:
  https://github.com/FWGS/xash3d-fwgs/releases . Our pinned WebXash WASM
  build is separate: inspect exact binary/source revision and test a small
  weighted-model fixture through actual browser first. Do not assume latest
  native desktop support implies current WASM renderer support. Use
  established compiler/exporter (PrimeXT Studio tools candidate
  https://github.com/SNMetamorph/PrimeXT; not production-ready; verify
  licences and WASM compatibility). No engine migration without approval.
- Poly Haven CC0 photogrammetry:
  https://polyhaven.com/ and https://polyhaven.com/a/metal_plate .
  Source measured diffuse/normal/roughness for worn metal, brick, cloth,
  maintain material colour consistency and author original insignia.
  Native rendering limitations mean no PBR/volumetric claim until real
  proof. Consider ready lighting renderer extensions, check pinned WebGL2.
- Character direction: original industrial cathedral society. Distinct
  official peaked ceremonial uniform with seals, engineer hood/respirator
  and machine harness, heavily layered guard armour, worker and witness
  believable workwear with worn tools/pouches, ration steward apron and
  waxed ledgers. Cathedral metal/cables, stained bronze, institutional
  heraldry, muted crimson and green/cold light. No ripped franchise models,
  logos or audio. Use legally licensed high-quality models and textures
  where they fit, author needed thematic accessories rather than generic
  procedural figures. Preserve narrative roles, no combat.

## Quality gates
A single representative worker/guard is the pipeline test first: actual
native near-camera front/side/back stills and a 15–30s native silent clip
walking, stopping, turning, interacting; no elbow/knee distortion, sliding,
rigid T-pose, popping transitions or generic silhouette. Compare same pose
before/after at native 1080p. Only then scale cast and map art. Native
weighted proof in WASM, actual source licence and playback measured; if
not feasible with GoldSrc/WebXash, isolate already-researched renderer
alternative and ask owner to decide on engine path, not quietly migrate.
Actual R3 reference visual gates and physical GPU/human gates remain open.
