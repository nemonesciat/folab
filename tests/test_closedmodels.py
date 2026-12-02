"""Every model of FOLab's is whole (the user, 22 Nov 2026: "i never want to see an incomplete shitty half model"): each
piece of every set in modelsets, and its far model, has no open edge (modelmake.open_edges: every part a closed solid,
or a sheet drawn from both sides, or parts that close together); nifmake.open_edges says the same of the built file,
and finds what is left open in one; a box with faces once left out is drawn whole, keeping its outline and its
collision; a bent sheet stays one way up."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import modelmake  # noqa: E402
import modelsets  # noqa: E402
import nif  # noqa: E402
import nifmake  # noqa: E402

bad = 0


def check(what, ok, detail=''):
    global bad
    bad += not ok
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


modelsets._all_sets()
open_ = {}
for piece, what in modelsets.PIECES.items():
    desc = modelsets.drawn_fires(what['describe']())[0]
    found = modelmake.open_edges(desc)
    if found:
        open_[piece] = found
check('every piece of every set is whole (%d pieces)' % len(modelsets.PIECES), not open_, open_)

# (the built file, as the game reads it: faces cut finer for shade still meet)
look = {'tex': 'textures\\folab\\x.dds'}
box = {'name': 'T', 'looks': {'a': look}, 'parts': [
    {'shape': 'box', 'size': [100, 40, 300], 'look': 'a', 'faces': {'back': None, 'bottom': None}},
    {'shape': 'cylinder', 'r': 20, 'h': 200, 'look': 'a', 'caps': False, 'at': [200, 0, 0]},
    {'shape': 'sheet', 'rows': [[(-50, 0, 0), (50, 0, 0)], [(-50, 30, 40), (50, 30, 40)], [(-50, 20, 90), (50, 20, 90)]],
     'look': 'a', 'thick': 2, 'at': [-300, 0, 0]}]}
made = modelmake.make(box)
check('a box with faces left out, an open-ended tube and a lid bent past upright come out whole', not modelmake.open_edges(box), modelmake.open_edges(box))
gap = nifmake.open_edges(nif.mesh_from_nif(made['nif']))
check('and so does the built file, its faces cut for shade', gap == 0, gap)
corners = {tuple(round(v, 2) for v in s['p'][k:k + 3]) for s in made['shapes'] for k in range(0, len(s['p']), 3)}
check('the box keeps its outline: no edges rounded where it had faces left out', (50.0, -20.0, 300.0) in corners)
check('collision as before: the box and the tube (a sheet is never solid)', len(made['solids']) == 2, len(made['solids']))
plate = [{'p': [0, 0, 0, 10, 0, 0, 10, 10, 0, 0, 10, 0], 'i': [0, 1, 2, 0, 2, 3]}]
check('a plate drawn one side only is open all round', abs(nifmake.open_edges(plate) - 40) < 0.5, nifmake.open_edges(plate))
plate[0]['i'] += [2, 1, 0, 3, 2, 0]
check('drawn from both sides it is whole (a leaf, a card)', nifmake.open_edges(plate) == 0, nifmake.open_edges(plate))

print('%d failed' % bad if bad else 'all passed')
sys.exit(1 if bad else 0)
