# R36 — After Shift / residential district
Original Blender-authored epilogue art for the native Hive campaign. The same
geometry and immutable verdict-specific model pair are used by both genuine
legacy and Shift-continuation campaigns. No native BSP, collision, camera,
quest/domain/reducer, NPC skeleton, or Arrakis asset changes.

## Reproduce
- Blender 4.3.2, Python 3 with numpy/Pillow; DejaVuSans-Bold for original
  typography in the procedural atlas. All images here are original procedural
  RGB art, no third-party imagery or model imports. The six synchronized
  optical pane textures are a sealed display, not new playable city geometry.
- `kit/AfterShift.blend` is the editable original scene with packed image
  textures; `kit/*.npz` contain evaluated mesh positions/normals/UV/materials
  used by the deterministic native MDL writer.
- `python3 mmo/xash/build_epilogue_r36.py` exports the authored evaluated
  source into `mmo/xash/.build/chapters/epilogue/r36-district`.
- `python3 mmo/xash/build_epilogue_r36.py --regenerate-blender` first rebuilds
  all original textures and editable/evaluated Blender geometry in an isolated
  temporary directory, then writes the same native reviewed bytes.
- The exact approved asset manifest is SHA-256
  `dde629eee6a54c661ce5b15850d89782547351ccccf48e542d4aed5c26011ab6`.
  Packaging checks all 20 files and the exact native epilogue BSP
  `e12ec03569d11525c42d7ecb7703dae2d9822810cb68b37170c67a0c82e74294`.
  Generated native files and game builds are deliberately not tracked here.
- The asset loader chooses 16 dynamic slots from the actual persisted verdict;
  existing 4 chapter lights remain and 4 additional local practical lights
  stay within the native 8-lease / nearest-4 budget. All existing routes and
  game history logic remain exactly the same. No new interactions or saves.
- Low accessible wall/floor skins and films conform to existing support within
  14.99 mm. Measured normal movement and crouch-jump boundaries plus conservative
  pose interpolation found no unsupported high-volume contact; this is not proof
  of every possible trick. Actual narrative proof is summarized separately. This is a focused
  native-era art and consequence upgrade, not a full AAA or engine overhaul.
