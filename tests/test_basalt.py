import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
"""FOLab's black volcanic rock (basaltset) in place of the Mojave's red (basaltswap; the user, 23 Nov 2026: "red canyon
rocks generally have no place here ... closed solids, of course"): every piece a closed solid, built and read back, with
one convex solid and a closed far version where it is big; made in the frame of the game rock it replaces; a builder's
red rock becomes basalt (instead); a rock is let down until its skirt's foot is in the ground, never left hanging."""
import math

import basaltset, basaltswap, modelmake, modelsets, nif, nifmake, hkshape


def check(what, ok, got=None):
    print(('PASS ' if ok else 'FAIL ') + what + ('' if ok or got is None else '  ' + repr(got)))


modelsets._all_sets()
FRAMES = {'lava_crag': (-341, -257, 349, 243, 193), 'lava_crag_tall': (-259, -260, 271, 243, 366)}
for piece in basaltset.PIECES:
    desc = modelsets.PIECES[piece]['describe']()
    check('%s: whole by its description' % piece, modelmake.open_edges(desc) == [], modelmake.open_edges(desc))
    made = modelsets.build(piece)
    gap = nifmake.open_edges(nif.mesh_from_nif(made['nif']))
    check('%s: whole as built (%d triangles)' % (piece, made['triangles']), gap == 0 and made['triangles'] < 5000, gap)
    check('%s: one convex solid' % piece, len(hkshape.collision_shapes(made['nif'])) == 1)
    if piece != 'lava_boulder':
        far = made.get('far')
        check('%s: a far version, whole, a sixth of it or less' % piece, far and nifmake.open_edges(nif.mesh_from_nif(far['nif'])) == 0
              and far['triangles'] * 6 <= made['triangles'] + 60, far and far['triangles'])
    if piece in FRAMES:
        b, want = made['box'], FRAMES[piece]
        ok = all(abs(b[i] - w) <= 2 for i, w in zip((0, 1, 3, 4, 5), want))
        check('%s: in the game rock\'s frame (footprint and top)' % piece, ok, b)
    rim, tips, h = basaltset.foot(piece)
    check('%s: its skirt goes on down under its foot' % piece, min(q[2] for q in tips) < min(q[2] for q in rim) - 0.3 * h)

# --- a builder's red rock becomes basalt ---


class G:
    forms = {}

    def __init__(self, names):
        self.n = names
        self.forms = {i: (0, type('R', (), {'tag': 'STAT'})()) for i in names}

    def edid(self, fid):
        return self.n[fid]

    def key(self, fid):
        return 'Game.esm:%06X' % fid


class P:
    records, cells, name = {}, {}, 'T'


gd = G({1: 'NVDLC02RockCanyon16', 2: 'NVDLC02RockCanyon12', 3: 'Bench01'})
put = []
modelsets.put = lambda pr, piece: (put.append(piece) or ([{'op': 'record_new', 'name': 'model_' + piece}], {'key': None}))
ops = [{'op': 'add', 'cell': 'c', 'base': 'Game.esm:000001', 'p': [0, 0, 10, 0, 0, 0], 's': 1.5},
       {'op': 'add', 'cell': 'c', 'base': 'Game.esm:000002', 'p': [0, 0, 10, 0, 0, 0], 's': 2.0},
       {'op': 'add', 'cell': 'c', 'base': 'Game.esm:000003', 'p': [0, 0, 0, 0, 0, 0]}]
out = basaltswap.instead(gd, P(), ops)
adds = [o for o in out if o['op'] == 'add']
check('a builder\'s red rocks become basalt, records first, the rest as it was',
      [o['base'] for o in adds] == ['$model_lava_crag_tall', '$model_lava_rock_c', 'Game.esm:000003'] and out[0]['op'] == 'record_new', [o['base'] for o in adds])
check('Honest Hearts\' rock 12 raised as islandset.LIFT says, by its scale', adds[1]['p'][2] == 10 + 9.0 * 2.0, adds[1]['p'])
check('ops with no red rock come back as they were', basaltswap.instead(gd, P(), ops[2:]) == ops[2:])

# --- seated so none hangs ---


class Slope:
    def at(self, x, y):
        return 0.25 * x


for piece in ('lava_crag_tall', 'lava_rock_c'):
    p = [0.0, 0.0, 200.0, 0.0, 0.0, 0.7]
    hang, _o, _b = basaltswap.lies(Slope(), p, 1.0, piece)
    new = basaltswap.seat_rock(Slope(), [0.0, 0.0, 30.0, 0.0, 0.0, 0.7], 1.0, piece)
    h2 = basaltswap.lies(Slope(), new, 1.0, piece)[0] if new else None
    check('%s on a 1 in 4 slope: let down until its skirt is in the ground all round' % piece, new is not None and h2 <= 0, (new, h2))
far_up = basaltswap.seat_rock(Slope(), [0.0, 0.0, 900.0, 0.0, 0.0, 0.0], 1.0, 'lava_rock_c')
check('a rock far over the land stands on something: left', far_up is None)
