"""A sea cave (the user, 26 Nov 2026 through the Workshop: "sea caves along the cliffs, reached at the waterline ... a wet
cave: tide pools, a smugglers' cache or an old shrine, sharklurks in the flooded part"). A place of the mod's own on the
game's cave kit, in two galleries:

- **The flooded gallery** (low, the way in): `kitplan`'s fill of the cave kit at z 0, its way out at the kit's own cave mouth
  (kocave's), the cell's water `WADE` over its floor, so the sea stands knee to waist deep in it and its hollows are pools.
  Two of the island's sharklurks rest in the squares furthest from the door (none near it: the world at rest).
- **The ramp**: the game's `CaveHallRamped01`, which climbs 256 across one square, between two `CaveHall1Way02` halls,
  joined exactly as the game joins them (kit.seen: the low hall at the ramp's -y, the high one at its +y, 256 up).
- **The dry gallery** (high, past the ramp): a second fill at z 256, over the water. The smugglers' cache in its square
  furthest from the ramp (`CACHE`: the game's crates and levelled containers, the footlocker locked), finds along the way
  (`FINDS`, more the deeper in).

Built 26 Nov 2026, the user may change: that it is a smugglers' cache, not a shrine (whose smugglers is not said; nothing
in it names anyone). docs/waikiki-decisions.md.

    make(game, kits, seed, store, cache, survey)   {'plan', 'made', 'items', 'walk', 'exit', 'ts', 'water', ...} or None
    ops(game, pr, kits, seed, store, cache, survey)  {'ops', 'said', 'inside', 'g', 'water'} or {'note'}"""
import math
import random

import kitdress as D
import kitindex as K
import kitplan as P
import armybunker
import kocave

KIT = kocave.KIT
NAME, EDID = 'Sea Cave', 'FOLabSeaCave'
LOW = (6, 5)                  # (the flooded gallery, squares of 512)
HIGH = (6, 5)                 # (the dry gallery)
RAMP, HALL = 'CaveHallRamped01', 'CaveHall1Way02'
RISE = 256.0                  # (the ramp's climb: the game's join)
WADE = 64.0                   # (the water over the flooded gallery's floor: wading, never swimming)
DRY = 48.0                    # (the dry gallery's floor at least this over the water)
WATER = 'NVCleanWater'        # (the game's clear interior water: CampGuardianCaves')
MARKER_TYPE = 5               # (worldrec.MARKER_TYPES: Cave)
CACHE = [('CrateGenericNV', 0.0, 120.0, 0.0), ('CrateGenericNV', 90.0, 150.0, 0.3), ('LootAmmoBoxGenericNV', -110.0, 100.0, 1.2),
         ('Footlocker01HouseholdNV', -40.0, -60.0, 1.57), ('CrateGenericNV', 140.0, 40.0, 1.6), ('TinCan01', 30.0, 20.0, 0.0)]
LOCKED = {'Footlocker01HouseholdNV': 50}      # (Average)
FINDS = [('VLootRNDDuffleBagNVGen12', 'dry'), ('SuitCase03', 'dry'), ('LootAmmoBoxGenericNV', 'dry'), ('VLootRNDDuffleBagNVGen12', 'wet')]
KEEPERS = [('FOLabSharklurk', 2, 'wet'), ('FOLabCoconutCrab', 1, 'dry')]     # (the island's own: never a lakelurk, the user 26 Nov)
NOT_IN = kocave.NOT_IN


def _var(ts, game, edid, turn=0):
    return next(v for v, (key, t) in enumerate(ts.vars) if key and t == turn and game.edid(game.from_key(key)) == edid)


def _key(game, edid):
    return next(game.key(f) for f, (_i, r) in game.forms.items() if r.tag == 'STAT' and game.edid(f) == edid)


def _gallery(ts, w, h, gate, seed, more=None):
    """{square: variant} of a fill w by h with one way on at `gate`, a fixed hall just outside it (and any `more` fixed
    squares), or None."""
    fixed = {gate[0]: gate[1]}
    fixed.update(more or {})
    cells = [(i, j) for i in range(w) for j in range(h)]
    got = K.build_area(ts, cells, seed, fixed)
    if not got or len(got) < max(4, w * h // 2):
        return None
    return {c: v for c, v in got.items() if c not in fixed}


def _where(lost, gx, hl):
    def tag(c):
        if c[:2] == (gx, hl + 1):
            return 'ramp'
        if c[:2] == (gx, hl + 2):
            return 'top'
        if c[:2] == (gx, hl):
            return 'gate'
        return 'mouth' if c[1] == -1 else 'L%d' % c[2]
    return sorted(set(tag(c) for c in lost))


def make(game, kits, seed, store, cache, survey, tries=40):
    sv = (survey or {}).get(KIT)
    ts = store.get(('fill', KIT))
    if ts is None:
        ts = store[('fill', KIT)] = K.Tileset(kits[KIT])
    ts.floor = 0
    hall = _var(ts, game, HALL)
    if not (ts.sides[hall][1] and ts.sides[hall][3]):
        raise ValueError('%s is not open along y unturned' % HALL)
    ramp = _key(game, RAMP)
    mouth_vars = [v for v, (key, t) in enumerate(ts.vars) if key and game.edid(game.from_key(key)) == kocave.MOUTH and t in (0, 2)]
    wl, hl = LOW
    wh, hh = HIGH
    best = None
    why = store.setdefault('why', __import__('collections').Counter())
    for k in range(tries):
        s = seed + k * 7919
        rng = random.Random(s)
        gx = rng.randrange(1, wl - 1)
        # the mouth: the kit's own cave mouth fixed just outside the gallery's far end from the ramp, opening away (-y)
        mx = rng.randrange(0, wl)
        low = None
        for mv in rng.sample(mouth_vars, len(mouth_vars)):
            low = _gallery(ts, wl, hl, ((gx, hl), hall), s, {(mx, -1): mv})
            if low:
                low[(mx, -1)] = mv
                break
        if not low:
            why['low fill'] += 1
            continue
        gx2 = rng.randrange(1, wh - 1)
        high = _gallery(ts, wh, hh, ((gx2, -1), hall), s + 1)
        if not high:
            why['high fill'] += 1
            continue
        # the high gallery stands with its gate hall at (gx, hl + 2): shifted along x by gx - gx2, along y by hl + 3
        sx, sy = gx - gx2, hl + 3
        st = ts.step
        made = [P.Placed(ts.vars[v][0], ts.vars[v][1], c[0] * st, c[1] * st, 0, 0, (c[0], c[1], 0)) for c, v in low.items()]
        made.append(P.Placed(ts.vars[hall][0], 0, gx * st, hl * st, 0, 0, (gx, hl, 0)))
        made.append(P.Placed(ramp, 0, gx * st, (hl + 1) * st, 0, 0, (gx, hl + 1, 0)))
        made.append(P.Placed(ts.vars[hall][0], 0, gx * st, (hl + 2) * st, RISE, 0, (gx, hl + 2, 1)))
        made += [P.Placed(ts.vars[v][0], ts.vars[v][1], (c[0] + sx) * st, (c[1] + sy) * st, RISE, 0, (c[0] + sx, c[1] + sy, 1)) for c, v in high.items()]
        plan = P.Plan(st)
        plan.add_hall(None, [m.cell for m in made])
        plan.links.clear()
        plan.rise = RISE
        # the mouth: a cave mouth of the flooded gallery that opens on nothing
        mouths = [(m, d) for m, d in kocave._mouths(game, ts, made) if m.cell[2] == 0 and m.cell[1] == -1]
        if not mouths or sv is None:
            why['no mouth'] += 1
            continue
        mouths.sort(key=lambda md: (abs(md[0].cell[1]), -abs(md[0].cell[0] - gx)))      # (furthest from the ramp)
        m, d = mouths[0]
        got = kocave.mouth_door(game, sv, m, d, rng)
        if not got:
            why['no mouth door'] += 1
            continue
        exit_item = D.Item(got[0], got[1], 1.0, 'exit', 0)
        plan.exit = (m.cell, d)
        items = D.dress(ts, sv, plan, made, rng)
        items = [it for it in items if it.what not in ('door', 'exit', 'loot') and not any(w_ in (sv.info.get(it.key, ('', (), ''))[2] or '') for w_ in NOT_IN)]
        island = armybunker.island_only(game, items)        # (the user: "Stop using Mojave stuff")
        items.append(exit_item)
        walk = P.walk_check(game, ts, plan, made, cache, D.item_refs(game, items))
        if walk['escaped'] or walk['edges']:
            why['escaped %d edges %d' % (len(walk['escaped']) > 0, len(walk['edges']) > 0)] += 1
            continue
        lost = set(walk['missing'])
        if any(c[2] == 1 for c in lost) and len([c for c in lost if c[2] == 1]) > len(high) // 3:
            why['lost %s' % _where(lost, gx, hl)] += 1
            continue
        if (gx, hl + 2, 1) in lost or (gx, hl + 1, 0) in lost or m.cell in lost or len(lost) > 0.15 * walk['squares']:
            why['lost %s' % _where(lost, gx, hl)] += 1
            continue
        if lost:
            made = [q for q in made if q.cell not in lost]
            items = [it for it in items if it.piece is None or it.piece.cell not in lost]
            plan = P.Plan(st)
            plan.add_hall(None, [q.cell for q in made])
            plan.links.clear()
            plan.rise = RISE
            plan.exit = (m.cell, d)
        g = {'plan': plan, 'made': made, 'items': items, 'walk': walk, 'exit': (m, d), 'ts': ts, 'seed': s, 'island': island,
             'gate': (gx, hl), 'ramp': (gx, hl + 1), 'top': (gx, hl + 2)}
        lv = _levels(game, g, cache)
        if lv is None:
            why['levels'] += 1
            continue
        g.update(lv)
        if best is None or len(made) > len(best['made']):
            best = g
        if len(made) >= 0.8 * (wl * hl + wh * hh):
            break
    return best


def _walker(game, g, cache):
    start = kocave.inside_arrival(g)
    return P.Walk(game, P.as_refs(game, g['made']) + D.item_refs(game, g['items']), start[:3], cache=cache, erode=True)


def _levels(game, g, cache):
    """The floors walked in each gallery: {'water', 'low_floor', 'high_floor', 'wet', 'dry'} or None if the dry gallery isn't
    dry over water `WADE` above the flooded one's floor."""
    w = _walker(game, g, cache)
    st = g['ts'].step
    low, high = [], []
    for x, y, z in w.where():
        c = (int(math.floor(x / st + 0.5)), int(math.floor(y / st + 0.5)))
        (high if c[1] > g['ramp'][1] else low if -1 <= c[1] < g['gate'][1] else []).append(z)
    if len(low) < 50 or len(high) < 50:
        return None
    low.sort()
    high.sort()
    lf = low[len(low) // 2]
    water = round(lf + WADE, 1)
    deep = low[int(len(low) * 0.02)]
    if high[int(len(high) * 0.02)] < water + DRY:
        return None
    return {'water': water, 'low_floor': lf, 'high_floor': high[len(high) // 2], 'deepest': round(water - deep, 1),
            'walker': w}


def _from(g, start_cell):
    squares = {m.cell[:2] for m in g['made']}
    far, todo = {start_cell: 0}, [start_cell]
    while todo:
        c = todo.pop(0)
        for dx, dy in P.DX:
            n = (c[0] + dx, c[1] + dy)
            if n in squares and n not in far:
                far[n] = far[c] + 1
                todo.append(n)
    return far


def furnish(game, pr, g, rng):
    """The cache, the finds, the keepers, each on the floor walked there. Adds to g['items']; returns what was put."""
    import kitlife
    things = kitlife.things_of(game)
    st = g['ts'].step
    by = {m.cell[:2]: m for m in g['made']}
    w = g['walker']
    v = w.voxel
    hl = g['gate'][1]

    def floor(x, y, reach=6):
        cx, cy = int(math.floor(x / v)), int(math.floor(y / v))
        best = None
        for iy in range(cy - reach, cy + reach + 1):
            for ix in range(cx - reach, cx + reach + 1):
                for i in w.graph.by.get((iy, ix), ()):
                    if i in w.reached:
                        d = (ix - cx) ** 2 + (iy - cy) ** 2
                        if best is None or d < best[0]:
                            best = (d, w.graph.p[i][2])
        return best[1] if best else None

    def form(edid):
        f = kocave._form(game, edid, ('STAT', 'CONT', 'FURN', 'MISC', 'CREA', 'NPC_', 'LVLC'))
        if f is not None:
            return game.key(f)
        return next((k for k, r in pr.records.items() if r.get('type') in ('CREA', 'NPC_', 'CONT') and
                     next((s.get('value') for s in r.get('subs', []) if s['tag'] == 'EDID'), None) == edid), None) if pr else None

    def put(edid, x, y, rz, piece, what=None, lock=None):
        key = form(edid)
        z = floor(x, y)
        if key is None or z is None:
            return False
        size = things.size(edid) if edid in things.keys else None
        low = size[0] if size and what != 'actor' else 0.0
        kind = what or (things.keys[edid][1] if edid in things.keys else 'thing')
        it = D.Item(key, [round(x, 1), round(y, 1), round(z - min(0.0, low) + 2.0, 1), 0.0, 0.0, round(rz % math.tau, 3)], 1.0, kind, 0, piece)
        if lock:
            it.extra = {'props': {'lock': {'level': lock, 'key': None, 'leveled': False}}}
        g['items'].append(it)
        return True
    got = {'cache': 0, 'finds': 0, 'keepers': [], 'locked': 0}
    top = g['top'][:2]
    far_hi = {c: n for c, n in _from(g, top).items() if c[1] > g['ramp'][1]}
    order_hi = sorted(far_hi, key=lambda c: -far_hi[c])
    c = order_hi[0]
    used = [c]
    for edid, dx, dy, rz in CACHE:
        ok = put(edid, c[0] * st + dx, c[1] * st + dy, rz, by[c], lock=LOCKED.get(edid))
        got['cache'] += ok
        got['locked'] += bool(ok and edid in LOCKED)
    mouth = g['exit'][0].cell[:2]
    far_lo = {c: n for c, n in _from(g, mouth).items() if c[1] < hl}
    for edid, where in FINDS:
        pool = order_hi if where == 'dry' else sorted(far_lo, key=lambda c: -far_lo[c])
        c = next((q for q in pool if all(abs(q[0] - u[0]) + abs(q[1] - u[1]) >= 2 for u in used)), None)
        if c is None:
            continue
        used.append(c)
        got['finds'] += put(edid, c[0] * st + rng.uniform(-60, 60), c[1] * st + rng.uniform(-60, 60), rng.uniform(0, math.tau), by[c])
    # keepers: in the flooded gallery's squares furthest from the door, never within two squares of it
    deep = [q for q in sorted(far_lo, key=lambda c: -far_lo[c]) if far_lo[q] >= 3]
    # (a crab on the dry side: halfway between the ramp's top and the cache, not on the cache's square)
    mid = [q for q in order_hi if 0.3 * far_hi[order_hi[0]] <= far_hi[q] <= 0.7 * far_hi[order_hi[0]] and q not in used]
    for edid, n, where in KEEPERS:
        if form(edid) is None:
            continue
        for q in (deep if where == 'wet' else mid)[:n]:
            if put(edid, q[0] * st + rng.uniform(-40, 40), q[1] * st + rng.uniform(-40, 40), rng.uniform(0, math.tau), by[q], 'actor'):
                got['keepers'].append(edid)
    return got


def ops(game, pr, kits, seed, store, cache, survey, origin=(0.0, 0.0, 0.0)):
    g = make(game, kits, seed, store, cache, survey)
    if not g:
        return {'note': 'No sea cave walked out right with a way out and a dry gallery: try another seed.'}
    g['furnished'] = furnish(game, pr, g, random.Random(seed))
    walk = P.walk_check(game, g['ts'], g['plan'], g['made'], cache, D.item_refs(game, g['items']))
    g['walk_furnished'] = walk
    if walk['escaped'] or walk['edges'] or set(walk['missing']) - set(g['walk']['missing']):
        return {'note': 'The cache or the finds shut part of the cave off: try another seed.'}
    ts = g['ts']
    out = P.as_ops(ts, g['made'], origin) + D.item_ops(g['items'], origin)
    kinds = {}
    for it in g['items']:
        kinds[it.what] = kinds.get(it.what, 0) + 1
    f = g['furnished']
    said = ('A sea cave of %d pieces of the game\'s cave kit in two galleries: the flooded one by the mouth (water %.0f over its '
            'floor, %.0f at the deepest) and, up the game\'s ramp, a dry one with the cache (%d things, %d locked), %d finds, '
            'keepers %s; %d lights. Walked with everything in: nothing missing, no way out but the door.') % (
        len(g['made']), WADE, g['deepest'], f['cache'], f['locked'], f['finds'], f['keepers'], kinds.get('light', 0))
    return {'ops': out, 'said': said, 'inside': arrival(g, origin), 'g': g, 'water': g['water'] + origin[2]}


def arrival(g, origin=(0.0, 0.0, 0.0)):
    """Where you come in: a place the walk reached `ARRIVE` from the door (the nearest such), facing away from it.
    (The mouth square's middle, kocave's, stood in the mouth piece's rock here: health's "blocked and off mesh".)"""
    door = next(it for it in g['items'] if it.what == 'exit').p
    best = None
    for x, y, z in g['walker'].where():
        d = math.hypot(x - door[0], y - door[1])
        if d >= ARRIVE[0] and d <= 600.0 and z < door[2] + 40.0:
            k = abs(d - ARRIVE[1])
            if best is None or k < best[0]:
                best = (k, x, y, z)
    _k, x, y, z = best
    return [round(origin[0] + x, 1), round(origin[1] + y, 1), round(origin[2] + z + 8.0, 1), 0.0, 0.0,
            round(math.atan2(x - door[0], y - door[1]) % math.tau, 4)]


ARRIVE = (120.0, 200.0)       # (at least, and about, this far in from the door)


# ---------- outside: where the land meets the sea at a cliff ----------
CLIFF_NEAR, CLIFF_FAR = 300.0, 500.0     # (the land this much over the sea 500 and 1,000 behind the mouth)
SEA_DEPTH = 60.0                         # (and the sea this deep 400 in front of it)
SILL_OVER = 16.0                         # (the door's sill this much over the sea: you wade up out of the water to it)


def shore_cliffs(G, cells, near=None, step=384.0):
    """[(score, x, y, ox, oy, cliff 500 behind, 1000 behind, depth in front)]: shore points (the ground within the sea's
    reach) with a cliff behind and deep water in front, facing out (ox, oy). G is a roadgen.Ground; cells grid keys;
    near (x, y, r) looks only that far round a point."""
    out = []
    wet = {}

    def water(x, y):
        k = (int(x // 4096), int(y // 4096))
        if k not in wet:
            wet[k] = G.water(x, y)
        return wet[k]
    for (cx, cy) in cells:
        if near and math.dist(((cx + 0.5) * 4096, (cy + 0.5) * 4096), near[:2]) > near[2] + 3000:
            continue
        for fx in range(0, 4096, int(step)):
            for fy in range(0, 4096, int(step)):
                x, y = cx * 4096 + fx, cy * 4096 + fy
                if near and math.dist((x, y), near[:2]) > near[2]:
                    continue
                z, w = G.at(x, y), water(x, y)
                if z is None or w is None or not (w - 40.0 <= z <= w + 24.0):
                    continue
                best = None
                for a in range(0, 360, 15):
                    ux, uy = math.sin(math.radians(a)), math.cos(math.radians(a))
                    g1, g2, g0 = G.at(x + ux * 500, y + uy * 500), G.at(x + ux * 1000, y + uy * 1000), G.at(x - ux * 400, y - uy * 400)
                    if None in (g1, g2, g0):
                        continue
                    if g1 - w >= CLIFF_NEAR and g2 - w >= CLIFF_FAR and w - g0 >= SEA_DEPTH:
                        sc = (g1 - w) + 0.5 * (g2 - w) + (w - g0)
                        if best is None or sc > best[0]:
                            best = (sc, x, y, -ux, -uy, g1 - w, g2 - w, w - g0)
                if best:
                    out.append(best)
    out.sort(reverse=True)
    return out


def picture(g, title, game=None):
    """An SVG of the cave from above: the flooded gallery blue, the dry one sand, the ramp, the door, the cache and the
    finds, the creatures."""
    st = g['ts'].step
    cells = [m.cell for m in g['made']]
    xs = [c[0] for c in cells]
    ys = [c[1] for c in cells]
    px = 56
    W = (max(xs) - min(xs) + 3) * px
    H = (max(ys) - min(ys) + 3) * px + 120
    x0, y1 = min(xs) - 1, max(ys) + 1

    def at(x, y):          # (world units in the place: north up)
        return ((x / st) - x0 + 0.5) * px, (y1 - (y / st) + 0.5) * px
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Segoe UI, Arial">' % (max(W, 800), H),
           '<rect width="100%" height="100%" fill="#fbfaf6"/>', '<text x="8" y="20" font-size="14">%s</text>' % title]
    ramp, top = g['ramp'], g['top']
    for c in cells:
        x, y = at(c[0] * st, c[1] * st)
        fill = '#d8c9a3' if c[2] == 1 else '#9cc3d8'
        if c[:2] == ramp:
            fill = '#c4b48c'
        out.append('<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s" stroke="#666" stroke-width="0.6"/>' % (x - px / 2, y - px / 2 + 30, px, px, fill))
    rx, ry = at(ramp[0] * st, ramp[1] * st)
    out.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle">ramp up</text>' % (rx, ry + 34))
    marks = {'exit': ('#2e9d48', 'door'), 'actor': ('#c0392b', None), 'cont': ('#8b5a2b', None), 'light': ('#e0b000', None)}
    for it in g['items']:
        x, y = at(it.p[0], it.p[1])
        y += 30
        if it.what == 'exit':
            out.append('<circle cx="%.1f" cy="%.1f" r="7" fill="#2e9d48"/><text x="%.1f" y="%.1f" font-size="11" fill="#14502a">the way in (from the sea)</text>' % (x, y, x + 10, y + 4))
        elif it.what == 'actor':
            name = game.edid(game.from_key(it.key)) if game and not str(it.key).startswith('+') else ''
            out.append('<circle cx="%.1f" cy="%.1f" r="6" fill="#c0392b"/>' % (x, y))
        elif it.what == 'cont':
            locked = bool(it.extra)
            out.append('<rect x="%.1f" y="%.1f" width="9" height="9" fill="%s"/>' % (x - 4.5, y - 4.5, '#c0392b' if locked else '#8b5a2b'))
        elif it.what == 'light':
            out.append('<circle cx="%.1f" cy="%.1f" r="2.5" fill="#e0b000"/>' % (x, y))
    ly = H - 70
    out.append('<rect x="8" y="%d" width="14" height="14" fill="#9cc3d8"/><text x="26" y="%d" font-size="12">flooded gallery (the sea %d over its floor: wading)</text>' % (ly, ly + 12, WADE))
    out.append('<rect x="8" y="%d" width="14" height="14" fill="#d8c9a3"/><text x="26" y="%d" font-size="12">dry gallery, %d up the ramp</text>' % (ly + 20, ly + 32, RISE))
    out.append('<circle cx="330" cy="%d" r="6" fill="#c0392b"/><text x="342" y="%d" font-size="12">creatures (sharklurks in the water, a coconut crab on the dry side)</text>' % (ly + 7, ly + 12))
    out.append('<rect x="325" y="%d" width="9" height="9" fill="#8b5a2b"/><text x="342" y="%d" font-size="12">containers (red: locked); the cache is the cluster furthest in</text>' % (ly + 23, ly + 32))
    out.append('<circle cx="14" cy="%d" r="3" fill="#e0b000"/><text x="26" y="%d" font-size="12">lights</text>' % (ly + 48, ly + 52))
    out.append('</svg>')
    return '\n'.join(out)
