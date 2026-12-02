"""Only Waikiki's own people (ourpeople): a gang's man is a gang, the game's refugee children are children, the Mojave's
named and NCR people are neither; a child of the mod's own has the game child's look by template (traits only) and its
clothes, no faction, script or game package, not unique; children never share a face while faces are left; placed game
people are swapped (gangs for the mod's pirates, children for its children) or removed, one another ref names kept; and
a builder's own_base gives the mod's record or None."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))

import activity  # noqa: E402
import api_characters as ac  # noqa: E402
import gamedata  # noqa: E402
import ourpeople as OP  # noqa: E402
import project  # noqa: E402
import recordio  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


gd = gamedata.GameData()
find = lambda tag, e: next(f for f, (i, r) in gd.forms.items() if r.tag == tag and gd.edid(f) == e)
key = lambda tag, e: gd.key(find(tag, e))

ganger = key('NPC_', 'PowderGangerVault19HM')
kids = key('LVLN', 'EncVBSRefugeeChild')
named = key('NPC_', 'CraigBoone')
check('a Powder Ganger is a gang\'s man', OP.kind_of(gd, ganger) == 'gang', OP.kind_of(gd, ganger))
check('the refugee children are children', OP.kind_of(gd, kids) == 'child', OP.kind_of(gd, kids))
check('Boone is neither', OP.kind_of(gd, named) == 'other', OP.kind_of(gd, named))

pr = project.Project.create('Our People Test')
faces = OP.child_faces(gd)
check('the game has several children to copy', len(faces) >= 4, len(faces))
rec = OP.child(gd, pr, faces[0], 'FOLabChildTest')
tags = [s['tag'] for s in rec['subs']]
check('a child is named Child', recordio.field(rec, 'FULL') == OP.CHILD_NAME)
check('its look by template, traits only', recordio.field(rec, 'TPLT') == gd.key(faces[0]) and ac.num(rec, 'ACBS', 'Template flags') == OP.USE_TRAITS)
check('no faction, script, Mojave package', not {'SNAM', 'SCRI'} & set(tags) and tags.count('PKID') == 1)
check('its package sandboxes where it stands', recordio.field(rec, 'PKID') == key('PACK', OP.CHILD_PACKAGE))
check('it keeps its clothes', tags.count('CNTO') >= 1, tags.count('CNTO'))
check('not unique', not ac.num(rec, 'ACBS', 'Flags') & 0x20)

res = activity._Reserve(pr)
ch = OP.Children(gd, pr, res.add)
got = [ch.next() for _ in faces]
check('children never share a face while faces are left', len(set(got)) == len(faces), len(set(got)))
check('each made once, its key reserved', len(res.ops) == len(faces) and ch.next() == got[0])

check('own_base: a gang with no pirates in the mod is left out', OP.own_base(gd, pr, ganger) is None)
check('own_base: anyone else of the game\'s is left out', OP.own_base(gd, pr, named) is None)
check('own_base: the mod\'s own pass', OP.own_base(gd, pr, '+000ABC') == '+000ABC')

# a mod with a pirate, game people placed in a place of its own and outside
pirate = recordio.load(gd, find('NPC_', 'LvlFiend2GunVarNV'))
pirate['src'] = ''
recordio.set_field(pirate, 'EDID', OP.PIRATES[0])
pr.apply('records', [{'op': 'record_new', 'record': pirate}])
pk = next(k for k, r in pr.records.items() if recordio.field(r, 'EDID') == OP.PIRATES[0])
check('own_base: a gang\'s man becomes the mod\'s pirate', OP.own_base(gd, pr, ganger) == pk)
cell = recordio.load(gd, find('CELL', 'GSProspectorSaloonInterior'))
cell['src'] = ''
recordio.set_field(cell, 'EDID', 'FOLabTestPlace')
pr.apply('place', [{'op': 'record_new', 'record': cell}])
ck = next(k for k, r in pr.records.items() if recordio.field(r, 'EDID') == 'FOLabTestPlace')
pr.apply('people', [{'op': 'add', 'cell': ck, 'base': ganger, 'p': [0, 0, 0, 0, 0, 0]},
                    {'op': 'add', 'cell': ck, 'base': kids, 'p': [100, 0, 0, 0, 0, 0]},
                    {'op': 'add', 'cell': ck, 'base': named, 'p': [200, 0, 0, 0, 0, 0]},
                    {'op': 'add', 'cell': ck, 'base': named, 'p': [300, 0, 0, 0, 0, 0]}])
refs = pr.cells[ck]['refs']
boone2 = [k for k, r in refs.items() if r['base'] == named][1]
pr.apply('a marker', [{'op': 'add', 'cell': ck, 'base': key('STAT', 'XMarker'), 'p': [400, 0, 0, 0, 0, 0],
                       'extra': {'props': {'parent': {'ref': boone2}}}}])
rows = OP.placed(gd, pr)
check('placed: the four game people', len(rows) == 4, len(rows))
ops, rep = OP.ops(gd, pr)
swaps = {o['ref']: o['base'] for o in ops if o['op'] == 'swap'}
check('the ganger swapped for the pirate', any(b == pk for b in swaps.values()), rep['swapped'])
check('the child swapped for a child of the mod\'s own', rep['children_made'] and any(b != pk for b in swaps.values()), rep)
check('Boone removed', rep['removed'].get('CraigBoone') == 1, rep['removed'])
check('the Boone another ref names kept and reported', rep['kept_named'] == [boone2], rep['kept_named'])
pr.apply('ours', ops)
check('after: none of the game\'s left but the named one', [r['ref'] for r in OP.placed(gd, pr)] == [boone2])
