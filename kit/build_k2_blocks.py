#!/usr/bin/env python3
"""Everywhen kit K2 — memory-block families builder (seeded, deterministic).

Generates:
  sheets/kit-blocks.png     5 families x closed/ajar/searched + reflections
                            + truth-sparkle overlay
  manifest.json             merged entries (anchors, footprints, occluders,
                            interact, emissive points, states)
  snapshots/node-a-k2-blocks.png (+2x)   node-a with blocks landed;
                            example states only — truth/decoy stay
                            parameters for logic, never baked
  snapshots/k2-contact-sheet.png (+2x)

Grammar per K0-paper.md: top face 6px, front face, side shade, plinth,
contact shadow, reflection strip; states as overlays on one carcass.
Requires build_k1_base.py beside it (palette + base scene).
"""
import json
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_k1_base import (AMBER, CREAM, DIM, GREEN, GREEN_D, ICE, INK, LIVE,
                           METAL0, METAL1, METAL2, SPEC, TEXT, TRACE, VOID1,
                           compose_scene, mono, pack_sheet)

rng = random.Random(20261230)
TOP = 6  # top-face height; sprite canvas is footprint + TOP

# name, family, x, y, w, h, label  (K0 arrangement v1)
BLOCKS = [
    ('mem-0x2a', 'archive', 64, 124, 48, 36, 'mem/0x2A'),
    ('mem-0x2b', 'archive-tall', 252, 112, 46, 58, 'mem/0x2B'),
    ('monolith', 'monolith', 372, 108, 30, 74, '0x00'),
    ('mem-0x31', 'drawer', 120, 232, 64, 32, 'mem/0x31'),
    ('mem-0x32', 'cold', 264, 228, 76, 34, 'mem/0x32'),
]
STATES = ['closed', 'ajar', 'searched']


def lit(state, colour, dim=(26, 52, 68)):
    return dim if state == 'searched' else colour


def carcass(d, w, h, state, cold=False):
    """Shared construction grammar. Canvas w x h+TOP, footprint at y=TOP."""
    face = (16, 38, 52) if cold else METAL1
    if state == 'searched':
        face = (13, 30, 42)
    # top face
    d.polygon([(3, TOP), (6, 0), (w - 1, 0), (w - 4, TOP)],
              fill=(52, 96, 120) if state != 'searched' else (36, 64, 82))
    d.line([6, 0, w - 1, 0], fill=SPEC if state != 'searched' else METAL2)
    # front face + side shade + specular edge
    d.rectangle([0, TOP, w - 1, TOP + h - 1], fill=face, outline=METAL2)
    d.rectangle([w - 4, TOP, w - 1, TOP + h - 1], fill=METAL0)
    d.line([0, TOP, 0, TOP + h - 1], fill=SPEC if state != 'searched' else METAL2)
    # plinth
    d.rectangle([0, TOP + h - 3, w - 1, TOP + h - 1], fill=VOID1)
    d.line([0, TOP + h - 3, w - 1, TOP + h - 3], fill=TRACE if state != 'searched' else METAL0)


def label_plate(d, w, h, text, state):
    d.rectangle([3, TOP + h - 14, min(w - 3, 6 + len(text) * 6), TOP + h - 5], fill=INK)
    d.text((5, TOP + h - 14), text, font=mono(9),
           fill=TEXT if state != 'searched' else DIM)
    if state == 'searched':
        d.line([4, TOP + h - 9, min(w - 4, 5 + len(text) * 6), TOP + h - 9], fill=(200, 90, 70))


def detail(d, family, w, h, state, label):
    fy = TOP
    if family.startswith('archive'):
        cols = max(3, (w - 12) // 9)
        rows = max(2, (h - 22) // 12)
        for c in range(cols):
            for r in range(rows):
                x = 6 + c * 9; y = fy + 5 + r * 12
                on = rng.random() < 0.75
                col = lit(state, LIVE if rng.random() < 0.3 else TRACE)
                d.rectangle([x, y, x + 4, y + 8], fill=INK, outline=METAL2)
                if on:
                    d.rectangle([x + 1, y + 1 + rng.randint(0, 4), x + 3, y + 7], fill=col)
        label_plate(d, w, h, label, state)
    elif family == 'drawer':
        for r in range(2):
            y = fy + 4 + r * 9
            d.rectangle([5, y, w - 9, y + 7], fill=INK, outline=METAL2)
            for c in range(6):
                col = lit(state, GREEN if (c + r) % 3 == 0 else TRACE)
                d.rectangle([8 + c * 9, y + 2, 12 + c * 9, y + 4], fill=col)
            d.line([w // 2 - 6, y + 6, w // 2 + 6, y + 6], fill=SPEC)
        label_plate(d, w, h, label, state)
    elif family == 'cold':
        for r in range(4):
            y = fy + 4 + r * 5
            d.rectangle([6, y, w - 26, y + 2], fill=INK)
            d.line([6, y + 3, w - 26, y + 3], fill=lit(state, (70, 130, 160)))
        # frost gauge
        gx = w - 18
        d.rectangle([gx, fy + 4, gx + 10, fy + 20], fill=INK, outline=METAL2)
        level = 4 if state == 'searched' else 12
        d.rectangle([gx + 2, fy + 20 - level, gx + 8, fy + 18],
                    fill=lit(state, ICE))
        label_plate(d, w, h, label, state)
    elif family == 'monolith':
        # clock glyph
        cx, cy = w // 2, fy + 13
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8],
                  outline=lit(state, ICE), width=2)
        d.line([cx, cy, cx, cy - 5], fill=lit(state, ICE))
        d.line([cx, cy, cx + 4, cy + 2], fill=lit(state, AMBER, (90, 70, 40)))
        for r in range(4):
            y = fy + 28 + r * 9
            d.rectangle([5, y, w - 9, y + 5], fill=INK, outline=METAL2)
            for c in range(3):
                if rng.random() < 0.7:
                    d.rectangle([7 + c * 6, y + 2, 10 + c * 6, y + 3],
                                fill=lit(state, LIVE if c == 0 else TRACE))
        label_plate(d, w, h, label, state)


def ajar_overlay(img, w, h):
    """Decoy spill: door wedge + bright rim + light pool. Cold light,
    equally attractive, never warm."""
    d = ImageDraw.Draw(img, 'RGBA')
    fy = TOP
    # interior glow opening on the right third
    d.rectangle([w - 14, fy + 3, w - 5, fy + h - 5], fill=(120, 200, 205, 255))
    d.rectangle([w - 12, fy + 5, w - 7, fy + h - 7], fill=(185, 235, 230, 255))
    # door slab swung toward viewer
    d.polygon([(w - 5, fy + 3), (w + 0, fy + 8), (w + 0, fy + h - 1), (w - 5, fy + h - 5)],
              fill=METAL2, outline=SPEC)
    # spill pool below the opening (drawn on scene too; sprite carries rim)
    d.polygon([(w - 14, fy + h - 4), (w - 4, fy + h - 4), (w - 1, fy + h - 1), (w - 18, fy + h - 1)],
              fill=(150, 225, 220, 160))


def block_sprite(family, w, h, label, state):
    img = Image.new('RGBA', (w, h + TOP), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    carcass(d, w, h, state, cold=(family == 'cold'))
    detail(d, family, w, h, state, label)
    # corner LEDs (emissive points recorded in manifest)
    leds = [(3, TOP + 3), (w - 7, TOP + 3)]
    for lx, ly in leds:
        d.rectangle([lx, ly, lx + 1, ly + 1],
                    fill=lit(state, GREEN))
    if state == 'ajar':
        ajar_overlay(img, w, h)
    return img, leds


def reflection(img):
    """Squashed, faded flip — the circuit plane remembers."""
    w, h = img.size
    rh = max(6, int(h * 0.38))
    ref = img.transpose(Image.FLIP_TOP_BOTTOM).resize((w, rh), Image.NEAREST)
    alpha = ref.getchannel('A')
    grad = Image.linear_gradient('L').resize((1, rh)).transpose(Image.FLIP_TOP_BOTTOM)
    # fade downward: top of reflection strongest
    fade = Image.new('L', (w, rh))
    for y in range(rh):
        v = int(120 * (1 - y / rh))
        ImageDraw.Draw(fade).line([0, y, w, y], fill=v)
    ref.putalpha(Image.composite(alpha, Image.new('L', (w, rh), 0),
                                 fade.point(lambda v: v * 255 // 120)))
    return ref


def sparkle():
    img = Image.new('RGBA', (12, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([6, 0, 6, 11], fill=AMBER); d.line([0, 6, 11, 6], fill=AMBER)
    d.line([2, 2, 10, 10], fill=(255, 205, 120)); d.line([10, 2, 2, 10], fill=(255, 205, 120))
    d.rectangle([5, 5, 7, 7], fill=CREAM)
    return img


def build_sprites():
    sprites = []
    for name, family, x, y, w, h, label in BLOCKS:
        for state in STATES:
            img, leds = block_sprite(family, w, h, label, state)
            sprites.append({
                'name': f'{name}-{state}', 'img': img,
                'anchor': [w // 2, h + TOP],
                'footprint': {'w': w, 'h': h},
                'occluder': {'x': -w // 2, 'y': -(h + TOP), 'w': w, 'h': h + TOP},
                'interact': [0, -h // 2],
                'emissive': leds, 'states': STATES,
                'reflection_h': max(6, int((h + TOP) * 0.38)),
            })
        ref = reflection(block_sprite(family, w, h, label, 'closed')[0])
        sprites.append({
            'name': f'{name}-reflection', 'img': ref,
            'anchor': [w // 2, 0], 'footprint': {'w': w, 'h': ref.height},
            'occluder': None, 'interact': None,
        })
    sprites.append({'name': 'truth-sparkle', 'img': sparkle(),
                    'anchor': [6, 6], 'footprint': {'w': 12, 'h': 12},
                    'occluder': None, 'interact': None})
    return sprites


def compose_proof(sprites):
    """Node-a with blocks landed. Example states: mem/0x31 ajar (decoy
    dress), mem/0x32 searched, truth sparkle on mem/0x2A — illustrative
    only; logic rolls truth/decoy per session."""
    by_name = {s['name']: s['img'] for s in sprites}
    scene = compose_scene(ghosts=False, annotations=False).convert('RGBA')
    d = ImageDraw.Draw(scene, 'RGBA')
    example = {'mem-0x2a': 'closed', 'mem-0x2b': 'closed', 'monolith': 'closed',
               'mem-0x31': 'ajar', 'mem-0x32': 'searched'}
    # reflections + contact shadows first (under blocks, over plane)
    for name, family, x, y, w, h, label in BLOCKS:
        d.ellipse([x - 2, y + h - 2, x + w + 2, y + h + 3], fill=(0, 0, 0, 70))
        scene.alpha_composite(by_name[f'{name}-reflection'], (x, y + h + 1))
    for name, family, x, y, w, h, label in BLOCKS:
        scene.alpha_composite(by_name[f'{name}-{example[name]}'], (x, y - TOP))
    # decoy spill pool on the plane in front of the ajar block
    d.polygon([(168, 264), (186, 264), (196, 276), (158, 276)],
              fill=(120, 200, 205, 48))
    # truth sparkle, one warm point on mem/0x2A
    scene.alpha_composite(by_name['truth-sparkle'], (100, 118))
    return scene.convert('RGB').quantize(
        colors=160, method=Image.MEDIANCUT, dither=Image.NONE).convert('RGB')


def contact_sheet(sprites):
    by_name = {s['name']: s['img'] for s in sprites}
    cell_w, cell_h, pad = 110, 108, 10
    sheet = Image.new('RGB', (pad + 3 * cell_w, pad + 5 * cell_h + 14), (6, 14, 24))
    d = ImageDraw.Draw(sheet)
    for j, state in enumerate(STATES):
        d.text((pad + j * cell_w + 30, 2), state, font=mono(10), fill=TEXT)
    for i, (name, family, x, y, w, h, label) in enumerate(BLOCKS):
        for j, state in enumerate(STATES):
            img = by_name[f'{name}-{state}']
            cx = pad + j * cell_w + (cell_w - w) // 2
            cy = 14 + pad + i * cell_h + (cell_h - 16 - img.height)
            sheet.paste(img, (cx, cy), img)
            ref = by_name[f'{name}-reflection']
            sheet.paste(ref, (cx, cy + img.height + 1), ref)
        d.text((pad + 2, 14 + pad + i * cell_h), f'{label} {family}',
               font=mono(9), fill=DIM)
    return sheet


def main():
    sprites = build_sprites()
    os.makedirs(os.path.join(HERE, 'sheets'), exist_ok=True)
    snap = os.path.join(HERE, 'snapshots')
    os.makedirs(snap, exist_ok=True)
    # pack_sheet writes entries; extend with K2 fields after
    entries, size = pack_sheet(sprites, os.path.join(HERE, 'sheets', 'kit-blocks.png'))
    for s in sprites:
        e = entries[s['name']]
        for k in ('emissive', 'states', 'reflection_h'):
            if s.get(k):
                e[k] = s[k]
    manifest_path = os.path.join(HERE, 'manifest.json')
    manifest = {'kit': 'everywhen', 'version': 1, 'sprites': {}}
    if os.path.exists(manifest_path):
        with open(manifest_path) as f:
            manifest = json.load(f)
    manifest['sprites'].update(entries)
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    proof = compose_proof(sprites)
    proof.save(os.path.join(snap, 'node-a-k2-blocks.png'))
    proof.resize((960, 600), Image.NEAREST).save(
        os.path.join(snap, 'node-a-k2-blocks-2x.png'))
    sheet = contact_sheet(sprites)
    sheet.save(os.path.join(snap, 'k2-contact-sheet.png'))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(
        os.path.join(snap, 'k2-contact-sheet-2x.png'))
    print(f'kit-blocks: {len(entries)} sprites, sheet {size[0]}x{size[1]}')
    print(f'proof: 480x300, {len(proof.getcolors(100000))} colours')


if __name__ == '__main__':
    main()
