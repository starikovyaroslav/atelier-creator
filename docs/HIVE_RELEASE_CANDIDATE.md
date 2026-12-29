# Atelier / Улей — historical private release v15

> Historical record from 24 December, not the current release or player guide.
> See the [current project overview and controls](../README.md). The launch link is shared privately with the owner.

**Private, noncommercial, desktop-first fan prototype.** Published on 24 Dec
after automated native release checks.
Exact game source `797fdbff0ad300cefc8b585b7079417760bfa26e`.
Manual artistic/duration/hardware review remains. Not an official product,
not a claim of AAA production quality or commercial distribution rights.

## Start

Open the private production Site on a desktop browser with WebGL2 and
hardware acceleration enabled. Choose **Улей** or **Арракис**. Each world
offers New / Continue; saves are local to the origin and separate per world.

- WASD / mouse — move / look
- E — interact; I — journal and native-position map
- Esc — pause, settings, resume; Fullscreen — in the header
- In an interaction select the actual answer; wrong answers do not award
  progress. On a cutscene use the Skip button when needed.
- Hive: character backgrounds and skill checks, two prologue decisions,
  warehouse/records, Vox repair and relay, council and outcome-specific
  epilogue. Arrakis: explicit water decisions, safe desert observer,
  independent ending and save.
- New Game requires a second confirmation when a save exists. There is no
  cloud save or network game; keep browser storage enabled.

## Reproduce / verify

Follow the pinned WebXash / SDK / renderer / VHLT instructions in
`mmo/xash/renderer/README.md`, the P3–P8 notes and asset build scripts.
The authored maps use the original material pipeline; no Uplink data is
required for either narrative world.

From the repository root, with the pinned VHLT binaries available:
```sh
python3 mmo/xash/build_tithe.py --output mmo/xash/.build/tithe --materials mmo/xash/.build/atrium/atrium-materials --tools /path/to/vhlt/bin
python3 mmo/xash/build_hive_chapters.py --output mmo/xash/.build/chapters --materials mmo/xash/.build/atrium/atrium-materials --tools /path/to/vhlt/bin
python3 mmo/xash/build_arrakis.py --output mmo/xash/.build/arrakis-textured --tools /path/to/vhlt/bin
node mmo/xash/build_chapter_hero.mjs
node mmo/xash/build_arrakis_worm.mjs
node mmo/xash/build_campaign_avatars.mjs
python3 mmo/xash/build_solo_site.py --include-lab --include-atrium --include-story --include-campaign-worlds --renderer-candidate /path/to/libref_webgl2.wasm --output /new/local/dist
python3 mmo/xash/production_manifest.py /new/local/dist --verify
```
The baseline lab/atrium, SDK/client and prepared runtime must be built first;
see the previous documented pipelines. Serve the directory with a local
HTTP server on a desktop. `hive-build-manifest.json` pins every file, toolchain,
source commit and nested declared asset hash. Generated assets are checked,
not a substitute for native gameplay tests.

## QA evidence and scope

- Automated tests: native movement/trace adapter, RPG and saves, all authored
  decision combinations, scene clock/skip, terrain and segment path.
- Native WASM smoke: finite real keyboard route from the beginning, not
  JS teleport or forged rewards. Prologue both decisions, four skill
  approaches and training, migrated v2 save. Entire Hive native chapter
  route and alternate ending; both Arrakis decisions and completion/skip.
- Latest actual build evidence is recorded separately in
  HIVE_PRODUCTION_PROGRESS.md with exact report outputs.
- No actual performance conclusion for the owner's RTX 4060 from software
  WebGL. Browser software FPS is evidence of functionality only; Chrome/
  Edge/Firefox hardware GPU and long-session QA still require a PC.
- Story duration has not been independently human-playtested. The 2–4h /
  45–90min content targets are aspirational, not a measured duration.
- The normal mapping prototype is world-surface differential Lambert
  lighting, not physically complete PBR. No newly generated sound/music
  when the audio generator is unavailable. Voice/cinematic audio, visual
  polish and scope may be evaluated by the owner after the complete route.
- No multiplayer, combat, public/paid distribution or native Windows EXE
  in the approved first-person WASM scope.

## Rollback

The previous known-good owner-private Site **v13** remains stored with its
source commit `6a4a8dd88c7bd89aaecc959d5bb15fc91ff33a87`. Use its saved
artifact, not rebuilt files, to roll back if release QA finds a blocker.
Never overwrite or widen access to the older stable Site. Keep all final
release hashes and timestamps in HIVE_PRODUCTION_PROGRESS.md. Preserve
the new source commits even if the hosted version needs a rollback.
