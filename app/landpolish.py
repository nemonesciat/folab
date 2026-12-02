"""Land made good where people walk and look: a path graded into a road, beaches and banks smoothed.

The user, 26 Nov 2026: "some uneven places around the beaches, the lakes, want everything to look good and level. The path
from the beach to the road is still a little steep at the very end by the road at the start."

`Heights` holds the land points of some cells of a world (the mod's land first, else the plugin's), lets them be changed,
and turns what changed into ops: a `land` op a cell (heights in whole 8-unit steps, as LAND keeps them) and a `move` for
everything standing on ground that moved (the mod's own things and the plugin's, by how much the ground under its middle
moved), as landsoft does.

`grade_path(gd, pr, world, line)`: the ground along a walked line made one even climb, never steeper than `PATH_SLOPE`:
each point along it no lower than the far end allows going down at that slope, and no higher than the near end allows going
up (a bank filled below, a cut at the top: what was steepest is spread over the whole stretch). Across, the path is
level for `PATH_HALF` each side, then eased back into the ground as it was over `PATH_FEATHER`. Ground under road pieces
(and `NEAR_ROAD` round them) is never changed: the far end of the line is the road's own edge."""
import math
import re

import land

POINT = 128.0
CELL = 4096.0
STEP = 8.0
SEAT = 2.0              # a thing is moved when the ground under it moved this much
ON_GROUND = 200.0       # and only if it stands no higher than this over the ground as it was (a sign on its post goes too)
STAYS = re.compile(r'dock|pier|stilt|boardwalk|jetty|walkway|bridge|scaffold', re.I)
PATH_SLOPE = 0.33       # rise over run along a graded path: about 18 degrees, a steady walk
PATH_HALF = 192.0       # half the width levelled across a path
PATH_FEATHER = 320.0    # and beyond that, eased back to the ground as it was over this much


class Heights:
    """Land points of a world's cells by (column, row) of 128-unit points across the world (point (i, j) is at
    (i * 128, j * 128)), read when first asked for."""

    def __init__(self, gd, pr, world):
        self.gd, self.pr, self.world = gd, pr, world
        self.grid = gd.grid(world)
        self.forms, self.h, self.was = {}, {}, {}
        self.cache = {}
        self.names, self.stayed = {}, 0

    def _cell(self, cx, cy):
        if (cx, cy) in self.forms:
            return self.forms[(cx, cy)]
        c = self.grid.get((cx, cy))
        form = None
        if c is not None:
            form = self.pr.land.get(self.gd.key(c))
            if not form:
                e = self.gd.land_at(self.world, cx, cy)
                form = land.decode(self.gd, e, self.cache) if e else None
        self.forms[(cx, cy)] = form if form and form.get('h') else None
        if self.forms[(cx, cy)]:
            self.h[(cx, cy)] = [float(v) for v in form['h']]
            self.was[(cx, cy)] = list(self.h[(cx, cy)])
        return self.forms[(cx, cy)]

    def _where(self, i, j):
        """The cells that hold point (i, j): a point on a cell's edge is in both (or all four) cells."""
        out = []
        for cx in {i // 32, (i - 1) // 32} if i % 32 == 0 else {i // 32}:
            for cy in {j // 32, (j - 1) // 32} if j % 32 == 0 else {j // 32}:
                if self._cell(cx, cy):
                    out.append((cx, cy, i - cx * 32, j - cy * 32))
        return out

    def get(self, i, j):
        for cx, cy, pi, pj in self._where(i, j):
            return self.h[(cx, cy)][pj * 33 + pi]
        return None

    def set(self, i, j, z):
        for cx, cy, pi, pj in self._where(i, j):
            self.h[(cx, cy)][pj * 33 + pi] = z

    def at(self, x, y, arr='h'):
        """The height at a spot as the land draws it (between its four points), now or as it was (arr='was')."""
        fi, fj = x / POINT, y / POINT
        i, j = int(math.floor(fi)), int(math.floor(fj))
        s, t = fi - i, fj - j
        zs = []
        for a, b in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)):
            got = None
            for cx, cy, pi, pj in self._where(a, b):
                got = getattr(self, arr)[(cx, cy)][pj * 33 + pi]
                break
            if got is None:
                return None
            zs.append(got)
        return (zs[0] * (1 - s) + zs[1] * s) * (1 - t) + (zs[2] * (1 - s) + zs[3] * s) * t

    def ops(self):
        """(ops, report): a land op for each cell whose heights changed (whole steps), then a move for each thing on ground
        that moved."""
        out, cells = [], []
        for (cx, cy), h in sorted(self.h.items()):
            q = [round(v / STEP) * STEP for v in h]
            if all(abs(a - b) < 0.5 for a, b in zip(q, self.was[(cx, cy)])):
                continue
            self.h[(cx, cy)] = q
            form = dict(self.forms[(cx, cy)], h=q)
            out.append({'op': 'land', 'cell': self.gd.key(self.grid[(cx, cy)]), 'land': form})
            cells.append((cx, cy))
        moved = self.reseat(cells)
        return out + moved, {'cells': [list(c) for c in cells], 'moved': len(moved), 'stayed_up': self.stayed}

    def reseat(self, cells):
        out = []
        for cx, cy in cells:
            c = self.grid[(cx, cy)]
            ck = self.gd.key(c)
            mine = self.pr.cells.get(ck, {}).get('refs', {})
            seen = set()
            for rk, r in mine.items():
                seen.add(rk)
                p = r.get('p')
                if p and not r.get('removed'):
                    out += self._move(ck, rk, p, r.get('base'))
            try:
                game = self.gd.refs(c)
            except Exception:
                game = ()
            for r in game:
                rk = self.gd.key(r['ref'])
                if rk in seen or not r.get('pos') or r.get('base') is None:
                    continue
                out += self._move(ck, rk, list(r['pos']) + list(r.get('rot') or (0, 0, 0)), self.gd.key(r['base']))
        return out

    def _move(self, ck, rk, p, base=None):
        a, b = self.at(p[0], p[1], 'was'), self.at(p[0], p[1])
        if a is None or b is None or abs(b - a) < SEAT:
            return []
        # (only what rests on the ground goes with it: a pier's deck, a walkway, anything standing well over the land
        # stays where it is: settleup's everything sank piers and stilted shacks on 26 Nov 2026)
        if p[2] - a > ON_GROUND or (base and STAYS.search(self._edid(base))):
            self.stayed += 1
            return []
        return [{'op': 'move', 'cell': ck, 'ref': rk, 'p': [p[0], p[1], round(p[2] + b - a, 1)] + list(p[3:6])}]

    def _edid(self, b):
        if b not in self.names:
            import recordio
            try:
                self.names[b] = (recordio.field(self.pr.records[b], 'EDID') if b in self.pr.records else self.gd.edid(self.gd.from_key(b))) or ''
            except Exception:
                self.names[b] = ''
        return self.names[b]


def _along(line):
    """(segments, total length): each segment (ax, ay, bx, by, start distance, length)."""
    segs, d = [], 0.0
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        L = math.hypot(bx - ax, by - ay)
        segs.append((ax, ay, bx, by, d, L))
        d += L
    return segs, d


def _nearest(segs, x, y):
    """(distance along the line, distance off it) of the nearest point of the line to (x, y)."""
    best = None
    for ax, ay, bx, by, d0, L in segs:
        if L <= 0:
            continue
        t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / (L * L)))
        off = math.hypot(x - (ax + (bx - ax) * t), y - (ay + (by - ay) * t))
        if best is None or off < best[1]:
            best = (d0 + t * L, off)
    return best


def limited(ds, zs, slope):
    """The profile nearest zs (at distances ds along) that is nowhere steeper than slope, its two ends where zs has them:
    zs first clamped into what the two ends allow (no point further from either end's height than the slope reaches), then
    half way between the highest such profile under that and the lowest over it. Both are no steeper than slope and meet
    zs at its ends, so their mean is too."""
    n = len(zs)
    D = ds[-1] - ds[0]
    z0, z1 = zs[0], zs[-1]
    zc = []
    for d, z in zip(ds, zs):
        a, b = d - ds[0], D - (d - ds[0])
        zc.append(min(z0 + slope * a, z1 + slope * b, max(z0 - slope * a, z1 - slope * b, z)))
    up, lo = list(zc), list(zc)
    for k in range(1, n):
        up[k] = min(up[k], up[k - 1] + slope * (ds[k] - ds[k - 1]))
        lo[k] = max(lo[k], lo[k - 1] - slope * (ds[k] - ds[k - 1]))
    for k in range(n - 2, -1, -1):
        up[k] = min(up[k], up[k + 1] + slope * (ds[k + 1] - ds[k]))
        lo[k] = max(lo[k], lo[k + 1] - slope * (ds[k + 1] - ds[k]))
    return [(a + b) / 2 for a, b in zip(up, lo)]


PATH_CLEAR = 128.0      # plants standing this near a graded path's line are taken off it (a path through bushes isn't one)


def grade_path(gd, pr, world, line, slope=PATH_SLOPE, half=PATH_HALF, feather=PATH_FEATHER, held=None, heights=None,
               clear=PATH_CLEAR):
    """(ops, report). line: [(x, y), ...] from where the path is fine to where it meets the road. held(x, y): ground that
    stays (default: road pieces and round them). clear: plants this near the line are taken out (0: none)."""
    import understory
    H = heights or Heights(gd, pr, world)
    if held is None:
        keys = {gd.key(c) for c in H.grid.values()}
        held = understory._roads(gd, pr, world, keys)
    segs, total = _along(line)
    # the profile along the line now, every 32 units
    n = max(2, int(total // 32) + 1)
    ds = [total * k / (n - 1) for k in range(n)]

    def point_at(d):
        for ax, ay, bx, by, d0, L in segs:
            if d <= d0 + L or (ax, ay, bx, by, d0, L) == segs[-1]:
                t = 0.0 if L <= 0 else max(0.0, min(1.0, (d - d0) / L))
                return ax + (bx - ax) * t, ay + (by - ay) * t
    zs = [H.at(*point_at(d)) for d in ds]
    z0, z1 = zs[0], zs[-1]
    if total * slope < abs(z1 - z0):
        slope = abs(z1 - z0) / total + 0.01      # (can't be gentler than the whole climb over the whole length)
    target = limited(ds, zs, slope)
    # (smoothed a little along, so the climb has no corners where it turns from following the ground to the even grade)
    for _ in range(3):
        target = [target[0]] + [(target[k - 1] + 2 * target[k] + target[k + 1]) / 4 for k in range(1, n - 1)] + [target[-1]]
    xs = [p[0] for p in line]
    ys = [p[1] for p in line]
    reach = half + feather
    changed, most_up, most_down = 0, 0.0, 0.0
    for j in range(int((min(ys) - reach) // POINT), int((max(ys) + reach) // POINT) + 2):
        for i in range(int((min(xs) - reach) // POINT), int((max(xs) + reach) // POINT) + 2):
            x, y = i * POINT, j * POINT
            got = _nearest(segs, x, y)
            if got is None or got[1] > reach:
                continue
            d, off = got
            now = H.get(i, j)
            if now is None or held(x, y):
                continue
            k = min(n - 1, int(round(d / total * (n - 1))))
            want = target[k]
            w = 1.0 if off <= half else 0.5 + 0.5 * math.cos(math.pi * (off - half) / feather)
            z = now + (want - now) * w
            if abs(z - now) >= 0.5:
                H.set(i, j, z)
                changed += 1
                most_up, most_down = max(most_up, z - now), min(most_down, z - now)
    ops, rep = H.ops()
    gone = _plants_on(gd, pr, segs, clear) if clear else []
    ops = [o for o in ops if o.get('ref') not in {g['ref'] for g in gone}] + gone
    rep['plants_off_the_path'] = len(gone)
    after = [H.at(*point_at(d)) for d in ds]
    # (steepest over a land point's spacing: finer, the 8-unit steps of LAND read as slope)
    k4 = max(1, int(round(POINT / (ds[1] - ds[0]))))
    steep = lambda zz: max(abs(zz[k + k4] - zz[k]) / (ds[k + k4] - ds[k]) for k in range(len(zz) - k4))
    steepest_before, steepest_after = steep(zs), steep(after)
    rep.update({'points': changed, 'most_raised': round(most_up), 'most_cut': round(-most_down), 'length': round(total),
                'climb': round(z1 - z0), 'steepest_before': round(steepest_before, 2), 'steepest_after': round(steepest_after, 2),
                'profile_before': [round(z) for z in zs[::8]], 'profile_after': [round(z) for z in after[::8]]})
    return ops, rep


def _plants_on(gd, pr, segs, clear):
    """Remove ops for the plants (understory.PLANTY by editor ID) standing within `clear` of the line."""
    import recordio
    import understory
    xs = [v for a in segs for v in (a[0], a[2])]
    ys = [v for a in segs for v in (a[1], a[3])]
    x0, x1, y0, y1 = min(xs) - clear, max(xs) + clear, min(ys) - clear, max(ys) + clear
    names, out = {}, []

    def planty(b):
        if b not in names:
            try:
                e = recordio.field(pr.records[b], 'EDID') if b in pr.records else gd.edid(gd.from_key(b))
            except Exception:
                e = ''
            names[b] = bool(understory.PLANTY.search(e or ''))
        return names[b]
    for ck, c in pr.cells.items():
        for rk, r in c.get('refs', {}).items():
            p, b = r.get('p'), r.get('base')
            if not p or not b or r.get('removed') or not (x0 <= p[0] <= x1 and y0 <= p[1] <= y1):
                continue
            got = _nearest(segs, p[0], p[1])
            if got and got[1] <= clear and planty(b):
                out.append({'op': 'remove', 'cell': ck, 'ref': rk})
    return out


# ---------- beaches and banks ----------
SHORE_NEAR = 4          # land points this near water are its bank
SHORE_FLAT = 0.35       # ground steeper than this (over SMOOTH_R round it) is a cliff or a bluff: left as it is
SMOOTH_R = 2            # a point's ground "as it should be" is the mean of the 5 x 5 points round it (640 units across)
LUMP = 12.0             # a shore point standing this far off that is a lump or a pit
SHORE_SPREAD = 2        # the points round a lump eased with it
SHORE_ROUNDS = 80       # rounds of easing
SHORE_MOST = 64.0       # the most a point is raised (a pit filled), and how deep under water the shore reaches
SHORE_DOWN = 600.0      # the most a point is let down (a spike of land on a beach: one stood 496 over the sand, 19,-8)
WATER_KEEP = 8.0        # dry ground stays this far over its water, the bottom this far under: no shore line moves
POCKET = 64            # a pocket of sea-level water this many land points or fewer, not joined to the sea, is filled (a
POCKET_FILL = 200.0     # puddle in the grass: Waikiki's shore, -24,-3); never raised more than this
HOLD_SIZE = 256.0       # anything standing this big across holds the ground under it (buildings, piers, walls, slabs)
HOLD_MARGIN = 64.0
_SOFT = []              # (plants, rocks, rubble and litter move with the ground instead: made on first use)


def _soft(edid):
    import re
    import osmdress
    import understory
    if not _SOFT:
        _SOFT.append(re.compile(understory.PLANTY.pattern + '|' + osmdress.LIES.pattern + '|grass|heap|marker', re.I))
    return bool(_SOFT[0].search(edid or ''))


def shore_grid(gd, pr, world, progress=None):
    """The whole world's land as arrays: (H heights, W water heights, sand, i0, j0) by land point, NaN off the land; the
    point (r, c) is world point (j0 + r, i0 + c). Sand by the top texture's class (understory.CLASSES)."""
    import numpy as np
    import recordio
    import roadgen
    import understory
    grid = gd.grid(world)
    xs, ys = [k[0] for k in grid], [k[1] for k in grid]
    X0, Y0 = min(xs), min(ys)
    A, D = (max(xs) - X0 + 1) * 32 + 1, (max(ys) - Y0 + 1) * 32 + 1
    H = np.full((D, A), np.nan)
    WAT = np.full((D, A), np.nan)
    SAND = np.zeros((D, A), bool)
    g = roadgen.Ground(gd, pr, world)
    cache, names = {}, {}

    def edid_of(key):
        if key not in names:
            try:
                names[key] = recordio.field(pr.records[key], 'EDID') if key in pr.records else gd.edid(gd.from_key(key))
            except Exception:
                names[key] = ''
        return names[key]
    for n, ((cx, cy), cell) in enumerate(sorted(grid.items())):
        if progress and n % 500 == 0:
            progress('Reading the land', n, len(grid))
        form = pr.land.get(gd.key(cell))
        if not form:
            e = gd.land_at(world, cx, cy)
            form = land.decode(gd, e, cache) if e else None
        if not form or not form.get('h'):
            continue
        oy, ox = (cy - Y0) * 32, (cx - X0) * 32
        H[oy:oy + 33, ox:ox + 33] = np.array(form['h'], float).reshape(33, 33)
        wl = g.water(cx * CELL + 2048, cy * CELL + 2048)
        if wl is not None:
            # (a point on a cell's edge is in both cells: the higher water is the one drawn over it)
            WAT[oy:oy + 33, ox:ox + 33] = np.fmax(WAT[oy:oy + 33, ox:ox + 33], wl)
        for qi, q in enumerate(form.get('q') or ()):
            qx, qy = qi % 2, qi // 2
            for pj in range(17):
                for pi in range(17):
                    k = understory._top(q, pi, pj)
                    if k and understory.class_of(edid_of(k)) == 'sand':
                        SAND[oy + qy * 16 + pj, ox + qx * 16 + pi] = True
    return H, WAT, SAND, X0 * 32, Y0 * 32


def _box_mean(np, a, ok, r):
    def box(v):
        c = np.cumsum(np.cumsum(np.pad(v, ((r + 1, r), (r + 1, r))), 0), 1)
        return c[2 * r + 1:, 2 * r + 1:] - c[:-2 * r - 1, 2 * r + 1:] - c[2 * r + 1:, :-2 * r - 1] + c[:-2 * r - 1, :-2 * r - 1]
    return box(np.where(ok, a, 0.0)) / np.maximum(box(ok.astype(float)), 1)


def _grow(work, n):
    for _ in range(n):
        m = work.copy()
        m[1:] |= work[:-1]
        m[:-1] |= work[1:]
        m[:, 1:] |= work[:, :-1]
        m[:, :-1] |= work[:, 1:]
        work = m
    return work


def shore_of(np, H, WAT, SAND):
    """(shore, deviation, water level, land): the gentle shore (sand, or within SHORE_NEAR of water; not steeper than
    SHORE_FLAT; not deep under water) and how far each point stands off the ground round it."""
    land_ = ~np.isnan(H)
    sm = _box_mean(np, H, land_, SMOOTH_R)
    gy, gx = np.gradient(np.where(land_, sm, np.nan), POINT)
    slope = np.nan_to_num(np.hypot(gx, gy), nan=9.0)
    wl = np.nan_to_num(WAT, nan=-1e9)
    near = _grow(land_ & (H < wl), SHORE_NEAR)
    shore = land_ & (np.nan_to_num(H, nan=-1e9) >= wl - SHORE_MOST) & (SAND | near) & (slope < SHORE_FLAT)
    return shore, np.where(shore, H - sm, 0.0), wl, land_


def _count(np, shore, dev):
    a = np.abs(dev)
    return {'lumps_12': int((shore & (a >= 12)).sum()), 'lumps_16': int((shore & (a >= 16)).sum()),
            'lumps_24': int((shore & (a >= 24)).sum()), 'lumps_40': int((shore & (a >= 40)).sum())}


def smooth_shores(gd, pr, world, grid=None, progress=None, cells=None):
    """(ops, report): the lumps and pits of the gentle shore eased away (see the constants above). grid: shore_grid's answer
    if already read; cells: only these (cx, cy) cells' points are changed."""
    import numpy as np
    import recordio
    import understory
    H, WAT, SAND, i0, j0 = grid or shore_grid(gd, pr, world, progress)
    shore, dev, wl, land_ = shore_of(np, H, WAT, SAND)
    before = dict(_count(np, shore, dev), shore_points=int(shore.sum()))
    pockets, H0 = _pockets(np, H, WAT, wl, land_)
    before['pockets'] = int(pockets.sum())
    H = np.where(pockets, wl + WATER_KEEP, H)      # (filled first; then eased with the rest)
    shore = shore | pockets
    work = _grow((shore & (np.abs(dev) >= LUMP)) | pockets, SHORE_SPREAD) & shore
    if cells is not None:
        keep = np.zeros_like(work)
        for cx, cy in cells:
            r0, c0 = cy * 32 - j0, cx * 32 - i0
            keep[max(0, r0):r0 + 33, max(0, c0):c0 + 33] = True
        work &= keep
    # what holds the ground: road pieces (and round them), and anything big standing there
    keys = {gd.key(c) for c in gd.grid(world).values()}
    on_road = understory._roads(gd, pr, world, keys)
    held = np.zeros_like(work)
    rows, cols = np.nonzero(work)
    for r, c in zip(rows, cols):
        if on_road((c + i0) * POINT, (r + j0) * POINT):
            held[r, c] = True
    names, boxes = {}, {}

    def info(b):
        if b not in names:
            try:
                if b.startswith('+'):
                    import osmdress
                    rec = pr.records.get(b)
                    names[b] = recordio.field(rec, 'EDID') if rec else ''
                    boxes[b] = osmdress._own_box(rec)
                else:
                    import townbuild
                    names[b] = gd.edid(gd.from_key(b)) or ''
                    boxes[b] = townbuild.obnd(gd, b)
            except Exception:
                names[b], boxes[b] = '', None
        return names[b], boxes[b]
    hold_n = 0
    grid_ = gd.grid(world)
    wc = {(int((c + i0) // 32), int((r + j0) // 32)) for r, c in zip(rows, cols)}
    near_cells = {(cx + dx, cy + dy) for cx, cy in wc for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    for xy in near_cells:
        cell = grid_.get(xy)
        if cell is None:
            continue
        for p, s, b in _refs_of(gd, pr, cell):
            e, box = info(b)
            if not box or _soft(e) or max(box[3] - box[0], box[4] - box[1]) * s < HOLD_SIZE:
                continue
            hold_n += 1
            _mark_box(held, p, s, box, i0, j0)
    held_lumps = int((held & work).sum())
    work &= ~held
    Z = ease(np, H, wl, work, progress)
    Z = np.where(work, np.round(Z / STEP) * STEP, H)
    H = H0                                       # (what was there: a filled pocket counts as changed)
    Z = np.where(work, Z, H)
    changed = work & (np.abs(Z - H) >= STEP / 2)
    after = _count(np, shore, np.where(shore, Z - _box_mean(np, Z, land_, SMOOTH_R), 0.0))
    Hs = Heights(gd, pr, world)
    for r, c in zip(*np.nonzero(changed)):
        Hs.get(int(c + i0), int(r + j0))
        Hs.set(int(c + i0), int(r + j0), float(Z[r, c]))
    ops, rep = Hs.ops()
    d = np.abs(Z - H)[changed]
    rr, cc = np.nonzero(changed & (np.abs(Z - H) >= 160))
    big = sorted(zip((Z - H)[rr, cc].tolist(), ((cc + i0) * POINT).tolist(), ((rr + j0) * POINT).tolist()), key=lambda t: t[0])
    rep['biggest'] = [[round(m), round(x), round(y)] for m, x, y in big[:12] + big[-4:]]
    rep['moved_160_or_more'] = len(big)
    rep.update({'before': before, 'after': after, 'points': int(changed.sum()), 'held_by_things': hold_n,
                'lump_points_held': held_lumps, 'most_moved': float(d.max()) if d.size else 0.0,
                'mean_moved': round(float(d.mean()), 1) if d.size else 0.0})
    return ops, rep


def _pockets(np, H, WAT, wl, land_):
    """(mask, H as it was): land points under sea-level water in pockets of POCKET points or fewer that touch neither the
    sea nor the map's edge, and no more than POCKET_FILL under the water."""
    H0 = H.copy()
    wet = land_ & (np.nan_to_num(H, nan=1e9) < wl) & (np.nan_to_num(WAT, nan=1e9) <= 0.5)
    try:
        from scipy import ndimage
    except ImportError:
        return np.zeros_like(wet), H0
    lab, n = ndimage.label(wet)
    if not n:
        return np.zeros_like(wet), H0
    sizes = np.bincount(lab.ravel())
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())
    small = np.zeros(n + 1, bool)
    for k in range(1, n + 1):
        small[k] = sizes[k] <= POCKET and k not in edge
    mask = small[lab] & (wl - np.nan_to_num(H) <= POCKET_FILL)
    # (a pocket any point of which is deeper than POCKET_FILL stays whole: a pool in part filled is worse)
    deep = np.unique(lab[small[lab] & ~mask])
    mask &= ~np.isin(lab, deep)
    return mask, H0


def ease(np, H, wl, work, progress=None):
    """The shore's points in `work` eased: each round, most of the way to the mean of the four round them, never let down
    more than SHORE_DOWN or raised more than SHORE_MOST, dry ground kept WATER_KEEP over its water (wl) and the bottom under."""
    orig = np.nan_to_num(H, nan=0.0)
    dry = orig >= wl
    floor = np.where(dry, wl + np.minimum(WATER_KEEP, orig - wl), -1e9)
    ceil = np.where(dry, 1e9, np.where(orig <= wl - WATER_KEEP, wl - WATER_KEEP, orig))
    Z = H.copy()
    P = np.pad(Z, 1, constant_values=np.nan)
    for k in range(SHORE_ROUNDS):
        if progress and k % 10 == 0:
            progress('Easing the shore', k, SHORE_ROUNDS)
        P[1:-1, 1:-1] = Z
        mean = np.nanmean(np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]]), axis=0)
        new = np.clip(Z + 0.6 * (mean - Z), orig - SHORE_DOWN, orig + SHORE_MOST)
        Z = np.where(work, np.minimum(np.maximum(new, floor), ceil), Z)
    return Z


def _refs_of(gd, pr, cell):
    """[(place, size, base)] of everything standing in a cell as the mod leaves it."""
    ck = gd.key(cell)
    mine = pr.cells.get(ck, {}).get('refs', {})
    out = []
    for rk, r in mine.items():
        if r.get('p') and r.get('base') and not r.get('removed'):
            out.append((r['p'], float(r.get('s') or 1.0), r['base']))
    try:
        game = gd.refs(cell)
    except Exception:
        game = ()
    for r in game:
        rk = gd.key(r['ref'])
        if rk in mine or not r.get('pos') or r.get('base') is None:
            continue
        out.append((list(r['pos']) + list(r.get('rot') or (0, 0, 0)), float(r.get('scale') or 1.0), gd.key(r['base'])))
    return out


def _mark_box(held, p, s, box, i0, j0):
    c, sn = math.cos(p[5]), math.sin(p[5])
    rad = math.hypot(max(abs(box[0]), abs(box[3])), max(abs(box[1]), abs(box[4]))) * s + HOLD_MARGIN
    gi, gj, gr = p[0] / POINT - i0, p[1] / POINT - j0, rad / POINT + 1
    D, A = held.shape
    for j in range(max(0, int(gj - gr)), min(D - 1, int(gj + gr) + 1) + 1):
        for i in range(max(0, int(gi - gr)), min(A - 1, int(gi + gr) + 1) + 1):
            dx, dy = (i - gi) * POINT, (j - gj) * POINT
            lx, ly = dx * c - dy * sn, dx * sn + dy * c
            if box[0] * s - HOLD_MARGIN <= lx <= box[3] * s + HOLD_MARGIN and box[1] * s - HOLD_MARGIN <= ly <= box[4] * s + HOLD_MARGIN:
                held[j, i] = True
