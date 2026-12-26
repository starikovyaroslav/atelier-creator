# R14 — Shift VII signal gallery and accessible interaction

Focused development increment for the primary Hive story, not an AAA completion claim. V54 accepted base; R14 V1 visually accepted and native signal puzzle passed, but held because browser modal Tab escaped after the last control. V2 document listener held (actual loader window capture preempted it). V3 preserves all art and routes explicit forward/reverse wrap through the existing Shift runtime handleKey window-capture delegation.

Original Blender architecture: overhead arches/rails, wall inspection bays and signal gantry. Editable packed .blend includes original iron, bronze, ceramic and lens materials and UVs; native Studio export uses albedo only. Existing service pipe overlays in slots 19/20 replaced and one previously unused static slot 7 occupied. Tiny lens at existing light is decorative and non-solid. Exactly 17 original outer wall faces receive local material remap; UV, clip hulls, entities, gate, visibility, world models and old native lightmaps remain exact. Existing chapter light accents are reused while in the service gallery; exact original values restored on leaving. No new combat, teleport, invented trace, audio or reward.

Dialogue side placement leaves speaker visible, with independently scrolling body, pinned title and close and scoped modal keyboard handling. Workbench hides busy HUD only while open and retains original genuine native signal/test/confirmation.

Photographic mineral sources: the previously pinned Poly Haven CC0 material photos in ../arrakis-r11/photos (clay_plaster_diffuse.jpg and worn_rock_natural_01_diffuse.jpg); see that directory's source provenance. No franchise model or texture replication.

## Rebuild

Run from mmo/xash/art-pipeline/shift-r14, where existing V54 standalone supplies old xash/shift/hive_shift_vii_art.bsp (SHA 5be9382abb226fa371c1b93e5c90207543e2f2390f3d5b2e87bb38cf524f579b). Python NumPy/Pillow/SciPy, Blender headless 4.5. No external game archive.

```bash
mkdir -p fresh/{materials,kit,service-kit}
python build_service_wall_material.py --photos ../arrakis-r11/photos --out fresh/materials
python remap_service_wall_faces.py --base /path/V54/xash/shift/hive_shift_vii_art.bsp --material fresh/materials/R14_WALL.miptex --out fresh/hive_shift_vii_art.bsp --proof fresh/service-wall-remap.proof.json
python build_service_kit_material.py --photos ../arrakis-r11/photos --out fresh/kit
python check_service_overhead_reach.py --bsp fresh/hive_shift_vii_art.bsp --out fresh/kit/service-overhead-reach.proof.json
blender -b -t 1 --python build_service_kit_blender.py -- "$(pwd)/fresh/kit"
python check_service_kit_fit.py --bsp fresh/hive_shift_vii_art.bsp --kit fresh/kit --proof fresh/kit/service-kit-fit.proof.json
python build_service_kit_native.py --assets fresh/kit --writer ../arrakis-r2 --out fresh/service-kit
```

Conservative sampled native support graph: 105,605 arcs, highest connected centre 165.03 units. Substantial structures are inside the old blocked margin or above 252 units (support +49u jump margin +36u head). This is not an exhaustive arbitrary trick/bunnyhop coverage claim. Existing collision is byte-identical. Independent fresh build reproduced 31/31 checked asset bytes including evaluated Blender NPZ and native MDLs/materials/BSP; independently saved .blend metadata excluded from byte comparison.

From repository root, rebuild browser source using pinned esbuild and existing `node mmo/xash/bundle_runtime.mjs`, then layer exact source assets over V54:

```bash
python mmo/xash/art-pipeline/shift-r14/stage_shift_r14.py --base /path/V54 --asset-root mmo/xash/art-pipeline/shift-r14/assets --runtime mmo/xash/view/runtime/hive.js --css mmo/xash/view/campaign.css --out /path/candidate --production-manifest-dir mmo/xash
```

Verifies exact base manifest, replacement hashes, full production+lab inventories, 524 physical files and 245 nested declarations. V3 candidate manifest f8f466c01ec5551a543bf58bb69aa00ad6007c5e41b1dfb2f3dc5ba614edaeb1; runtime 764a97aa9cd374ce6b12210aca15f60ea3c16ecdbde22ed4a18a33d425c67e3f. Final checked release finalized separately after genuine native QA; staging does not mutate source or Git.

Actual normal first-person root entry, natural intro, scene architecture and signal route are checked with normal gameplay, not mocked renders. Older coarse native visuals, other areas and wider animation/lighting polish remain.

### Actual V3 result and known limitation

Uninterrupted normal legal shift: seven durable events (accept, engineer access, actual counter signal, countercopy, legal decision, ration, exit) and exact raw save restore; native gate and paid ration restored. Both legal and ration scenes complete without moving the hull. All 48 actual Tab/Shift+Tab events stayed within the relevant active modal; Rem and counter B×2 selected with Enter; Esc and wrong A×1 leave durable ledger unchanged. All eight viewport bounds and fourteen exact resource receipts across new game/reload passed, including native HIVE_NORMAL_LOADED R14_WALL_normal.tga. Genuine jump 36.03→80.78→36.03u and held crouch 18.03u/eye12, rise 36.03u/eye28. The service zone accent telemetry briefly switched to original during two airborne samples and then restored service lighting on landing. R15 should latch service zone lighting across ordinary jumps; no screenshot measured the visibility of this transient. This is a separately tracked residual, not a claimed perfected scene.
