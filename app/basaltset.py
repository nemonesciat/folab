"""Black volcanic rock of FOLab's own, for an island where the Mojave's red canyon rock has no place (the user, 23 Nov
2026: "red canyon rocks generally have no place here. we should make black volcanic models to serve as varieties. closed
solids, of course"). Set 'basalt' of modelsets (meshes\\folab\\basalt, textures\\folab\\basalt), registered at import.

The boulders islandset made (`lava_rock_a/b/c`, in the frames of the game's canyon rocks 06/13/12) are the small end;
here are the big ones. Each is rock as it breaks (`mass`): blocks cut by flat planes run together, so its faces are flat,
its edges sharp and there are clefts between, small breaks over its faces (`rough`); a closed solid as islandset's are (rings round its outline at each height
from the foot up, a fan over the top, a skirt carried on down SKIRT of its height a little in, then a floor), one convex
solid round it, a far version (a coarser mass, `far_only`) for the distant blocks; crags and boulders wear islandset's
pitted basalt, cliffs the picture of columnar joints (`face`): black going grey where it's worn, a little rust-red where it weathers, pale streaks.

- `lava_crag` in the frame of Lonesome Road's NVDLC04RockCanyon01 (x -341..349, y -257..243, z -227..193: its foot
  well under its origin).
- `lava_crag_tall` in the frame of Honest Hearts' NVDLC02RockCanyon16 (x -259..271, y -260..243, z 0..366: standing on
  its origin), which rockdoor stands either side of and over a door into the mountain.
- `lava_boulder` a lone boulder, 300 by 240, 170 up from z 0 (its foot under the ground by its skirt).
- `lava_cliff` and `lava_cliff_low`: faces of jointed columns for a hillside, the origin at the middle of the foot;
  900 across, 420 deep and 720 up, and 620 by 320 by 460. Not yet placed anywhere.

`foot(piece)` is (rim, tips, height) as rubbleset.foot gives a heap's: the visible foot ring and the skirt's bottom
ring, in the piece's frame, so basaltswap can seat any of these, and islandset's rocks, so that none hangs."""
import math
import random

import modelsets
import texpaint as tp
from modelsets import look

SET = 'basalt'
BASALT = (54, 51, 50)
SKIRT = 1.0             # (how far a mass's sides go on down under its foot, of its height: a crag on a hillside near
#                         1 in 1, as beside the doors into the mountain, reaches the ground on its downhill side)
TILE = 260.0            # (units a repeat of the picture covers on a face)


# ---------- the picture ----------

def face(size=512, seed=1301):
    """Basalt as a cliff shows it: columns a hand or two across (joints down the picture, nearly straight), cross-cracks
    between, vesicles, grey where it's worn, a little rust-red where it weathers, pale streaks where water runs. Repeats."""
    c = tp.Canvas(size, size)
    rnd = random.Random(seed)
    big, mid, fine = tp.Noise(seed, 4), tp.Noise(seed + 1, 16), tp.Noise(seed + 2, 64)
    waver = tp.Noise(seed + 3, 8)
    cols = 12                                                   # (columns across a repeat: whole, so it repeats)
    cracks = [rnd.uniform(0, 1) for _ in range(cols)]
    shade = [rnd.uniform(-0.08, 0.08) for _ in range(cols)]
    pits = [(rnd.uniform(0, size), rnd.uniform(0, size), rnd.uniform(1.0, 2.6)) for _ in range(int(size * size / 300))]

    def fn(x, y):
        u = x / float(size) * cols + 0.08 * (waver.at(x * 8.0 / size, y * 8.0 / size) - 0.5)
        k = int(math.floor(u)) % cols
        fu = u - math.floor(u)
        edge = min(fu, 1 - fu)                                  # (0 at a joint)
        v = y / float(size)
        crack = abs(((v * 3 + cracks[k]) % 1.0) - 0.5) * 2      # (1 at a cross-crack)
        g = fine.at(x * 64.0 / size, y * 64.0 / size)
        m = mid.at(x * 16.0 / size, y * 16.0 / size)
        b = big.at(x * 4.0 / size, y * 4.0 / size)
        col = tp._shade(BASALT, 0.62 + 0.8 * m * (0.7 + 0.6 * g) + shade[k])
        if b > 0.74:
            col = tp._mix(col, (88, 62, 50), (b - 0.74) * 1.6)         # (a little weathered red, as the island's)
        if b < 0.16 and g > 0.7:
            col = tp._mix(col, (96, 98, 90), 0.3)                   # (pale where water runs and lichen takes)
        h = 0.45 + 0.3 * m + 0.08 * g
        if edge < 0.04:
            col, h = tp._shade(col, 0.6 + 10 * edge), h - 0.25 * (1 - edge / 0.04)
        if crack > 0.975:
            col, h = tp._shade(col, 0.7), h - 0.12
        return col, h
    c.paint(fn)
    w = c.w
    for px, py, r in pits:
        for y in range(int(py - r), int(py + r) + 1):
            for x in range(int(px - r), int(px + r) + 1):
                if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                    i = (y % size) * w + (x % size)
                    c.rgb[i] = tp._shade(c.rgb[i], 0.5)
                    c.ht[i] -= 0.12
    return c


modelsets.TEXTURES.update({'basalt/face': lambda: face()})


# ---------- the masses ----------
#
# Rock as it breaks: blocks, each the inside of a dozen or so planes (so its faces are flat and its edges sharp), two or
# three run together (clefts between); its outline at each height is where a ray out from the axis last leaves the rock.

def _blocks(rnd, count, planes, flat_top, wide, steep=(0.2, 0.35, 0.45, 0.55, 0.7)):
    """[(centre (x, y), [(normal, d)])]: each block planes round its centre, from steep sides to a tilted top."""
    out = []
    for b in range(count):
        cx, cy = (rnd.uniform(-0.45, 0.45) * wide, rnd.uniform(-0.3, 0.3)) if b else (0.0, 0.0)
        top = rnd.uniform(0.55, 0.95) if b else 1.0
        P = []
        for k in range(planes):
            a = 2 * math.pi * (k + rnd.uniform(-0.35, 0.35)) / planes
            up = rnd.choice(steep)                                           # (sides sloping as broken rock lies)
            n = (math.cos(a) * math.sqrt(1 - up * up), math.sin(a) * math.sqrt(1 - up * up), up)
            P.append((n, (rnd.uniform(0.75, 1.0) * (0.75 if b else 1.0)) * math.sqrt(1 - up * up) + up * top * 0.75))
        for k in range(3):                                                  # (the top: tilted flats)
            a = rnd.uniform(0, 2 * math.pi)
            tilt = rnd.uniform(0.0, 1 - flat_top) * 0.7
            n = (math.cos(a) * tilt, math.sin(a) * tilt, math.sqrt(1 - tilt * tilt))
            P.append((n, top * rnd.uniform(0.92, 1.0)))
        out.append(((cx, cy), P))
    return out


def _exit(P, c, u):
    """Along the ray c + t u (t >= 0), where it leaves the convex block P, or None if it never is in it."""
    lo, hi = 0.0, 1e9
    for n, d in P:
        s = n[0] * c[0] + n[1] * c[1] + n[2] * c[2]
        nu = n[0] * u[0] + n[1] * u[1] + n[2] * u[2]
        if abs(nu) < 1e-12:
            if s > d:
                return None
            continue
        t = (d - s) / nu
        if nu > 0:
            hi = min(hi, t)
        else:
            lo = max(lo, t)
    return hi if hi > lo and hi < 1e9 else None


def _reach(blocks, z, a):
    """How far from the axis a ray at height z, bearing a, runs before it last leaves the rock (0: none there)."""
    u = (math.cos(a), math.sin(a), 0.0)
    best = 0.0
    for (cx, cy), P in blocks:
        t = _exit(P, (-cx, -cy, z), u)
        if t is not None:
            best = max(best, t)
    return best


def _top(blocks):
    """(x, y, z) of the highest point over a block's own middle."""
    best = (0.0, 0.0, 0.0)
    for (cx, cy), P in blocks:
        t = _exit(P, (0.0, 0.0, 0.0), (0.0, 0.0, 1.0))
        if t is not None and t > best[2]:
            best = (cx, cy, t)
    return best


def mass(name, x0, x1, y0, y1, low, high, seed, blocks=3, planes=12, rings=14, n=48, flat_top=0.5, far=True,
         columns=0.0, wide=1.0, steep=(0.2, 0.35, 0.45, 0.55, 0.7), rough=0.07, picture='island/basalt', tile=160.0):
    """A closed mass of basalt filling the box x0..x1, y0..y1 from `low` to `high` (z), its foot ring at `low`: blocks
    cut by planes run together (`_blocks`), one convex solid round it, a far version. columns: the sides fluted that
    much (a cliff of jointed columns). Description with 'foot' as foot() gives."""
    rnd = random.Random(seed)
    B = _blocks(rnd, blocks, planes, flat_top, wide, steep)
    tx, ty, ztop = _top(B)
    heights = [ztop * 0.985 * j / float(rings) for j in range(rings + 1)]
    rows = []
    for z in heights:
        row = []
        for k in range(n):
            a = 2 * math.pi * k / n
            r = _reach(B, z, a)
            if columns:
                r *= 1.0 - columns * (0.5 + 0.5 * math.cos(a * n / 2.0))       # (a column every second point)
            r *= 1.0 + rough * (rnd.random() - 0.5) * (0 < z < ztop * 0.95)  # (small breaks over the faces)
            row.append([r * math.cos(a), r * math.sin(a), z])
        rows.append(row)
    # (where a ring has run out of rock at a bearing (past a lower block's top), it keeps a little of the ring under it,
    # drawn in: the surface steps in over the lower block instead of folding back through the axis)
    for j in range(1, len(rows)):
        for k in range(n):
            if math.hypot(rows[j][k][0], rows[j][k][1]) < 1e-6:
                rows[j][k] = [rows[j - 1][k][0] * 0.35, rows[j - 1][k][1] * 0.35, rows[j][k][2]]
    rows = [[tuple(p) for p in row] + [tuple(row[0])] for row in rows]
    rows.append([(tx * 0.2, ty * 0.2, ztop)] * (n + 1))         # (the top's middle: a fan)
    rows.reverse()                                              # (from the top down: the field's upper side faces out)
    xs = [p[0] for row in rows for p in row]
    ys = [p[1] for row in rows for p in row]
    zs = [p[2] for row in rows for p in row]
    sx, sy = (x1 - x0) / (max(xs) - min(xs)), (y1 - y0) / (max(ys) - min(ys))
    sz = (high - low) / (max(zs) - min(zs))
    fit = lambda p: (x0 + (p[0] - min(xs)) * sx, y0 + (p[1] - min(ys)) * sy, low + (p[2] - min(zs)) * sz)
    rows = [[fit(p) for p in row] for row in rows]
    height = high - low
    foot_row = rows[-1]
    fx = sum(p[0] for p in foot_row[:-1]) / n
    fy = sum(p[1] for p in foot_row[:-1]) / n
    deep = low - SKIRT * height
    rows.append([(fx + (p[0] - fx) * 0.94, fy + (p[1] - fy) * 0.94, deep) for p in foot_row])
    rows.append([(fx, fy, deep)] * (n + 1))                     # (the floor)
    per = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(foot_row, foot_row[1:]))
    uvs = _uvs(rows, per, tile)
    solid_pts = [p for row in rows[1:-2] for p in row[:-1]] + [rows[0][0]]
    import islandset
    hull = islandset._hull_of(solid_pts)
    parts = [{'shape': 'field', 'rows': rows, 'uv': uvs, 'look': 'rock', 'closed': True, 'facing': 'out'},
             {'shape': 'solid', 'points': hull[0], 'faces': hull[1], 'material': 'stone'}]
    if far:
        parts.append(_far(rows, per, tile))
    desc = {'name': name, 'looks': {'rock': look(picture, tile=tile)}, 'parts': parts, 'step': 1e18}
    desc['foot'] = ([p for p in foot_row[:-1]], [p for p in rows[-2][:-1]], height)
    return desc


def _uvs(rows, per, tile=TILE):
    """Texture coordinates: u by the point's place round (the same for every ring, so the joints run straight up), the
    foot's length round a repeat every TILE; v by height."""
    m = len(rows[0]) - 1
    reps = max(1, round(per / tile))
    return [[(reps * k / float(m), -p[2] / tile) for k, p in enumerate(row)] for row in rows]


def _far(rows, per, tile=TILE, every=4):
    """The far version: every fourth point round, every other ring, the same skirt and floor (closed as the model is)."""
    body = rows[1:-2]
    keep = body[::2] if (len(body) - 1) % 2 == 0 else body[::2] + [body[-1]]
    pick = lambda row: row[:-1][::every] + [row[0]]
    rows2 = [pick(rows[0])] + [pick(r) for r in keep] + [pick(rows[-2]), pick(rows[-1])]
    return {'shape': 'field', 'rows': rows2, 'uv': _uvs(rows2, per, tile), 'look': 'rock', 'closed': True, 'facing': 'out', 'far_only': True}


def lava_crag():
    return mass('FOLabBasaltCrag', -341, 349, -257, 243, -227, 193, 1321, blocks=3, planes=16, flat_top=0.55, wide=1.2)


def lava_crag_tall():
    return mass('FOLabBasaltCragTall', -259, 271, -260, 243, 0, 366, 1322, blocks=2, planes=15, flat_top=0.3)


def lava_boulder():
    return mass('FOLabBasaltBoulder', -150, 150, -120, 120, 0, 170, 1323, blocks=1, planes=15, rings=10, n=36, flat_top=0.4, far=False)


def lava_cliff():
    return mass('FOLabBasaltCliff', -450, 450, -210, 210, 0, 720, 1324, blocks=3, planes=9, rings=16, n=64, flat_top=0.7,
                columns=0.035, wide=1.4, steep=(0.0, 0.05, 0.1, 0.2), rough=0.03, picture='basalt/face', tile=TILE)


def lava_cliff_low():
    return mass('FOLabBasaltCliffLow', -310, 310, -160, 160, 0, 460, 1325, blocks=2, planes=9, rings=14, n=56, flat_top=0.7,
                columns=0.035, wide=1.3, steep=(0.0, 0.05, 0.1, 0.2), rough=0.03, picture='basalt/face', tile=TILE)


PIECES = {'lava_crag': ('Basalt crag', lava_crag), 'lava_crag_tall': ('Basalt crag, tall', lava_crag_tall),
          'lava_boulder': ('Basalt boulder', lava_boulder), 'lava_cliff': ('Basalt cliff of columns', lava_cliff),
          'lava_cliff_low': ('Basalt cliff, low', lava_cliff_low)}
for _k, (_label, _fn) in PIECES.items():
    modelsets.PIECES.setdefault(_k, {'label': _label, 'set': SET, 'file': _k, 'describe': _fn, 'edid': _fn()['name']})


def foot(piece):
    """(rim, tips, height) of a rock piece, here or islandset's: the visible foot ring and the skirt's bottom ring in
    its frame, and its height over the foot."""
    desc = modelsets.PIECES[piece]['describe']()
    if desc.get('foot'):
        return desc['foot']
    field = next(p for p in desc['parts'] if p['shape'] == 'field' and not p.get('far_only'))
    rows = field['rows']                                        # (islandset.lava_rock: ..., foot ring, skirt ring, floor)
    rim, tips = [p for p in rows[-3][:-1]], [p for p in rows[-2][:-1]]
    zs = [p[2] for row in rows[:-2] for p in row]
    return rim, tips, max(zs) - min(zs)
