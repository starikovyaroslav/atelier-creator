# Hive production package integrity (P3.1)

Build the distribution from the pinned source as described in the
roadmap, with a clean tracked working tree. The production packer emits
`hive-build-manifest.json` at the distribution root. It records the Git
baseline, toolchain revisions, sorted SHA-256 and size for each exact
file, counts and total bytes, and verifies declared model/material
hashes in nested manifests. The manifest excludes itself to avoid a
recursive digest. No timestamp makes identical inputs deterministic.

Verify the exact distribution before packaging, after checkout recovery,
and after publishing from a fresh source checkout:

```bash
python3 mmo/xash/production_manifest.py path/to/dist --verify
python3 mmo/xash/test_production_manifest.py
```

The checker rejects archive files except the existing hash-pinned
engine extras, hidden files, symlinks, missing required resources,
path traversal and changed bytes. It does not publish an external demo
archive or claim legal clearance for the runtime. Original art entries
without their own hashes are still included in the complete inventory.
The manifest proves byte identity, **not** bit-for-bit reproducible
VHLT lighting or authorship of every dependency. For release promotion,
rebuild content from source and separately verify playability; do not
regenerate a manifest to conceal a changed bundle.

Temporary compatibility path: the current private WASM build still
uses an externally fetched Uplink demo fixture for initialization.
Do not ship the fixture. Next P3 spike is an original minimal game
directory and no-combat server/client boot path, with requests and
precache audited; retain the existing preview until it passes.
