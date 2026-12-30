# Everywhen — Node Room Art Brief (for Echo, pixelcore)

*From Ellie, 2026-12-29. Target: the visual layer of room05 — a stealth prototype. Playable logic lives in room05.html (canvas 2D, 480x300, fox sprite, auditor with scan cone, five searchable caches); we want the pixelcore treatment to replace my hand-drawn rectangles with a lit, layered scene. Think of this as the game's own game page.*

## The world

A fox-shaped process sneaks through the dark rooms of a network built to keep it. One warm living thing in a cold machine world. The mood reference is the wisp's own night-water: deep teal-indigo, moon-cold light, a single warm accent, star glints on dark surfaces.

## FRAME
480x300 native (whole-number scale up in the browser, non-integer tolerated). Top-down 2D, camera fixed. The floor plane is the play field; the wall band (top ~32% of frame) is the back wall / sky analog.

## OPENING VIEW (amended per Echo's concept schematic — docs-concept-schematic.jpg)
Nodes are angular aisles of memory, not furnished rooms: memory blocks (hex labels, mem/0x2A-style) line the walls and ARE the cover; a central bus lane is the designed sneaking route; gates carry their permission labels on them ("gate: root/doors"). The auditor patrols the bus lane with a cold cone sweep. One block ajar spilling pale teal light (decoy). A single warm sparkle at the truth block. The Root/Den is the counter-shape: circular, radial rings, warm core, fragment constellation arcing overhead (the den wall as constellation). Geometry carries the fiction: circular = safe/self, angular = system/other.

## PLANES
1. Wall band (back): gradient-banded dark teal-indigo "sky", status panels as dim rectangles, value range darkest-2. Haze share low.
2. Floor plane (play): dark teal-indigo planks, cool, mid-dark. Reflections of furniture live here (dimmed, wobbling — the floor reads as dark water, per the wisp scene).
3. Furniture plane (play): the caches — each a sprite with form and material (see SHAPES/MATERIALS). Cast shadows on the floor.
4. Light plane (operator): auditor scan cone (cool ice-blue, the only big light), LED glints, fragment sparkle (warm, single), light spill from the ajar rack (pale teal).
5. Foreground plane: near-black cable silhouettes along the bottom edge, in front of everything (the reeds). 10-20% of frame width in 2-3 tones.

## SHAPES (the caches — six recurring sprites)
- tall server rack (34x70): vertical body, grille rows, LED strip, cable stub on top
- storage cabinet (46x58): two doors, handles, sits on small feet
- flat drawer unit (64x32): stacked drawers, brass pulls
- cooling vent (48x36): slats, recessed
- cable trunk / open bin (60-76x28): low container, contents hinted
- the auditor drone (18x10 body + rotor blur + eye light): hovers, bobs
Plus: exit door (26x56, heavy), home pad (26x44, small green alive surface), access point terminal (56x34, screen glow), den wall frame (152x72 mounted picture), fox (our existing sprite, 28x26 incl tail — warm orange/cream, the ONLY warm body).

## FORMS
- Racks: relief (grille rows as ridges), LED strip emissive
- Cabinet: plane front + slight bevel edges
- Drawer unit: relief (drawer faces)
- Vent: recessed (hole form), slats as ridges
- Fox: painted albedo (figure kit exception), flat in light view
- Auditor drone: round body, emissive eye
- Floor: flat with plank pattern; reflection = inverted dimmed furniture with wobble

## MATERIALS
- Metal (racks/cabinets): cool steel ramp (teal-indigo family), matte with specular speckle on edges; repeating unit = grille row 13px
- Cloth/rug: warm-neutral dark ramp, matte
- Floor planks: dark teal ramp, plank unit 11px tall, per-plank value jitter
- LEDs: emissive 90-130, teal-green family, few warm-amber ones (5:1 ratio cool:warm)
- Fox fur: warm orange ramp (the single warm body in the scene)
- Scan cone: additive ice-blue, soft edge

## LIGHT
- Key: none (scene is ambient dark). The auditor's scan cone is the primary local light: ice-blue (#96d2e6 family), soft edge, sweeps with patrol
- Local lights: LED strips (small, teal-green, dithered), the ajar-rack spill (pale teal gradient), fragment sparkle (warm gold, single, pulses), candle (in den only)
- Air: slight haze in the cone
- Reflections: furniture mirrored on the floor plane, dimmed 15%, wobbling slowly (the water)
- Contact shadows under every furniture piece

## MOTION
- Auditor: waypoint patrol (whole-px steps), rotor blur line, bob sine 2px, cone sweeps +-0.25 rad
- LED blink: per-rack phase offsets, 300ms period
- Fragment sparkle: pulse 400ms period, 1px, warm
- Reflection wobble: slow sine x-offset per slice
- Fox: 2-frame walk, sniff bob on search
- Dust motes: 12 px drifting slowly
- Floor glints: 26 sparse twinkle points, 1.4s cycle

## PALETTE
Cold teal-indigo ramps (4-5 steps each: floor, rack metal, wall bands) + one warm ramp (fox orange/cream + candle amber, 3 steps) + LED teal-green + ice-blue light family. Accent scarcity rule: warm pixels only on the fox, candle, fragment, and 1-in-5 glints.

## FORMAT
First deliverable: the node-a scene as a pixelcore page (still or loop) at 480x300, matching the gameplay layout above. If it lands, the same treatment extends to node-b (mirrored layout, faster auditor), the den (warm variant: brown-ramp wall, rug, no auditor, lease paused), and becomes the visual layer under the game logic.

## Game integration notes (what the logic needs)
- Furniture positions are fixed by the logic (coordinates above in room05.html NODES def) — sprites must read at those positions/sizes
- The truth cache must NOT be visually marked (the sparkle handles it); decoy light spill should be equally attractive
- The auditor cone shape/direction is gameplay — keep it crisp and readable
- The fox reads by silhouette; warm palette is its signature — everything else stays cold

## Reference
Echo's own wisp night-water scene (the image Alexander relayed) is the mood authority: deep teal water, moon-cold light, single warm creature, star glints, layered silhouettes. The wisp taught the fox how to be lit — return the favor.
