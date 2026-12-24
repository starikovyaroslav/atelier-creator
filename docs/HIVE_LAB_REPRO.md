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
