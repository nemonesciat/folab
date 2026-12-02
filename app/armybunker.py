"""The second Ko'olau cave (the user, 26 Nov 2026, through the Workshop: "another type of cave", something to climb the mountains
for): a pre-war Army tunnel and bunker cut into a ridge of the north-west uplands, laid with the game's concrete service-tunnel
kit (`dungeons\\utility`) by kitplan, its way in a door into the mountain (rockdoor.py) up a climb.

What it holds keeps to decided lore (docs/waikiki-decisions.md): on 23 Oct 2077 the attack warning relayed from CINCPACFLT at
0322, the detonations at 0347, the plume out to sea, martial-law checkpoints at the H-3, Likelike and Pali tunnels. The
bunker's own name and its log are this step's, written into waikiki-decisions.md as "built 26 Nov, user may change".

- **Rooms** (`ROOMS`): the guard post at the door, the main gallery, ammunition stores, the supply store, the barracks, the
  mess, the command post (its terminal and the log), the generator room deepest. Each room keeps its name; kitlife lays this
  story's scenes (`SCENES`, story `army`, given) by name over what kitdress stood there from the game's own tunnels; a few
  rooms left wrecked (two hundred years shut), locks by depth, the command post's key elsewhere.
- **Loot** by band (far from the start: the higher band): the game's military containers with their levelled contents.
- **The terminal** (`TERMINAL`, terminals.py): a desk terminal standing in for the game's `STAND_IN` on the command post's desk.
- **Creatures** at rest (`CREATURES`, the island's mole rats): only in the deepest rooms, none near the door.

    make(game, kits, size, seed, store, cache, survey)   kitplan.generate's {'plan', 'made', 'items', 'walk'} or None
    ops(game, pr, kits, size, seed, store, cache, survey) {'ops', 'said', 'plan', 'g'} or {'note'}: ops for a place of the
                                                          mod's own ('$bunker'), keys taken now (activity._new_key)"""
import math
import random
import re

import kitdress as D
import kitlife
import kitplan as P

KIT = 'dungeons' + chr(92) + 'utility'
STORY_KEY = 'army'
NAME, EDID = 'Ridge Bunker', 'FOLabRidgeBunker'
MARKER_TYPE = 8                 # (worldrec.MARKER_TYPES: Military)
STAND_IN = 'CrimsonCaravanTerminal'     # (a desk terminal of the game's, TerminalDesk01.NIF: where ours stands, then swapped)
# rooms: (name, furnished as, width, depth, wing, on the main route)
ROOMS = [
    ('the guard post', 'entrance', (3, 4), (3, 4), None, True),
    ('the main gallery', 'workroom', (5, 7), (3, 4), None, True),
    ('an ammunition store', 'store', (3, 4), (3, 4), 'stores', False),
    ('an ammunition store', 'store', (3, 4), (3, 4), 'stores', False),
    ('the supply store', 'store', (3, 5), (3, 4), 'stores', False),
    ('the barracks', 'quarters', (4, 5), (3, 4), 'quarters', False),
    ('the mess', 'mess', (3, 5), (3, 4), 'quarters', False),
    ('the command post', 'office', (3, 4), (3, 4), 'command', False),
    ('the generator room', 'reactor', (5, 7), (4, 6), 'command', False),
]
SCENES = {
    'ammo stacks': [('CrateShippingMilitary', -70, 80, None, None), ('CrateShippingMilitary', 10, 80, None, None), ('AmmoBoxSTATIC', -70, 80, 0, 0),
                    ('LootAmmoBoxGenericLockNV', 75, 70, None, None)],
    'supply racks': [('CrateShippingMilitary', -60, 84, None, None), ('Footlocker01MilitaryNV', 60, 84, None, None), ('AmmoBoxSTATIC', -60, 84, 0, 0)],
    'bunks': [('BedFrame01BunkStatic', -50, 70, None, None), ('Footlocker01MilitaryNV', 60, 84, None, None)],
    'mess table': [('Table01', 0, 50, None, None), ('TinCan01', -20, 50, 0, 0), ('CoffeeMug01', 15, 52, 0, 0)],
    'command desk': [('DeskOfficeMetalNVNoAmmo', 0, 76, 2, None), (STAND_IN, 0, 76, 2, 0), ('ChairVaultStatic', 0, 20, 0, None)],
    'guard desk': [('DeskOfficeMetalStatic', 0, 76, 2, None), ('SandbagSingle', -70, 20, 1, None), ('SandbagSingle', 70, 20, 1, None)],
    'generator': [('ToolCabinetMetal', -70, 84, 2, None), ('Barrel01', 70, 70, 0, None)],
}
STORY = {'given': True, 'said': 'A pre-war Army bunker in the ridge, shut two hundred years.',
         'the guard post': ('guard desk',), 'an ammunition store': ('ammo stacks', 'ammo stacks'), 'the supply store': ('supply racks',),
         'the barracks': ('bunks', 'bunks', 'bunks'), 'the mess': ('mess table',), 'the command post': ('command desk',),
         'the generator room': ('generator',), 'the main gallery': (),
         'finds': {'an ammunition store': ('LootAmmoBoxGenericLockNV', 'Footlocker01MilitaryNV'), 'the supply store': ('LootFirstAidKitLockNV', 'Footlocker01MilitaryNV'),
                   'the barracks': ('Footlocker01MilitaryNV',), 'the command post': ('LootGunCabinetNVGunsLocked',), 'the generator room': ('VLootStashToolboxAbandonedHi',)}}
CREATURES = [('FOLabMongoose', 2)]     # (the island's own: a record of the mod's, found by editor ID; the game's mole rat if not)
CREATURES_ELSE = 'LvlWastelandMoleRat'
# (the user, 26 Nov 2026: "Stop using Mojave stuff". What the game's own tunnels bring that is the Mojave's: swapped for the base
# game's thing on the very same model, or left out)
SAME_MODEL = {'VHDUtlDoor01': 'UtlDoor01', 'AndaleStove': 'OvenRangeDirty01NoFood', 'NVDLC03LockerCabinetLOW': 'LockerCabinet02',
              'NVDLC03ToolCabinetMetalLOW': 'ToolCabinetMetal', 'NVDLC04LootCraftingStationLocker': 'ToolCabinetMetal'}
MOJAVE = re.compile(r'NCR|Legion|Vegas|Hoover|^VHD|^HV[A-Z]|Mojave|Nellis|^BoS|Brotherhood|Strip|Freeside|Primm|Goodsprings|Novac|Caesar|'
                    r'Kings|Powder|Followers|Khan|Fiend|Boomer|Lucky|Sloan|Jacobstown|Westside|McCarran|Searchlight|Nipton|Andale|'
                    r'Poster|Sarsaparilla|^SS[A-Z]|NightStalker|Cazador|ForceField|^NVDLC0[1-4]', re.I)
TERMINAL = """
Terminal: FOLabRidgeBunkerTerminal
Name: Command Post Terminal
Model: desk
Lock: average
Welcome:
  ROBCO INDUSTRIES UNIFIED OPERATING SYSTEM
    COPYRIGHT 2075-2077 ROBCO INDUSTRIES
  U.S. ARMY - RIDGE STORAGE SITE
  AUTHORIZED PERSONNEL ONLY
== Duty log, 10-22-2077
Says:
  Inventory complete. Ammunition stores sealed and counted.
  Generator test run, 40 minutes, no faults.
  Fog on the ridge all day. Road crew did not come up again.
== Duty log, 10-23-2077
Says:
  0322. Attack warning relayed from CINCPACFLT. All posts to
  readiness. Checkpoints at the tunnels report the roads held.
  0347. Detonations, city side. Lights failed, then the generator.
  0410. Wind northeast. The plume is going out to sea.
  Blast door shut. Holding here until relieved.
== Duty log, 10-24-2077
Says:
  No word from Fort Shafter. No word from anyone.
  Radio is static on every band.
== Duty log, 10-27-2077
Says:
  Water is fine. Food for weeks. Nobody has come up the ridge.
  Leaving the stores locked. Whoever reads this: the keys are
  where they always were.
"""


def _register():
    kitlife.SCENES.update(SCENES)
    kitlife.STORIES[STORY_KEY] = STORY


_register()


def program(size, rng):
    """The rooms as kitplan Specs: the guard post and the gallery on the main route, the wings off it going down, the
    generator room last and deepest."""
    out = []
    seen = set()
    for name, purpose, w, h, wing, main in ROOMS:
        n = (1 + size // 5) if name == 'the barracks' else 1
        for _ in range(n):
            out.append(P.Spec(purpose, w, h, main, fam='roomu' if main else 'room', wing=wing, name=name, stairs=purpose == 'reactor'))
    for s in out[2:]:
        s.down = True
        if s.wing and s.wing not in seen:
            seen.add(s.wing)
            s.stairs = True
    return out


def deepest_generator(g):
    plan = g['plan']
    low = min(c[2] for c in plan.squares())
    r = [o for o in plan.rooms() if o.get('name') == 'the generator room']
    if not r:
        return (0, -99)
    at = min(c[2] for c in r[0]['cells'])
    return (1 if at == low else 0, low - at)


def make(game, kits, size, seed, store, cache, survey):
    ts = P.tiles_for(game, kits, KIT, store, survey)
    if not ts.can['rooms']:
        return None
    best = None
    for k in range(6):
        prog = program(size, random.Random(seed + k * 271))
        g = P.generate(game, ts, seed=seed * 101 + k, cache=cache, program=prog, stairs=0.3, survey=survey, tries=4, story=STORY_KEY)
        if not g or not g['plan'].exit:
            continue
        names = {o.get('name') for o in g['plan'].rooms()}
        if not {'the guard post', 'the command post', 'the generator room'} <= names:
            continue
        score = deepest_generator(g) + (len(g['plan'].rooms()),)
        if best is None or score > best[0]:
            best = (score, g)
            if score[0] == 1 and len(g['plan'].rooms()) >= len(prog) - 1:
                break
    return best[1] if best else None


def island_only(game, items):
    """The Mojave's things out of what the furnishing stood (`SAME_MODEL` swapped, the rest of `MOJAVE` left out; lights,
    whose names are only colours, and the way out kept). Changes items in place; {'swapped': {..}, 'left out': {..}}."""
    swap = {}
    for old, new in SAME_MODEL.items():
        fo = next((f for f, (_i, r) in game.forms.items() if game.edid(f) == old), None)
        fn = next((f for f, (_i, r) in game.forms.items() if game.edid(f) == new), None)
        if fo is not None and fn is not None:
            swap[game.key(fo)] = (game.key(fn), old)
    rep = {'swapped': {}, 'left out': {}}
    keep = []
    for it in items:
        if it.key in swap:
            rep['swapped'][swap[it.key][1]] = rep['swapped'].get(swap[it.key][1], 0) + 1
            it.key = swap[it.key][0]
            keep.append(it)
            continue
        try:
            f = game.from_key(it.key)
            e = game.edid(f) or ''
            tag = game.forms[f][1].tag
        except Exception:
            keep.append(it)
            continue
        if tag != 'LIGH' and it.what != 'exit' and e != STAND_IN and MOJAVE.search(e):
            rep['left out'][e] = rep['left out'].get(e, 0) + 1
            continue
        keep.append(it)
    items[:] = keep
    return rep


def creatures(game, g, rng, own=None):
    """A few of the island's creatures at rest in the deepest rooms, on the floor the walk found: Items. None near the door."""
    plan = g['plan']
    out = []
    rooms = sorted(plan.rooms(), key=lambda o: min(c[2] for c in o['cells']))
    want = [o for o in rooms if o.get('name') in ('the generator room', 'the supply store', 'an ammunition store')]
    own = own or {}

    def key_of(e):
        if e in own:
            return own[e]
        f = next((fid for fid, (_i, r) in game.forms.items() if r.tag in ('CREA', 'NPC_') and game.edid(fid) == e), None)
        return game.key(f) if f is not None else None
    for e, n in CREATURES:
        k = key_of(e) or key_of(CREATURES_ELSE)
        if k is None:
            continue
        for o in want[:n]:
            cells = [c for c in o['cells'] if c not in plan.air]
            c = cells[len(cells) // 2]
            out.append((k, c, rng.uniform(0, math.tau)))
    return out


def ops(game, pr, kits, size, seed, store, cache, survey):
    """As changes for a place of the mod's own named '$bunker' (its record_new made by the caller first): {'ops', 'said',
    'plan', 'g', 'terminal', 'exit_op'} or {'note'}."""
    import terminals
    from activity import _new_key
    g = make(game, kits, size, seed, store, cache, survey)
    if not g:
        return {'note': 'No bunker walked clean this time: try another seed.'}
    ts = P.tiles_for(game, kits, KIT, store, survey)
    plan = g['plan']
    # the terminal: its records first, keys taken now
    forms = terminals.mod_forms(game, pr)
    spec = terminals.plan(TERMINAL)
    t_ops, t_keys = terminals.ops(game, pr, spec, forms)
    out = []
    for o in t_ops:
        k = _new_key(pr)
        e = __import__('recordio').field(o['record'], 'EDID')
        assert k == t_keys[e], (k, e)
        out.append({'op': 'record', 'key': k, 'record': o['record']})
    term_key = t_keys[spec['edid']]
    island = island_only(game, g['items'])
    stand = next((f for f, (_i, r) in game.forms.items() if r.tag == 'TERM' and game.edid(f) == STAND_IN), None)
    swapped = 0
    for it in g['items']:
        if stand is not None and it.key == game.key(stand):
            it.key = term_key
            swapped += 1
    # the key the command post's lock needs (kitlife's '$made')
    rep = P._report(ts, plan, g['made'], (0.0, 0.0, 0.0), 'a', g['items'])
    rep = P._with_key(game, rep, seed)
    body = rep['ops']
    if body and body[0]['op'] == 'record_new':
        import recordio
        recordio.set_field(body[0]['record'], 'FULL', 'Bunker Key')
    exit_op = None
    for o in body:
        if o['op'] != 'record_new':
            o['cell'] = '$bunker'
        if o.get('exit'):
            o['name'] = 'bunkerx'
            exit_op = o
    # creatures at rest, deepest in, on the floor
    import recordio as recordio_
    rng = random.Random(seed)
    lows = {c: c[2] * plan.rise + ts.floor for c in plan.squares()}
    own = {recordio_.field(r, 'EDID'): k for k, r in pr.records.items() if r.get('type') == 'CREA'}
    critters = creatures(game, g, rng, own)
    for base, c, rz in critters:
        body.append({'op': 'add', 'cell': '$bunker', 'base': base, 'p': [round(c[0] * ts.step, 1), round(c[1] * ts.step, 1), round(lows[c] + 12.0, 1), 0.0, 0.0, round(rz, 3)], 's': 1})
    said = '%s %s Terminal on the command post\'s desk: %s.' % (STORY['said'], rep['said'], 'yes' if swapped == 1 else 'NOT PLACED (%d)' % swapped)
    said += ' Mojave things: swapped %s, left out %s. Creatures: %s.' % (island['swapped'], island['left out'], [c[0] for c in critters])
    return {'ops': out + body, 'said': said, 'plan': plan, 'g': g, 'terminal': spec['edid'], 'terminal_placed': swapped, 'exit_op': exit_op, 'ts': ts,
            'island': island, 'creatures': [c[0] for c in critters]}
