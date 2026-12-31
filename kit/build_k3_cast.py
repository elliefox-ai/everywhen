#!/usr/bin/env python3
"""Everywhen kit K3 — cast builder (seeded, deterministic).

Generates:
  sheets/kit-cast.png    fox 8 directions x 2 walk frames, auditor daemon
                         (4 directions + alert), lease pylon (3 levels),
                         lease ring overlays (3 levels)
  manifest.json          merged entries
  snapshots/node-a-k3-cast.png (+2x)   node-a inhabited: fox in the lane,
                         daemon cone sweeping from the east, lease lit
  snapshots/k3-contact-sheet.png (+2x)

Fox is the only warm body: amber/orange ramp, cream tail tip, dark ear
tips. Daemon is ice geometry. Lease is the second warm accent, rationed.
Cone shape/direction stay logic's; the proof cone is illustrative.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_k1_base import (AMBER, CREAM, DIM, GREEN, ICE, INK, LIVE, METAL1,
                           METAL2, SPEC, TEXT, TRACE, compose_scene, mono,
                           pack_sheet)
from build_k2_blocks import BLOCKS, TOP, build_sprites as block_sprites

FOX_D = (122, 52, 22); FOX = (182, 74, 32); FOX_L = (232, 118, 58)
FOX_CREAM = (242, 238, 218); EAR_D = (58, 30, 20)
ALERT = (255, 80, 36)  # K4 polish (Ellie): red-orange alarm, not salmon kin
DIRS = ['e', 'se', 's', 'sw', 'w', 'nw', 'n', 'ne']


def pt(cx, cy, dx, dy, u, v):
    """Local (u=forward, v=side) to canvas."""
    return (cx + dx * u - dy * v, cy + dy * u + dx * v)


def fox_pose(angle_deg, bob=0, sway=-2, amp=-2, breathe=0,
             ear_flick=False, crouch=0):
    """Top-down fox, 32x32, anchor centre (K6 pose parametric).

    Defaults reproduce walk frame 0 exactly. bob: body y offset px.
    sway: tail side offset. amp: leg step amplitude (sign = which
    diagonal pair leads; 0 = legs gathered/neutral). breathe: body
    half-width swell. ear_flick: one ear tips back. crouch 0..1:
    body narrows/stretches, head tucks, ears go back, tail lowers —
    the sneak read. fox(angle, 0/1) below is pixel-identical to the
    shipped K3/K4 sprites (hash-verified in build_k6_anim)."""
    img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    cx, cy = 16, 16 + bob
    # tail plume (behind, cream tip); crouch pulls it low and straight
    tail_base = pt(cx, cy, dx, dy, -5, 0)
    tail_mid = pt(cx, cy, dx, dy, -10 + crouch, sway)
    tail_tip = pt(cx, cy, dx, dy, -14 + 2 * crouch, sway * 1.6)
    d.line([tail_base, tail_mid], fill=FOX, width=7)
    d.line([tail_mid, tail_tip], fill=FOX_L, width=6)
    d.ellipse([tail_tip[0] - 3, tail_tip[1] - 3, tail_tip[0] + 3, tail_tip[1] + 3],
              fill=FOX_CREAM)
    # legs (dark paws, alternating diagonal pairs)
    leg_v = 5 + crouch
    for i, (u, v) in enumerate([(4, -leg_v), (4, leg_v),
                                (-4, -leg_v), (-4, leg_v)]):
        step = amp if i % 2 == 0 else -amp
        p = pt(cx, cy, dx, dy, u + step, v)
        d.ellipse([p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2], fill=EAR_D)

    def body_pt(u, v):
        if not crouch and not breathe:
            return pt(cx, cy, dx, dy, u, v)  # exact shipped geometry
        swell = breathe if v > 0 else (-breathe if v < 0 else 0)
        return pt(cx, cy, dx, dy, u * (1 + 0.1 * crouch),
                  v * (1 - 0.18 * crouch) + swell)
    # body
    body = [body_pt(u, v) for u, v in
            [(7, 0), (4, -5), (-3, -6), (-7, -3), (-7, 3), (-3, 6), (4, 5)]]
    d.polygon(body, fill=FOX, outline=FOX_D)
    back = [body_pt(u, v) for u, v in
            [(5, 0), (2, -3), (-4, -3), (-6, 0), (-4, 3), (2, 3)]]
    d.polygon(back, fill=FOX_L)
    # head (tucks back/down under crouch)
    head_u = 9 - crouch
    hx, hy = pt(cx, cy, dx, dy, head_u, 0)
    # K4 polish (Ellie): N/S only — ears spread 1px, cheeks narrow 1px,
    # so the head stops reading beetle-like. Other directions untouched.
    ns = angle_deg % 180 == 90
    ear_spread = 1.0 if ns else 0.0
    cheek_v = 3.2 if ns else 4.2
    # ears first (behind head disc); crouch lays them back and wider,
    # ear_flick tips the +side ear back for one idle frame
    ear_back = 2.5 * crouch
    ear_wide = ear_spread + 1.5 * crouch
    for s in (-1, 1):
        flick = 2 if (ear_flick and s == 1) else 0
        ear = [pt(cx, cy, dx, dy, 7 - crouch, (3.4 + ear_wide) * s),
               pt(cx, cy, dx, dy, 12 - ear_back - flick,
                  (5.6 + ear_wide) * s),
               pt(cx, cy, dx, dy, 11 - ear_back, (1.2 + ear_wide) * s)]
        d.polygon(ear, fill=FOX, outline=FOX_D)
        tip = pt(cx, cy, dx, dy, 11.4 - ear_back - flick,
                 (5.0 + ear_wide) * s)
        d.ellipse([tip[0] - 1.4, tip[1] - 1.4, tip[0] + 1.4, tip[1] + 1.4], fill=EAR_D)
    d.ellipse([hx - 5, hy - 5, hx + 5, hy + 5], fill=FOX_L, outline=FOX_D)
    # cheek ruffs (cream)
    for s in (-1, 1):
        p = pt(cx, cy, dx, dy, 8 - crouch, cheek_v * s)
        d.ellipse([p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2], fill=FOX_CREAM)
    # snout
    snout = [pt(cx, cy, dx, dy, 12 - crouch, -2.2),
             pt(cx, cy, dx, dy, 16 - crouch, 0),
             pt(cx, cy, dx, dy, 12 - crouch, 2.2)]
    d.polygon(snout, fill=FOX_CREAM, outline=FOX_D)
    nose = pt(cx, cy, dx, dy, 15.4 - crouch, 0)
    d.ellipse([nose[0] - 1.3, nose[1] - 1.3, nose[0] + 1.3, nose[1] + 1.3], fill=INK)
    # eyes
    for s in (-1, 1):
        p = pt(cx, cy, dx, dy, 11 - crouch, 2.6 * s)
        d.ellipse([p[0] - 1.2, p[1] - 1.2, p[0] + 1.2, p[1] + 1.2], fill=INK)
    return img


def fox(angle_deg, frame):
    """Shipped walk frames 0/1 — pixel-identical, do not retune."""
    if frame:
        return fox_pose(angle_deg, bob=1, sway=2, amp=2)
    return fox_pose(angle_deg, bob=0, sway=-2, amp=-2)


def daemon(angle_deg, alert=False):
    """Ringed-eye auditor, 28x28. Iris looks along angle."""
    img = Image.new('RGBA', (28, 28), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ring = ALERT if alert else ICE
    cx = cy = 14
    # orbit ticks
    for k in range(8):
        a = math.radians(k * 45 + (22 if alert else 0))
        x1, y1 = cx + 11 * math.cos(a), cy + 11 * math.sin(a)
        x2, y2 = cx + 13 * math.cos(a), cy + 13 * math.sin(a)
        d.line([x1, y1, x2, y2], fill=ring, width=2)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(10, 26, 40),
              outline=ring, width=2)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=TRACE, width=1)
    a = math.radians(angle_deg)
    ix, iy = cx + 3 * math.cos(a), cy + 3 * math.sin(a)
    d.ellipse([ix - 4, iy - 4, ix + 4, iy + 4],
              fill=ALERT if alert else LIVE)
    d.ellipse([ix - 2, iy - 2, ix + 2, iy + 2], fill=INK)
    d.point([(ix - 1, iy - 1)], fill=(255, 255, 255))
    return img


def lease_pylon(level):
    """Lease candle, cyberspace dress: pylon + amber flame orb.
    level 2=full, 1=mid, 0=low. 16x34."""
    img = Image.new('RGBA', (16, 34), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # base ring + post
    d.ellipse([1, 28, 15, 33], outline=TRACE, width=2)
    d.rectangle([7, 14, 9, 30], fill=METAL1, outline=METAL2)
    d.rectangle([4, 12, 12, 15], fill=METAL1, outline=SPEC)
    # flame orb, height by level
    fh = [5, 8, 11][level]
    d.ellipse([8 - fh // 2 - 2, 12 - fh, 8 + fh // 2 + 2, 13],
              fill=(255, 160, 60, 90))
    d.polygon([(8, 12 - fh), (11, 10), (8, 13), (5, 10)], fill=AMBER)
    d.polygon([(8, 12 - fh // 2), (9.5, 10.5), (8, 12), (6.5, 10.5)], fill=CREAM)
    # tick marks showing remaining lease
    for i in range(3):
        c = AMBER if i <= level else (60, 50, 40)
        d.rectangle([2, 24 - i * 4, 4, 26 - i * 4], fill=c)
    return img


def lease_ring(level):
    """Dashed amber ring overlay for the fox; arc shrinks with level."""
    img = Image.new('RGBA', (40, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    extent = [110, 220, 340][level]
    for start in range(-90, -90 + extent, 24):
        d.arc([3, 3, 37, 37], start, start + 14, fill=AMBER + (200,), width=2)
    return img


def build_sprites():
    sprites = []
    for i, name in enumerate(DIRS):
        for frame in (0, 1):
            sprites.append({'name': f'fox-{name}-{frame}',
                            'img': fox(i * 45, frame), 'anchor': [16, 22],
                            'footprint': {'w': 24, 'h': 24},
                            'occluder': None, 'interact': None})
    for i, name in enumerate(['e', 's', 'w', 'n']):
        sprites.append({'name': f'daemon-{name}', 'img': daemon(i * 90),
                        'anchor': [14, 22], 'footprint': {'w': 20, 'h': 20},
                        'occluder': None, 'interact': None})
    sprites.append({'name': 'daemon-alert', 'img': daemon(180, alert=True),
                    'anchor': [14, 22], 'footprint': {'w': 20, 'h': 20},
                    'occluder': None, 'interact': None})
    for level, lname in enumerate(['low', 'mid', 'full']):
        sprites.append({'name': f'lease-{lname}', 'img': lease_pylon(level),
                        'anchor': [8, 34], 'footprint': {'w': 16, 'h': 10},
                        'occluder': {'x': -8, 'y': -34, 'w': 16, 'h': 34},
                        'interact': [0, -12]})
        sprites.append({'name': f'lease-ring-{lname}', 'img': lease_ring(level),
                        'anchor': [20, 20], 'footprint': {'w': 40, 'h': 40},
                        'occluder': None, 'interact': None})
    return sprites


def compose_proof(cast):
    by = {s['name']: s['img'] for s in cast}
    blocks = {s['name']: s['img'] for s in block_sprites()}
    scene = compose_scene(ghosts=False, annotations=False).convert('RGBA')
    d = ImageDraw.Draw(scene, 'RGBA')
    # auditor cone from east daemon, sweeping the lane (illustrative;
    # logic owns shape + occlusion — drawn under blocks here)
    cone = Image.new('RGBA', scene.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(cone)
    cd.polygon([(404, 200), (210, 158), (210, 242)], fill=(150, 210, 230, 42))
    cd.line([(404, 200), (210, 158)], fill=(170, 225, 240, 130))
    cd.line([(404, 200), (210, 242)], fill=(170, 225, 240, 130))
    scene.alpha_composite(cone)
    example = {'mem-0x2a': 'closed', 'mem-0x2b': 'closed', 'monolith': 'closed',
               'mem-0x31': 'ajar', 'mem-0x32': 'searched'}
    for name, family, x, y, w, h, label in BLOCKS:
        d.ellipse([x - 2, y + h - 2, x + w + 2, y + h + 3], fill=(0, 0, 0, 70))
        scene.alpha_composite(blocks[f'{name}-reflection'], (x, y + h + 1))
    for name, family, x, y, w, h, label in BLOCKS:
        scene.alpha_composite(blocks[f'{name}-{example[name]}'], (x, y - TOP))
    scene.alpha_composite(blocks['truth-sparkle'], (100, 118))
    # lease pylon, south-east corner, full
    scene.alpha_composite(by['lease-full'], (440, 244))
    # fox in the lane, heading east, just outside the cone; lease ring mid
    d.ellipse([162, 206, 198, 216], fill=(0, 0, 0, 90))
    scene.alpha_composite(by['lease-ring-mid'], (160, 180))
    scene.alpha_composite(by['fox-e-0'], (164, 184))
    # daemon at east end of patrol, looking west
    d.ellipse([390, 208, 418, 216], fill=(0, 0, 0, 90))
    scene.alpha_composite(by['daemon-w'], (390, 186))
    return scene.convert('RGB').quantize(
        colors=160, method=Image.MEDIANCUT, dither=Image.NONE).convert('RGB')


def contact_sheet(cast):
    by = {s['name']: s['img'] for s in cast}
    sheet = Image.new('RGB', (8 * 56 + 10, 300), (6, 14, 24))
    d = ImageDraw.Draw(sheet)
    d.text((10, 4), 'fox 8-dir x2 frames', font=mono(10), fill=TEXT)
    for i, name in enumerate(DIRS):
        for f in (0, 1):
            img = by[f'fox-{name}-{f}'].resize((64, 64), Image.NEAREST)
            sheet.paste(img, (10 + i * 56 - 4, 20 + f * 70), img)
        d.text((10 + i * 56 + 16, 162), name, font=mono(10), fill=DIM)
    d.text((10, 182), 'daemon', font=mono(10), fill=TEXT)
    for i, name in enumerate(['daemon-e', 'daemon-s', 'daemon-w', 'daemon-n',
                              'daemon-alert']):
        img = by[name].resize((56, 56), Image.NEAREST)
        sheet.paste(img, (10 + i * 64, 198), img)
    d.text((350, 182), 'lease', font=mono(10), fill=TEXT)
    for i, name in enumerate(['lease-full', 'lease-mid', 'lease-low']):
        img = by[name].resize((32, 68), Image.NEAREST)
        sheet.paste(img, (350 + i * 40, 198), img)
    return sheet


def main():
    sprites = build_sprites()
    os.makedirs(os.path.join(HERE, 'sheets'), exist_ok=True)
    snap = os.path.join(HERE, 'snapshots')
    os.makedirs(snap, exist_ok=True)
    entries, size = pack_sheet(sprites, os.path.join(HERE, 'sheets', 'kit-cast.png'))
    manifest_path = os.path.join(HERE, 'manifest.json')
    manifest = {'kit': 'everywhen', 'version': 1, 'sprites': {}}
    if os.path.exists(manifest_path):
        with open(manifest_path) as f:
            manifest = json.load(f)
    manifest['sprites'].update(entries)
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    proof = compose_proof(sprites)
    proof.save(os.path.join(snap, 'node-a-k3-cast.png'))
    proof.resize((960, 600), Image.NEAREST).save(
        os.path.join(snap, 'node-a-k3-cast-2x.png'))
    sheet = contact_sheet(sprites)
    sheet.save(os.path.join(snap, 'k3-contact-sheet.png'))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(
        os.path.join(snap, 'k3-contact-sheet-2x.png'))
    print(f'kit-cast: {len(entries)} sprites, sheet {size[0]}x{size[1]}')
    print(f'proof: 480x300, {len(proof.getcolors(100000))} colours, '
          f'manifest total {len(manifest["sprites"])}')


if __name__ == '__main__':
    main()
