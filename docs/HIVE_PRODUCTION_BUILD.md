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

## Experimental original-data bootstrap

The isolated `?atrium=1&story=1&standalone=1` branch constructs an
original game directory from authored engine config/delta definitions,
small debug glyph bitmap, and the existing original Atelier NPC model
converted to a player model. It does not use the Uplink archive.
`sdk/prepare_standalone_server.py` opts out of the stock combat resource
precaches only on the marked single-player Atrium map; normal server
initialization is untouched. It adds no combat systems or new audio.

Status: **experimental, not yet a verified startup**. The private
production v12 candidate still uses its previously tested fallback.
The direct smoke blocks every non-local URL and expects the native
marker, arrival ready state, zero page errors and zero external
requests:

```bash
node --test mmo/xash/check_standalone_contract.mjs
python3 mmo/xash/build_bootstrap_font.py DIST/xash/bootstrap
# Build the pinned custom arrival SDK server after applying both
# prepare_arrival_server.py and prepare_standalone_server.py.
HIVE_SOLO_URL=http://127.0.0.1:18797/ node mmo/xash/check_standalone_bootstrap.mjs
```

Resolve native loader/precache/delta differences from observable logs.
Do not promote the branch to the default launch or mark P3 autonomous
startup passed until the original-data smoke and both complete story
replays pass. SDK license review remains a separate blocker for public
or commercial distribution.

## Original launch now proven, full replays required

The initial smoke reached the native map/server but the old SDK bailed
at HUD initialization because its mandatory numeric sprite index was
empty. The authored tiny debug font now includes a numeric IDSP atlas
and dormant compatibility entries; they are not a gameplay HUD (the
web HUD is authoritative). Corrected the footsteps CVar and the
first-frame cinematic clock initialization. Probe 5 passed native
startup, nine resident models, moving/landed lift delta 162, 46 camera
samples, and zero external requests or JS errors. The story is now
configured to use the original path by default; legacy fallback is
explicit `standalone=0` only. Full native legal/witness routes with
all external requests blocked must pass before deployment.

A story package requires the patched original-data server and builds
the original font atlas automatically. Other isolated legacy lab/solo
modes may still require the old data path; do not include any game
archive in hosting.
