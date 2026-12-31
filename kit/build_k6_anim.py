#!/usr/bin/env python3
"""Everywhen kit K6 — fox animation builder (deterministic).

Generates:
  sheets/kit-anim.png    new fox frames only (kit-cast untouched, so
                         Ellie's rects stay stable): walk in-betweens
                         fox-<dir>-2/3, idle fox-<dir>-idle-0/1/2,
                         sneak fox-<dir>-sneak-0/1 — 8 directions,
                         plus fox-shadow grounding ellipse
  manifest.json          merged entries (same anchor/footprint as the
                         shipped fox sprites)
  snapshots/k6-anim-strip.png (+2x)  walk/idle/sneak cycles, labelled
  snapshots/k6-anim.gif  walk/idle east+south at suggested timing, 4x

Walk cycle is numeric order 0-1-2-3: shipped contacts 0/1 (pixel-
identical, hash-checked below against kit-cast.png), then 2 = passing
gather (legs neutral, tail centred), 3 = reach back toward frame 0's
diagonal with a pre-contact bob. Suggested ~110ms/frame (~9fps) —
the old 2-frame flip at ~50ms read as flicker, not trot.

Idle: 0 near frame 0 (legs half-settled, no pop on stopping),
1 breathing swell + tail settling, 2 ear flick. Ping-pong 0-1-2-1
at ~400ms, flick frame brief (~180ms).

Sneak: crouched body, ears back, tail low/straight, legs splayed —
for the cone's neighbourhood. Two creep frames.
"""
import hashlib
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_k1_base import DIM, TEXT, mono, pack_sheet
from build_k3_cast import DIRS, fox, fox_pose

# pose table: name suffix -> fox_pose kwargs
POSES = {
    '2':       dict(bob=0, sway=0, amp=0),                    # passing
    '3':       dict(bob=1, sway=-1, amp=-1),                  # reach
    'idle-0':  dict(bob=0, sway=-2, amp=-1),                  # settle
    'idle-1':  dict(bob=0, sway=-1, amp=0, breathe=0.6),      # breathe
    'idle-2':  dict(bob=0, sway=0, amp=0, ear_flick=True),    # flick
    'sneak-0': dict(bob=1, sway=0, amp=-1, crouch=1),         # creep
    'sneak-1': dict(bob=0, sway=1, amp=1, crouch=1),
}


def fox_shadow():
    """Soft top-down grounding ellipse, 26x14, alpha falloff in
    three steps (pixel-art appropriate, no blur). Anchor is the
    ellipse centre [13,7] — unlike the fox sprites' footpoint
    anchor [16,22], because a shadow is placed by its centre:
    draw it centred under the body, offset (+2,+3) from body
    centre, i.e. at fox footpoint + (2,-3) since body centre sits
    6px above the footpoint. Alexander's catch, 2026-12-30: the
    first proofs drew a side-view ellipse at the cell's bottom
    edge; top-down, the shadow lives under the body."""
    img = Image.new('RGBA', (26, 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for inset, alpha in ((0, 64), (2, 104), (4, 148)):
        d.ellipse([inset, inset // 2, 25 - inset, 13 - inset // 2],
                  fill=(2, 8, 16, alpha))
    return img


def build_sprites():
    sprites = []
    for i, name in enumerate(DIRS):
        for suffix, kw in POSES.items():
            sprites.append({'name': f'fox-{name}-{suffix}',
                            'img': fox_pose(i * 45, **kw),
                            'anchor': [16, 22],
                            'footprint': {'w': 24, 'h': 24},
                            'occluder': None, 'interact': None})
    # appended last so existing kit-anim rects don't move
    sprites.append({'name': 'fox-shadow', 'img': fox_shadow(),
                    'anchor': [13, 7],
                    'footprint': {'w': 24, 'h': 24},
                    'occluder': None, 'interact': None})
    return sprites


def paste_shadow(sheet, centre, scale, vertical):
    """Proof shadow: the fox-shadow sprite itself, scaled, centred
    under the body with a slight (+3,+4)-at-proof-scale offset.
    Vertical bodies (south) get the ellipse rotated 90 degrees."""
    sh = fox_shadow()
    if vertical:
        sh = sh.transpose(Image.ROTATE_90)
    w, h = sh.width * scale, sh.height * scale
    sh = sh.resize((w, h), Image.NEAREST)
    sheet.paste(sh, (centre[0] + 3 - w // 2, centre[1] + 4 - h // 2), sh)


def check_shipped_frames(manifest):
    """Frames 0/1 must stay pixel-identical to the shipped sheet."""
    sheet = Image.open(os.path.join(HERE, 'sheets', 'kit-cast.png'))
    sheet = sheet.convert('RGBA')
    bad = []
    for i, name in enumerate(DIRS):
        for frame in (0, 1):
            r = manifest['sprites'][f'fox-{name}-{frame}']['rect']
            shipped = sheet.crop((r['x'], r['y'],
                                  r['x'] + r['w'], r['y'] + r['h']))
            if shipped.tobytes() != fox(i * 45, frame).tobytes():
                bad.append(f'fox-{name}-{frame}')
    if bad:
        raise SystemExit(f'K6 ABORT: shipped frames changed: {bad}')
    digest = hashlib.sha256(open(os.path.join(
        HERE, 'sheets', 'kit-cast.png'), 'rb').read()).hexdigest()
    return digest[:12]


def all_fox():
    """Every fox sprite by name: shipped 0/1 + K6 poses, all dirs."""
    by = {}
    for i, name in enumerate(DIRS):
        by[f'fox-{name}-0'] = fox(i * 45, 0)
        by[f'fox-{name}-1'] = fox(i * 45, 1)
        for suffix, kw in POSES.items():
            by[f'fox-{name}-{suffix}'] = fox_pose(i * 45, **kw)
    return by


def anim_strip(by):
    rows = [('walk e', [f'fox-e-{f}' for f in (0, 1, 2, 3)]),
            ('walk s', [f'fox-s-{f}' for f in (0, 1, 2, 3)]),
            ('idle e', [f'fox-e-idle-{f}' for f in (0, 1, 2)]),
            ('idle s', [f'fox-s-idle-{f}' for f in (0, 1, 2)]),
            ('sneak e', [f'fox-e-sneak-{f}' for f in (0, 1)]),
            ('sneak s', [f'fox-s-sneak-{f}' for f in (0, 1)])]
    cell, label_w = 104, 76
    sheet = Image.new('RGB', (label_w + 4 * cell + 8,
                              len(rows) * cell + 8), (6, 14, 24))
    d = ImageDraw.Draw(sheet)
    for ri, (label, names) in enumerate(rows):
        y = 4 + ri * cell
        d.text((8, y + cell // 2 - 5), label, font=mono(11), fill=TEXT)
        for ci, name in enumerate(names):
            x = label_w + ci * cell
            paste_shadow(sheet, (x + 52, y + 50), 3,
                         vertical=name.startswith('fox-s-'))
            img = by[name].resize((96, 96), Image.NEAREST)
            sheet.paste(img, (x + 4, y + 2), img)
            d.text((x + 8, y + cell - 14), name, font=mono(9), fill=DIM)
    return sheet


def anim_gif(by):
    # (sprite, duration ms): walk 110ms/frame, idle ping-pong ~400ms
    # with the ear-flick frame brief
    seq = []
    for direction in ('e', 's'):
        seq += [(f'fox-{direction}-{f}', 110) for f in (0, 1, 2, 3)] * 2
        seq += [(f'fox-{direction}-idle-0', 400),
                (f'fox-{direction}-idle-1', 400),
                (f'fox-{direction}-idle-2', 180),
                (f'fox-{direction}-idle-1', 400)]
    frames, durations = [], []
    for name, ms in seq:
        frame = Image.new('RGB', (160, 160), (8, 24, 38))
        d = ImageDraw.Draw(frame)
        paste_shadow(frame, (80, 72), 4,
                     vertical=name.startswith('fox-s-'))
        img = by[name].resize((128, 128), Image.NEAREST)
        frame.paste(img, (16, 8), img)
        d.text((8, 142), name, font=mono(11), fill=TEXT)
        frames.append(frame)
        durations.append(ms)
    return frames, durations


def main():
    manifest_path = os.path.join(HERE, 'manifest.json')
    with open(manifest_path) as f:
        manifest = json.load(f)
    cast_digest = check_shipped_frames(manifest)
    sprites = build_sprites()
    os.makedirs(os.path.join(HERE, 'sheets'), exist_ok=True)
    snap = os.path.join(HERE, 'snapshots')
    os.makedirs(snap, exist_ok=True)
    entries, size = pack_sheet(
        sprites, os.path.join(HERE, 'sheets', 'kit-anim.png'))
    manifest['sprites'].update(entries)
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    by = all_fox()
    strip = anim_strip(by)
    strip.save(os.path.join(snap, 'k6-anim-strip.png'))
    strip.resize((strip.width * 2, strip.height * 2),
                 Image.NEAREST).save(
                     os.path.join(snap, 'k6-anim-strip-2x.png'))
    frames, durations = anim_gif(by)
    frames[0].save(os.path.join(snap, 'k6-anim.gif'), save_all=True,
                   append_images=frames[1:], duration=durations,
                   loop=0, optimize=False)
    print(f'kit-anim: {len(entries)} sprites, sheet {size[0]}x{size[1]}')
    print(f'shipped fox 0/1 pixel-identical (kit-cast sha256 {cast_digest}…)')
    print(f'manifest total {len(manifest["sprites"])}')


if __name__ == '__main__':
    main()
