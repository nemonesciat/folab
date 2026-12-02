"""Naits' and Triggerman's weapons into Waikiki (docs/waikiki-weapons-plan.md, picture docs/waikiki-weapons-concept.png), as
ops for one Undo, if they're the first ops applied (the new records' keys are foretold from the mod's next id).

  - every new gun (guns.GUNS) and blade (blades.BLADES) the mod hasn't yet: a first-person static and a weapon each;
  - the common guns in the island's loot: lists of the mod's own (FOLabGunsIsland, its cabinet's, their rounds) in copies
    of the game's military footlocker and gun cabinet, swapped onto every one of those the mod placed (`ISLAND_IN`);
  - the Huang's: Triggerman's guns and the Type 55 added to FOLabGunsHuang (their rounds to its ammo list), the dadao,
    guandao and qiang to FOLabBladesHuang; their stores laid against the north's halls too (Kailua, Kane'ohe and the
    checkpoints: blades.huang_finds north of `northfolk.NORTH_Y`, in the Huang's own copies of the containers, which hold
    those lists), as Waimanalo's were; and Shangren, Kailua's trader, selling them (`TRADER_ADD`). Map: the 24 Nov concept,
    docs/waikiki-territory-1124/who-holds-what-concept.png;
  - the Japanese uniques one of each, each in a copy of the container already standing at its spot (`SPOTS`), with rounds
    beside it; a spot that can't be found takes the farthest hard find from the start not yet used, and the report says so.

    ops(pr, gd)     (ops, files {path: bytes} for the mod's own files, report)

Read only: nothing is applied or written here. The caller writes the files and applies the ops (one Undo)."""
import copy
import math
import re

import blades
import clubs
import guns
import recordio

NEW_GUNS = guns.COMMON + guns.UNIQUE + ('type56c', 'type64', 'type64s')
NEW_BLADES = ('gunto', 'tanto', 'dadao', 'guandao', 'qiang')
HUANG_ADD = ('type56c', 'type64', 'type64s', 'type55')
HUANG_AMMO = {'type56c': 15, 'type64': 12, 'type64s': 12, 'type55': 10}
HUANG_BLADES_ADD = ('dadao', 'guandao', 'qiang')

# the common guns: which game containers get them (every one the mod placed), and the lists'
ISLAND_IN = {'Footlocker01MilitaryNV': 'FOLabGunsIsland', 'LootGunCabinetNVGunsLocked': 'FOLabGunsIslandCabinet'}
ISLAND = {'FOLabGunsIsland': (('m14', 'm2carbine', 'type55', 'ppsh'), 70),               # (guns, chance in 100 of none)
          'FOLabGunsIslandCabinet': (('m14', 'm2carbine', 'type55', 'ppsh', 'm1919'), 40)}
ISLAND_AMMO_NONE = 40
ISLAND_ROUNDS = 20

# the uniques' spots: (what, the place's name or world (EDID or FULL), containers there, or a rule)
SPOTS = [
    ('type99s', {'near_marker': 'Diamond Head', 'reach': 3500.0}),
    ('arisaka', {'place': r'PelesPipe|Pele'}),
    ('nambu', {'near_base': r'^SunkenB29$', 'reach': 3000.0}),
    ('type4', {'place': r'Missouri'}),
    ('type99l', {'place': r'Kilauea', 'world': True}),          # (the deck: in the tower's own small world, not its floors)
    ('gunto', {'place': r'Kahuna ?Palms|KahunaPalms|Penthouse', 'world': True}),     # (the penthouse: its small world)
    ('tanto', {'with': 'gunto'}),
    ('type100', {'north_wild': True}),
    ('model2', {'north_wild': True}),
]
WILD_FROM = 6000.0          # (a wild find: at least this far from any Huang town, hall, gate or checkpoint)
WILD_APART = 8000.0         # (and the two north uniques this far from each other)
TRADER_CHEST = 'FOLabHuangTraderKailuaChest'
TRADER_ADD = [('type56c', 1, 60), ('type64', 1, 36), ('type64s', 1, 27), ('type55', 1, 30)]   # (weapon, count, its rounds)
CONTAINER = re.compile(r'safe|guncabinet|footlocker|locker|lootammobox|desk.*container|wardrobe|trunk|chest', re.I)
BETTER = re.compile(r'safe|guncabinet|footlocker01military|locker01military', re.I)
UNIQUE_ROUNDS = 24


def _edid(gd, pr, key):
    r = pr.records.get(key) if isinstance(key, str) and key.startswith('+') else None
    if isinstance(r, dict):
        return recordio.field(r, 'EDID')
    try:
        return gd.edid(gd.from_key(key))
    except Exception:
        return None


def _tag(gd, pr, key):
    r = pr.records.get(key) if isinstance(key, str) and key.startswith('+') else None
    if isinstance(r, dict):
        return r.get('type')
    try:
        return gd.forms[gd.from_key(key)][1].tag
    except Exception:
        return None


def _record(gd, pr, key):
    """A copy of the record at key (the mod's own or the game's), for a new record of the mod's own."""
    r = pr.records.get(key) if isinstance(key, str) and key.startswith('+') else None
    rec = copy.deepcopy(r) if isinstance(r, dict) else recordio.load(gd, gd.from_key(key))
    rec['src'] = ''
    return rec


def _cnto_like(gd, rec):
    one = next((q for q in rec['subs'] if q['tag'] == 'CNTO'), None)
    return one or next(q for q in recordio.load(gd, clubs._game(gd, 'Footlocker01HouseholdNV', 'CONT'))['subs'] if q['tag'] == 'CNTO')


def holding(gd, pr, base_key, edid, items):
    """A container of the mod's own: the one at base_key (same model, same contents, same script) with items [(key, count)]
    added after its own contents."""
    rec = _record(gd, pr, base_key)
    one = _cnto_like(gd, rec)
    add = [dict(one, fields=[dict(f, value=k if f.get('name') == 'Item' else n if f.get('name') == 'Count' else f.get('value'))
                             for f in one['fields']]) for k, n in items]
    subs, put = [], False
    for s in rec['subs']:
        if s['tag'] == 'MODT':
            continue
        s = dict(s)
        if s['tag'] == 'EDID':
            s['value'] = edid
        if s['tag'] == 'DATA' and not put:
            subs += add
            put = True
        subs.append(s)
    if not put:
        subs += add
    rec['subs'] = subs
    return rec


def _with_entries(rec, entries):
    """A levelled list with more entries [(key, count)], laid out as its own."""
    rec = copy.deepcopy(rec)
    one = next(s for s in rec['subs'] if s['tag'] == 'LVLO')
    last = max(i for i, s in enumerate(rec['subs']) if s['tag'] == 'LVLO')
    have = {f.get('value') for s in rec['subs'] if s['tag'] == 'LVLO' for f in s['fields'] if f.get('name') == 'Item'}
    add = [dict(one, fields=[dict(f, value=(k if f.get('name') == 'Item' else n if f.get('name') == 'Count' else 1 if f.get('name') == 'Level'
                                            else f.get('value'))) if 'name' in f else dict(f) for f in one['fields']])
           for k, n in entries if k not in have]
    rec['subs'][last + 1:last + 1] = add
    return rec, len(add)


def _rounds(gd, name):
    return guns.ammo_item(gd, guns.rounds_of(gd, guns.OVERRIDES.get(name, {}).get('ammo', guns.GUNS[name][2])))


class _Keys:
    """The keys record_new ops will get, in order: only good while no op that takes a key (add, a navmesh with no form)
    comes before them; `check` proves it over the finished ops (24 Nov 2026: the north stores' finds took keys first and
    the uniques' containers were swapped onto keys no record had). Records placed after any add go by '$name' instead."""

    def __init__(self, pr):
        self.first = self.n = pr.next_id
        self.taken = []

    def take(self):
        k = '+%06X' % self.n
        self.n += 1
        self.taken.append(k)
        return k

    def check(self, ops):
        """Raises unless each key taken is the one project.apply gives the record_new it was taken for."""
        n, got = self.first, []
        for o in ops:
            if o['op'] == 'record_new':
                got.append('+%06X' % n)
                n += 1
            elif o['op'] == 'add' or (o['op'] == 'navmesh' and not (o.get('mesh') or {}).get('form')):
                n += 1
        if got[:len(self.taken)] != self.taken:
            bad = next(i for i, (a, b) in enumerate(zip(got, self.taken)) if a != b)
            raise ValueError('keys foretold wrong from the %dth record on (%s foretold, %s given)' % (bad + 1, self.taken[bad], got[bad]))


def _containers(gd, pr):
    """Every container the mod placed: [(cell, ref, base, base editor ID, place name, world key or None, (x, y, z))]."""
    ext = {gd.key(c): w for c, w in gd.ext_cells.items()}
    out = []
    for ck, c in pr.cells.items():
        name = ''
        rec = pr.records.get(ck)
        if isinstance(rec, dict):
            name = '%s %s' % (recordio.field(rec, 'EDID') or '', recordio.field(rec, 'FULL') or '')
        else:
            try:
                f = gd.from_key(ck)
                name = '%s %s' % (gd.edid(f) or '', (gd.fields(f).get('FULL') or b'').rstrip(b'\0').decode('cp1252', 'replace'))
            except Exception:
                pass
        w = ext.get(ck)
        if w is not None:
            name += ' ' + (gd.edid(w) or '')
        for rk, r in (c.get('refs') or {}).items():
            b, p = r.get('base'), r.get('p')
            if not b or not p or r.get('removed') or _tag(gd, pr, b) != 'CONT':
                continue
            out.append((ck, rk, b, _edid(gd, pr, b) or '', name, w, tuple(p[:3])))
    return out


def _main_world(gd, pr, conts):
    import collections
    n = collections.Counter(c[5] for c in conts if c[5] is not None)
    return n.most_common(1)[0][0] if n else None


def _find_spots(gd, pr, conts, start, world):
    """{unique: (container row, how it was found)}. Needs the game loaded as the editor loads it (server.load_game: the mod's
    source plugin's worlds), else every outside container looks like an inside one and the outdoor spots fall back."""
    import lootplace
    markers = lootplace._markers(gd, pr, world) if world is not None else {}
    used, got = set(), {}
    outside = [c for c in conts if c[5] == world]
    far = sorted(outside, key=lambda c: -math.hypot(c[6][0] - start[0], c[6][1] - start[1]))

    def pick(rows):
        rows = [c for c in rows if (c[0], c[1]) not in used and CONTAINER.search(c[3])]
        rows.sort(key=lambda c: (not BETTER.search(c[3]), c[3]))
        return rows[0] if rows else None
    bases = {}
    for ck, c in pr.cells.items():
        for rk, r in (c.get('refs') or {}).items():
            if r.get('base') and r.get('p') and not r.get('removed'):
                bases.setdefault(r['base'], []).append(tuple(r['p'][:3]))
    for name, rule in SPOTS:
        row, how = None, ''
        if 'with' in rule:
            if rule['with'] in got:
                got[name] = (got[rule['with']][0], 'with the ' + rule['with'])
            continue
        if 'place' in rule:
            rx = re.compile(rule['place'], re.I)
            rows = [c for c in conts if rx.search(c[4])]
            if rule.get('world') and any(c[5] is not None for c in rows):
                rows = [c for c in rows if c[5] is not None]
            row = pick(rows)
            how = 'in ' + rule['place'].split('|')[0] + (' (its own small world)' if row and row[5] is not None else '')
        elif 'near_marker' in rule:
            at = next((p for n, p in markers.items() if rule['near_marker'].lower() in n.lower()), None)
            if at:
                near = [c for c in outside if math.hypot(c[6][0] - at[0], c[6][1] - at[1]) < rule['reach']]
                row = pick(sorted(near, key=lambda c: -c[6][2]))           # (the highest: the nest is on the rim)
                how = 'by the %s marker' % rule['near_marker']
        elif 'near_base' in rule:
            rx = re.compile(rule['near_base'], re.I)
            spots = [p for b, ps in bases.items() if rx.search(_edid(gd, pr, b) or '') for p in ps]
            if spots:
                at = spots[0]
                near = [c for c in conts if math.dist(c[6], at) < rule['reach']]
                row = pick(sorted(near, key=lambda c: math.dist(c[6], at)))
                how = 'by the ' + rule['near_base'].strip('^$')
        elif 'north_wild' in rule:
            import northfolk
            settled = [p for b, ps in bases.items() if re.match(r'FOLabSettler|FOLabHuang', _edid(gd, pr, b) or '') for p in ps
                       if p[1] > northfolk.NORTH_Y] + [tuple(v) + (0.0,) for v in northfolk.TOWN_AT.values()]
            away = lambda c: min((math.hypot(c[6][0] - q[0], c[6][1] - q[1]) for q in settled), default=1e9)
            mine = [got[n][0][6] for n, r in SPOTS if 'north_wild' in r and n in got and got[n][0]]
            rows = [c for c in outside if c[6][1] > northfolk.NORTH_Y and away(c) > WILD_FROM
                    and all(math.dist(c[6][:2], q[:2]) > WILD_APART for q in mine)]
            row = pick(sorted(rows, key=away, reverse=True)[:8])
            how = 'the wild north: %d from the nearest Huang town or hall' % round(away(row)) if row else ''
            if not row and world is not None:   # (the north is new land: no find stands in its wild yet; one is laid there in ops)
                got[name] = (None, 'lay', settled)
                continue
        if not row:
            row = pick(far)
            how = 'FALLBACK: the farthest find from the start (its own spot not found)'
        if row:
            used.add((row[0], row[1]))
            got[name] = (row, how)
    return got


WILD_KIND = 'military'       # (what a find laid in the wild north is: a military footlocker or a gun cabinet, locked, band 2)
CONCEPT = 'docs\\waikiki-territory-1124\\who-holds-what-concept.png'     # (who holds what, the agreed concept: its colours)
WILD_COLOUR = (110, 120, 100)                                   # (its 'wild, no one holds it' grey, as drawn over the map)
HOLDER_COLOURS = [(226, 182, 92), (206, 76, 76), (226, 136, 66), (96, 160, 82), (82, 190, 180), (150, 110, 196), (110, 130, 210),
                  WILD_COLOUR]
EDGE_CELLS = 3               # (a wild find this many cells in from the world's edge at least: every cell round it is the world's)
NOBODY_NEAR = 1500.0         # (and no one, no creature and no map marker this near: nobody's camp, nobody's quest spot)


class _Concept:
    """The concept map read by colour at a world spot (its picture laid over the world's map square, as worldmap draws it).
    Returns None for every spot if the picture or PIL can't be had."""

    def __init__(self, gd, world):
        import os
        import worldmap
        self.ok = False
        try:
            from PIL import Image
            path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), CONCEPT)
            self.img = Image.open(path).convert('RGB')
        except Exception:
            return
        self.size = self.img.width
        self.x0, self.y0, self.n = worldmap._square(gd.grid(world))
        self.per = self.n * 4096.0 / self.size
        self.ok = True

    def wild(self, x, y, reach=6):
        if not self.ok:
            return None
        u, v = (x - self.x0 * 4096.0) / self.per, ((self.y0 + self.n) * 4096.0 - y) / self.per
        votes = [0] * len(HOLDER_COLOURS)
        for j in range(int(v) - reach, int(v) + reach + 1, 2):
            for i in range(int(u) - reach, int(u) + reach + 1, 2):
                if 0 <= i < self.size and 0 <= j < self.size:
                    c = self.img.getpixel((i, j))
                    d = [sum((c[k] - h[k]) ** 2 for k in range(3)) for h in HOLDER_COLOURS]
                    best = min(range(len(d)), key=d.__getitem__)
                    if d[best] < 55.0 ** 2:
                        votes[best] += 1
        return max(votes) > 0 and votes.index(max(votes)) == len(HOLDER_COLOURS) - 1


def _lay_wild(gd, pr, world, names, spots, start, K, key_of, out):
    """For each of `names` (uniques whose wild north find doesn't exist yet): a new find laid against a wreck, crate,
    tent or ruin in the north's wild, as the island's loot lays its finds (lootplace: seated, clear of doors, settlements
    and other finds), the remotest from any Huang place first, `WILD_APART` from each other; its container a copy of the
    game's with the unique in. Ops appended to `out`; returns {name: report row}; a name with no spot falls back."""
    if not names or world is None:
        return {}
    import lootplace
    import northfolk
    P = lootplace.Plan(gd, pr, world, 53)
    A = lootplace.Anchors(gd, pr, world)
    S = lootplace.Seat(gd, pr, world)
    S.feet = A.feet
    O = lootplace.Outside(P, A, S, start)
    settled = spots[names[0]][2]
    away = lambda a: min((math.hypot(a[0] - q[0], a[1] - q[1]) for q in settled), default=1e9)
    grid = gd.grid(world)
    inside = lambda x, y: all((int(x // 4096) + i, int(y // 4096) + j) in grid
                              for i in range(-EDGE_CELLS, EDGE_CELLS + 1) for j in range(-EDGE_CELLS, EDGE_CELLS + 1))
    busy = []                       # (people, creatures, map markers: somebody's camp or quest spot)
    for c in grid.values():
        for _rk, r in ((pr.cells.get(gd.key(c)) or {}).get('refs') or {}).items():
            if r.get('p') and not r.get('removed') and (r.get('marker') or _tag(gd, pr, r.get('base')) in ('NPC_', 'CREA', 'LVLN', 'LVLC')):
                busy.append(r['p'][:2])
    nobody = lambda a: all(math.hypot(a[0] - q[0], a[1] - q[1]) > NOBODY_NEAR for q in busy)
    concept = _Concept(gd, world)
    wild = lambda a: concept.wild(a[0], a[1]) is not False
    cands = [a for a in A.all if a[1] > northfolk.NORTH_Y and away(a) > WILD_FROM and inside(a[0], a[1]) and nobody(a) and wild(a)]
    cands.sort(key=lambda a: (not lootplace.WRECKS.search(a[6]), -away(a)))     # (wrecks and ruins first, then the remotest)
    done, got = [], {}
    for name in names:
        for a in cands:
            if any(math.hypot(a[0] - q[0], a[1] - q[1]) < WILD_APART for q in done):
                continue
            n0 = len(P.ops)
            op = O.put_by(a, WILD_KIND, 2, 'wild north')
            if not op:
                continue
            if any(o['op'] != 'add' for o in P.ops[n0:]):
                raise ValueError('laying a find made more than a find: the keys foretold would be wrong')
            items = [(key_of(name), 1)]
            if name in guns.GUNS:
                items.append((_rounds(gd, name), UNIQUE_ROUNDS))
            out.append({'op': 'record_new', 'record': holding(gd, pr, op['base'], 'FOLabUnique' + name.capitalize(), items),
                        'name': 'unique_' + name})
            out.append(dict(op, base='$unique_' + name))
            done.append((op['p'][0], op['p'][1]))
            got[name] = {'in': _edid(gd, pr, op['base']) + ' (laid new, against %s)' % a[6],
                         'place': 'the wild north (concept: %s; %d cells in from the edge or more)' % (
                             'wild' if concept.ok else 'map not read', EDGE_CELLS),
                         'at': [round(v) for v in op['p'][:3]], 'how': 'laid in the wild north: %d from the nearest Huang place' % round(away(a)),
                         'from start': round(math.dist(op['p'][:2], start[:2]))}
            break
        else:
            got[name] = {'in': '-', 'place': '-', 'at': [], 'how': 'FALLBACK: no spot in the wild north would take a find', 'from start': 0}
    return got


def ops(pr, gd):
    have = {recordio.field(r, 'EDID') for r in pr.records.values() if isinstance(r, dict)}
    K = _Keys(pr)
    out, files, rep = [], {}, {'made': [], 'skipped': [], 'island': {}, 'huang': {}, 'uniques': {}}
    weap = {}
    conts = _containers(gd, pr)
    start = tuple((pr.newgame or {}).get('p', [0, 0, 0])[:3])
    world = _main_world(gd, pr, conts)
    spots = _find_spots(gd, pr, conts, start, world)
    taken = {(v[0][0], v[0][1]) for v in spots.values() if v[0]}
    rep['world'] = gd.edid(world) if world is not None else None
    # the weapons
    for name in NEW_GUNS:
        if 'FOLabWeap' + name.upper() in have:
            rep['skipped'].append(name)
            continue
        m = guns.build(name)
        files.update(m['files'])
        fp = K.take()
        out.append({'op': 'record_new', 'record': guns.first_person(name, m)})
        weap[name] = K.take()
        out.append({'op': 'record_new', 'record': guns.weapon(gd, name, m, fp), 'name': 'gun_' + name})
        rep['made'].append(guns.GUNS[name][0])
    for name in NEW_BLADES:
        if 'FOLabWeap' + name.capitalize() in have:
            rep['skipped'].append(name)
            continue
        m = blades.build(name)
        files.update(m['files'])
        fp = K.take()
        out.append({'op': 'record_new', 'record': clubs.first_person(name, m)})
        weap[name] = K.take()
        out.append({'op': 'record_new', 'record': clubs.weapon(gd, name, m, fp), 'name': 'blade_' + name})
        rep['made'].append(blades.BLADES[name][0])

    def key_of(name):
        if name in weap:
            return weap[name]
        e = 'FOLabWeap' + (name.upper() if name in guns.GUNS else name.capitalize())
        return next(k for k, r in pr.records.items() if isinstance(r, dict) and recordio.field(r, 'EDID') == e)

    by_edid = {recordio.field(r, 'EDID'): k for k, r in pr.records.items() if isinstance(r, dict)}
    # the common guns in the island's loot
    lists = {}
    for edid, (names, none) in ISLAND.items():
        if edid in have:
            raise ValueError('in the mod already: ' + edid)
        lists[edid] = K.take()
        out.append({'op': 'record_new', 'record': guns._lvli(edid, none, [(key_of(n), 1) for n in names])})
    rounds = {}
    for n in ISLAND['FOLabGunsIslandCabinet'][0]:
        rounds[_rounds(gd, n)] = ISLAND_ROUNDS
    ammo = K.take()
    out.append({'op': 'record_new', 'record': guns._lvli('FOLabGunsIslandAmmo', ISLAND_AMMO_NONE, sorted(rounds.items()))})
    for game, lst in ISLAND_IN.items():
        k = K.take()
        out.append({'op': 'record_new', 'record': holding(gd, pr, gd.key(clubs._game(gd, game, 'CONT')), 'FOLab' + game + 'Island',
                                                          [(lists[lst], 1), (ammo, 1)])})
        n = 0
        for ck, rk, b, e, _nm, _w, _p in conts:
            if e == game and (ck, rk) not in taken:
                out.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': k})
                n += 1
        rep['island'][game] = n
    # the Huang's
    if 'FOLabGunsHuang' in by_edid:
        rec, n = _with_entries(pr.records[by_edid['FOLabGunsHuang']], [(key_of(x), 1) for x in HUANG_ADD])
        out.append({'op': 'record', 'key': by_edid['FOLabGunsHuang'], 'record': rec})
        rep['huang']['guns added'] = n
    if 'FOLabGunsHuangAmmo' in by_edid:
        want = {}
        for x in HUANG_ADD:
            r = _rounds(gd, x)
            want[r] = max(want.get(r, 0), HUANG_AMMO[x])
        rec, n = _with_entries(pr.records[by_edid['FOLabGunsHuangAmmo']], sorted(want.items()))
        out.append({'op': 'record', 'key': by_edid['FOLabGunsHuangAmmo'], 'record': rec})
        rep['huang']['rounds added'] = n
    if 'FOLabBladesHuang' in by_edid:
        rec, n = _with_entries(pr.records[by_edid['FOLabBladesHuang']], [(key_of(x), 1) for x in HUANG_BLADES_ADD])
        out.append({'op': 'record', 'key': by_edid['FOLabBladesHuang'], 'record': rec})
        rep['huang']['blades added'] = n
    if TRADER_CHEST in by_edid:
        import api_characters as ac
        import factionfolk as ff
        import struct
        rec = copy.deepcopy(pr.records[by_edid[TRADER_CHEST]])
        for name, n, r in TRADER_ADD:
            for k, c in ((key_of(name), n), (_rounds(gd, name), r)):
                sub = ff._sub('CONT', 'CNTO', struct.pack('<Ii', 0, c))
                ff._set_link(sub, k)
                ac.insert(rec, sub)
        out.append({'op': 'record', 'key': by_edid[TRADER_CHEST], 'record': rec})
        rep['huang']['Shangren sells'] = [guns.GUNS[x][0] for x, _n, _r in TRADER_ADD]
    if world is not None:
        import northfolk
        P, cnt = blades.huang_finds(gd, pr, world, area=lambda x, y: y > northfolk.NORTH_Y)
        theirs = {}
        for o in P.ops:
            if o['op'] == 'record_new':
                raise ValueError('a store step made a record: the keys foretold would be wrong')
            if o['op'] == 'add':
                e = _edid(gd, pr, o['base']) or ''
                if 'FOLab' + e + 'Huang' in by_edid:
                    o = dict(o, base=by_edid['FOLab' + e + 'Huang'])
                    theirs[e] = theirs.get(e, 0) + 1
            out.append(o)
        rep['huang']['north stores'] = {'laid': sum(1 for o in P.ops if o['op'] == 'add'), 'the Huang\'s own': theirs,
                                        'by building': {k: v for k, v in cnt.items() if k != 'tried'}}
    # the uniques, one of each
    laid = _lay_wild(gd, pr, world, [n for n, v in spots.items() if v[0] is None], spots, start, K, key_of, out)
    for name, v in laid.items():
        rep['uniques'][name] = v
    at = {}
    for name, v in spots.items():
        row, how = v[0], v[1]
        if row is None:
            continue
        at.setdefault((row[0], row[1]), (row, []))[1].append((name, how))
    for (ck, rk), (row, names) in at.items():
        items = []
        for name, _how in names:
            items.append((key_of(name), 1))
            if name in guns.GUNS:
                items.append((_rounds(gd, name), UNIQUE_ROUNDS))
        e = 'FOLabUnique' + ''.join(n.capitalize() for n, _h in names)
        out.append({'op': 'record_new', 'record': holding(gd, pr, row[2], e, items), 'name': e})
        out.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': '$' + e})
        for name, how in names:
            rep['uniques'][name] = {'in': row[3], 'place': row[4].strip(), 'at': [round(v) for v in row[6]], 'how': how,
                                    'from start': round(math.dist(row[6][:2], start[:2]))}
    K.check(out)
    return out, files, rep


def repair(pr, gd):
    """Ops putting right what the first apply (24 Nov 2026 18:40) left: placed refs whose base is a key no record has, where
    a FOLabUnique* container of the mod's own was meant (the keys were foretold before the north stores' finds took theirs).
    Each such ref goes to the FOLabUnique* record that was made for it: they were made in the order the keys were foretold,
    so the n-th missing key (sorted) is the n-th FOLabUnique* record (sorted). Returns (ops, [(cell, ref, old base, new base,
    editor ID)]); raises if the counts differ or a record doesn't hold a FOLab weapon."""
    have = set(pr.records)
    uniques = sorted(k for k, r in pr.records.items() if isinstance(r, dict) and (recordio.field(r, 'EDID') or '').startswith('FOLabUnique'))
    lost = {}
    for ck, c in pr.cells.items():
        for rk, r in ((c or {}).get('refs') or {}).items():
            b = isinstance(r, dict) and r.get('base')
            if isinstance(b, str) and b.startswith('+') and b not in have and not r.get('removed'):
                lost.setdefault(b, []).append((ck, rk))
    missing = sorted(lost)
    if len(missing) != len(uniques):
        raise ValueError('%d refs\' bases missing (%s) but %d FOLabUnique records' % (len(missing), missing, len(uniques)))
    ops, rows = [], []
    for old, new in zip(missing, uniques):
        if len(lost[old]) != 1:
            raise ValueError('%s is the base of %d refs: one was meant' % (old, len(lost[old])))
        ck, rk = lost[old][0]
        ops.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': new})
        rows.append((ck, rk, old, new, recordio.field(pr.records[new], 'EDID')))
    return ops, rows
