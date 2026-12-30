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
