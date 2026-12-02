"""Cars pulled out of each other (the look-round, 26 Nov 2026: car hulks standing through one another, an army truck's tail
inside a rubble heap; the Workshop: a small "pull apart" step).

`pairs(gd, pr, world)`: every two vehicles (`VEHICLE` words in the editor ID) whose footprints (OBND turned as placed)
overlap by more than `OVER` of the smaller's, at heights that meet; and every truck (`TRUCK`) more than `OVER` inside a rubble
heap (`HEAP`) but not buried (less than `BURIED`: a heap over a whole car is a wreck under rubble, left). `ops`: the smaller
vehicle (or the truck) slides straight away from the other in `STEP`s up to `MOST`, to the first spot where it overlaps
no vehicle, heap, crate, container or building outline (indoors.Buildings) by more than `CLEAR`, keeping its height over the
ground; with none, it is removed. Moves and removals of vehicles only."""
import collections
import math
import re

VEHICLE = re.compile(r'car0\d|carhulk|truck|bus0\d|busstatic|van0\d|forklift|tractor|jeep|motorcycle', re.I)
TRUCK = re.compile(r'truck(?!trailer)', re.I)     # (a trailer half in rubble reads as dumped there)
HEAP = re.compile(r'heap|rubblepile', re.I)
SOLID = re.compile(VEHICLE.pattern + r'|heap|rubblepile|crate|container|dumpster|trailer|shack|kiosk|stall|barricade', re.I)
NOT = re.compile(r'decal|marker|bush|edging|small', re.I)
OVER = 0.3
BURIED = 0.85
CLEAR = 0.05
STEP = 32.0
MOST = 640.0


def _poly(p, s, ob, at=None):
    x, y = (at or p)[:2]
    rz = p[5] if len(p) > 5 else 0.0
    c, sn = math.cos(rz), math.sin(rz)
    out = []
    for lx, ly in ((ob[0], ob[1]), (ob[3], ob[1]), (ob[3], ob[4]), (ob[0], ob[4])):
        lx, ly = lx * s, ly * s
        out.append((x + lx * c + ly * sn, y - lx * sn + ly * c))
    return out if _area2(out) > 0 else out[::-1]


def _area2(pg):
    return sum(pg[i][0] * pg[(i + 1) % len(pg)][1] - pg[(i + 1) % len(pg)][0] * pg[i][1] for i in range(len(pg)))


def _clip(subject, clipper):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

    def inter(p, q, a, b):
        x1, y1, x2, y2, x3, y3, x4, y4 = *p, *q, *a, *b
        d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(d) < 1e-9:
            return q
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    out = subject
    for i in range(len(clipper)):
        a, b = clipper[i], clipper[(i + 1) % len(clipper)]
        inp, out = out, []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(inter(s, e, a, b))
            s = e
    return out


def _over(a, b):
    c = _clip(a, b)
    return abs(_area2(c)) / 2 if len(c) >= 3 else 0.0


def things(gd, pr, world):
    import floatfit
    out = []
    for t in floatfit.things(gd, pr, world):
        e = t['edid'] or ''
        if not t['ob'] or NOT.search(e) or not SOLID.search(e):
            continue
        t['poly'] = _poly(t['p'], t['s'], t['ob'])
        t['area'] = abs(_area2(t['poly'])) / 2
        t['z'] = (t['p'][2] + t['ob'][2] * t['s'], t['p'][2] + t['ob'][5] * t['s'])
        if t['area'] > 1:
            out.append(t)
    return out


def _grid(items):
    g = collections.defaultdict(list)
    for i, t in enumerate(items):
        g[(int(t['p'][0] // 1024), int(t['p'][1] // 1024))].append(i)
    return g


def _near(g, x, y):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            yield from g.get((int(x // 1024) + dx, int(y // 1024) + dy), ())


def pairs(items, g):
    out = []
    for i, t in enumerate(items):
        if not VEHICLE.search(t['edid']):
            continue
        for j in _near(g, t['p'][0], t['p'][1]):
            if j == i:
                continue
            u = items[j]
            if min(t['z'][1], u['z'][1]) - max(t['z'][0], u['z'][0]) < 20:
                continue
            ov = _over(t['poly'], u['poly'])
            if VEHICLE.search(u['edid']) and j > i:
                share = ov / min(t['area'], u['area'])
                if share > OVER:
                    small, big = (t, u) if t['area'] <= u['area'] else (u, t)
                    out.append((small, big, share, 'vehicles'))
            elif HEAP.search(u['edid']) and TRUCK.search(t['edid']):
                share = ov / t['area']
                if OVER < share < BURIED:
                    out.append((t, u, share, 'truck in a heap'))
    return out


def ops(gd, pr, world):
    import indoors
    import roadgen
    items = things(gd, pr, world)
    g = _grid(items)
    B = indoors.Buildings(gd, pr, world)
    G = roadgen.Ground(gd, pr, world)
    found = pairs(items, g)
    out, rep, done = [], collections.Counter(), set()
    rows = []
    for small, big, share, kind in sorted(found, key=lambda f: -f[2]):
        if small['key'] in done:
            continue
        done.add(small['key'])
        dx, dy = small['p'][0] - big['p'][0], small['p'][1] - big['p'][1]
        n = math.hypot(dx, dy)
        if n < 1:
            rz = big['p'][5] if len(big['p']) > 5 else 0.0
            dx, dy, n = math.cos(rz), -math.sin(rz), 1.0      # (one on the other: out along the big one's side)
        dx, dy = dx / n, dy / n
        g0 = G.at(small['p'][0], small['p'][1]) or small['p'][2]
        spot = None
        d = STEP
        while d <= MOST:
            x, y = small['p'][0] + dx * d, small['p'][1] + dy * d
            pg = _poly(small['p'], small['s'], small['ob'], (x, y))
            ok = not any(B.inside(px, py, small['p'][2] + 40) for px, py in pg + [(x, y)])
            if ok:
                for j in _near(g, x, y):
                    u = items[j]
                    if u['key'] == small['key']:
                        continue
                    if _over(pg, u['poly']) > CLEAR * min(small['area'], u['area']):
                        ok = False
                        break
            if ok:
                spot = (x, y)
                break
            d += STEP
        if spot is None:
            out.append({'op': 'remove', 'cell': small['ck'], 'ref': small['key']})
            rep['removed'] += 1
            rows.append([kind, small['edid'], big['edid'], round(share, 2), 'removed', [round(v) for v in small['p'][:3]]])
            continue
        g1 = G.at(spot[0], spot[1]) or g0
        p = [round(spot[0], 1), round(spot[1], 1), round(small['p'][2] + g1 - g0, 1)] + list(small['p'][3:6])
        out.append({'op': 'move', 'cell': small['ck'], 'ref': small['key'], 'p': p})
        small['poly'] = _poly(small['p'], small['s'], small['ob'], spot)       # (later ones keep off where it went)
        rep['moved'] += 1
        rows.append([kind, small['edid'], big['edid'], round(share, 2), 'moved %d' % d, [round(v) for v in small['p'][:3]]])
    return out, {'pairs': len(found), 'moved': rep['moved'], 'removed': rep['removed'], 'rows': rows}
