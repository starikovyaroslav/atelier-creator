# Vertical slice acceptance · R5/R6
This sheet is the release and expansion gate. Automated native tests are not
human playtests. Private stable v16 remains unchanged until accepted or an
explicit owner decision redefines the gate. Do not conflate a menu illustration
with gameplay. No multiplayer/combat. No engine migration without approval.

## Technical matrix
| Test | Required evidence | Current |
|---|---|---|
| Reference world routes | three real native walkthroughs, physical gates/stairs, item ledger and reload | ref v2 three routes verified, both living cinematic endings/transition and reduced mode verified; V3b geometry revalidation pending |
| R3 reference atmosphere | matched native 3-zone captures; owner reference quality, material/FX legibility | ref v2 functional, visual gap remains; native V3b candidate compiled; matched 3-zone captures pending |
| E1 GPU ceiling | identical camera/resolution, renderer vendor, actual GPU p95 <=25 ms at 1080, 1440 measured, start/heap | [!] user RTX 4060/comparable hardware not attached; native/Babylon 720p paired SwiftShader evidence recorded, no migration |
| Audio | original permitted environmental/voice/footstep assets, mixer and mute/subtitle test | [!] Sound plugin unavailable / no owner audio files; silent verified base |
| Save/UI | native continue/new, 3 isolated slots, export/import/rollback, focus, key rebind, text scale/contrast | actual native Continue/backup/rollback/rebind, three slots, export/import and two optional stories passed; cross-world readability test pending |
| Browser loading | cold/warm local, 50Mbps, 10Mbps; retry/context event; no lost save; actual resolution | actual unpacked 50/10 Mbps cold 24.3/56.1s, warm ~15.2s, hash/retry UI pass; packed candidate browser proof pending, targets unmet |
| Extended session | Chrome/Edge/Firefox desktop, 1080/1440, 30+ min, focus/fullscreen/resize, no crash, measured GPU/heap | [!] actual desktop hardware testing pending; 30-minute software soak prepared, not a desktop/GPU substitute |
| Release | fresh reproducible package SHA, source, access/rollback v16, accepted blockers | no new publication |

## R6.01 independent playtest script (10–25 min first session target; measure, not promise)
Invite at least three independent consenting testers **only after the owner
authorizes access and audience**, use an owner-approved private candidate.
No recordings or identity collection without opt-in. Ask them to play
normally on a computer, not follow a guide. Do not give quest solutions.
1. Open the build; report whether start/continue is clear, time to first
   native control, browser/OS/GPU/resolution, whether mouse lock and V are
   understood. Tester can stop at any time.
2. Start a new slot via any origin, without describing the quest. Observe
   whether player finds the registrar and understands the missing ration,
   chooses a social/technical/public approach and obtains evidence. Record
   time and friction; avoid coaching unless stuck >3 minutes, annotate help.
3. Reach actual choice, explain in their own words what each available choice
   means. Observe deliberate decision, actual world reaction, NPC behavior,
   skip/replay clarity, exit. Ask if they would try a second path and why.
4. Optional: open journal and one side story, change view or native input,
   pause/continue, return after reload. Note control conflict or lost save.
5. Rate atmosphere, readability, responsiveness and character plausibility
   independently; ask what single thing broke immersion. Open-ended comments,
   no leading comparison with Darktide. Then show actual matched captures and
   discuss target separately, never present concept art as gameplay.
Acceptance: 2/3 understand stake and reach first choice without coaching,
at least one wants alternate path; not a statistical guarantee. Fix all
critical/high findings and retest affected steps. No feedback fabricated
from automated tests. Record actual elapsed time and hardware. R6.04 remains
blocked until independent playtest and real GPU/audio gate or explicit owner
approval of revised limitations. R7/R8 production scaling follows R6,
preparatory designs only may proceed independently.
