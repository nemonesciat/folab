"""retainwall.plan lays each cut as one run: lengths end to end along the cut, overlapping, backs to the hill (1 Dec 2026:
the user saw fins at different turns, "as one continuous wall")."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))
import numpy as np  # noqa: E402

import retainwall as R  # noqa: E402


def land(bend=False):
    """A flat road bed at 0 and a hill at 800 north of a cut line (straight, or turning a corner)."""
    H = np.zeros((140, 160))      # (find leaves EDGE points at the land's edge)
    for r in range(140):
        for c in range(160):
            edge = 70 if not bend or c < 80 else 70 + (c - 80)        # (a 45 degree turn halfway)
            if r > edge:
                H[r, c] = 800.0 + (r - edge) * 4
    return H, np.full(H.shape, np.nan)


def check(spots, name):
    assert spots, name + ': nothing planned'
    runs = {}
    for s in spots:
        runs.setdefault(s['run'], []).append(s)
    for run in runs.values():
        for a, b in zip(run, run[1:]):
            gap = math.hypot(a['x'] - b['x'], a['y'] - b['y'])
            assert gap <= R.LONG - R.LAP + 1, '%s: lengths %.0f apart (more than %.0f leaves a gap)' % (name, gap, R.LONG - R.LAP)
            turn = abs((b['rz'] - a['rz'] + math.pi) % (2 * math.pi) - math.pi)
            assert math.degrees(turn) < 30, '%s: neighbours turn %.0f degrees' % (name, math.degrees(turn))
        for s in run:
            # back to the hill: +y of the length (rz clockwise from north) points uphill, i.e. north-ish
            assert math.cos(s['rz']) > 0.5 or name == 'bend', '%s: a length faces away from the hill (rz %.0f)' % (name, math.degrees(s['rz']))
            assert s['h'] >= s['cut'], name + ': lower than its cut'
    return runs


def test_straight():
    H, W = land()
    spots = R.plan(H, W, 0, 0)
    runs = check(spots, 'straight')
    assert len(runs) == 1, 'a straight cut is one run, got %d' % len(runs)
    rz = {round(math.degrees(s['rz'])) for s in spots}
    assert max(rz) - min(rz) <= 2, 'a straight cut gets one turn, got %s' % sorted(rz)


def test_bend():
    H, W = land(bend=True)
    check(R.plan(H, W, 0, 0), 'bend')


if __name__ == '__main__':
    test_straight()
    test_bend()
    print('ok')
