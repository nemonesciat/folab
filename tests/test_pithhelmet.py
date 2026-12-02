"""FOLab's pith helmet (pithhelmet.py): worn as the game's gambler fedora (skinned wholly to Bip01 Head, never rigid),
reads back as built, every part closed, the game's head inside its crown; dropped, a box on the clutter layer resting at the
origin; the ops make the ARMO and a find list and put them in the mod's own bags and the trader's chest, which the written
plugin shows."""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import espwrite  # noqa: E402
import gamedata  # noqa: E402
import hats  # noqa: E402
import hkshape  # noqa: E402
import library  # noqa: E402
import nif  # noqa: E402
import nifmake  # noqa: E402
import outfitjoin  # noqa: E402
import pithhelmet as P  # noqa: E402
import project  # noqa: E402
import recordio  # noqa: E402
import tes4  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


gd = gamedata.GameData()
head = hats.head_points(gd)
m = P.build()
body = [dict(sh, p=[v + nifmake.HEAD_AT[k % 3] for k, v in enumerate(sh['p'])]) for sh in m['shapes']]
check('the worn model reads back as built, in the body\'s space at the head', nifmake.check(m['worn'], body) == [])
n = nif.Nif(m['worn'])
root = n.block(0)
check('worn as the game\'s gambler fedora is (a NiNode, no Prn, no collision, a Bip01 Head node of its own)',
      n.types[0] == 'NiNode' and not root['extra'] and root['collision'] == -1 and 'bhkRigidBody' not in n.types
      and any(t == 'NiNode' and n.block(i)['name'] == 'Bip01 Head' for i, t in enumerate(n.types)))
shapes_ = [i for i, t in enumerate(n.types) if t == 'NiTriShape']
check('three shapes (cloth, leather, metal), triangle lists, the shaders say skinned',
      len(shapes_) == 3 and 'NiTriStrips' not in n.types and all(n.block(n.block(i)['props'][-1])['shader_flags'] & 2 for i in shapes_))
fed = gd.read_file('meshes\\armor\\headgear\\gambler\\gambler_fedora_01.nif')
fn = nif.Nif(fed)
fbone = struct.unpack_from('<12f', fed, fn.offsets[fn.types.index('NiSkinData')] + 57)
same = True
for i in shapes_:
    o = n.offsets[n.block(i)['skin']]
    sd, _part, _rt, nb = struct.unpack_from('<iiiI', m['worn'], o)
    bone = struct.unpack_from('<i', m['worn'], o + 16)[0]
    mine = struct.unpack_from('<12f', m['worn'], n.offsets[sd] + 57)
    same &= nb == 1 and n.block(bone)['name'] == 'Bip01 Head' and all(abs(a - b) < 0.01 for a, b in zip(mine, fbone))
check('every shape skinned wholly to Bip01 Head with the fedora\'s bind', same)
check('every triangle drawn from its partition', all(k > 0 for _nm, k in outfitjoin.drawn(m['worn'])))
check('nothing empty for the game to draw', outfitjoin.empty_parts(m['worn']) == [])
check('every part a closed solid, as built', nifmake.open_edges(P.shapes()) < 0.01, nifmake.open_edges(P.shapes()))
check('closed as the file holds it', nifmake.open_edges(nif.mesh_from_nif(m['go'])) < 0.01)
room = P.clearance(head)
check('the game\'s head inside the crown', room > 0.05, round(room, 2))
pts = [p for s in m['shapes'] for p in zip(s['p'][0::3], s['p'][1::3], s['p'][2::3])]
check('worn above the ears (nothing under z 4), as wide as a pith helmet (12-14 to a side, longer front and back)',
      min(p[2] for p in pts) > 4 and 12 < max(p[0] for p in pts) < 14 and max(p[1] for p in pts) > max(p[0] for p in pts),
      (round(min(p[2] for p in pts), 1), round(max(p[0] for p in pts), 1), round(max(p[1] for p in pts), 1)))
got = hkshape.collision_shapes(m['go'])
check('the dropped model reads back, a box on the clutter layer', nifmake.check(m['go'], m['go_shapes'])[1:] == [] and len(got) == 1 and got[0]['layer'] == 4)
check('dropped, it rests at the origin', abs(min(min(s['p'][2::3]) for s in m['go_shapes'])) < 0.01)
for path, data in m['files'].items():
    if path.endswith('.dds'):
        check('%s is a texture' % path.split('\\')[-1], data[:4] == b'DDS ')

# ---- into a small mod with a duffle bag and the trader's chest of its own ----
pr = project.Project.create('Pith Test')
recs = []
for game, mine in (('NVDuffleBagRandomLoot', 'FOLabNVDuffleBagRandomLootValley'), ('NVDuffleBagRandomLoot', 'FOLabWaikikiTraderChest')):
    fid = hats._game(gd, game, 'CONT')
    rec = recordio.load(gd, fid)
    rec['src'] = ''
    recordio.set_field(rec, 'EDID', mine)
    recs.append({'op': 'record_new', 'record': rec})
pr.apply('containers', recs)
first = pr.next_id
ops, rep = P.ops(gd, pr)
made = pr.apply('pith helmet', ops)
check('the helmet and its list got the keys planned', made[:2] == ['+%06X' % first, '+%06X' % (first + 1)] and rep['helmet'] == made[0], made)
check('found in the bag, sold by the trader; the rest reported missing',
      rep['found_in'] == ['FOLabNVDuffleBagRandomLootValley'] and rep['sold_in'] == ['FOLabWaikikiTraderChest'] and len(rep['missing']) == len(P.FIND_IN) - 1, rep)
try:
    P.ops(gd, pr)
    check('making it again is refused', False)
except ValueError:
    check('making it again is refused', True)
path = pr.plugin_path()
espwrite.write(gd, pr, path)
gd2 = gamedata.GameData(plugins=list(gamedata.OFFICIAL) + [path])
me = len(gd2.plugins) - 1
raw = lambda fid: list(tes4.iter_subrecords(gd2.plugins[gd2.forms[fid][0]].data(gd2.forms[fid][1])))
mine = {gd2.edid(f): f for f, e in gd2.forms.items() if (f >> 24) == me}
armo = dict(raw(mine[P.EDID]))
game = dict(raw(hats._game(gd, hats.GAME_HAT, 'ARMO')))
models = [tes4.zstr(armo[t]) for t in ('MODL', 'MOD2')]
check('the ARMO: named Pith Helmet, worn where the Rattan Cowboy Hat is, its models among the mod\'s files',
      tes4.zstr(armo['FULL']) == 'Pith Helmet' and armo['BMDT'] == game['BMDT'] and not any(t in armo for t in ('MODT', 'MO2T', 'MODD'))
      and all(os.path.exists(os.path.join(library.assets_dir(pr), 'meshes', x)) for x in models), models)
lst = dict(raw(mine[P.FIND_LIST]))
items = [gd2.edid(gd2.to_global(me, struct.unpack_from('<I', x, 4)[0])) for t, x in raw(mine[P.FIND_LIST]) if t == 'LVLO']
check('the find list: the helmet, none most of the time', items == [P.EDID] and lst['LVLD'][0] == P.FIND_NONE, (items, lst['LVLD'][0]))
for edid, want in (('FOLabNVDuffleBagRandomLootValley', P.FIND_LIST), ('FOLabWaikikiTraderChest', P.EDID)):
    held = [gd2.edid(gd2.to_global(me, struct.unpack_from('<I', x, 0)[0])) for t, x in raw(mine[edid]) if t == 'CNTO']
    check('%s holds %s' % (edid, want), want in held, held)
