"""north_folk_into_waikiki.py [real] [--home H] [--app A] [--dry]: the Huáng's north given people, names and trade (northfolk.py).

One Undo, "The north's people": Kailua's and Kāneʻohe's map markers, elders, courtyard Nongmin, farmers, Shouwei at the
town's edge and one walking the yards, a trader each with a merchant chest; then the Huáng's own lines for the new people
(huangland.lines: a Mandarin greeting; huangtalk: goodbyes, hellos, idle chatter and the combat and reaction barks), all in
the same Undo; then every new line voiced (Mandarin by Kokoro's Chinese voices, the traders' broken English as api_voices
voices English). Then the checks (northfolk.check, no north Huáng without lines of their own, every new line with its
.ogg and .lip) and, on a rehearsal, the plugin written and the gap map run on it.

Without `real` it rehearses on D:\\FOLabScratch\\northfolk\\home: the json and journal fresh from base\\ each run (base\\
is a plain copy of the live mod's files, real copies, no links), the rest mirrored from base\\. `--dry`: plan and report,
nothing applied. `real`: game, FOLab, MO2, GECK and nv-rs closed; backed up first; the story session runs it. Its backup goes to D:\\FOLab-backups (`--backups` for another folder), never C:."""
import os
import shutil
import subprocess
import sys
import time

ARGS = sys.argv[1:]
REAL = 'real' in ARGS
DRY = '--dry' in ARGS


def opt(name, default):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


REAL_HOME = r'C:\Users\AMD RYZEN\Claude Code Projects\FOLab\packaging\out\FOLab'
BASE = r'D:\FOLabScratch\northfolk\base'
SCRATCH = r'D:\FOLabScratch\northfolk\home'
BACKUPS = opt('--backups', r'D:\FOLab-backups')  # step backups on D:, never C: (FOLab-KEEP.md, 24 Nov 2026)
APP = opt('--app', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app'))
HOME = opt('--home', REAL_HOME if REAL else SCRATCH)
LABEL = "The north's people"
t0 = time.time()
sys.stdout.reconfigure(encoding='utf-8')
say = lambda *a: print('%5.0fs' % (time.time() - t0), *a, flush=True)
if REAL:
    running = subprocess.run(['tasklist'], capture_output=True, text=True).stdout.lower()
    busy = [n for n in ('falloutnv.exe', 'folab.exe', 'play.exe', 'modorganizer.exe', 'geck.exe', 'nvse_loader.exe') if n in running]
    if busy:
        sys.exit('not while these run: ' + ', '.join(busy))
elif HOME == SCRATCH:
    src, dst = os.path.join(BASE, 'projects'), os.path.join(SCRATCH, 'projects')
    os.makedirs(dst, exist_ok=True)
    for n in os.listdir(dst):
        if n.startswith('Waikiki.') and os.path.isfile(os.path.join(dst, n)):
            os.remove(os.path.join(dst, n))
    for n in ('Waikiki.json', 'Waikiki.changes'):
        shutil.copy2(os.path.join(src, n), os.path.join(dst, n))
    for d in ('Waikiki source', 'Waikiki assets', 'Waikiki voices', 'Waikiki maps'):
        subprocess.run(['robocopy', os.path.join(src, d), os.path.join(dst, d), '/MIR', '/NFL', '/NDL', '/NJH', '/NJS', '/MT:4'], capture_output=True)
    say('Waikiki fresh from', BASE)
os.environ['FOLAB_HOME'] = HOME
os.environ['FOLAB_NO_GAME_WRITES'] = '1'
sys.path.insert(0, APP)
import gamedata, project, server  # noqa: E402
import huangland as HL  # noqa: E402
import huangtalk as HT  # noqa: E402
import northfolk as NF  # noqa: E402

mod = os.path.join(project.PROJECTS_DIR, 'Waikiki.json')
if REAL:
    who = project.holder(mod) if hasattr(project, 'holder') else None
    if who:
        sys.exit('FOLab holds Waikiki open with unsaved edits: %s' % (who,))
seen = os.path.getmtime(mod)
server.not_while_playing = lambda: None
server.GD = gamedata.GameData()
server.BR = None
pr = project.Project.open('Waikiki')
server.load_game(pr)
server.PR = pr
gd = server.GD
say('loaded')
P = NF.plan(gd, pr)
for n, t in P['towns'].items():
    S = t['spots']
    say(n, 'courtyards', len(t['halls']), 'stalls', len(t['stalls']), 'crops', {c: len(v) for c, v in t['crops'].items()},
        'spots: marker', bool(S['marker']), 'elder', bool(S['elder']), 'yards', len(S['yard']), 'fields', len(S['farm']),
        'guards', len(S['guard']), 'ring', len(S['ring']), 'trader', bool(S['trader']))
say('held back (near a door)', len(P['held']), P['held'][:6])
ops, vplan, rep = NF.ops(gd, pr, P)
say('ops', len(ops), {k: v for k, v in rep.items() if k != 'held'})
if DRY:
    sys.exit(0)
if os.path.getmtime(mod) != seen:
    sys.exit('Waikiki.json changed while loading: nothing written')
if REAL:
    back = os.path.join(BACKUPS, "Waikiki before the north's people " + time.strftime('%m%d-%H%M'))
    os.makedirs(back)
    for n in os.listdir(project.PROJECTS_DIR):
        if n.startswith('Waikiki.') and os.path.isfile(os.path.join(project.PROJECTS_DIR, n)):
            shutil.copy2(os.path.join(project.PROJECTS_DIR, n), os.path.join(back, n))
    vj = os.path.join(project.PROJECTS_DIR, 'Waikiki voices', 'voices.json')
    if os.path.isfile(vj):
        shutil.copy2(vj, os.path.join(back, 'voices.json'))
    say('backup', back)
pr.apply(LABEL, ops)
people = NF.people(pr)
lops, lplan, lrep = HL.lines(gd, pr, people)
pr.apply(LABEL, lops, merge=True)
say('greetings', lrep)
tops, tplan, trep = HT.ops(gd, pr, HT.TOPICS)
pr.apply(LABEL, tops, merge=True)
say('goodbyes, hellos, idle chatter', trep)
bops, bplan, brep = HT.ops(gd, pr, tuple(HT.BARKS), HT.ZHAO_BARKS)
pr.apply(LABEL, bops, merge=True)
say('barks', {k: v for k, v in brep.items() if v})
pr.save()
say('saved')
allplan = vplan + lplan + tplan + bplan
v = HL.voice(gd, pr, allplan, progress=None)
say('voiced', v['voiced'], 'problems', len(v['problems']), v['problems'][:5])
chk = NF.check(gd, pr)
say('check', chk)
import api_voices as av, library  # noqa: E402
root = library.assets_dir(pr)
miss = []
for lk, num, _zh in allplan:
    info = av.line_info(gd, pr, lk)
    r = next((x for x in info.get('responses', ()) if x['number'] == num), None)
    if r is None or not all(os.path.isfile(os.path.join(root, r['path'] + ext)) for ext in ('.ogg', '.lip')):
        miss.append((lk, num))
north = set(NF.people(pr))
leak = {t: [e for e in es if pr.records and any(NF._edid(pr, k) == e for k in north)] for t, es in HT.leaks(gd, pr, HT.TOPICS + tuple(HT.BARKS)).items()}
leak = {t: es for t, es in leak.items() if es}
say('north Huáng with no line of their own', leak, '; lines without .ogg/.lip', len(miss), miss[:5])
if not REAL:
    import espwrite
    say('plugin written', pr.plugin_path(), espwrite.write(gd, pr, pr.plugin_path()), 'bytes')
ok = (not leak and not miss and not v['problems'] and not chk['near doors'] and not chk['faces twice']
      and all(chk['markers'].values()) and all(t['chest'] and t['stock lines'] for t in chk['traders'].values()) and len(chk['traders']) == len(NF.TRADERS))
say('CHECKS: all good' if ok else 'CHECKS FAILED', '; one Undo: "%s"' % LABEL)
