# Arrakis R2 — isolated original asset + native scene candidate

Base: V32 exact standalone source e629b6e0f6ee1fc37ccf967a80e60e4f65d2cec9, manifest dc4c2ce8b5d49e0a6684c9c4f4df27def74dd354743b121e27cf08e4efdc7746, native map a21d4582ea4dc828f83ed7db6a48016c6dfd47ec5c50e454ee9f928997cf5a53. No imported franchise, film, game, photo, model, music or audio asset. Creature/skin/mouth, dunes/rock authored parametrically and packaged as native MDL/BSP. Source textures and normal maps are source art, not proof of dynamic native normal mapping; the old engine's embedded palette and lightmaps are deliberately preserved except the two embedded texture pixel/palette blocks. Exact all geometry/clipnodes/models/visibility/entities/lightmap lumps remain unchanged.

## Reproduction

```
python build_worm_r2.py generated
python materials_r2.py BASE/xash/worlds/arrakis/basin/arrakis_basin.bsp generated
python check_worm_native.py generated
node check_worm_scene.mjs ABSOLUTE_SOURCE/mmo/xash/view/arrakis-worm-scene.mjs generated/manifest.json
# Overlay only source files in mmo/xash/view: arrakis-air.mjs, arrakis-layout.json, arrakis-runtime.mjs, arrakis-worm-scene.mjs
# Bundle against exact V32 source using pinned esbuild (loader only):
node_modules/.bin/esbuild mmo/xash/view/loader.mjs --bundle --format=esm --platform=browser --outfile=mmo/xash/view/runtime/hive.js --log-level=error
python stage_arrakis_r2.py BASE OUT generated SOURCE/mmo/xash/view/runtime/hive.js
```

MDL: one rigid native root, body 1,520 tris / 194,728B, head 6,092 tris / 542,124B, 43 separately curved tapered teeth, 3-lobed irregular hood, two recessed rows, dark throat cap, contiguous ring collars with 1.25m overlap at straight pose. Native reader proof validates all 7,612 faces, UV/vertex indices, unit normals, exact bounds, no degenerate faces or wrong winding. Scene all 12 slots; world-space transformed AABB corners remain >=1.48m inside sand boundary, peak mouth dot 0.900 to protected viewpoint, head height 19.22m, readable mouth 1.325s (25ms samples), spacing 4.18–4.25m. Actual narrow creature visual acceptance: native front/crest/dive screenshots, real mouth silhouette and two dental rows readable, body arcing above the dunes and dust visible. Terrain architecture and sky remain basic; foreground rock pattern repetitive; no full environment polish claim. Air pass adds projected localized contacts over native existing dust, no full-screen blur, no true refractive heat haze; reduced-motion disables added pass and retains fixed camera. Six task route, water economy, saves, both skip/complete and decisions unchanged. Both fresh actual QA routes pass through the normal root link, six physical interactions each, no injected game state; independent synthetic sentinel only for Hive save isolation. Shade/community complete scene: 12 segments, 526 camera samples, native dust + 36 projected particles peak; direct/expedition skip with reduced motion: 3 segments, 166 samples, native dust present but projected pass disabled. Both final water=1 and exact real reload; settings/map/reset also verified on skip route. Native BSP and both MDLs fetched at exact byte sizes; zero JavaScript, external or WebSocket errors. See native-release.proof.json and both actual receipts. Python NumPy 2.3.5 / Pillow 13.0.0; normal build entry `build_arrakis_worm.mjs` regenerates exact three native outputs. The texture patch accepts the exact old BSP; base map geometry compiler remains the existing path.
