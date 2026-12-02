"""Terrain polish (landpolish.py), on made-up land (no game files): Heights reads and writes land points (a point on a cell's
edge is in both cells), turns changes into whole 8-unit steps and land ops, and moves only what rests on the ground (never
a pier, nor anything standing well over it); `limited` gives a profile no steeper than asked with its ends kept; grade_path
makes a bank into an even climb; the shore easing takes a spike off a beach, leaves the water line where it was, fills a
small sea-water puddle and leaves a canal joined to the sea alone."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import numpy as np  # noqa: E402
import landpolish as L  # noqa: E402

bad = 0


def check(what, ok, detail=''):
    global bad
    bad += not ok
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


class GD:
    """Two cells side by side, (0, 0) and (1, 0)."""

    def __init__(self):
        self.cells = {(0, 0): 'c0', (1, 0): 'c1'}

    def grid(self, world):
        return self.cells

    def key(self, c):
        return 'Test.esp:' + c

    def land_at(self, world, cx, cy):
        return None

    def refs(self, cell):
        return []

    def edid(self, f):
        return ''

    def from_key(self, k):
        return k


def rec(edid):
    return {'type': 'STAT', 'subs': [{'tag': 'EDID', 'kind': 'z', 'value': edid}]}


class PR:
    def __init__(self, h0, h1):
        self.land = {'Test.esp:c0': {'h': list(h0)}, 'Test.esp:c1': {'h': list(h1)}}
        self.records = {'+crate': rec('CrateWood01'), '+pier': rec('DockPier01'), '+sign': rec('SignTrail01')}
        self.cells = {'Test.esp:c0': {'refs': {
            '+a': {'base': '+crate', 'p': [640.0, 640.0, 0.0, 0, 0, 0]},       # (resting on the ground)
            '+b': {'base': '+pier', 'p': [1280.0, 640.0, 0.0, 0, 0, 0]},       # (a pier: never moved)
            '+c': {'base': '+sign', 'p': [1920.0, 640.0, 600.0, 0, 0, 0]},     # (well over the ground: stays)
        }}, 'Test.esp:c1': {'refs': {}}}


flat = [0.0] * (33 * 33)
gd, pr = GD(), PR(flat, flat)
H = L.Heights(gd, pr, None)
# a point on the edge between the two cells is in both
H.set(32, 5, 40.0)
check('a point on the shared edge is written to both cells', H.h[(0, 0)][5 * 33 + 32] == 40.0 and H.h[(1, 0)][5 * 33 + 0] == 40.0)
check('...and read back', H.get(32, 5) == 40.0)
# raise the ground under the three things by 21 (becomes 24 in whole steps)
for i in range(2, 18):
    for j in range(2, 8):
        H.set(i, j, 21.0)
ops, rep = H.ops()
land_ops = [o for o in ops if o['op'] == 'land']
check('one land op a changed cell', len(land_ops) == 2, [o['cell'] for o in land_ops])
check('heights in whole 8-unit steps', all(v % 8 == 0 for o in land_ops for v in o['land']['h']))
moves = {o['ref']: o for o in ops if o['op'] == 'move'}
check('a crate on the ground goes up with it', '+a' in moves and abs(moves['+a']['p'][2] - 24.0) < 0.01, moves.get('+a'))
check('a pier never moves', '+b' not in moves)
check('nor anything standing well over the ground', '+c' not in moves and rep['stayed_up'] >= 2, rep)

# a profile no steeper than asked, its ends where they were
ds = [k * 32.0 for k in range(65)]
zs = [0.0] * 40 + [300.0] * 25                     # (a bank 300 high over one step)
t = L.limited(ds, zs, 0.33)
steep = max(abs(b - a) / 32 for a, b in zip(t, t[1:]))
check('limited: nowhere steeper than asked', steep <= 0.33 + 1e-6, round(steep, 3))
check('limited: its ends kept', abs(t[0] - zs[0]) < 1e-6 and abs(t[-1] - zs[-1]) < 1e-6, (t[0], t[-1]))

# grade_path over a bank: a cell of land rising 400 in one point halfway along x
h0 = [0.0 if (k % 33) < 16 else 400.0 for k in range(33 * 33)]
gd2, pr2 = GD(), PR(h0, [400.0] * (33 * 33))
pr2.cells = {'Test.esp:c0': {'refs': {}}, 'Test.esp:c1': {'refs': {}}}
ops2, rep2 = L.grade_path(gd2, pr2, None, [(256.0, 2048.0), (4000.0, 2048.0)], held=lambda x, y: False, clear=0)
check('grade_path: steepest along the path brought down', rep2['steepest_before'] > 2 and rep2['steepest_after'] <= 0.45, rep2)
check('grade_path: the climb is the same', rep2['climb'] == 400, rep2['climb'])
check('grade_path: land ops in whole steps', all(v % 8 == 0 for o in ops2 if o['op'] == 'land' for v in o['land']['h']))

# the shore easing, on arrays: a beach at sea level 0, the sea to the east
N = 40
Hs = np.full((N, N), 16.0)
Hs[:, 30:] = -64.0                                  # the sea
Hs[18:21, 10:13] = 480.0                            # a spike of land on the beach
Hs[5, 5] = -40.0                                    # a puddle in the sand (one point under water, not joined to the sea)
Hs[30, 5:31] = -40.0                                # a canal, joined to the sea
W = np.zeros((N, N))
sand = np.ones((N, N), bool)
shore, dev, wl, land_ = L.shore_of(np, Hs, W, sand)
pk, H0 = L._pockets(np, Hs, W, wl, land_)
check('the puddle is a pocket', bool(pk[5, 5]))
check('the canal joined to the sea is not', not pk[30, 10:30].any())
H1 = np.where(pk, wl + L.WATER_KEEP, Hs)
work = L._grow((shore & (np.abs(dev) >= L.LUMP)) | pk, L.SHORE_SPREAD) & shore
Z = L.ease(np, H1, wl, work)
check('the spike comes down to the beach', Z[19, 11] < 80, round(float(Z[19, 11])))
dry0, dry1 = Hs >= wl, Z >= wl
check('no dry point goes under the water', not (dry0 & ~dry1 & ~pk).any())
check('no point under the water comes out of it (the puddle apart)', not (~dry0 & dry1 & ~pk).any())
check('the puddle is filled', Z[5, 5] >= 0)
print('%d failed' % bad)
