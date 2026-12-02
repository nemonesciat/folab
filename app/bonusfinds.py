"""Little bonuses to find along the ways the player walks (the user, 26 Nov 2026: "make the map interesting where the
player will walk. Little bonuses to find"; docs/waikiki-weak-spots-1126.md, weak spots 2-6).

Each area (`AREAS`) gets its list of finds (`FINDS`), each with its reason: a stash tin by the road, a food crate where a
camp was, a medicine tin, a locked lockbox, a lockbox holding a skill book, a cache with a note telling who left it and why
(some notes point to another find of the area: `hint`), a lockbox on a tower's top that has none, a bag under the old
freeway's deck. What is in each comes by lootplace's bands (one up for the hard ones, `up`).

Models: only closed ones (`tests/test_bonusfinds.py` measures each): the game's ammo box (`TIN`) carries every tin and
lockbox (records of the mod's own: the model and lock of the game's, the contents of the game container the find is
like, `LIKE`), the Lonesome Road military crate for food (`CRATE`), the paper note (`NOTE_FROM`), the magazines. The
skill books' own models are open, so a book goes inside its lockbox, never loose.

Where (`Spots`): against lootplace's anchors (wrecks, crates, tents, junk...) standing on the land, along a way: within
`ROUTE` of a road piece or a crest-trail post but not nearer than `ROAD_CLEAR` / `TRAIL_CLEAR`; clear of doors and their
arrivals (`DOOR_CLEAR`), map markers and named refs (`MARKER_CLEAR`), climbable things (`CLIMB_CLEAR`, climbclear's),
buildings by their outline (`BUILDING_CLEAR`), other finds (`FIND_CLEAR`) and each other (`APART`); on a navmesh
(`on_mesh`); seated by lootplace's `Seat` (level, nothing under it but what it rests on), plants under it taken out.

    plan(gd, pr, world, seed)   {'ops', 'rows', 'report', 'hints', 'records'}: nothing applied
"""
import collections
import copy
import math
import random
import re

import climbclear
import lootplace
import lookouts
import recordio
import roadgen
import settleup
import townbuild

LABEL = 'Little bonuses along the ways'
# (name, x0, y0, x1, y1, away from: markers whose towns the finds keep off, how far)
AREAS = {
    2: ('Manoa, Palolo and Kaimuki', (-96000, -24000, -30000, 42000), (), 0),
    3: ("Diamond Head and Kapi'olani", (-94000, -62000, -32000, -26000), (), 0),
    4: ('The eastern ridges', (70000, -3000, 132000, 34000), (), 0),
    5: ('The north-west', (-160000, 45000, -30000, 185000), ('The Great Hive',), 4000),
    6: ("Kailua and Kane'ohe, outside the towns", (-95000, 120000, 62000, 215000), ('Kailua', "Kane'ohe", 'The An Palace'), 5000),
}
KEEP_OFF = {'The An Palace': 15000.0}   # (further than the area's own: the palace's walled grounds on Mokapu)
ROUTE = 2400.0                  # (a find this near a road piece or a trail post: on a way the player walks)
ROAD_CLEAR, TRAIL_CLEAR = 700.0, 700.0
DOOR_CLEAR = 1000.0
MARKER_CLEAR = 1200.0
CLIMB_CLEAR = 800.0
BUILDING_CLEAR = 800.0
BUILDING_TALL, BUILDING_WIDE = 300.0, 500.0      # (a thing this tall and this wide counts as a building)
FIND_CLEAR = 900.0              # (from the mod's containers already placed)
APART = 2500.0                  # (the area's finds apart; `APART_IN` for the city's tight areas)
APART_IN = {2: 1800.0, 3: 1500.0}
HINT_NEAR = 10000.0             # (the find a note points to lies this near the note)
ROOF_UP = lootplace.ROOF_UP
MESH_UP = 90.0                  # (a navmesh this near under the find's foot,
MESH_REACH = 140.0              # or this near round it: a find beside a wreck stands where the navmesh stops short of it)
NATURAL = re.compile(r'palm|tree|banyan|monkeypod|ironwood|koa|kukui|lavarock|lava_rock|rocklava|boulder|basalt', re.I)
NOT_NATURAL = re.compile(r'far|lod|treefern|stump|log', re.I)
TRUNK = [-30.0, -30.0, 0.0, 30.0, 30.0, 200.0]   # (a tree's foot: its bounds are its crown)
GROUND = True                   # (open ground spots with nothing by them: only once no anchor, tree or rock will do)
GROUND_RINGS = (900.0, 1300.0, 1800.0)
GROUND_EVERY = 4
TOWER_CLEAR = 1000.0            # (a tower top with a container this near, up top, has its find already: a court
                                # lookout's hut stands up to ~900 off its foot)

TIN = 'LootAmmoBoxGenericNV'                # (the ammo box's model: closed)
LOCKBOX = 'LootAmmoBoxGenericLockNV'
CRATE = 'VLootFoodWoodenCrateGen02'          # (the Lonesome Road military crate: closed)
NOTE_FROM = 'VOVNVAndyScabbNote01'           # (a paper note, Clutter\Junk\Paper01: closed)
# what each tin is like inside: the game container whose contents it takes, by band
LIKE = {
    'stash': ('NVDuffleBagRandomLoot', 'NVDuffleBagRandomLoot', 'Footlocker01HouseholdNV'),
    'medicine': ('Footlocker01Hospital', 'Footlocker01Hospital', 'Footlocker01Drugs'),
    'ammo': ('LootAmmoBoxGenericNV', 'LootAmmoBoxGenericLockNV', 'LootAmmoBox5mmBigLock'),
    'military': ('Footlocker01MilitaryNV', 'Footlocker01MilitaryNV', 'Footlocker01MilitaryNV'),
}
NAMES = {'stash': 'Stash Tin', 'medicine': 'Medicine Tin', 'ammo': 'Ammo Box', 'military': 'Lockbox', 'book': 'Lockbox',
         'note': 'Stash Tin', 'lookout': 'Lockbox', 'bridge': 'Stash Tin'}
LOCKS = (None, 25, 50)          # (a locked kind's lock by band)
MAGAZINES = ['MagazineNVRepair', 'MagazineNVMedicine', 'MagazineNVSurvival', 'MagazineNVGuns', 'MagazineNVSneak',
             'MagazineNVBarter', 'MagazineNVLockpick', 'MagazineNVScience', 'MagazineNVSpeech', 'MagazineNVExplosives',
             'MagazineNVMeleeWeapons', 'MagazineNVUnarmed', 'MagazineNVEnergyWeapons', 'MagazineNVCritical']
BOOKS = ['BookSkillSurvival', 'BookSkillRepair', 'BookSkillMedicine', 'BookSkillLockpicking', 'BookSkillSneak',
         'BookSkillScience', 'BookSkillSpeech', 'BookSkillBarter', 'BookSkillGuns', 'BookSkillExplosives', 'BookSkillMelee',
         'BookSkillUnarmed', 'BookSkillEnergyWeapons']
MAG_ON = 0.5                    # (of stashes with a magazine on the lid)
PIN_BOOKS = {}                  # (area: the skill book a pinned book lockbox holds, when it must be a given one)

# what each area holds: (kind, up a band, words). kind: stash, medicine, ammo, military, book, food, note, lookout, bridge.
# A note's words are the note; '{hint}' in it is filled with where the next find of the area lies.
FINDS = {
    2: [('stash', 0, 'A traveller hid a tin by the road and never came back for it.'),
        ('medicine', 0, "Someone kept a medicine tin here for the walk up to Palolo."),
        ('note', 0, ("Note to Lani",
                     "If this finds you, Lani, I went up the valley before tribute day.\n"
                     "The catchers were asking about us. Took what I could carry.\n"
                     "The rest is yours. There's more hidden {hint}.\n- Kekoa")),
        ('stash', 0, "Kekoa's second tin, the one his note tells of."),
        ('food', 0, 'A camp ate here once; their crate is still half full.'),
        ('ammo', 1, "Raiders from Maunalani dropped a box on the way down and didn't come back for it."),
        ('book', 1, "A Manoa teacher's lockbox, carried out of the old school."),
        ('bridge', 0, 'Beside the broken freeway, where the walkers shelter from the rain.'),
        ('lookout', 1, 'The watch on the tower keeps a lockbox and forgets to lock the ladder.'),
        ('military', 1, "A court runner's box, kept back from the Kahuna's tribute.")],
    3: [('stash', 0, 'Somebody stashed a tin by the park road.'),
        ('note', 0, ("Park Keeper's Note",
                     "To whoever minds the park after me:\n"
                     "the Shell floods when the big storms come. I moved the stores up.\n"
                     "Look {hint}.\n- Old Makoa, keeper of Kapiolani")),
        ('food', 0, "Old Makoa's stores, moved up out of the flood."),
        ('medicine', 0, 'A surfers\' medicine tin, for cuts off the reef.'),
        ('ammo', 1, 'Pirates watching the Aquarium road left a box.'),
        ('book', 1, "A lockbox from the Aquarium's offices, carried off and dropped."),
        ('stash', 0, 'A fisher keeps a tin by the path down to the water.'),
        ('lookout', 1, 'A lockbox up a lookout over the park.'),
        ('military', 2, "Battery Randolph's old stores, carried off by someone who meant to come back.")],
    4: [('note', 0, ("Settler's Note",
                     "Brother,\nthe watchtower can't feed us all through the dry months.\n"
                     "I've hidden food {hint}.\n"
                     "Don't tell the Kamiloiki lot.\n- Ruth")),
        ('food', 0, "Ruth's food, put by where the ridge trail turns."),
        ('stash', 0, 'A climber left a tin on the way up.'),
        ('medicine', 1, "Antivenom and stimpaks, kept by someone who knew the Vespids."),
        ('ammo', 1, 'Hahaione raiders keep a box out on the ridge path.'),
        ('book', 2, "A scout's lockbox, hidden off the valley road."),
        ('lookout', 1, 'A lockbox on a tower over the valleys.'),
        ('stash', 0, 'Somebody from Mariner\'s Cove hid a tin up the valley road.'),
        ('military', 2, "A Holdout scout's box, far from home.")],
    5: [('note', 1, ("Checkpoint Runner's Note",
                     "The Likelike post won't take court kala any more.\n"
                     "I'm going over the Pali instead. Left the spare rounds {hint}.\n"
                     "If I'm not back by the new moon, they're yours.\n- J. Tanaka")),
        ('ammo', 1, "J. Tanaka's spare rounds."),
        ('stash', 1, 'A tin by the old highway, where the climb to the checkpoints starts.'),
        ('medicine', 1, 'Someone kept a medicine tin for the long climb to the Heights.'),
        ('food', 0, 'A crate left by people walking up out of Kalihi.'),
        ('book', 2, "A Heights family's lockbox, dropped on the way to the Vault that wouldn't take them."),
        ('military', 2, 'A guard\'s box from the checkpoints, hidden off the road.'),
        ('lookout', 2, 'A lockbox up a tower near the checkpoints.'),
        ('stash', 2, 'A Vault buyer dropped a tin up the Pali road.'),
        ('bridge', 1, 'Under the freeway, out of the wind.')],
    6: [('stash', 1, 'A trader on the way to the Huang towns hid a tin.'),
        ('note', 1, ("Trader's Note",
                     "Huang patrols search every pack at the gate. Tongbao only, they say.\n"
                     "Kept my kala and the good tins out here, {hint}.\n- Moke")),
        ('ammo', 1, "Moke's good tins."),
        ('food', 1, 'Field hands from the plantations left a crate by the road.'),
        ('medicine', 1, 'A medicine tin hidden off the road to Kailua.'),
        ('book', 2, "A lockbox somebody carried away from Kane'ohe and hid."),
        ('military', 2, "A pirate raider's box, hidden when the Shouwei came."),
        ('stash', 1, 'A tin under the trees, out of the patrols\' sight.'),
        ('lookout', 2, 'A lockbox up a tower outside the towns.')],
}


def _game_form(gd, edid, tags):
    best = None
    for f, (_i, r) in gd.forms.items():
        if r.tag in tags and gd.edid(f) == edid and (best is None or f >> 24 < best >> 24):
            best = f
    return best


def _box(gd, pr, key):
    o = townbuild.obnd(gd, key) if not key.startswith('+') else None
    if o is None and key.startswith('+'):
        o = climbclear.box_of(gd, pr, key)
    return o


class Records:
    """The records of the mod's own this needs: tins and lockboxes by kind and band, the notes."""

    def __init__(self, gd, prefix='FOLabBonus'):
        self.gd, self.prefix = gd, prefix
        self.ops, self.made = [], {}
        self.forms = {}

    def form(self, edid, tags=('CONT', 'BOOK', 'ALCH', 'NOTE', 'MISC', 'KEYM', 'STAT', 'FURN')):
        if edid not in self.forms:
            self.forms[edid] = _game_form(self.gd, edid, tags)
        return self.forms[edid]

    def key(self, edid):
        f = self.form(edid)
        return self.gd.key(f) if f is not None else None

    def tin(self, kind, band, lock, book=None):
        """'$name' of a tin (or lockbox) holding what `LIKE` says for its kind and band, and a skill book if given."""
        like = LIKE['stash' if kind in ('note', 'bridge', 'stash') else 'military' if kind in ('book', 'lookout') else kind][band]
        name = self.prefix + '%s%d%s%s' % (kind.capitalize(), band, 'L' if lock else '', book.replace('BookSkill', '') if book else '')
        if name in self.made:
            return self.made[name]
        rec = recordio.load(self.gd, self.form(LOCKBOX if lock else TIN, ('CONT',)))
        rec['src'] = ''
        rec['subs'] = [s for s in rec['subs'] if s['tag'] not in ('CNTO', 'COED')]
        recordio.set_field(rec, 'EDID', name)
        recordio.set_field(rec, 'FULL', NAMES[kind])
        src = recordio.load(self.gd, self.form(like, ('CONT',)))
        inside = [copy.deepcopy(s) for s in src['subs'] if s['tag'] in ('CNTO', 'COED')]
        if book:
            one = next(s for s in src['subs'] if s['tag'] == 'CNTO')
            b = copy.deepcopy(one)
            _set_item(b, self.key(book), 1)
            inside.append(b)
        at = max(i for i, s in enumerate(rec['subs']) if s['tag'] in ('FULL', 'MODL', 'MODT', 'SCRI', 'OBND', 'EDID')) + 1
        rec['subs'][at:at] = inside
        self.ops.append({'op': 'record_new', 'record': rec, 'name': name})
        self.made[name] = '$' + name
        return self.made[name]

    def note(self, area, n, title, words):
        name = self.prefix + 'Letter%s%02d' % (area, n)
        rec = recordio.load(self.gd, self.form(NOTE_FROM, ('NOTE',)))
        rec['src'] = ''
        recordio.set_field(rec, 'EDID', name)
        recordio.set_field(rec, 'FULL', title)
        for s in rec['subs']:
            if s['tag'] == 'TNAM':
                s['kind'] = 'raw'
                s['value'] = (words.replace('\n', '\r\n').encode('cp1252', 'replace') + b'\0').hex()
                s.pop('fields', None)
        self.ops.append({'op': 'record_new', 'record': rec, 'name': name})
        return '$' + name


def _set_item(sub, key, count):
    """A CNTO's item and count (recordio's struct form: a link field and a count)."""
    for f in sub.get('fields', ()):
        if f.get('name') == 'Item':
            f['value'] = key
        elif f.get('name') == 'Count':
            f['value'] = count


def _dist_poly(poly, x, y):
    if climbclear.inside(poly, x, y):
        return 0.0
    best = 1e18
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        L = dx * dx + dy * dy
        t = 0.0 if L == 0 else max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / L))
        best = min(best, math.hypot(x - x0 - t * dx, y - y0 - t * dy))
    return best


class Spots:
    """What the sense rules keep finds away from, and the ways the player walks."""

    def __init__(self, gd, pr, world, A):
        self.gd, self.pr, self.A = gd, pr, A
        self.grid = gd.grid(world)
        self.road, self.trail, self.doors, self.named, self.finds = (collections.defaultdict(list) for _ in range(5))
        self.overpass, self.towers, self.naturals = [], [], []
        self.marks = lootplace._markers(gd, pr, world)
        self.buildings = collections.defaultdict(list)
        self.feet = climbclear.Feet(gd, pr, world)
        ed = {}

        def edid(b):
            if b not in ed:
                ed[b] = settleup._edid(gd, pr, b) or ''
            return ed[b]
        self.edid = edid
        for c in self.grid.values():
            ck = gd.key(c)
            for rk, r in (pr.cells.get(ck) or {}).get('refs', {}).items():
                p, b = r.get('p'), r.get('base')
                if not p or not b or r.get('removed'):
                    continue
                e = edid(b)
                el = e.lower()
                sq = (int(p[0] // 2048), int(p[1] // 2048))
                if r.get('tel'):
                    self.doors[sq].append((p[0], p[1]))
                    t = r['tel']
                    ap = t.get('p') if isinstance(t, dict) else None
                    if ap:
                        self.doors[(int(ap[0] // 2048), int(ap[1] // 2048))].append((ap[0], ap[1]))
                if r.get('edid') or r.get('marker'):
                    self.named[sq].append((p[0], p[1]))
                if el.startswith('folabroad') or (('road' in el or 'highway' in el) and not el.startswith('folabbonus')):
                    self.road[sq].append((p[0], p[1]))
                elif e == 'NVDLC02signPostTall':
                    self.trail[sq].append((p[0], p[1]))
                elif e.startswith('OverpassSection'):
                    self.overpass.append((ck, rk, p, float(r.get('s') or 1.0), b))
                elif lookouts.CITY.match(e) or e in lookouts.TOWERS:
                    self.towers.append((ck, rk, p, float(r.get('s') or 1.0), e))
                elif NATURAL.search(e) and not NOT_NATURAL.search(e):
                    box = TRUNK if re.search(r'palm|tree|banyan|monkeypod|ironwood|koa|kukui', e, re.I) else climbclear.box_of(gd, pr, b)
                    if box:
                        self.naturals.append((p[0], p[1], p[2], p[5] if len(p) > 5 else 0.0, float(r.get('s') or 1.0), box, e, ck, rk))
                t = lootplace._base_type(gd, pr, b)
                if t == 'CONT':
                    self.finds[sq].append((p[0], p[1], p[2]))
                if t == 'DOOR':
                    self.doors[sq].append((p[0], p[1]))
        # buildings by their outline: anything tall and wide enough (lootplace's footprints)
        for sq, items in A.foot.items():
            for ck, rk, fp, z0, z1 in items:
                xs, ys = [q[0] for q in fp], [q[1] for q in fp]
                if z1 - z0 >= BUILDING_TALL and max(max(xs) - min(xs), max(ys) - min(ys)) >= BUILDING_WIDE:
                    self.buildings[(int(sq[0] * 1024 // 2048), int(sq[1] * 1024 // 2048))].append((rk, fp))

    def _near(self, table, x, y, r):
        for gx in range(int((x - r) // 2048), int((x + r) // 2048) + 1):
            for gy in range(int((y - r) // 2048), int((y + r) // 2048) + 1):
                yield from table.get((gx, gy), ())

    def nearest(self, table, x, y, r):
        return min((math.hypot(a[0] - x, a[1] - y) for a in self._near(table, x, y, r)), default=None)

    def why_not(self, x, y, z=None, skip=(), mine=()):
        """None if a find may stand at (x, y); else what it is too near (for the report)."""
        dr, dt = self.nearest(self.road, x, y, ROUTE), self.nearest(self.trail, x, y, ROUTE)
        if dr is None and dt is None:
            return 'off the ways'
        if dr is not None and dr < ROAD_CLEAR:
            return 'road'
        if dt is not None and dt < TRAIL_CLEAR:
            return 'trail'
        d = self.nearest(self.doors, x, y, DOOR_CLEAR)
        if d is not None and d < DOOR_CLEAR:
            return 'door'
        if any(math.hypot(p[0] - x, p[1] - y) < MARKER_CLEAR for p in self.marks.values()):
            return 'marker'
        d = self.nearest(self.named, x, y, MARKER_CLEAR)
        if d is not None and d < MARKER_CLEAR:
            return 'named'
        d = self.nearest(self.finds, x, y, FIND_CLEAR)
        if d is not None and d < FIND_CLEAR:
            return 'a find'
        for poly, _z0, _z1, what in self.feet.near([(x - CLIMB_CLEAR, y - CLIMB_CLEAR), (x + CLIMB_CLEAR, y + CLIMB_CLEAR)]):
            if what and what[1] in skip:
                continue
            if _dist_poly(poly, x, y) < CLIMB_CLEAR:
                return 'climbable'
        for rk, fp in self._near(self.buildings, x, y, BUILDING_CLEAR + 3000):
            if rk in skip or rk in mine:
                continue
            if _dist_poly(fp, x, y) < BUILDING_CLEAR:
                return 'building'
        return None


def on_mesh(pr, gd, grid, x, y, z, up=MESH_UP):
    """Is there a navmesh triangle under (x, y) within `up` of z? (None: the cell has no navmesh of the mod's own.)"""
    c = grid.get((int(x // 4096), int(y // 4096)))
    if c is None:
        return False
    m = pr.navmesh.get(gd.key(c))
    if not m:
        return None
    v = m['verts']
    for t in m['tris']:
        a, b, cc = v[t[0]], v[t[1]], v[t[2]]
        d = (b[1] - cc[1]) * (a[0] - cc[0]) + (cc[0] - b[0]) * (a[1] - cc[1])
        if abs(d) < 1e-9:
            continue
        l1 = ((b[1] - cc[1]) * (x - cc[0]) + (cc[0] - b[0]) * (y - cc[1])) / d
        l2 = ((cc[1] - a[1]) * (x - cc[0]) + (a[0] - cc[0]) * (y - cc[1])) / d
        l3 = 1 - l1 - l2
        if min(l1, l2, l3) < -1e-6:
            continue
        zz = l1 * a[2] + l2 * b[2] + l3 * cc[2]
        if abs(zz - z) <= up:
            return True
    return False


def near_mesh(pr, gd, grid, x, y, z):
    """A navmesh within reach of (x, y): under it, or within MESH_REACH round it (None: no navmesh of the mod's own there)."""
    got = on_mesh(pr, gd, grid, x, y, z)
    if got is not False:
        return got
    for k in range(8):
        a = k * math.pi / 4
        if on_mesh(pr, gd, grid, x + MESH_REACH * math.cos(a), y + MESH_REACH * math.sin(a), z) is True:
            return True
    return False


def compass(dx, dy):
    a = math.degrees(math.atan2(dx, dy)) % 360
    return ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][int((a + 22.5) // 45) % 8]


def where_words(fx, fy, x, y, anchor_word):
    """Where (x, y) lies as told by someone writing at (fx, fy): by what, how far, which way from here."""
    d = math.hypot(x - fx, y - fy)
    how = 'a short walk' if d < 3500 else 'a fair walk' if d < 7000 else 'a long walk'
    by = 'beside the road' if anchor_word == 'roadside' else 'by the %s' % anchor_word
    return '%s, %s %s of here' % (by, how, compass(x - fx, y - fy))


def anchor_word(e):
    el = e.lower()
    for w, say in (('palm', 'palm'), ('tree', 'tree'), ('banyan', 'banyan'), ('lava', 'lava rock'), ('boulder', 'boulder'), ('rock', 'rock'),
                   ('hulk', 'wrecked car'), ('car0', 'wrecked car'), ('truck', 'old truck'), ('bus', 'old bus'), ('tent', 'tent'),
                   ('leanto', 'lean-to'), ('shack', 'shack'), ('shanty', 'shanty'), ('junkwall', 'junk wall'), ('sandbag', 'sandbags'),
                   ('crate', 'crates'), ('barrel', 'barrels'), ('trailer', 'trailer'), ('pallet', 'pallets'), ('cairn', 'cairn'),
                   ('rockstack', 'cairn'), ('cart', 'old cart'), ('wreck', 'wreck'), ('cage', 'cage'), ('mattress', 'old mattress'),
                   ('bedroll', 'bedroll'), ('fire', 'old fire'), ('table', 'table')):
        if w in el:
            return say
    return 'rubbish'


def plan(gd, pr, world, seed=26, progress=None, pins=None, areas=None, finds=None, climb=None, min_z=None, prefix='FOLabBonus', avoid=()):
    """pins: {'<area> <kind>': [x, y, z]}: finds that must stand where they stood when something else (a terminal's words)
    came to point at them; each is seated there again (any turn), or reported as missed and placed as usual."""
    rng = random.Random(seed * 1009 + 26)
    A = lootplace.Anchors(gd, pr, world)
    S = lootplace.Seat(gd, pr, world)
    S.feet = A.feet
    SP = Spots(gd, pr, world, A)
    for ax_, ay_ in avoid:                           # (others' spots not placed yet: kept off as named refs are)
        SP.named[(int(ax_ // 2048), int(ay_ // 2048))].append((ax_, ay_))
    R = Records(gd, prefix)
    grid = gd.grid(world)
    start = tuple((pr.newgame or {}).get('p', [0, 0])[:2])
    reach = lootplace.farthest(gd, world, start)
    wall_x, north = lootplace._wall_line()
    P = lootplace.Plan(gd, pr, world, seed)
    O = lootplace.Outside(P, A, S, start, wall_x, north, reach)
    T = lookouts.Tops.__new__(lookouts.Tops)
    T.gd, T.pr, T.rng, T.P = gd, pr, rng, P
    rows, ops, hints, report = [], [], [], collections.Counter()
    areas, finds = areas or AREAS, finds or FINDS
    min_z = min_z or {}

    def band_at(x, y, up):
        """lootplace's band, `up` more, and as many more as `climb` gives for the height of the land there."""
        b = O.band(x, y, up)
        if climb:
            g = S.G.at(x, y)
            b += climb(g if g is not None else 0.0)
        return max(0, min(2, b))
    why = collections.Counter()
    soft = re.compile(climbclear.SOFT.pattern, re.I)
    placed = []                                    # ((x, y) of this plan's finds)
    mags = list(MAGAZINES)
    rng.shuffle(mags)
    books = list(BOOKS)

    def tin_box(lock):
        return townbuild.obnd(gd, R.key(LOCKBOX if lock else TIN))

    def clear_plants(x, y, r):
        for sq in [(int(x // 4096) + dx, int(y // 4096) + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]:
            c = grid.get(sq)
            if c is None:
                continue
            ck = gd.key(c)
            for rk, q in (pr.cells.get(ck) or {}).get('refs', {}).items():
                if q.get('removed') or not q.get('p') or not q.get('base'):
                    continue
                if math.hypot(q['p'][0] - x, q['p'][1] - y) < r and soft.search(SP.edid(q['base'])):
                    ops.append({'op': 'remove', 'cell': ck, 'ref': rk})
                    report['plants cleared'] += 1

    def add_find(ck, base, p, lock, kind, area, words, band, x, y, extra_ops=()):
        op = {'op': 'add', 'cell': ck, 'base': base, 'p': p, 's': 1.0}
        if lock:
            op['extra'] = {'props': {'lock': {'level': lock, 'key': '', 'leveled': False}}}
            report['locked'] += 1
        ops.append(op)
        ops.extend(extra_ops)
        placed.append((x, y))
        rows.append({'area': area, 'kind': kind, 'band': band, 'lock': lock, 'p': [round(v) for v in p[:3]], 'why': words if isinstance(words, str) else words[0]})
        report['finds'] += 1
        report['kind ' + kind] += 1
        return op

    def lid_on(op, item_key, box, item_box):
        """A magazine or a note laid on a tin's lid (a find of its own)."""
        p = op['p']
        z = p[2] + box[5] - (item_box[2] if item_box else 0) + 0.3
        ops.append({'op': 'add', 'cell': op['cell'], 'base': item_key, 'p': [p[0], p[1], round(z, 1), 0.0, 0.0, round(rng.uniform(0, math.tau), 4)], 's': 1.0})

    for area, (title, box, away, away_r) in areas.items():
        low = min_z.get(area, -1e9)
        if progress:
            progress(title)
        x0, y0, x1, y1 = box
        keep_off = [(SP.marks[n], KEEP_OFF.get(n, away_r)) for n in away if n in SP.marks]
        cands = []
        for a in A.all:
            ax, ay = a[0], a[1]
            if not (x0 <= ax <= x1 and y0 <= ay <= y1) or lootplace.CAIRN.search(a[6]) and False:
                continue
            if any(math.hypot(ax - k[0], ay - k[1]) < r_ for k, r_ in keep_off):
                continue
            g = S.G.at(ax, ay)
            if g is not None and g < low:
                continue
            if g is None or a[2] + a[5][2] * a[4] - g > ROOF_UP or a[5][5] * a[4] > lootplace.TALL:
                continue
            w = SP.why_not(ax, ay, skip={a[8]}, mine={a[8]})
            if w:
                why['%s %s' % (area, w)] += 1
                continue
            dr = min(v for v in (SP.nearest(SP.road, ax, ay, ROUTE), SP.nearest(SP.trail, ax, ay, ROUTE)) if v is not None)
            cands.append((dr, a))
        # open ground by the roads: a find in the grass beside the way, facing it
        for (nx_, ny_, nz_, nrz, ns, nbox, ne, nck, nrk) in SP.naturals:
            if not (x0 <= nx_ <= x1 and y0 <= ny_ <= y1):
                continue
            if any(math.hypot(nx_ - k[0], ny_ - k[1]) < r_ for k, r_ in keep_off):
                continue
            g = S.G.at(nx_, ny_)
            if g is None or abs(nz_ - g) > 80 or g < low:
                continue
            w = SP.why_not(nx_, ny_, skip={nrk}, mine={nrk})
            if w:
                why['%s %s' % (area, w)] += 1
                continue
            dr = min(v for v in (SP.nearest(SP.road, nx_, ny_, ROUTE), SP.nearest(SP.trail, nx_, ny_, ROUTE)) if v is not None)
            flat = [nbox[0], nbox[1], 0.0, nbox[3], nbox[4], max(nbox[5], 1.0)]     # (its foot on the land, wherever its model starts)
            cands.append((dr, (nx_, ny_, g, nrz, ns, flat, ne, nck, nrk, 0.0)))
        seen = set()
        roads = [q for sq, qs in SP.road.items() for q in qs if x0 <= q[0] <= x1 and y0 <= q[1] <= y1] if GROUND else []
        roads.sort()
        for i, (rx, ry) in enumerate(roads):
            if i % GROUND_EVERY:
                continue
            for r in GROUND_RINGS:
                for k in range(8):
                    ang = k * math.pi / 4 + rng.uniform(-0.2, 0.2)
                    gx, gy = rx + r * math.cos(ang), ry + r * math.sin(ang)
                    cell = (int(gx // 600), int(gy // 600))
                    if cell in seen:
                        continue
                    seen.add(cell)
                    if any(math.hypot(gx - k_[0], gy - k_[1]) < r_ for k_, r_ in keep_off):
                        continue
                    g = S.G.at(gx, gy)
                    wl = S.G.water(gx, gy)
                    if g is None or g < 8 or g < low or (wl is not None and g < wl + 8):
                        continue
                    if SP.why_not(gx, gy):
                        continue
                    dr = min(v for v in (SP.nearest(SP.road, gx, gy, ROUTE), SP.nearest(SP.trail, gx, gy, ROUTE)) if v is not None)
                    cands.append((dr, ('ground', gx, gy, rx, ry, g)))
        # nearest the ways first, anchors before open ground, then spread out
        rng.shuffle(cands)
        cands.sort(key=lambda t: (t[1][0] == 'ground', round(t[0] / 400)))
        towers = [t for t in SP.towers if x0 <= t[2][0] <= x1 and y0 <= t[2][1] <= y1
                  and not any(math.hypot(t[2][0] - q[0], t[2][1] - q[1]) < TOWER_CLEAR and q[2] > t[2][2] + 300
                              for q in SP._near(SP.finds, t[2][0], t[2][1], TOWER_CLEAR))]
        bridges = [o for o in SP.overpass if x0 <= o[2][0] <= x1 and y0 <= o[2][1] <= y1]
        area_placed = []
        last_note = None
        todo = [(n, k, u, wd) for n, (k, u, wd) in enumerate(finds[area])]
        while todo:
            n, kind, up, words = todo.pop(0)
            band = None
            got = None
            pin = (pins or {}).pop('%s %s' % (area, kind), None)
            if pin:
                x, y, z = pin
                band = band_at(x, y, up)
                lock = (LOCKS[band] or 25) if kind in ('book', 'lookout', 'military', 'ammo') else None
                tb = tin_box(lock)
                tower = kind == 'lookout'
                S.load(x, y)
                q = None
                for k in range(8):
                    q = S.at(x, y, k * math.pi / 4, tb, z + 2, outside=not tower)
                    if q and abs(q[2] - z) <= 30:
                        break
                    q = None
                c = grid.get((int(x // 4096), int(y // 4096)))
                if q and c is not None:
                    book = books.pop(books.index(PIN_BOOKS.get(area, books[0])) if PIN_BOOKS.get(area) in books else 0) if kind == 'book' and books else None
                    if not tower:
                        clear_plants(x, y, 70)
                    got = add_find(gd.key(c), R.tin(kind, band, lock, book), q, lock, kind, area, words, band, x, y)
                    got['_anchor'] = 'roadside'
                    S.take(x, y, 40)
                    area_placed.append((x, y))
                    report['pinned'] += 1
                    if tower:
                        near = [t for t in towers if math.hypot(t[2][0] - x, t[2][1] - y) < 1200]
                        for t in near[:1]:
                            towers.remove(t)
                    continue
                report['pin missed: %s %s' % (area, kind)] += 1
            if kind == 'lookout':
                for ck, rk, p, s, e in towers:
                    level = p[2] + (int(lookouts.CITY.match(e).group(1)) if lookouts.CITY.match(e) else lookouts.TOWERS[e]) * s
                    band = band_at(p[0], p[1], up)
                    lock = LOCKS[band] or 25
                    tb = tin_box(True)
                    T.S = S
                    res = T.on_top(S, ck, LOCKBOX, p[0], p[1], level, (900 if lookouts.CITY.match(e) else lookouts.DECK_HALF) * s, p[5],
                                   base_key=R.key(LOCKBOX))
                    if res:
                        base = R.tin('lookout', band, lock)
                        got = add_find(ck, base, res[0], lock, kind, area, words, band, p[0], p[1])
                        towers.remove((ck, rk, p, s, e))
                        break
                if got:
                    continue
                report['area %s: no tower top free, a lockbox on the ground instead' % area] += 1
                kind, words = 'military', "A lockbox hidden off the path."
            if kind == 'bridge':
                for ck, rk, p, s, b in bridges:
                    ob = _box(gd, pr, b)
                    if not ob:
                        continue
                    for along in (0.25, -0.25, 0.4, -0.4, 0.1, -0.1):
                        for side in (0.0, 0.3, -0.3):
                            lx = (ob[0] + ob[3]) / 2 + along * (ob[3] - ob[0])
                            ly = (ob[1] + ob[4]) / 2 + side * (ob[4] - ob[1])
                            wx, wy = lootplace._turn(lx * s, ly * s, p[5])
                            x, y = p[0] + wx, p[1] + wy
                            g = S.G.at(x, y)
                            if g is None or any(math.hypot(x - q[0], y - q[1]) < APART for q in area_placed):
                                continue
                            dd = SP.nearest(SP.doors, x, y, DOOR_CLEAR)
                            if dd is not None and dd < DOOR_CLEAR:
                                continue
                            df = SP.nearest(SP.finds, x, y, FIND_CLEAR)
                            if df is not None and df < FIND_CLEAR:
                                continue
                            if near_mesh(pr, gd, grid, x, y, g) is False:
                                continue
                            band = band_at(x, y, up)
                            tb = tin_box(False)
                            S.load(x, y)
                            keep, S.feet = S.feet, None
                            try:
                                q = S.at(x, y, rng.uniform(0, math.tau), tb, g)
                            finally:
                                S.feet = keep
                            if q is None or abs(q[2] + tb[2] - g) > 30:
                                continue
                            c = grid.get((int(x // 4096), int(y // 4096)))
                            clear_plants(x, y, 80)
                            got = add_find(gd.key(c), R.tin('bridge', band, None), q, None, kind, area, words, band, x, y)
                            area_placed.append((x, y))
                            S.take(x, y, 40)
                            break
                        if got:
                            break
                    if got:
                        bridges.remove((ck, rk, p, s, b))
                        break
                if not got:
                    report['area %s: no bridge spot' % area] += 1
                continue
            hinted = last_note is not None and not last_note[1].get('_hinted') and n == last_note[0] + 1
            for dr, a in cands:
                ground = a[0] == 'ground'
                ax, ay = (a[1], a[2]) if ground else (a[0], a[1])
                if any(math.hypot(ax - q[0], ay - q[1]) < APART_IN.get(area, APART) for q in area_placed + placed):
                    continue
                if hinted and math.hypot(ax - last_note[1]['p'][0], ay - last_note[1]['p'][1]) > HINT_NEAR:
                    continue
                band = band_at(ax, ay, up)
                if kind == 'food':
                    base, lock, tb = R.key(CRATE), None, townbuild.obnd(gd, R.key(CRATE))
                    P.forms.setdefault(CRATE, R.form(CRATE))
                    ed = CRATE
                else:
                    lock = LOCKS[band] if kind in ('ammo', 'military', 'book') else None
                    if kind in ('military', 'book') and not lock:
                        lock = 25
                    ed = LOCKBOX if lock else TIN
                    P.forms.setdefault(ed, R.form(ed))
                    tb = tin_box(lock)
                    base = None
                if ground:
                    front = P.front(ed) if ed in P.forms else (0.0, -1.0)
                    sides = [(a[1], a[2], lootplace._face(a[3] - a[1], a[4] - a[2], front))]
                else:
                    sides = O.beside(a, ed)
                for x, y, rz in sides:
                    if not S.free(x, y, 40):
                        continue
                    if SP.why_not(x, y, skip=set() if ground else {a[8]}, mine=set() if ground else {a[8]}):
                        continue
                    level = a[5] if ground else a[2] + a[5][2] * a[4]
                    S.load(x, y)
                    q = S.at(x, y, rz, tb, level)
                    if q is None:
                        continue
                    if near_mesh(pr, gd, grid, x, y, q[2] + tb[2]) is False:
                        report['off the navmesh'] += 1
                        continue
                    c = grid.get((int(x // 4096), int(y // 4096)))
                    if c is None:
                        continue
                    if base is None:
                        book = None
                        if kind == 'book':
                            book = books.pop(rng.randrange(len(books))) if books else None
                        base = R.tin(kind, band, lock, book)
                    clear_plants(x, y, 70)
                    got = add_find(gd.key(c), base, q, lock, kind, area, words, band, x, y)
                    got['_anchor'] = 'roadside' if ground else anchor_word(a[6])
                    S.take(x, y, 40)
                    area_placed.append((x, y))
                    if kind == 'note':
                        last_note = (n, got, tb, words)
                    elif kind in ('stash', 'medicine') and mags and rng.random() < MAG_ON:
                        mk = R.key(mags.pop())
                        lid_on(got, mk, tb, townbuild.obnd(gd, mk))
                        report['magazines'] += 1
                    # a note's hint: where this find lies, in the note before it
                    if (last_note and last_note[1] is not got and '{hint}' in last_note[3][1] and not last_note[1].get('_hinted')
                            and math.hypot(x - last_note[1]['p'][0], y - last_note[1]['p'][1]) <= HINT_NEAR):
                        nn, nop, ntb, (ntitle, ntext) = last_note
                        text = ntext.replace('{hint}', where_words(last_note[1]['p'][0], last_note[1]['p'][1], x, y, got['_anchor']))
                        nkey = R.note(area, nn, ntitle, text)
                        lid_on(nop, nkey, ntb, townbuild.obnd(gd, R.key(NOTE_FROM)))
                        nop['_hinted'] = True
                        hints.append({'area': area, 'note': ntitle, 'points to': [round(x), round(y)], 'words': text})
                        report['notes'] += 1
                    break
                if got:
                    break
            if not got:
                report['area %s: no spot for %s' % (area, kind)] += 1
                if hinted and kind != 'stash':
                    todo.insert(0, (n, 'stash', up, words))         # (the note must lead somewhere: a tin will do)
        # a note whose find came last: its hint names nothing, so it keeps a plain ending
        if last_note and not last_note[1].get('_hinted'):
            nn, nop, ntb, (ntitle, ntext) = last_note
            plain = ntext.replace(" There's more hidden {hint}.", '').split('\n')
            nkey = R.note(area, nn, ntitle, '\n'.join(line for line in plain if '{hint}' not in line))
            lid_on(nop, nkey, ntb, townbuild.obnd(gd, R.key(NOTE_FROM)))
            report['notes'] += 1
    for o in ops:
        o.pop('_anchor', None)
        o.pop('_hinted', None)
    report['by area'] = dict(collections.Counter(r['area'] for r in rows))
    report['refused'] = dict(why)
    return {'ops': R.ops + ops, 'rows': rows, 'report': dict(report), 'hints': hints, 'records': sorted(R.made)}
