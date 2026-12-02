import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
"""People with things to do (idlelife.py): markers round a fire, at a counter's face, among a group, on a made-up place.
The island-wide placing needs the live mod: rehearsed on a copy."""
import idlelife as il


def check(what, ok):
    print(('PASS ' if ok else 'FAIL ') + what)


tris = []
for i in range(-10, 10):
    for j in range(-10, 10):
        x, y = i * 64.0, j * 64.0
        tris += [((x, y, 0.0), (x + 64, y, 0.0), (x, y + 64, 0.0)), ((x + 64, y, 0.0), (x + 64, y + 64, 0.0), (x, y + 64, 0.0))]
fire = ('+F', 'CampfireCrafting03', 'STAT', [0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 1.0, [-40, -40, 0, 40, 40, 30])
bed = ('+B', 'NVBedrollL', 'FURN', [0.0, -100.0, 0.0, 0.0, 0.0, 0.0], 1.0, [-40, -100, 0, 40, 100, 20])
counter = ('+C', 'VCounter02', 'STAT', [400.0, 0.0, 0.0, 0.0, 0.0, 0.0], 1.0, [-100, -25, 0, 100, 25, 95])
S = {'pieces': {'c': [fire, bed, counter]}, 'nav': {'c': tris}, 'actors': []}
people = [(200.0, 200.0)]
sits = il._ring(S, 'c', tris, 0.0, 0.0, 0.0, il.FROM_MIDDLE['sit'], 2, people, [], True)
check('two seats round the fire', len(sits) == 2)
check('each at the game\'s distance from its middle', all(abs(math.hypot(x, y) - 102) < 1 for x, y, _z, _r in sits))
check('each facing the fire', all(abs(((r - il._face(x, y, 0, 0)) + math.pi) % (2 * math.pi) - math.pi) < 1e-3 for x, y, _z, r in sits))
check('none in the bedroll beside it', all(not (-70 <= x <= 70 and -230 <= y <= 30) for x, y, _z, _r in sits))
check('they keep apart', math.dist(sits[0][:2], sits[1][:2]) >= il.GAP_MARK)
lean = il._face_spot(S, 'c', tris, counter, people, [])
check('a lean at the counter\'s long face, facing it', lean is not None and abs(abs(lean[1]) - 43) < 2 and abs(lean[0] - 400) < 1
      and abs(((lean[3] - il._face(lean[0], lean[1], 400, 0)) + math.pi) % (2 * math.pi) - math.pi) < 1e-3)
free = il._free(S, 'c', tris, 0.0, 0.0, 0.0, people, [s[:2] for s in sits], 3)
check('three standing spots among them, clear of furniture and each other', len(free) == 3 and all(
    math.dist(a[:2], b[:2]) >= il.GAP_MARK for i, a in enumerate(free + sits) for b in (free + sits)[:i]))
check('off the navmesh, nothing', il._clear(S, 'c', tris, 5000.0, 0.0, 0.0, [], []) is None)
check('the game\'s own markers, by name', set(il.MARK.values()) >= {'FloorSitMarker', 'CounterLean', 'DefaultSmokingIdleMarker', 'DefaultFireBarrelIdleMarker'})
