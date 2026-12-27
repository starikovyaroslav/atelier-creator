# R35 · Рубеж водосбора (V2)

Original Blender-authored water-collection landmark, directional stone/bronze inlay and native-conforming desert surface art for Arrakis. This is presentation only: no BSP, player physics, worm model/path/pitch, camera, narrative, save schema, or engine changes. The first prototype had solid-looking storm gauges and raised dunes beyond the observation parapet, but ordinary crouch-jumping could reach them. V2 keeps that native traversal intact: five landscape model slots follow exact native rendered faces with at most 14 mm surface displacement, parapet accents at most 12 mm, and four storm-gauge motifs relocated to the existing isolated condenser roof. The original twin towers and all 550 floor-inlay triangles remain unchanged.

All new 3D geometry, UVs and texturing were originally authored using Blender 4.3.2 and deterministic procedural color-map generation. No third-party model, image, font, music or audio assets are included. `kit/Watershed.blend` is editable; the numeric arrays retain the evaluated Blender positions, normals, UVs and material assignments. `art/` contains the original 13 maps and five continuous world-coordinate surface atlases. These original assets follow the repository's applicable licensing/ownership.

## Production export

From the repository root, run `python3 mmo/xash/build_arrakis_r35.py`. It exports the eight exact reviewed Studio v10 model files and manifest into `mmo/xash/.build/arrakis/watershed/` (or `ARRAKIS_R35_OUT`), validates every byte and does not commit generated models. The existing `build_solo_site.py --include-campaign-worlds` packages only the reviewed declared file set.

## Full Blender reauthoring

From this directory, place the exact existing native Arrakis BSP in `work/arrakis_basin.bsp` (SHA-256 `d9b7b769581ec0e0946cbd37a5c141f5fe61074606277d03d6b36d4625eda33a`; do not commit a second BSP). Run:

```
python3 tools/native_skin_source.py
python3 tools/materials.py
python3 tools/materials_skin.py
blender -b --factory-startup --python-exit-code 1 -P tools/build_blender.py
```

The source face extractor uses the actual native BSP polygon planes, rejects insufficient support, and writes the deterministic source-face input for Blender. For normal production export the evaluated arrays are sufficient; full reauthoring requires Blender, NumPy and Pillow. Editing the Blender model or generated maps requires re-export, fresh stage verification, native collision/route/art review and an explicit new reviewed manifest hash, rather than silently relaxing the package checks.
