#!/usr/bin/env python3
"""Everywhen kit K5 — integration pack builder (deterministic).

Generates:
  kit/layouts.json               machine-readable room layouts
  snapshots/triptych-k5.png      root / node-a / node-b stacked (+2x)
  snapshots/k5-qa.png            node-a debug overlay: footpoints,
                                 footprints, occluders, patrol (+2x)

Root panel recomposes the K4 root proof WITHOUT the lease pylon
(struck by Ellie: den lease is at-rest on HUD). Node-a/node-b panels
reuse the shipped K3/K4 proofs. Requires Pillow + K1-K4 builders.
"""
import json
import math
import os

from PIL import Image, ImageDraw

from build_k1_base import (AMBER, DIM, GREEN, ICE, LIVE, METAL2, PLANE1,
                           PLANE2, TEXT, TRACE, VOID0, VOID3, mono, packet)
from build_k3_cast import build_sprites as cast_sprites
from build_k4_root import build_root_sprites, seeded, snap

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, 'snapshots')

# ---------------------------------------------------------------- layouts
# foot = [x, y] anchor (footpoint) position in the 480x300 frame.
# status: adopted (in Ellie's logic) / proposal (kit suggestion) /
#         example (proof state only, logic rolls it)
def P(sprite, foot, layer, status, role=None, note=None):
    p = {'sprite': sprite, 'foot': foot, 'layer': layer, 'status': status}
    if role:
        p['role'] = role
    if note:
        p['note'] = note
    return p


LAYOUTS = {
    'version': 1,
    'frame': {'w': 480, 'h': 300},
    'rooms': {
        'root': {
            'label': 'root / den',
            'status': 'canonical composition (Ellie, PR #4); '
                      'placements proposal',
            'fox_entry': [232, 173],
            'patrol': None,
            'placements': [
                P('root-dais', [232, 168], 'floor', 'proposal', 'dais'),
                P('root-gate-a', [43, 196], 'object', 'proposal', 'gate',
                  'to node-a'),
                P('root-gate-b', [421, 196], 'object', 'proposal', 'gate',
                  'to node-b'),
                P('uplink-idle', [392, 88], 'object', 'proposal', 'uplink',
                  'swap uplink-active when dialling'),
                P('root-core', [232, 262], 'object', 'proposal', 'core'),
                P('fragment-lit', [128, 66], 'object', 'example',
                  'fragment'),
                P('fragment-dim', [172, 50], 'object', 'example',
                  'fragment'),
                P('fragment-lit', [232, 44], 'object', 'example',
                  'fragment'),
                P('fragment-unknown', [292, 50], 'object', 'example',
                  'fragment'),
                P('shard-socket', [336, 66], 'object', 'proposal',
                  'socket'),
                P('shard-socket', [128, 246], 'object', 'proposal',
                  'socket'),
                P('shard-socket', [176, 262], 'object', 'proposal',
                  'socket'),
                P('shard-socket', [288, 262], 'object', 'proposal',
                  'socket'),
                P('shard-socket', [336, 246], 'object', 'proposal',
                  'socket'),
            ],
            'notes': [
                'No lease pylon in root (struck, PR #4): den lease is '
                'at-rest on HUD. Lease ring around fox likewise optional.',
                'Chamber ellipse, orbit rings and radial spokes are '
                'procedural backdrop in the proof (build_k4_root.'
                'compose_root), not sprites; chamber-arc/trace-radial '
                'sprites exist if logic prefers tiling.',
                'Fragment lit/dim/unknown per recovered shard; example '
                'states shown.',
            ],
        },
        'node-a': {
            'label': 'node-a / archive',
            'status': 'arrangement v1 (K0); patrol adopted into logic '
                      '(1d288e2)',
            'fox_entry': [60, 250],
            'patrol': {'waypoints': [[76, 186], [404, 186], [404, 214],
                                     [76, 214]],
                       'status': 'adopted', 'speed': 34, 'fov_rad': 0.9,
                       'range': 200,
                       'note': 'thin rectangle guarding bus lane y186-214'},
            'placements': [
                P('mem-0x2a-closed', [88, 160], 'object', 'adopted',
                  'cache', 'logic cache/cabinet-b; state is logic-rolled'),
                P('mem-0x2b-closed', [275, 170], 'object', 'adopted',
                  'cache', 'logic cache/cabinet-c'),
                P('monolith-closed', [387, 182], 'object', 'adopted',
                  'cache', 'logic node/clocktower'),
                P('mem-0x31-closed', [152, 264], 'object', 'adopted',
                  'cache', 'logic cache/cabinet-a'),
                P('mem-0x32-closed', [302, 262], 'object', 'adopted',
                  'cache', 'logic cache/cold-aisle'),
                P('mem-0x2a-reflection', [88, 161], 'reflection',
                  'adopted'),
                P('mem-0x2b-reflection', [275, 171], 'reflection',
                  'adopted'),
                P('monolith-reflection', [387, 183], 'reflection',
                  'adopted'),
                P('mem-0x31-reflection', [152, 265], 'reflection',
                  'adopted'),
                P('mem-0x32-reflection', [302, 263], 'reflection',
                  'adopted'),
                P('root-port', [29, 194], 'object', 'adopted', 'port',
                  'home pad, west boundary'),
                P('gate-locked', [451, 206], 'object', 'adopted', 'gate',
                  'permission gate root/doors; gate-unlocked when open'),
                P('lease-full', [448, 278], 'object', 'proposal', 'lease',
                  'proof position SE; level sprite by remaining lease'),
            ],
            'notes': [
                'Cache sprite shown closed; logic swaps -ajar (decoy) / '
                '-searched per state. Truth-sparkle overlay placed by '
                'logic on the rolled truth cache, never baked.',
                'Plane, bus lane, boundary, readouts are procedural in '
                'proofs (build_k1_base.compose_scene); kit-base tiles '
                'exist for logic-side tiling.',
            ],
        },
        'node-b': {
            'label': 'node-b / relay',
            'status': 'patrol + bin footprints adopted into logic '
                      '(422aede); placements proposal',
            'fox_entry': [60, 200],
            'patrol': {'waypoints': [[240, 124], [420, 150], [240, 200],
                                     [30, 150]],
                       'status': 'adopted',
                       'note': 'diamond; clears logic footprints '
                               '(Ellie verified, 422aede)'},
            'placements': [
                P('relay-0x40-closed', [101, 118], 'object', 'proposal',
                  'cache', 'rack NW; moved north of K4 proof position '
                           'so adopted patrol clears it'),
                P('relay-0x41-closed', [385, 118], 'object', 'proposal',
                  'cache', 'rack NE; ditto'),
                P('mem-0x42-closed', [182, 264], 'object', 'proposal',
                  'cache', 'bin 64x32 footprint adopted'),
                P('mem-0x43-closed', [330, 264], 'object', 'proposal',
                  'cache', 'trunk 76x34 footprint adopted'),
                P('relay-0x40-reflection', [101, 119], 'reflection',
                  'proposal'),
                P('relay-0x41-reflection', [385, 119], 'reflection',
                  'proposal'),
                P('mem-0x42-reflection', [182, 265], 'reflection',
                  'proposal'),
                P('mem-0x43-reflection', [330, 265], 'reflection',
                  'proposal'),
                P('root-port', [29, 194], 'object', 'proposal', 'port'),
                P('gate-locked', [451, 206], 'object', 'proposal',
                  'gate'),
                P('lease-full', [448, 278], 'object', 'proposal',
                  'lease'),
            ],
            'notes': [
                'K4 proof rack positions (84,104)/(176,104 top-left) '
                'intersect the adopted patrol diamond; layout racks '
                'sit NW/NE clear of it. Logic positions win — send '
                'them back and layouts.json follows.',
                'Addresses 0x40/0x41/mem/0x42/mem/0x43 are kit '
                'proposals pending logic names.',
            ],
        },
    },
}


# ---------------------------------------------------------------- proofs
def compose_root_no_lease():
    """K4 root proof recomposed minus lease pylon (Ellie struck it)."""
    by = {s['name']: s['img'] for s in build_root_sprites()}
    cast_by = {s['name']: s['img'] for s in cast_sprites()}
    W, H = 480, 300
    img = Image.new('RGB', (W, H), VOID0)
    d = ImageDraw.Draw(img, 'RGBA')
    rng = seeded('root-proof')
    cx, cy = 232, 168
    for yy in range(H):
        for xx in range(0, W, 4):
            dist = math.hypot(xx - cx, (yy - cy) * 1.4)
            t = max(0.0, 1 - dist / 300)
            c = tuple(int(VOID0[i] + (PLANE1[i] - VOID0[i]) * t * 0.9)
                      for i in range(3))
            d.rectangle([xx, yy, xx + 3, yy], fill=c)
    for gx in range(16, W, 16):
        for gy in range(16, H, 16):
            if math.hypot(gx - cx, (gy - cy) * 1.4) < 215:
                d.point([(gx, gy)], fill=PLANE2)
    d.ellipse([cx - 222, cy - 138, cx + 222, cy + 138], fill=(11, 28, 40))
    d.ellipse([cx - 222, cy - 138, cx + 222, cy + 138], outline=METAL2,
              width=2)
    d.ellipse([cx - 214, cy - 131, cx + 214, cy + 131], outline=VOID3)
    d.ellipse([cx - 168, cy - 102, cx + 168, cy + 102],
              outline=(18, 44, 58))
    d.ellipse([cx - 112, cy - 68, cx + 112, cy + 68], outline=(20, 52, 66))
    for k in range(24):
        a = math.radians(k * 15)
        x, y = cx + 222 * math.cos(a), cy + 138 * math.sin(a)
        if k % 6 == 0:
            d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=LIVE)
    for tx, ty in [(44, 168), (420, 168), (384, 88), (232, 52), (92, 84),
                   (104, 244), (232, 262), (352, 240)]:
        d.line([cx, cy, tx, ty], fill=(15, 50, 64), width=2)
        packet(d, (cx + tx) // 2, (cy + ty) // 2)
    nodes = [(128, 66, 'fragment-lit'), (172, 50, 'fragment-dim'),
             (232, 44, 'fragment-lit'), (292, 50, 'fragment-unknown'),
             (336, 66, 'shard-socket')]
    d.line([(x, y) for x, y, _ in nodes], fill=TRACE, width=1)
    for x, y, name in nodes:
        s = by[name]
        img.paste(s, (x - s.width // 2, y - s.height // 2), s)
    d.text((196, 24), 'root', font=mono(10), fill=GREEN)
    img.paste(by['root-gate-a'], (28, 140), by['root-gate-a'])
    img.paste(by['root-gate-b'], (406, 140), by['root-gate-b'])
    d.text((24, 200), 'node-a', font=mono(9), fill=GREEN)
    d.text((402, 200), 'node-b', font=mono(9), fill=(170, 155, 210))
    for x, y in [(128, 246), (176, 262), (288, 262), (336, 246)]:
        s_ = by['shard-socket']
        img.paste(s_, (x - 12, y - 12), s_)
    img.paste(by['root-core'], (cx - 18, 244), by['root-core'])
    img.paste(by['uplink-idle'], (364, 60), by['uplink-idle'])
    d.text((372, 118), 'uplink', font=mono(9), fill=DIM)
    # lease pylon intentionally absent (struck PR #4)
    d.ellipse([cx - 72, cy - 44, cx + 72, cy + 44],
              outline=(120, 74, 30, 90), width=2)
    img.paste(by['root-dais'], (cx - 52, cy - 36), by['root-dais'])
    d.ellipse([cx - 18, cy + 6, cx + 18, cy + 16], fill=(0, 0, 0, 90))
    img.paste(cast_by['lease-ring-full'], (cx - 20, cy - 20),
              cast_by['lease-ring-full'])
    img.paste(cast_by['fox-s-1'], (cx - 16, cy - 17), cast_by['fox-s-1'])
    for i in range(22):
        gx, gy = rng.randrange(30, 450), rng.randrange(40, 282)
        if math.hypot(gx - cx, (gy - cy) * 1.4) < 218:
            d.point([(gx, gy)], fill=AMBER if i % 5 == 0 else ICE)
    return snap(img)


def triptych():
    panels = [('root — home, orbital diagram', compose_root_no_lease()),
              ('node-a / archive — inhabited',
               Image.open(os.path.join(SNAP, 'node-a-k3-cast.png'))),
              ('node-b / relay — example states',
               Image.open(os.path.join(SNAP, 'node-b-k4.png')))]
    bar = 18
    img = Image.new('RGB', (480, 3 * (300 + bar)), VOID0)
    d = ImageDraw.Draw(img)
    for i, (label, panel) in enumerate(panels):
        y = i * (300 + bar)
        d.text((12, y + 4), label, font=mono(10), fill=TEXT)
        d.line([0, y + bar - 1, 480, y + bar - 1], fill=TRACE)
        img.paste(panel.convert('RGB'), (0, y + bar))
    return img


def qa_overlay():
    """Node-a debug view from layouts.json + manifest: the integration
    contract drawn on the inhabited proof."""
    manifest = json.load(open(os.path.join(HERE, 'manifest.json')))
    room = LAYOUTS['rooms']['node-a']
    img = Image.open(os.path.join(SNAP, 'node-a-k3-cast.png')) \
        .convert('RGBA')
    # dim the proof so debug lines carry
    img = Image.blend(img, Image.new('RGBA', img.size, (4, 8, 18, 255)),
                      0.45)
    d = ImageDraw.Draw(img, 'RGBA')
    for p in room['placements']:
        if p.get('role') not in ('cache', 'gate', 'port', 'lease'):
            continue
        s = manifest['sprites'][p['sprite']]
        fx, fy = p['foot']
        fp = s['footprint']
        # footprint (cyan dashed): bottom-centre at footpoint
        x0, y0 = fx - fp['w'] // 2, fy - fp['h']
        for x in range(x0, x0 + fp['w'], 6):
            d.line([x, y0, min(x + 3, x0 + fp['w']), y0], fill=(64, 224, 208))
            d.line([x, fy, min(x + 3, x0 + fp['w']), fy],
                   fill=(64, 224, 208))
        for y in range(y0, fy, 6):
            d.line([x0, y, x0, min(y + 3, fy)], fill=(64, 224, 208))
            d.line([x0 + fp['w'], y, x0 + fp['w'], min(y + 3, fy)],
                   fill=(64, 224, 208))
        # occluder (red outline), offset from footpoint
        if 'occluder' in s:
            o = s['occluder']
            d.rectangle([fx + o['x'], fy + o['y'],
                         fx + o['x'] + o['w'], fy + o['y'] + o['h']],
                        outline=(255, 80, 36), width=1)
        # interact point (green dot)
        if 'interact' in s:
            ix, iy = fx + s['interact'][0], fy + s['interact'][1]
            d.ellipse([ix - 2, iy - 2, ix + 2, iy + 2], fill=GREEN)
        # emissive points (ice dots), sprite-local -> frame
        for ex, ey in s.get('emissive', []):
            px, py = fx - s['anchor'][0] + ex, fy - s['anchor'][1] + ey
            d.point([(px, py)], fill=ICE)
        # footpoint (amber cross)
        d.line([fx - 4, fy, fx + 4, fy], fill=AMBER, width=1)
        d.line([fx, fy - 4, fx, fy + 4], fill=AMBER, width=1)
    # patrol (green polyline + numbered waypoints)
    wps = room['patrol']['waypoints']
    d.line([tuple(w) for w in wps] + [tuple(wps[0])], fill=GREEN, width=1)
    for i, (x, y) in enumerate(wps):
        d.ellipse([x - 3, y - 3, x + 3, y + 3], outline=GREEN)
        d.text((x + 5, y - 5), str(i), font=mono(9), fill=GREEN)
    # fox entry
    ex, ey = room['fox_entry']
    d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], outline=AMBER)
    d.text((ex + 8, ey - 5), 'fox entry', font=mono(9), fill=AMBER)
    # legend
    d.rectangle([8, 8, 252, 62], fill=(4, 8, 18, 220), outline=TRACE)
    lines = [('k5 qa — node-a integration contract', TEXT),
             ('amber +  footpoint (anchor)    cyan - - footprint', AMBER),
             ('red [] occluder (cone)         green . interact', (255, 120, 90)),
             ('green line patrol (adopted)    ice . emissive', GREEN)]
    for i, (text, colour) in enumerate(lines):
        d.text((14, 13 + i * 12), text, font=mono(9), fill=colour)
    return snap(img)


def main():
    with open(os.path.join(HERE, 'layouts.json'), 'w') as f:
        json.dump(LAYOUTS, f, indent=2, sort_keys=True)
        f.write('\n')
    for name, img in [('triptych-k5', triptych()), ('k5-qa', qa_overlay())]:
        img.save(os.path.join(SNAP, f'{name}.png'))
        img.resize((img.width * 2, img.height * 2), Image.NEAREST) \
            .save(os.path.join(SNAP, f'{name}-2x.png'))
        print(f'{name}: {img.width}x{img.height}')


if __name__ == '__main__':
    main()
