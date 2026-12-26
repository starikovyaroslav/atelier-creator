# R19 V6 — Bounded stock-cabinet replacement; checked V60 archive core

R19 V5 source-only recovery (exact private archive SHA256
`db2c714a1813e14df14d8cabda32bca9b2d73b254e92673eb3c2da45bf9a3071`)
was first rebased onto accepted V59 (source ebf161a08083187eb9d767a13034cf13af3409b7).
The actual V59 baseline, 1280×720, made the old commode's physical plinth
and two upper archive cabinets clear. Removing these stock decorative models
while retaining their native clip support would leave ambiguous empty collision
volumes. V6 adds three original Blender sealed records furniture bodies inside
the exact original stock world bounds; no other R19 V5 geometry or material
changed.

Original stock model local geometry was read only to measure bounds. Both
MDLs have one root bone X rotation +90°, existing static placement yaw +90°.
World vertex is old anchor + (local z,local x,local y). All V6 new cabinet
vertices fit those exact predecessor min/max values; physical h1/h3 and source
floor/plinth support samples strictly pass. Lower uses three metal dossier
drawers; upper two have sealed doors, original drawers, distinctive enamel
green/burgundy, slot-specific dimensions, feet, cast handles, locks and side
louvres. All are original Blender mesh/material authoring, not stock model
copies. Existing V5 textures, exact 2,024 disjoint BSP face references,
R18's 4,689 refs, native physical hulls and movement, all hero/quest actors
and actual archive desk slot7 stay exact.

## Offline proof
- Native 12,968 evaluated triangles, 340 editable Blender objects;
  V5 7,100 triangles/normal/UV/material arrays exact prefix in all three groups;
  +5,868 triangles / +141 cabinet objects only.
- 527,350 old-hull surface samples, 387,731 visible; no standing or crouching
  native hull-margin violations, no unsupported source backing.
- All decoded native positions/normals/77,808 UV checks exact within native
  float tolerance. The three model-specific descriptor texture names remain
  globally unique; indexed palettes unchanged by descriptor naming.
- Source-only geometry and material sheet `R19-source-diagnostic.png`, and
  `R19-v6-cabinet-assets-diagnostic.png` are CPU projections of exact source
  and indexed native material; **not gameplay**.

## Accepted V60 actual evidence

Exact source parent `fd4895c87ad378e53a2cac8f57ad6d852be3ffd5`, production sharded candidate manifest `66ad44c7e2e6bf0518b4154e9bf2276f6db02bc82f3438102395ef364302523d`. New art is bounded western records approach, staircase and upper archive on exact prior collision/lightmap geometry; this is not a full visual overhaul. Four genuine eye-level matched 1280×720 views accepted, normal native stair ascent both parent and candidate, two native jump/crouch checks, unchanged archive hero slot7 plus genuine two-step archive object interaction.

All seven legal events were actually played on this exact candidate across three ordinary sessions: `accept`, `read-rule`, `inspect-seal`, `archive-copy`, `legal`, `ration`, `exit`. Native player observations and exact prefix preserved through visible normal Save-slot import. The final normal reload restored the entire save byte-equivalent; both native consequence scenes completed. 92/92 native Shift materials SHA verified (78,647,248 bytes) with profile and both shard receipts on initial and final reload; zero JS/external/socket errors. This is **split legal journey**, not an uninterrupted run; descent was not completed in the earlier QA guidance (strict yaw controller failure, not evidence of new collision). Original standing/crouching physical hull bytes and static supports remain exact. Failure traces preserved under proof.

Production native BSP `materials/hive_shift_vii_art.bsp` SHA256 `1083bbbe12f80fd43a246a45ff81745a250ed0cae36a7ed53b1ba2e7b46d07d4`; `kit/records-gallery.blend`, PNG color/normal textures, NPZ native exports, exact three MDLs, MIP/TGA source assets retained. `source/` contains original editable Blender scripts and reproducible native remap. `transport-integration/prepare_r19_shards.py` records exact offline composition on the existing accepted transport shard writer; it expects local staged paths as documented in the file, and never independently optimizes other archives. Final 416 physical files/251 nested/173 logical, 92 Shift, four other archive bytes exact, provider max file 20,601,878 B, expanded217,143,996 B before final metadata seal. User-facing screenshots are private retained deliverables, not source blobs. No full site bundle, music/audio, external franchise art, stale held candidate BSP or runtime bundle committed.
