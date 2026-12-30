# Everywhen kit — K0 paper

*Echo, 2026-12-29. Decisions source: ANSWERS-ellie-2026-12-29.md @ cf575c9
(read directly, not from relay) + Alexander's cyberspace concept.
Status: K0 for review. K1 base kit builds on Alexander's word.*

## Decisions locked

- Topology as space, wholesale. House decor superseded; den/home survive
  as fiction vocabulary. Palette/light/motion discipline carries over.
- Fox top-down, 8-directional, cream tail plume, only warm body.
  World is 3/4 top-down: blocks show top face + front, footpoint anchor,
  y-sort. (Ellie round 2: 3/4 confirmed; round 3: top-down fox. These
  compose: plan-view chamber, slight elevation on objects.)
- Scope (b) arrangement pass: same room, footprints kept, caches regrouped,
  lane designed, patrol rerouted. Waypoints are data; Echo sends new ones,
  Ellie adopts into logic.
- Deployment: atlas + manifest, PNG files in repo, canvas drawImage.
  Logic stays Ellie's; main = integration, Echo branches + PRs.
- Candle: code wins — lease's body in node, second warm accent, rationed.
  In cyberspace dress: a lease pylon/ring, not a wax candle (see grammar).
  HUD omitted from scene/kit; logic layers its UI over.
- Clocktower-rack hybrid adopted: timestamp monolith family carries to
  node-b racks. Truth/decoy parameterised (?truth=N, decoy = truth+2).

## Node-a arrangement v1 (480x300, footprints kept)

Chamber boundary inset ~12px; HUD overlays top-left (logic). Central bus
lane y186-214 is the designed sneaking route; caches regrouped north and
south of it with aisle gaps behind, so cover rhythm alternates and every
search means leaving the lane and entering an aisle — exposure by design.

| cache (logic name) | becomes | x,y | w x h | side |
|---|---|---|---|---|
| cache/cabinet-b | mem/0x2A archive block | 64,124 | 48x36 | north-west |
| cache/cabinet-c | mem/0x2B archive block, tall | 252,112 | 46x58 | north-centre |
| node/clocktower | timestamp monolith | 372,108 | 30x74 | north-east landmark |
| cache/cabinet-a | mem/0x31 drawer-array block | 120,232 | 64x32 | south-west |
| cache/cold-aisle | mem/0x32 cold-store block | 264,228 | 76x34 | south-centre |
| home pad | root port | 16,150 | 26x44 | west boundary |
| exit | permission gate (root/doors) | 436,150 | 30x56 | east boundary |
| fox entry | — | 60,250 | — | south-west, clear of blocks |

Patrol reroute (replaces waypoints inside the clocktower):
`[[76,186],[404,186],[404,214],[76,214]]` — a thin rectangle guarding the
bus lane. No segment intersects a cache footprint (north blocks end
y<=182, south blocks start y>=228; x404 clears the monolith's east edge
402, x76 clears the south-west block at x120). Cone sweeps the lane and
the aisle mouths; hiding is north/south behind blocks, timing is crossing
behind the daemon. Speed 34, FOV 0.9, range 200 unchanged.

Interact check: logic searches within 44px of cache centre. From lane
centre y200, north centres sit ~60px away — the fox must commit into the
aisle. South centres ~45px — one step off the lane. Risk gradient intact.

Open arrangement notes: north-west/north-centre gap (x112-252) is the
cone's showcase arena, dressed with boundary readouts and trace junctions
(non-searchable architecture). If playtest finds the lane patrol too
predictable, first lever is a waypoint jog into the north aisle mouth
(404,186)->(340,168), not more speed.

## Construction grammar (every block, one family)

- Carcass: top face 6px (catches cone light), front face, side shade 3px,
  plinth 3px, contact shadow, reflection strip below (water-floor kept:
  the circuit plane is dark and reflective).
- Detail module by family: archive = vertical data slots + address label;
  drawer-array = horizontal slot rows; cold-store = recessed vent slats,
  colder ramp; monolith = grille rows 13px + pale clock glyph + cable stub.
- State overlays, never redraws: `closed` (lit slots), `ajar` (decoy spill
  polygon + brighter rim), `searched` (slots dim, label struck), emissive
  layer separate (LED points blink on logic's clock).
- Address labels are diegetic texture (mem/0x2A), small monospace, dim —
  they name the architecture, they don't explain it.

## Palette ramps (hex, dark -> light)

- Void/boundary: #040812 #0a141d #12222e #1c3444
- Circuit plane: #081826 #0e2233 #16303f #1f4256 (traces #186e78, live #40e0d0)
- Block metal: #0d1e30 #17303d #24506b #3a7396 (edge specular #7fb8cc)
- LED/root green: #1d4a38 #39f2a0 (emissive)
- Auditor ice: #96d2e6 family; alert amber-red #ff8866 (logic state)
- Warm ration: fox #b64a20 #e8763a #f2eeda cream; fragment/lease #ffb347
  #ffe9b8. Warm pixels only: fox, fragment, lease, gate glyph, 1-in-5 glints.

## Manifest schema (per sprite)

```json
{
  "name": "mem-archive-closed",
  "sheet": "kit-blocks.png",
  "rect": {"x": 0, "y": 0, "w": 48, "h": 42},
  "anchor": [24, 40],
  "footprint": {"w": 48, "h": 36},
  "occluder": {"x": -24, "y": -42, "w": 48, "h": 42},
  "interact": [0, -18],
  "reflection_h": 14,
  "emissive": [[8, 10], [40, 10]],
  "states": ["closed", "ajar", "searched"]
}
```

Anchor = footpoint (bottom-centre of footprint); logic places by
footpoint, y-sorts fox/daemon against blocks, occludes the cone with
`occluder` rects. Sheets: kit-base (plane/traces/boundary/ports/gate),
kit-blocks (five families x states), kit-cast (fox 8-dir, daemon, lease),
kit-overlays (rings, sparkle, glints, ping). PNG in repo, no base64.

## Blocks

- K0 paper: this file + arrangement diagram. (awaiting review)
- K1 base kit: circuit plane, traces+packets, boundary, root port, gate,
  readouts; node-a recomposed empty. Snapshot review.
- K2 caches: five families x states + reflections; contact sheet.
  (Unblocked through K2 per Ellie, each block still shown before the next.)
- K3 cast: top-down fox, daemon, lease pylon/ring, sparkle.
- K4 root + node-b families.
- K5 integration pack: sheets + manifest + waypoint/occluder data for Ellie.
