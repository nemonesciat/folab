"""climbclear: two climbable structures never stand in each other (the user, 22 Nov 2026: "you placed two scaffolds
through/on top of each other? please dont do this"). Footprints are the bounds turned as the game turns a ref; a footprint
in another by more than DEEP clashes, one beside it or wholly over it doesn't; rooftops.plan asks before each piece."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import climbclear  # noqa: E402

OK = []


def check(name, cond, info=''):
    OK.append(bool(cond))
    print(('ok  ' if cond else 'FAIL') + ' ' + name + (' (%s)' % (info,) if info and not cond else ''))


def feet():
    F = climbclear.Feet.__new__(climbclear.Feet)
    F.items, F.grid = [], {}
    return F


SHANTY = [-400, -220, 0, 400, 220, 900]
LOOKOUT = [-200, -200, 0, 200, 200, 1000]
F = feet()
F.add([1000.0, 1000.0, 100.0, 0, 0, 0.0], 1.0, SHANTY, ('c', '+1', 'FOLabCityShanty3x4'))
check('a lookout through a shanty clashes', F.clash([1300.0, 1150.0, 100.0, 0, 0, 0.0], 1.0, LOOKOUT) > climbclear.DEEP)
check('one beside it does not', F.clash([1700.0, 1000.0, 100.0, 0, 0, 0.0], 1.0, LOOKOUT, climbclear.GAP) == 0)
check('one close beside it does, with room kept round it', F.clash([1620.0, 1000.0, 100.0, 0, 0, 0.0], 1.0, LOOKOUT, climbclear.GAP) > 0)
check('one wholly over it does not', F.clash([1000.0, 1000.0, 1100.0, 0, 0, 0.0], 1.0, LOOKOUT) == 0)
# turned: a long thin piece turned a quarter about z reaches where it would not unturned
LONG = [-600, -50, 0, 600, 50, 500]
G = feet()
G.add([0.0, 0.0, 0.0, 0, 0, math.pi / 2], 1.0, LONG)
check('a footprint is turned as its ref', G.clash([0.0, 500.0, 0.0, 0, 0, 0.0], 1.0, [-60, -60, 0, 60, 60, 100]) > climbclear.DEEP)
check('...and is not where it would lie unturned', G.clash([500.0, 0.0, 0.0, 0, 0, 0.0], 1.0, [-60, -60, 0, 60, 60, 100]) == 0)
check('size counts', G.clash([0.0, 700.0, 0.0, 0, 0, 0.0], 1.0, [-60, -60, 0, 60, 60, 100]) == 0
      and feet().clash([0.0, 0.0, 0.0, 0, 0, 0.0], 1.0, LONG) == 0)
H = feet()
H.add([0.0, 0.0, 0.0, 0, 0, math.pi / 2], 2.0, LONG)
check('...scaled with it', H.clash([0.0, 1000.0, 0.0, 0, 0, 0.0], 1.0, [-60, -60, 0, 60, 60, 100]) > climbclear.DEEP)

# overlaps: the pairs a world has
W = feet()
a = W.add([0.0, 0.0, 0.0, 0, 0, 0.0], 1.0, SHANTY, ('c', '+1', 'FOLabCityShanty3x4'))
b = W.add([300.0, 0.0, 0.0, 0, 0, 0.0], 1.0, LOOKOUT, ('c', '+2', 'FOLabCityLookout896x0'))
c = W.add([5000.0, 0.0, 0.0, 0, 0, 0.0], 1.0, LOOKOUT, ('c', '+3', 'FOLabCityLookout896x0'))
got = climbclear.overlaps(None, None, None, W)
check('overlaps finds the one pair', len(got) == 1 and {got[0][1][1], got[0][2][1]} == {'+1', '+2'}, got)
check('a lookout is the free-standing one, a shanty is not', climbclear.FREE.match('FOLabCityLookout896x0') and not climbclear.FREE.match('FOLabCityShanty3x4'))
check('walkways are not climbable structures (they rest on what they join)', not climbclear.CLIMB.match('FOLabCityBridge960'))
check('ramp towers are', climbclear.CLIMB.match('FOLabCityRamp896x32') and climbclear.CLIMB.match('FOLabCityRampTight1216x0'))

# rooftops.plan asks before every climbable piece it stands
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app', 'rooftops.py'), encoding='utf-8').read()
body = src[src.index('def plan('):]
check('rooftops.plan checks ramp towers, lookouts, shanties and the camp lookout',
      body.count('if not clear(') + body.count('and clear(') + body.count('all(clear(') >= 4, body.count('clear('))
check('...and records each one it stands', body.count('stood(') >= 5)

print('%d/%d' % (sum(OK), len(OK)))
sys.exit(0 if all(OK) else 1)
