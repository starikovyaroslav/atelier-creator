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

## Real captured slow walking: candidate, not release

The CMU Graphics Lab take **07_04** is a recorded human slow walk
(120Hz); original dataset: https://mocap.cs.cmu.edu/search.php?subjectnumber=7.
The Motionbuilder-compatible BVH conversion by Bruce Hahne is available
from https://sites.google.com/a/cgspeed.com/cgspeed/motion-capture/the-motionbuilder-friendly-bvh-conversion-release-of-cmus-motion-capture-database
and mirrored at https://github.com/una-dinosauria/cmu-mocap/blob/master/data/007/07_04.bvh.
Verify SHA256 `320fceb9f8269b8d44f5142385e98e236eccc24cee3728d8227a4933abb82564`.
The data used in this project was obtained from mocap.cs.cmu.edu.
The database was created with NSF funding EIA-0196217.
CMU permits product use but not direct resale of the motion data.

On a copy of the shader-themed Rocketbox candidate:
`blender -b -t 2 --python-exit-code 1 --python mmo/xash/art-pipeline/retarget_rocketbox_cmu_walk.py -- /path/candidate /path/07_04.bvh /path/retarget_bake`
then run the existing `compile_worker_weighted.py` with `--parts`.
This replaces only the walk clip, retaining the exact 17-sequence ABI,
all other clip GLBs, body parts and native texture pixels.
Stage separately using `stage_rocketbox_fixture.py`; test with
`check_role_walk_native.mjs`, not the live campaign.

Compared to authored UAL: peak knee flexion 87° to 66.5°, actual
skinned sole heights across 36 frames −1.87…+2.17 cm, identical loop
endpoint bone positions. Xash scheduled walking sample passed, 4.31 m,
15 nearby actual native sequence submissions, no JavaScript or offsite
errors. Residual stance slip still needs improvement and turn was not
observed. See the four `rocketbox-cmu-walk*.proof.json` reports.

### Contact correction and actual recorded turn native validation

Run on the previous captured gait candidate:
`blender -b -t 2 --python-exit-code 1 --python mmo/xash/art-pipeline/plant_rocketbox_cmu_walk.py -- /path/candidate`
and `ground_rocketbox_turn.py` on the same candidate. Foot contact intervals
come from the actual source toe velocity; bounded two-bone IK only translates
the planted ankle horizontally, preserving the captured toe roll, hip, upper
body, and exact 24 FPS cycle. The measured median source-contact residual
velocity decreased from 0.117 m/s to under 0.00001 m/s in the offline bake;
the core contact drift is at most 4.4 mm. The prior turn clip's duplicate
captured hip offset was detected by measuring skinned soles; only root
translation is corrected, soles remain within −0.64…+1.69 cm and all joint
rotations are unchanged. Recompile with the existing Studio compiler.

The old candidate's CMU motion label was not in the weighted-cast policy;
it could load as legacy and therefore used the wrong stride and no recorded
turn controller. The explicit checked CMU labels now retain the measured
stride and 17-sequence ABI. For a preserved fixture bundle run
`patch_fixture_cmu_policy.py` against its hive.js before staging, or rebuild
from source when upstream is prepared. The script proves only the allowlist
line changed. Actual Xash verified `shift-rem:1.32`, 15 native sequence 13
submissions, observed yaw progress 0.724 rad with zero location drift, plus
27 native walk samples and 5.26 m travel, without JavaScript/offsite errors.
This is isolated native fixture acceptance, not delivery or full-game
regression acceptance.

### Distinct second, third and fourth role candidates

The MIT Rocketbox source characters from the pinned source-import proof
(`Construction_Male_04`, `Chef_Female_01`, `Security_Male_01`) are now
separately rigged and compiled. Their role-specific new shader graphs bake
the original UV surface detail to distinct muted workwear: Ivo oxblood
canvas/flax, ration worker moss apron/flax, gate steward slate cloth with
original brass gate badges. Body geometry, facial identity and weights
remain from the licensed originals.

Use `retarget_rocketbox_native.py`, recorded CMU turn and walk retargeters,
`plant_rocketbox_cmu_walk.py`, `ground_rocketbox_turn.py`, then
`export_rocketbox_parts.py`, each role's `bake_rocketbox_*_hive.py`,
`apply_rocketbox_hive_materials.py` and the existing weighted native compiler.
Keep each input import report as `source-role.json` in its workdir.
The fixture stager checks role assignment and provenance, and only the
explicit candidate manifests may enter strict weighted metadata handling.
A previously unknown weighted asset under the legacy byte cap can no
longer silently lose its stride/turn metadata.

All three independently compiled to the same 17-sequence native ABI;
per-rig contact/ground metrics and source provenance are recorded in
`rocketbox-distinct-role-candidates.proof.json`. The four-role combined
fixture uses the original verified native art BSP. Ivo and Rem loaded
concurrently in an earlier actual two-role native attempt, with both
measured stride markers and Ivo physically visible at 2.62m; the browser
target crashed before its scheduled turn/walk could be measured. No
full native acceptance is claimed for Ivo; Chef and Security have not yet
been rendered in native WASM. Full combined fixture and both story routes
must pass before any public release or stable cast replacement.

### Four-role native schedule acceptance

The earlier two-role browser crash was a failed attempt, not a pass. A
subsequent combined four-role fixture run with `check_four_role_schedule_native.mjs`
loaded all seven exact weighted model IDs and stride markers without
accelerating the actual simulation. At game 44.78s all four new characters
had more than three actual native walk and turn sequence submissions,
observed angle/phase progress and zero stationary turn-position drift.
Ivo walked 1.44m, engineer 10.26m, guard 3.25m and ration worker .93m in
the observed schedules. No browser crash, JavaScript or offsite errors.
The subset of actual walk/turn records is in
`rocketbox-four-role-native-schedule.proof.json`, with SHA of the full
652-observation report. This closes the isolated native behavior gate;
separate closeup visual review of guard/ration worker and full witness/legal
campaign regression on the original spawn remain open.

### Closeup native proofs and remaining apron limitation

Guard and ration worker each passed the real native closeup fixture:
3 submitted native frames at about 2.8–2.9m, no JS/offsite errors/crash.
Guard front view is coherent. Ration worker rear work view is genuine
but is not yet a complete visual signoff. A BVH check of actual source
UV-island triangles in the skinned mesh confirms bind, idle and work
clips have 0 apron/trouser intersecting triangle pairs. The captured
walk can have up to 61 non-shared triangle pairs and kneeling up to 27.
A rejected radial-clearance experiment still had 50 at its most aggressive
8cm setting, so the existing geometry has **not** been silently inflated.
See `check_chef_apron_intersections.py`, `probe_chef_apron_clearance.py`
and `rocketbox-role-closeup-cloth.proof.json`.

For full witness/legal regression, `check_shift_npc_ending_browser.mjs`
now accepts optional `HIVE_CAST_MANIFEST` and verifies every exact
weighted cast file and stride marker both initially and after save
reload. Use only the original verified art BSP (not any QA spawn BSP).

### Full-route attempt under software-render load

The combined-cast witness run reached the actual finished/admitted outcome,
then reloaded, restored native gate and witness-paid ration model, and
passed the cast/memory/ration assertions before the final cinematic-state
DOM read timed out. Its complete save was not exported before the reload,
so this is **not** a full-route PASS. The subsequent legal run stalled
after asset download and was stopped to free the shared software renderer
for the independent game project. No legal gameplay acceptance is claimed.
The runner now persists a verified finished-gameplay checkpoint before
reload, performs the restored-state read atomically with bounded slow-
software timeout, and persists the final report before the last screenshot.
See `rocketbox-four-role-route-attempt.proof.json`. Both complete fresh
runs remain required.

### Both full native routes and standalone packaging

The original verified art BSP (SHA-256 `20f01c7111afd6ff6d22dc9680b5d9e6364a325c250ffd9ca25fb67af0ab4f67`)
with all four role replacements has now passed both fresh-spawn native
witness and legal routes, **including reload**. Each actual seven-choice
history, exact seven weighted model files/stride markers, consequence
scene events, restored `*_paid` ration and native gate, and zero
JavaScript/offsite/socket errors are recorded in the two
`rocketbox-four-role-*-route.proof.json` files. The legal cinematic skip
and witness complete paths both preserve player location. Apron geometry
clipping during walk/kneel remains known. No hardware FPS claim.

From the preserved exact QA directory, use
`python mmo/xash/package_checked_shift.py /path/checked-fixture /new/dist --source-commit <immutable-git-sha>`.
This adds the main player CTA and original required notices, checks all
input bytes against the original inventory, re-stamps the lab inventory,
and verifies the production manifest and nested asset declarations. The
main playable URL omits only developer NPC probes/debug and the software
renderer quality override; the actual cast/scene/gallery flags match
QA. Original BSP, native runtime and cast stay byte-identical.

An independently tested art overlay requires explicit `--art-bsp <file>
--art-bsp-sha <sha256>` and/or `--art-css <file> --art-css-sha <sha256>`.
The script creates a distinct new directory and marks that package as
not yet full-route-regressed; changing BSP requires separate fresh native
legal/witness gameplay and restore against that exact BSP before release.
A visually improved still is not proof of full story regression.
No automatic publication or overwrite of the stable private Site.
