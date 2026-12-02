"""The court's people in its held lands (heldwatch.py), as dangers and as jobs, in a small mod of its own: the standing step
first, then the catchers and the collectors, each one Undo with a given plan (plan() reads the concept map over Waikiki).
Checked from the written plugin:
- the tribute cycle (21 days: catchers out the 3 days before, collectors on the day);
- the leaders' stopping scripts, the bands' patrol walks ending at the cages and the yard;
- the jobs, A Catch and Tribute Day: their stages, objectives, map markers and scripts;
- the lines' checks and costs.
Nothing near the real game."""
import collections
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import browse  # noqa: E402
import espwrite  # noqa: E402
import gamedata  # noqa: E402
import health  # noqa: E402
import heldwatch as HW  # noqa: E402
import project  # noqa: E402
import recordio  # noqa: E402
import repstanding as RS  # noqa: E402
import server  # noqa: E402
import tes4  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


G = server.GD = gamedata.GameData()
server.BR = browse.Browse(G, lambda: server.PR)
pr = server.PR = project.Project.create('Held Watch Test')
world = next(w for c, w in G.ext_cells.items() if G.edid(w) == 'WastelandNV')
x0, y0 = -18 * 4096.0 + 2000, 2000.0
RS.apply(pr, G)
ring = lambda x, y: [[x + dx, y + dy, 9000.0] for dx, dy in ((0, 0), (900, 0), (900, 900), (0, 900))]
band = lambda x, y, n: [[x + 150.0 * k, y - 200, 9000.0] for k in range(n)]
hold = [x0 + 3000, y0 + 3000, 9000.0]
PC = {'world': G.key(world), 'skipped': [], 'hold': hold,
      'rows': [{'ring': ring(x0, y0), 'people': band(x0, y0, 3), 'drifter': [x0 + 1800, y0, 9000.0]},
               {'ring': ring(x0 + 2000, y0), 'people': band(x0 + 2000, y0, 3), 'drifter': [x0 + 2000, y0 + 1800, 9000.0]}]}
PT = {'world': G.key(world), 'skipped': [], 'hold': hold,
      'rows': [{'route': ['A', 'B'], 'ring': ring(x0, y0 + 2000), 'people': band(x0, y0 + 2000, 2), 'yard': [x0 + 2500, y0 + 2500, 9000.0],
                'tithe': [x0 + 3200, y0 + 3000, 9000.0]}]}

catch, coll = HW.step('catchers'), HW.step('collectors')
check('each step voices its quest and its job', catch.VOICE == ['FOLabCatchers', 'FOLabACatch'] and coll.VOICE == ['FOLabTributeDay', 'FOLabTributeGuard'])
undo0 = len(pr.undo_stack)
rc = catch.apply(pr, G, PC)
check('catchers: one Undo', len(pr.undo_stack) == undo0 + 1)
check('catchers: 14 lines a leader and 11 for the one they\'re after, two bands', rc['lines'] == 50, rc['lines'])
check('catchers: the cages marker, 2 walks of 5 markers, 6 men and 2 drifters placed', rc['placed'] == 1 + 10 + 6 + 2, rc['placed'])
# (the tribute ledger first, as the live mod has it: the round's tally is handed in at its terminal)
import tributeledger as TL  # noqa: E402
lcell = G.key(G.grid(world)[(int(x0 // 4096), int(y0 // 4096))])
lops, _lrep = TL.ops(G, pr, ([{'what': 'ledger', 'cell': lcell, 'place': 'here', 'spot': (x0 + 2600, y0 + 2600, 9000.0, 0.0), 'near': {}}], []))
pr.apply(TL.LABEL, lops)
undo0 = len(pr.undo_stack) - 1
rt = coll.apply(pr, G, PT)
check('collectors: one Undo more', len(pr.undo_stack) == undo0 + 2)
check('collectors: 14 lines for a collector and three for the tithe; the tally goes in at the ledger', rt['lines'] == 17 and rt['ledger'], rt['lines'])
check('collectors carry goods', len(rt['goods']) >= 3, rt['goods'])
try:
    catch.apply(pr, G, PC)
    check('a second run is refused', False)
except ValueError:
    check('a second run is refused', True)
twice = [e for e, n in collections.Counter(recordio.field(r, 'EDID') for r in pr.records.values() if recordio.field(r, 'EDID')).items() if n > 1]
check('no editor ID made twice', not twice, twice)

os.makedirs(project.BUILD_DIR, exist_ok=True)
out = os.path.join(project.BUILD_DIR, 'Held Watch Test.esp')
espwrite.write(G, pr, out)
g = gamedata.GameData(plugins=list(gamedata.OFFICIAL) + [out])
i = len(g.plugins) - 1
mine = {tes4.zstr(g.fields(f).get('EDID', b'')): f for f, (n, r) in g.forms.items() if n == i}
fid = lambda e: g.forms[mine[e]][1].formid
subs = lambda e: dict(tes4.iter_subrecords(g.plugins[i].data(g.forms[mine[e]][1])))
allsubs = lambda e: list(tes4.iter_subrecords(g.plugins[i].data(g.forms[mine[e]][1])))
lead = subs('FOLabCatcher01')
check('a catcher: his own script, the catchers\' faction, the patrol package',
      struct.unpack('<I', lead['SCRI'])[0] == fid('FOLabCatcher01Script') and struct.unpack('<I', lead['SNAM'][:4])[0] == fid('FOLabCatchersFaction')
      and struct.unpack('<I', lead['PKID'])[0] == fid('FOLabCatchersPatrol'))
check('the one they\'re after is nobody\'s: no faction, no script', 'SNAM' not in subs('FOLabCatchDrifter01') and 'SCRI' not in subs('FOLabCatchDrifter01'))
ls = subs('FOLabCatcher01Script')['SCTX']
check('he stops you within 700 once a day, at night or when the court watches you, not in safe land, not on a catch',
      b'GetDistance player < 700' in ls and b'GameHour >= 20' in ls and b'GameHour < 5' in ls and b'bandcourt <= 1' in ls
      and b'GetDistance FOLabCatchersHoldRef > 10649' in ls and b'FOLabACatch.on == 0' in ls
      and b'StartConversation player GREETING' in ls and b'until0 to GameDaysPassed + 1' in ls)
qs = subs('FOLabCatchersScript')['SCTX']
check('the catchers are out the 3 days before tribute day (a 21-day cycle), and a band you\'re out with stays',
      b'w to d / 21' in qs and b'c == 17' in qs and b'c == 19' in qs and b'mine == 1' in qs and b'FOLabCatcher01Ref2.Disable' in qs)
check('"come quietly": to the cages', b'player.MoveTo FOLabCatchersHoldRef' in qs)
js = subs('FOLabACatchScript')['SCTX']
check('A Catch: joined, the one they\'re after appears; taken, they follow you; at the cages, they wait',
      b'FOLabCatchDrifter01Ref.Enable' in js and b'FOLabCatchDrifter01Ref.AddScriptPackage FOLabCatchFollow' in js
      and b'FOLabCatchDrifter01Ref.MoveTo FOLabCatchersHoldRef' in js)
check('A Catch: on tribute night at the ship they go aboard; freed, the band turns on you',
      b'c == 20' in js and b'FOLabCatchDrifter01Ref.Disable' in js and b'SetStage FOLabACatch 40' in js
      and b'FOLabCatcher01Ref0.StartCombat player' in js and b'SetStage FOLabACatch 60' in js)
job = allsubs('FOLabACatch')
logs = b' '.join(d for t, d in job if t == 'CNAM')
check('A Catch: six stages with journal lines, three objectives', sum(1 for t, _d in job if t == 'INDX') == 6
      and sum(1 for t, _d in job if t == 'QOBJ') == 3 and b'dark work' in logs and b'ship' in logs)
srcs_job = b' '.join(d for t, d in job if t == 'SCTX')
check('A Catch pays, raises the court\'s favour, costs karma; freeing costs favour',
      b'player.AddItem Stimpak 3' in srcs_job and b'court + 5' in srcs_job and b'RewardKarma -50' in srcs_job and b'court - 10' in srcs_job)
refs = {}
for f, (n, r) in g.forms.items():
    if n == i and r.tag in ('ACHR', 'REFR'):
        refs[f] = (r, dict(tes4.iter_subrecords(g.plugins[n].data(r))))
named = {tes4.zstr(d['EDID']): (r, d) for r, d in refs.values() if 'EDID' in d}
tg = [d for t, d in job if t == 'QSTA']
check('A Catch\'s map markers: the one each band is after, then the cages', len(tg) == 4
      and struct.unpack('<I', tg[-1][:4])[0] == named['FOLabCatchersHoldRef'][0].formid)
cs = subs('FOLabCollector01Script')['SCTX']
check('a collector hails you only if he sees you, once a day', b'GetDetected player == 1' in cs and b'hailed0 to 1' in cs)
ds = subs('FOLabTributeDayScript')['SCTX']
check('tribute day: day 20 of 21, the collectors enabled on it, disabled otherwise', b'w to d / 21' in ds and b'c == 20' in ds
      and b'FOLabCollector01Ref0.Enable' in ds and b'FOLabCollector01Ref1.Disable' in ds)
gs = subs('FOLabTributeGuardScript')['SCTX']
check('Tribute Day: each settlement, then the yard, moves it on; a round you miss ends it',
      b'FOLabCollector01Ref0.GetDistance FOLabTributeStop01aRef < 600' in gs and b'FOLabTributeStop01bRef' in gs
      and b'FOLabTributeYard01Ref' in gs and b'SetStage FOLabTributeGuard 5' in gs and b'tally == 1' in gs)
check('every third round a person waits at the cages, taken aboard on tribute night', b'FOLabTithe01Ref.Enable' in gs and b'FOLabTithe01Ref.Disable' in gs
      and b'd / 63' in gs)
gj = allsubs('FOLabTributeGuard')
check('Tribute Day pays, makes you one of theirs', b'set FOLabTributeGuard.hired to 1' in b' '.join(d for t, d in gj if t == 'SCTX')
      and sum(1 for t, _d in gj if t == 'INDX') == 6)
want = ['FOLabCatchersHoldRef', 'FOLabCatcher01Ref0', 'FOLabCatcher02Ref2', 'FOLabCatchDrifter02Ref', 'FOLabCollector01Ref0', 'FOLabCollector01Ref1',
        'FOLabTributeStop01aRef', 'FOLabTributeStop01bRef', 'FOLabTributeYard01Ref', 'FOLabTithe01Ref']
check('every ref a script names is named and persistent', all(n in named and named[n][0].flags & tes4.PERSISTENT for n in want),
      [n for n in want if n not in named])
walkers = [d for r, d in refs.values() if r.tag == 'ACHR' and 'XLKR' in d]
check('every walker is linked to its walk', len(walkers) == 8, len(walkers))
marks = [d for r, d in refs.values() if r.tag == 'REFR' and 'XPRD' in d]
check('the walks\' markers wait and link on, the cages and the yard waiting longest', len(marks) == 15 and all('XLKR' in d for d in marks)
      and sum(struct.unpack('<f', d['XPRD'])[0] == 30.0 for d in marks) == 3, len(marks))
srcs = {}
for f, (n, r) in g.forms.items():
    if n == i and r.tag == 'INFO':
        sd = list(tes4.iter_subrecords(g.plugins[n].data(r)))
        q = struct.unpack('<I', dict(sd)['QSTI'])[0]
        srcs.setdefault(q, []).append((b''.join(v for t, v in sd if t == 'SCTX'), b''.join(v for t, v in sd if t == 'NAM1'), dict(sd)))
cl = srcs[fid('FOLabCatchers')]
check('catchers: refusing is a fight and costs the court\'s favour', sum(b'StartCombat player' in s and b'court - 10' in s for s, _w, _d in cl) == 2)
check('catchers: paying takes 2 Stimpaks; coming quietly sets taken', sum(b'RemoveItem Stimpak 2' in s for s, _w, _d in cl) == 2
      and sum(b'FOLabCatchers.taken to 1' in s for s, _w, _d in cl) == 2)
check('catchers: joining sets the band and the job going', sum(b'FOLabACatch.band to 1' in s and b'FOLabACatch.go to 1' in s for s, _w, _d in cl) == 2)
check('catchers: the skill lines name the skill (Speech, Medicine, Lockpick)', sum('KNAM' in d for _s, _w, d in cl) == 20, sum('KNAM' in d for _s, _w, d in cl))
jl = srcs[fid('FOLabACatch')]
check('the one they\'re after: four greetings each, then taken or freed', len(jl) == 8
      and sum(b'FOLabACatch.take to 1' in s for s, _w, _d in cl + jl) == 2 and sum(b'FOLabACatch.free to 1' in s for s, _w, _d in cl + jl) == 2,
      (len(jl), sum(b'FOLabACatch.take to 1' in s for s, _w, _d in cl + jl)))
tl = srcs[fid('FOLabTributeDay')]
check('collectors: robbing gives their goods and costs favour; a failed rob is a fight',
      sum(b'player.AddItem' in s and b'court - 10' in s for s, _w, _d in tl) == 3 and sum(b'StartCombat player' in s for s, _w, _d in tl) == 2)
check('collectors: helping costs a Stimpak and raises favour', sum(b'RemoveItem Stimpak 1' in s and b'court + 3' in s for s, _w, _d in tl) == 1)
check('collectors: guarding sets the route and the job going', sum(b'FOLabTributeGuard.go to 1' in s for s, _w, _d in tl) == 1)
term = allsubs('FOLabTributeLedgerTerminal')
check('the ledger has its pages and the tally item, which hands the tally in', b"Hand in a round's tally\0" in [d for t, d in term if t == 'ITXT']
      and sum(1 for t, _d in term if t == 'ITXT') == 4 and b'FOLabTributeGuard.tally to 1' in b' '.join(d for t, d in term if t == 'SCTX'))
check('the second objective of Tribute Day points at the ledger', len([d for t, d in gj if t == 'QSTA']) == 2)
check('no line says goodbye', all(not (struct.unpack_from('<H', d['DATA'], 2)[0] & 1) for v in srcs.values() for _s, _w, d in v))
# ways through by skill (the user's standing rule, 25 Nov 2026: many ways through every quest)
cs = subs('FOLabACatchScript')['SCTX']
check('catchers: a Medicine cough when stopped, a sick ruse and a picked cage free the one they\'re after without a fight',
      sum(b'FOLabACatch.sick to 1' in s for s, _w, _d in cl) == 2 and sum(b'FOLabACatch.loose to 1' in s for s, _w, _d in cl) == 2
      and b'sick == 1' in cs and b'SetStage FOLabACatch 65' in cs and b'loose == 1' in cs)
check('collectors: Repair mends the porter\'s pack for favour, Explosives scares them off the goods, Lockpick frees a tithe',
      sum(b'court + 3' in s and b'RemoveItem' not in s for s, _w, _d in tl) == 1
      and sum(b'FOLabTributeGuard.loose to 1' in s for s, _w, _d in tl) == 1 and b'loose == 1' in gs)
s = health.check_file(g, out)['summary']
check('the plugin passes health with no errors', s.get('error', 0) == 0, s)
check('safe land: 2.6 cells; tribute every 21 days', abs(HW.SAFE_CELLS * 4096 - 10649.6) < 1 and HW.CYCLE == 21 and HW.TRIBUTE == 20)
# the catchers are all men, leaders and crew, each his own record and face (the user, 25 Nov 2026)
catchers = [r for k, r in pr.records.items() if r.get('type') == 'NPC_' and recordio.field(r, 'EDID').startswith('FOLabCatcher')]
looks = [recordio.field(r, 'TPLT') for r in catchers]
flags = [next(f['value'] for s in r['subs'] if s['tag'] == 'ACBS' for f in s['fields'] if f.get('name') == 'Flags') for r in catchers]
check('the catchers: 2 leaders and 4 crew, each his own record', len(catchers) == 6, len(catchers))
check('every catcher is a man', all(not (v & 1) for v in flags))
faces_all = [recordio.field(r, 'TPLT') for r in pr.records.values() if r.get('type') == 'NPC_' and recordio.field(r, 'TPLT')]
check('no face used twice among the mod\'s people', len(faces_all) == len(set(faces_all)), [f for f in set(faces_all) if faces_all.count(f) > 1][:4])
check('the widened pool has men of each of the court\'s races', all(len(HW.men_faces(G, pr).get(r, ())) >= 10 for r in ('Hispanic', 'Asian', 'AfricanAmerican', 'Caucasian')),
      {r: len(v) for r, v in HW.men_faces(G, pr).items()})
