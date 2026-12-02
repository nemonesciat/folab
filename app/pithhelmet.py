"""FOLab's pith helmet (the user, 24 Nov 2026: "maybe adding a pith helmet", from the picture
docs/waikiki-pith-helmet-reference.png; worn by nobody, an item to find or buy: the user's answer the same day).

  a tall khaki crown of six panels sewn together, a cloth-covered button on top; a band of pleats (the puggaree) round the
  crown's foot; two metal vent eyelets each side (nickel, as the reference's); a wide brim all round, a little longer front and back, falling gently
  to a bound edge; a brown leather chin strap with a nickel buckle, worn up over the front of the brim, riveted each side.

Made as hats.py makes the boater and the lauhala: a lathe of a profile (`hats.Profile`) in the hat's frame (band at z 0, +y
the face, the crown an oval), worn skinned wholly to Bip01 Head as the game's gambler fedora (`nifmake.build_worn`; never
rigid: the exe hangs a rigid hat on the quarter-turned bone and the boater lay on its side, 21 Nov 2026), at hats.FIT
tipped hats.TILT; dropped, the same shapes on the clutter layer (`nifmake.build_dropped`). Three shapes, one draw each:
khaki cloth, leather, metal. Every part a closed solid (`nifmake.open_edges` is 0).

    build(mod)          {'worn', 'go', 'files', 'worn_path', 'go_path', 'box', 'shapes', 'go_shapes'} as hats.build
    clearance(head)     the least room between the game's head and the crown's inside
    record(gd, made)    the ARMO: a copy of the game's Rattan Cowboy Hat (as the straw hats), FOLab's models, "Pith Helmet"
"""
import math

import hats
import nifmake
import recordio
import texpaint as tp

NAME = 'pith'
EDID = 'FOLabPithHelmet'
SHOWN = 'Pith Helmet'
PITH = {'top': 9.3, 'h0': 2.4, 'thick': 0.45, 'brim': 5.2, 'fall': 2.5, 'longer': 1.3, 'roll': 0.3}
VENTS = [(0.24, 4.7), (-0.24, 4.7)]          # (turn from the side, height over the band) each side
STRAP_W, STRAP_T = 1.05, 0.16


# ---------- pictures ----------

KHAKI, KHAKI_DARK, KHAKI_PALE = (194, 174, 130), (150, 132, 94), (214, 198, 158)


def khaki(size=512, seed=411):
    """Khaki drill: a fine twill on the diagonal. The top half is one crown panel (u one panel, its two edges the seams,
    a row of stitches beside each), the bottom half plain cloth for the brim, band and button."""
    c = tp.Canvas(size, size)
    tone, fine = tp.Noise(seed, 8), tp.Noise(seed + 1, 64)
    half = size // 2

    def fn(x, y):
        tw = (x + y) % 6 / 6.0                              # the twill's ribs, on the diagonal
        rib = math.sin(math.pi * tw)
        col = tp._mix(KHAKI_DARK, KHAKI_PALE, 0.42 + 0.18 * rib)
        col = tp._shade(col, 0.93 + 0.1 * tone.at(x / size * 8, y / size * 8) + 0.05 * fine.at(x / size * 64, y / size * 64))
        h = 0.45 + 0.15 * rib
        if y < half:
            d = min(x, size - 1 - x)                        # from the seam
            if d < 3:
                col, h = tp._shade(col, 0.62 + 0.1 * d), 0.15
            elif d < 6:
                col, h = tp._shade(col, 1.06), 0.7          # the cloth folded over at the seam stands up a little
            elif 9 <= d <= 10 and (y // 5) % 2 == 0:
                col, h = tp._shade(col, 0.8), 0.3           # a row of stitches
        return col, h
    c.paint(fn)
    return c


def leather(size=128, seed=412):
    """Brown strap leather: u along the strap, v across it; a stitched line near each edge."""
    c = tp.Canvas(size, size)
    grain, tone = tp.Noise(seed, 32), tp.Noise(seed + 1, 4)

    def fn(x, y):
        col = tp._shade((96, 60, 34), 0.82 + 0.25 * grain.at(x / size * 32, y / size * 32) + 0.1 * tone.at(x / size * 4, y / size * 4))
        h = 0.45 + 0.2 * grain.at(x / size * 32, y / size * 32)
        e = min(y, size - 1 - y)
        if e < 4:
            col, h = tp._shade(col, 0.7), 0.3
        elif 10 <= e <= 12 and (x // 6) % 2 == 0:
            col, h = tp._shade(col, 0.72), 0.25
        return col, h
    c.paint(fn)
    return c


def metal(size=64, seed=413):
    """Nickel-plated steel, as the reference's eyelets and buckle: pale, a little worn."""
    c = tp.Canvas(size, size)
    n = tp.Noise(seed, 8)

    def fn(x, y):
        return tp._shade((184, 186, 188), 0.82 + 0.3 * n.at(x / size * 8, y / size * 8)), 0.5
    c.paint(fn)
    return c


TEXTURES = {'pith_khaki': khaki, 'pith_leather': leather, 'pith_metal': metal}
SHINE = {'pith_khaki': 20, 'pith_leather': 60, 'pith_metal': 160}
_drawn = {}


def canvas(key):
    if key not in _drawn:
        _drawn[key] = TEXTURES[key]()
    return _drawn[key]


def texture_files(key):
    return canvas(key).files(game=True, shine=SHINE[key])


# ---------- the shape ----------

def crown(h):
    """The crown's outer half width (in the oval's measure) at height h over the band: upright from a slight flare at its
    foot to h0, then a tall dome."""
    top, h0 = PITH['top'], PITH['h0']
    if h <= h0:
        return hats.BAND_R + 0.12 * (1 - h / h0)
    return hats.BAND_R * math.sqrt(max(0.0, 1 - ((h - h0) / (top - h0)) ** 2))


def inside(z):
    """How far out the crown's inside is at height z over the band, or None above the inside's top."""
    t = PITH['thick']
    if z > PITH['top'] - t:
        return None
    return max(0.0, crown(z + t) - t)


def clearance(head):
    """The least room between the game's head (hats.head_points) and the crown's inside (negative: the head comes through)."""
    c, s = math.cos(hats.TILT), math.sin(hats.TILT)
    least = None
    for x, y, z in head:
        x, y, z = x - hats.FIT[0], y - hats.FIT[1], z - hats.FIT[2]
        y, z = y * c - z * s, y * s + z * c
        if z < 0:
            continue
        r_in = inside(z)
        r = math.hypot(x, y / hats.BAND_E)
        room = (r_in - r) if r_in is not None else -1.0
        least = room if least is None else min(least, room)
    return least


def fall(f):
    """The brim's fall at f, 0 at the crown to 1 at its edge."""
    return -PITH['fall'] * f ** 1.5


def longer(a, r):
    """Where a point of the brim really lies: front and back a little longer than the sides (a pith helmet's shade)."""
    if r <= hats.BAND_R + 0.3:
        return r
    far = (r - hats.BAND_R) / PITH['brim']
    return r + PITH['longer'] * math.sin(a) ** 2 * far


def brim_at(a, r):
    """(x, y, z) on the brim's top at turn a and distance r out (before `longer`), and its upward normal."""
    f = (r - hats.BAND_R) / PITH['brim']
    z = fall(f)
    rr = longer(a, r)
    x, y = hats.Profile.place(a, rr)
    dz = (fall(min(1.0, f + 0.01)) - fall(max(0.0, f - 0.01))) / (0.02 * PITH['brim'])     # (fall per unit out)
    n = (-dz * math.cos(a), -dz * math.sin(a), 1.0)
    ln = math.sqrt(sum(v * v for v in n))
    return (x, y, z), tuple(v / ln for v in n)


def crown_at(a, z):
    """(x, y, z) on the crown's outside at turn a and height z, and its outward normal."""
    r = crown(z)
    x, y = hats.Profile.place(a, r)
    drdz = (crown(z + 0.05) - crown(z - 0.05)) / 0.1
    nr, nz = 1.0, -drdz
    n = (nr * math.cos(a), nr * math.sin(a) / hats.BAND_E, nz)
    ln = math.sqrt(sum(v * v for v in n))
    return (x, y, z), tuple(v / ln for v in n)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(v):
    ln = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / ln for x in v)


def _at(o, *parts):
    return tuple(o[k] + sum(s * v[k] for s, v in parts) for k in range(3))


def cylinder(s, at, axis, r, lo, hi, sides=14):
    """A closed cylinder round `axis` through `at`, from lo to hi along it: side and both caps, corners of their own."""
    axis = _unit(axis)
    u = _unit(_cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0)))
    w = _cross(axis, u)
    ring = [(math.cos(2 * math.pi * j / sides), math.sin(2 * math.pi * j / sides)) for j in range(sides)]
    side = []
    for j, (c, sn) in enumerate(ring + ring[:1]):
        n = tuple(c * u[k] + sn * w[k] for k in range(3))
        side.append((s.corner(_at(at, (lo, axis), (r * c, u), (r * sn, w)), n, (j / sides, 0.0)),
                     s.corner(_at(at, (hi, axis), (r * c, u), (r * sn, w)), n, (j / sides, 1.0))))
    for j in range(sides):
        (a, b), (c, d) = side[j], side[j + 1]
        s.tri(a, c, b)
        s.tri(b, c, d)
    for h, sign in ((hi, 1.0), (lo, -1.0)):
        n = tuple(sign * v for v in axis)
        mid = s.corner(_at(at, (h, axis)), n, (0.5, 0.5))
        rim = [s.corner(_at(at, (h, axis), (r * c, u), (r * sn, w)), n, (0.5 + 0.5 * c, 0.5 + 0.5 * sn)) for c, sn in ring]
        for j in range(sides):
            s.tri(mid, rim[j], rim[(j + 1) % sides])


def box(s, at, axes, half):
    """A closed box: centre `at`, its three axes (unit) and half sizes, each face its own corners."""
    for k in range(3):
        for sign in (1.0, -1.0):
            n = tuple(sign * v for v in axes[k])
            a, b = axes[(k + 1) % 3], axes[(k + 2) % 3]
            ha, hb = half[(k + 1) % 3], half[(k + 2) % 3]
            c0 = _at(at, (sign * half[k], axes[k]))
            q = [s.corner(_at(c0, (ia * ha, a), (ib * hb, b)), n, ((ia + 1) / 2, (ib + 1) / 2)) for ia, ib in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            s.tri(q[0], q[1], q[2])
            s.tri(q[0], q[2], q[3])


def strap_path(n=40):
    """The chin strap's middle line over the brim, from the left side round the front to the right: stations of
    (point on the brim, up, along)."""
    pts = []
    for k in range(n + 1):
        t = k / n
        a = math.pi * (1 - t)                               # (left, a = pi, through the front, pi / 2, to the right, 0)
        r = hats.BAND_R + 0.6 + 3.7 * math.sin(math.pi * t) ** 0.9
        p, up = brim_at(a, r)
        pts.append((p, up))
    out = []
    for k, (p, up) in enumerate(pts):
        q0, q1 = pts[max(0, k - 1)][0], pts[min(n, k + 1)][0]
        along = _unit(tuple(q1[j] - q0[j] for j in range(3)))
        out.append((p, up, along))
    return out


def strap(s, path):
    """A closed leather strip along the path, STRAP_W wide and STRAP_T thick, lying just over the brim; each face its own
    corners, both ends closed."""
    w, t, lift = STRAP_W / 2, STRAP_T, 0.03
    secs = []
    length = 0.0
    for k, (p, up, along) in enumerate(path):
        if k:
            length += math.dist(p, path[k - 1][0])
        side = _unit(_cross(along, up))
        base = _at(p, (lift, up))
        secs.append((base, up, side, along, length))
    for which in ('top', 'under', 'out', 'in'):
        rows = []
        for base, up, side, along, length in secs:
            if which in ('top', 'under'):
                h = t if which == 'top' else 0.0
                n = up if which == 'top' else tuple(-v for v in up)
                a = s.corner(_at(base, (h, up), (-w, side)), n, (length / 4.0, 0.08))
                b = s.corner(_at(base, (h, up), (w, side)), n, (length / 4.0, 0.92))
            else:
                sg = 1.0 if which == 'out' else -1.0
                n = tuple(sg * v for v in side)
                a = s.corner(_at(base, (sg * w, side)), n, (length / 4.0, 0.0))
                b = s.corner(_at(base, (t, up), (sg * w, side)), n, (length / 4.0, 0.04))
            rows.append((a, b))
        for k in range(len(rows) - 1):
            (a, b), (c, d) = rows[k], rows[k + 1]
            s.tri(a, c, b)
            s.tri(b, c, d)
    for k, sign in ((0, -1.0), (len(secs) - 1, 1.0)):
        base, up, side, along, _l = secs[k]
        n = tuple(sign * v for v in along)
        q = [s.corner(_at(base, (h, up), (sw * w, side)), n, (0.5, 0.5)) for h, sw in ((0, -1), (0, 1), (t, 1), (t, -1))]
        s.tri(q[0], q[1], q[2])
        s.tri(q[0], q[2], q[3])


def shapes():
    """The pith helmet's three shapes (khaki, leather, metal) in the hat's frame."""
    top, thick, brim, h0 = PITH['top'], PITH['thick'], PITH['brim'], PITH['h0']
    edge = hats.BAND_R + brim
    rough = lambda a, r, z: (longer(a, r), z)
    k = hats.Profile('pith_khaki', rough=rough)
    # the crown's outside, six panels round (u one panel), in the picture's top half (v under 0.5)
    hs = [top, top - 0.1, top - 0.4, top - 1.0, top - 1.8, top - 2.8, top - 3.8, top - 4.8, h0 + 0.6, h0, 1.2, 0.0]
    dome = [(crown(h), h) for h in hs]
    dome[0] = (0.0, top)
    k.strip(dome, u_turns=6.0, v_per=0.034)
    # the brim's top, its bound edge, its underside: plain cloth (v over 0.5)
    out = [(hats.BAND_R + brim * f, fall(f)) for f in (0.0, 0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 1.0)]
    out[0] = (crown(0.0), 0.0)
    k.strip(out, u_turns=16.0, v_per=0.08, v0=0.5)
    roll = PITH['roll']                                    # (the bound edge, rolled thicker than the brim)
    k.strip([out[-1], (edge + roll * 0.5, fall(1.0) + roll * 0.25), (edge + roll, fall(1.0) - thick / 2),
             (edge + roll * 0.5, fall(1.0) - thick - roll * 0.25), (edge, fall(1.0) - thick)], u_turns=48.0, v_per=0.3, v0=0.5)
    under = [(r, z - thick) for r, z in reversed(out)]
    under[-1] = (hats.BAND_R - thick, -thick)
    k.strip(under, u_turns=16.0, v_per=0.08, v0=0.5)
    inner = [(max(0.0, crown(h) - thick), h - thick) for h in (0.0, 1.2, h0, h0 + 0.6, top - 4.8, top - 3.8, top - 2.8, top - 1.8, top - 1.0, top - 0.4)]
    inner[0] = (hats.BAND_R - thick, -thick)
    inner.append((0.0, top - thick))
    k.strip(inner, u_turns=6.0, v_per=0.034)
    # the button on top, cloth covered (closed: from the axis over and back under to the axis, inside the crown)
    # (16 round: at the crown's 48 its corners came closer than a weld's reach)
    button = hats.Profile('pith_khaki', sides=16)
    button.strip([(0.0, top + 0.6), (0.34, top + 0.56), (0.6, top + 0.4), (0.66, top + 0.16), (0.56, top - 0.1), (0.0, top - 0.16)],
                 u_turns=2.0, v_per=0.05, v0=0.55)
    # the puggaree: pleats round the crown's foot, a closed ring (its top, the pleated outside, its foot, its inside)
    lo, hi, pleats = 0.12, 2.7, 6
    r_at = lambda z: crown(z) + 0.04
    walk = [(r_at(hi) + 0.1, hi)]
    for p in range(pleats):
        z0 = hi - (hi - lo) * p / pleats
        z1 = hi - (hi - lo) * (p + 1) / pleats
        zm = (z0 + z1) / 2
        walk += [(r_at(z0 - 0.1) + 0.2, z0 - 0.1), (r_at(zm) + 0.16, zm), (r_at(z1 + 0.06) + 0.1, z1 + 0.06)]
    walk.append((r_at(lo) + 0.12, lo))
    k.strip([(r_at(hi) - 0.06, hi), walk[0]], u_turns=12.0, v_per=0.3, v0=0.6)
    k.strip(walk, u_turns=12.0, v_per=0.1, v0=0.6)
    k.strip([walk[-1], (r_at(lo) - 0.06, lo)], u_turns=12.0, v_per=0.3, v0=0.6)
    k.strip([(r_at(lo) - 0.06, lo), (r_at(hi) - 0.06, hi)], u_turns=12.0, v_per=0.1, v0=0.6)
    # leather: the strap, and the dark of each vent's hole
    lea = hats.Profile('pith_leather')
    path = strap_path()
    strap(lea, path)
    # metal: two vent eyelets each side, the buckle, a rivet at each end of the strap
    br = hats.Profile('pith_metal')
    for side in (0.0, math.pi):
        for turn, z in VENTS:
            p, n = crown_at(side + turn, z)
            cylinder(br, p, n, 0.44, -0.12, 0.1)
            cylinder(lea, p, n, 0.22, -0.06, 0.14, sides=10)
    for k_ in (0, len(path) - 1):
        p, up, _along = path[k_]
        cylinder(br, p, up, 0.22, -0.05, 0.03 + STRAP_T + 0.07, sides=12)
    p, up, along = path[int(len(path) * 0.66)]
    side = _unit(_cross(along, up))
    over = 0.03 + STRAP_T + 0.06
    for sg in (1.0, -1.0):                                  # (the frame's two bars across, two along)
        box(br, _at(p, (over, up), (sg * 0.5, along)), (along, side, up), (0.08, 0.8, 0.06))
        box(br, _at(p, (over, up), (sg * 0.72, side)), (along, side, up), (0.5 + 0.08, 0.08, 0.06))
    box(br, _at(p, (over + 0.02, up)), (along, side, up), (0.05, 0.72, 0.05))        # (its tongue)
    return [_joined(k.shape(), button.shape()), lea.shape(), br.shape()]


def _joined(a, b):
    """Two shapes of one picture as one (one draw)."""
    base = len(a['p']) // 3
    return dict(a, p=a['p'] + b['p'], n=a['n'] + b['n'], uv=a['uv'] + b['uv'], i=a['i'] + [base + v for v in b['i']])


# ---------- the files ----------

def build(mod='waikiki'):
    sh = shapes()
    worn = hats._moved(sh, hats.TILT, hats.FIT)
    low = min(s['p'][k] for s in sh for k in range(2, len(s['p']), 3))
    go = hats._moved(sh, 0.0, (0.0, 0.0, -low))
    worn_path, go_path = hats.MESH % (mod, NAME), hats.MESH % (mod, NAME + '_go')
    files = {worn_path: nifmake.build_worn('FOLabPithHelmet', worn),
             go_path: nifmake.build_dropped('FOLabPithHelmetGO', go, mass=0.6, material='cloth')}
    for s in sh:
        key = s['tex'].split('\\')[-1][:-4]
        files[hats.TEX % key], files[hats.NORMAL % key] = texture_files(key)
    pts = [(s['p'][k], s['p'][k + 1], s['p'][k + 2]) for s in go for k in range(0, len(s['p']), 3)]
    bx = [int(math.floor(min(q[k] for q in pts))) for k in range(3)] + [int(math.ceil(max(q[k] for q in pts))) for k in range(3)]
    return {'worn': files[worn_path], 'go': files[go_path], 'files': files, 'worn_path': worn_path, 'go_path': go_path,
            'box': bx, 'shapes': worn, 'go_shapes': go}


def record(gd, made):
    """The ARMO: hats.hat_record's way (a copy of the Rattan Cowboy Hat, FOLab's models), named Pith Helmet."""
    rec = recordio.load(gd, hats._game(gd, hats.GAME_HAT, 'ARMO'))
    rec['src'] = ''
    rec['copied_from'] = gd.key(hats._game(gd, hats.GAME_HAT, 'ARMO'))
    for tag, path in (('MODL', made['worn_path']), ('MOD2', made['go_path'])):
        for s in rec['subs']:
            if s['tag'] == tag:
                s['value'] = path[7:]
    rec['subs'] = [s for s in rec['subs'] if s['tag'] not in ('MODT', 'MO2T', 'MO3T', 'MO4T', 'MODS', 'MO2S', 'MO3S', 'MO4S', 'MODD')]
    for s in rec['subs']:
        if s['tag'] == 'OBND':
            for f, v in zip(s['fields'], made['box']):
                f['value'] = v
    recordio.set_field(rec, 'EDID', EDID)
    recordio.set_field(rec, 'FULL', SHOWN)
    return rec


# ---------- into a mod: found and bought ----------

FIND_IN = ['FOLabNVDuffleBagRandomLootValley', 'FOLabNVDuffleBagRandomLootJapanese', 'FOLabNVDuffleBagRandomLootHuang',
           'FOLabWrackNVDuffleBagRandomLoot', 'FOLabWrackNVDLC02SuitcasezGen01', 'FOLabWrackNVDLC02SuitcasezGen02']
SELL_IN = ['FOLabWaikikiTraderChest']
FIND_LIST = 'FOLabPithHelmetFind'
FIND_NONE = 85              # (in a hundred: how often a bag or suitcase has none)


def ops(gd, pr):
    """(ops, report): the ARMO, a list that is the helmet now and then (FIND_NONE), that list in the mod's own duffle bags
    and suitcases (FIND_IN), the helmet in the Waikiki trader's stock (SELL_IN). Worn by nobody (the user, 24 Nov 2026).
    The files go among the mod's own as the ops are planned. Refused if the mod has it already."""
    import json
    import struct
    import api_characters as ac
    import factionfolk as ff
    import library
    import peopledress
    if ff._mod_key(pr, EDID):
        raise ValueError('The mod already has the pith helmet (Undo it first to make it again).')
    made = build(library.slug(pr.name))
    root = library.assets_dir(pr)
    for path, data in made['files'].items():
        library._put(root, path, data)
    keys = peopledress._Keys(pr)
    hat = keys.add(record(gd, made))
    find = keys.add(peopledress._lvli(gd, FIND_LIST, FIND_NONE, [(hat, 1)]))
    out, rep = list(keys.ops), {'helmet': hat, 'list': find, 'mesh': made['worn_path'], 'box': made['box'], 'found_in': [], 'sold_in': [], 'missing': []}
    for names, item, where in ((FIND_IN, find, 'found_in'), (SELL_IN, hat, 'sold_in')):
        for edid in names:
            k = ff._mod_key(pr, edid, 'CONT')
            if not k:
                rep['missing'].append(edid)
                continue
            rec = json.loads(json.dumps(pr.records[k]))
            s = ff._sub('CONT', 'CNTO', struct.pack('<Ii', 0, 1))
            ff._set_link(s, item)
            ac.insert(rec, s)
            out.append({'op': 'record', 'key': k, 'record': rec})
            rep[where].append(edid)
    return out, rep
