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

## Actual imported animation source
Retrieved CC0 UAL free Standard glTF mirror at
https://github.com/J-Ponzo/gltf-universal-animation-library/tree/e24c23cf2a1323488a3faa226ea7ea21f644b73e
(the mirror identifies 2025-06-10 original itch release, contains CC0 license;
official pack page independently confirms CC0). Pin exact files:
- AnimationLibrary_Godot_Standard.gltf
  0ff075c7ad6855c5c2c37a171592ee8f0d6ab2f58259e2be77a9b63dd8027765
- AnimationLibrary_Godot_Standard.bin
  6e65377d81558333c4093dbb144a48fd19019343d82b1a3a7992a98ec0e0543c

Blender 4.3.2 native glTF import succeeded, 53 actual bones, 12 sampled
noncombat clips (idle, ordinary/formal walk, jog, crouch, talking,
interact, fixing kneeling, sitting enter/idle/exit). Each source action
evaluated on its existing rig, nine actual joint-world samples per action,
nonzero body motion. Report SHA256
de36878e18a251bc0962664ed03fa2a9b371c2671112b44f7d72441c6e281da2.
This is import/pipeline proof, not retargeted or native gameplay. Existing
ready options: https://threejs.org/docs/pages/module-SkeletonUtils
retargetClip and https://github.com/Mesh2Motion/mesh2motion-app . MakeHuman
MPFB provides actual automatic rig and weights:
https://static.makehumancommunity.org/mpfb/docs/characters/rig.html .
Source metadata extraction in snapshot now uses actual MakeHuman CC0 joint
marker refs from same pinned source, not helmet/garment extents. Existing
v7 Studio exporter still untouched; do not ship another hand-authored gait.
Next one-character native weighted/retarget proof, fix clip timing and
transition, then scale roster.

### Exact pinned WASM renderer source investigation
The deployed stock WebXash payload package reports
`xash3d-fwgs 1.2.2+commit.7c58854` at the pinned WebXash distribution.
The corresponding source commit is accessible in x8BitRain/xash3d-fwgs:
https://github.com/x8BitRain/xash3d-fwgs/blob/7c58854/engine/studio.h
defines STUDIO_HAS_BONEINFO/BONEWEIGHTS and 4-byte weights plus indices,
and https://github.com/x8BitRain/xash3d-fwgs/blob/7c58854/ref/gl/gl_studio.c
has the weighted vertex/normal path, pose-to-bone transform, and WebGL
array-size path. This is much stronger than assuming current desktop FWGS
compatibility but not yet compiled runtime proof. Small test-only weighted
fixture adapts existing original worker MDL with two nonzero weights at
172 of 5,847 vertices, keeps the existing motions, 17 bones, no new
animation/asset production claim. Exact source SHA
5807780397a970bfcd9a92dcc93ed2e067394189742ca8916e360d3cafbd56ec,
fixture SHA 6e82e3179b4fe5bfc2da1cd5b17dcc26044f6ccdf14b37ecb663a9b5c0d26e45.
Actual native browser test pending. Full-weighted real asset and established
retarget are next, not this probe.

### Actual WASM compatibility result
Native browser worker weighted fixture PASS, report SHA256
8c68e44e2040625f43e9e13ffd5444a515d4c94a5bba1c1dc7db92974b39c12e:
49 successful native worker render submissions, no JS/external errors;
actual model visible in native screenshot. Exact extended-format bits and
weights as above, source renderer code inspected for pinned commit. This is
not a completed weighted production model, but confirms the format works
in the existing browser build and native physics can remain. Next use
MakeHuman CC0 default_weights.mhw (pinned blob
66185806afacf87749be8e5cf6dbf66496b2a6b0; 139 bones/57,107 weight pairs),
existing retargetClip/Blender workflow and actual clothing weight transfer.

### Actual material acquisition
Official Poly Haven metal_plate CC0 material file metadata via
https://api.polyhaven.com/files/metal_plate . Downloaded and verified
original 1K diffuse, normal GL, roughness, metallic and AO JPEG byte sizes
and MD5s, computed SHA256 (see mmo/xash/art-pipeline/polyhaven-metal-plate.provenance.json).
These are retrieved photogrammetry, not hand-authored approximations.
No integration into actual native lighting claimed yet; preserve source
and test albedo/normal work, roughness/metal only if renderer supports it.

## Upstream compiler and full ready-rig pipeline (in progress)
PrimeXT compiler source a17cb63cd8e7d77af941fe4650f9a1c10e9f5c45
(pxstudiomdl, GPL-3.0-or-later source header) verified supports glTF input,
weighted Studio v10 and embedded textures. Compiler-only build succeeded
with cgltf v1.15 commit 360db1a95480fe102ae9c69b27c5d101167ff5ba and
miniz 3.0.2 commit 293d4db1b7d0ffee9756d035b9ac6f7431ef8492; no SDK or
client migration. Binary SHA256
7c571c144ec66506418db8fa8dcfab92fec6e3e4e12a851264db7e571091d1f1
(this local build contains build-date metadata). Reproduction wrapper
mmo/xash/art-pipeline/build_pxstudiomdl.sh builds only existing upstream
compiler; no distributed third-party binary or game code. First GLTF
reference+two baked-action compile succeeded structurally, but Blender's
ACTIVE_ACTIONS export merged strips, so wrong clip duration: not
motion proof. Export each baked action in SCENE mode with exact range
and assert timing before native compilation.

Actual original worker captured from Atelier wardrobe via original source
renderer, with full deformed MakeHuman source and original barycentric
clothes reference data. Full default.mhskel / default_weights.mhw CC0 blob
hashes b02cbecae00143856410d7561adf006d83bf9b3e /
66185806afacf87749be8e5cf6dbf66496b2a6b0 verified from same pinned revision.
Existing upstream Blender Retarget Bake
https://github.com/garedfrost/blender-retarget-bake commit
9c9ae414ae9896dfc08c564ae6bdfb14e36f324e (GPL-3.0-or-later, local tool
only), used actual Blender armature + limb IK and existing UAL source
clips instead of custom gait. The worker rig uses official marker
positions and source weight sets, barycentric clothing reference
transfer, stock Blender decimation and GLTF exporter, one weighted skin.
53 bones, no physics alteration. Retarget/clip cleanup/native proof
underway; don't claim visual quality yet.

### Real MakeHuman skin and imported UAL native candidate
The actual authorized worker was captured with original wardrobe/source
references. Official MakeHuman CC0 default rig and weight data, pinned blobs
b02cbecae00143856410d7561adf006d83bf9b3e and
66185806afacf87749be8e5cf6dbf66496b2a6b0, were used in Blender 4.3.2.
Retained 53-bone skeleton, original source skin/garment transfer, established
Retarget Bake addon (garedfrost/blender-retarget-bake, pin
9c9ae414ae9896dfc08c564ae6bdfb14e36f324e), professionally authored UAL
actions. 14 actual source clips produce 17 Studio ABI sequences; exact
SCENE export preserves clip duration (walk 33 frames / 24 FPS / 1.333s).
Measured gait stride 1.42m per cycle. Turn is explicitly still an idle
fallback, not accepted. Close-up Blender review identified hand posing
as another quality risk, to be corrected before signoff.

Built established PrimeXT pxstudiomdl compiler from pinned
a17cb63cd8e7d77af941fe4650f9a1c10e9f5c45 (GPL tool, offline only),
cgltf 360db1a95480fe102ae9c69b27c5d101167ff5ba, miniz
293d4db1b7d0ffee9756d035b9ac6f7431ef8492. Initial one-body 2.93MB
candidate ca4d4fc5b6994c42e11e42e602910838de7b1e7e986251559c76d9ac966e6d57
failed native browser startup at 1080p and 720p. Use actual Blender
per-material body parts and 256px texture limits for compatibility;
8 body parts, 6,733 Studio vertices, 3,027 with blended weights,
53 bones, 17 sequences, 1,099,948 bytes, native flags 0xc0000000.
Bounded candidate SHA256
a3b5eedaccc5d028b93550a3ea4bdfeb8ca4eabbd3111cd7fd244a89114b6426.
Actual native log records this exact model load AND successful worker render
submissions in the existing WASM world. This is not yet appearance or
locomotion signoff: the full screenshot and playback gates are separate.
The opt-in loader validates larger weighted format metadata; all original
cast assets and stable release remain unchanged.

### Actual visual rejection and corrected unit conversion
The bounded native model successfully loads but its original screenshot
showed very elongated limbs and a collapsed body. This is a failure, not
art acceptance. Parsed compiled MDL against the exact upstream GLTF
implementation: GrabStudio multiplies mesh by QC scale but BuildSkinSkeleton
leaves bind translations in metres; the pelvis translation was 0.934
against 62.7-unit vertex height. Upstream glTF source code at the pinned
PrimeXT revision is the evidence. Correct all spatial GLTF fields once
(POSITIONs, inverse bind translations, node translations and actual
animation translation outputs) before using QC scale=1; preserve joint
rotations, weights, UVs, time and topology. Production bounded MDL after
unit correction: 1,093,084 bytes, pelvis 33.646 units, SHA256
6bab43e958d720fdd01119dbbbd1a38d451c24a64615a8834b39db69cea248aa.
First real native near-camera screenshot confirms the previous dramatic
stretching is gone. Garment/body intersections and thematic costume,
hand/foot behavior, dynamic turn and native smoothness still need work.
Screenshot shared with owner as a diagnostic, explicitly not final art.
Owner requests occasional actual game captures for immediate feedback,
and strict consistency with Warhammer 40K setting for Hive narrative;
Arrakis is a distinct noncanonical crossover expedition.

### Measured material pass
Official Poly Haven CC0:
metal_plate, metal_grate_rusty, rusty_metal_sheet, concrete_block_wall_03,
green_metal_rust. Acquisition reproducibly verifies official file MD5,
byte sizes and exact SHA256. Overlay replaces nine materials with measured
diffuse and OpenGL normal maps; controlled palette grade only, preserves
original brass, signage, fabric and luminous materials. Physically sized
repeat at 36 native units/m, WAD 128²; no claim of full PBR support.
Actual VHLT native BSP compile finished, SHA256
f9b1a7db74f56642df3f2ccb5bca86f7e9268d5c6b8f874b602a28aa103f5514.
4.7MB map versus previous ~2MB, increased lightmap subdivision;
performance and native appearance remain gates. Never overwrite release.
Five ready CC0 model packs acquired with verified glTF dependencies and
licensing: industrial_caged_sconce, caged_hanging_light, GothicCabinet_01,
modular_industrial_pipes_01, large_iron_gate. Original assets from
https://polyhaven.com/license ; actual Blender import and native conversion
are separate gates.

Native measured-material v1 test passed request and actual BSP gameplay
loading; visual acceptance FAILED. Physical 0.5m repeat at 128px produced
flat, nearly featureless deck at normal distance; it lost the older macro
panel framing. The owner wants Darktide atmosphere, not a plain concrete
hall. The second candidate overlays real scanned detail on *existing*
original structural material pattern, preserves macro panel/groove geometry
and uses normalized blend of measured and authored tangent normals, explicitly
not pure scans. Native material V2 candidate compilation running, compare
same camera before considering release. V1 is not published.
Actual corrected worker native report SHA256
a56f919a4794843a72afd8391475fdadb5389e215c16ece3612c1a1b1c024cdd,
six fixed-camera frames, actual schedule movement; old unit-bug model not
accepted. Screenshot of corrected proportions delivered, costume still WIP.

V2 native BSP SHA dc898b4175d175e6f3b5ea51d443dad13e52d9ae781302cda270496fda5db495,
~2MB, HLRAD 7.75s; browser material request/physical movement pass and
actual plaza screenshot shows the floor panels again (report SHA
80f34a149654cdb70c8bc4ae8ba10fae55a4aba1f732906c7affc8612e28f499).
Still not final Darktide-level visual acceptance: considerable lighting,
silhouette, material and environmental storytelling work remains.

### Actual native ready prop pack (opt-in QA, not release)
Six actual Poly Haven CC0 models were imported with Blender native GLTF,
decimated without rebuilding their geometry, then compiled by the existing
PrimeXT tool. Official source files are SHA-pinned in
`polyhaven-props.provenance.json`. Fourteen wall/ceiling placements are
activated only for `readyProps=1`. First real screenshot had magenta
placeholder textures despite the compiler returning success; its log
explicitly rejected JPEG. Decode source JPEG using existing Pillow and
encode PNG into GLB bufferViews; guard against compiler error text and
sub-64px placeholder texture dimensions. The successful six-MDL report
SHA b9ea89b7e34ce34238508558505aab3b0ca7a50f052cf2eda98008eb125e65dc,
actual native browser report SHA
3bd9ee3b7dce3b2d79870581ed4fada0e3f4080e48e2466e985bb310ddc26adf.
Gates, lamps and cabinets now render with real color textures, no magenta.
Not accepted visually: dark fixture readability, composition, black entry
floor wedge and lore-specific landmarks remain work items. No release.

### Reconstruction: real setting-specific art and native floor correction
Primary reference: Fatshark's [level design article](https://www.playdarktide.com/news/dev-blog-level-design)
and Games Workshop's [Hive City](https://www.warhammer-community.com/en-gb/articles/4jhmfKVD/apocrypha-necromundus-hive-city/).
The civic shrine uses the project's existing cast Aquila, reliquary,
cargo and generator meshes rather than copied game screenshots or
third-party Warhammer assets. Original heraldry and fabric make
administrative banners and decree plaques. Original CC0 cage lamp models
are now physically supported and accompanied by real warm/cool baked
lights and limited dynamic accents. Added backdrop panels, brackets and
outer-gallery fixture bases, all outside the authored validated main aisle.
Only activated with explicit opt-in native QA reconstruction, not release.

Actual camera isolation of the entry floor artifact: identical pixels
with all props, no prop placements, the hanging lamp alone, and gate alone;
r_shadows confirmed 0. The wedge was also present in the previous V2
material-only entry screenshot, and persisted with normals disabled and
all high-res materials disabled. This excludes the CC0 props, shadows and
normal-map shader. Changing physical repeats for the main floor to .45
and side floor to .65 makes native BSP lightmapped surfaces smaller.
Actual unchanged camera [0,-864,36.03,0,90,28,1] now shows a continuous
deck with no wedge and visible panel structure. Verified three native
screenshots (entry, plaza, shrine) and physical approach via keyboard;
original source texture is unchanged. Art quality remains OPEN despite
meaningful lore and material improvements. No release.

### Recorded turn and cloth-stack work (native prototype)
Quaternius UAL2 Standard was retrieved from the author's OpenGameArt
upload, archive SHA ec0e40d6d78fe9aaad59e322f40865a8675c22f0745e291622e54520391a9217,
bundled CC0 license, exact GLB SHA
0815dd05531cae9bc313fc9c0ba81330bc72f8e19ec45f73738e74ddc5796a43.
The free edition contains useful new idle/gesture/carry actions, but no
turn-in-place clip. For a real turn use CMU Graphics Lab take 69_17:
[CMU dataset terms](https://mocap.cs.cmu.edu/) (use in products allowed,
no resale of the raw data); [cgspeed BVH conversion](https://sites.google.com/a/cgspeed.com/cgspeed/motion-capture/the-motionbuilder-friendly-bvh-conversion-release-of-cmus-motion-capture-database).
Public mirror Shriinivas/cmubvh Sequence-060-075/69/Data/69_17.zip
blob fb4768e19c63f63373cb7de1455b96a959929439 / SHA256
c159fdf3a7bb32663fffe7840928ab22d48335727d013ead10bc10579fb3eb14.
File contains the actual 120Hz recording of repeated 90° turns. At 24
fps, sampled frames 15–57 yield a 1.75s recorded left quarter-turn,
97.308° measured shoulder heading in actual retarget. Reuse the existing
Blender retarget add-on and clip samples, remove captured heading from
root while retaining foot lift and pose, native yaw follows sampled
heading so the model doesn't rotate twice. Right turn uses reversed
captured motion. Do not distribute raw BVH in repository.

Quality pass keeps more original body and garment geometry in separate
bounded Studio parts. Actual Blender BVH removal of 102 occluded skin
faces, preserve garment topology and mesh weights, eye/hair masks
explicitly enabled using upstream QC texrendermode, 512px skin/garment,
original tiny numbered duty emblem, actual separated overalls and inner
shirt layers (19 covered shirt faces removed and .012m outer bib
clearance). Not a brand-new character. Visual costume intersection/face
quality still needs iteration.

Actual native first real recorded turn model
ffcf0c759692fc11a3a6650d7818d6060af3604728872999e24e5ccf710849e0,
report 2be060a9340d0abb4c3df2e9b6a6317afa2fa12e567680c38cd3b18cf387df66.
Native sequence 13 then walk 1, real schedule and actual captured frames,
position unchanged during turning, native body moves. Second layer model
7ac0e410bc7e860070d088b39e42175b2a81afecb7deaa1889c73fd6aab6c21f
also loaded and rendered, screenshots still require human quality review.
Controller checks exact native turn name, duration and measured source
curve; stationary turn ends before path traversal; old cast and
non-art behavior remain unchanged. 15 related deterministic route/brain/
intro/interaction and cast/turn tests pass. Full cast scale-out and
visual motion signoff remain OPEN.

### Native depth and practical atmosphere probe
Reconstruction floor BSP SHA 782f606eb8f8ecf5e0828bf92c3f85281335768d45633bd6478ce35ee18ede7f,
real capture report b8d43a84ea02228478098c11ba50b28f639133fa0b9675e96c54ab41c07d42fe.
Owner received actual entry and shrine snapshots, explicit WIP. Added
optional `reconstructionFx=1` using the actual existing Xash TriAPI linear
fog, plus three crossed depth-tested existing sprite-textured shafts
located at the source-mounted luminaires, not true volumetric scattering.
Built existing pinned HLSDK client from source (no upstream engine
migration), WASM SHA
0f2d28c85ddf8b76b0bf89de82c825c5d54e47fa2ff54536e43fa9fad425e72c.
Combined real scene with moving NPCs, layer-corrected recorded-motion
worker and ready props: native report SHA
da2b87c11d360993dff3ecb3c7f1b1a2735b694e7bb8e5f4735b2821305d4fd1.
Actual camera shows a golden shaft over focal shrine and soft depth;
native markers HIVE_RECONSTRUCTION_FX 1 / HIVE_RECONSTRUCTION_FOG 1
asserted. Not a modern volumetric renderer, not final art acceptance.
Layer correction's native walk/turn report
ccb6cdf863355e53c178af105f0c6a470d237d1010dd88a49526e7257db45cf9.
Other NPCs still use old cast; do not mark R3 done.

Native effect switch verified through actual settings UI: fog 1 -> 0 -> 1,
report SHA 25a731453b8c7a5673e4def54ae928a78a8f92a3f36308f08fa824eb05b2dbb7.

Scale-out catches a separate asset integrity issue: previous candidate
host served an older NPC preset module, and the public editor validator
only accepts palette swatches. Some author-specified role skin/hair/eye
colors silently fell back to defaults. Require exact own style key in
the capture tool; use the current source preset module and preserve only
fixed author-owned valid hex palette fields after the normal validator,
without loosening player-input validation. Avoid double normalization in
the campaign bake. Regression test verifies all seven Shift role palettes
and restricted player custom input. Actual final source capture is
queued for every role; retarget/bake and native visual signoff not done.
