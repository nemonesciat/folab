"""The Pali Tunnels inside (the user, 26 Nov 2026 through the Workshop: "long, dark, half-collapsed road tunnels: wrecked
cars, a pre-war checkpoint and a collapse to climb round"; "they tie into the H-3/Likelike/Pali checkpoints"), laid from
tunnelset's pieces in a place of the mod's own. Twin bores, as the real Pali tunnels are:

- **Bore A** (x 0), `LENGTH` lengths of tunnel from the leeward end (y 0: the bulkhead with its service door, the pre-war
  checkpoint just inside it) to the windward end (fallen in, a way dug through it with the mine door). Fallen in across at
  `COLLAPSE`: no way past in A.
- **Bore B** (x `APART`), from `B_FROM` to `B_TO`, fallen in at both ends, a heap across one lane halfway (`HALF_FALLEN`).
- **Cross passages** at `CROSS`: the way round the collapse is through the first into B and back through the second.
- Wrecked cars along both bores (the game's hulks), the checkpoint's barricades, sandbags and cones; the game's levelled
  containers more and better the further in (`FINDS`: the checkpoint's locked footlocker, things in B, the best past the
  collapse); dim light (`LIGHTS`): the metro's ambient along the crown, red emergency lamps at the passages, a flickering
  lamp at the checkpoint. The island's own creatures at rest in B and by the windward end (`KEEPERS`).

    items(gd, pr, keys, rng)   [(base, [x, y, z, rx, ry, rz], scale, kind, extra)], {'doors': {...}, ...}
    walk(gd, items, made)       walkcheck's report over everything placed, from the leeward door to the windward one
    ops(...)                    'add' ops for the place '$tunnel' (the doors named 'tunnelw', 'tunnele')"""
import math
import random

import tunnelset as TS

S = TS.STEP
LENGTH = 14
COLLAPSE = 8                # (A fallen in across its 9th length)
CROSS = (5, 11)
B_FROM, B_TO = 3, 13        # (B's lengths: from its 4th to its 13th)
HALF_FALLEN = 8
APART = TS.APART
CAR_SHARE = 0.55            # (lengths with a wreck in them)
CARS = ['Car01HulkBodyStatic', 'Car03HulkBodyStatic', 'Car03HulkBodyStatic02', 'Car10HulkBodyStatic', 'Motorcycle01HulkBodyStatic']
CHECKPOINT = [('JerseyBarricade01', -300.0, 700.0, 0.0), ('JerseyBarricade02', -120.0, 700.0, 0.0), ('JerseyBarricade01', 120.0, 760.0, 0.1),
              ('JerseyBarricade03', 300.0, 700.0, 0.0), ('SandbagStraight', -260.0, 520.0, 0.0), ('SandbagStraight', 260.0, 520.0, 0.0),
              ('Sandbag90degrees', 420.0, 560.0, 1.57), ('Barrier01', 0.0, 900.0, 0.0), ('TrafficCone01', -200.0, 1000.0, 0.3),
              ('TrafficCone01', 200.0, 1040.0, 1.0), ('TrafficCone01', 30.0, 1180.0, 0.0)]
# (where along the tunnel, which bore, the game's container, lock level or 0)
FINDS = [(0.55, 'A', 'LootFootlockerMilitaryLock', 25), (0.9, 'A', 'LootAmmoBoxBulletsRND', 0),
         (5.6, 'B', 'VLootRNDDuffleBagNVGen12', 0), (7.4, 'B', 'SuitCase03', 0), (9.6, 'B', 'LootAmmoBoxGenericNV', 0),
         (12.6, 'A', 'LootFootlockerMilitaryLock', 50), (13.2, 'A', 'LootAmmoBoxBulletsRNDLock', 50)]
LIGHTS = 'DemoMetroLight1024', 'MetroLightRed01', 'MALightAmbYellowFlicker'
KEEPERS = [('FOLabMongoose', 'B', 7.0), ('FOLabMongoose', 'B', 10.0), ('FOLabCaneToad', 'A', 12.4)]
DOOR, FRAME, MINE_DOOR = 'UtlDoor01', 'CaveExitDoorFrame', 'CaveDoor01'


def _key(gd, edid, tags=None):
    f = next((f for f, (_i, r) in gd.forms.items() if (tags is None or r.tag in tags) and gd.edid(f) == edid), None)
    return gd.key(f) if f is not None else None


def _mod_key(pr, edid):
    import recordio
    return next((k for k, r in pr.records.items() if (recordio.field(r, 'EDID') or '') == edid), None)


def items(gd, pr, keys, rng):
    """Everything in the place. keys: {piece: base key or '$model_<piece>'}. Returns (things, report): each thing
    {'base', 'p', 's', 'kind', 'extra', 'name'}."""
    out, rep = [], {'cars': 0, 'finds': [], 'keepers': [], 'lights': 0, 'missing': []}

    def put(base, x, y, z, rz, kind='thing', s=1.0, extra=None, name=None, rx=0.0, ry=0.0):
        if base is None:
            rep['missing'].append(kind)
            return None
        t = {'base': base, 'p': [round(x, 1), round(y, 1), round(z, 1), round(rx, 4), round(ry, 4), round(rz % math.tau, 4)], 's': s, 'kind': kind, 'extra': extra, 'name': name}
        out.append(t)
        return t

    def bx(bore):
        return 0.0 if bore == 'A' else APART
    # the bores
    for i in range(LENGTH):
        put(keys['tunnel_bore_cross' if i in CROSS else 'tunnel_bore'], 0.0, (i + 0.5) * S, 0.0, 0.0, 'piece')
    for i in range(B_FROM, B_TO):
        put(keys['tunnel_bore_cross' if i in CROSS else 'tunnel_bore'], APART, (i + 0.5) * S, 0.0, math.pi if i in CROSS else 0.0, 'piece')
    for i in CROSS:
        put(keys['tunnel_passage'], TS.HALF, (i + 0.5) * S, 0.0, math.pi / 2, 'piece')
    # the ends: the leeward bulkhead and door; A's windward end fallen in with the way dug through; the collapse in A; B's ends
    put(keys['tunnel_end_door'], 0.0, 0.0, 0.0, math.pi, 'piece')
    put(_key(gd, DOOR, ('DOOR',)), 0.0, -TS.DOOR_AT, 0.0, math.pi, 'door', name='tunnelw')
    put(keys['tunnel_collapse_door'], 0.0, LENGTH * S, 0.0, 0.0, 'piece')
    put(_key(gd, FRAME, ('STAT',)), 0.0, LENGTH * S, 0.0, math.pi / 2, 'piece')
    put(_key(gd, MINE_DOOR, ('DOOR',)), 0.0, LENGTH * S, 0.0, math.pi, 'door', name='tunnele')
    put(keys['tunnel_collapse'], 0.0, (COLLAPSE + 0.5) * S, 0.0, 0.0, 'piece')
    put(keys['tunnel_collapse'], APART, B_FROM * S - 40.0, 0.0, 0.0, 'piece')
    put(keys['tunnel_collapse'], APART, B_TO * S + 40.0, 0.0, 0.0, 'piece')
    # half fallen in B: a heap across the -x lane
    put(_key(gd, 'RubblePile01', ('STAT',)), APART - 260.0, (HALF_FALLEN + 0.5) * S, -20.0, 1.2, 'thing', s=0.55)
    put(_key(gd, 'ConcreteSlab01', ('STAT',)), APART - 120.0, (HALF_FALLEN + 0.3) * S, 0.0, 0.7, 'thing', rx=0.25)
    # the checkpoint, inside the leeward door
    for edid, x, y, rz in CHECKPOINT:
        put(_key(gd, edid), x, y, 0.0, rz, 'thing')
    # wrecks: in a lane, nose along the road, a little askew; not in the collapse's length or a passage's
    lanes = []
    for i in range(1, LENGTH):
        if i not in CROSS and abs(i - COLLAPSE) > 0:
            lanes.append(('A', i))
    for i in range(B_FROM + 1, B_TO - 1):
        if i not in CROSS and i != HALF_FALLEN:
            lanes.append(('B', i))
    rng.shuffle(lanes)
    for bore, i in lanes[:int(len(lanes) * CAR_SHARE)]:
        side = rng.choice((-1, 1))
        put(_key(gd, rng.choice(CARS), ('STAT',)), bx(bore) + side * rng.uniform(190, 230), (i + rng.uniform(0.25, 0.75)) * S, 0.0,
            rng.choice((0.0, math.pi)) + math.pi / 2 + rng.uniform(-0.25, 0.25), 'thing')
        rep['cars'] += 1
    # finds, by how far in
    for at, bore, edid, lock in FINDS:
        x = bx(bore) + rng.choice((-1, 1)) * rng.uniform(470, 520)        # (on the walkway, by the wall)
        extra = {'props': {'lock': {'level': lock, 'key': None, 'leveled': False}}} if lock else None
        if put(_key(gd, edid, ('CONT',)), x, at * S, TS.KERB, rng.uniform(0, math.tau), 'cont', extra=extra):
            rep['finds'].append((edid, bore, at, lock))
    # lights
    amb, red, flick = (_key(gd, e, ('LIGH',)) for e in LIGHTS)
    for i in range(0, LENGTH, 3):
        put(amb, 0.0, (i + 0.5) * S, 520.0, 0.0, 'light')
    for i in range(B_FROM, B_TO, 3):
        put(amb, APART, (i + 0.5) * S, 520.0, 0.0, 'light')
    for i in CROSS:
        put(red, TS.HALF + 440.0, (i + 0.5) * S, 280.0, 0.0, 'light')
    put(flick, 0.0, 600.0, 360.0, 0.0, 'light')
    rep['lights'] = sum(1 for t in out if t['kind'] == 'light')
    # keepers: at rest, far from both doors
    for edid, bore, at in KEEPERS:
        k = _mod_key(pr, edid) if pr else None
        if put(k, bx(bore) + rng.uniform(-150, 150), at * S, 8.0, rng.uniform(0, math.tau), 'actor'):
            rep['keepers'].append((edid, bore, at))
    return out, rep


def arrive_west():
    """Inside the leeward door, facing in."""
    return [0.0, 160.0, 16.0, 0.0, 0.0, 0.0]


def arrive_east():
    """Inside the windward door, facing back into the tunnel."""
    return [0.0, LENGTH * S - 200.0, 16.0, 0.0, 0.0, math.pi]


def walk(gd, things, nif_of):
    """walkcheck over every solid thing (pieces from their own new models, nif_of {base: bytes}; the game's by key; actors
    and lights left out), from inside the leeward door. Goals: the far end of each bore's open part, the passages, the
    windward door."""
    import walkcheck
    its = []
    for t in things:
        if t['kind'] in ('actor', 'light'):
            continue
        p = t['p']
        it = {'pos': tuple(p[:3]), 'rot': tuple(p[3:6]), 'scale': t['s'], 'label': str(t['base'])}
        if t['base'] in nif_of:
            it['nif'] = nif_of[t['base']]
        else:
            it['base'] = t['base']
        its.append(it)
    goals = [('the checkpoint', (0.0, 1300.0, 0.0)), ('A before the collapse', (0.0, (COLLAPSE + 0.1) * S, 0.0)),
             ('the first cross passage', (APART / 2, (CROSS[0] + 0.5) * S, TS.KERB)), ('B past the half fall', (APART, (HALF_FALLEN + 0.9) * S, 0.0)),
             ('the second cross passage', (APART / 2, (CROSS[1] + 0.5) * S, TS.KERB)), ('A past the collapse', (0.0, (COLLAPSE + 1.2) * S, 0.0)),
             ('the windward door', (0.0, LENGTH * S - 120.0, 0.0))]
    return walkcheck.walk(gd, its, ground=None, starts=[tuple(arrive_west()[:3])], goals=goals)
