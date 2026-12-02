"""weaponsplace: Naits' and Triggerman's weapons go into a mod as one Undo: every new gun and blade made once, the common guns
in copies of the military footlocker and gun cabinet swapped onto those the mod placed, the Huang's lists gaining theirs,
each Japanese unique in exactly one container (a fallback when its spot isn't in the mod, said so), the keys foretold, a
second run refused, and the plugin written and read back. Only in a scratch home (tests/run.py gives one)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))

OK = []


def check(name, cond, info=''):
    OK.append(bool(cond))
    print(('PASS' if cond else 'FAIL') + ' ' + name + (' (%s)' % (info,) if info and not cond else ''))


if not os.environ.get('FOLAB_HOME'):
    print('skipped: needs a scratch FOLAB_HOME (tests/run.py)')
    sys.exit(0)

import espwrite  # noqa: E402
import gamedata  # noqa: E402
import guns  # noqa: E402
import library  # noqa: E402
import project  # noqa: E402
import recordio  # noqa: E402
import weaponsplace as WP  # noqa: E402

gd = gamedata.GameData()
pr = project.Project.create('Weapons Test')
cell = next(gd.key(f) for f, (_i, r) in gd.forms.items() if r.tag == 'CELL' and gd.edid(f) == 'GSDocMitchellHouse')
foot = gd.key(guns._game(gd, 'Footlocker01MilitaryNV', 'CONT'))
cab = gd.key(guns._game(gd, 'LootGunCabinetNVGunsLocked', 'CONT'))
safe = gd.key(guns._game(gd, 'GenericSafe01', 'CONT'))
# the Huang's lists as Waikiki has them, and some finds
pr.apply('a Huang store', [{'op': 'record_new', 'record': guns.test_crate(gd, 'FOLabNVDuffleBagRandomLootHuang', [('FalloutNV.esm:0FAB0D', 1)])}])
hops, _k, _m, _r = guns.huang_ops(pr, gd)
pr.apply('Huang guns', hops)
blist = guns._lvli('FOLabBladesHuang', 50, [('FalloutNV.esm:0FAB0D', 1)])
import northfolk  # noqa: E402
finds = [{'op': 'record_new', 'record': blist},
         {'op': 'record_new', 'record': northfolk.chest(gd, pr, WP.TRADER_CHEST, 'VendorContainerChet', [('FOLabWeapQSZ92', 1, 48)])}]
for k, b in enumerate([foot] * 12 + [cab] * 3 + [safe] * 2):
    finds.append({'op': 'add', 'cell': cell, 'base': b, 'p': [100.0 * k, 50.0 * k, 0, 0, 0, 0], 's': 1})
pr.apply('finds', finds)

ops, files, rep = WP.ops(pr, gd)
want = len(WP.NEW_GUNS) + len(WP.NEW_BLADES)
check('every new weapon made', len(rep['made']) == want, rep['made'])
n0 = pr.next_id
names = {o.get('name'): '+%06X' % (n0 + i) for i, o in enumerate([o for o in ops if o['op'] == 'record_new']) if o.get('name')}
root = library.assets_dir(pr)
for rel, data in files.items():
    library._put(root, rel, data)
pr.apply('weapons', ops)
edid = lambda k: recordio.field(pr.records[k], 'EDID')
check('keys foretold are the weapons made', all(edid(k) in ('FOLabWeap' + n[4:].upper(), 'FOLabWeap' + n[6:].capitalize()) for n, k in names.items() if not n.startswith('FOLabUnique')),
      {n: edid(k) for n, k in names.items()})
weaps = [k for k, r in pr.records.items() if isinstance(r, dict) and r.get('type') == 'WEAP']
check('one weapon each, the Huang\'s three before', len(weaps) == want + 3, len(weaps))
refs = pr.cells[cell]['refs']
bases = [recordio.field(pr.records[r['base']], 'EDID') if r['base'].startswith('+') else gd.edid(gd.from_key(r['base'])) for r in refs.values()]
check('the military footlockers and cabinets now hold the island\'s guns (but those taken by a unique)',
      not {'Footlocker01MilitaryNV', 'LootGunCabinetNVGunsLocked'} & set(bases) and rep['island']['Footlocker01MilitaryNV'] >= 1
      and sum(b.startswith('FOLabUnique') for b in bases) == 8, (bases, rep['island']))
uniq = [k for k, r in pr.records.items() if isinstance(r, dict) and (recordio.field(r, 'EDID') or '').startswith('FOLabUnique')]
held = [f['value'] for k in uniq for s in pr.records[k]['subs'] if s['tag'] == 'CNTO' for f in s['fields'] if f.get('name') == 'Item']
for n in guns.UNIQUE + ('gunto', 'tanto'):
    k = names['gun_' + n] if 'gun_' + n in names else names['blade_' + n]
    check('the %s is in exactly one container' % n, held.count(k) == 1, held.count(k))
check('the shin gunto and tanto lie together', rep['uniques']['gunto']['at'] == rep['uniques']['tanto']['at'])
check('a spot not in the mod is a fallback, said so', all('FALLBACK' in v['how'] or v['how'] for v in rep['uniques'].values())
      and any('FALLBACK' in v['how'] for v in rep['uniques'].values()))
hl = next(r for r in pr.records.values() if isinstance(r, dict) and recordio.field(r, 'EDID') == 'FOLabGunsHuang')
items = [f['value'] for s in hl['subs'] if s['tag'] == 'LVLO' for f in s['fields'] if f.get('name') == 'Item']
check('the Huang\'s guns gain Triggerman\'s and the Type 55', all(names['gun_' + n] in items for n in WP.HUANG_ADD) and len(items) == 7, items)
bl = next(r for r in pr.records.values() if isinstance(r, dict) and recordio.field(r, 'EDID') == 'FOLabBladesHuang')
items = [f['value'] for s in bl['subs'] if s['tag'] == 'LVLO' for f in s['fields'] if f.get('name') == 'Item']
check('the Huang\'s blades gain the dadao, guandao and qiang', all(names['blade_' + n] in items for n in WP.HUANG_BLADES_ADD), items)
ch = next(r for r in pr.records.values() if isinstance(r, dict) and recordio.field(r, 'EDID') == WP.TRADER_CHEST)
sold = [s for s in ch['subs'] if s['tag'] == 'CNTO']
check('Shangren sells Triggerman\'s guns and the Type 55 with their rounds, beside what he had', len(sold) == 2 + 2 * len(WP.TRADER_ADD), len(sold))
check('the model files are the mod\'s own', all(os.path.isfile(os.path.join(root, rel)) for rel in files))
try:
    WP.ops(pr, gd)
    again = False
except ValueError:
    again = True
check('run again, refused', again)
missing = [(rk, r['base']) for c in pr.cells.values() for rk, r in ((c or {}).get('refs') or {}).items()
           if isinstance(r.get('base'), str) and r['base'].startswith('+') and r['base'] not in pr.records]
check('every placed thing\'s base is a record', not missing, missing)
# the keys foretold: an add before a foretold record is caught (24 Nov 2026: the north stores' finds took keys first)
K = WP._Keys(pr)
k = K.take()
try:
    K.check([{'op': 'add', 'cell': cell, 'base': foot, 'p': [0] * 6}, {'op': 'record_new', 'record': {}}, {'op': 'swap', 'base': k}])
    caught = False
except ValueError:
    caught = True
K2 = WP._Keys(pr)
K2.take()
K2.check([{'op': 'record_new', 'record': {}}, {'op': 'add', 'cell': cell, 'base': foot, 'p': [0] * 6}])
check('an add before a foretold record is caught; one after is fine', caught)
# the repair: refs pointing at keys no record has go back to their FOLabUnique records
was = {}
for c in pr.cells.values():
    for rk, r in ((c or {}).get('refs') or {}).items():
        if r.get('base') in uniq:
            was[rk] = r['base']
            r['base'] = '+%06X' % (int(r['base'][1:], 16) + 0x100000)
rops, rows = WP.repair(pr, gd)
pr.apply('repair', rops)
now = {rk: r['base'] for c in pr.cells.values() for rk, r in ((c or {}).get('refs') or {}).items() if rk in was}
check('the repair puts each unique\'s container back on its ref', now == was and len(rows) == 8, (now, was))
path = pr.plugin_path()
espwrite.write(gd, pr, path)
gd2 = gamedata.GameData(plugins=list(gamedata.OFFICIAL) + [path])
check('written and read back: every weapon', sum(1 for f, (i, r) in gd2.forms.items() if r.tag == 'WEAP' and (gd2.edid(f) or '').startswith('FOLabWeap')) == want + 3)
for p in gd2.plugins:
    p.close()
print('%d of %d' % (sum(OK), len(OK)))
sys.exit(0 if all(OK) else 1)
