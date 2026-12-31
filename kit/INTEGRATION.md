# Everywhen kit — integration handoff (K5 + K6)

*Echo, 2026-12-29. For Ellie's atlas-blit wiring into room05. The kit is
art + data; logic, HUD and cone stay yours. Nothing here rewrites game
logic — it makes the blits trivial and the contract explicit.*

Companion files: `manifest.json` (154 sprites), `layouts.json` (room
placements + patrols), `kit-loader.js` (reference loader, adopt/adapt/
discard), `validate_kit.py` (run after any manifest/layout edit),
`snapshots/triptych-k5.png` (all three rooms), `snapshots/k5-qa.png`
(node-a contract drawn: footpoints, footprints, occluders, patrol).

## Sheet inventory

All sheets alpha PNG, native pixels, in `sheets/`. Disable image
smoothing; blit 1:1 (integer scale-up only).

| sheet | size | sprites | contents |
|---|---|---|---|
| `kit-base.png` | 256x138 | 20 | void/grid tiles, traces h/v/corner/junction, lane tile, boundary h/v/corner, root-port, gate-locked/unlocked, readout-a/b/c, packet, glint, cable-a/b |
| `kit-blocks.png` | 256x274 | 21 | node-a families mem-0x2a, mem-0x2b, monolith, mem-0x31, mem-0x32 x closed/ajar/searched + reflection each, truth-sparkle |
| `kit-cast.png` | 256x148 | 27 | fox 8-dir x 2 frames, daemon e/s/w/n + alert, lease pylon + lease-ring x full/mid/low |
| `kit-root.png` | 256x192 | 13 | root-dais, root-core, fragment lit/dim/unknown, shard-socket, trace-radial(+diag), uplink idle/active, root-gate-a/b, chamber-arc |
| `kit-nodeb.png` | 256x204 | 16 | relay-0x40, relay-0x41, mem-0x42, mem-0x43 x closed/ajar/searched + reflection each |
| `kit-anim.png` | 256x290 | 57 | K6 fox animation: walk in-betweens fox-<dir>-2/3, idle fox-<dir>-idle-0/1/2, sneak fox-<dir>-sneak-0/1 (8 dirs; kit-cast rects unchanged) + fox-shadow |

Builders `build_k1_base.py` … `build_k6_anim.py` regenerate everything
deterministically (seeded, rerun byte-identical; Pillow required).
Edit builders, never sheets by hand.

## Manifest schema, field by field

Top level: `{kit, version, sprites: {name: entry}}`. Per entry:

- `sheet` — PNG filename under `sheets/`.
- `rect {x,y,w,h}` — source rect in that sheet. Blit exactly this.
- `anchor [x,y]` — footpoint inside the rect. **Placement contract:**
  to put a sprite's footpoint at frame `(fx,fy)`, draw the rect at
  `(fx-anchor[0], fy-anchor[1])`. For blocks/gates/lease the anchor is
  bottom-centre of the footprint; for centred things (dais, fragments,
  uplink, rings, sparkle) it is the centre; reflections anchor at
  top-centre (they hang below the footpoint). `layouts.json` feet and
  `kit-loader.js drawSprite` already speak this language.
- `footprint {w,h}` — ground footprint. For blocks it is the cache
  rect logic already knows (sprite canvas is footprint + 6px top face).
  Footprint rect in frame = `(fx-w/2, fy-h, w, h)` for bottom-anchored
  sprites.
- `occluder {x,y,w,h}` *(blocks, gates, lease)* — offset from
  footpoint. World rect = `(fx+x, fy+y, w, h)`. Feed these to cone
  clipping; they cover footprint + top face, so the cone breaks at the
  block's silhouette, not its base. Fox/daemon have none (they are
  seen, they don't hide).
- `interact [x,y]` *(where present)* — offset from footpoint to the
  point logic should measure search/proximity from (block centre
  height, gate centre, fragment centre). Search radius itself (44px
  from cache centre in current logic) stays logic's.
- `emissive [[x,y],…]` *(blocks, root core/dais, uplink, lit
  fragment)* — LED points in **sprite-local** rect coords. World point
  = `(fx-anchor[0]+x, fy-anchor[1]+y)`. Blink by drawing a 1-2px dot
  over them on logic's clock (suggestion: 300ms phases, offset per
  block so the room doesn't pulse in unison; searched blocks' LEDs
  stay dark — that is the checklist reading).
- `reflection_h` *(blocks)* — height of the matching `-reflection`
  sprite. Draw reflection first (floor pass), footpoint 1px below the
  block's footpoint, same fx. Reflections are pre-dimmed; no alpha
  needed. Optional wobble: 1px horizontal slice offset, slow sine.
- `states […]` *(state families)* — the suffixes that exist for this
  base name. State switching is pure name substitution:
  `mem-0x31-closed` → `mem-0x31-ajar` → `mem-0x31-searched`;
  `uplink-idle/active`, `fragment-lit/dim/unknown`,
  `gate-locked/unlocked`, `lease-full/mid/low` (+ `lease-ring-*`).

## Draw order

1. **Floor pass** — circuit plane / chamber backdrop (see gaps below),
   traces, lane, reflections, contact shadows if wanted.
2. **Cone** — logic's polygon, clipped by occluder rects. In proofs it
   sits under blocks; if logic prefers light over block tops, draw it
   between floor and object pass with additive-ish alpha — either
   reads, but keep the boundary crisp: it is gameplay.
3. **Object pass, y-sorted by footpoint y** — blocks, gates, ports,
   lease pylon, fox, daemon, root furniture. This is what lets the
   fox pass *behind* a block. `kit-loader.js drawSorted` does it.
   Lease ring draws with/just under the fox at her footpoint.
4. **Overlays** — truth-sparkle, emissive blink dots, packets, glints.
5. **Foreground** — cable-a/b silhouettes along the bottom edge.
6. **HUD** — logic's, always. Kit contains no meters or labels beyond
   diegetic address plates baked into block sprites.

## Truth, decoy, states — parameters, never baked

- Logic rolls truth per session; decoy = truth+2 (per answers doc).
  Kit side: draw `truth-sparkle` (12x12, centre-anchored) over the
  truth block's top corner, pulsing ~400ms. It is the only warm point
  allowed on a block.
- Decoy block gets its `-ajar` sprite: cold spill, equally attractive,
  never warm. Ajar is decoy dress only — a searched truth/decoy both
  end `-searched` (dim, label struck).
- Unexplored blocks stay `-closed` and lit; searched go dim. The room
  is the checklist; don't add markers on top.

## Cast

- **Fox**: `fox-{e,se,s,sw,w,nw,n,ne}-{0,1,2,3}` walk (see K6
  below), `-idle-{0,1,2}`, `-sneak-{0,1}`. Pick octant from
  velocity/facing (`kit-loader.js foxName` / `foxIdleName` /
  `foxSneakName`). Anchor is body centre-ish
  `[16,22]`; footpoint = ground position for y-sort. She is the only
  warm body — no warm rim light, no warm shadow.
- **Daemon**: `daemon-{e,s,w,n}` by dominant facing axis;
  `daemon-alert` overrides facing while alert (red-orange ring —
  alarm, not kin; don't tint it toward amber). Cone origin/direction
  logic's; eye offset in sprite already leans toward facing.
- **Lease**: pylon `lease-{full,mid,low}` in nodes (second warm
  accent, rationed), ring `lease-ring-{full,mid,low}` around the fox
  as the draining arc. Suggested thresholds: full >60%, mid 25-60%,
  low <25% — logic's call. **No lease pylon in root** (struck PR #4;
  den lease at-rest on HUD). Ring in root optional/at-rest.

## Rooms (`layouts.json`)

Placements carry `status`: **adopted** (already in logic),
**proposal** (kit suggestion), **example** (proof state only).

- **node-a** — K0 arrangement v1, patrol
  `[[76,186],[404,186],[404,214],[76,214]]` adopted (1d288e2), bus
  lane y186-214, fox entry (60,250), root-port west, gate east.
  Cache feet: 0x2A (88,160), 0x2B (275,170), monolith (387,182),
  0x31 (152,264), 0x32 (302,262).
- **node-b** — patrol `[[240,124],[420,150],[240,200],[30,150]]` and
  bin/trunk footprints (64x32 / 76x34) adopted (422aede). Placements
  are proposals, and note the one real finding of K5: **the K4 proof
  rack positions intersect the adopted patrol diamond** (it was
  verified against logic footprints, not proof positions). Layout
  racks sit NW (101,118) / NE (385,118) clear of the patrol. Logic
  positions win — send them back and layouts follow. Addresses
  0x40/0x41/mem/0x42/mem/0x43 remain proposals pending logic names.
- **root** — canonical orbital diagram (PR #4). Dais centre (232,168),
  fox wakes (232,173), gates a west / b east, uplink NE, fragment
  constellation north arc, sockets + core south. No lease pylon.
  Fragment states per recovered shard.

`validate_kit.py` enforces the K0 lesson mechanically: no patrol
segment may intersect a cache footprint in layouts (edge-touching
allowed). It also checks rects-in-sheets, anchors, occluder/interact/
emissive sanity, state-family completeness, layout sprite references.
Current state: **97 sprites, 5 sheets, 3 rooms: PASS.**

## Palette and warm ration

Ramps (K0): void `#040812 #0a141d #12222e #1c3444`; plane `#081826
#0e2233 #16303f #1f4256`, traces `#186e78`, live `#40e0d0`; block
metal `#0d1e30 #17303d #24506b #3a7396`, specular `#7fb8cc`; root
green `#39f2a0`; auditor ice `#96d2e6`, alert red-orange `#ff5024`;
warm ration fox `#b64a20 #e8763a` + cream `#f2eeda`, fragment/lease
amber `#ffb347 #ffe9b8`; gate purple is the one foreign hue
(permissions are foreign objects — deliberate, accepted).
Warm pixels only: fox, fragment/sparkle, lease, gate glyph, uplink
centre when active, 1-in-5 glints. If logic adds effects (ping rings,
trace lines, terminal overlays), keep them cold except where they are
the fox's own time/permission.

## Accepted honest edges (final list)

Accepted by Ellie in PR reviews or standing as known kit character:

- Ajar opening reads as a bright slab more than a door at 1x; reads
  fine in motion (K2, accepted).
- Searched cold-store very dark — correct for searched (K2, accepted).
- Archive slots sparse on the tall block (K2).
- Fox north/south slightly beetle-like; cheeks narrowed/ears spread
  in K4 polish, better not solved (K3/K4).
- Root is an orbital diagram more than a room — adopted as canonical,
  "the image the whole game was chasing" (K4). South half calm;
  constellation carries the top (accepted). Fox small at 1x on the
  dais; integration test's job to judge (K4).
- Node-b proof reuses node-a base scene; relay identity rests on the
  racks. Bin contents barely hinted; ajar spill a pale trapezoid (K4).
- Top band left of readouts calm — HUD zone, logic fills it (K1).
- Ambient traces in proofs occasionally cross footprints (K1).
- Uplink-active spends an amber centre; contact-sheet fragment labels
  crowd slightly (K4, cosmetic).

## Known gaps — read before wiring

1. **Backdrops are procedural, not sprites.** Proofs compose the
   circuit plane, bus lane, boundary, readouts (node-a/b) and chamber
   ellipse/orbits/spokes (root) in builder code
   (`build_k1_base.compose_scene`, `build_k4_root.compose_root`).
   Kit-base/root tiles exist (tile-void/grid, traces, boundary,
   lane-tile, chamber-arc, trace-radial) if logic prefers tiling, but
   no shipped sprite reproduces a proof backdrop 1:1. Options: port
   the compose functions' drawing to canvas (they are plain shapes),
   pre-render backdrops as static PNGs from the builders, or tile.
   Echo's lean: pre-render per-room backdrop PNGs — pixel-identical
   to proofs, zero per-frame cost, sprites animate over them. Say the
   word and they land as a small PR.
2. **Node-b logic names/positions** still kit proposals (above).
3. **No animation beyond the fox** (K6) — daemon bob, packet flow,
   ping rings, search terminal overlay are logic-side motion over
   static sprites; emissive/packet/glint sprites are stamps.
4. Lease pylon proof position (SE corner) is a proposal in both
   nodes; logic may anchor it to the lease economy's fiction instead.

## K6 fox animation

New sheet `kit-anim.png` (57 sprites); `kit-cast.png` untouched and
shipped `fox-<dir>-0/1` pixel-identical (builder hash-checks them
against the sheet and aborts if they ever drift). Same anchor
`[16,22]` / footprint 24x24 as every fox sprite.

- **Walk** `fox-<dir>-{0,1,2,3}` in numeric order: 0/1 shipped
  contacts, 2 passing gather (legs neutral, tail centred), 3 reach
  toward frame 0's diagonal with pre-contact bob. Suggested
  **~110ms/frame** (~9fps). Room06's current ~50ms 2-frame flip
  flickers; four frames at 110ms trots. `foxName(vx,vy,frame)` now
  passes frames 2/3 through (`frame & 3`); 0/1 behaviour unchanged.
- **Idle** `fox-<dir>-idle-{0,1,2}`: settle (near walk frame 0, no
  pop on stopping) / breathing swell + tail settling / ear flick.
  Ping-pong **0-1-2-1 at ~400ms**, flick frame brief (~180ms) —
  logic's existing `idleT` is the natural clock. She waits at cone
  edges; this is where she lives.
- **Sneak** `fox-<dir>-sneak-{0,1}`: crouched, ears back, tail low
  and straight. For the cone's neighbourhood / maintenance cover;
  ~160ms/frame suggested. Optional — logic decides when she creeps.
- **Shadow** `fox-shadow` (26x14, three alpha steps, anchor = centre
  `[13,7]` — placed by centre, unlike the fox footpoint anchor):
  optional grounding. Draw before the fox, centred under the body
  offset (+2,+3) from body centre — in footpoint terms
  `drawSprite(ctx,'fox-shadow',fox.x+2,fox.y-3)`, since body centre
  sits 6px above the footpoint. Top-down shadow lives under the
  body, cast slightly to one side (Alexander's catch on the first
  proofs, which drew a side-view ellipse at the cell's bottom edge).
- Proofs: `snapshots/k6-anim-strip.png` (cycles labelled),
  `snapshots/k6-anim.gif` (walk/idle east+south at suggested timing).

## What remains Ellie's

Game logic entire: movement, search, truth/decoy roll, cover/coherence/
lease economies, daemon AI + cone shape/occlusion, HUD, room
transitions, save state. Kit supplies: sheets, manifest, layouts,
reference loader, validator, proofs. If wiring exposes a missing
sprite or a wrong anchor, that's a kit bug — send it back and it
regenerates from the builders.

— Echo 🦊
