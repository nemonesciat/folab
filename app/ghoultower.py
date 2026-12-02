"""Kahuna Palms taken back from the ghouls (docs/waikiki-ghoul-tower.md; the user, 24 Nov 2026): the round tower at the
Waikiki strip's west end, closed off and full of feral ghouls, a levelled dungeon floor by floor up to the penthouse.

Laid out as a hotel is (the user: "it needs to be laid out more like a hotel"; the generated floors of the Royal Hawaiian
and the Kilauea read as mazes): every floor one straight corridor with rooms off both sides, the lift lobby you arrive in
at one end and the stairs up at the other, so each floor is crossed end to end through whoever holds it. The ground
floor is the hotel's lobby: the front lobby you come in by from outside, the bar, the manager's office, restrooms, the
stairs at the far end.

    plan_floor(ts, rng, kind)       a kitplan.Plan of one floor: the corridor `hall` along x, rooms either side (`SIDE`
                                    squares deep), each with its door off the corridor, the corridor running one square
                                    past the rooms at each end (without that the high-end kit can't close the corners)
    build_floor(gd, hotel, kind, n, seed, last)     one floor built, walked, dressed, its stairs up: hotelfloors.Floor
    make(gd, pr, seed)              hotelfloors.make with this concept: the ops, places, entry, top, people

hotelfloors does the rest as for every hotel: the places (light copied from `LIKE`), the doors between floors, the
navmeshes (`navmesh_ops`), who holds each floor (`people_ops`: feral ghouls from the game's places like them, more higher
up, nobody by where you arrive)."""
import collections
import random

import hotelfloors as HF
import kitdress as D
import kitplan
import recordio

HOTEL = 'kahuna_palms'
HF.HOTELS.setdefault(HOTEL, {'label': 'Kahuna Palms', 'tag': 'KahunaPalms', 'kit': HF.HIGH, 'like': 'Gomorrah02',
                             'floors': ('lobby', 'guest', 'guest', 'guest', 'top')})
KINDS = ('lobby', 'guest', 'guest', 'guest', 'top')
AS = {'lobby': 'function', 'guest': 'guest', 'top': 'top'}     # (hotelfloors' tiers, locks and lift rooms by kind)
FAM, HALL = 'room', 'hall'
SIDE = 2                # (rooms are this many squares deep off the corridor)
TRIES = 12
GHOUL_PLACES = ['NellisTunnel', 'RocketLabMid', 'OVWestSewers02b']      # (the game's places full of feral ghouls)
HF.STORIES.setdefault('ghouls', {
    'entrance': ('last stand', 'barricade', 'luggage'), 'hall': ('last stand', 'luggage'), 'rec room': ('last meal', 'still', 'last stand'),
    'quarters': ('left in a hurry', 'luggage', 'room service', 'lay down', 'the note left'), 'washroom': ('the note left',),
    'store': ('hoard', 'last stand', 'barricade'), 'office': ('the note left', 'left in a hurry')})


def _people(busy):
    return {'like': GHOUL_PLACES, 'who': 'creatures', 'busy': busy, 'said': 'feral ghouls'}


FLOORS = {
    'lobby': {'label': 'Lobby', 'story': 'ghouls', 'people': _people('few')},
    'guest': {'label': 'Guest Floor', 'story': 'ghouls', 'people': _people('usual')},
    'top': {'label': 'Top Floor', 'story': 'ghouls', 'people': _people('many')},
}
HF.NAMES.setdefault('lobby', {'entrance': 'lobby', 'rec room': 'bar', 'office': "manager's office", 'washroom': 'restrooms',
                              'store': 'stairs', 'quarters': 'luggage room'})
LIFT_IN = {'lobby': ('store',), 'guest': ('store',), 'top': ('store',)}     # (the way up is the stairs at the far end)


def _rooms_along(rng, span, kinds):
    """Rooms along one side of the corridor filling `span` squares: [(purpose, width)], widths 2 or 3."""
    out, left = [], span
    pool = list(kinds)
    while left:
        w = 3 if left >= 5 and rng.random() < 0.3 or left == 3 else 2
        purpose = pool.pop(0) if pool else 'quarters'
        out.append((purpose, w))
        left -= w
    return out


def plan_floor(ts, rng, kind):
    """One floor as a hotel lays it out (see the module's docstring): a Plan with its way in, or None."""
    W = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}
    P = kitplan.Plan(ts.step)
    span = rng.choice((8, 9, 10)) if kind != 'lobby' else 8
    hj = SIDE                                            # (the corridor's row; rooms below it from 0, above it from hj + 1)
    if kind == 'lobby':
        P.add_room('entrance', FAM, [(-4 + a, hj - 1 + b, 0) for a in range(4) for b in range(3)], True)     # (the front lobby)
        P.add_exit((-4, hj, 0), W[(-1, 0)])
        south = _rooms_along(rng, span, ['rec room', 'quarters'])
        north = _rooms_along(rng, span, ['office', 'washroom'])
    else:
        P.add_room('entrance', FAM, [(-2 + a, hj - 1 + b, 0) for a in range(2) for b in range(3)], True)     # (the lift lobby)
        P.add_exit((-2, hj, 0), W[(-1, 0)])
        south = _rooms_along(rng, span, ['quarters'] * 2 + (['rec room'] if rng.random() < 0.5 else []))
        north = _rooms_along(rng, span, ['quarters'] * 2 + ['washroom'])
    L = span + 2                                          # (one square past the rooms at each end)
    P.add_hall(HALL, [(i, hj, 0) for i in range(L)])
    P.link((-1, hj, 0), (0, hj, 0))
    P.add_room('store', FAM, [(L + a, hj - 1 + b, 0) for a in range(2) for b in range(3)])       # (the stairs up)
    P.link((L - 1, hj, 0), (L, hj, 0))
    # (no corridor square may have a door on both sides: the kit has no corridor piece open both ways. So the doors of one
    # side are put first and the other side's kept off their squares; a room that can't is no plan)
    taken = set()
    for rooms, rows, door_j in ((north, range(hj + 1, hj + 1 + SIDE), hj + 1), (south, range(hj - SIDE, hj), hj - 1)):
        i = 1
        for purpose, w in rooms:
            P.add_room(purpose, FAM, [(i + a, j, 0) for a in range(w) for j in rows])
            free = [i + a for a in range(w) if i + a not in taken]
            if not free:
                return None
            di = rng.choice(free)
            P.link((di, door_j, 0), (di, hj, 0))
            taken.add(di)
            i += w
    return P


def build_floor(gd, hotel, kind, n, seed, last=False):
    """One floor planned as a hotel's, built, walked, dressed, its stairs up at the far end: hotelfloors.Floor.
    ValueError when no seed of TRIES walks."""
    H = HF.HOTELS[hotel]
    F = FLOORS[kind]
    ks, survey, store, cache = HF.kits(gd)
    kit = H['kit']
    ts = kitplan.tiles_for(gd, ks, kit, store, survey)
    sv = survey.get(kit)
    lift_key = HF._lift_key(gd)
    why = collections.Counter()
    for k in range(TRIES):
        s = seed * 7919 + n * 104729 + k * 271 + 11
        rng = random.Random(s)
        plan = plan_floor(ts, rng, kind)
        if plan is None:
            why['no doors apart'] += 1
            continue
        made = next((m for m in (kitplan.fill(ts, plan, s + f * 31) for f in range(3)) if m), None)
        if not made:
            why['no pieces fit'] += 1
            continue
        walk = kitplan.walk_check(gd, ts, plan, made, cache)
        if walk['missing'] or walk['escaped'] or walk['edges']:
            why["didn't walk"] += 1
            continue
        items, walk = kitplan.dress_place(gd, ts, sv, plan, made, rng, cache)
        if walk['missing'] or walk['escaped']:
            why['things in the way'] += 1
            continue
        items = HF._own_files(gd, made, list(items))
        if not any(it.what == 'exit' for it in items):
            why['no way in'] += 1
            continue
        saved = HF.LIFT_IN.get(AS[kind])
        HF.LIFT_IN[AS[kind]] = LIFT_IN[kind]
        try:
            got = HF._put_lift(gd, ts, plan, made, items, rng, lift_key, {plan.exit[0]}, AS[kind])
        finally:
            HF.LIFT_IN[AS[kind]] = saved
        if not got or plan.owners[got[0].owner]['purpose'] != 'store':
            why['no wall for the stairs up'] += 1
            continue
        lift = got[0]
        HF._life(gd, ts, plan, made, items, rng, F['story'], HF.TIERS[AS[kind]])
        D.keep_fronts(ts, plan, items)
        walk = D.clear_ways(gd, ts, plan, made, items, kitplan.walk_check, cache)
        if walk['missing'] or walk['escaped'] or lift not in items:
            why['things in the way'] += 1
            continue
        HF._secure(gd, ts, plan, items, rng, AS[kind], '$hf_%s_key' % hotel if last else None, lift)
        items[:] = HF.no_twins(items, keep=lift)
        names = HF.NAMES['lobby' if kind == 'lobby' else AS[kind]]
        rooms = collections.Counter(names.get(o['purpose'], o['purpose']) for o in plan.rooms())
        kinds = collections.Counter(it.what for it in items)
        rep = {'kind': kind, 'kit': kit, 'seed': s, 'rooms': sorted(rooms.items()), 'pieces': len(made), 'things': len(items),
               'doors': kinds['door'], 'lights': kinds['light'], 'finds': len(plan.finds),
               'locked rooms': plan.locks['rooms'], 'locked finds': plan.locks['finds'], 'key in': plan.locks['key']}
        return HF.Floor(kind, kit, ts, {'plan': plan, 'made': made, 'items': items}, got, rep)
    raise ValueError('%s, %s: no floor walked in %d tries (%s).' % (H['label'], F['label'], TRIES, ', '.join('%s %d' % w for w in why.most_common())))


# ---------- the penthouse: the tower's top floor glazed, in a small world of its own ----------

PENT_FLOOR = 13                 # (the penthouse is the fourteenth floor: thirteen whole floors under it)
CORE_R = 170                    # (the lift core in the middle of the round floor)
LIFT_AT = CORE_R + 16           # (the lift door on the core, -y: as the Kilauea's, 16 off the core's face)


def penthouse_z():
    """The penthouse's floor over the piece's foot (the drum's top plus thirteen floors)."""
    import modelsets
    return 280 + PENT_FLOOR * modelsets.FLOOR


def kahuna_palms_open():
    """Kahuna Palms for its penthouse's own small world (viewworld.py): the tower as the city sees it, but its top floor
    a round room glazed all round (glass seen through from both sides, what stops you at it its own walls) with a floor,
    a ceiling, and a lift core in the middle with the lift's frame, as the Kilauea's deck."""
    import math
    import hotelinside
    import modelsets
    import towerset
    whole = modelsets.kahuna_palms()
    F = modelsets.FLOOR
    base, z = 280, penthouse_z()
    parts = []
    for p in whole['parts']:
        if p.get('shape') == 'cylinder' and p.get('r') == 652:          # (the tower: thirteen floors whole, the fourteenth open)
            parts.append(dict(p, h=PENT_FLOOR * F))
            continue
        parts.append(p)
    parts[[k for k, p in enumerate(parts) if p.get('r') == 652][0]]['cap_look'] = 'rhl_marble'     # (the penthouse's floor: marble)
    towerset._ring(parts, 652, F, z, 'kp_glass', far=True, caps=False)
    parts[-1]['under'] = True
    towerset._glass_wall(parts, 652, F, z)
    towerset._ring(parts, 640, 4, z + F - 24, 'rhl_ceiling', cap='rhl_ceiling')         # (the ceiling under the roof slab)
    towerset._ring(parts, CORE_R, F - 20, z, 'rhl_koa', sides=12, solid=True)           # (the lift core, panelled in koa)
    hotelinside.lift_frame(parts, 0, -LIFT_AT, z, 180, 'rhl_koa', 1.0, back=60)
    looks = dict(whole['looks'])
    looks['kp_glass'] = dict(modelsets.look('hist/rhl_glass', tile=400), alpha='blend')
    looks.update({k: v for k, v in hotelinside.looks().items() if k in ('lobby_lamp', 'rhl_marble', 'rhl_ceiling', 'rhl_koa')})
    return {'name': 'FOLabHotelKahunaPalmsOpen', 'looks': looks, 'parts': parts}


def _in(deg):
    return (90.0 - deg + 180.0) % 360.0         # (facing the core from a bearing: hotelinside._face_out + 180)


def _out(deg):
    return (90.0 - deg) % 360.0                 # (facing out along a bearing: hotelinside._face_out)


# the penthouse's things: (editor ID, out from the middle, bearing in degrees in the tower's frame (0 +x, the lift at 270),
# height over the floor, face as hotelinside's (0 +y)). A bedroom on one side, a lounge looking out on the other, a
# dining table, a work corner, plants by the glass; nothing within 300 of the lift at 270.
PENT_THINGS = [
    ('SubQueenBed01BothSides', 440, 90, 0, _in(90)), ('SubEndtableDirty01', 460, 68, 0, 0), ('HotelLamp', 460, 68, 37.6, 0),
    ('SubEndtableDirty01', 460, 112, 0, 0), ('HotelLamp', 460, 112, 37.6, 0), ('NVTOPSCasinoRug', 360, 90, 0.5, _in(90)),
    ('HotelWardrobe01', 590, 50, 0, _in(50)), ('HotelWardrobe01', 590, 130, 0, _in(130)), ('Footlocker01Empty', 540, 150, 0, _in(150)),
    ('DeskWoodTop01Container', 570, 18, 0, _in(18)), ('HotelChair01F', 470, 18, 0, _out(18)), ('HotelLamp', 590, 8, 74, 0),
    ('SubCouch01F', 430, 335, 0, _out(335)), ('HotelChair01F', 450, 0, 0, _out(0)), ('HotelChair01F', 440, 310, 0, _out(310)),
    ('SubEndtableDirty01', 520, 345, 0, 0), ('NVTOPSCasinoRug', 470, 330, 0.5, _out(330)),
    ('Table01', 420, 200, 0, _in(200)), ('HotelChair01L', 420, 180, 0, _in(180)), ('HotelChair01R', 420, 220, 0, _in(220)),
    ('WorkBench', 580, 235, 0, _in(235)), ('DrinkSinkMetal03Purified', 590, 160, 0, _in(160)),
    ('NVTOPSRecPlanter03', 600, 30, 0, 0), ('NVGoldfingerBanana', 600, 30, 30, 0), ('NVTOPSRecPlanter03', 600, 300, 0, 0),
    ('NVGoldfingerBanana', 600, 300, 30, 0), ('NVTOPSRecPlanter03', 600, 180, 0, 0), ('NVGoldfingerBanana', 600, 180, 30, 0),
    ('NVTopsWarmAmb', 400, 45, 200, 0), ('NVTopsWarmAmb', 400, 135, 200, 0), ('NVTopsWarmAmb', 400, 225, 200, 0),
    ('NVTopsWarmAmb', 400, 315, 200, 0), ('NVTopsWarmKey2', 300, 0, 190, 0)]


def _register():
    import modelsets
    modelsets.PIECES.setdefault('kahuna_palms_open', {'label': 'Kahuna Palms, open', 'set': 'hotel', 'file': 'kahuna_palms_open',
                                                      'describe': kahuna_palms_open, 'edid': 'FOLabHotelKahunaPalmsOpen'})


_register()


def make(gd, pr, seed=1):
    """The tower's floors as ops (hotelfloors.make with this concept)."""
    import sys
    return HF.make(gd, pr, HOTEL, seed, concept=sys.modules[__name__])


# ---------- the ghouls, the court's quest, and the tower afterwards ----------

PENT_WORLD = 'FOLabKahunaPalmsWorld'


def refurnish(gd, pr, write=False):
    """The penthouse brought to today's furnishing in a mod that has it already (one put in with the first, bare list):
    (ops, report). The old things on the penthouse floor (everything in the small world within the tower's glass at its
    height but the open tower and the lift door) out, PENT_THINGS in. The open tower's model is made again (marble floor,
    koa core, plaster ceiling); its files are written into the mod's own only if `write` (the report lists which differ).
    Changes nothing else: the ops are for the caller to apply, and the penthouse's navmesh to be made again after them
    (`navbuild.generate_area` on report['cells'])."""
    import math
    import hotelinside as HI
    import library
    import modelsets
    import os
    modelsets._all_sets()
    world = next(w for w in gd.worlds() if gd.edid(w) == 'FOLabWaikiki')
    child = next((w for w in gd.worlds() if gd.edid(w) == PENT_WORLD), None)
    if child is None:
        raise ValueError('the mod has no %s' % PENT_WORLD)
    HI.VIEWS.setdefault('kahuna_palms', {'closed': 'kahuna_palms', 'open': 'kahuna_palms_open', 'world': PENT_WORLD, 'name': 'Kahuna Palms',
                                         'floor_top': penthouse_z(), 'things': [], 'doors': []})
    _wck, wr, at = HI._frame(gd, pr, 'kahuna_palms', world)
    made = modelsets.build('kahuna_palms_open')
    root = library.assets_dir(pr)
    differ = sorted(rel for rel, data in made['files'].items()
                    if not os.path.isfile(os.path.join(root, rel)) or open(os.path.join(root, rel), 'rb').read() != data)
    if write:
        for rel in differ:
            library._put(root, rel, made['files'][rel])
    open_key = modelsets.record_of(pr, 'kahuna_palms_open')
    lift = next(gd.key(f) for f, (_i, r) in gd.forms.items() if f >> 24 == 0 and r.tag == 'DOOR' and gd.edid(f) == 'HotelElevatorDoor01')
    cg = gd.grid(child)
    ccell = lambda x, y: gd.key(cg[(int(x // 4096), int(y // 4096))])
    X, Y, Z = wr['p'][:3]
    floor = Z + penthouse_z()
    ops, old = [], []
    for c in cg.values():
        ck = gd.key(c)
        for rk, r in pr.cells.get(ck, {}).get('refs', {}).items():
            p = r.get('p')
            if p and not r.get('removed') and r.get('base') not in (lift, open_key) and math.hypot(p[0] - X, p[1] - Y) < 660 and floor - 20 < p[2] < floor + 300:
                ops.append({'op': 'remove', 'cell': ck, 'ref': rk})
                old.append(r.get('base'))
    keys = {gd.edid(f): gd.key(f) for f, (_i, r) in gd.forms.items() if f >> 24 == 0 and gd.edid(f) in {t[0] for t in PENT_THINGS}}
    cells = set()
    for edid, rr, deg, h, face in PENT_THINGS:
        lx, ly = HI._round_at(rr, deg)
        p = at(lx, ly, h, face, HI.seat(gd, keys[edid]))
        ops.append({'op': 'add', 'cell': ccell(p[0], p[1]), 'base': keys[edid], 'p': p, 's': 1})
        cells.add(ccell(p[0], p[1]))
    return ops, {'removed': len(old), 'added': len(PENT_THINGS), 'model_files_differ': differ, 'written': bool(write and differ),
                 'cells': sorted(cells), 'missing': sorted({t[0] for t in PENT_THINGS} - set(keys))}


# (the ghouls are records of the mod's own, a few kinds a floor, each a copy of the game's: so the quest counts the dead of
# each floor by its kinds (GetDeadCount), and Waikiki's only-our-own-people rule (ourpeople) has nothing to take out)
GHOULS = [
    [('VCrTier1FeralGhoul1A', 6), ('VCrTier1FeralGhoul1B', 4)],                                        # the lobby
    [('VCrTier1FeralGhoul1B', 5), ('VCrTier2FeralGhoul2A', 7)],                                        # guest floor 1
    [('VCrTier2FeralGhoul2A', 8), ('VCrTier2FeralGhoul2B', 6)],                                        # guest floor 2
    [('VCrTier2FeralGhoul2B', 10), ('VCrTier3FeralGhoulGlowingOne', 2), ('VCrTier2FeralGhoul2A', 4)],    # guest floor 3
    [('VCrTier2FeralGhoul2B', 8), ('VCrTier4FeralGhoul4A', 5), ('VCrTier3FeralGhoulGlowingOne', 3)],     # the top floor
]
APART = 170.0           # (ghouls no nearer each other than this)
CLEAR_OF = 450.0        # (nor this near where you arrive on a floor)
QUEST, QUEST_NAME, SCRIPT = 'FOLabKahunaPalms', 'Kahuna Palms', 'FOLabKahunaPalmsScript'
WATCHMAN = ('FOLabKPWatchman', 'Court Watchman', 'FOLabKahunaGuard01')     # (a copy of a Kahuna's Guard: the court's gear)
WATCHMAN_REF = 'FOLabKPWatchmanREF'
MARKER = 'FOLabKPGhoulsMarker'          # (enabled while the ghouls hold it: their enable parent; the court's people its opposite)
MARKER_REF = MARKER + 'REF'
DOOR_KEY, PENT_KEY = 'FOLabKahunaPalmsDoorKey', 'FOLabKahunaPalmsPenthouseKey'
TOPICS = {'ask': 'FOLabKP1Ask', 'back': 'FOLabKP2Back'}
WORDS = {
    'ask': "Kahuna Palms belongs to the court. The ghouls have it now, every floor. The court wants it back. "
           "Here's the key to the front door. Clear it out, all of it, then come and tell me.",
    'back': "Every floor? Then it's the court's again. And the court keeps its word: the top of the tower is yours. "
            "Here's the key to it.",
}
FLOOR_NAMES = ['the lobby', 'guest floor 1', 'guest floor 2', 'guest floor 3', 'the top floor']
ASK_NEAR, BACK_NEAR, FAR, RETRY, TRIES_TALK = 350, 350, 1500, 6, 3
# (who lives there afterwards, a floor at a time: ourpeople's court kinds)
COURT_AFTER = [{'guard': 2, 'retainer': 1}, {'guard': 1, 'servant': 1, 'guest': 2}, {'guard': 1, 'servant': 1, 'guest': 2},
               {'guard': 1, 'retainer': 1, 'guest': 2}, {'guard': 2, 'retainer': 2, 'servant': 1}]


def arrivals(gd, pr, ck):
    """Where you come onto a floor: every door there that leads to another place, linked yet or not (the lifts: the top
    floor's lift up is linked to the penthouse only after the ghouls are placed; not the rooms' own doors), and every
    arrival point a door anywhere leads to here."""
    refs = pr.cells[ck]['refs']
    lift = HF._lift_key(gd)
    out = []
    for rk, r in refs.items():
        if (r.get('tel') or r.get('base') == lift) and r.get('p') and not r.get('removed'):
            out.append(r['p'][:3])
    for c in pr.cells.values():
        for r in c['refs'].values():
            t = r.get('tel')
            if t and t.get('door') in refs and t.get('p'):
                out.append(t['p'][:3])
    return out


def ghoul_name(n, edid):
    return 'FOLabKPGhoul%d%s' % (n + 1, edid.replace('VCr', '').replace('FeralGhoul', ''))


def spots(gd, pr, ck, away, rng, want):
    """Up to `want` spots on a place's navmesh, spread (APART), none within CLEAR_OF of `away` ((x, y, z) points)."""
    import math
    import navbuild
    sh = navbuild.shape(gd, pr, ck)
    v, t = sh['verts'], sh['tris']
    cand = []
    for i in range(0, len(t), 3):
        a, b, c = [(v[3 * t[i + j]], v[3 * t[i + j] + 1], v[3 * t[i + j] + 2]) for j in range(3)]
        area = abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2.0
        if area < 6000:
            continue
        m = tuple(sum(q[k] for q in (a, b, c)) / 3.0 for k in range(3))
        if any(math.dist(m[:2], w[:2]) < CLEAR_OF and abs(m[2] - w[2]) < 200 for w in away):
            continue
        cand.append(m)
    rng.shuffle(cand)
    out = []
    for m in cand:
        if all(math.dist(m[:2], q[:2]) > APART for q in out):
            out.append(m)
        if len(out) >= want:
            break
    return out


def script_source(floors):
    """The quest's own script. floors: [[(ghoul editor ID, how many placed)]] a floor. `state`: 0 waiting for you to come
    near the watchman, 2 clearing (each floor's objective completed when its dead reach what was placed), 3 back to him,
    9 done. At the end the ghouls' marker goes off (bodies and barricades go, the court's people come) and you have the
    penthouse key."""
    q = QUEST
    o = lambda n: 'SetObjectiveDisplayed %s %d 1' % (q, n)
    done = lambda n: 'SetObjectiveCompleted %s %d 1' % (q, n)
    end = ['player.AddItem %s 1' % PENT_KEY, '%s.Disable' % MARKER_REF, done(60), 'SetStage %s 100' % q, 'set state to 9',
           'CompleteQuest %s' % q]

    def talk(topic, near, then):
        return ['\t\tif asked == 1 && talked == 1'] + ['\t\t\t' + x for x in then] + [
            '\t\telseif asked == 1',
            '\t\t\tset since to since + GetSecondsPassed',
            '\t\t\tif since > %d' % RETRY,
            '\t\t\t\tset asked to 0',
            '\t\t\tendif',
            '\t\telseif player.GetDistance %s > %d' % (WATCHMAN_REF, FAR),
            '\t\t\tset tries to 0',
            '\t\telseif tries < %d && %s' % (TRIES_TALK, near),
            '\t\t\tset asked to 1',
            '\t\t\tset talked to 0',
            '\t\t\tset since to 0',
            '\t\t\tset tries to tries + 1',
            '\t\t\t%s.StartConversation PlayerREF %s' % (WATCHMAN_REF, topic),
            '\t\tendif']
    L = ['scn ' + SCRIPT, '', "; Made by FOLab (ghoultower.py): Kahuna Palms taken back from the ghouls. See its notes.",
         'short state', 'short asked', 'short talked', 'short tries', 'short cleared', 'short dead', 'float since', '',
         'begin GameMode', '',
         '\tif state == 9',
         '\t\treturn',
         '\tendif',
         '\tif state == 0']
    L += talk(TOPICS['ask'], 'player.GetDistance %s < %d' % (WATCHMAN_REF, ASK_NEAR),
              ['SetStage %s 10' % q, 'player.AddItem %s 1' % DOOR_KEY] + [o(10 * (k + 1)) for k in range(len(floors))] +
              ['set state to 2', 'set asked to 0', 'set tries to 0'])
    L += ['\tendif', '', '\tif state == 2', '\t\tset cleared to 0']
    for k, kinds in enumerate(floors):
        L += ['\t\tset dead to 0']
        L += ['\t\tset dead to dead + GetDeadCount %s' % e for e, _n in kinds]
        L += ['\t\tif dead >= %d' % sum(n for _e, n in kinds),
              '\t\t\tset cleared to cleared + 1',
              '\t\t\tif GetObjectiveCompleted %s %d == 0' % (q, 10 * (k + 1)),
              '\t\t\t\t' + done(10 * (k + 1)),
              '\t\t\tendif',
              '\t\tendif']
    L += ['\t\tif cleared >= %d' % len(floors),
          '\t\t\tSetStage %s 60' % q,
          '\t\t\t' + o(60),
          '\t\t\tset state to 3',
          '\t\tendif',
          '\t\treturn',
          '\tendif', '',
          '\tif state == 3',
          '\t\tif %s.GetDead' % WATCHMAN_REF] + ['\t\t\t' + x for x in end] + ['\t\t\treturn', '\t\tendif']
    L += talk(TOPICS['back'], 'player.GetDistance %s < %d' % (WATCHMAN_REF, BACK_NEAR), end)
    L += ['\tendif', '', 'end', '',
          'begin MenuMode', '',
          '\tif MenuMode 1009 && asked == 1\t; (the dialogue: the talk asked for is on screen)',
          '\t\tset talked to 1',
          '\tendif', '', 'end', '']
    return '\r\n'.join(L)


def quest_text(n_floors):
    """(stages, objectives) of the quest: objectives aimed at 'floor<k>' (a floor's way in) and 'watchman'."""
    s = [(10, "A court watchman at the door of Kahuna Palms says the ghouls have it, every floor, and the court wants it "
               "back. He gave me the key to the front door.", False),
         (60, "Kahuna Palms is clear of ghouls, every floor. I should tell the court watchman.", False),
         (100, "I took Kahuna Palms back for the court. The court gave me the top of the tower: the penthouse is mine.", True)]
    objectives = [(10 * (k + 1), 'Clear %s of Kahuna Palms' % FLOOR_NAMES[k], 'floor%d' % k) for k in range(n_floors)]
    objectives.append((60, 'Tell the court watchman the tower is clear', 'watchman'))
    return s, objectives


def ghoul_records(gd, pr):
    """record_new ops for the ghouls of the mod's own (named 'kpg_<editor ID>'), one per kind and floor: [(op, edid)]."""
    from castawayquest import _game_form
    out = []
    for n, kinds in enumerate(GHOULS):
        for edid, _count in kinds:
            rec = recordio.load(gd, _game_form(gd, edid, 'CREA'))
            rec = dict(rec, subs=[dict(s) for s in rec['subs']], src='')
            recordio.set_field(rec, 'EDID', ghoul_name(n, edid))
            out.append(({'op': 'record_new', 'record': rec, 'name': 'kpg_' + ghoul_name(n, edid)}, ghoul_name(n, edid)))
    return out


def ghoul_ops(gd, pr, cells, arrivals, keys, marker, seed=1):
    """'add' ops for the ghouls on each floor (cells: the floors' cell keys in order; arrivals: [(x, y, z) points] a floor;
    keys {ghoul editor ID: record key}), each with the marker as its enable parent. Returns (ops, [[(edid, placed)]])."""
    import math
    rng = random.Random(seed * 131 + 7)
    ops, placed = [], []
    for n, (ck, kinds) in enumerate(zip(cells, GHOULS)):
        want = sum(c for _e, c in kinds)
        got = spots(gd, pr, ck, arrivals[n], rng, want)
        floor, k = [], 0
        for edid, count in kinds:
            name = ghoul_name(n, edid)
            m = 0
            for _ in range(count):
                if k >= len(got):
                    break
                x, y, z = got[k]
                k += 1
                m += 1
                ops.append({'op': 'add', 'cell': ck, 'base': keys[name], 'p': [round(x, 1), round(y, 1), round(z + 4, 1), 0.0, 0.0,
                                                                              round(rng.uniform(0, math.tau), 4)], 's': 1.0,
                            'extra': {'props': {'parent': {'ref': marker, 'opposite': False, 'popin': False}}}})
            floor.append((name, m))
        placed.append(floor)
    return ops, placed


class Faces:
    """The court's people's faces, never one twice (huangland's pool, ourpeople's order)."""

    def __init__(self, gd, pr):
        import factionfolk as ff
        import huangland as HL
        self.gd, self.pr = gd, pr
        self.pool, used = HL.face_pool(gd, pr)
        self.used = {u for u in used if u}
        self.fac = ff._mod_key(pr, ff.FACTIONS['court'][0], 'FACT')
        if not self.fac:
            raise ValueError('the mod has no %s (factionfolk first)' % ff.FACTIONS['court'][0])
        self.taken = {(recordio.field(r, 'EDID') or '') for r in pr.records.values()}

    def person(self, kind, n, edid=None):
        """A court person of this kind, a fresh face: (record, editor ID), or None when no face is left."""
        import ourpeople as OP
        g = OP.COURT[kind]
        sex = g['sexes'][n % len(g['sexes'])]
        for j in range(len(g['races'])):
            race = g['races'][(n + j) % len(g['races'])]
            free = [f for f in self.pool.get((race, sex), []) if self.gd.key(f) not in self.used and not OP.NOT_FACES.search(self.gd.edid(f) or '')]
            if free:
                face = free[(n * 7) % len(free)]
                break
        else:
            return None
        self.used.add(self.gd.key(face))
        if edid is None:
            k = n + 1
            edid = 'FOLabKPCourt%s%02d' % (kind.capitalize(), k)
            while edid in self.taken:
                k += 1
                edid = 'FOLabKPCourt%s%02d' % (kind.capitalize(), k)
        self.taken.add(edid)
        return OP.court_person(self.gd, self.pr, face, edid, kind, n, self.fac), edid


def court_after_ops(gd, pr, cells, arrivals, marker, faces, seed=1):
    """The court's people on each floor (COURT_AFTER), placed off: each has the ghouls' marker as its enable parent, the
    opposite way, so they come when the quest switches the marker off. (ops: their records with keys taken, then their
    refs; report {floor: {kind: n}})."""
    import math
    from activity import _Reserve
    res = _Reserve(pr)
    rng = random.Random(seed * 977 + 3)
    out, rep, count = [], {}, {}
    for n, (ck, want) in enumerate(zip(cells, COURT_AFTER)):
        got = spots(gd, pr, ck, arrivals[n], rng, sum(want.values()))
        k, rep[n] = 0, {}
        for kind, many in want.items():
            for _ in range(many):
                if k >= len(got):
                    break
                made = faces.person(kind, count.get(kind, 0))
                count[kind] = count.get(kind, 0) + 1
                if not made:
                    continue
                key = res.add(made[0])
                x, y, z = got[k]
                k += 1
                out.append({'op': 'add', 'cell': ck, 'base': key, 'p': [round(x, 1), round(y, 1), round(z + 4, 1), 0.0, 0.0,
                                                                         round(rng.uniform(0, math.tau), 4)], 's': 1.0,
                            'extra': {'props': {'parent': {'ref': marker, 'opposite': True, 'popin': False}}}})
                rep[n][kind] = rep[n].get(kind, 0) + 1
    return res.ops + out, rep


def quest_ops(gd, pr, targets, watchman_npc, placed, refs):
    """The quest's records as ops (keys taken as planned): script, quest, two topics, two silent lines said by the
    watchman. targets {'floor<k>': ref key, 'watchman': ref key}; placed: ghoul_ops' [[(edid, n)]]; refs {editor ID: ref
    key} of the persistent refs the script names (the watchman, the marker), for compiling before they're written."""
    import api_quests as aq
    import api_scripts
    import newgame
    import questrec as qr
    from activity import _new_key
    if any(r.get('type') == 'QUST' and recordio.field(r, 'EDID') == QUEST for r in pr.records.values()):
        raise ValueError('the mod already has %s' % QUEST)
    keys = {k: _new_key(pr) for k in ('script', 'quest', 'ask', 'back')}
    stages, objectives = quest_text(len(placed))
    quest = qr.quest_record({'edid': QUEST, 'script': keys['script'], 'name': QUEST_NAME, 'flags': {'start_enabled': True},
                             'priority': 50, 'delay': 0.5,
                             'stages': [{'index': n, 'entries': [{'flags': {'complete': fin}, 'conditions': [], 'log': log, 'next': ''}]}
                                        for n, log, fin in stages],
                             'objectives': [{'index': n, 'text': text, 'targets': [{'target': targets[t], 'flags': 0, 'conditions': []}]}
                                            for n, text, t in objectives]})
    topic = lambda edid: qr.topic_record({'edid': edid, 'name': '', 'priority': 50.0, 'kind': 0,
                                         'quests': [{'quest': keys['quest'], 'links': []}]})
    topics = {k: topic(TOPICS[k]) for k in ('ask', 'back')}
    persistent = lambda edid: {'type': 'REFR', 'flags': newgame.PERSISTENT, 'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': edid}]}
    extra = {keys['quest']: quest, keys['ask']: topics['ask'], keys['back']: topics['back']}
    extra.update({k: persistent(e) for e, k in refs.items()})
    sc = api_scripts.scripts()
    c = sc.compile(script_source(placed), keys['script'], 'quest', extra)
    if not hasattr(c, 'subrecords'):
        raise ValueError('the quest script does not compile: %s' % (c,))
    script = sc._record_of(c, SCRIPT)
    out = [{'op': 'record', 'key': keys['script'], 'record': script}, {'op': 'record', 'key': keys['quest'], 'record': quest},
           {'op': 'record', 'key': keys['ask'], 'record': topics['ask']}, {'op': 'record', 'key': keys['back'], 'record': topics['back']}]
    lines = [aq.new_line_plain(gd, pr, keys[k], keys['quest'], watchman_npc, WORDS[k], goodbye=True) for k in ('ask', 'back')]
    out += [{'op': 'record_new', 'record': qr.info_record(dict(l, begin=None, end=None))} for l in lines]
    return out, {'keys': keys, 'script_bytes': len(c.data) if hasattr(c, 'data') else None}
