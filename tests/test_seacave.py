"""The sea cave (seacave.py): two galleries of the game's cave kit joined by its ramp as the game joins them, the flooded one
by the mouth (the cell's water over its floor), the dry one over the water with the cache; the island's creatures; a cell
copied from a game cave keeps none of its water (kocave.dry_cell). From the game's files; nothing goes near the game or a mod."""
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import gamedata
import kitdress as D
import kitindex as K
import kocave
import recordio
import seacave as SC


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % detail if detail else ''))


G = gamedata.GameData()
kits = K.build(G)
sv = D.survey(G, kits, only={SC.KIT})
# a copied cave keeps no water of its own
cj = next(f for f in G.interiors if G.edid(f) == 'CannibalJohnsonCave')
rec = kocave.dry_cell(recordio.load(G, cj))
tags = {s['tag'] for s in rec['subs']}
flags = next(s for s in rec['subs'] if s['tag'] == 'DATA')['fields'][0]['value']
check('a copied game cave loses its water (CannibalJohnsonCave\'s stood at 29,584)', not tags & set(kocave.WATER_TAGS) and not flags & 2, str((tags, flags)))
wt = next(G.key(f) for f, (_i, r) in G.forms.items() if r.tag == 'WATR' and G.edid(f) == SC.WATER)
rec = kocave.wet_cell(rec, 80.0, wt)
sub = {s['tag']: s for s in rec['subs']}
check('… and a sea cave\'s gets its own: the flag, the height, the water', sub['DATA']['fields'][0]['value'] & 2 and sub['XCLW']['fields'][0]['value'] == 80.0 and sub['XCWT']['value'] == wt)
store, cache = {}, {}
r = None
for seed in range(1, 6):
    r = SC.ops(G, None, kits, seed, store, cache, sv)
    if 'ops' in r:
        break
check('a sea cave comes out', r is not None and 'ops' in r, (r or {}).get('note', ''))
if r and 'ops' in r:
    g = r['g']
    w = g['walk_furnished']
    check('it walks clean with everything in', not w['missing'] and not w['escaped'] and not w['edges'])
    check('the flooded gallery is under water to wade in, never to swim', 30 <= g['water'] - g['low_floor'] <= 90 and g['deepest'] < 110, str((g['water'], g['low_floor'], g['deepest'])))
    check('the dry gallery stands over the water', g['high_floor'] > g['water'] + SC.DRY, str((g['high_floor'], g['water'])))
    ramp = [m for m in g['made'] if G.edid(G.from_key(m.key)) == SC.RAMP]
    check('one ramp, joined as the game joins it', len(ramp) == 1)
    check('the way in is in the flooded gallery', g['exit'][0].cell[2] == 0)
    f = g['furnished']
    check('the cache: the game\'s containers, one locked', f['cache'] >= 4 and f['locked'] >= 1, str(f))
    door = next(it for it in g['items'] if it.what == 'exit').p
    arr = r['inside']
    check('you come in on the floor the walk reached, facing away from the door', 100 <= ((arr[0] - door[0]) ** 2 + (arr[1] - door[1]) ** 2) ** 0.5 <= 400, str((arr, door)))
    check('no creature within two squares of the door (with no mod, none at all)', not f['keepers'])
check('creatures are the island\'s own, never a lakelurk', all(k[0].startswith('FOLab') for k in SC.KEEPERS) and not any('Lakelurk' in k[0] for k in SC.KEEPERS))
