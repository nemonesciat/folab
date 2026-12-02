"""Basalt retaining walls on the island's sheer earth cuts, and Diamond Head's empty rim shaft filled (the user, 27 Nov 2026,
through the Workshop: "Yes ... build option (a)": face the sheer road cuts and camp pits with FOLab's black basalt retaining
walls set against each wall's face, so the raw earth face is hidden; fill Diamond Head's empty rim shaft).

The look-round (26 Nov) found about 50 places where flat ground (a road's bed, a camp's yard) is cut into a hillside and the
hill stands straight up beside it, 300 to 1,600 high in one land step (128 across). Laying the hill back didn't work where
roads hold both the foot and the top (switchbacks); a wall of stone across the face does, as on Hawai'i's own mountain
roads.

Pieces (set 'walls', wallset's dry-stacked lava-rock pictures, capstones on top): `retain_<h>` a length of `LONG` along x,
`h` high (`HEIGHTS`), wallset's lava body half `wallset.KINDS['lava']['half']` thick, going `wallset.FOOT` on into the
ground, one collision box. Closed, as every wallset part is.

`find(H, WAT)`: wall points are neighbouring land points more than `JUMP` apart beside flat ground (a 3 x 3 spread under
`FLAT`), not under water, not within `EDGE` of the land's own end; grouped into sites. `plan`: along each site's foot (the
low point of each jump), a length every `ALONG` or more (greedy, so a curved cut gets lengths turned with it), its back
into the hill (the mean way to the higher neighbours round it), its front `FRONT` out onto the flat, as high as the cut
there and `OVER` more (the shortest piece that reaches), standing on the flat's height. None within `DOOR_CLEAR` of a door.
`fill_shaft`: the land of the empty shaft on Diamond Head's rim (`SHAFT`) relaxed from the ground round it (what rests on
it moves with it)."""
import math

import numpy as np

import modelsets
import wallset

SET = 'walls'
LONG = 512.0
HEIGHTS = (320, 576, 832, 1088, 1344, 1600)
JUMP = 300.0
FLAT = 24.0           # (a road's bed climbs: a sloping plane spreads 13 over a 3 x 3 at 16 a point)
HOLD_NEAR = 1152.0    # a length stands only where a road piece (its middle: pieces are up to 2,048 long) or a building is this near: a road cut or a camp's pit, never a
                      # natural cliff's foot
EDGE = 40
ALONG = 3                 # land points between lengths' middles (384: a length of 512 overlaps its neighbours)
FRONT = 19.0              # the wall's front this far out on the flat from the foot of the cut (it covers the face whole)
OVER = 48.0
DOOR_CLEAR = 400.0
SITE_GAP = 2
SITE_MOST = 6           # a site with fewer wall points than this is left (the look-round's ~50 places have 6 or more)
POINT = 128.0
ALONE = 700.0          # a length with no other this near is left out
CORNER_NEAR = 640.0    # neighbouring lengths this near that turn CORNER_TURN or more get a length between them
CORNER_TURN = 25.0
SHAFT = (-68864.0, -51328.0, 12)      # x, y, half-size in land points: Diamond Head's rim, the empty two-level shaft


def retain(h):
    P = []
    wallset._body(P, 'lava', -LONG / 2, LONG / 2, top=float(h), seed=900 + h)
    half = wallset.KINDS['lava']['half']
    wallset._solid_box(P, -LONG / 2, -half, 0.0, LONG / 2, half, float(h))
    return {'name': 'FOLabRetainLava%d' % h, 'looks': wallset._looks('lava'), 'parts': P}


PIECES = {'retain_%d' % h: ('Lava-rock retaining wall, %d high' % h, (lambda h=h: retain(h))) for h in HEIGHTS}


def _register():
    for key, (label, fn) in PIECES.items():
        modelsets.PIECES.setdefault(key, {'label': label, 'set': SET, 'file': key, 'describe': fn, 'edid': fn()['name']})


_register()


def _jumps(Hf):
    j = np.zeros_like(Hf)
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)):
        j = np.maximum(j, np.abs(Hf - np.roll(np.roll(Hf, -dr, 0), -dc, 1)))
    return j


def find(H, WAT):
    """(wall mask, labels, count)."""
    from scipy import ndimage
    land_ = ~np.isnan(H)
    Hf = np.where(land_, H, np.nanmin(H))
    wl = np.nan_to_num(WAT, nan=-1e9)
    m = ndimage.uniform_filter(Hf, 3)
    std = np.sqrt(np.maximum(ndimage.uniform_filter(Hf * Hf, 3) - m * m, 0))
    flat = ndimage.binary_dilation(std < FLAT, iterations=1)
    ok = land_ & ndimage.binary_erosion(land_, iterations=EDGE)
    wall = (_jumps(Hf) > JUMP) & flat & ok & (Hf > wl - 50)
    lab, n = ndimage.label(ndimage.binary_dilation(wall, iterations=SITE_GAP))
    return wall, np.where(wall, lab, 0), n


LAP = 64.0            # lengths of a run overlap this much at least (closes the outside of a turn up to ~25 degrees)
SMOOTH = 2            # foot points each side averaged into the run's line
LINK = 8.0            # foot points this near (in land points, 1,024) belong to one line: a low stretch in a cut is walled across
BESIDE = 4.0          # foot points this near a stretch's line are its own (a cut's foot is a band 2 or 3 points wide)
BEND = 30.0           # degrees: a sharper bend in a run gets a corner length
BRANCH_MOST = 4       # a branch off a stretch with this many foot points or more gets a run of its own


def _line(pts):
    """The foot points of a site in order along it: the longest way through the graph of points within `LINK`
    (a curved or bent cut keeps its shape; strays off the line are left out)."""
    n = len(pts)
    if n == 1:
        return [0]
    P = np.array(pts, float)
    D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
    near = [np.nonzero((D[k] <= LINK) & (D[k] > 0))[0] for k in range(n)]

    def far(s):
        import heapq
        dist, prev, q = {s: 0.0}, {s: None}, [(0.0, s)]
        while q:
            d, k = heapq.heappop(q)
            if d > dist[k]:
                continue
            for m in near[k]:
                nd = d + D[k, m]
                if nd < dist.get(m, 1e18):
                    dist[m], prev[m] = nd, k
                    heapq.heappush(q, (nd, m))
        end = max(dist, key=dist.get)
        return end, prev
    a, _ = far(0)
    b, prev = far(a)
    path = [b]
    while prev[path[-1]] is not None:
        path.append(prev[path[-1]])
    return path


def _lines(pts):
    """Every stretch of a site's foot, each in order along it: the points split where they lie more than `LINK` apart
    (1 Dec 2026: a run stopped at a gap in the foot and left the cut beyond it bare), each part's longest way through,
    and what a part's longest way leaves (a branch) taken again while it has `BRANCH_MOST` points or more."""
    left = list(range(len(pts)))
    out = []
    while len(left) >= 2:
        P = np.array([pts[k] for k in left], float)
        D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
        comp, todo = {0}, [0]
        while todo:
            k = todo.pop()
            for m in np.nonzero(D[k] <= LINK)[0]:
                if int(m) not in comp:
                    comp.add(int(m))
                    todo.append(int(m))
        part = sorted(comp)
        path = [part[q] for q in _line([tuple(P[k]) for k in part])]
        if len(path) >= 2:
            out.append([left[k] for k in path])
        on = set(path)
        drop = set(part) if len(path) < 2 else {k for k in part if k in on or min(D[k, q] for q in path) <= BESIDE}
        rest = [k for k in part if k not in drop]
        if len(rest) < BRANCH_MOST:
            drop |= set(rest)
        left = [left[k] for k in range(len(left)) if k not in drop]
    return out


def plan(H, WAT, i0, j0):
    """[{'site', 'x', 'y', 'z', 'rz', 'h', 'cut'}]: per cut one run of lengths laid end to end along the cut's foot (the
    foot points in order, smoothed), each overlapping the next by `LAP` or more, its back to the hill, standing on the
    lowest flat ground along it; heights step only where the cut does (a single low length between two higher is raised).
    Before 1 Dec 2026 each length took its own turn from the points round it: the user saw fins, not a wall."""
    from scipy import ndimage
    wall, lab, n = find(H, WAT)
    Hf = np.where(np.isnan(H), -1e9, H)
    out = []
    runs = [0]
    half = wallset.KINDS['lava']['half']
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None or int((lab[sl] == i).sum()) < SITE_MOST:
            continue
        foot = []
        for r, c in zip(*np.nonzero(lab[sl] == i)):
            r, c = r + sl[0].start, c + sl[1].start
            vx = vy = top = 0.0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr or dc) and 0 <= r + dr < Hf.shape[0] and 0 <= c + dc < Hf.shape[1]:
                        d = Hf[r + dr, c + dc] - Hf[r, c]
                        if d > JUMP:
                            L = math.hypot(dr, dc)
                            vx += dc / L * d
                            vy += dr / L * d
                            top = max(top, d)
            if top > 0:
                foot.append((r, c, vx, vy, top))
        if len(foot) < 2:
            continue
        for order in _lines([(f[1], f[0]) for f in foot]):
            line = np.array([[foot[k][1], foot[k][0]] for k in order], float)
            if len(line) > 2 * SMOOTH + 1:
                k = 2 * SMOOTH + 1
                pad = np.vstack([line[:1].repeat(SMOOTH, 0), line, line[-1:].repeat(SMOOTH, 0)])
                sm = np.array([pad[j:j + k].mean(0) for j in range(len(line))])
                sm[0], sm[-1] = line[0], line[-1]               # (the run reaches the cut's ends)
                line = sm
            seg = np.hypot(*(line[1:] - line[:-1]).T) * POINT
            arc = np.concatenate([[0.0], np.cumsum(seg)])
            total = float(arc[-1])
            if total < LONG * 0.6:
                continue

            def at(t):
                t = min(max(t, 0.0), total)
                j = min(int(np.searchsorted(arc, t, side='right')) - 1, len(line) - 2)
                u = (t - arc[j]) / max(arc[j + 1] - arc[j], 1e-9)
                return (line[j] + (line[j + 1] - line[j]) * u) * POINT
            reach = max(total, LONG)
            m = max(1, int(math.ceil((reach - LONG) / (LONG - LAP))) + 1)
            step = (reach - LONG) / (m - 1) if m > 1 else 0.0
            t0 = (total - reach) / 2.0
            run = []
            side = 0.0
            for q in range(m):
                a, b = at(t0 + q * step), at(t0 + q * step + LONG)
                mid = (a + b) / 2.0
                L = math.hypot(*(b - a)) or 1.0
                lx, ly = -(b - a)[1] / L, (b - a)[0] / L
                for f in foot:
                    if abs(f[1] * POINT - mid[0]) <= LONG * 0.6 and abs(f[0] * POINT - mid[1]) <= LONG * 0.6:
                        side += f[2] * lx + f[3] * ly
            for q in range(m):
                a, b = at(t0 + q * step), at(t0 + q * step + LONG)
                mid = (a + b) / 2.0
                ax, ay = b - a
                L = math.hypot(ax, ay) or 1.0
                ux, uy = ax / L, ay / L
                nx, ny = -uy, ux                                # (one way across; turned below to face the hill)
                near = [f for f in foot if abs(f[1] * POINT - mid[0]) <= LONG * 0.6 and abs(f[0] * POINT - mid[1]) <= LONG * 0.6]
                near = near or foot
                if side < 0:                                # (the whole run keeps the hill on one side: a length
                    nx, ny = -nx, -ny                       #  voting alone turned backwards at pits and bends)
                cut = max(f[4] for f in near)
                z = min(float(Hf[min(max(int(round((mid[1] + (s - 0.5) * L * uy - ny * POINT) / POINT)), 0), Hf.shape[0] - 1),
                                 min(max(int(round((mid[0] + (s - 0.5) * L * ux - nx * POINT) / POINT)), 0), Hf.shape[1] - 1)])
                        for s in (0.0, 0.25, 0.5, 0.75, 1.0))
                z = max(z, min(float(Hf[f[0], f[1]]) for f in near))      # (never under the cut's own foot)
                run.append({'site': i, 'x': float(mid[0] + i0 * POINT + nx * (half - FRONT)),
                            'y': float(mid[1] + j0 * POINT + ny * (half - FRONT)), 'z': z,
                            'rz': math.atan2(nx, ny), 'cut': float(cut), 'run': runs[0]})
            hs = [next((x for x in HEIGHTS if x >= s['cut'] + OVER), HEIGHTS[-1]) for s in run]
            for q in range(1, len(hs) - 1):
                hs[q] = max(hs[q], min(hs[q - 1], hs[q + 1]))
            for s, h in zip(run, hs):
                s['h'] = h
            corner = []
            for a, b in zip(run, run[1:]):                  # (a bend sharper than `BEND` gets a length across its
                turn = (b['rz'] - a['rz'] + math.pi) % (2 * math.pi) - math.pi   # outside, halfway and turned halfway)
                if abs(math.degrees(turn)) > BEND:
                    corner.append(dict(a, x=(a['x'] + b['x']) / 2, y=(a['y'] + b['y']) / 2, z=min(a['z'], b['z']),
                                       rz=a['rz'] + turn / 2, h=max(a['h'], b['h']), cut=max(a['cut'], b['cut']), corner=True))
            out.extend(run + corner)
            runs[0] += 1
    return out


def plan_lengths(H, WAT, i0, j0):
    """The first plan (27 Nov 2026): a length per spot with its own turn. Kept to compare with; not used."""
    from scipy import ndimage
    wall, lab, n = find(H, WAT)
    Hf = np.where(np.isnan(H), -1e9, H)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        if int((lab[sl] == i).sum()) < SITE_MOST:
            continue                                # (a short step: a pad's edge, not a cut anyone walks along)
        foot = []                                   # (r, c, way into the hill, cut height)
        for r, c in zip(*np.nonzero(lab[sl] == i)):
            r, c = r + sl[0].start, c + sl[1].start
            vx = vy = 0.0
            top = 0.0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr or dc) and 0 <= r + dr < Hf.shape[0] and 0 <= c + dc < Hf.shape[1]:
                        d = Hf[r + dr, c + dc] - Hf[r, c]
                        if d > JUMP:
                            L = math.hypot(dr, dc)
                            vx += dc / L * d
                            vy += dr / L * d
                            top = max(top, d)
            if top > 0:
                foot.append((r, c, vx, vy, top))
        if not foot:
            continue
        P = np.array([[f[1], f[0]] for f in foot], float)
        axis = np.linalg.svd(P - P.mean(0))[2][0] if len(P) > 1 else np.array([1.0, 0.0])
        order = np.argsort((P - P.mean(0)) @ axis)
        took = []
        for k in order:
            r, c, _vx, _vy, _top = foot[k]
            if any(abs(r - a) < ALONG and abs(c - b) < ALONG for a, b in took):
                continue
            took.append((r, c))
            near = [f for f in foot if abs(f[0] - r) <= 2 and abs(f[1] - c) <= 2]
            vx, vy = sum(f[2] for f in near), sum(f[3] for f in near)
            L = math.hypot(vx, vy) or 1.0
            nx, ny = vx / L, vy / L
            cut = max(f[4] for f in near)
            h = next((x for x in HEIGHTS if x >= cut + OVER), HEIGHTS[-1])
            x = (c + i0) * POINT + nx * (wallset.KINDS['lava']['half'] - FRONT)
            y = (r + j0) * POINT + ny * (wallset.KINDS['lava']['half'] - FRONT)
            out.append({'site': i, 'x': x, 'y': y, 'z': float(Hf[r, c]), 'rz': math.atan2(nx, ny), 'h': h, 'cut': float(cut)})
    return out


def alone(spots, rep):
    """Lengths with no other within `ALONE`: a lone block by a road reads as a wall standing for nothing (the user's
    look, 27 Nov: one too tall for the cut behind it), so it goes."""
    out = []
    for s in spots:
        if any(t is not s and math.hypot(s['x'] - t['x'], s['y'] - t['y']) < ALONE for t in spots):
            out.append(s)
        else:
            rep['alone'] += 1
    return out


def corners(spots):
    """Where two neighbouring lengths (within `CORNER_NEAR`) turn by more than `CORNER_TURN` degrees, a slice of earth shows
    between them at the corner (the 27 Nov pictures, cut 304): a length more there, halfway between them and turned halfway,
    as high as the higher, at the lower's foot."""
    out = list(spots)
    seen = set()
    for a_i, a in enumerate(spots):
        for b_i, b in enumerate(spots):
            if b_i <= a_i or (a_i, b_i) in seen:
                continue
            d = math.hypot(a['x'] - b['x'], a['y'] - b['y'])
            if d > CORNER_NEAR or d < 1:
                continue
            turn = (b['rz'] - a['rz'] + math.pi) % (2 * math.pi) - math.pi
            if abs(math.degrees(turn)) < CORNER_TURN:
                continue
            seen.add((a_i, b_i))
            out.append({'site': a['site'], 'x': (a['x'] + b['x']) / 2, 'y': (a['y'] + b['y']) / 2, 'z': min(a['z'], b['z']),
                        'rz': a['rz'] + turn / 2, 'h': max(a['h'], b['h']), 'cut': max(a['cut'], b['cut']), 'corner': True})
    return out


def fill_shaft(gd, pr, world, H, i0, j0, Hs=None):
    """(ops, report): the shaft's land relaxed from the ground round it (land only raised)."""
    import landpolish
    x, y, half = SHAFT
    c0, r0 = int(round(x / POINT)) - i0, int(round(y / POINT)) - j0
    win = H[r0 - half:r0 + half + 1, c0 - half:c0 + half + 1].copy()
    # the shaft: points under the 20th lowest of the window's edge ring, joined to the middle
    from scipy import ndimage
    ring = np.concatenate([win[0], win[-1], win[:, 0], win[:, -1]])
    # the ground as the hill round it would lie (relaxed in from the window's edge), and the shaft every point well under it
    # joined to its floor (both its levels: the pad and the pit in it)
    inner = np.zeros(win.shape, bool)
    inner[1:-1, 1:-1] = True
    R = win.copy()
    R[inner] = ring.mean()
    for _ in range(600):
        avg = (np.roll(R, 1, 0) + np.roll(R, -1, 0) + np.roll(R, 1, 1) + np.roll(R, -1, 1)) / 4.0
        R = np.where(inner, avg, win)
    low = inner & (win < R - 64)
    lab, n = ndimage.label(low)
    deep = [float((R - win)[lab == q].sum()) for q in range(1, n + 1)]           # (the shaft: the deepest hollow there)
    m = (lab == 1 + int(np.argmax(deep))) if n else np.zeros_like(low)
    m = ndimage.binary_dilation(m, iterations=1) & inner          # (and its rim's first points, so no lip is left)
    Z = win.copy()
    for _ in range(600):
        avg = (np.roll(Z, 1, 0) + np.roll(Z, -1, 0) + np.roll(Z, 1, 1) + np.roll(Z, -1, 1)) / 4.0
        Z = np.where(m, avg, win)
    Z = np.maximum(Z, win)
    Hs = Hs or landpolish.Heights(gd, pr, world)
    n = 0
    for (r, c) in zip(*np.nonzero(m)):
        Hs.get(int(c0 - half + c + i0), int(r0 - half + r + j0))
        Hs.set(int(c0 - half + c + i0), int(r0 - half + r + j0), float(round(Z[r, c] / 8.0) * 8.0))
        n += 1
    return Hs, {'points': n, 'raised_most': float((Z - win)[m].max()) if n else 0.0}


def clear_old(gd, pr, rep):
    """Remove ops for every length the mod already stands (any FOLabRetainLava base), so a new plan replaces the old."""
    import recordio
    bases = {k for k, r in pr.records.items() if k.startswith('+') and
             str(recordio.field(r, 'EDID') or '').startswith('FOLabRetainLava')}
    out = []
    for ck, c in pr.cells.items():
        for rk, r in (c.get('refs') or {}).items():
            if r.get('base') in bases and not r.get('removed'):
                out.append({'op': 'remove', 'cell': ck, 'ref': rk})
    rep['old_removed'] = len(out)
    return out


def ops(gd, pr, world, progress=None, shaft_too=True):
    """(ops, report): the pieces' files and records, a length at each planned spot, the shaft filled."""
    import collections
    import landpolish
    import recordio
    H, WAT, _S, i0, j0 = landpolish.shore_grid(gd, pr, world, progress)
    spots = plan(H, WAT, i0, j0)
    # doors (the mod's and the plugin's) to keep clear of
    grid = gd.grid(world)
    doors = []
    kinds = {}

    def kind(b):
        if b not in kinds:
            try:
                kinds[b] = pr.records[b]['type'] if b.startswith('+') else gd.forms[gd.from_key(b)][1].tag
            except Exception:
                kinds[b] = ''
        return kinds[b]
    import roadbed
    roads = set(roadbed._flat_bases(gd, pr))
    holds, sizes = [], {}

    def big(b, sc):
        if b not in sizes:
            try:
                if b.startswith('+'):
                    import osmdress
                    rec = pr.records.get(b)
                    e, box = recordio.field(rec, 'EDID') if rec else '', osmdress._own_box(rec)
                else:
                    import townbuild
                    e, box = gd.edid(gd.from_key(b)) or '', townbuild.obnd(gd, b)
            except Exception:
                e, box = '', None
            sizes[b] = None if not box or landpolish._soft(e) else max(box[3] - box[0], box[4] - box[1])
        return sizes[b] is not None and sizes[b] * float(sc or 1.0) >= landpolish.HOLD_SIZE
    old = {k for k, r in pr.records.items() if k.startswith('+') and
           str(recordio.field(r, 'EDID') or '').startswith('FOLabRetainLava')}
    cells_near = {(int(s['x'] // 4096) + dx, int(s['y'] // 4096) + dy) for s in spots for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    for xy in cells_near:
        c = grid.get(xy)
        if c is None:
            continue
        for p, sc, b in landpolish._refs_of(gd, pr, c):
            if b in old:
                continue                            # (the lengths being replaced hold nothing up)
            if kind(b) == 'DOOR':
                doors.append((p[0], p[1]))
            elif b in roads or big(b, sc):
                holds.append((p[0], p[1]))
    out, keys, rep = [], {}, collections.Counter()
    per_cell = collections.Counter()
    placed = []
    kept = []
    for s in spots:
        if abs(s['x'] - SHAFT[0]) <= SHAFT[2] * POINT and abs(s['y'] - SHAFT[1]) <= SHAFT[2] * POINT:
            rep['in_shaft'] += 1                    # (the shaft is filled instead)
            continue
        if not any(math.hypot(s['x'] - a, s['y'] - b) < HOLD_NEAR for a, b in holds):
            rep['wild'] += 1                        # (nothing made the flat there: a natural cliff, left)
            continue
        if any(math.hypot(s['x'] - a, s['y'] - b) < DOOR_CLEAR for a, b in doors):
            rep['by_doors'] += 1
            continue
        kept.append(s)
    kept = alone(kept, rep)
    rep['corner_lengths'] = sum(1 for s in kept if s.get('corner'))
    out += clear_old(gd, pr, rep)
    for s in kept:
        piece = 'retain_%d' % s['h']
        if piece not in keys:
            put_ops, info = modelsets.put(pr, piece)
            out += put_ops
            keys[piece] = info['key'] or '$model_' + piece
        cx, cy = int(s['x'] // 4096), int(s['y'] // 4096)
        cell = grid.get((cx, cy))
        if cell is None:
            continue
        out.append({'op': 'add', 'cell': gd.key(cell), 'base': keys[piece],
                    'p': [round(s['x'], 1), round(s['y'], 1), round(s['z'], 1), 0.0, 0.0, round(s['rz'], 4)], 's': 1.0})
        per_cell[(cx, cy)] += 1
        rep[piece] += 1
        placed.append(s)
    if shaft_too:
        Hs, shaft = fill_shaft(gd, pr, world, H, i0, j0)
        lops, lrep = Hs.ops()
        out += lops
    else:
        shaft, lrep = {}, {'cells': [], 'moved': 0}
    return out, {'lengths': len(placed), 'old_removed': rep['old_removed'],
                 'by_piece': {k: v for k, v in rep.items() if k.startswith('retain')},
                 'kept_off_doors': rep['by_doors'], 'left_wild': rep['wild'], 'alone_dropped': rep['alone'],
                 'corner_lengths': rep['corner_lengths'], 'sites': len({s['site'] for s in placed}),
                 'most_in_a_cell': max(per_cell.values()) if per_cell else 0, 'cells': sorted(per_cell),
                 'shaft': dict(shaft, cells=lrep['cells'], moved=lrep['moved']), 'spots': placed}
