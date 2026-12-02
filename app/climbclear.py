"""Climbable structures that stand in each other (the user, 22 Nov 2026: "you placed two scaffolds through/on top of each
other? please dont do this"). A raider camp's lookout tower had been stood by its gate with no look at the camp's two
shanty stacks, so seven of Waikiki's camps had a lookout through a stack.

`Feet` is every climbable thing's footprint in a world (ramp towers, lookouts, shanties, guard, bamboo and lifeguard towers:
`CLIMB`, by editor ID; plank walkways are left out, as they are meant to rest on what they join), each a turned rectangle
from its bounds; `clash` says how deep a new footprint would stand in one already there. rooftops.plan asks it before it
stands anything climbable. `overlaps` lists the pairs a world has now; `ops` moves the free-standing one of each pair (a
lookout: it needs no wall) with everything standing on it to the nearest clear, level spot (`SEARCH`), or takes it out
with what stands on it when there is none. `part` does the same but tries spots until a fresh navmesh climbs the moved one
to its top, then applies and navmeshes the cells it touched (one Undo)."""
import math
import re

import landmarks
import townbuild

CLIMB = re.compile(r'^(FOLabCityRamp|FOLabCityLookout|FOLabCityShanty|FOLabGuardTower|FOLabBambooGuardTower|FOLabBamboo\w*Lookout|'
                   r'FOLabWaikikiLifeguardTower|NVGuardTower01$)', re.I)
FREE = re.compile(r'^(FOLabCityLookout|FOLabBamboo\w*Lookout)', re.I)     # (stands on its own legs: may be moved)
DEEP = 8.0              # footprints overlapping less than this are only touching
GAP = 48.0              # what a moved one keeps from every other structure
ROOM = 160.0            # and the ground this far round it clear of anything tall: a body's width and more, so one walks
                        # onto its first ramp (a rubble heap just past a ramp's end kept the navmesh off one, 22 Nov)
SEARCH = (400.0, 600.0, 800.0, 1000.0, 1250.0, 1500.0, 1750.0, 2000.0)     # how far a moved one may go
LEVEL = 110.0           # its ground no rougher than this under its footprint (rooftops.GROUND_STEP)
TALL = 80.0             # anything taller than this in the way of a moved one's footprint stops it
ON = 100.0              # a thing this far over a structure's foot and inside its footprint stands on it,
UP = 0.4                # and this far up its height (a chain hung from a pole beside a lookout is no rider)
SOFT = re.compile(r'fern|shrub|bush|grass|taro|heliconia|tired|tigreen|aloe|fungus|pickable|weed|flower|tobacco|nettle|'
                  r'sago|agave|yucca|ivy|vine|leaves|litter|rubble|debris|trash|paper|can0|bottle', re.I)
NOT_THERE = re.compile(r'marker', re.I)     # (draws nothing in game: in nobody's way)


def box_of(gd, pr, key):
    """A base's bounds (x0, y0, z0, x1, y1, z1): the game's OBND, or the mod's own record's."""
    if key.startswith('+'):
        rec = pr.records.get(key) or {}
        sub = next((q for q in rec.get('subs', ()) if q.get('tag') == 'OBND' and q.get('kind') == 'struct'), None)
        if sub:
            v = [f['value'] for f in sub['fields']]
            return v if len(v) >= 6 and (v[3] > v[0] or v[4] > v[1]) else None
        return None
    return townbuild.obnd(gd, key)


def corners(p, s, b, pad=0.0):
    """The footprint's four corners where it stands (turned about z as the game turns a ref)."""
    out = []
    for x, y in ((b[0] - pad, b[1] - pad), (b[3] + pad, b[1] - pad), (b[3] + pad, b[4] + pad), (b[0] - pad, b[4] + pad)):
        tx, ty = landmarks._turn(x * s, y * s, p[5] if len(p) > 5 else 0.0)
        out.append((p[0] + tx, p[1] + ty))
    return out


def depth(pa, pb):
    """How far two convex outlines overlap (0 when apart), by separating axes."""
    best = 1e18
    for poly in (pa, pb):
        n = len(poly)
        for i in range(n):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % n]
            nx, ny = y1 - y0, x0 - x1
            ln = math.hypot(nx, ny)
            if ln < 1e-9:
                continue
            nx, ny = nx / ln, ny / ln
            da = [x * nx + y * ny for x, y in pa]
            db = [x * nx + y * ny for x, y in pb]
            d = min(max(da), max(db)) - max(min(da), min(db))
            if d <= 0:
                return 0.0
            best = min(best, d)
    return best


def inside(poly, x, y):
    sign = 0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        c = (x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)
        if c:
            if sign and (c > 0) != (sign > 0):
                return False
            sign = c
    return True


class Feet:
    """Every climbable structure's footprint in a world, and those added as a builder goes."""

    def __init__(self, gd, pr, world, edid_of=None):
        self.gd, self.pr = gd, pr
        self.items = []                 # (poly, z0, z1, what): what = (cell, ref, editor ID) or None for one added here
        self.grid = {}
        self._edid = edid_of or (lambda key: _edid(gd, pr, key))
        for c in gd.grid(world).values():
            ck = gd.key(c)
            for rk, r in (pr.cells.get(ck) or {}).get('refs', {}).items():
                b, p = r.get('base'), r.get('p')
                if not b or not p or r.get('removed'):
                    continue
                e = self._edid(b) or ''
                if not CLIMB.match(e):
                    continue
                bx = box_of(gd, pr, b)
                if bx:
                    self.add(p, float(r.get('s') or 1.0), bx, (ck, rk, e))

    def add(self, p, s, b, what=None):
        poly = corners(p, s, b)
        item = (poly, p[2] + b[2] * s, p[2] + b[5] * s, what)
        self.items.append(item)
        for k in self._squares(poly):
            self.grid.setdefault(k, []).append(item)
        return item

    @staticmethod
    def _squares(poly):
        xs, ys = [q[0] for q in poly], [q[1] for q in poly]
        return [(gx, gy) for gx in range(int(min(xs) // 2048), int(max(xs) // 2048) + 1)
                for gy in range(int(min(ys) // 2048), int(max(ys) // 2048) + 1)]

    def near(self, poly):
        seen = set()
        for k in self._squares(poly):
            for item in self.grid.get(k, ()):
                if id(item) not in seen:
                    seen.add(id(item))
                    yield item

    def clash(self, p, s, b, pad=0.0, skip=()):
        """How deep a footprint (b at p, size s, grown by pad) stands in a structure already here, 0 if clear."""
        poly = corners(p, s, b, pad)
        z0, z1 = p[2] + b[2] * s, p[2] + b[5] * s
        worst = 0.0
        for item in self.near(poly):
            if item[3] is not None and item[3][1] in skip:
                continue
            if min(z1, item[2]) - max(z0, item[1]) <= 0:
                continue                                # (one wholly over the other)
            worst = max(worst, depth(poly, item[0]))
        return worst


def _edid(gd, pr, key):
    import settleup
    return settleup._edid(gd, pr, key)


def overlaps(gd, pr, world, F=None):
    """[(how deep, a, b)] for every pair of climbable structures standing in each other; a and b are (cell, ref, editor ID)."""
    F = F or Feet(gd, pr, world)
    out, done = [], set()
    for a in F.items:
        for b in F.near(a[0]):
            if b is a or (id(b), id(a)) in done:
                continue
            done.add((id(a), id(b)))
            if min(a[2], b[2]) - max(a[1], b[1]) <= 0:
                continue
            d = depth(a[0], b[0])
            if d > DEEP:
                out.append((d, a[3], b[3]))
    out.sort(key=lambda q: -q[0])
    return out


class _Job:
    """One pair to part: the one to move (cell, ref, editor ID), its ref, what stands on it, and the spots it may go to,
    nearest first (each (place, what to clear there))."""

    def __init__(self, mover, kept, r, riders):
        self.mover, self.kept, self.r, self.riders = mover, kept, r, riders
        self.spots = []


def _jobs(gd, pr, world, most=24):
    """The pairs to part now, each with up to `most` spots for its free-standing one."""
    import roadgen
    F = Feet(gd, pr, world)
    G = roadgen.Ground(gd, pr, world)
    pairs = overlaps(gd, pr, world, F)
    refs_by_sq = {}
    for c in gd.grid(world).values():
        ck = gd.key(c)
        for rk, r in (pr.cells.get(ck) or {}).get('refs', {}).items():
            p = r.get('p')
            if p and not r.get('removed') and r.get('base'):
                refs_by_sq.setdefault((int(p[0] // 2048), int(p[1] // 2048)), []).append((ck, rk, r))

    def around(poly):
        xs, ys = [q[0] for q in poly], [q[1] for q in poly]
        for gx in range(int(min(xs) // 2048), int(max(xs) // 2048) + 1):
            for gy in range(int(min(ys) // 2048), int(max(ys) // 2048) + 1):
                yield from refs_by_sq.get((gx, gy), ())

    jobs, gone = [], set()
    for _d, a, b in pairs:
        if a[1] in gone or b[1] in gone:
            continue
        if FREE.match(b[2]) and not FREE.match(a[2]):
            mover, kept = b, a
        elif FREE.match(a[2]) and not FREE.match(b[2]):
            mover, kept = a, b
        else:
            mover, kept = (a, b) if a[1] > b[1] else (b, a)
        ck, rk, e = mover
        r = pr.cells[ck]['refs'][rk]
        p, s, bx = r['p'], float(r.get('s') or 1.0), box_of(gd, pr, r['base'])
        poly = corners(p, s, bx)
        riders = [(c2, k2, r2) for c2, k2, r2 in around(poly)
                  if k2 != rk and r2['p'][2] > p[2] + max(ON, UP * (bx[5] - bx[2]) * s) and inside(poly, r2['p'][0], r2['p'][1])
                  and not CLIMB.match(_edid(gd, pr, r2['base']) or '')]
        job = _Job(mover, kept, r, riders)
        mine = {rk} | {k2 for _c, k2, _r in riders}
        gone |= mine
        jobs.append(job)
        if not FREE.match(e):
            continue
        for dist in SEARCH:
            for k in range(16):
                ang = k * math.tau / 16
                nx, ny = p[0] + math.cos(ang) * dist, p[1] + math.sin(ang) * dist
                for turn in (p[5], p[5] + math.pi / 2, p[5] + math.pi, p[5] + 3 * math.pi / 2):
                    q = [nx, ny, p[2], 0.0, 0.0, turn % math.tau]
                    cs = corners(q, s, bx)
                    pts = cs + [(nx, ny)] + [((cs[i][0] + cs[(i + 1) % 4][0]) / 2, (cs[i][1] + cs[(i + 1) % 4][1]) / 2) for i in range(4)]
                    hs = [G.at(x, y) for x, y in pts]
                    if None in hs or min(hs) < 8 or max(hs) - min(hs) > LEVEL:
                        continue
                    q[2] = min(hs)
                    if F.clash(q, s, bx, pad=GAP, skip=mine) > 0:
                        continue
                    big = corners(q, s, bx, ROOM)
                    under = [(c2, k2, r2) for c2, k2, r2 in around(big) if k2 not in mine and inside(big, r2['p'][0], r2['p'][1])]
                    if any(_tall(gd, pr, r2) and not _soft(gd, pr, r2) for _c, _k, r2 in under):
                        continue
                    job.spots.append((q, [(c2, k2) for c2, k2, r2 in under if _soft(gd, pr, r2)]))
                    break                               # (one turn a spot)
                if len(job.spots) >= most:
                    break
            if len(job.spots) >= most:
                break
    return jobs


def _job_ops(gd, world, job, spot, report):
    """The ops that move job's one (and what stands on it) to spot, or take them out (spot None)."""
    grid = gd.grid(world)
    ck, rk, e = job.mover
    r = job.r
    p = r['p']
    report['cells'].add(ck)
    out = []
    if spot is None:
        out.append({'op': 'remove', 'cell': ck, 'ref': rk})
        for c2, k2, _r2 in job.riders:
            out.append({'op': 'remove', 'cell': c2, 'ref': k2})
        report['removed'] += 1
        report['list'].append({'removed': e, 'at': [round(v) for v in p[:3]], 'was_in': job.kept[2], 'riders': len(job.riders)})
        return out
    got, clearing = spot
    nck = gd.key(grid[(int(got[0] // 4096), int(got[1] // 4096))])
    dz, dt = got[2] - p[2], got[5] - p[5]
    out += _move(ck, rk, r, nck, got)
    for c2, k2, r2 in job.riders:
        lx, ly = landmarks._turn(r2['p'][0] - p[0], r2['p'][1] - p[1], -p[5])
        tx, ty = landmarks._turn(lx, ly, got[5])
        q2 = [got[0] + tx, got[1] + ty, r2['p'][2] + dz] + list(r2['p'][3:5]) + [((r2['p'][5] if len(r2['p']) > 5 else 0.0) + dt) % math.tau]
        c3 = gd.key(grid[(int(q2[0] // 4096), int(q2[1] // 4096))])
        out += _move(c2, k2, r2, c3, q2)
        report['carried'] += 1
        report['cells'].add(c3)
    for c2, k2 in clearing:
        out.append({'op': 'remove', 'cell': c2, 'ref': k2})     # (plants and litter where it stands now)
        report['cleared'] = report.get('cleared', 0) + 1
        report['cells'].add(c2)
    report['cells'].add(nck)
    report['moved'] += 1
    report['list'].append({'moved': e, 'from': [round(v) for v in p[:3]], 'to': [round(v) for v in got[:3]], 'was_in': job.kept[2], 'riders': len(job.riders)})
    return out


def _report(n):
    return {'pairs': n, 'moved': 0, 'removed': 0, 'carried': 0, 'cells': set(), 'list': []}


def ops(gd, pr, world):
    """(ops, report): each pair standing in each other parted. The free-standing one (FREE) is moved, with all that stands
    on it, to the nearest spot where it clears every structure by GAP, has level ground and nothing tall within ROOM; with
    no spot (or when neither is free-standing, the later one) it is taken out with all that stands on it. Not walked: see
    part() for that."""
    jobs = _jobs(gd, pr, world, most=1)
    report = _report(len(jobs))
    out = []
    for job in jobs:
        out += _job_ops(gd, world, job, job.spots[0] if job.spots else None, report)
    report['cells'] = sorted(report['cells'])
    return out, report


TOP_OF = re.compile(r'^FOLabCityLookout(\d+)x', re.I)      # (a court lookout's hut floor is the height in its name)
TOP_NEAR = 25.0


def _top(e):
    m = TOP_OF.match(e or '')
    return float(m.group(1)) if m else None


def part(gd, pr, world, label, progress=print):
    """Each pair parted as ops() does, but every spot tried in turn until a fresh navmesh climbs the moved one to its top
    (court lookouts: the hut floor named in its editor ID); then one apply and the navmeshes of every cell touched, merged
    into it. The trials change nothing written: the mod's cells are moved in memory, navmeshed, and put back as they were.
    Returns the report (with 'walked' and 'not_walked')."""
    import copy
    import navbuild
    grid = gd.grid(world)
    jobs = _jobs(gd, pr, world)
    report = _report(len(jobs))
    report['walked'], report['not_walked'], report['tries'] = 0, [], 0
    out, taken = [], Feet.__new__(Feet)
    taken.items, taken.grid = [], {}
    for job in jobs:
        top = _top(job.mover[2])
        s = float(job.r.get('s') or 1.0)
        bx = box_of(gd, pr, job.r['base'])
        spots = [sp for sp in job.spots if taken.clash(sp[0], s, bx, GAP) <= 0]     # (off where an earlier one went)
        chosen = spots[0] if spots else None
        if top is not None and spots:
            chosen = None
            for spot in spots:
                trial = _job_ops(gd, world, job, spot, _report(0))
                touched = {o['cell'] for o in trial}
                keep = {ck: copy.deepcopy(pr.cells[ck]) if ck in pr.cells else None for ck in touched}
                nops = []
                try:
                    _apply_in_memory(pr, trial)
                    q = spot[0]
                    cs = corners(q, s, bx)
                    cells = sorted({gd.key(grid[(int(x // 4096), int(y // 4096))]) for x, y in cs + [tuple(q[:2])]})
                    nops, _nrep = navbuild.generate_area(gd, pr, cells)
                finally:
                    for ck, c in keep.items():
                        if c is None:
                            pr.cells.pop(ck, None)
                        else:
                            pr.cells[ck] = c
                report['tries'] += 1
                if _reached(nops, spot[0], top):
                    chosen = spot
                    break
            if chosen is None:
                report['not_walked'].append(job.mover[1])
            else:
                report['walked'] += 1
            if progress:
                progress('%s %s: %s' % (job.mover[1], job.mover[2], 'walked to its top' if chosen else 'no spot walked: taken out'))
        if chosen:
            taken.add(chosen[0], s, bx)
        out += _job_ops(gd, world, job, chosen, report)
    report['cells'] = sorted(report['cells'])
    if out:
        pr.apply(label, out, merge=True)
        nops, nrep = navbuild.generate_area(gd, pr, report['cells'])
        pr.apply(label, nops, merge=True)
        report['navmesh'] = {k: v for k, v in nrep.items() if k in ('cells', 'triangles', 'neighbours', 'stubs', 'mended')}
    return report


def _reached(nops, q, top, near=700.0):
    """Has any of these navmeshes a corner at the top of the thing standing at q?"""
    for o in nops:
        v = (o.get('mesh') or {}).get('verts') or []
        pts = zip(v[0::3], v[1::3], v[2::3]) if v and not isinstance(v[0], (list, tuple)) else v
        for pt in pts:
            x, y, z = pt[0], pt[1], pt[2]
            if abs(x - q[0]) < near and abs(y - q[1]) < near and abs(z - q[2] - top) < TOP_NEAR:
                return True
    return False


def _apply_in_memory(pr, ops):
    """add/move/remove on the mod's cells directly (no journal, no Undo): for a trial the caller puts back."""
    n = 0
    for o in ops:
        refs = pr.cells.setdefault(o['cell'], {'refs': {}})['refs']
        if o['op'] == 'move':                   # (a new dict: the old one may be held by the caller, and must keep its place)
            refs[o['ref']] = dict(refs[o['ref']], p=[float(v) for v in o['p']])
        elif o['op'] == 'remove':
            if o['ref'].startswith('+'):
                refs.pop(o['ref'], None)
            else:
                refs[o['ref']] = {'removed': True}
        elif o['op'] == 'add':
            n += 1
            r = {'base': o['base'], 'p': [float(v) for v in o['p']], 's': float(o.get('s', 1.0))}
            r.update(o.get('extra') or {})
            refs['+TRIAL%d' % n] = r


def _soft(gd, pr, r):
    """A plant, litter or a marker: cleared from under a moved structure (a marker never is: it draws nothing)."""
    e = _edid(gd, pr, r['base']) or ''
    return bool(SOFT.search(e)) and not NOT_THERE.search(e)


def _tall(gd, pr, r):
    if NOT_THERE.search(_edid(gd, pr, r['base']) or ''):
        return False
    b = box_of(gd, pr, r['base'])
    return bool(b) and (b[5] - b[2]) * float(r.get('s') or 1.0) > TALL


def _move(ck, rk, r, nck, q):
    """A ref to a new place: a move in its cell, or, when the place is in another cell, taken out and added there (a mod's
    own thing stays in the cell it was added to)."""
    q = [round(v, 4 if i > 2 else 1) for i, v in enumerate(q)]
    if nck == ck:
        return [{'op': 'move', 'cell': ck, 'ref': rk, 'p': q}]
    import copy
    add = {'op': 'add', 'cell': nck, 'base': r['base'], 'p': q, 's': r.get('s') or 1.0,
           'extra': {k: copy.deepcopy(v) for k, v in r.items() if k not in ('base', 'p', 's', 'removed')}}
    return [{'op': 'remove', 'cell': ck, 'ref': rk}, add]
