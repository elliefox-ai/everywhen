#!/usr/bin/env python3
"""Everywhen kit K1 — base kit builder (seeded, deterministic).

Generates:
  kit/sheets/kit-base.png   alpha sprite sheet (tiles, traces, boundary,
                            root port, gate, readouts, packets, cables)
  kit/manifest.json         sprite rects + anchors (merged, K1 entries)
  snapshots/node-a-k1-base.png / -2x.png
                            node-a recomposed empty on the K0 arrangement,
                            cache footprints ghosted for review

Palette and grammar per K0-paper.md. Native pixels, no anti-aliasing
except text. Rerunning regenerates identical output.
"""
import json
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
rng = random.Random(20261229)

# palette (K0 ramps)
VOID0 = (4, 8, 18); VOID1 = (10, 20, 29); VOID2 = (18, 34, 46); VOID3 = (28, 52, 68)
PLANE0 = (8, 24, 38); PLANE1 = (14, 34, 51); PLANE2 = (22, 48, 63); PLANE3 = (31, 66, 86)
TRACE = (24, 110, 120); LIVE = (64, 224, 208); ICE = (150, 210, 230)
METAL0 = (13, 30, 48); METAL1 = (23, 48, 61); METAL2 = (36, 80, 107); SPEC = (127, 184, 204)
GREEN_D = (29, 74, 56); GREEN = (57, 242, 160)
AMBER = (255, 179, 71); CREAM = (255, 233, 184)
GATE = (128, 110, 172); GATE_D = (34, 27, 54)
TEXT = (150, 190, 205); DIM = (90, 120, 140); INK = (3, 6, 12)

mono = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', s)


def dashed_rect(d, x, y, w, h, colour, dash=4, gap=3):
    for i in range(0, w, dash + gap):
        d.line([x + i, y, min(x + i + dash, x + w), y], fill=colour)
        d.line([x + i, y + h, min(x + i + dash, x + w), y + h], fill=colour)
    for i in range(0, h, dash + gap):
        d.line([x, y + i, x, min(y + i + dash, y + h)], fill=colour)
        d.line([x + w, y + i, x + w, min(y + i + dash, y + h)], fill=colour)


def packet(d, cx, cy, colour=LIVE):
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=colour)
    d.point([(cx - 3, cy), (cx + 3, cy), (cx, cy - 3), (cx, cy + 3)], fill=TRACE)


def readout(d, x, y, variant):
    """72x24 boundary readout panel, three variants (not one stamp)."""
    d.rectangle([x, y, x + 71, y + 23], fill=VOID1, outline=METAL2)
    d.line([x, y, x + 71, y], fill=TRACE)
    if variant == 0:      # bars
        for i, (ln, c) in enumerate([(46, LIVE), (30, GREEN), (54, METAL2)]):
            d.rectangle([x + 6, y + 5 + i * 6, x + 6 + ln, y + 7 + i * 6], fill=c)
    elif variant == 1:    # dots + trace
        for i in range(5):
            c = GREEN if i % 2 == 0 else AMBER if i == 3 else TRACE
            d.rectangle([x + 7 + i * 9, y + 5, x + 10 + i * 9, y + 8], fill=c)
        d.line([x + 6, y + 17, x + 34, y + 17, x + 34, y + 12, x + 64, y + 12], fill=TRACE, width=2)
        packet(d, x + 52, y + 12)
    else:                 # glyph columns
        for col in range(6):
            for row in range(3):
                if rng.random() < 0.55:
                    c = LIVE if rng.random() < 0.25 else METAL2
                    d.rectangle([x + 6 + col * 11, y + 5 + row * 6,
                                 x + 11 + col * 11, y + 7 + row * 6], fill=c)


def root_port(d, x, y):
    """26x44 root port: green ring in the boundary, alive."""
    d.rectangle([x, y, x + 25, y + 43], fill=(8, 34, 26), outline=GREEN_D, width=2)
    d.rectangle([x + 3, y + 3, x + 22, y + 40], outline=TRACE)
    cx, cy = x + 13, y + 22
    for r, c in [(10, GREEN_D), (7, GREEN), (4, TRACE)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=2)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=GREEN)
    for ty in (y + 6, y + 36):
        d.line([x + 5, ty, x + 9, ty], fill=GREEN_D)
        d.line([x + 17, ty, x + 21, ty], fill=GREEN_D)


def gate(d, x, y, locked=True):
    """30x56 permission gate wearing its glyph."""
    d.rectangle([x, y, x + 29, y + 55], fill=GATE_D, outline=GATE, width=2)
    d.rectangle([x + 3, y + 3, x + 26, y + 52], outline=(90, 76, 130))
    for sy in range(y + 8, y + 52, 8):   # barrier slats
        d.line([x + 5, sy, x + 24, sy], fill=(70, 58, 104), width=2)
    cx, cy = x + 15, y + 28
    d.polygon([(cx, cy - 10), (cx + 7, cy), (cx, cy + 10), (cx - 7, cy)],
              outline=AMBER if locked else GREEN, width=2)
    if locked:
        d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=AMBER)
    else:
        d.line([cx - 3, cy, cx - 1, cy + 3, cx + 4, cy - 3], fill=GREEN, width=2)
    for ty in (y + 4, y + 48):           # hinge ticks
        d.rectangle([x + 1, ty, x + 4, ty + 4], fill=GATE)
        d.rectangle([x + 25, ty, x + 28, ty + 4], fill=GATE)


def cable(d, x, y, w, variant):
    """Foreground cable silhouette, 16px tall, bottom-anchored."""
    if variant == 0:
        pts = [(x, y + 15), (x + w // 3, y + 6), (x + 2 * w // 3, y + 10), (x + w, y + 15)]
    else:
        pts = [(x, y + 15), (x + w // 4, y + 9), (x + w // 2, y + 13),
               (x + 3 * w // 4, y + 5), (x + w, y + 15)]
    d.polygon(pts + [(x + w, y + 16), (x, y + 16)], fill=INK)
    d.line(pts, fill=VOID3, width=1)


# ---------------------------------------------------------------- sprites
def sprite(name, w, h, draw, anchor=None, footprint=None, occluder=None, interact=None):
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw(ImageDraw.Draw(img))
    return {'name': name, 'img': img, 'anchor': anchor or [w // 2, h],
            'footprint': footprint or {'w': w, 'h': h},
            'occluder': occluder, 'interact': interact}


def build_sprites():
    S = []
    S.append(sprite('tile-void', 32, 32, lambda d: (
        d.rectangle([0, 0, 31, 31], fill=VOID0 + (255,)),
        d.point([(8, 8), (24, 24)], fill=PLANE1))))
    S.append(sprite('tile-grid', 32, 32, lambda d: (
        d.rectangle([0, 0, 31, 31], fill=PLANE0 + (255,)),
        d.point([(0, 0), (16, 0), (0, 16), (16, 16)], fill=PLANE3),
        d.line([0, 31, 31, 31], fill=VOID1), d.line([31, 0, 31, 31], fill=VOID1))))
    S.append(sprite('trace-h', 32, 16, lambda d: (
        d.line([0, 8, 31, 8], fill=TRACE, width=2), packet(d, 16, 8))))
    S.append(sprite('trace-v', 16, 32, lambda d: (
        d.line([8, 0, 8, 31], fill=TRACE, width=2), packet(d, 8, 16))))
    S.append(sprite('trace-corner', 32, 32, lambda d: (
        d.line([0, 16, 16, 16, 16, 31], fill=TRACE, width=2),
        d.rectangle([14, 14, 18, 18], fill=LIVE))))
    S.append(sprite('trace-junction', 32, 32, lambda d: (
        d.line([0, 16, 31, 16], fill=TRACE, width=2),
        d.line([16, 0, 16, 31], fill=TRACE, width=2),
        d.ellipse([12, 12, 20, 20], outline=LIVE, width=2),
        d.rectangle([15, 15, 17, 17], fill=LIVE))))
    S.append(sprite('lane-tile', 32, 28, lambda d: (
        d.rectangle([0, 0, 31, 27], fill=(13, 42, 56, 255)),
        d.line([0, 0, 31, 0], fill=TRACE), d.line([0, 27, 31, 27], fill=TRACE),
        d.line([0, 14, 31, 14], fill=TRACE, width=2),
        d.line([20, 8, 26, 14, 20, 20], fill=PLANE3, width=2))))
    S.append(sprite('boundary-h', 32, 12, lambda d: (
        d.rectangle([0, 4, 31, 7], fill=METAL1), d.line([0, 4, 31, 4], fill=METAL2),
        d.line([0, 8, 31, 8], fill=VOID2), d.rectangle([15, 5, 17, 7], fill=LIVE))))
    S.append(sprite('boundary-v', 12, 32, lambda d: (
        d.rectangle([4, 0, 7, 31], fill=METAL1), d.line([4, 0, 4, 31], fill=METAL2),
        d.line([8, 0, 8, 31], fill=VOID2), d.rectangle([5, 15, 7, 17], fill=LIVE))))
    S.append(sprite('boundary-corner', 24, 24, lambda d: (
        d.line([0, 6, 12, 6, 18, 12, 18, 23], fill=METAL2, width=3),
        d.rectangle([11, 5, 13, 7], fill=LIVE))))
    S.append(sprite('root-port', 26, 44, lambda d: root_port(d, 0, 0),
                    anchor=[13, 44], interact=[0, -22]))
    S.append(sprite('gate-locked', 30, 56, lambda d: gate(d, 0, 0, True),
                    anchor=[15, 56], occluder={'x': -15, 'y': -56, 'w': 30, 'h': 56},
                    interact=[0, -28]))
    S.append(sprite('gate-unlocked', 30, 56, lambda d: gate(d, 0, 0, False),
                    anchor=[15, 56], occluder={'x': -15, 'y': -56, 'w': 30, 'h': 56},
                    interact=[0, -28]))
    for v in range(3):
        S.append(sprite(f'readout-{chr(97 + v)}', 72, 24,
                        lambda d, v=v: readout(d, 0, 0, v), anchor=[36, 24]))
    S.append(sprite('packet', 8, 8, lambda d: packet(d, 4, 4), anchor=[4, 4]))
    S.append(sprite('glint', 8, 8, lambda d: (
        d.line([4, 1, 4, 7], fill=ICE), d.line([1, 4, 7, 4], fill=ICE),
        d.point([(4, 4)], fill=CREAM)), anchor=[4, 4]))
    S.append(sprite('cable-a', 64, 16, lambda d: cable(d, 0, 0, 64, 0), anchor=[32, 16]))
    S.append(sprite('cable-b', 64, 16, lambda d: cable(d, 0, 0, 64, 1), anchor=[32, 16]))
    return S


def pack_sheet(sprites, path):
    """Shelf-pack with 2px gutter; returns manifest entries."""
    gutter, max_w = 2, 256
    x = y = gutter
    shelf_h = 0
    placed = []
    for s in sprites:
        w, h = s['img'].size
        if x + w + gutter > max_w:
            x = gutter; y += shelf_h + gutter; shelf_h = 0
        placed.append((s, x, y))
        x += w + gutter; shelf_h = max(shelf_h, h)
    sheet = Image.new('RGBA', (max_w, y + shelf_h + gutter), (0, 0, 0, 0))
    entries = {}
    for s, px, py in placed:
        sheet.alpha_composite(s['img'], (px, py))
        e = {'sheet': os.path.basename(path),
             'rect': {'x': px, 'y': py, 'w': s['img'].width, 'h': s['img'].height},
             'anchor': s['anchor'], 'footprint': s['footprint']}
        if s['occluder']:
            e['occluder'] = s['occluder']
        if s['interact']:
            e['interact'] = s['interact']
        entries[s['name']] = e
    sheet.save(path)
    return entries, sheet.size


# ---------------------------------------------------------------- scene
FOOTPRINTS = [  # K0 arrangement v1: (x, y, w, h, label)
    (64, 124, 48, 36, 'mem/0x2A'), (252, 112, 46, 58, 'mem/0x2B'),
    (372, 108, 30, 74, 'monolith'), (120, 232, 64, 32, 'mem/0x31'),
    (264, 228, 76, 34, 'mem/0x32'),
]


def compose_scene(ghosts=True, annotations=True):
    W, H = 480, 300
    img = Image.new('RGB', (W, H), VOID0)
    d = ImageDraw.Draw(img, 'RGBA')
    # plane gradient, smooth vertical falloff toward the lane
    for yy in range(H):
        t = 1 - abs(yy - 200) / 220
        c = tuple(int(VOID0[i] + (PLANE1[i] - VOID0[i]) * max(0.0, t) * 0.8) for i in range(3))
        d.line([0, yy, W, yy], fill=c)
    # grid dots
    for gx in range(16, W, 16):
        for gy in range(16, H, 16):
            d.point([(gx, gy)], fill=PLANE2)
    # ambient traces (seeded orthogonal paths, dim)
    for _ in range(11):
        x, y = rng.randrange(24, 440, 8), rng.randrange(104, 276, 8)
        pts = [(x, y)]
        for _ in range(rng.randint(1, 3)):
            if rng.random() < 0.5:
                x = max(20, min(452, x + rng.choice([-1, 1]) * rng.randrange(24, 120, 8)))
            else:
                y = max(100, min(280, y + rng.choice([-1, 1]) * rng.randrange(16, 64, 8)))
            pts.append((x, y))
        d.line(pts, fill=(15, 50, 64), width=1)
        if rng.random() < 0.6:
            packet(d, pts[-1][0], pts[-1][1])
    # bus lane
    d.rectangle([20, 186, 460, 214], fill=(13, 42, 56))
    d.line([20, 186, 460, 186], fill=TRACE); d.line([20, 214, 460, 214], fill=TRACE)
    d.line([20, 200, 460, 200], fill=TRACE, width=2)
    for cx in range(52, 440, 48):
        d.line([cx, 193, cx + 7, 200, cx, 207], fill=PLANE3, width=2)
    for px in (96, 216, 336, 420):
        packet(d, px, 200)
    if annotations:
        d.text((196, 218), 'bus lane', font=mono(9), fill=DIM)
    # aisle guide lines north/south
    for gy in (104, 272):
        for gx in range(28, 440, 12):
            d.line([gx, gy, gx + 6, gy], fill=(20, 56, 72))
    # boundary with corner cuts
    d.rectangle([12, 12, 467, 287], outline=METAL2, width=2)
    d.rectangle([16, 16, 463, 283], outline=VOID3)
    for cx, cy, sx, sy in [(12, 12, 1, 1), (467, 12, -1, 1), (12, 287, 1, -1), (467, 287, -1, -1)]:
        d.polygon([(cx, cy), (cx + 18 * sx, cy), (cx, cy + 18 * sy)], fill=VOID0)
        d.line([cx + 18 * sx, cy, cx, cy + 18 * sy], fill=METAL2, width=2)
        d.rectangle([cx + 8 * sx - 1, cy + 8 * sy - 1, cx + 8 * sx + 1, cy + 8 * sy + 1], fill=LIVE)
    # readouts + node label (top band; HUD zone top-left kept calm)
    for i, rx in enumerate((150, 238, 326)):
        d.line([rx + 36, 16, rx + 36, 24], fill=TRACE)
        readout(d, rx, 24, i)
    if annotations:
        d.text((24, 84), 'node-a / archive', font=mono(10), fill=TEXT)
        d.text((24, 60), 'auditor on patrol', font=mono(9), fill=DIM)
    # cache footprint ghosts (K2 lands here)
    for x, y, w, h, label in (FOOTPRINTS if ghosts else []):
        d.rectangle([x, y, x + w, y + h], fill=(16, 40, 56, 90))
        dashed_rect(d, x, y, w, h, TRACE)
        d.text((x + 4, y + h - 12), label, font=mono(9), fill=DIM)
    # root port + gate (K0 positions)
    root_port(d, 16, 150)
    d.text((16, 138), 'root' if annotations else '', font=mono(9), fill=GREEN)
    gate(d, 436, 150, locked=True)
    d.text((392, 138), 'root/doors' if annotations else '', font=mono(9), fill=(170, 155, 210))
    # fox entry marker (cast lands K3)
    if annotations:
        d.ellipse([54, 244, 66, 256], outline=AMBER, width=1)
        d.text((30, 262), 'fox entry', font=mono(9), fill=AMBER)
    # floor glints (1-in-5 warm)
    for i in range(26):
        gx, gy = rng.randrange(24, 456), rng.randrange(96, 282)
        c = AMBER if i % 5 == 0 else ICE
        d.point([(gx, gy)], fill=c)
        if rng.random() < 0.3:
            d.point([(gx, gy + 1)], fill=c)
    # foreground cables (the reeds)
    for i, cx in enumerate(range(-8, 480, 92)):
        cable(d, cx, 284, 96, i % 2)
    return img


def main():
    sprites = build_sprites()
    entries, size = pack_sheet(sprites, os.path.join(HERE, 'sheets', 'kit-base.png'))
    manifest_path = os.path.join(HERE, 'manifest.json')
    manifest = {'kit': 'everywhen', 'version': 1, 'sprites': {}}
    if os.path.exists(manifest_path):
        with open(manifest_path) as f:
            manifest = json.load(f)
    manifest['sprites'].update(entries)
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    scene = compose_scene().quantize(colors=160, method=Image.MEDIANCUT,
                                     dither=Image.NONE).convert('RGB')
    snap = os.path.join(HERE, 'snapshots')
    scene.save(os.path.join(snap, 'node-a-k1-base.png'))
    scene.resize((960, 600), Image.NEAREST).save(os.path.join(snap, 'node-a-k1-base-2x.png'))
    colours = len(scene.getcolors(maxcolors=100000))
    print(f'kit-base: {len(entries)} sprites, sheet {size[0]}x{size[1]}')
    print(f'scene: 480x300, {colours} colours')


if __name__ == '__main__':
    main()
