#!/usr/bin/env python3
"""Everywhen kit K4 — root chamber + node-b families (seeded, deterministic).

Generates:
  sheets/kit-root.png    circular warm-cored root vocabulary: wake dais,
                         core, fragment shards (lit/dim/unknown),
                         constellation socket, radial traces, uplink ring
                         (idle/active), root gates to node-a / node-b,
                         chamber arc segment
  sheets/kit-nodeb.png   node-b relay families x closed/ajar/searched +
                         reflections. Grounded in snapshots/
                         room05-node-b-opening-2x.png ("node-b / relay",
                         two tall racks, two low bins, home west, exit
                         east) and DECISIONS.md (34x70 racks in node-b;
                         clocktower-rack hybrid carries the family).
                         Exact logic names/footprints for node-b are not
                         recorded locally — addresses below are kit
                         proposals for Ellie, not claims about her logic.
  manifest.json          merged entries
  snapshots/root-k4.png (+2x)     root chamber composed 480x300
  snapshots/node-b-k4.png (+2x)   node-b composed, example states only —
                         truth/decoy stay logic parameters, never baked
  snapshots/k4-contact-sheet.png (+2x)  new sprites + K3-polished fox
                         N/S + red-orange alert daemon

Grammar: round/radial/warm = home, against node-a's angular cold archive.
Warm ration holds: amber core/fragment/lease, fox the only warm body.
K3 polish (Ellie's notes) lives in build_k3_cast.py; this builder only
shows it. Rerunning regenerates identical output.
"""
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_k1_base import (AMBER, CREAM, DIM, GATE, GATE_D, GREEN, GREEN_D,
                           ICE, INK, LIVE, METAL0, METAL1, METAL2, PLANE1,
                           PLANE2, PLANE3, SPEC, TEXT, TRACE, VOID0, VOID1,
                           VOID3, compose_scene, mono, pack_sheet, packet)
from build_k2_blocks import (STATES, TOP, ajar_overlay, carcass, label_plate,
                             lit, reflection)
from build_k2_blocks import build_sprites as block_sprites
from build_k3_cast import build_sprites as cast_sprites

AMBER_D = (140, 84, 32)
WARM_FLOOR = (26, 30, 34)


def seeded(name):
    return random.Random('k4:' + name)


def sprite(name, img, anchor=None, footprint=None, occluder=None,
           interact=None, **extra):
    s = {'name': name, 'img': img,
         'anchor': anchor or [img.width // 2, img.height],
         'footprint': footprint or {'w': img.width, 'h': img.height},
         'occluder': occluder, 'interact': interact}
    s.update(extra)
    return s


# ---------------------------------------------------------------- root
def dais():
    """104x72 wake dais: concentric rings, radial ticks, amber heart."""
    img = Image.new('RGBA', (104, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    cx, cy = 52, 36
    d.ellipse([2, 4, 102, 68], fill=(18, 34, 44, 255), outline=METAL2, width=2)
    d.ellipse([12, 11, 92, 61], fill=(14, 30, 42, 255), outline=TRACE, width=2)
    d.ellipse([24, 18, 80, 54], outline=GREEN_D, width=2)
    d.ellipse([34, 24, 70, 48], fill=(30, 36, 38, 255), outline=AMBER_D, width=2)
    # radial ticks between the outer rings
    for k in range(16):
        a = math.radians(k * 22.5)
        x1, y1 = cx + 44 * math.cos(a), cy + 28 * math.sin(a)
        x2, y2 = cx + 49 * math.cos(a), cy + 31 * math.sin(a)
        d.line([x1, y1, x2, y2], fill=LIVE if k % 4 == 0 else TRACE, width=2)
    # warm heart, rationed: dim pool, bright centre the fox wakes on
    d.ellipse([42, 29, 62, 43], fill=(120, 74, 30, 110))
    d.ellipse([47, 32, 57, 40], fill=(200, 128, 48, 160))
    d.ellipse([50, 34, 54, 38], fill=AMBER)
    return img


def core():
    """36x36 root core: the chamber's warm heart as a placeable object."""
    img = Image.new('RGBA', (36, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([2, 2, 34, 34], outline=GREEN_D, width=2)
    for k in range(8):
        a = math.radians(k * 45)
        d.line([18 + 13 * math.cos(a), 18 + 13 * math.sin(a),
                18 + 16 * math.cos(a), 18 + 16 * math.sin(a)],
               fill=TRACE, width=2)
    d.ellipse([8, 8, 28, 28], fill=(90, 54, 22, 120), outline=AMBER_D, width=2)
    d.ellipse([12, 12, 24, 24], fill=AMBER)
    d.ellipse([15, 15, 21, 21], fill=CREAM)
    return img


def fragment(kind):
    """16x16 constellation shard: lit (recovered), dim (known, unlit),
    unknown (the den wall's '?' — a socket that has not answered)."""
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    diamond = [(8, 1), (14, 8), (8, 15), (2, 8)]
    if kind == 'lit':
        d.polygon(diamond, fill=AMBER, outline=CREAM)
        d.polygon([(8, 4), (11, 8), (8, 12), (5, 8)], fill=CREAM)
        d.point([(8, 8)], fill=(255, 255, 255))
    elif kind == 'dim':
        d.polygon(diamond, fill=(16, 38, 50), outline=TRACE)
        d.point([(8, 8)], fill=LIVE)
    else:
        d.polygon(diamond, outline=DIM)
        d.text((6, 3), '?', font=mono(9), fill=DIM)
    return img


def socket():
    """24x24 empty shard socket: a ring waiting for a fragment."""
    img = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([3, 3, 21, 21], outline=METAL2, width=2)
    d.ellipse([8, 8, 16, 16], outline=TRACE)
    for k in range(4):
        a = math.radians(k * 90 + 45)
        d.point([(12 + 10 * math.cos(a), 12 + 10 * math.sin(a))], fill=LIVE)
    return img


def radial_trace(diag=False):
    """Trace piece pointing away from the core: straight 40x12, or
    diagonal 32x32 for the 45-degree spokes."""
    if not diag:
        img = Image.new('RGBA', (40, 12), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.line([0, 6, 39, 6], fill=TRACE, width=2)
        d.line([0, 3, 39, 3], fill=(15, 50, 64))
        packet(d, 20, 6)
        d.rectangle([36, 4, 38, 8], fill=LIVE)
        return img
    img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([2, 29, 29, 2], fill=TRACE, width=2)
    d.line([2, 25, 25, 2], fill=(15, 50, 64))
    packet(d, 16, 16)
    d.rectangle([26, 2, 29, 5], fill=LIVE)
    return img


def uplink(active):
    """56x56 uplink ring: dial a node. Idle is green/teal; active wears
    an amber centre — a link held open spends warm, briefly."""
    img = Image.new('RGBA', (56, 56), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    cx = cy = 28
    d.ellipse([4, 4, 52, 52], fill=(10, 28, 34, 200), outline=GREEN_D, width=2)
    d.ellipse([11, 11, 45, 45], outline=GREEN if active else TRACE, width=2)
    for k in range(12):
        a = math.radians(k * 30)
        r1, r2 = (20, 24) if k % 3 else (19, 25)
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                cx + r2 * math.cos(a), cy + r2 * math.sin(a)],
               fill=GREEN if k % 3 == 0 else TRACE, width=2)
    if active:
        d.ellipse([21, 21, 35, 35], fill=(120, 74, 30, 130), outline=AMBER, width=2)
        d.ellipse([25, 25, 31, 31], fill=CREAM)
    else:
        d.ellipse([22, 22, 34, 34], outline=TRACE, width=2)
        d.rectangle([26, 26, 30, 30], fill=GREEN)
    return img


def root_gate(which):
    """30x56 root-side gate: an arched ring door in the chamber wall.
    'a' is green (archive), 'b' purple (relay permission) — the far
    chamber's colour glimpsed before stepping through."""
    img = Image.new('RGBA', (30, 56), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rim, dark = (GREEN, (8, 34, 26)) if which == 'a' else (GATE, GATE_D)
    d.rectangle([1, 6, 28, 55], fill=dark, outline=rim, width=2)
    d.ellipse([1, 0, 28, 18], fill=dark, outline=rim, width=2)
    d.rectangle([3, 9, 26, 14], fill=dark)
    d.rectangle([5, 10, 24, 51], outline=TRACE if which == 'a' else (90, 76, 130))
    cx, cy = 15, 30
    for r, c in [(9, rim), (6, TRACE if which == 'a' else GATE)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=2)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=rim)
    d.text((12, 44), which, font=mono(9), fill=rim)
    return img


def chamber_arc():
    """64x32 boundary arc segment: the round wall, tileable along a curve."""
    img = Image.new('RGBA', (64, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(x, 26 - 18 * math.sin(math.pi * x / 63)) for x in range(64)]
    d.line([(x, y + 5) for x, y in pts], fill=VOID3, width=2)
    d.line(pts, fill=METAL2, width=3)
    for x in (10, 32, 54):
        y = 26 - 18 * math.sin(math.pi * x / 63)
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=LIVE)
    return img


def build_root_sprites():
    S = [
        sprite('root-dais', dais(), anchor=[52, 36],
               interact=[0, 0], emissive=[[52, 36]]),
        sprite('root-core', core(), anchor=[18, 18], interact=[0, 0],
               emissive=[[18, 18]]),
        sprite('fragment-lit', fragment('lit'), anchor=[8, 8],
               interact=[0, 0], emissive=[[8, 8]], states=['lit', 'dim', 'unknown']),
        sprite('fragment-dim', fragment('dim'), anchor=[8, 8],
               interact=[0, 0], states=['lit', 'dim', 'unknown']),
        sprite('fragment-unknown', fragment('unknown'), anchor=[8, 8],
               interact=[0, 0], states=['lit', 'dim', 'unknown']),
        sprite('shard-socket', socket(), anchor=[12, 12], interact=[0, 0]),
        sprite('trace-radial', radial_trace(), anchor=[0, 6]),
        sprite('trace-radial-diag', radial_trace(diag=True), anchor=[2, 30]),
        sprite('uplink-idle', uplink(False), anchor=[28, 28],
               interact=[0, 0], emissive=[[28, 28]],
               states=['idle', 'active']),
        sprite('uplink-active', uplink(True), anchor=[28, 28],
               interact=[0, 0], emissive=[[28, 28]],
               states=['idle', 'active']),
        sprite('root-gate-a', root_gate('a'), anchor=[15, 56],
               occluder={'x': -15, 'y': -56, 'w': 30, 'h': 56},
               interact=[0, -28]),
        sprite('root-gate-b', root_gate('b'), anchor=[15, 56],
               occluder={'x': -15, 'y': -56, 'w': 30, 'h': 56},
               interact=[0, -28]),
        sprite('chamber-arc', chamber_arc(), anchor=[32, 32]),
    ]
    return S


# ---------------------------------------------------------------- node-b
# name, family, w, h, label — kit proposals (see module docstring)
NODEB = [
    ('relay-0x40', 'rack', 34, 70, '0x40'),
    ('relay-0x41', 'rack-b', 34, 70, '0x41'),
    ('mem-0x42', 'bin', 64, 32, 'mem/0x42'),
    ('mem-0x43', 'trunk', 76, 34, 'mem/0x43'),
]


def nodeb_detail(d, family, w, h, state, label, rng):
    fy = TOP
    if family == 'rack':
        # monolith kin: relay glyph where the clock was, grille rows below
        cx, cy = w // 2, fy + 12
        d.polygon([(cx, cy - 8), (cx + 7, cy), (cx, cy + 8), (cx - 7, cy)],
                  outline=lit(state, GREEN), width=2)
        d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=lit(state, GREEN))
        for r in range(4):
            y = fy + 26 + r * 9
            d.rectangle([5, y, w - 9, y + 5], fill=INK, outline=METAL2)
            for c in range(3):
                if rng.random() < 0.7:
                    d.rectangle([7 + c * 6, y + 2, 10 + c * 6, y + 3],
                                fill=lit(state, LIVE if c == 0 else TRACE))
        label_plate(d, w, h, label, state)
    elif family == 'rack-b':
        # LED column + horizontal slot stack; cable stub arcing off the top
        for r in range(6):
            y = fy + 6 + r * 8
            d.rectangle([6, y, 9, y + 3],
                        fill=lit(state, GREEN if r % 2 == 0 else LIVE))
            d.rectangle([13, y, w - 8, y + 4], fill=INK, outline=METAL2)
            if rng.random() < 0.75:
                ln = rng.randint(4, w - 24)
                d.rectangle([14, y + 1, 14 + ln, y + 3],
                            fill=lit(state, TRACE if r % 2 else LIVE))
        label_plate(d, w, h, label, state)
    elif family == 'bin':
        # open rim, contents hinted as dim masses — never readable objects
        d.rectangle([4, fy + 3, w - 8, fy + 13], fill=INK, outline=METAL2)
        for i in range(5):
            x = 7 + i * 11
            hh = rng.randint(3, 7)
            d.rectangle([x, fy + 13 - hh, x + 8, fy + 12],
                        fill=lit(state, (30, 62, 78), (20, 36, 48)))
            if rng.random() < 0.5:
                d.point([(x + 3, fy + 11 - hh)], fill=lit(state, LIVE))
        d.line([4, fy + 15, w - 8, fy + 15], fill=SPEC if state != 'searched' else METAL2)
        label_plate(d, w, h, label, state)
    elif family == 'trunk':
        # long low lid: seams, vent slats, two latch glyphs
        for x in (w // 3, 2 * w // 3):
            d.line([x, fy + 2, x, fy + h - 15], fill=METAL0, width=2)
        for r in range(2):
            y = fy + 4 + r * 5
            d.rectangle([6, y, w - 26, y + 2], fill=INK)
            d.line([6, y + 3, w - 26, y + 3], fill=lit(state, (70, 130, 160)))
        for x in (w // 3 - 3, 2 * w // 3 - 3):
            d.rectangle([x, fy + 13, x + 6, fy + 17], fill=INK,
                        outline=lit(state, SPEC, METAL2))
        label_plate(d, w, h, label, state)


def nodeb_block(family, w, h, label, state, name):
    img = Image.new('RGBA', (w, h + TOP), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    carcass(d, w, h, state)
    nodeb_detail(d, family, w, h, state, label, seeded(name + state))
    leds = [(3, TOP + 3), (w - 7, TOP + 3)]
    for lx, ly in leds:
        d.rectangle([lx, ly, lx + 1, ly + 1], fill=lit(state, GREEN))
    if state == 'ajar':
        if w < 40:  # narrow rack: slim door crack, not half the carcass
            dd = ImageDraw.Draw(img, 'RGBA')
            dd.rectangle([w - 9, TOP + 3, w - 5, TOP + h - 5],
                         fill=(120, 200, 205, 255))
            dd.rectangle([w - 8, TOP + 5, w - 6, TOP + h - 7],
                         fill=(185, 235, 230, 255))
            dd.polygon([(w - 5, TOP + 3), (w, TOP + 7), (w, TOP + h - 1),
                        (w - 5, TOP + h - 5)], fill=METAL2, outline=SPEC)
        else:
            ajar_overlay(img, w, h)
    return img, leds


def build_nodeb_sprites():
    sprites = []
    for name, family, w, h, label in NODEB:
        for state in STATES:
            img, leds = nodeb_block(family, w, h, label, state, name)
            sprites.append(sprite(
                f'{name}-{state}', img, anchor=[w // 2, h + TOP],
                footprint={'w': w, 'h': h},
                occluder={'x': -w // 2, 'y': -(h + TOP), 'w': w, 'h': h + TOP},
                interact=[0, -h // 2], emissive=leds, states=STATES,
                reflection_h=max(6, int((h + TOP) * 0.38))))
        ref = reflection(nodeb_block(family, w, h, label, 'closed', name)[0])
        sprites.append(sprite(f'{name}-reflection', ref, anchor=[w // 2, 0],
                              footprint={'w': w, 'h': ref.height}))
    return sprites


# ---------------------------------------------------------------- proofs
def snap(img):
    return img.convert('RGB').quantize(colors=160, method=Image.MEDIANCUT,
                                       dither=Image.NONE).convert('RGB')


def compose_root(root, cast):
    by = {s['name']: s['img'] for s in root}
    cast_by = {s['name']: s['img'] for s in cast}
    W, H = 480, 300
    img = Image.new('RGB', (W, H), VOID0)
    d = ImageDraw.Draw(img, 'RGBA')
    rng = seeded('root-proof')
    cx, cy = 232, 168
    # floor: radial falloff, warmest at the dais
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
    # chamber floor + boundary: filled disc, double ellipse, round = safe
    d.ellipse([cx - 222, cy - 138, cx + 222, cy + 138], fill=(11, 28, 40))
    d.ellipse([cx - 222, cy - 138, cx + 222, cy + 138], outline=METAL2, width=2)
    d.ellipse([cx - 214, cy - 131, cx + 214, cy + 131], outline=VOID3)
    d.ellipse([cx - 168, cy - 102, cx + 168, cy + 102], outline=(18, 44, 58))
    d.ellipse([cx - 112, cy - 68, cx + 112, cy + 68], outline=(20, 52, 66))
    for k in range(24):
        a = math.radians(k * 15)
        x, y = cx + 222 * math.cos(a), cy + 138 * math.sin(a)
        if k % 6 == 0:
            d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=LIVE)
    # radial spokes: dais to gates, uplink, constellation
    for tx, ty in [(44, 168), (420, 168), (384, 88), (232, 52), (92, 84),
                   (104, 244), (232, 262), (352, 240)]:
        d.line([cx, cy, tx, ty], fill=(15, 50, 64), width=2)
        packet(d, (cx + tx) // 2, (cy + ty) // 2)
    # fragment constellation arc, north: lit, dim, unknown, socket
    nodes = [(128, 66, 'fragment-lit'), (172, 50, 'fragment-dim'),
             (232, 44, 'fragment-lit'), (292, 50, 'fragment-unknown'),
             (336, 66, 'shard-socket')]
    pts = [(x, y) for x, y, _ in nodes]
    d.line(pts, fill=TRACE, width=1)
    for x, y, name in nodes:
        s = by[name]
        img.paste(s, (x - s.width // 2, y - s.height // 2), s)
    d.text((196, 24), 'root', font=mono(10), fill=GREEN)
    # gates west (node-a, green) and east (node-b, purple)
    img.paste(by['root-gate-a'], (28, 140), by['root-gate-a'])
    img.paste(by['root-gate-b'], (406, 140), by['root-gate-b'])
    d.text((24, 200), 'node-a', font=mono(9), fill=GREEN)
    d.text((402, 200), 'node-b', font=mono(9), fill=(170, 155, 210))
    # south arc: empty sockets waiting for shards not yet recovered,
    # root core shrine on the south spoke
    for x, y in [(128, 246), (176, 262), (288, 262), (336, 246)]:
        s_ = by['shard-socket']
        img.paste(s_, (x - 12, y - 12), s_)
    img.paste(by['root-core'], (cx - 18, 244), by['root-core'])
    # uplink ring north-east, idle; lease pylon south-east of the dais
    img.paste(by['uplink-idle'], (364, 60), by['uplink-idle'])
    d.text((372, 118), 'uplink', font=mono(9), fill=DIM)
    img.paste(cast_by['lease-full'], (316, 208), cast_by['lease-full'])
    # dais + fox waking at its heart, lease ring full; warm glow pool
    d.ellipse([cx - 72, cy - 44, cx + 72, cy + 44], outline=(120, 74, 30, 90), width=2)
    img.paste(by['root-dais'], (cx - 52, cy - 36), by['root-dais'])
    d.ellipse([cx - 18, cy + 6, cx + 18, cy + 16], fill=(0, 0, 0, 90))
    img.paste(cast_by['lease-ring-full'], (cx - 20, cy - 20),
              cast_by['lease-ring-full'])
    img.paste(cast_by['fox-s-1'], (cx - 16, cy - 17), cast_by['fox-s-1'])
    # glints, 1-in-5 warm
    for i in range(22):
        gx, gy = rng.randrange(30, 450), rng.randrange(40, 282)
        if math.hypot(gx - cx, (gy - cy) * 1.4) < 218:
            d.point([(gx, gy)], fill=AMBER if i % 5 == 0 else ICE)
    return snap(img)


def compose_nodeb(nodeb, cast):
    by = {s['name']: s['img'] for s in nodeb}
    cast_by = {s['name']: s['img'] for s in cast}
    blocks = {s['name']: s['img'] for s in block_sprites()}
    scene = compose_scene(ghosts=False, annotations=False).convert('RGBA')
    d = ImageDraw.Draw(scene, 'RGBA')
    d.text((24, 84), 'node-b / relay', font=mono(10), fill=TEXT)
    # arrangement for the proof only (not a logic claim): racks north,
    # bin + trunk south, lane between — node-a's grammar, relay dress
    placed = [('relay-0x40', 84, 104, 'closed'),
              ('relay-0x41', 176, 104, 'closed'),
              ('mem-0x42', 150, 232, 'ajar'),
              ('mem-0x43', 292, 230, 'searched')]
    dims = {n: (w, h) for n, f, w, h, l in NODEB}
    for name, x, y, state in placed:
        w, h = dims[name]
        d.ellipse([x - 2, y + h - 2, x + w + 2, y + h + 3], fill=(0, 0, 0, 70))
        scene.alpha_composite(by[f'{name}-reflection'], (x, y + h + 1))
    for name, x, y, state in placed:
        scene.alpha_composite(by[f'{name}-{state}'], (x, y - TOP))
    # decoy spill pool in front of the ajar bin (example state)
    d.polygon([(198, 264), (212, 264), (218, 272), (192, 272)],
              fill=(120, 200, 205, 36))
    # truth sparkle on relay-0x41 (example only)
    scene.alpha_composite(blocks['truth-sparkle'], (200, 98))
    # daemon north-east watching the lane; fox crossing west of it
    d.ellipse([330, 206, 358, 214], fill=(0, 0, 0, 90))
    scene.alpha_composite(cast_by['daemon-w'], (330, 184))
    d.ellipse([240, 206, 276, 216], fill=(0, 0, 0, 90))
    scene.alpha_composite(cast_by['lease-ring-mid'], (238, 180))
    scene.alpha_composite(cast_by['fox-e-0'], (242, 184))
    scene.alpha_composite(cast_by['lease-full'], (440, 244))
    return snap(scene)


def contact_sheet(root, nodeb, cast):
    by = {s['name']: s['img'] for s in root + nodeb}
    cast_by = {s['name']: s['img'] for s in cast}
    sheet = Image.new('RGB', (560, 712), (6, 14, 24))
    d = ImageDraw.Draw(sheet)
    d.text((10, 4), 'root chamber', font=mono(10), fill=TEXT)
    x = 10
    for name in ['root-dais', 'root-core', 'uplink-idle', 'uplink-active',
                 'root-gate-a', 'root-gate-b']:
        img = by[name]
        sheet.paste(img, (x, 22), img)
        d.text((x, 98), name, font=mono(8), fill=DIM)
        x += max(img.width, 62) + 8
    x = 10
    for name in ['fragment-lit', 'fragment-dim', 'fragment-unknown',
                 'shard-socket', 'trace-radial', 'trace-radial-diag',
                 'chamber-arc']:
        img = by[name].resize((by[name].width * 2, by[name].height * 2),
                              Image.NEAREST)
        sheet.paste(img, (x, 118), img)
        d.text((x, 186), name.replace('fragment-', 'frag-').replace('trace-', ''), font=mono(8), fill=DIM)
        x += img.width + 14
    d.text((10, 204), 'node-b relay families (rows) x states (cols)',
           font=mono(10), fill=TEXT)
    for j, state in enumerate(STATES):
        d.text((120 + j * 110, 220), state, font=mono(9), fill=DIM)
    y = 236
    for name, family, w, h, label in NODEB:
        d.text((10, y + 20), f'{label}', font=mono(9), fill=DIM)
        d.text((10, y + 32), family, font=mono(8), fill=DIM)
        for j, state in enumerate(STATES):
            img = by[f'{name}-{state}']
            cx = 110 + j * 110 + (100 - w) // 2
            sheet.paste(img, (cx, y + (82 - img.height)), img)
        y += 86
    d.text((10, y + 6), 'K3 polish: fox n/s (cheeks narrow, ears spread) + alert',
           font=mono(10), fill=TEXT)
    x = 10
    for name in ['fox-n-0', 'fox-n-1', 'fox-s-0', 'fox-s-1', 'daemon-alert']:
        img = cast_by[name].resize((56, 56), Image.NEAREST)
        sheet.paste(img, (x, y + 26), img)
        d.text((x + 4, y + 86), name, font=mono(8), fill=DIM)
        x += 72
    return sheet


def main():
    root = build_root_sprites()
    nodeb = build_nodeb_sprites()
    cast = cast_sprites()
    os.makedirs(os.path.join(HERE, 'sheets'), exist_ok=True)
    snap_dir = os.path.join(HERE, 'snapshots')
    os.makedirs(snap_dir, exist_ok=True)
    entries = {}
    for sprites, sheet_name in [(root, 'kit-root.png'),
                                (nodeb, 'kit-nodeb.png')]:
        e, size = pack_sheet(sprites, os.path.join(HERE, 'sheets', sheet_name))
        for s in sprites:
            for k in ('emissive', 'states', 'reflection_h'):
                if s.get(k):
                    e[s['name']][k] = s[k]
        entries.update(e)
        print(f'{sheet_name}: {len(e)} sprites, sheet {size[0]}x{size[1]}')
    manifest_path = os.path.join(HERE, 'manifest.json')
    manifest = {'kit': 'everywhen', 'version': 1, 'sprites': {}}
    if os.path.exists(manifest_path):
        with open(manifest_path) as f:
            manifest = json.load(f)
    manifest['sprites'].update(entries)
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    for name, img in [('root-k4', compose_root(root, cast)),
                      ('node-b-k4', compose_nodeb(nodeb, cast))]:
        img.save(os.path.join(snap_dir, name + '.png'))
        img.resize((960, 600), Image.NEAREST).save(
            os.path.join(snap_dir, name + '-2x.png'))
        print(f'{name}: 480x300, {len(img.getcolors(100000))} colours')
    sheet = contact_sheet(root, nodeb, cast)
    sheet.save(os.path.join(snap_dir, 'k4-contact-sheet.png'))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(
        os.path.join(snap_dir, 'k4-contact-sheet-2x.png'))
    print(f'manifest total {len(manifest["sprites"])}')


if __name__ == '__main__':
    main()
