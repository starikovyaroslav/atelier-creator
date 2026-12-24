# R7–R8 expansion design (pre-production; wait for R6 gate)
The current Shift VII vertical slice is the acceptance template. Do not
replicate its temporary forms into four identical chapters. Preserve native
controls, player hull and audited interaction. No combat/multiplayer.
This design is preparation only; expansion implementation follows the
approved R6 gate and the technical engine decision. User's industrial-
cathedral / Darktide references remain the art direction, not imported art.

## R7 — consequence chain in the Hive

| Chapter | Distinct playable loop | Two independent routes | Consequential payoff |
|---|---|---|---|
| Десятина | Freight balance: inspect seal, physically collect crates and compare capacity/weight at an actual scale; place a verified invoice on a ledger stand. | A documentary path reconciles two cargo labels and ledger; a witness/material path measures load and hears Sari's independent account. Optional skill accelerates reading, never fabricates a measurement. | Official report, negotiated correction, or ration redistribution actually changes allocated stock and Sari's position/access. |
| Вокс | Signal tracing: inspect dead conduit, locate channel, set actual panel routing and verify visible live indicator. Recover without resource grind. | Check local relay and replace/seat a spare module; alternatively route through auxiliary node with its own verified fault check. | Different lights/status on physical switchboards and different report source at council. |
| Совет | Physical evidence table: present 3 sources, choose coalition based on earned facts. No hidden dice and no terminal quiz. | Administrative stock proof / resident testimony / balanced compromise, each requires earned prerequisites, no single dominant reward. | Three distinct visibly staged results, altered NPC confidence and allocation; preserve previous consequences and remember witness credibility. |
| Эпилог | Return to a changed district: physically observe visible route, doors light, crate placement and residents, optional dialogue. | Return through administrative or residential passage according to prior route, both safe and reachable. | Player can describe observed changes before reading final summary. World reflects the decision without a text-only score screen. |

### Data flow
- New continuation must consume a *completed* validated Shift save, not forge
  an old Arrival v4 snapshot. Keep old Hive campaign version 1 unchanged;
  introduce a versioned prologue discriminant (legacy Arrival vs actual
  Shift provenance), replay every event, never award again at transition.
- Shift facts/credits/XP/reputation/optional knowledge and chosen origin remain
  actual earned state, no copying unseen evidence into later chapters.
  Translate only explicit semantics and preserve the original snapshot for
  export/rollback. A missing persona means generic identity with no invented
  skill; establish approved default handling before release.
- Across chapters use stable target IDs, native trace authorization, typed
  object proofs, action identity and idempotent rewards. Save per slot and
  verify replay across exits/reload, including old saves and two branches.
- R7 QA should test distinct physical outputs, blocked action before proof,
  safe retry, no reward on cinematic skip, no unexplained reset of stock.

## R8 — Arrakis as a separate world

The original lower Hive is oppression and bureaucracy; the open desert is
scale, silence, wind and conservation. A water decision must affect the
player's route and responsibility, not resemble the Hive's document quiz.

| Stage | Actual action & feedback | Guardrail |
|---|---|---|
| Camp | Count sealed water measures at the depot; inspect map and ask guide. Show two routes and their estimated cost. | First session has a guaranteed feasible return, no hidden timer draining water while browsing menus. |
| Rocky loop | Move via shade/shelter, verify condenser resource, spend a bounded measure to perform an action; gain a delayed tell of the worm. | Distinct longer safer path, physical cover, no duplicate water. |
| Open route | Cross exposed section toward rock island, observe heat/wind through visible effects, resource cost fixed by verified transition or recovery. | No combat, arbitrary deaths or unavoidable drain. Crouch/jump use native physics. |
| Lookout | From protected rock see the enormous worm, actual native camera/shadow/dust/ground motion. Original asset design and creature animation, not an image. | Player cannot be forced into lethal or inaccessible region; Skip changes neither resource nor decision. |
| Allocation | Return to condenser, choose community or expedition allocation, show actual inventory and route consequence. | Both decisions valid with earned minimum reserves, no false rewards or duplicate interaction. |
| Exit | Native exit after condition, save/reload and switch worlds. | Separate Arrakis save/slot; Hive progress unchanged. |

Art: silhouette first (dune crest, distant horizon, narrow rock/awning,
distinct industrial shelter), layered sand/stone surfaces and normal maps,
wind-blown particles bounded by performance. Worm needs organic tectonic
scale, coherent silhouette, surfacing animation, actual particles; audio
only original authorized Sound/user files, no fabricated soundscape.
R8.06 requires two real independent route captures, two resource outcomes,
completion and Skip, reload, low/high settings, genuine human playtime.

### Preproduction continuation replay experiment
`design/shift-continuation-contract.mjs` is an isolated candidate shape,
not imported by gameplay, no storage/advance. It replays completed Shift
history, retains the exact original save, derives earned items/awards/XP/
credits/reputation/persona/known facts/optional knowledge and witnessed
memory into a v2 discriminant. Does not fabricate Arrival v4 facts. A null
origin remains unspecified persona; old unobserved Shift histories require
explicit migration policy rather than silently gaining witness credit.
Observed means consistent recorded observation, not cryptographic proof or
anti-cheat. Test strict replay with actual independently saved native
cinematic witness/legal reports; older non-NPC native history is deliberately
not strict-observed, even if its actual route was valid. Three unit cases plus
two actual report replays pass. Live continuation design still awaits R6.

### R8 preproduction resource graph
`design/arrakis-expedition-contract.mjs` models two distinct route edges
(shade via rock/condenser vs two exposed crossings via protected island),
three starting measures, explicit crossing debits only, once-only condenser,
conserved allocation and protected exit. Before either allocation, edge
validation preserves the minimum water for a safe return plus one measure
to allocate. Post-allocation both shelter/exit routes remain free. Can never
strand the player through a repeated direct crossing; no passive depletion.
Three unit tests cover four route/outcome combinations, allocation/collection
idempotence, and reserve-safe repeat attempts. This is a design module, not
native travel or shipped gameplay. R8 map geometry and audited crossings
remain implementation work after R6.

### R7 dependency graph preproduction
`design/hive-expansion-contract.mjs` gives independent chapter decisions
(three freight outcomes, two relay solutions, three council outcomes),
upstream Shift consequence retained, epilogue requires three observations
and an eligible physical passage before departure. Pure design replay tests
all 36 combinations including both Shift endings, rejects early exits,
alternative/duplicate decisions and incomplete relay checks. This has no
runtime/storage integration or reward assignment; the future implementation
must attach actual physical object proofs and visible world consequences.
