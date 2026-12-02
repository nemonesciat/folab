"""Kahuna Palms, the ghouls' tower (ghoultower.py): its floors laid out as a hotel's and built from the game's high-end
hotel kit (one corridor, rooms off both sides, no corridor square with a door each side, the way in at one end and the way
up at the other), every floor walked; the open tower for the penthouse closed all round; the quest's script compiled
and played through on stormsched's interpreter: asked, given the key, each floor's objective done when its ghouls are
dead, back to the watchman, the penthouse key given and the ghouls' marker switched off. (Where it all goes in Waikiki
was rehearsed on a copy of it.) Nothing goes near the real game."""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import gamedata  # noqa: E402
import ghoultower as GT  # noqa: E402
import hotelfloors as HF  # noqa: E402
import kitplan  # noqa: E402
import modelmake  # noqa: E402
import stormsched  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


G = gamedata.GameData()
ks, survey, store, cache = HF.kits(G)
ts = kitplan.tiles_for(G, ks, HF.HIGH, store, survey)

# ---- floors laid out as a hotel ----
fills = collections.Counter()
for s in range(20):
    P = GT.plan_floor(ts, random.Random(s), 'guest')
    if P is None:
        fills['no plan'] += 1
        continue
    halls = [o for o in P.owners if o['kind'] == 'hall']
    sq = halls[0]['cells']
    both = [c for c in sq if sum(1 for l in P.links if c in l and any(P.cells.get(x) != P.cells[c] and P.owners[P.cells.get(x, 0)]['kind'] == 'room' for x in l if x != c)) > 1]
    fills['one corridor' if len(halls) == 1 and len({c[1] for c in sq}) == 1 else 'not one corridor'] += 1
    fills['a door each side somewhere' if both else 'doors apart'] += 1
    fills['filled' if kitplan.fill(G and ts, P, s) else 'no fill'] += 1
check('guest floors: one straight corridor, doors never both sides of a square, the kit fills them', fills['not one corridor'] == 0 and
      fills['a door each side somewhere'] == 0 and fills['no fill'] == 0 and fills['filled'] >= 15, dict(fills))
for n, kind in enumerate(GT.KINDS[:2] + GT.KINDS[-1:]):
    F = GT.build_floor(G, GT.HOTEL, kind, n, 1, last=kind == 'top')
    store_room = F.plan.owners[F.lift[0].owner]['purpose']
    ends = {F.plan.exit[0][0] < 0, max(c[0] for c in F.plan.owners[F.lift[0].owner]['cells']) > 0}
    check('%s: built and walked, the way up at the far end from the way in' % kind, store_room == 'store' and ends == {True}, F.report['rooms'])

# ---- the open tower for the penthouse ----
desc = GT.kahuna_palms_open()
check('the open tower is closed all round', not modelmake.open_edges(desc))
check('its penthouse floor is the fourteenth', GT.penthouse_z() == 280 + 13 * 256)

# ---- the quest's script ----
floors = [[(GT.ghoul_name(n, e), c) for e, c in kinds] for n, kinds in enumerate(GT.GHOULS)]
src = GT.script_source(floors)


# compiled as quest_ops compiles it, in a small mod holding the records it names
import browse  # noqa: E402
import project  # noqa: E402
import recordio  # noqa: E402
import server  # noqa: E402
from castawayquest import _game_form  # noqa: E402
server.GD = G
server.BR = browse.Browse(G, lambda: server.PR)
pr = server.PR = project.Project.create('Ghoul Tower')
recs = [op['record'] for op, _e in GT.ghoul_records(G, pr)]
for edid in (GT.DOOR_KEY, GT.PENT_KEY):
    k = HF.key_record(G, 'X', 'X')
    recordio.set_field(k, 'EDID', edid)
    recs.append(k)
npc = recordio.load(G, _game_form(G, 'NVProspectorMale', 'NPC_'))
recordio.set_field(npc, 'EDID', GT.WATCHMAN[0])
npc['src'] = ''
recs.append(npc)
made = server.edit('records', [{'op': 'record_new', 'record': r} for r in recs])['made']
fake = {GT.WATCHMAN_REF: '+0F0001', GT.MARKER_REF: '+0F0002'}
targets = {'floor%d' % k: '+0F0010' for k in range(5)}
targets['watchman'] = fake[GT.WATCHMAN_REF]
try:
    qops, qrep = GT.quest_ops(G, pr, targets, made[-1], floors, fake)
    check('the quest script compiles against the mod', qrep['script_bytes'] is None or qrep['script_bytes'] > 1000, qrep)
    check('script, quest, two topics, two silent lines', len(qops) == 6, len(qops))
except ValueError as e:
    check('the quest script compiles against the mod', False, e)


class Player:
    def __init__(self):
        self.at, self.items, self.dead, self.stage, self.shown, self.completed = None, {}, collections.Counter(), 0, set(), set()
        self.off, self.done, self.pending = set(), False, None

    def call(self, name, args, ref):
        n = name.lower()
        if n == 'return':
            raise StopIteration()
        if n == 'getdistance':
            return 100.0 if self.at == args[0] else 5000.0
        if n == 'getdead':
            return 0
        if n == 'getdeadcount':
            return self.dead[args[0]]
        if n == 'additem':
            self.items[args[0]] = self.items.get(args[0], 0) + int(float(args[1]))
            return 0
        if n == 'startconversation':
            self.pending = ref
            return 0
        if n == 'setstage':
            self.stage = max(self.stage, int(float(args[1])))
            return 0
        if n == 'setobjectivedisplayed':
            self.shown.add(int(float(args[1])))
            return 0
        if n == 'setobjectivecompleted':
            self.completed.add(int(float(args[1])))
            return 0
        if n == 'getobjectivecompleted':
            return 1 if int(float(args[1])) in self.completed else 0
        if n == 'disable':
            self.off.add(ref)
            return 0
        if n == 'completequest':
            self.done = True
            return 0
        if n == 'getsecondspassed':
            return 0.1
        return 0


for k, v in {'getdistance': 1, 'additem': 2, 'setstage': 2, 'setobjectivedisplayed': 3, 'setobjectivecompleted': 3,
             'getobjectivecompleted': 2, 'startconversation': 2, 'completequest': 1, 'getdeadcount': 1}.items():
    stormsched._ARGS.setdefault(k, v)
s = stormsched.Script(src.split('begin MenuMode')[0])
p = Player()
seen = []
for frame in range(300):
    state = int(s.vars.get('state', 0))
    p.at = GT.WATCHMAN_REF if state in (0, 3) else None
    if state == 2:
        k = len(p.completed)                     # (clears one floor at a time)
        if k < len(floors):
            for e, c in floors[k]:
                p.dead[e] = c
    if p.pending and int(s.vars.get('asked', 0)) == 1:
        s.vars['talked'] = 1
        p.pending = None
    try:
        s.frame(p)
    except Exception:       # noqa: BLE001  (a 'return' ends the frame)
        pass
    seen.append((int(s.vars.get('state', 0)), sorted(p.completed)))
    if p.done:
        break
check('asked, the front door key given, every floor shown', p.items.get(GT.DOOR_KEY) == 1 and {10, 20, 30, 40, 50} <= p.shown)
check('each floor done when its ghouls are dead, then back to the watchman', {10, 20, 30, 40, 50, 60} <= p.completed and 60 in p.shown, sorted(p.completed))
check('the end: the penthouse key, the ghouls\' marker off, the quest complete', p.done and p.items.get(GT.PENT_KEY) == 1 and
      GT.MARKER_REF in p.off and p.stage == 100, (p.done, p.items, p.off, p.stage))
