"""The first ten minutes at Hanauma (the user, 26 Nov 2026 ~18:20: "do a common sense check around the start ... what could
hang somebody up on their first 10 minutes of play. We want the player to find supplies, easy enemies, have leads on quests
and factions ... a few places to explore, dungeons/interiors to clear, a place to rest, medicine and ammo").

What the look found (the start at 96,780, -36,200; the road climbs out of the bay north-west to the coast road by the Koko
Marina refugee camp, ~9,000, then west to Koko Marina and the Pink Pearl, 13-17,000):
- nothing to fight closer than 10,000, and the first fights two groups of four Fiend-faction pirates with rifles and guns,
  hostile on sight: on Koko Head's top beside the road south (12,000) and in Hawaii Kai's houses north of the coast road
  (13,700). Both inside parley's own `START_CLEAR` (nothing hostile within 15,000 of Hanauma), and the second in Koko
  Marina, which is decided neutral (docs/waikiki-speech-science.md, the user's answers of 25 Nov: "the Kahala trade ground
  and Koko Marina are neutral to you");
- no way into any building within ~13,000;
- one first aid box and one ammo box in the first 8,000; the start gives a 9mm pistol with 36 rounds and 3 stimpaks.

What this adds (`plan`, `ops`: one Undo with the cave the step makes, `cave_ops`):
1. **Koko Marina's pirates** (`MARINA`): every Fiend-faction pirate of the mod's within `NEAR` of the start, not one a
   parent switches on (the Pearl's hunters after a breakout stay as built), swapped for a copy of its own record in
   FOLabParleyPirates (as parley's crew: neutral to you until a fight, allied to the Fiends, killing them is infamy),
   aggression 1, its own AI data (template flag 0x10 cleared). Same refs, same spots, same gear and packages.
2. **Easy fights** (`LAIRS`): the island's lesser animals (islandbeasts: mongoose level 2, cane toad 3, coconut crab 5) in
   small lairs `BAND` from the start, off the road, never within `FRIEND_CLEAR` of a person who isn't hostile.
3. **Supplies on the way**: a Medicine Tin and an Ammo Box of 9mm (`SUPPLIES`, records of the mod's own on the game's closed
   ammo box, fixed contents) by the road out of the bay, under bonusfinds' sense rules.
4. **A first cave** (the step's: kocave's builder, its door stood with rockdoor): kocave's fill of the game's cave kit, small
   (`CAVE_SIZE`), three mongooses and a coconut crab, an old camp at the far end with a bedroll (somewhere to sleep), a
   cache: a Medicine Tin, an Ammo Box of 9mm, the game's levelled ammo box. Its name is a plain place name (`CAVE_NAME`;
   the user may change it).
5. The marker "Koko Marina Raider Camp" is "Koko Marina Pirate Camp" (the island calls them pirates).

Already there, counted by `report` (nothing built for them): the beachcomber's first quest at the start; the refugee camp
(~9,000) and First Bearings' hail by the surfers' camp (~13,000) with its water errand (the surfers, and through them the
boatyard hand's crate at Koko Marina, the Pearl's work: a first standing with the pirates); bedrolls by the start.

    plan(gd, pr, world)          {'marina', 'lairs', 'supplies', 'rename', 'skipped'}
    ops(gd, pr, world, P)        (ops, report)
    (the cave is the step's: kocave.ops with LOOT and CREATURES set, the stand-ins swapped; firstten_into_waikiki.py)
"""
import collections
import copy
import math
import random

import recordio

LABEL = 'The first ten minutes at Hanauma'
START = (96780.0, -36200.0)
NEAR = 15000.0                       # (parley.START_CLEAR: nothing hostile this near Hanauma)
PIRATE_FROM = 'FOLabPirateLvlFiend2'     # (the swapped game spawns: Gun, Rifle, Melee variants)
MARINA = 'FOLabPirateMarina'         # (+ the variant: Gun, Rifle, Melee)
NEUTRAL = 'FOLabParleyPirates'
RENAME = {'Koko Marina Raider Camp': 'Koko Marina Pirate Camp'}

# (creature editor ID, how many, ground: 'dry' away from water, 'shore' near it)
LAIRS = [('FOLabMongoose', 3, 'dry'), ('FOLabCaneToad', 2, 'dry'), ('FOLabCoconutCrab', 2, 'shore')]
BAND = (2600.0, 7800.0)              # (lairs this far from the start)
ROAD_CLEAR = 900.0                   # (lairs off the road: a little more than finds' 700, so they don't spill onto it)
FRIEND_CLEAR = 3000.0                # (no lair this near anyone who isn't hostile: the world at rest)
LAIR_APART = 2500.0
SPREAD = (120.0, 260.0)              # (a lair's animals round its middle)
SHORE = (60.0, 700.0)                # (a crab's ground: this much over the sea, within this of it)
DRY_OVER = 120.0                     # (others: at least this over the sea)
STEEP = 0.45                         # (rise over run of a lair's ground at most)

TIN = 'LootAmmoBoxGenericNV'         # (bonusfinds.TIN: the game's ammo box, a closed model)
SUPPLIES = {'medicine': ('FOLabFirstTenMedicine', 'Medicine Tin', [('Stimpak', 2), ('WaterPurified', 2)]),
            'ammo': ('FOLabFirstTenAmmo', 'Ammo Box', [('Ammo9mm', 30)])}
SUPPLY_BAND = (1500.0, 7000.0)
SUPPLY_APART = 2000.0

CAVE_NAME, CAVE_EDID = 'Koko Head Cave', 'FOLabKokoHeadCave'
CAVE_SIZE = (6, 5)                   # (squares of 512: a short cave, cleared in a few minutes)
CAVE_LIKE = 'CannibalJohnsonCave'    # (its light and sound, as Pele's Pipe)
CAVE_KEEPERS = [('FOLabMongoose', 3), ('FOLabCoconutCrab', 1)]
CAVE_BAND = (2500.0, 8000.0)


def _edid(gd, pr, key):
    try:
        r = pr.records.get(key) or recordio.load(gd, gd.from_key(key))
        return recordio.field(r, 'EDID') or ''
    except (ValueError, KeyError, AttributeError):
        return ''


def _mod_key(pr, edid, tag=None):
    return next((k for k, r in pr.records.items() if (tag is None or r.get('type') == tag) and recordio.field(r, 'EDID') == edid), None)


def _field(sub, name):
    return next((f for f in sub.get('fields', ()) if f.get('name') == name), None)


def _sub(rec, tag):
    return next((s for s in rec['subs'] if s['tag'] == tag), None)


def placed(gd, pr, world, reach=30000.0):
    """[(cell, ref, base, edid, p, change)] of the mod's things outside within reach of the start."""
    out = []
    for (cx, cy), c in gd.grid(world).items():
        if abs(cx * 4096 + 2048 - START[0]) > reach + 3000 or abs(cy * 4096 + 2048 - START[1]) > reach + 3000:
            continue
        ck = gd.key(c)
        for rk, r in (pr.cells.get(ck) or {}).get('refs', {}).items():
            p, b = r.get('p'), r.get('base')
            if r.get('removed') or not p or not b or math.hypot(p[0] - START[0], p[1] - START[1]) > reach:
                continue
            out.append((ck, rk, b, _edid(gd, pr, b), p, r))
    return out


def _type(gd, pr, b):
    if b in pr.records:
        return pr.records[b]['type']
    try:
        return gd.forms[gd.from_key(b)][1].tag
    except (ValueError, KeyError):
        return None


def marina_record(src, edid, neutral_snam):
    """A copy of a Fiend-faction pirate's record: its own faction FOLabParleyPirates (the sub copied from parley's crew),
    aggression and assistance 1, its own AI data (template flag 0x10 cleared)."""
    rec = copy.deepcopy(src)
    rec.pop('key', None)
    recordio.set_field(rec, 'EDID', edid, label='Editor ID')
    at = next(i for i, s in enumerate(rec['subs']) if s['tag'] == 'SNAM')
    rec['subs'] = [s for s in rec['subs'] if s['tag'] != 'SNAM']
    rec['subs'][at:at] = [copy.deepcopy(neutral_snam)]
    ai = _sub(rec, 'AIDT')
    for name in ('Aggression', 'Assistance'):
        f = _field(ai, name)
        if f is not None:
            f['value'] = 1
    acbs = _sub(rec, 'ACBS')
    f = _field(acbs, 'Template flags')
    f['value'] = int(f['value']) & ~0x10
    return rec


def _hostile(gd, pr, b, cache):
    """aggression of the actor's AI and whether it is in a Fiends faction, through template flags."""
    if b not in cache:
        import worldrest
        import api_characters as ac
        try:
            r = worldrest._rec(gd, pr, b)
            ai, fa = worldrest._source(gd, pr, r, 0x10), worldrest._source(gd, pr, r, 0x4)
            facts = [worldrest._ed(gd, pr, f['value']) for s in fa['subs'] if s['tag'] == 'SNAM' for f in s.get('fields', ()) if f.get('code') == 'F' and f['value']]
            cache[b] = (ac.num(ai, 'AIDT', 'Aggression') or 0, facts)
        except (ValueError, KeyError, TypeError):
            cache[b] = (0, [])
    return cache[b]


class Ground:
    """The outdoor navmesh's triangles round the start, and the sea's level, to stand animals on."""

    def __init__(self, gd, pr, world, reach=9000.0):
        import floatfit
        self.land = floatfit.Land(gd, pr, world)
        self.tris = []
        for (cx, cy), c in gd.grid(world).items():
            if abs(cx * 4096 + 2048 - START[0]) > reach + 3000 or abs(cy * 4096 + 2048 - START[1]) > reach + 3000:
                continue
            m = pr.navmesh.get(gd.key(c))
            if not m:
                continue
            v = m['verts']
            for t in m['tris']:
                a, b, cc = v[t[0]], v[t[1]], v[t[2]]
                self.tris.append((a, b, cc))
        self.by = collections.defaultdict(list)
        for i, (a, b, cc) in enumerate(self.tris):
            for sq in {(int(q[0] // 512), int(q[1] // 512)) for q in (a, b, cc)}:
                self.by[sq].append(i)

    def sea(self, x, y):
        return self.land.water(x, y)

    def at(self, x, y):
        """the navmesh's height under (x, y) and its slope, or None."""
        best = None
        for i in self.by.get((int(x // 512), int(y // 512)), ()):
            a, b, c = self.tris[i]
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-9:
                continue
            l1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
            l2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
            l3 = 1 - l1 - l2
            if min(l1, l2, l3) < -1e-6:
                continue
            z = l1 * a[2] + l2 * b[2] + l3 * c[2]
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            slope = math.hypot(nx, ny) / max(abs(nz), 1e-6)
            if best is None or z > best[0]:
                best = (z, slope)
        return best


def plan(gd, pr, world, seed=10):
    import bonusfinds
    import lootplace
    rng = random.Random(seed)
    skipped = collections.Counter()
    things = placed(gd, pr, world)
    cache = {}
    # ---- 1. Koko Marina's pirates ----
    marina, friends, hostiles = [], [], []
    for ck, rk, b, e, p, r in things:
        t = _type(gd, pr, b)
        if t not in ('NPC_', 'CREA', 'LVLN', 'LVLC'):
            continue
        aggr, facts = _hostile(gd, pr, b, cache)
        fiend = any(f.startswith('Fiends') for f in facts)
        if e.startswith(PIRATE_FROM) and fiend and math.hypot(p[0] - START[0], p[1] - START[1]) < NEAR:
            if (r.get('props') or {}).get('parent'):
                skipped['pirate switched on by a parent (kept)'] += 1
                hostiles.append(p)
                continue
            marina.append((ck, rk, b, e, [round(v, 1) for v in p[:3]], round(math.hypot(p[0] - START[0], p[1] - START[1]))))
        elif aggr >= 2 or fiend:
            hostiles.append(p)
        elif t == 'NPC_':
            friends.append(p)
    # ---- 5. the marker's name ----
    rename = []
    for ck, rk, b, e, p, r in placed(gd, pr, world, reach=60000.0):
        m = r.get('marker')
        if m and m.get('name') in RENAME:
            rename.append((ck, rk, m['name'], RENAME[m['name']]))
    # ---- 2. lairs ----
    G = Ground(gd, pr, world, reach=BAND[1] + 1000)
    A = lootplace.Anchors(gd, pr, world)
    SP = bonusfinds.Spots(gd, pr, world, A)
    lairs, used = [], []
    nat = [(q[0], q[1]) for q in SP.naturals if math.hypot(q[0] - START[0], q[1] - START[1]) < BAND[1] + 2000]
    for edid, n, ground in LAIRS:
        key = _mod_key(pr, edid, 'CREA')
        if key is None:
            skipped['no %s in the mod' % edid] += 1
            continue
        best = None
        for _ in range(4000):
            a = rng.uniform(0, math.tau)
            d = rng.uniform(*BAND)
            x, y = START[0] + math.sin(a) * d, START[1] + math.cos(a) * d
            why = lair_why_not(G, SP, x, y, ground, friends, hostiles, used)
            if why:
                skipped['lair spot: ' + why] += 1
                continue
            z = G.at(x, y)[0]
            # (a lair beside something that reads as a den: a rock, a tree, a wreck; then the middle of the band)
            den = min((math.hypot(q[0] - x, q[1] - y) for q in nat), default=9999.0)
            score = -abs(d - (BAND[0] + BAND[1]) / 2) / 2000.0 - min(den, 1500.0) / 500.0 + rng.random() * 0.3
            if best is None or score > best[0]:
                best = (score, x, y, z, d)
        if best is None:
            skipped['no lair for %s' % edid] += 1
            continue
        _s, x, y, z, d = best
        members = []
        for i in range(n):
            for _ in range(40):
                a = rng.uniform(0, math.tau)
                r_ = rng.uniform(*SPREAD) if i else 0.0
                mx, my = x + math.sin(a) * r_, y + math.cos(a) * r_
                g = G.at(mx, my)
                if g and g[1] <= STEEP * 1.5 and all(math.hypot(mx - q[0], my - q[1]) > 90 for q in members):
                    members.append((round(mx, 1), round(my, 1), round(g[0] + 12.0, 1), round(rng.uniform(0, math.tau), 3)))
                    break
        used.append((x, y))
        lairs.append({'base': key, 'edid': edid, 'at': [round(x, 1), round(y, 1), round(z, 1)], 'from_start': round(d), 'members': members,
                      'road': round(SP.nearest(SP.road, x, y, 6000) or -1), 'friend': round(min((math.hypot(x - q[0], y - q[1]) for q in friends), default=-1))})
    # ---- 3. supplies by the road out of the bay ----
    import townbuild
    supplies = []
    tin_box = townbuild.obnd(gd, gd.key(next(f for f, (_i, r) in gd.forms.items() if r.tag == 'CONT' and gd.edid(f) == TIN)))
    for kind, (edid, name, items) in SUPPLIES.items():
        best = None
        for _ in range(6000):
            a = rng.uniform(0, math.tau)
            d = rng.uniform(*SUPPLY_BAND)
            x, y = START[0] + math.sin(a) * d, START[1] + math.cos(a) * d
            why = SP.why_not(x, y)
            if why:
                skipped['supply spot: ' + why] += 1
                continue
            g = G.at(x, y)
            if not g or g[1] > 0.2:
                skipped['supply spot: steep or off the navmesh'] += 1
                continue
            sea = G.sea(x, y)
            if sea is not None and g[0] < sea + DRY_OVER:
                skipped['supply spot: wet'] += 1
                continue
            if any(math.hypot(x - q[0], y - q[1]) < SUPPLY_APART for q in [s['at'] for s in supplies] + used):
                skipped['supply spot: near another'] += 1
                continue
            dr = SP.nearest(SP.road, x, y, 3000) or 9999.0
            score = -dr / 1000.0 - d / 4000.0     # (near the road, early on the way)
            if best is None or score > best[0]:
                best = (score, x, y, g[0], d, dr)
        if best is None:
            skipped['no spot for the %s' % kind] += 1
            continue
        _s, x, y, z, d, dr = best
        yaw, z, lean = seat_box(G.land, x, y, tin_box, rng.uniform(0, math.tau))
        supplies.append({'kind': kind, 'edid': edid, 'name': name, 'items': items, 'at': [round(x, 1), round(y, 1), round(z, 1)],
                         'yaw': round(yaw, 3), 'lean': round(lean, 1), 'from_start': round(d), 'road': round(dr)})
    return {'marina': marina, 'rename': rename, 'lairs': lairs, 'supplies': supplies, 'skipped': dict(skipped),
            'friends': len(friends), 'hostiles_left_near': sum(1 for p in hostiles if math.hypot(p[0] - START[0], p[1] - START[1]) < NEAR)}


def seat_box(land, x, y, box, yaw):
    """(yaw, z, spread): a box (OBND x1, y1, z1, x2, y2, z2) standing upright at (x, y), its bottom on the highest of the
    land under its four corners (so no corner is buried; on the slopes allowed the others hang a few units)."""
    zs = []
    for cx, cy in ((box[0], box[1]), (box[3], box[1]), (box[0], box[4]), (box[3], box[4]), (0.0, 0.0)):
        wx = x + cx * math.cos(yaw) + cy * math.sin(yaw)
        wy = y - cx * math.sin(yaw) + cy * math.cos(yaw)
        g = land.at(wx, wy)
        if g is not None:
            zs.append(g)
    return yaw, max(zs) - box[2] + 0.5, max(zs) - min(zs)


def lair_why_not(G, SP, x, y, ground, friends, hostiles, used):
    g = G.at(x, y)
    if not g:
        return 'off the navmesh'
    z, slope = g
    if slope > STEEP:
        return 'steep'
    sea = G.sea(x, y)
    over = z - (sea if sea is not None else -1e9)
    if ground == 'shore':
        if not SHORE[0] <= over <= SHORE[0] + 200:
            return 'not on the shore'
        if not any(G.sea(x + math.sin(a) * SHORE[1], y + math.cos(a) * SHORE[1]) is not None and
                   (G.land.at(x + math.sin(a) * SHORE[1], y + math.cos(a) * SHORE[1]) or 0) < (sea or 0) for a in (0, 1.57, 3.14, 4.71, 0.78, 2.36, 3.93, 5.5)):
            return 'not on the shore'
    elif over < DRY_OVER:
        return 'wet'
    dr = SP.nearest(SP.road, x, y, ROAD_CLEAR)
    if dr is not None and dr < ROAD_CLEAR:
        return 'road'
    dt = SP.nearest(SP.trail, x, y, 700.0)
    if dt is not None and dt < 700.0:
        return 'trail'
    d = SP.nearest(SP.doors, x, y, 1000.0)
    if d is not None and d < 1000.0:
        return 'door'
    if any(math.hypot(p[0] - x, p[1] - y) < 1200.0 for p in SP.marks.values()):
        return 'marker'
    d = SP.nearest(SP.named, x, y, 1200.0)
    if d is not None and d < 1200.0:
        return 'named (a quest spot)'
    for poly, _z0, _z1, what in SP.feet.near([(x - 800.0, y - 800.0), (x + 800.0, y + 800.0)]):
        import bonusfinds
        if bonusfinds._dist_poly(poly, x, y) < 800.0:
            return 'climbable'
    if any(math.hypot(x - q[0], y - q[1]) < FRIEND_CLEAR for q in friends):
        return 'near people'
    if any(math.hypot(x - q[0], y - q[1]) < 1500.0 for q in hostiles):
        return 'near other hostiles'
    if any(math.hypot(x - q[0], y - q[1]) < LAIR_APART for q in used):
        return 'near another lair'
    if math.hypot(x - START[0], y - START[1]) < BAND[0]:
        return 'too near the start'
    return None


def supply_record(gd, edid, name, items, tin_key):
    """A container of the mod's own on the game's ammo box (closed), with fixed contents."""
    rec = recordio.load(gd, gd.from_key(tin_key))
    rec.pop('key', None)
    recordio.set_field(rec, 'EDID', edid, label='Editor ID')
    recordio.set_field(rec, 'FULL', name, label='Name')
    old = [s for s in rec['subs'] if s['tag'] in ('CNTO', 'COED')]
    proto = next(s for s in old if s['tag'] == 'CNTO')
    at = rec['subs'].index(proto)
    rec['subs'] = [s for s in rec['subs'] if s['tag'] not in ('CNTO', 'COED', 'SCRI')]
    new = []
    for item, n in items:
        f = next(f for f, (_i, r) in gd.forms.items() if r.tag in ('ALCH', 'AMMO', 'WEAP', 'MISC', 'ARMO') and gd.edid(f) == item)
        s = copy.deepcopy(proto)
        for fl in s['fields']:
            if fl.get('code') == 'F':
                fl['value'] = gd.key(f)
            elif fl.get('name') == 'Count':
                fl['value'] = int(n)
        new.append(s)
    rec['subs'][at:at] = new
    return rec


def ops(gd, pr, world, P):
    out, rep = [], collections.Counter()
    # 1. Koko Marina's pirates: one record per variant, refs swapped
    snam = _sub(pr.records[_mod_key(pr, 'FOLabPirateRoadsideParley', 'NPC_')], 'SNAM')
    made = {}
    for ck, rk, b, e, p, d in P['marina']:
        variant = e[len(PIRATE_FROM):].replace('VarNV', '')
        name = 'f10' + variant.lower()
        if name not in made:
            existing = _mod_key(pr, MARINA + variant, 'NPC_')
            if existing:
                made[name] = existing
            else:
                out.append({'op': 'record_new', 'record': marina_record(pr.records[b], MARINA + variant, snam), 'name': name})
                made[name] = '$' + name
                rep['pirate records'] += 1
        out.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': made[name]})
        rep['pirates made Koko Marina\'s'] += 1
    # 5. the marker
    for ck, rk, old, new in P['rename']:
        m = dict(pr.cells[ck]['refs'][rk]['marker'], name=new)
        out.append({'op': 'ref_set', 'cell': ck, 'ref': rk, 'set': {'marker': m}})
        rep['markers renamed'] += 1
    # 2. lairs
    grid = gd.grid(world)
    for L in P['lairs']:
        for x, y, z, rz in L['members']:
            c = grid.get((int(x // 4096), int(y // 4096)))
            out.append({'op': 'add', 'cell': gd.key(c), 'base': L['base'], 'p': [x, y, z, 0.0, 0.0, rz], 's': 1.0})
            rep['animals'] += 1
    # 3. supplies
    tin = gd.key(next(f for f, (_i, r) in gd.forms.items() if r.tag == 'CONT' and gd.edid(f) == TIN))
    for s in P['supplies']:
        key = _mod_key(pr, s['edid'], 'CONT')
        name = 'f10' + s['kind']
        if key is None:
            out.append({'op': 'record_new', 'record': supply_record(gd, s['edid'], s['name'], s['items'], tin), 'name': name})
            key = '$' + name
        x, y, z = s['at']
        c = grid.get((int(x // 4096), int(y // 4096)))
        out.append({'op': 'add', 'cell': gd.key(c), 'base': key, 'p': [x, y, z, 0.0, 0.0, s['yaw']], 's': 1.0})
        rep['supplies'] += 1
    return out, dict(rep)

