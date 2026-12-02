"""Water that stands in the air at a cell's edge, let down (the look-round, 26 Nov 2026: in the hills between Kailua and
Kane'ohe a sheet of water hung over the road at 3,051, a whole cell's worth, with its edge cut straight in the air).

A cell's water is one level over the whole cell. Where a cell has a level of its own (a lake, a reservoir, a canal) and the
land along one of its edges is lower than that level while the cell beyond has lower water (or none), the water shows as a
wall standing on that edge. `walls(gd, pr, world)` finds every such lake: cells joined by the same level are one lake, and its
"rim" is every land point on its outer edges where the water beyond is lower. `ops` lets each lake down to just under its
lowest rim point (`UNDER`), so the water meets land everywhere it ends; a lake left with less than `KEEP` points under water
in all its cells is made dry, as the writer makes cells with no water to see (`espwrite.DRY_BELOW` under its lowest land).
The sea, and every cell at the world's own level, are never changed."""
import numpy as np

UNDER = 8.0          # the water stands this far under the lowest land at its rim
KEEP = 12            # fewer land points than this under the water in the whole lake: it's dry
SMALL = 32.0         # a step of water this high or less at a rim is left (a pond a little over the sea beside it)
KEEP_SHARE = 0.4     # let down only if this share of the lake's water is left; else its rim is raised (a dam) if that is small,
DAM_POINTS = 0       # rim points raised to close a lake: none (a raised row of points read as a straight fin across the water, 26 Nov)
DAM_MOST = 160.0     # raised no more than this (a row of points raised more reads as a fin); else the lake is made dry
SAME = 0.5           # cells with levels this close are one lake
POINT = 128.0
BIG = 800            # a lake this many points wet whose wall is under TALL is left for the user rather than dried
TALL = 300.0
LEAVE = {(-13, 31)}   # Nu'uanu's reservoir: letting it down to close its rim leaves 42 of its 1,626 points wet; the user decides


def _levels(gd, pr, world):
    import roadgen
    G = roadgen.Ground(gd, pr, world)
    grid = gd.grid(world)
    lv, h = {}, {}
    for (cx, cy), c in grid.items():
        hh = G.cell((cx, cy))
        if not hh:
            continue
        h[(cx, cy)] = np.array(hh, float).reshape(33, 33)
        w = G.water(cx * 4096 + 2048, cy * 4096 + 2048)
        lv[(cx, cy)] = None if w is None or w > 1e30 else float(w)
    import struct
    d = gd.fields(world).get('DNAM')
    sea = struct.unpack_from('<f', d, 4)[0] if d and len(d) >= 8 else 0.0
    return lv, h, sea, grid


def _edge(h, side):
    return {'e': h[:, 32], 'w': h[:, 0], 'n': h[32, :], 's': h[0, :]}[side]


STEPS = {'e': (1, 0), 'w': (-1, 0), 'n': (0, 1), 's': (0, -1)}


def walls(gd, pr, world):
    """[{cells, level, rim_low, wall_points, wet_points}] for every lake whose water stands over land at its rim."""
    lv, h, sea, grid = _levels(gd, pr, world)
    seen, out = set(), []
    for xy, L in lv.items():
        if L is None or xy in seen or abs(L - sea) < SAME or L < -1000:
            continue
        group, todo = [], [xy]
        seen.add(xy)
        while todo:
            a = todo.pop()
            group.append(a)
            for dx, dy in STEPS.values():
                b = (a[0] + dx, a[1] + dy)
                if b not in seen and lv.get(b) is not None and abs(lv[b] - L) < SAME:
                    seen.add(b)
                    todo.append(b)
        rim, wall_pts = [], 0
        for a in group:
            for side, (dx, dy) in STEPS.items():
                b = (a[0] + dx, a[1] + dy)
                if b in group:
                    continue
                other = lv.get(b)
                if other is not None and other >= L - SAME:
                    continue                    # (the water beyond is as high: no wall here)
                e = _edge(h[a], side)
                beyond = -1e9 if other is None else other
                for n, z in enumerate(e.tolist()):
                    pi, pj = {'e': (32, n), 'w': (0, n), 'n': (n, 32), 's': (n, 0)}[side]
                    rim.append((z, max(z, beyond), a[0] * 32 + pi, a[1] * 32 + pj))
                wall_pts += int((e < L).sum())
        wet = sum(int((h[a] < L).sum()) for a in group)
        if wall_pts:
            drop = max(L - top for _z, top, _i, _j in rim)
            out.append({'cells': sorted(group), 'level': L, 'rim_low': float(min(z for z, *_r in rim)), 'wall_points': wall_pts,
                        'wet_points': wet, 'land_low': float(min(h[a].min() for a in group)), 'drop': float(drop),
                        'dam': [(i, j, z) for z, _t, i, j in rim if z < L + UNDER], 'rim': rim})
    return out


def ops(gd, pr, world):
    """(ops, report): each lake with a wall let down under its rim, or made dry."""
    lakes = walls(gd, pr, world)
    lv, h, sea, grid = _levels(gd, pr, world)
    out, rows = [], []
    dams = []
    for k in lakes:
        row = {'cells': [list(a) for a in k['cells']], 'was': k['level'], 'drop': round(k['drop']), 'wall_points': k['wall_points'],
               'wet_before': k['wet_points']}
        if any(tuple(a) in LEAVE for a in k['cells']):
            rows.append(dict(row, did='left for the user (a real lake)'))
            continue
        if k['drop'] <= SMALL:
            rows.append(dict(row, did='left (a step of %d)' % k['drop']))
            continue
        # the highest level (no higher than it was) whose rim can be closed by raising few points a little: the lake keeps
        # as much of its water as that allows; with no rim to raise, that is just under its lowest rim point
        best = None
        rim_all = k['rim']
        for top in [k['level']] + [z - UNDER for z in sorted({z for z, *_r in rim_all}, reverse=True) if z - UNDER < k['level']]:
            low = [(i, j, z) for z, _t, i, j in rim_all if z < top + UNDER]
            most = max((top + UNDER - z for _i, _j, z in low), default=0.0)
            if len(low) <= DAM_POINTS and most <= DAM_MOST:
                wet = sum(int((h[a_] < top).sum()) for a_ in k['cells'])
                if wet >= KEEP:
                    best = (top, low, most, wet)
                break
        if best is not None:
            top, low, most, wet = best
            if top < k['level'] - 0.5:
                for a in k['cells']:
                    out.append({'op': 'water', 'cell': gd.key(grid[a]), 'h': round(top, 1)})
            dams.extend((i, j, top + UNDER) for i, j, _z in low)
            rows.append(dict(row, did='kept at %.0f, %d rim points raised (most %.0f)' % (top, len(low), most), now=round(top, 1),
                             wet_after=wet))
        elif k['wet_points'] >= BIG and k['drop'] < TALL:
            rows.append(dict(row, did='left for the user (a pond of %d points; closing it would dry it)' % k['wet_points']))
        else:
            import espwrite
            for a in k['cells']:
                out.append({'op': 'water', 'cell': gd.key(grid[a]), 'h': round(float(h[a].min()) - espwrite.DRY_BELOW, 1)})
            rows.append(dict(row, did='dry', wet_after=0))
    if dams:
        import landpolish
        Hs = landpolish.Heights(gd, pr, world)
        for i, j, z in dams:
            was = Hs.get(i, j)
            if was is not None and was < z:
                Hs.set(i, j, z)
        lops, _rep = Hs.ops()
        out += lops
    return out, {'lakes': len(lakes), 'rows': rows}
