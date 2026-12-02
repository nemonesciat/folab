"""Hive mouths dug out (the user, 1 Dec 2026, of a hill hive at night: "also there's no entrance by this hive").

vespidhives stood each hive on the lowest ground of its footprint (its foot `hiveset.SINK` under it), its mouth (z 0 to
the kind's mouth height in the hive's frame) facing downhill, and the salvaged door on the ground at the mouth, 2 over
it. On a hilltop the ground at the mouth is far over the hive's foot (measured 1 Dec 2026: 94 to 415 for six of seven;
the great hive 20), so the mouth is under the hill and the door stands above it, inside the paper where the egg bulges
out: no way in to be seen. Lifting the hive won't do: its front then hangs 135 to 375 over the slope.

So each buried mouth gets a pad cut into the hill (`dig`): the land in front of it, and a step into the mouth (`BACK`:
inside the shell, unseen), brought to the hive's own floor (`PAD_OUT` out, `PAD_HALF` either side, eased over `EASE`,
in the land's 8-unit steps); where the slope falls away in front the pad is filled to that level, as rockdoor's pads,
and where the hill rises again past it a ramp (`RAMP_GRADE`) is cut down to meet it.
The door goes down onto the sill, the arrival out of the hive onto the pad, and what stood on moved ground moves with
it (cresttrail's reseat), but for the hive's own parts (the hive, its burnt twin, its markers, its fire), which stay.

    plan(gd, pr)       {'rows', 'skipped'}
    ops(gd, pr, P)     (ops, report): one Undo; report['cells'] the cells to navmesh again
"""
import math

LABEL = 'Hive mouths dug out'
PAD_OUT, PAD_HALF, BACK, EASE = 320.0, 200.0, 160.0, 300.0
# (past the pad a ramp is cut down into the hill where it rises again, so the door shows and the way in walks: the cliff
# hive's pad, level only, was a pit you couldn't see the door in from a few steps off. It only cuts, never fills)
RAMP_GRADE, RAMP_MOST = 0.5, 1200.0
DOOR_UP = 2.0                   # (the door's foot over the sill)
DOOR_EDID = 'OffDoorMetalDoor01EXTERIOR'   # (vespidcave.DOOR: its origin is at its middle, OBND z -87..87, and vespidhives
                                # stood it at ground + 2, so every hive's door was half under the ground: `door_lift`)
ARRIVE_OUT, ARRIVE_UP = 170.0, 8.0
BURIED = 12.0                   # (the ground at the mouth this much over what the mouth's height leaves the door: dig)
DOOR_TALL = 220.0
KIND_OF = {'FOLabVespidHive': 'ruin', 'FOLabVespidHiveHill': 'hill', 'FOLabVespidHiveCliff': 'cliff', 'FOLabVespidHiveGreat': 'great'}
OWN = 60.0                      # (the hive's own markers and fire stand within this of its middle, or of its mouth's fire)


DOOR_HALF, FOOT_BAND, DOOR_GAP = 70.0, 80.0, 8.0
ARRIVE_NEAR = 120.0             # (an arrival out nearer the moved door than this goes ARRIVE_OUT in front of it)


def door_front(kind):
    """How far out (the hive's -y) a door stands clear of the paper: in front of the shell's lowest band where the door
    is. vespidhives stood it at the collision's front, which on a cliff hive is ~100 inside the drawn paper (measured 1
    Dec 2026: the door at y -159, the paper at -263 to -282 below the mouth), so its door was inside the hive."""
    import hiveset
    sh = hiveset.shell(kind)
    ys = [p[1] for row in sh['rings'] for p in row if abs(p[0]) < DOOR_HALF and 0.0 <= p[2] <= FOOT_BAND and p[1] < 0]
    return min(ys) - DOOR_GAP


def door_lift(gd, base):
    """How far over its foot a door's origin is: minus its bounds' lowest z."""
    import struct
    ob = gd.fields(gd.from_key(base)).get('OBND')
    return -struct.unpack('<6h', ob)[2] if ob and len(ob) == 12 else 0.0


def _edids(pr):
    import recordio
    return {k: recordio.field(r, 'EDID') for k, r in pr.records.items() if r.get('subs')}


def _world(gd):
    return next(w for w in gd.worlds() if gd.edid(w) == 'FOLabWaikiki')


def _frame(x, y, rz):
    c, s = math.cos(rz), math.sin(rz)
    return lambda lx, ly: (x + lx * c + ly * s, y - lx * s + ly * c)


def plan(gd, pr):
    import hiveset
    import roadgen
    world = _world(gd)
    g = roadgen.Ground(gd, pr, world)
    ed = _edids(pr)
    stats = {k: KIND_OF[e] for k, e in ed.items() if e in KIND_OF}
    refs = {(ck, rk): r for ck, c in pr.cells.items() for rk, r in (c.get('refs') or {}).items() if r.get('p') and not r.get('removed')}
    rows, skipped = [], []
    for (ck, rk), r in sorted(refs.items()):
        if r.get('base') not in stats:
            continue
        kind = stats[r['base']]
        x, y, z, _a, _b, rz = r['p']
        W = _frame(x, y, rz)
        mx, my, _ = hiveset.mouth_spot(kind)
        mouth = W(mx, my)
        gm = g.at(*mouth)
        high = hiveset.KINDS[kind][7][1]
        door = min(((math.hypot(q['p'][0] - mouth[0], q['p'][1] - mouth[1]), key) for key, q in refs.items()
                    if q.get('tel') and math.hypot(q['p'][0] - mouth[0], q['p'][1] - mouth[1]) < 120.0), default=None)
        row = {'what': 'hive', 'kind': kind, 'cell': ck, 'ref': rk, 'at': [round(x), round(y), round(z)], 'turn': rz,
               'mouth ground over floor': None if gm is None else round(gm - z), 'door': door[1] if door else None}
        if gm is None or door is None:
            skipped.append((rk, 'no ground at its mouth' if gm is None else 'no door at its mouth'))
            continue
        row['dig'] = gm - z > high - DOOR_TALL + BURIED - 20.0
        dq = refs[door[1]]['p']
        c, s = math.cos(rz), math.sin(rz)
        dly = (dq[0] - x) * s + (dq[1] - y) * c                # (the door's place along the hive's y)
        row['door y'], row['door clear y'] = round(dly), round(door_front(kind))
        row['door out'] = door_front(kind) < dly - 20.0
        lift = door_lift(gd, refs[door[1]]['base'])
        floor = z if row['dig'] else (g.at(dq[0], dq[1]) or z)
        row['door foot over floor'] = round(dq[2] - lift - floor)
        row['door low'] = row['door foot over floor'] < -10.0
        rows.append(row)
    if not any(r['dig'] or r['door out'] or r['door low'] for r in rows):
        skipped.append(('all', 'no hive has its mouth buried or its door inside it'))
    return {'rows': rows, 'skipped': skipped}


def ops(gd, pr, P=None, side=None, cat=None):
    import api_maps
    import cresttrail
    import hiveset
    import server
    import townbuild
    P = P or plan(gd, pr)
    if any(w == 'all' for w, _x in P['skipped']):
        raise ValueError(P['skipped'][-1][1])
    world = _world(gd)
    if side is None:
        side = api_maps.read_sidecar(pr).get(gd.edid(world))
    if cat is None:
        cat = townbuild.load(gd, server.kits_folder())
    T = cresttrail.Trail(gd, pr, world, side, cat)
    B = T.B
    T.line_buckets = {}
    refs = {(ck, rk): r for ck, c in pr.cells.items() for rk, r in (c.get('refs') or {}).items() if r.get('p') and not r.get('removed')}
    by_ref = {rk: ck for ck, rk in refs}
    out, rep, keep = [], {'hives': [], 'cells': []}, set()
    for row in [r for r in P['rows'] if r['dig'] or r['door out'] or r['door low']]:
        x, y, z, _a, _b, rz = refs[(row['cell'], row['ref'])]['p']
        kind = row['kind']
        W = _frame(x, y, rz)
        mx, my, _ = hiveset.mouth_spot(kind)
        sill = round(z / cresttrail.STEP) * cresttrail.STEP
        sx, sy = W(mx, my)
        ox, oy = (lambda a, b: (a[0] - b[0], a[1] - b[1]))(W(0, -1), W(0, 0))
        before = {}
        if row['dig']:
            reach = PAD_OUT + RAMP_MOST + EASE + 200.0
            for gy in range(int((sy - reach) // 128), int((sy + reach) // 128) + 2):
                for gx in range(int((sx - reach) // 128), int((sx + reach) // 128) + 2):
                    px, py = gx * 128.0 - sx, gy * 128.0 - sy
                    lx, ly = px * ox + py * oy, -px * oy + py * ox        # (out from the mouth, across)
                    if lx < -BACK - EASE:
                        continue
                    ax = max(-BACK - lx, lx - PAD_OUT - RAMP_MOST, 0.0)
                    ay = max(abs(ly) - PAD_HALF, 0.0)
                    d = math.hypot(ax, ay)
                    if d >= EASE:
                        continue
                    if lx < -BACK and d > 0:
                        continue                          # (inside the hive past the step: as it is)
                    u = d / EASE
                    u = u * u * (3 - 2 * u)
                    on_pad = lx <= PAD_OUT
                    want = sill if on_pad else sill + (lx - PAD_OUT) * RAMP_GRADE
                    for f, _ck, k in T._points(gx, gy):
                        old = f['h'][k]
                        if old < 4.0:
                            continue                      # (the sea stays)
                        if not on_pad and old <= want:
                            continue                      # (the ramp only cuts: the hill comes down to it)
                        if (gx, gy) not in T.changed:
                            T.changed[(gx, gy)] = old
                        before[(gx, gy)] = old
                        f['h'][k] = round((want + (old - want) * u) / cresttrail.STEP) * cresttrail.STEP
            # what grows or lies on the pad goes (a tree carried down with the ground stood in front of the door: 1 Dec 2026)
            clear = []
            for (ck, rk), q in refs.items():
                px, py = q['p'][0] - sx, q['p'][1] - sy
                lx, ly = px * ox + py * oy, -px * oy + py * ox
                if -BACK <= lx <= PAD_OUT + 60.0 and abs(ly) <= PAD_HALF + 60.0 and B.clearable(ck, rk):
                    clear.append((ck, rk))
            B.take_out(clear)
            rep.setdefault('cleared off pads', 0)
            rep['cleared off pads'] += len(clear)
        # the hive's own parts stay: the hive, its burnt twin, markers and fire at its middle
        for key, q in refs.items():
            if math.hypot(q['p'][0] - x, q['p'][1] - y) < OWN or key == (row['cell'], row['ref']):
                keep.add(key)
        fx, fy = W(0, my * 0.5)
        for key, q in refs.items():
            if math.hypot(q['p'][0] - fx, q['p'][1] - fy) < OWN:
                keep.add(key)
        # the door clear of the paper (door_front) and, where dug, onto the sill; the arrival out onto the ground in front
        dck, drk = row['door']
        keep.add((dck, drk))
        dp = list(refs[(dck, drk)]['p'])
        c, s = math.cos(rz), math.sin(rz)
        dlx = (dp[0] - x) * c - (dp[1] - y) * s
        dly = min(row['door y'], door_front(kind))
        dp[0], dp[1] = (round(v, 1) for v in W(dlx, dly))
        lift = door_lift(gd, refs[(dck, drk)]['base'])
        floor = sill if row['dig'] else (B.ground.at(dp[0], dp[1]) or z)
        dp[2] = round(floor + lift + DOOR_UP, 1)
        out.append({'op': 'move', 'cell': dck, 'ref': drk, 'p': dp})
        tel = refs[(dck, drk)].get('tel') or {}
        inside = tel.get('door')
        ick = by_ref.get(inside)
        arrive = None
        if ick:
            it = refs[(ick, inside)].get('tel') or {}
            if it.get('p'):
                ap = list(it['p'])
                if math.hypot(ap[0] - dp[0], ap[1] - dp[1]) < ARRIVE_NEAR:
                    ap[0], ap[1] = (round(v, 1) for v in W(dlx, dly - ARRIVE_OUT))
                ap[2] = round(B.ground.at(ap[0], ap[1]) + ARRIVE_UP, 1)
                out.append({'op': 'tel', 'cell': ick, 'ref': inside, 'tel': dict(it, p=ap)})
                arrive = ap
        rep['hives'].append({'ref': row['ref'], 'kind': kind, 'dug': row['mouth ground over floor'] if row['dig'] else 0, 'sill': sill,
                             'door': dp[:3], 'door moved out': round(row['door y'] - dly), 'arrival out': arrive and arrive[:3],
                             'land points': len(before),
                             'filled': sum(1 for k, v in before.items() if v < sill - 4), 'cut': sum(1 for k, v in before.items() if v > sill + 4)})
    moved, gone = T.reseat()
    # things on moved ground in the world's persistent cell (reseat looks only in grid cells)
    for (ck, rk), q in refs.items():
        if (ck, rk) in keep or (ck, rk) in B.moved:
            continue
        p = q['p']
        gx, gy = int(round(p[0] / 128.0)), int(round(p[1] / 128.0))
        if not any((gx + a, gy + b) in T.changed for a in (-1, 0, 1) for b in (-1, 0, 1)):
            continue
        g0, g1 = B.orig.at(p[0], p[1]), B.ground.at(p[0], p[1])
        if g0 is not None and g1 is not None and abs(g1 - g0) >= 2.0:
            B.moved[(ck, rk)] = p[:2] + [round(p[2] + g1 - g0, 1)] + p[3:]
    lands = []
    for k in sorted(B.forms):
        ck = gd.key(B.w.grid[k])
        lands.append({'op': 'land', 'cell': ck, 'land': B.forms[k]})
        B.cells.add(ck)
    moves = [{'op': 'move', 'cell': ck, 'ref': rk, 'p': p} for (ck, rk), p in sorted(B.moved.items())
             if (ck, rk) not in B.gone and (ck, rk) not in keep]
    rep.update(moved=len(moves), cleared=len(B.gone), land_cells=len(lands), cells=sorted(B.cells),
               kept=len(keep))
    return lands + B.ops + moves + out, rep
