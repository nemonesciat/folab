"""Small things put back where they belong: none sunk into the ground, none hanging off a roof.

The user, 26 Nov 2026: "Make sure items aren't clipped into the ground. That sandbags and other items aren't hanging off the
roofs."

`survey(gd, pr, world)` looks at every small thing the mod placed (settleup's loose kinds: crates, sandbags, chairs, boxes,
barrels, bedding, clutter; never a building, a road piece, a door, a light, a plant, a rock or rubble, a pier, a stilt,
a tower, a walkway, or anything turned off level) under nine spots of its footprint:

  - buried: its whole underside is under the land by more than `BURY_SHARE` of its height (and at least `BURY_LEAST`): it
    goes up until its lowest corner meets the land. One `HIDDEN` or more under is meant to be hidden (a buried merchant's
    chest, a stash) and is left.
  - on something (its underside `ABOVE` or more over the land: a roof, a deck, a car): what holds each spot is the highest
    solid surface (settleup's collision of everything round it) not over its underside by more than `GAP`.
      floating: no spot is held within `GAP`: let down onto what is under it (if that is within `FALL_MOST`; else out, for a
      roof camp's things: their roof is gone);
      hanging: its middle is held but `HANG_SPOTS` or more of its spots hold nothing within `EDGE` under it (an edge, a
      parapet's drop): moved in, away from the open side, `STEP` at a time up to `IN_MOST`, until every spot is held at its
      middle's level; if nowhere is, it comes off the roof (taken out).

Returns (ops, report). Every op is a move of a small thing or its removal; nothing big moves."""
import math
import re

import recordio
import roadgen
import settleup

BURY_SHARE = 0.25
BURY_LEAST = 6.0
HIDDEN = 300.0
ABOVE = 96.0
GAP = 12.0
FALL_MOST = 400.0
EDGE = 48.0
HANG_SPOTS = 2
STEP = 16.0
IN_MOST = 384.0
SPOTS = (0.08, 0.5, 0.92)
BIGGEST = 512.0         # a thing bigger than this across isn't a small thing
NOT_SMALL = re.compile(r'(dock|pier|stilt|boardwalk|jetty|ramp|walkway|scaffold|tower|bridge|lookout|shack|shanty|hut\b|'
                       r'house|hall|shed|shelter|building|ship|boat|canoe|wreck|hull|fort|gate|arch|stair|step|deck|platform|'
                       r'rock|boulder|lava|stone|cliff|heap|rubble|pile|plant|tree|palm|bush|fern|grass|shrub|vine|marker|'
                       r'footing|mesquite|cactus|banyan|joshua|yucca|agave|barge|buoy|raft|corpse|gore|car\d|car0|hulk|truck|bus\b|van\b|'
                       r'vehicle|wreck|leaves|fungus|banana|aloe|gourd|maize|tobacco|crop|pickable|^scol|firepit|fire pit|campfire|mast|banner|flag)', re.I)
GAME_LOW = 16.0         # a game thing is sunk when it stands this much lower than 9 in 10 of the game's own placements of it
GAME_LEAST = 5          # (with at least this many of them in the Mojave; else judged by its model's lowest point)


def _spots(p, s, box):
    c, sn = math.cos(p[5]), math.sin(p[5])
    out = []
    for fy in SPOTS:
        for fx in SPOTS:
            lx, ly = (box[0] + (box[3] - box[0]) * fx) * s, (box[1] + (box[4] - box[1]) * fy) * s
            out.append((p[0] + lx * c + ly * sn, p[1] - lx * sn + ly * c))
    return out


def game_depths(gd, bases):
    """{base key: (tenth, middle)} of how far the game stands its own placements of each base over the land at its middle,
    across the Mojave."""
    w = next((w for w in gd.worlds() if gd.edid(w) == 'WastelandNV'), None)
    if w is None:
        return {}
    G = roadgen.Ground(gd, None, w)
    got = {}
    for cell in gd.grid(w).values():
        try:
            refs = gd.refs(cell)
        except Exception:
            continue
        for r in refs:
            b = r.get('base')
            if b is None or not r.get('pos'):
                continue
            k = gd.key(b)
            if k in bases:
                rot = r.get('rot') or (0, 0, 0)
                if abs(rot[0]) > 0.05 or abs(rot[1]) > 0.05:
                    continue
                g = G.at(r['pos'][0], r['pos'][1])
                if g is not None:
                    got.setdefault(k, []).append(r['pos'][2] - g)
    out = {}
    for k, v in got.items():
        if len(v) >= GAME_LEAST:
            v.sort()
            out[k] = (v[len(v) // 10], v[len(v) // 2])
    return out


SUNK_MOST = 0.5         # a thing with more than half its model under the land is clipped into it...
SUNK_MORE = 0.15        # ...or, for a game thing, this much more than the game's own sit 9 in 10 of theirs
SUNK_WANT = 0.05        # and comes up until no more than this (or the game's usual) is under
SAMPLE = 96             # model points looked at


def _verts(gd, pr, key, cache):
    """Up to SAMPLE points of a base's drawn model (in its own frame), or None."""
    k = ('v', key)
    if k not in cache:
        import nif
        pts = None
        try:
            if key.startswith('+'):
                rec = pr.records.get(key)
                model = recordio.field(rec, 'MODL') if rec else None
            else:
                f = gd.fields(gd.from_key(key)).get('MODL')
                model = f.rstrip(bytes(1)).decode('latin-1') if f else None
            data = gd.read_file('meshes' + chr(92) + model.replace('/', chr(92)).lstrip(chr(92))) if model else None
            allp = []
            for sh in (nif.mesh_from_nif(data) if data else ()):
                P = sh['p']
                allp += [(P[i], P[i + 1], P[i + 2]) for i in range(0, len(P) - 2, 3)]
            if allp:
                step = max(1, len(allp) // SAMPLE)
                pts = allp[::step]
        except Exception:
            pts = None
        cache[k] = pts
    return cache[k]


def _sunk(G, p, s, vs, up):
    """The share of a model's points under the land, raised by up."""
    c, sn = math.cos(p[5]), math.sin(p[5])
    n = under = 0
    for x, y, z in vs:
        wx, wy = p[0] + (x * c + y * sn) * s, p[1] + (-x * sn + y * c) * s
        g = G.at(wx, wy)
        if g is None:
            continue
        n += 1
        under += p[2] + up + z * s < g - 2.0
    return under / n if n else 0.0


HOVER = 12.0            # a thing lifted out of the ground stops before any of its underside is this far over the land


def _hover_room(G, p, s, vs):
    """How far a thing may go up before a point of its underside (its lowest sixth) is HOVER over the land."""
    zmin = min(z for _x, _y, z in vs)
    zmax = max(z for _x, _y, z in vs)
    low = zmin + (zmax - zmin) / 6.0
    c, sn = math.cos(p[5]), math.sin(p[5])
    gaps = []
    for x, y, z in vs:
        if z > low:
            continue
        g = G.at(p[0] + (x * c + y * sn) * s, p[1] + (-x * sn + y * c) * s)
        if g is not None:
            gaps.append(p[2] + z * s - g)
    return HOVER - max(gaps) if gaps else 0.0


def game_sunk(gd, pr, bases, cache):
    """{base key: (middle, ninth tenth)} of the share of each base's model the game itself puts under the land, over its
    own placements in the Mojave (at most 40 of each)."""
    w = next((w for w in gd.worlds() if gd.edid(w) == 'WastelandNV'), None)
    if w is None or not bases:
        return {}
    G = roadgen.Ground(gd, None, w)
    got = {}
    for cell in gd.grid(w).values():
        try:
            refs = gd.refs(cell)
        except Exception:
            continue
        for r in refs:
            b = r.get('base')
            if b is None or not r.get('pos'):
                continue
            k = gd.key(b)
            if k not in bases or len(got.get(k, ())) >= 40:
                continue
            rot = r.get('rot') or (0, 0, 0)
            vs = _verts(gd, pr, k, cache)
            if abs(rot[0]) > 0.05 or abs(rot[1]) > 0.05 or not vs:
                continue
            got.setdefault(k, []).append(_sunk(G, list(r['pos']) + list(rot), float(r.get('scale') or 1.0), vs, 0.0))
    out = {}
    for k, v in got.items():
        if len(v) >= GAME_LEAST:
            v.sort()
            out[k] = (v[len(v) // 2], v[9 * len(v) // 10])
    return out


def _mesh_box(gd, pr, key, cache):
    """(x0, y0, z0, x1, y1, z1) of a base's drawn model (its lowest point is where it meets the ground), or None."""
    if key in cache:
        return cache[key]
    import nif
    box = None
    try:
        if key.startswith('+'):
            rec = pr.records.get(key)
            model = recordio.field(rec, 'MODL') if rec else None
        else:
            f = gd.fields(gd.from_key(key)).get('MODL')
            model = f.rstrip(b'\0').decode('latin-1') if f else None
        if model:
            data = gd.read_file('meshes' + chr(92) + model.replace('/', chr(92)).lstrip(chr(92)))
            xs, ys, zs = [], [], []
            for sh in nif.mesh_from_nif(data) if data else ():
                P = sh['p']
                xs += P[0::3]
                ys += P[1::3]
                zs += P[2::3]
            if zs:
                box = [min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)]
    except Exception:
        box = None
    cache[key] = box
    return box


def survey(gd, pr, world, cat=None, progress=None, fix=True):
    grid = gd.grid(world)
    by_xy = {xy: gd.key(c) for xy, c in grid.items()}
    G = roadgen.Ground(gd, pr, world)
    cat_keys = {b['key'] for b in (cat or [])}
    import roadbed
    not_small = set(roadbed._flat_bases(gd, pr)) | set(roadbed._slab_bases(gd)) | cat_keys
    kinds, todo = {}, []
    for xy, cell in grid.items():
        ck = gd.key(cell)
        for rk, r in pr.cells.get(ck, {}).get('refs', {}).items():
            p, b = r.get('p'), r.get('base')
            if not rk.startswith('+') or r.get('removed') or not p or not b or abs(p[3]) > 0.05 or abs(p[4]) > 0.05:
                continue
            if b not in kinds:
                e = settleup._edid(gd, pr, b) or ''
                kinds[b] = (b not in not_small and settleup._type(gd, pr, b) in settleup.LOOSE_TYPES
                            and not settleup.NOT_LOOSE.search(e) and not NOT_SMALL.search(e), e)
            if kinds[b][0]:
                todo.append((xy, ck, rk, r))
    solids = settleup._Solids(gd, pr, {rk for _xy, _ck, rk, _r in todo})
    meshes = {}
    sunk_game = game_sunk(gd, pr, {r['base'] for _xy, _ck, _rk, r in todo if not r['base'].startswith('+')}, meshes)
    rep = {'looked_at': len(todo), 'buried': 0, 'lifted_out_of_ground': 0, 'hidden_left': 0, 'on_something': 0, 'floating': 0,
           'let_down': 0, 'hanging': 0, 'moved_in': 0, 'taken_out': 0, 'most_buried': 0.0, 'most_in': 0.0, 'by_kind': {}}
    ops, rows = [], []
    todo.sort(key=lambda t: t[0])
    for n, (xy, ck, rk, r) in enumerate(todo):
        if progress and n % 500 == 0:
            progress('Looking at small things', n, len(todo))
        p, s = list(r['p']), float(r.get('s') or 1.0)
        box = settleup._bounds(gd, pr, r['base'], solids)
        if not box or max(box[3] - box[0], box[4] - box[1]) * s > BIGGEST:
            continue
        under, height = p[2] + box[2] * s, max(1.0, (box[5] - box[2]) * s)
        pts = _spots(p, s, box)
        ground = [G.at(x, y) for x, y in pts]
        if None in ground:
            continue
        edid = kinds[r['base']][1]
        vs = _verts(gd, pr, r['base'], meshes)
        if not vs:
            continue
        frac = _sunk(G, p, s, vs, 0.0)
        game = sunk_game.get(r['base'])
        allowed = max(SUNK_MOST, game[1] + SUNK_MORE) if game else SUNK_MOST
        if frac > allowed:
            rep['buried'] += 1
            want = min(allowed, game[0]) if game else SUNK_WANT
            lo, hi = 0.0, HIDDEN
            if _sunk(G, p, s, vs, hi) > want:
                rep['hidden_left'] += 1             # (deeper than anything lifts it out of: meant to be hidden)
                continue
            for _ in range(12):
                mid = (lo + hi) / 2
                if _sunk(G, p, s, vs, mid) > want:
                    lo = mid
                else:
                    hi = mid
            hi = min(hi, _hover_room(G, p, s, vs))
            if hi < BURY_LEAST:
                rep['on_a_slope_left'] = rep.get('on_a_slope_left', 0) + 1   # (up any more and its low side hangs)
                continue
            p[2] += hi
            ops.append({'op': 'move', 'cell': ck, 'ref': rk, 'p': [round(v, 2) for v in p]})
            rep['lifted_out_of_ground'] += 1
            rep['most_buried'] = max(rep['most_buried'], round(hi, 1))
            rows.append(('buried', ck, rk, edid, round(hi, 1), round(frac, 2), 'game' if game else 'model'))
            _kind(rep, edid)
            continue
        if under - max(ground) < ABOVE:
            continue
        rep['on_something'] += 1
        solids.load_round([by_xy[(xy[0] + dx, xy[1] + dy)] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (xy[0] + dx, xy[1] + dy) in by_xy])
        held = [_held(solids, G, x, y, under) for x, y in pts]
        if all(h is None or h < under - GAP for h in held):
            w_ = G.water(p[0], p[1])
            if w_ is not None and min(ground) < w_ and under > w_ - 32:
                continue                    # (over water: it floats, as boats and wrack do)
            rep['floating'] += 1
            best = max((h for h in held if h is not None), default=None)
            fall = under - best if best is not None else None
            if fall is not None and fall <= FALL_MOST:
                p[2] -= fall
                ops.append({'op': 'move', 'cell': ck, 'ref': rk, 'p': [round(v, 2) for v in p]})
                rep['let_down'] += 1
                rows.append(('floating', ck, rk, edid, round(fall, 1)))
            else:
                ops.append({'op': 'remove', 'cell': ck, 'ref': rk})
                rep['taken_out'] += 1
                rows.append(('floating, nothing under', ck, rk, edid, fall and round(fall, 1)))
            _kind(rep, edid)
            continue
        mid = held[4]
        if mid is None or mid < under - GAP:
            continue
        open_ = [k for k, h in enumerate(held) if h is None or h < mid - EDGE]
        if len(open_) < HANG_SPOTS:
            continue
        rep['hanging'] += 1
        _kind(rep, edid)
        # in, away from the open side: the way from the open spots' middle to the thing's middle
        ox = sum(pts[k][0] for k in open_) / len(open_) - p[0]
        oy = sum(pts[k][1] for k in open_) / len(open_) - p[1]
        L = math.hypot(ox, oy)
        if L < 1e-6:
            ox, oy, L = 1.0, 0.0, 1.0
        ux, uy = -ox / L, -oy / L
        done = False
        d = STEP
        while d <= IN_MOST:
            q = [p[0] + ux * d, p[1] + uy * d] + p[2:]
            hs = [_held(solids, G, x, y, under) for x, y in _spots(q, s, box)]
            if all(h is not None and abs(h - mid) <= GAP for h in hs):
                q[2] = p[2] + (mid - under)
                ops.append({'op': 'move', 'cell': ck, 'ref': rk, 'p': [round(v, 2) for v in q]})
                rep['moved_in'] += 1
                rep['most_in'] = max(rep['most_in'], d)
                rows.append(('hanging, moved in', ck, rk, edid, d))
                done = True
                break
            d += STEP
        if not done:
            ops.append({'op': 'remove', 'cell': ck, 'ref': rk})
            rep['taken_out'] += 1
            rows.append(('hanging, nowhere to go', ck, rk, edid, None))
    rep['collision_read'] = solids.report
    return (ops if fix else []), rep, rows


def _kind(rep, edid):
    rep['by_kind'][edid] = rep['by_kind'].get(edid, 0) + 1


def _held(solids, G, x, y, under):
    """The highest surface under a spot that isn't over `under` by more than GAP (the land counts), or None."""
    best = None
    g = G.at(x, y)
    if g is not None and g <= under + GAP:
        best = g
    for z, _ref in solids.tops(x, y):
        if z <= under + GAP and (best is None or z > best):
            best = z
    return best
