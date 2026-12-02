"""The Pali Tunnels (tunnelset.py pieces, tunnelplace.py layout): every piece closed, and the whole tunnel walks from the
leeward door past the checkpoint, round the collapse through both cross passages and the second bore, to the windward door;
the collapse itself stops you. From the game's files and FOLab's own models made afresh; nothing goes near the game or a mod."""
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import gamedata
import modelmake
import modelsets
import nifmake
import tunnelset as TS
import tunnelplace as TP


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % detail if detail else ''))


nif_of, keys = {}, {}
for k in TS.PIECES:
    desc = modelsets.PIECES[k]['describe']()
    m = modelsets.build(k)
    check('%s is closed' % k, not modelmake.open_edges(desc) and nifmake.open_edges(m['shapes']) == 0)
    keys[k] = '$model_' + k
    nif_of[keys[k]] = m['nif']
G = gamedata.GameData()
things, rep = TP.items(G, None, keys, random.Random(1))
check('everything it stands is in the game (but the mod\'s creatures, with no mod)', set(rep['missing']) == {'actor'}, str(rep['missing']))
check('wrecks, finds by depth, dim lights', rep['cars'] >= 5 and len(rep['finds']) == len(TP.FINDS) and rep['lights'] >= 8, str(rep))
deep = [f for f in rep['finds'] if f[2] > TP.COLLAPSE]
check('the best finds lie past the collapse, locked harder', deep and all(f[3] >= 50 for f in deep if f[3]), str(deep))
w = TP.walk(G, things, nif_of)
gone = [g['label'] for g in w['goals'] if not g['reached']]
check('it walks from the leeward door round the collapse to the windward door', not gone, str(gone))
import walkcheck
blocked = walkcheck.walk(G, [{'nif': nif_of[keys['tunnel_bore']], 'pos': (0.0, 0.0, 0.0), 'rot': (0.0, 0.0, 0.0), 'scale': 1.0},
                             {'nif': nif_of[keys['tunnel_bore']], 'pos': (0.0, TS.STEP, 0.0), 'rot': (0.0, 0.0, 0.0), 'scale': 1.0},
                             {'nif': nif_of[keys['tunnel_collapse']], 'pos': (0.0, TS.STEP / 2, 0.0), 'rot': (0.0, 0.0, 0.0), 'scale': 1.0}],
                         ground=None, starts=[(0.0, 0.0, 8.0)], goals=[('past it', (0.0, TS.STEP, 0.0))])
check('the collapse stops you', not blocked['goals'][0]['reached'])
check('creatures are the island\'s own', all(k[0].startswith('FOLab') for k in TP.KEEPERS))
