"""Waikiki's own walls (wallset.py) and where they go (wallswap.py): every piece builds and checks, is closed, draws in a few
shapes, has the game wall's collision in the game wall's frame (the courtyard wall's box, McCarran's panel, tower and gate),
the great wall a far version and the courtyard walls none; each picture tiles; the gateway walks through at 32 and 16; and
the plan gives every joint of a run exactly one pillar, the higher wall's on a slope, a free end its own, a corner one, and
counts walls already swapped. Needs numpy (wallset paints with it)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import gamedata  # noqa: E402
import modelmake  # noqa: E402
import modelsets  # noqa: E402
import nif  # noqa: E402
import nifmake  # noqa: E402
import wallset  # noqa: E402
import wallswap  # noqa: E402
import walkcheck  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


def box_of(solids):
    pts = [p for s in solids for p in s['points']]
    return [round(min(p[i] for p in pts)) for i in range(3)] + [round(max(p[i] for p in pts)) for i in range(3)]


FRAMES = {'run': [-128, -31, 0, 128, 31, 152], 'great_wall': [-253, -79, -250, 253, 79, 441],
          'great_wall_long': [-253, -79, -250, 1789, 79, 441], 'great_gate': [-261, -603, 0, 270, 603, 743]}
for k in wallset.PIECES:
    m = modelsets.build(k)
    desc = modelsets.PIECES[k]['describe']()
    wrong = nifmake.check(m['nif'], m['shapes'], m['solids'])
    shapes = nif.mesh_from_nif(m['nif'])
    check('%s builds, every block checked' % k, not wrong, wrong[:2])
    check('%s is closed' % k, not modelmake.open_edges(desc), modelmake.open_edges(desc)[:2])
    check('%s draws in a few shapes' % k, len(shapes) <= 3, len(shapes))
    check('%s is solid nowhere see-through' % k, not [s for s in shapes if s.get('alpha')])
    if k.startswith('great'):
        check('%s has a far version, lighter' % k, bool(m.get('far')) and m['far']['triangles'] < m['triangles'], (m['triangles'], (m.get('far') or {}).get('triangles')))
    else:
        check('%s has no far version (too low to see from the next cell)' % k, not m.get('far'))
    frame = 'run' if k.endswith(('_run', '_breach')) else k if k in FRAMES else None
    if frame:
        check('%s\'s collision is the game wall\'s' % k, box_of(m['solids']) == FRAMES[frame], (box_of(m['solids']), FRAMES[frame]))
    if '_run_' in k or '_breach_' in k:
        b = box_of(m['solids'])
        check('%s\'s collision is the game wall\'s, a pillar at each end it says' % k,
              b[1] == -37 and b[4] == 37 and b[0] == (-165 if '_a' in k else -128) and b[3] == (165 if k.endswith('b') else 128), b)
for k in ('great_tower', 'great_tower_worn'):
    b = box_of(modelsets.build(k)['solids'])
    check('%s stands as the round tower it replaces (r 295, up to 1,050)' % k, abs(b[3] - 295) <= 6 and b[2] == 0 and b[5] == 1050, b)

for name in ('walls/lava', 'walls/coral', 'walls/fieldstone', 'walls/earth', 'walls/brick', 'walls/lava_mortared'):
    pic = modelsets.TEXTURES[name]()
    w = pic.w
    rows = range(0, pic.h, 7)
    seam = sum(sum(abs(a - b) for a, b in zip(pic.rgb[y * w], pic.rgb[y * w + w - 1])) for y in rows) / len(rows) / 3
    inner = sum(sum(abs(a - b) for a, b in zip(pic.rgb[y * w + w // 2], pic.rgb[y * w + w // 2 - 1])) for y in rows) / len(rows) / 3
    check('%s tiles: across its edge no more change than across its middle' % name, seam <= inner * 1.6 + 6, (round(seam, 1), round(inner, 1)))

gd = gamedata.GameData()
for vox in (32.0, 16.0):
    rep = walkcheck.walk(gd, [walkcheck.of_piece('wall_lava_gate')], ground=0.0, goals=[('through the gateway', (0.0, 0.0, 0.0))], voxel=vox)
    check('the gateway walks through at %d' % vox, rep['goals'] and all(g['reached'] for g in rep['goals']), walkcheck.say('gate', rep))


# the plan, over walls laid by hand (the game's turn: x' = x c + y s, y' = -x s + y c)
class A:
    def area(self, x, y):
        return 'lava'


def wall(i, x, y, rz=0.0, z=0.0, e='UrbanCourtyardwallStr01'):
    return ('c', 'r%d' % i, [x, y, z, 0.0, 0.0, rz], e)


def pillars(planned):
    """Where pillars stand, rounded."""
    out = []
    for _c, _r, p, _e, piece in planned:
        tail = piece.rsplit('_', 1)[-1]
        for side, lx in (('a', -128.0), ('b', 128.0)):
            if tail in (side, 'ab'):
                c, s = math.cos(p[5]), math.sin(p[5])
                out.append((round(p[0] + lx * c), round(p[1] - lx * s)))
    return sorted(out)


row = [wall(i, 256.0 * i, 0.0) for i in range(3)]
got, _r = wallswap.plan(None, None, found=row, areas=A(), done={})
check('a run of three end to end: four pillars, one at each joint and each end', pillars(got) == [(-128, 0), (128, 0), (384, 0), (640, 0)], pillars(got))
slope = [wall(0, 0.0, 0.0, z=0.0), wall(1, 256.0, 0.0, z=60.0)]
got, _r = wallswap.plan(None, None, found=slope, areas=A(), done={})
piece = {x[1]: x[4] for x in got}
check('on a slope the higher wall carries the joint\'s pillar', piece['r1'].endswith('_ab') and piece['r0'].endswith('_a'), piece)
corner = [wall(0, 0.0, 0.0), wall(1, 128.0, -128.0, rz=math.pi / 2)]
got, _r = wallswap.plan(None, None, found=corner, areas=A(), done={})
check('a corner: one pillar where the two meet', pillars(got).count((128, 0)) == 1, pillars(got))
lone = [wall(0, 5000.0, 0.0, e='UrbanCourtyardwallStr02')]
got, _r = wallswap.plan(None, None, found=lone, areas=A(), done={})
check('a wall alone, breached: both its ends carry a pillar', [x[4] for x in got] == ['wall_lava_breach_ab'], [x[4] for x in got])
got, rep = wallswap.plan(None, None, found=row[1:], areas=A(), done={('c', 'r0'): (row[0][2], 'wall_lava_run_ab')})
check('a wall swapped before counts in its joint (no second pillar there) and stays as it is',
      pillars(got) == [(384, 0), (640, 0)] and rep.get('kept') == 1, (pillars(got), rep))
