# Native campaign authoring checkpoint (P4/P5)

P4 character contract (v4 save): four backgrounds give one starting
specialization, 25 earned XP yields one training point, skills capped
at rank 3. Existing v1–v3 arrivals migrate without changing earned
permit credits or inventing receipts. In the Atrium, each specialization
changes an actual traced interaction: a signed registry copy, the worker
cooperates with a second copy, close inspection of the seal, or an
alternative independent archive diagnostic. Baseline routes remain
open. Domain tests cover both base paths, all alternatives, blocked
traces, invalid choices, award idempotency and forged saves.

The next world state in `hive-campaign-state.mjs` imports a complete
v4 prologue, then uses a replayed history (no duplicated reward fields)
for Dues, Voices, Price of Order and the epilogue. Eighteen distinct
combinations of three/six branch decisions pass domain replay. No
chapter transition is yet exposed in the deployed UI; this is the data
contract for the actual next native map, not a claim of P5 completion.

The first new sealed map, Warehouse / Dues, is authored in
`view/tithe-layout.json` and `build_tithe.py`. It has a vaulted central
nave, two storage bays, solid crate/ledger foundations, a 3 m upper deck
with native stairs, six interaction anchors and five resident slots.
Build with the verified original Atrium texture manifest and pinned
VHLT binaries:

```bash
python3 mmo/xash/build_tithe.py --output mmo/xash/.build/tithe \
 --materials path/to/verified/atrium/materials --tools path/to/vhlt/bin
```

VHLT CSG/BSP/VIS/RAD succeeded, BSP v30 has 934 faces, no leak file.
Actual in-engine navigation, object trace, dialogue/choice effects and
next-zone transition remain to be integrated/tested. Other chapters'
maps and art, narrative staging and end scenes remain open.

Next: complete P4 native four-skill checks, hook the generic native
campaign chapter adapter and Tithe map to the existing prologue.
Make the old Atrium completed save continue into Tithe after explicit
player action. Keep old saves and independent Arrakis slots separate.
