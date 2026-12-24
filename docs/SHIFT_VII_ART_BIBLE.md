# R3 production direction — Shift VII: a monumental industrial bureaucracy

The player should recognize one oppressive, occupied society from a single
shot, not a motel corridor with sci-fi textures. The core visual identity is
the contrast of tremendous, old masonry and small, busy human labor. The
aesthetic is industrial-gothic space fantasy: high vertical ribs, foundry
steel, ceremonial registration and utilitarian signage. Original world assets
and emblems, never ripped Warhammer/Dune/Half-Life assets.

## Actual baseline and three hero cameras

Native greybox captures already exist from R1/R2, and their actual poses are
used for visual regression, not replaced by concepts:
1. **Arrival / registration:** entry looking down the plaza at the clerk and
   queue. Wide, level first-person at (0, 1.78, 15–24m, facing north). The
   current screenshot has usable vertical space and a small anonymous desk.
   Target: a monumental registration altar with human-scale service slots,
   layered buttresses, queue rails, civic insignia and warm window light.
2. **Public archive / elevated gallery:** at (-15, 4.78, 0.8m), upper stair
   landing looking east across the archive. Target: visible height change,
   rows of iron records, green/bronze archival lights, readable route markers.
3. **Service / ration:** at (14, 1.78, -3m) looking at the signal panel, then
   (-4, 1.78, -13.3m) looking at the distribution counter. Target: dense
   conduit, worn dark steel, cold control light with green/red functional
   indication; ration window reads warmer and more human-scaled.

For comparison capture identical native cameras at 1280x720 and 1920x1080,
same quality, no arbitrary post-processing or concept screenshot substitution.
Use player scale 36 native units per metre. Verify paths remain accessible:
clerk kiosk x ±2.4, z -0.8..0.2; side openings at z 7..11 and -5.2..-1.8;
stair x -16.4..-13.4; clear story gate x ±2.1; authored hero prop foundations.
Native BSP remains collision truth. No decoration obstructs existing validated
nav lanes or mandatory approach volumes.

## Palette and form language

- Soot basalt / ash masonry: #343832, #55584D, subtle olive mineral flecks.
- Blackened cold steel: #30393B / #456268, restrained orange oxidation.
- Registration metal / gilded trim: desaturated antique brass #977447,
  gilding on only important architectural edges.
- Signal and archive: amber #DCB16C, oxidized teal #75ADA2, valid green
  #73C991, error red #CB6A54. State colors used sparingly and semantically.
- Lighting: warm registration light, cold service aisles, quiet muted archive;
  dense black recesses with readable path and door edges, not flat overall
  darkness. Reserve emissive lamps and signs for spatial landmarks.

Architecture: vertical ribbed wall segments and decorative inset panels,
thick nested arch frames around the plaza, buttresses outside walking
clearance, overhead service conduits, distinct public and technical bays.
Break giant uninterrupted planes with layered trim and structural contrast.
Avoid excessively repetitive small greebles or every surface being rusted.

## Asset and runtime budget, first pass

| Category | Material / geometry | Budget |
|---|---|---|
| Main masonry | original basalt-v2 flat albedo + authored masonry/edge height | 1024² diffuse + 1024² normal |
| Structural steel | original steel-v2 albedo, controlled bolted bands and ribs | 1024² diffuse + normal |
| Floor | darker separate tile-grid height, wear at crossing | 512² diffuse + normal |
| Painted metal, brass, rail | controlled material variants, no uniform bare stone | 512² each diffuse + normal |
| Functional lights | texture and existing native luma, red/green changes only for actual state | 256–512² |
| Hero props | registration, service, ration: recessed trim, meaningful inscriptions, physical foundation | <= 2k triangles each initial model, <= 1 MB each |
| Dressing | original modular iron brackets, wall signage, default symbols, boxes and conduit | 15–30 repeated instances, cull per native distance |
| Cast | eight role silhouettes, readable cloth vs metal, same adult proportion; avoid faceless clone cast | <= 10k triangles per role, existing bounded MDL, texture/triangles validated |
| Detail LOD | reduce static details at distance; native BSP & actor collision/route unchanged | actual measured on real GPU at R5 |

Normal maps must be derived from explicitly authored height structures and
subtle substrate detail, with periodic boundaries. Do not advertise full
PBR or ray tracing: actual renderer is WebGL2 Xash extension, baked BSP
lighting and supported diffuse/normal/luma. Texture detail should be crisp
at the player-facing desk but architecture and lighting carry distant scene.
Material texture alone is not a finished scene. Build in an isolated
candidate; compare native before/after scenes and test all three routes
before replacing any release.

## Mood / new source inputs

Original generated flat material swatches `shift-basalt-v2.jpg` and
`shift-steel-v2.jpg`. Both produced by built-in image generation, 1024 square
JPEG conversion. Flat, even illumination, no lettering/franchise insignia,
no directional baked highlights. See art-source README for provenance.
These are working art source, not gameplay screenshots or finished geometry.

## Reference gate · 24 Dec 11:52 Nsk
Owner supplied two Warhammer/Darktide atmosphere frames. Interpret, do not
copy game assets or logos: dark industrial cathedral, ceiling cable bundles,
ribbed vents/metal floors, layered monumental architecture, warm task lights,
cold industrial shafts, haze in world space. Current R3 images are too sparse,
uniformly bright and stone-dominant. Before final R3 visual acceptance:
- At the same native eye-level camera, strong dark recesses and one/few
  dominant light pools, recognisable lit signage and silhouette.
- Metal deck/grating and pipe/duct silhouettes break up the stone box; dense
  overhead composition and recess frames, not clutter that breaks movement.
- Visible spatial steam and depth-tested light shafts (old engine
  approximations, no claim of physically correct volumetrics). FX toggle and
  bounded draws, no image overlays posing as game frames.
- Three actual native frames at 1080p (plaza/archives/service), compare to
  previous art pass and these atmosphere goals, disclose texture/geometry
  limitations and software renderer timings. Empty flat corridors fail gate.
- E1 benchmark and technical ceiling remain independent. A sincere match
  in atmosphere is attainable; AAA asset density/lighting fidelity is not
  guaranteed in Xash. If GPU/visual acceptance fails, compare same scene
  in the agreed alternative engine spike before requesting migration.

### E1 comparable renderer evidence
Reference scene: actual plaza at ground-player x≈0,z≈15 looking at registry
(native yaw 90), same 1920×1080 and 2560×1440 buffers, eight-player/cast
inventory with seven living NPCs, 16 materials, fixtures/haze/shafts. Forty
seconds: 20s effects on, 20s effects off at unchanged world eye. Record actual
GPU vendor/renderer, RAF mean/p95/max, frame count and coarse heap. Software
SwiftShader results are explicitly not desktop GPU evidence. User RTX 4060
or comparable real GPU required for target p95; rendering details and
reference density acceptance assessed from actual captures, not a concept.

### Original title-menu illustration
shift-title-v1.webp is an original generated title illustration (built-in
image generation, not an engine frame) created after the owner's atmosphere
references. 1672×941, compressed WebP 177,036 bytes, SHA256
4ddfd9deda41e7c582bf11b044c8324c30b5220174936d68857858dc622ad380.
Wide industrial cathedral, dark left reserved for HTML menu, original
ventilation machinery and tiny worker only for scale, cold shafts/warm
service lights; no external franchise logos, images or recordings. Use
only on the title overlay, never as a screenshot or substitute for
native reference gate / GPU benchmark.

### Reference v3 candidate
Native geometry iteration: suspended transfer gantry and asymmetric west
records/east industrial wall reveals, hanging cable ends, nested dark/brass
arch at registration, paired warmer practical lamps, side-gallery overhead
trays and lowered central fill. Retain all previously validated clear
walking lanes and existing interaction anchors. Same original 16 materials
and native binaries; no borrowed franchise assets. Compiled via pinned
VHLT, screenshot/route comparison is the acceptance gate, not a promise of
modern physically based lighting. Reference v2 remains untouched.

V3b before native QA: prior upper archive screenshot identified an empty
north bulkhead behind the rail. Added actual irregular record bays, dark
recesses, shelf lips and warm/green task accents behind the nonwalkable edge;
the service bulkhead now has three geometric valve bodies/manifold relief
behind the existing panel approach. No new fake interactables. VHLT build
10,379 faces, final candidate BSP SHA256
1da296f475d7083902af5025832523872bd1b1b4c79ebe50fce22334aa03ff86.
Native screenshot, hull/routes and measured performance remain acceptance.
