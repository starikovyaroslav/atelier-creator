# Reproducible Shift VII internal QA

This is a developer-only build, not the production game package. Reuse the
verified standalone distribution from the last published owner-private Site
(v16, source 297fc86de3dcd20cdf92a6d835c59a480b8ede5e, manifest SHA-256
203adb854420d71f912541cb4a3f591932f8a47876a7c3759c3e0d8c0327d9f8).
Preserve exactly the existing native WASM and authored assets; no demo,
external game data or fetched game music. Never publish a lab or replace the
stable deployment until its release gate passes.

1. Check out `feature/hive-production`, install dependencies from package-lock
   with `npm ci --ignore-scripts`.
2. Build VHLT from FreeSlave/vhlt commit
   `13b83f91d093ef146a9a78834578994d85f99d96`:
   `make -j4 hlcsg hlbsp hlvis hlrad`.
3. Prepare pinned WebXash JS glue. The three open-source JS files, SHA-256
   pins and explicit command bridge patch are in `mmo/xash/prepare_runtime.mjs`.
   Run `node mmo/xash/prepare_runtime.mjs --glue-only` for authorized-release QA.
   Reuse the recovered native binaries, not a new native build. Do not pass
   `--demo`. No external music or protected game content is needed.
4. Verify the release and build a fresh lab path:

```sh
python3 mmo/xash/production_manifest.py /authorized/release --verify
python3 mmo/xash/build_shift_lab.py --release /authorized/release \
  --output /new/lab-directory --tools /vhlt/bin
```

The script verifies the previous byte manifest, builds both native BSPs,
bundles the current code, replaces the stale release manifest with an internal
lab inventory and never modifies the base. Use the pinned Playwright Chromium
headless shell (`npx playwright install chromium --only-shell`), serve the
lab locally and set `HIVE_SOLO_URL`, `CHROMIUM_PATH`, and
`HIVE_ARRIVAL_ARTIFACTS` for the existing browser test scripts. Run headless
native tests sequentially. The exact source commit and results belong in the
progress log; the internal lab inventory is not release certification.

## R1.09 story gate build

The lab-only BSP still has its development button. The separate
`hive_shift_vii_story.bsp` has no button and uses the named local gate.
The pinned local SDK needs both native adapter binaries for actual story
gate tests. Clone the exact HLSDK revision listed above/in the Xash README;
activate Emscripten 4.0.23. From the Atelier repository:

```sh
python3 mmo/xash/sdk/prepare_arrival_server.py /hlsdk
python3 mmo/xash/sdk/prepare_shift_server.py /hlsdk
python3 mmo/xash/sdk/prepare_standalone_server.py /hlsdk
python3 mmo/xash/sdk/prepare_client.py /hlsdk
cd /hlsdk
emconfigure ./waf configure --emscripten -T release
emmake ./waf build --targets client,server -j4
```

Then rebuild the internal candidate from the verified old distribution, with
`--native-sdk-build /hlsdk/build` added to the lab builder. The exact new
native gate binaries are built locally from pinned source; neither SDK nor
generated binaries enter the game GitHub repo. The game remains singleplayer,
and the native gate command is restricted to the specifically named story map
and door. Test the gate collision before decision and opening after a durably
committed domain decision, then traverse and complete the actual route.

### Optional Shift art cast (internal R3 candidate)
Serve a verified original Atelier distribution locally (only authorized
editor assets). Copy the current npc-appearance.js to assets/v10 and freshly
bundled model-export.js to xash/runtime in this independent bake directory.
Run from repository root with HIVE_SHIFT_CAST=1, HIVE_AVATAR_OUTPUT set to a
fresh directory, HIVE_ASSET_URL set to the local /xash/?solo=1&campaign=1,
and CHROMIUM_PATH pointing at the installed headless browser:
node mmo/xash/build_campaign_avatars.mjs
The output includes the player and seven NPC Studio v10 MDLs and manifest (hashes checked at
runtime). Pass --art --cast-dir <output> to build_shift_lab.py. Test using
?shift-story=1&art-pass=1&cast=1&npc=1, not a published entry point.

### Lossless Shift material transport (R5.03 experimental)
`build_shift_lab.py --art` also builds `xash/shift/materials/textures.zip`
from the exact verified generated 34 runtime TGA textures. Individual TGA
records remain in the full inventory. Opt in with `integrity=1&pack=1`;
the loader verifies transport SHA, bounded ZIP membership/individual decoded
size + SHA before mounting byte-identical data, no normal-map reduction.
`node --test mmo/xash/check_shift_material_pack.mjs` exercises corruption,
extra/missing entries and exact decode. The individual path remains default
until measured browser acceptance. `HIVE_PACK=1 HIVE_NETWORK_MODE=50Mbps`
with `check_shift_integrity_browser.mjs` compares actual resource bytes and
stage timings; no hardware-performance claim.
