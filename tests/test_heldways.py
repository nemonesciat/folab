"""The skill ways laid onto a mod that has the held-land steps already (heldwatch._Ways, the user's rule of 25 Nov 2026:
many ways through every quest). The steps are put in as first installed (WAYS False), then catchers_ways and
collectors_ways: what comes out must match what a fresh step makes (test_heldwatch), the lines leading to the new
topics offer them, the jobs' scripts keep their variables' numbers. Checked from the written plugin. Nothing near the game."""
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
import questrec as qr  # noqa: E402
import recordio  # noqa: E402
import repstanding as RS  # noqa: E402
import server  # noqa: E402
import tes4  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


G = server.GD = gamedata.GameData()
server.BR = browse.Browse(G, lambda: server.PR)
pr = server.PR = project.Project.create('Held Ways Test')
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
HW._Step.WAYS = False                       # (as the steps were first installed)
try:
    try:
        HW.step('catchers_ways').plan(G, pr)
        check('the ways before the step are refused', False)
    except ValueError:
        check('the ways before the step are refused', True)
    rc = HW.step('catchers').apply(pr, G, PC)
    rt = HW.step('collectors').apply(pr, G, PT)
finally:
    HW._Step.WAYS = True
check('as first installed: 38 catchers\' lines, 12 collectors\' (no ledger: the tally at the yard)', rc['lines'] == 38 and rt['lines'] == 12, (rc['lines'], rt['lines']))
job_script = lambda: pr.records[recordio.field(pr.records[HW._mod_key(pr, 'FOLabACatch', 'QUST')], 'SCRI')]
before = HW._vars(job_script())
undo0 = len(pr.undo_stack)
wc = HW.step('catchers_ways')
check('the ways see both bands', len(wc.plan(G, pr)['rows']) == 2)
w1 = wc.apply(pr, G)
w2 = HW.step('collectors_ways').apply(pr, G)
check('each is one Undo', len(pr.undo_stack) == undo0 + 2)
check('catchers: 3 topics, 12 lines, the new choices on 10 lines', len(w1['made']) == 3 and w1['lines'] == 12 and w1['choices_on'] == 10, w1)
check('collectors: 3 topics, 6 lines, the new choices on 2 lines', len(w2['made']) == 3 and w2['lines'] == 6 and w2['choices_on'] == 2, w2)
check('the totals match a fresh step (50 and 18 lines)', rc['lines'] + w1['lines'] == 50 and rt['lines'] + w2['lines'] == 18)
after = HW._vars(job_script())
check('the job\'s variables keep their numbers, the new ones after', all(after[k] == v for k, v in before.items())
      and min(after['sick'], after['loose']) > max(before.values()), (before, after))
try:
    HW.step('catchers_ways').apply(pr, G)
    check('laying them on twice is refused', False)
except ValueError:
    check('laying them on twice is refused', True)
T = {w: HW._mod_key(pr, 'FOLabCatchers%s' % w.capitalize(), 'DIAL') for w in ('pay', 'cough', 'come', 'take', 'sick', 'free', 'pick')}
U = {w: HW._mod_key(pr, 'FOLabTributeDay%s' % w.capitalize(), 'DIAL') for w in ('help', 'mend', 'rob', 'wired', 'pick')}
said = {}
for k, r in pr.records.items():
    if r.get('type') == 'INFO':
        said.setdefault(recordio.field(r, 'NAM1'), []).append(qr.info_plain(r)['choices'])
check('stopped: Medicine\'s cough after paying', all(c.index(T['cough']) == c.index(T['pay']) + 1 for c in said[HW.WORDS['c_hold']]))
check('the one they\'re after: the sick ruse before running', all(c.index(T['sick']) + 1 == c.index(T['free']) for c in said[HW.WORDS['d_hello']]))
check('in the cage: Lockpick', all(c == [T['pick']] for c in said[HW.WORDS['d_caged']]))
check('the collectors\' hail: mend after help, wired after rob',
      all(c.index(U['mend']) == c.index(U['help']) + 1 and c.index(U['wired']) == c.index(U['rob']) + 1 for c in said[HW.WORDS['t_hail']]))
check('the tithe: Lockpick', all(c == [U['pick']] for c in said[HW.WORDS['tithe']]))

os.makedirs(project.BUILD_DIR, exist_ok=True)
out = os.path.join(project.BUILD_DIR, 'Held Ways Test.esp')
espwrite.write(G, pr, out)
g = gamedata.GameData(plugins=list(gamedata.OFFICIAL) + [out])
i = len(g.plugins) - 1
mine = {tes4.zstr(g.fields(f).get('EDID', b'')): f for f, (n, r) in g.forms.items() if n == i}
allsubs = lambda e: list(tes4.iter_subrecords(g.plugins[i].data(g.forms[mine[e]][1])))
js = b' '.join(d for t, d in allsubs('FOLabACatchScript') if t == 'SCTX')
check('A Catch\'s script frees the sick and the picked without a fight', b'sick == 1' in js and b'loose == 1' in js and b'SetStage FOLabACatch 65' in js)
check('A Catch has stage 65', sum(1 for t, _d in allsubs('FOLabACatch') if t == 'INDX') == 6)
gs = b' '.join(d for t, d in allsubs('FOLabTributeGuardScript') if t == 'SCTX')
check('Tribute Day\'s script lets a picked tithe go', b'loose == 1' in gs and b'FOLabTithe01Ref.Disable' in gs)
skills = {}
for f, (n, r) in g.forms.items():
    if n == i and r.tag == 'INFO':
        d = dict(tes4.iter_subrecords(g.plugins[n].data(r)))
        if 'KNAM' in d:
            av = g.edid(g.forms[struct.unpack('<I', d['KNAM'])[0]][1].formid) if False else struct.unpack('<I', d['KNAM'])[0]
            skills[av] = skills.get(av, 0) + 1
check('the new lines name four skills besides Speech', len(skills) == 5, skills)
s = health.check_file(g, out)['summary']
check('the plugin passes health with no errors', s.get('error', 0) == 0, s)
