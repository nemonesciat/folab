"""Up the valleys (the user, 26 Nov 2026: "we need things to do going up the valleys as well. Hints about treasures to be
found or buildings to be looted."). Two parts, one Undo ("Up the valleys"):

- **Finds along the valley ways** (`AREAS`, `FINDS`): bonusfinds' finds and sense rules, only on ground at least `MIN_Z`
  up each valley, worth more the higher they stand (`climb`: a band up past `CLIMB[0]`, two past `CLIMB[1]`, over
  lootplace's band by distance). Mānoa, Pālolo, Nuʻuanu, the Kalihi uplands; the Waimānalo, Kailua and Kāneʻohe
  valleys; the ridges' towers (bonusfinds' tower tops).
- **Buildings worth looting** (`buildings`): `MOST` of the places of the mod's own whose way in stands up a valley (its
  door's ground over `MIN_Z`), the highest first, `APART` from each other, none with anyone in it (the world at rest), none
  of the named places (`NOT_PLACES`). Each is stocked against its walls where its navmesh ends (lootplace's way) with a
  locked strongbox, and a safe or a weapon locker (`STOCK`), locked by band.

The strongbox, safe and weapon locker are the game's footlocker, safe and locker cabinet made closed by closedswap.close
(their open edges drawn from behind; the files go under meshes\\folab\\closed\\ as closedswap puts them), on records of the
mod's own copied from the game container whose contents they keep (`CLOSED`).

    plan(gd, pr, world, seed)   {'ops', 'files', 'rows', 'buildings', 'report', ...}: nothing applied or written
"""
import collections
import copy
import math
import random
import re

import bonusfinds
import closedswap
import lootplace
import recordio
import townbuild

LABEL = 'Up the valleys'
AREAS = {
    'manoa': ('Manoa valley', (-80000, 15000, -50000, 72000), ('The Great Hive', 'The Heights'), 4000),
    'palolo': ('Palolo valley', (-52000, 0, -26000, 50000), ('The Holdouts',), 3000),
    'nuuanu': ("Nu'uanu valley", (-110000, 60000, -40000, 118000), ('The Great Hive', 'Pali Checkpoint'), 3000),
    'kalihi': ('The Kalihi uplands', (-160000, 50000, -105000, 135000), ('Alewa Fort',), 3000),
    'waimanalo': ('Waimanalo valley', (68000, 40000, 125000, 90000), ('Hale Malia Terraces', 'Moana Kai'), 3000),
    'kailua': ('Kailua valleys', (-5000, 118000, 50000, 165000), ('Kailua',), 5000),
    'kaneohe': ("Kane'ohe valleys", (-105000, 150000, -35000, 205000), ("Kane'ohe",), 5000),
}
# speech-science's Up the valleys quests (people, clues, caches), not placed yet when this was planned (26 Nov): kept off
AVOID = [(-83732, -16219), (-106339, 54429), (-56065, -6882), (-53932, 11448), (73030, 77280), (52000, 64000),
         (-42892, 12030), (-122600, 56500), (54139, 106266), (-59261, 44266), (-35261, 24966), (-118701, 67473), (48089, 111714)]
MIN_Z = {'manoa': 900, 'palolo': 900, 'nuuanu': 1500, 'kalihi': 1200, 'waimanalo': 700, 'kailua': 500, 'kaneohe': 700}
CLIMB = (3000.0, 7000.0)
ROUTE = 4000.0


def climb(g):
    return (g >= CLIMB[0]) + (g >= CLIMB[1])


FINDS = {
    'manoa': [('stash', 0, 'A walker left a tin where the valley road starts to climb.'),
              ('note', 0, ("Note to the Bamboo Wall", "We went up past the falls to wait out the catchers.\nThe medicine's hidden {hint}.\nCome up if you can.\n- Malia")),
              ('medicine', 0, "Malia's medicine, hidden for whoever came after."),
              ('food', 0, 'A crate left for the climb, under the trees.'),
              ('book', 1, 'A lockbox carried up the valley and hidden.'),
              ('military', 1, 'A lockbox high in the valley, out of the court\'s reach.')],
    'palolo': [('stash', 0, 'A tin by the valley road, below the Holdouts.'),
               ('ammo', 1, 'Spare rounds left by someone watching the road up to Palolo.'),
               ('note', 1, ("Palolo Lookout's Note", "Relief comes Thursdays. Don't drink the stream water.\nThe good box is {hint}.\n- the Palolo watch")),
               ('military', 1, "The watch's good box."),
               ('lookout', 2, 'A lockbox on a tower over the valley.')],
    'nuuanu': [('stash', 1, 'A traveller on the old Pali road left a tin.'),
               ('note', 1, ("Note on the Pali Road", "Don't follow the singing up the road at night. It isn't anyone you know.\nI left what I couldn't carry {hint}.\n- K.")),
               ('ammo', 1, "K.'s rounds, left on the Pali road."),
               ('medicine', 2, 'A medicine tin, high on the old Pali road.'),
               ('book', 2, 'A lockbox hidden off the Pali road.'),
               ('lookout', 2, 'A lockbox up a tower on the ridge.')],
    'kalihi': [('stash', 1, 'A tin up the Kalihi road, where the houses stop.'),
               ('food', 1, 'Field crates from the upland gardens.'),
               ('military', 2, "A wall scout's box, kept back from the fort."),
               ('book', 2, 'A lockbox hidden up the Kalihi valley.'),
               ('lookout', 2, 'A lockbox on a ridge tower over Kalihi.')],
    'waimanalo': [('stash', 0, 'A field hand hid a tin up the valley.'),
                  ('food', 0, 'A crate of maize meal, put by up the valley.'),
                  ('medicine', 1, 'A medicine tin by the path into the hills.'),
                  ('military', 1, 'A pirate raider\'s box, hidden up the valley after a raid.')],
    'kailua': [('stash', 1, 'A tin up the Maunawili road.'),
               ('ammo', 1, 'A box left by someone watching the valley road.'),
               ('book', 2, 'A lockbox left behind when the valley head emptied.'),
               ('lookout', 2, 'A lockbox up a tower over the valley.')],
    'kaneohe': [('stash', 1, "A tin up the valley road above Kane'ohe."),
                ('food', 1, 'A crate from the upland farms.'),
                ('medicine', 2, 'A medicine tin at the valley head.'),
                ('military', 2, 'A lockbox high in the valley.')],
}

# the closed containers: (the game's container whose record and contents they copy, its model, name)
CLOSED = {'strongbox': (('Footlocker01HouseholdNV', 'Footlocker01MilitaryNV', 'Footlocker01MilitaryNV'), 'clutter\\footlocker\\footlocker01.nif', 'Strongbox'),
          'safe': (('GenericSafe01', 'GenericSafe01', 'GenericSafe01'), 'clutter\\security\\genericsafe01.nif', 'Safe'),
          'locker': (('LootGunCabinetNVGunsLocked', 'LootGunCabinetNVGunsLocked', 'LootGunCabinetNVGunsLocked'), 'clutter\\lockercabinet01.nif', 'Weapon Locker')}
LOCK = {'strongbox': (25, 50, 75), 'safe': (50, 75, 100), 'locker': (50, 50, 75)}
STOCK = (['strongbox', 'safe'], ['strongbox', 'locker'])      # (alternately)
MOST, FEWEST = 10, 6
APART = 4000.0
NOT_PLACES = re.compile(r'vault|palms|hotel|moana|royal|kilauea|missouri|flotilla|hive|pele|cave|palace|freighter|natatorium|'
                        r'lobby|floor|suite|penthouse|ship|tower|casino|court|temple|shrine|church|mission|kyokai|bentenshu|jinja|hongwanji', re.I)
ACTORS = ('NPC_', 'CREA', 'LVLN', 'LVLC', 'ACHR', 'ACRE')
WALL_GAP = lootplace.WALL_GAP
DOOR_CLEAR = lootplace.DOOR_CLEAR


class Closed:
    """The closed containers' records and files."""

    def __init__(self, gd):
        self.gd, self.ops, self.files, self.made, self.boxes = gd, [], {}, {}, {}

    def form(self, edid):
        return bonusfinds._game_form(self.gd, edid, ('CONT',))

    def base(self, kind, band):
        like, model, name = CLOSED[kind]
        edid = 'FOLabValley%s%d' % (kind.capitalize(), band)
        if edid in self.made:
            return self.made[edid]
        path = closedswap.closed_path(model)
        if path not in self.files:
            data, _info = closedswap.close(self.gd.read_file('meshes\\' + model))
            self.files['meshes\\' + path] = data
        rec = recordio.load(self.gd, self.form(like[band]))
        rec['src'] = ''
        rec['subs'] = [dict(s) for s in rec['subs'] if s['tag'] != 'MODT']
        recordio.set_field(rec, 'EDID', edid)
        recordio.set_field(rec, 'MODL', path)
        if any(s['tag'] == 'FULL' for s in rec['subs']):
            recordio.set_field(rec, 'FULL', name)
        self.ops.append({'op': 'record_new', 'record': rec, 'name': edid})
        self.made[edid] = '$' + edid
        self.boxes['$' + edid] = townbuild.obnd(self.gd, self.gd.key(self.form(like[band])))
        return self.made[edid]


def _places(gd, pr):
    """{place key: (name, where its way in stands outside (x, y, z))} for the mod's own places with a way in from outside."""
    names = {}
    for k, rec in pr.records.items():
        if k.startswith('+') and rec.get('type') == 'CELL' and k in pr.cells:
            names[k] = recordio.field(rec, 'FULL') or recordio.field(rec, 'EDID') or ''
    door_place = {rk: ck for ck in names for rk in (pr.cells.get(ck) or {}).get('refs', {})}
    out = {}
    for ck, c in pr.cells.items():
        if ck.startswith('+'):
            continue
        for rk, r in c.get('refs', {}).items():
            t = r.get('tel')
            if t and t.get('door') in door_place and r.get('p') and not r.get('removed'):
                out.setdefault(door_place[t['door']], (names[door_place[t['door']]], tuple(r['p'][:3])))
    return out


def _empty_of_people(gd, pr, ck):
    for r in (pr.cells.get(ck) or {}).get('refs', {}).values():
        if r.get('removed') or not r.get('base'):
            continue
        if lootplace._base_type(gd, pr, r['base']) in ACTORS:
            return False
    return True


def stock(gd, pr, C, ck, kinds, band, rng):
    """lootplace.Inside.walls' way, with the closed containers: each kind against a wall where the place's navmesh ends,
    off its doorways, on its floor. Returns [(kind, op)]."""
    nav = pr.navmesh.get(ck)
    if not nav or not nav.get('tris'):
        return []
    V, T = nav['verts'], nav['tris']
    door_tris = {d[1] for d in nav.get('doors') or ()}
    S = lootplace.Seat(gd, pr, None)
    S.solids.load_round([ck])
    doors, feet = [], []
    for rk, r in (pr.cells.get(ck) or {}).get('refs', {}).items():
        if not r.get('p') or not r.get('base') or r.get('removed'):
            continue
        if r.get('tel') or lootplace._base_type(gd, pr, r['base']) == 'DOOR':
            doors.append(r['p'][:2])
        box = townbuild.obnd(gd, r['base']) if not r['base'].startswith('+') else None
        s = float(r.get('s') or 1.0)
        if box and max(box[3] - box[0], box[4] - box[1]) * s < 300 and (box[5] - box[2]) * s < 230:
            p = r['p']
            feet.append((ck, rk, townbuild._foot([v * s for v in box], p[5] if len(p) > 5 else 0.0, p), p[2] + box[2] * s, p[2] + box[5] * s))
    S.feet = lambda fp: feet
    edges = []
    for ti, t in enumerate(T):
        if ti in door_tris:
            continue
        for e in range(3):
            if t[3 + e] != 0xFFFF:
                continue
            a, b = V[t[e]], V[t[(e + 1) % 3]]
            c = V[t[(e + 2) % 3]]
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            if ln < 90:
                continue
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            nx, ny = -(b[1] - a[1]) / ln, (b[0] - a[0]) / ln
            if nx * (c[0] - mx) + ny * (c[1] - my) < 0:
                nx, ny = -nx, -ny
            edges.append((ln, mx, my, (a[2] + b[2]) / 2, nx, ny))
    edges.sort(key=lambda e: -e[0])
    edges = edges[:60]
    rng.shuffle(edges)
    got = []
    for k in kinds:
        base = C.base(k, band)
        fb = C.boxes[base]
        front = lootplace.front_of(gd, CLOSED[k][1])
        back = lootplace.back_reach(fb, front) + WALL_GAP
        r = max(fb[3] - fb[0], fb[4] - fb[1]) / 2
        for ln, mx, my, mz, nx, ny in edges:
            x, y = mx + nx * back, my + ny * back
            if any(math.hypot(x - d[0], y - d[1]) < DOOR_CLEAR for d in doors) or not S.free(x, y, r):
                continue
            p = S.at(x, y, lootplace._face(nx, ny, front), fb, mz, outside=False)
            if p is None:
                continue
            op = {'op': 'add', 'cell': ck, 'base': base, 'p': p, 's': 1.0,
                  'extra': {'props': {'lock': {'level': LOCK[k][band], 'key': '', 'leveled': False}}}}
            got.append((k, op))
            S.take(x, y, r)
            break
    return got


def buildings(gd, pr, world, C, seed=27):
    """The valley buildings to loot: [(place key, name, way in (x, y, z), area, [(kind, op)])]."""
    rng = random.Random(seed * 31 + 5)
    import roadgen
    G = roadgen.Ground(gd, pr, world)
    marks = lootplace._markers(gd, pr, world)
    start = tuple((pr.newgame or {}).get('p', [0, 0])[:2])
    reach = lootplace.farthest(gd, world, start)
    cands = []
    for ck, (name, at) in _places(gd, pr).items():
        if NOT_PLACES.search(name or ''):
            continue
        for area, (title, (x0, y0, x1, y1), away, away_r) in AREAS.items():
            if not (x0 <= at[0] <= x1 and y0 <= at[1] <= y1):
                continue
            g = G.at(at[0], at[1])
            if g is None or g < MIN_Z[area]:
                continue
            if any(math.hypot(at[0] - marks[n][0], at[1] - marks[n][1]) < away_r for n in away if n in marks):
                continue
            if any(math.hypot(at[0] - q[0], at[1] - q[1]) < 1500 for q in AVOID) or 'ranger' in (name or '').lower():
                continue                            # (speech-science's quest spots; its clue is in the Manoa ranger post)
            cands.append((-g, ck, name, at, area))
            break
    cands.sort()
    chosen = []
    for _g, ck, name, at, area in cands:
        if len(chosen) >= MOST:
            break
        if any(math.hypot(at[0] - c[2][0], at[1] - c[2][1]) < APART for c in chosen):
            continue
        if not _empty_of_people(gd, pr, ck):
            continue
        band = max(0, min(2, lootplace.band_by_distance(math.hypot(at[0] - start[0], at[1] - start[1]), reach) + climb(-_g)))
        kinds = STOCK[len(chosen) % len(STOCK)]
        got = stock(gd, pr, C, ck, kinds, band, rng)
        if not got:
            continue
        chosen.append((ck, name, at, area, got, band))
    return chosen


def plan(gd, pr, world, seed=29, progress=None):
    keep, bonusfinds.ROUTE = bonusfinds.ROUTE, ROUTE    # (valley heads and ridges lie further from a road or trail post)
    try:
        P = bonusfinds.plan(gd, pr, world, seed=seed, progress=progress, areas=AREAS, finds=FINDS, climb=climb, min_z=MIN_Z, prefix='FOLabValley', avoid=AVOID)
    finally:
        bonusfinds.ROUTE = keep
    C = Closed(gd)
    B = buildings(gd, pr, world, C)
    ops = list(P['ops'])
    rows = list(P['rows'])
    blist = []
    for ck, name, at, area, got, band in B:
        for k, op in got:
            ops.append(op)
        blist.append({'place': name, 'cell': ck, 'area': area, 'door': [round(v) for v in at], 'band': band,
                      'stock': ['%s (lock %d)' % (CLOSED[k][2], op['extra']['props']['lock']['level']) for k, op in got]})
    rep = dict(P['report'])
    rep['buildings'] = len(blist)
    rep['building finds'] = sum(len(b['stock']) for b in blist)
    return {'ops': C.ops + ops, 'files': C.files, 'rows': rows, 'buildings': blist, 'hints': P['hints'], 'records': P['records'] + sorted(C.made),
            'report': rep}
