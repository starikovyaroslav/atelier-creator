# P1 renderer candidate (experimental; no replacement of the stable runtime)

Source: https://github.com/x8BitRain/xash3d-fwgs at
`592e3e60d0b6ade50b2b71beb1aa93b2eddb00f4` (GPLv3 engine fork). The patch
is a delta against that exact revision; original notices and applicable
GPL obligations remain. The pinned WebXash binary remains the default.

1. Clone the source, checkout the exact commit; initialize the required
   submodules (including recursive dependencies): library_suffix, mainui,
   extras/xash-extras, libbacktrace/libbacktrace, bzip2/bzip2, opus/opus,
   libogg/libogg, vorbis/vorbis-src, opusfile/opusfile, mbedtls/mbedtls.
2. Activate Emscripten 4.0.23 and run `bash mmo/xash/renderer/build_candidate.sh /path/to/xash3d-fwgs /path/to/local/libref_webgl2.wasm`.
3. Generate the original Material & Space Lab with build_material_lab.py,
   prepare the baseline runtime and custom SDK as documented in the parent README.
4. Pack an isolated candidate with build_solo_site.py --include-lab
   --renderer-candidate /path/to/local/libref_webgl2.wasm --output /new/dist.
   Serve locally; verify with check_production_browser.mjs (HIVE_P1_MODE=normals).
   Keep the existing stable runtime unmodified. Do not distribute SDK/demo assets.

Scope: world BSP textures under `materials/maps/hive_.../*.tga` with an
optional `_normal.tga` companion; skip luma and normal companions themselves.
The WebGL2 shader derives a tangent frame from world-position/UV derivatives,
samples its normal texture and modulates the pre-existing diffuse/lightmap
with a differential Lambert term for up to four actual native dynamic lights.
No normal asset or no active lights -> ordinary diffuse/lightmap fallback.
Temporary texture unit binding is restored after draw. This is a bounded
**normal mapping prototype, not PBR**. Studio/MDL, translucent/brush entity
normals, roughness/metalness, baked directional normal response and selection
of the most relevant lights beyond four remain separate tasks. Verify release
hardware and repeated map loads; do not ship this proof as a production renderer
until those gates pass.
