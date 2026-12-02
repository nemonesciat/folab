"""The Ridge Bunker (armybunker.py): a pre-war Army bunker on the game's service-tunnel kit, its story's scenes and locks
(kitlife now dresses a place whose story is its own, any kit), its terminal on the command post's desk, creatures deep in.
From the game's files; nothing goes near the game or a mod."""
import collections
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import gamedata
import kitdress as D
import kitindex as K
import kitlife as L
import kitplan as P
import armybunker as AB
import terminals


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % detail if detail else ''))


G = gamedata.GameData()
kits = K.build(G)
sv = D.survey(G, kits, only={AB.KIT})
told = L.things_of(G)
want = {t[0] for s in AB.SCENES.values() for t in s} | {e for v in AB.STORY['finds'].values() for e in v}
gone = sorted(e for e in want if e not in told.keys)
check('every thing its rooms use is in the game', not gone, str(gone))
check('its story is its own (never drawn for another place)', L.STORIES[AB.STORY_KEY].get('given'))
spec = terminals.plan(AB.TERMINAL)
check('its terminal reads: a desk terminal, locked, its log', spec['edid'] == 'FOLabRidgeBunkerTerminal' and spec['lock'] and len(spec['items']) >= 4, str(len(spec['items'])))
text = AB.TERMINAL
check('… keeping to decided lore: the 0322 relay from CINCPACFLT, the 0347 detonations, the plume out to sea',
      all(w in text for w in ('0322', 'CINCPACFLT', '0347', 'out to sea')))
store, cache = {}, {}
g = AB.make(G, kits, 4, 1, store, cache, sv)
check('a bunker walks clean', g is not None and not g['walk']['missing'] and not g['walk']['escaped'] and not g['walk']['edges'])
if g:
    plan = g['plan']
    names = collections.Counter(o.get('name') for o in plan.rooms())
    check('its rooms keep their names', all(names[n] for n in ('the guard post', 'the main gallery', 'an ammunition store', 'the barracks', 'the command post', 'the generator room')), str(dict(names)))
    check('a way out (the door into the mountain links to it)', plan.exit is not None and any(it.what == 'exit' for it in g['items']))
    scenes = collections.Counter(s for o in plan.rooms() for s in o.get('scenes', []))
    check('dressed as an Army bunker: ammunition, bunks, the command desk', scenes['ammo stacks'] and scenes['bunks'] and scenes['command desk'], str(dict(scenes)))
    stand = G.key(next(f for f, (_i, r) in G.forms.items() if r.tag == 'TERM' and G.edid(f) == AB.STAND_IN))
    check('the terminal stands on the command post\'s desk (the stand-in, swapped for ours in ops)', sum(1 for it in g['items'] if it.key == stand) == 1)
    check('locks by how far in, on one level too', plan.locks['rooms'] + plan.locks['finds'] >= 1, str(plan.locks))
    cr = AB.creatures(G, g, random.Random(1))
    first = plan.owners[0]['cells']
    fx, fy = sum(c[0] for c in first) / len(first), sum(c[1] for c in first) / len(first)
    check('a few creatures, none in the guard post', 1 <= len(cr) <= 3 and all(plan.owners[plan.cells[c]].get('name') != 'the guard post' for _b, c, _r in cr), str(cr))

# ---------- no Mojave things (the user, 26 Nov 2026: "Stop using Mojave stuff") ----------
def _item(ed, what='stat'):
    f = next(f for f, (_i, r) in G.forms.items() if G.edid(f) == ed)
    return D.Item(G.key(f), [0, 0, 0, 0, 0, 0], 1.0, what, 0)
items = [_item('PosterNVPoseidon01Aged'), _item('AndaleStove', 'cont'), _item('VHDUtlDoor01', 'door'), _item('CrateShippingMilitary', 'cont'),
         _item('HooverDamIntGreen', 'light'), _item('SSBottleEmpty', 'thing')]
rep = AB.island_only(G, items)
left = [G.edid(G.from_key(it.key)) for it in items]
check('the Mojave\'s things out: Poseidon poster and Sunset bottle left out, Andale\'s stove and the Hoover Dam door swapped for the same model',
      left == ['OvenRangeDirty01NoFood', 'UtlDoor01', 'CrateShippingMilitary', 'HooverDamIntGreen'], str((left, rep)))
if g:
    AB.island_only(G, g['items'])
    check('… none left in a whole bunker', not [G.edid(G.from_key(it.key)) for it in g['items'] if not str(it.key).startswith('+')
                                              and G.forms[G.from_key(it.key)][1].tag != 'LIGH' and it.what != 'exit'
                                              and G.edid(G.from_key(it.key)) != AB.STAND_IN and AB.MOJAVE.search(G.edid(G.from_key(it.key)) or '')])
check('creatures are the island\'s own when the mod has them', AB.CREATURES[0][0] == 'FOLabMongoose')
