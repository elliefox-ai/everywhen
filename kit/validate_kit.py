#!/usr/bin/env python3
"""Everywhen kit validator — deterministic, stdlib only.

Checks manifest.json + layouts.json against the sheets on disk:
  - sheets exist; every rect lies inside its sheet
  - anchors inside rects; occluder/interact/emissive sane
  - state families complete (closed/ajar/searched etc. all present)
  - layouts reference existing sprites, footpoints inside frame
  - patrol segments never intersect cache footprints (the K0 lesson:
    original waypoints sat inside the clocktower; automated so it
    cannot recur silently)
  - no duplicate sprite names (raw JSON, before dict collapse)

Exit 0 = pass. Run: python3 kit/validate_kit.py
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    if head[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError(f'{path}: not a PNG')
    return struct.unpack('>II', head[16:24])


def seg_hits_rect(p, q, rect):
    """True if segment p-q passes through rect interior (touching an
    edge is allowed). Slab method with strict interior test."""
    x0, y0, x1, y1 = rect
    dx, dy = q[0] - p[0], q[1] - p[1]
    t_lo, t_hi = 0.0, 1.0
    for start, delta, lo, hi in ((p[0], dx, x0, x1), (p[1], dy, y0, y1)):
        if delta == 0:
            if not lo < start < hi:
                return False
        else:
            ta, tb = (lo - start) / delta, (hi - start) / delta
            t_lo, t_hi = max(t_lo, min(ta, tb)), min(t_hi, max(ta, tb))
    return t_lo < t_hi


def main():
    errors, warnings = [], []

    # duplicate names: parse raw pairs before dict collapse
    raw = open(os.path.join(HERE, 'manifest.json')).read()

    def hook(pairs):
        # the sprite name map: every value is a sprite body (has sheet)
        if pairs and all(isinstance(v, dict) and 'sheet' in v
                         for _, v in pairs):
            keys = [k for k, _ in pairs]
            for k in keys:
                if keys.count(k) > 1:
                    errors.append(f'duplicate sprite name {k}')
        return dict(pairs)

    manifest = json.loads(raw, object_pairs_hook=hook)
    sprites = manifest['sprites']

    sheet_sizes = {}
    for name, s in sorted(sprites.items()):
        sheet = s['sheet']
        path = os.path.join(HERE, 'sheets', sheet)
        if sheet not in sheet_sizes:
            if not os.path.exists(path):
                errors.append(f'{name}: sheet {sheet} missing')
                sheet_sizes[sheet] = None
            else:
                sheet_sizes[sheet] = png_size(path)
        size = sheet_sizes[sheet]
        r = s['rect']
        if size and not (0 <= r['x'] and 0 <= r['y']
                         and r['x'] + r['w'] <= size[0]
                         and r['y'] + r['h'] <= size[1]):
            errors.append(f'{name}: rect {r} outside {sheet} {size}')
        if r['w'] <= 0 or r['h'] <= 0:
            errors.append(f'{name}: non-positive rect {r}')
        ax, ay = s['anchor']
        if not (0 <= ax <= r['w'] and 0 <= ay <= r['h']):
            errors.append(f'{name}: anchor {s["anchor"]} outside rect')
        fp = s['footprint']
        if fp['w'] <= 0 or fp['h'] <= 0:
            errors.append(f'{name}: non-positive footprint {fp}')
        if 'occluder' in s:
            o = s['occluder']
            if o['w'] <= 0 or o['h'] <= 0:
                errors.append(f'{name}: non-positive occluder {o}')
            # occluder, relative to footpoint, must stay within the
            # sprite's drawn box (anchor-relative)
            if not (-ax <= o['x'] and -ay <= o['y']
                    and o['x'] + o['w'] <= r['w'] - ax
                    and o['y'] + o['h'] <= r['h'] - ay):
                errors.append(f'{name}: occluder {o} escapes sprite box')
        if 'interact' in s:
            ix, iy = ax + s['interact'][0], ay + s['interact'][1]
            if not (0 <= ix <= r['w'] and 0 <= iy <= r['h']):
                errors.append(f'{name}: interact {s["interact"]} '
                              f'lands outside sprite')
        for ex, ey in s.get('emissive', []):
            if not (0 <= ex < r['w'] and 0 <= ey < r['h']):
                errors.append(f'{name}: emissive {[ex, ey]} outside rect')
        if 'reflection_h' in s:
            base = name.rsplit('-', 1)[0]
            ref = sprites.get(f'{base}-reflection')
            if ref is None:
                errors.append(f'{name}: reflection_h but no '
                              f'{base}-reflection sprite')
            elif ref['rect']['h'] != s['reflection_h']:
                errors.append(f'{name}: reflection_h '
                              f'{s["reflection_h"]} != reflection '
                              f'height {ref["rect"]["h"]}')
        # state family completeness: every listed state has a sprite
        for state in s.get('states', []):
            if name.endswith(f'-{state}'):
                base = name[:-(len(state) + 1)]
                for other in s['states']:
                    if f'{base}-{other}' not in sprites:
                        errors.append(f'{name}: state family missing '
                                      f'{base}-{other}')

    layouts = json.load(open(os.path.join(HERE, 'layouts.json')))
    fw, fh = layouts['frame']['w'], layouts['frame']['h']
    for room_name, room in sorted(layouts['rooms'].items()):
        caches = []
        for p in room['placements']:
            if p['sprite'] not in sprites:
                errors.append(f'{room_name}: layout references unknown '
                              f'sprite {p["sprite"]}')
                continue
            fx, fy = p['foot']
            if not (0 <= fx <= fw and 0 <= fy <= fh):
                errors.append(f'{room_name}: {p["sprite"]} foot '
                              f'{p["foot"]} outside frame')
            if p.get('role') == 'cache':
                fp = sprites[p['sprite']]['footprint']
                caches.append((p['sprite'],
                               (fx - fp['w'] / 2, fy - fp['h'],
                                fx + fp['w'] / 2, fy)))
        ex, ey = room['fox_entry']
        if not (0 <= ex <= fw and 0 <= ey <= fh):
            errors.append(f'{room_name}: fox_entry outside frame')
        patrol = room.get('patrol')
        if patrol:
            wps = patrol['waypoints']
            for i in range(len(wps)):
                p, q = wps[i], wps[(i + 1) % len(wps)]
                for cname, rect in caches:
                    if seg_hits_rect(p, q, rect):
                        errors.append(
                            f'{room_name}: patrol segment {p}->{q} '
                            f'intersects cache {cname} footprint '
                            f'{rect} (K0 lesson)')

    for w in warnings:
        print(f'WARN  {w}')
    for e in errors:
        print(f'ERROR {e}')
    print(f'{len(sprites)} sprites, {len(sheet_sizes)} sheets, '
          f'{len(layouts["rooms"])} rooms: '
          f'{"PASS" if not errors else f"{len(errors)} ERRORS"}')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
