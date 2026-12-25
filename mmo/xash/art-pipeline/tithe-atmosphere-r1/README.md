# Десятина — грузовой храм, арт-ревизия R1

Original warehouse architecture built over the existing Tithe physical layout: warm A-17/cool Б-04 work bays, dark metal/stone surfaces, mounted crane spans and tracks, large original signs, framed ledger and sealed freight lift, observation fascia. No new physical brush planes, no quest/runtime/role changes; no sound or copied game assets. The thirteen TT_ embedded surfaces/signs are audited by static proof. Existing DejaVu font license remains in the project.

Source: `mmo/xash/build_tithe.py --atmosphere`, `mmo/xash/tithe_atmosphere.py`; old no-flag mode intentionally retains the baseline for comparison. Regenerate with the existing Atrium materials using `python mmo/xash/build_tithe.py --output /path/to/build --materials /path/to/materials --atmosphere`; exact pinned VHLT FreeSlave `13b83f91d093ef146a9a78834578994d85f99d96` build from the output directory used:

```
hlcsg -threads 2 -wadinclude tithe.wad hive_tithe.map
hlbsp -threads 2 hive_tithe.map
hlvis -threads 2 -full hive_tithe.map
hlrad -threads 2 -extra hive_tithe.map
```

The exact compiled BSP and generated map/WAD and earlier physical baseline map are included in this folder. 1,099,175 sampled native hull comparisons, 0 differences, 606 physical source plane strings exact; no new clips, exact spawn and state models. The static proof was against V27; its prior BSP is byte-identical in V29, and the exact rebased candidate changes only the Tithe BSP and two inventory manifests. Native route evidence and art review are in `native-release.proof.json`. Main route acceptance does not claim optional upper observation deck actual art: the first physical stair approach was blocked at the side of the existing stair, so those views were not obtained; the fresh negotiated main route did not take that optional detour. The other five real artwork views were obtained and reviewed. All three native main Tithe routes separately pass their full fresh action sequences and reload.
