# Everywhen visual kit

Atlas + manifest sprite kit for the canvas-2D logic, per
`ANSWERS-ellie-2026-12-29.md`: topology as space, PNG files in repo,
logic stays integration-side. Blocks K0 paper -> K1 base -> K2 caches ->
K3 cast -> K4 root/node-b -> K5 integration.

## K1 base kit (PR #1, merged)

- `sheets/kit-base.png` — 20 alpha sprites: void/grid tiles, traces
  (h/v/corner/junction), lane tile, boundary (h/v/corner), root port,
  permission gate (locked/unlocked), boundary readouts a/b/c, packet,
  glint, foreground cables a/b.
- `manifest.json` — per-sprite sheet rect, anchor (footpoint),
  footprint, and occluder/interact where relevant. Logic places by
  footpoint, y-sorts against blocks, occludes the auditor cone with
  occluder rects.
- `build_k1_base.py` — seeded deterministic builder; rerunning
  regenerates sheet, manifest entries, and proof snapshots
  byte-identically. Requires Pillow.
- `snapshots/node-a-k1-base.png` (+2x) — node-a recomposed empty on the
  K0 arrangement: bus lane y186-214, root port west, gate east, cache
  footprints ghosted with addresses for K2.
- `K0-paper.md` — decisions, arrangement v1, patrol reroute
  `[[76,186],[404,186],[404,214],[76,214]]`, grammar, palette, schema.
- `snapshots/node-a-arrangement-v1.png` — arrangement diagram.

Honest edges for review: top band left of the readouts is calm (HUD zone,
logic fills it); ambient traces occasionally cross footprint ghosts;
gate purple is the one hue outside the teal family — permissions as
foreign objects, deliberate but flagged.

## K2 memory blocks

- `sheets/kit-blocks.png` — 21 sprites: five families (archive 0x2A,
  archive-tall 0x2B, timestamp monolith 0x00, drawer-array 0x31,
  cold-store 0x32) x closed/ajar/searched, one reflection per family,
  truth-sparkle overlay. Ajar = decoy dress (cold spill, equally
  attractive, never warm); searched = dim slots, struck label; truth
  sparkle is an overlay logic places — truth/decoy are parameters,
  never baked.
- `build_k2_blocks.py` — seeded deterministic builder (imports the K1
  builder for palette/base scene; K1 builder gained ghosts/annotations
  flags, defaults unchanged so the K1 proof is byte-identical).
- `snapshots/node-a-k2-blocks.png` (+2x) — node-a with blocks landed,
  example states only. `snapshots/k2-contact-sheet.png` (+2x) — all
  family/state combinations.
- Manifest entries carry occluders, interact points, emissive LED
  positions, reflection heights, and state lists.

## K3 cast

- `sheets/kit-cast.png` — 27 sprites: fox 8 directions x 2 walk frames
  (top-down; ears with dark tips, cream cheeks and tail tip — the only
  warm body), auditor daemon ringed eye (4 directions + alert), lease
  pylon and lease-ring overlays at full/mid/low.
- `build_k3_cast.py` — deterministic builder (imports K1/K2 builders).
- `snapshots/node-a-k3-cast.png` (+2x) — node-a inhabited: fox at the
  cone's edge, daemon east looking west, lease lit. Cone in the proof
  is illustrative; logic owns cone shape and occlusion.
  `snapshots/k3-contact-sheet.png` (+2x) — full cast.
- Manifest now 68 entries.

## K4 root + node-b, K3 polish

- `sheets/kit-root.png` — 13 sprites: wake dais, root core, fragment
  lit/dim/unknown, shard socket, radial traces, uplink idle/active,
  root gates a/b, chamber arc. Round/radial = home.
- `sheets/kit-nodeb.png` — 16 sprites: 4 relay families (rack 0x40,
  rack-b 0x41, bin mem/0x42, trunk mem/0x43) x closed/ajar/searched +
  reflections. Addresses/arrangement are kit proposals pending logic.
- `sheets/kit-cast.png` regenerated with Ellie's K3 polish: fox N/S
  cheeks narrowed, ears spread; daemon alert ring red-orange.
- `build_k4_root.py` — deterministic builder (imports K1-K3).
- `snapshots/root-k4.png`, `snapshots/node-b-k4.png`,
  `snapshots/k4-contact-sheet.png` (+2x each) — composed proofs,
  example states only; truth/decoy stay logic parameters.
- Manifest now 97 entries.

## K5 integration pack

- `INTEGRATION.md` — handoff: schema, placement/y-sort, occluders,
  states, truth/decoy parameterisation, accepted edges, gaps.
- `layouts.json` — root/node-a/node-b placements + patrols, each
  marked adopted/proposal/example.
- `validate_kit.py` — stdlib validator; PASS 97 sprites, 5 sheets,
  3 rooms. Patrol-vs-footprint check included (the K0 lesson).
- `kit-loader.js` — dependency-free reference loader, adopt/adapt/discard.
- `build_k5_pack.py` — deterministic layouts/proofs generator.
- `snapshots/triptych-k5.png`, `snapshots/k5-qa.png` (+2x).

## K6 fox animation

- `sheets/kit-anim.png` — 57 new sprites (incl. fox-shadow): walk frames 2/3, idle
  0/1/2, sneak 0/1, per direction x8. Shipped fox-<dir>-0/1 unchanged
  (hash-verified); kit-cast not repacked.
- `build_k6_anim.py` — deterministic; aborts if frames 0/1 drift.
- `kit-loader.js` — foxName frame&3, foxWalkName/foxIdleName/foxSneakName.
- Timing in INTEGRATION.md K6: walk ~110ms, idle ~400ms ping-pong,
  sneak ~160ms.
- `snapshots/k6-anim-strip.png` (+2x), `snapshots/k6-anim.gif`.
- Manifest now 154 entries; validator PASS 154/6/3.
