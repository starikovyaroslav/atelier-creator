# Lossless material transport (V59)

The private Site limit is 256 MiB of expanded files, not the upload archive. The original V59 release exceeds it; this delivery changes only transport, not artwork or game worlds. Five world-specific deterministic ZIPs preserve every original TGA byte. The optional legacy atelier stays physically intact. Normal, integrity and material/normal diagnostic modes retain their original logical paths. Native FS receives the same original TGA bytes, and verifies every mounted member before engine launch.

## Reproduction

1. Start from the immutable, checked V59 standalone stage (source `ebf161a08083187eb9d767a13034cf13af3409b7`, manifest SHA-256 `4377ccc843656858db07a5626126146f7cb2ca9876d0e4910caa818a0c8baffc`). Do not mutate it.
2. Build the canonical `mmo/xash/view` runtime using the existing esbuild build script with `material-transport.mjs` and `loader.mjs` from this commit.
3. Run `python prepare_transport.py --base <checked-dist> --out <new-dist> --runtime <built-hive.js>` with Python stdlib zlib. The builder checks source pinning and byte equality for all decoded entries, creates sorted deterministic archives, and regenerates physical and internal nested inventories. The root proof verifies physical/archive and decoded logical SHA independently.
4. Run `python production_manifest.py <new-dist> --verify` (see `--help` for exact arguments). `production_manifest.py` also accepts old unoptimized distributions, and never treats an absent physical file as present except a verified member of an explicitly allowed transport archive.
5. Run `HIVE_SOURCE=<checkout> HIVE_BASE=<checked-dist> HIVE_STAGE=<new-dist> HIVE_PROOF=<proof.json> node test_material_transport.mjs` against the original and optimized stages and the actual browser smoke against the optimized stage. The local historical harness paths can be adjusted for a new checkout, but not the candidate inventory/hash.

The archive transport has a closed set of groups and prefixes, basename-only `.tga` entries, per-file, compressed, expanded and total limits; inventory/version SHA for archives and exact logical SHA for each decoded and mounted member are mandatory. Requests fetch only the current world's needed groups and decode only requested members. No direct fetch of removed TGAs, no external services or audio additions. An original non-packed distribution still loads through the previous direct asset route.

Transport changes need a separate actual normal-world smoke: Shift, Atrium story, Arrakis + sky, lab, integrity/pack, disabled normals/materials and visible transient retry. Story/gameplay assets are unchanged, so this does not replace the deeper prior V59 narrative QA.

## Actual release scope

Actual normal Shift, Shift `integrity=1&pack=1`, Atrium story and Arrakis each passed on the exact packed stage, with verified bytes mounted into native FS and genuine normal movement in all three main worlds. The bounded developer-only materials laboratory was not released as a repaired standalone feature: its original V59 default loader depends on an external demo and attempted local bootstrap/server experiments still lacked native readiness. Those experimental changes were **not included** in this release. All lab material members are exact offline; the V59 diagnostic path is unchanged, and no external demo/audio was fetched for QA. Bare Atrium developer profiling was not represented as verified. Main story routes and all world assets remain intact.
