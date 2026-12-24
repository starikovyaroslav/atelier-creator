# E1 optional renderer comparison — not migration
Owner's explicit atmosphere reference is still visually beyond tested native
Xash reference scene. This isolated spike uses Babylon.js 8.34.0 pinned from
npm (no CDN/runtime external resource calls); preserves the same verified
authored BSP geometry, texture pixels and normal maps, actual seven Studio
v10 actor meshes and original pose channels, six hero props, imported light
positions, camera at native eye x=0,y=64.03,z=-547.47 in GoldSrc units. CPU
single-bone skinning is explicit, not an optimized production skeleton.
Native BSP and original MDL sha verified; source exporter uses no external
game assets. Same actor brain; comparator E only inspects close mesh, no
story reward ledger or migration. PBR/dynamic shadow/SSAO/fog and original
steam sprite are implementation differences to evaluate; visual parity
before further art, not guaranteed physically based fidelity. Software GPU
benchmark is only comparative exploration; real desktop GPU remains open.

Build from authorized local native candidate:
- npm ci in this directory (pinned dependency, no asset fetch).
- python3 mmo/xash/e1-spike/export_reference.py /qa-candidate /spike/assets
- esbuild mmo/xash/e1-spike/view.mjs --bundle --format=esm --outfile=/spike/view.js
- copy index.html and local node_modules/babylonjs/babylon.js to /spike
- serve locally and run check_e1_spike_browser.mjs at the same viewport
  and device profile as check_shift_reference_bench.mjs. Capture actual
  frames and p95. No external publication or changes to stable route.
