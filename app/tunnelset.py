"""FOLab's own road tunnel pieces (the user, 26 Nov 2026 through the Workshop: "the old highway tunnels: the Pali and/or
Wilson tunnels under the Ko'olau. Long, dark, half-collapsed road tunnels ... kitplan says nothing closes a tunnel's end,
so solve that, e.g. with collapse rubble"). The game has no road tunnel inside (Lonesome Road's NVDLC04RoadTunnel is
canyon and overpass pieces), so these are FOLab's, in set 'tunnel'.

The frame of every bore piece: along +y, `STEP` long (y -STEP/2..STEP/2), the road's top at z 0 on the bore's middle line.
Across: the road ±`ROAD`, a raised walkway each side to the wall's inner face at ±`HALF` (`KERB` high), tiled walls to
`WALL_TOP`, an arch of concrete (an ellipse in `ARCH` boxes) to the crown at `CROWN`; everything `THICK` thick. Every part
is a closed box, each its own convex collision.

- `bore`: a length of tunnel; `bore_cross`: the same with a doorway in its +x wall for a cross passage (turned half round,
  the doorway is in its -x wall); `passage`: a cross passage between two bores `APART` apart, along its own y, floor at
  the walkways' height.
- Ends (nothing beyond them: a tunnel's end is closed by what stands across it): `end_door` a concrete bulkhead across the
  bore at y 0..`END_DEEP`, a service doorway for the game's UtlDoor01 in it; `collapse` the bore fallen in: a plug of broken
  concrete from the road to over the crown, fallen arch slabs heaped against it both sides; `collapse_door` the same, one
  side only, with a doorway dug through it for the game's mine frame and cave door (CaveExitDoorFrame, CaveDoor01).
- Outside, front to -y, origin on the road at the headwall's face: `portal` a concrete box portal (piers, lintel, the bore's
  first `STUB` behind it) closed by a bulkhead with the service door; `portal_ruin` the same fallen in, its lintel broken,
  the mouth full of broken concrete with the mine frame's doorway dug through it.

Walked by walkcheck before anything is laid (`py -3 app/walkcheck.py tunnel`): along a bore, through a cross passage."""
import math
import random

import modelsets
import texpaint as tp
import texwear as tw
from modelsets import look

SET = 'tunnel'
STEP = 1024.0
ROAD = 440.0
HALF = 560.0
KERB = 24.0
WALL_TOP = 380.0
CROWN = 640.0
THICK = 40.0
ARCH = 10
DEEP = 40.0                 # (the road's slab, under z 0)
APART = 2000.0              # (two bores' middle lines this far apart: a cross passage 880 long between their walls)
PASS_W, PASS_H = 300.0, 300.0
END_DEEP = 200.0
UTL = (-80.0, 190.0, 196.0)         # (UtlDoor01's doorway: from x, to x, height; its leaf is -69..180 wide, 183 tall)
MINE = (-150.0, 150.0, 262.0)       # (the mine frame's: 280 across, 252 tall)
STUB = 360.0


def _wall_tile(size=512, seed=900):
    """The tunnel's wall: small glazed tiles, once cream, under two hundred years of soot; some fallen off to the concrete
    behind, a dark band at hand height where traffic dirt splashed."""
    c = tw.Picture(size, size, gloss=60)
    wr = tw.Wear(size, size, seed, grime=1.0, rain=0.6, ledges=(0.0,))
    rnd = random.Random(seed)
    n = 16
    t = size / n
    gone = {(rnd.randrange(n), rnd.randrange(n)) for _ in range(14)}
    tone = [[rnd.uniform(-0.06, 0.05) for _ in range(n)] for _ in range(n)]
    for y in range(size):
        j = int(y / t)
        v = (y % t) / t
        for x in range(size):
            i = int(x / t)
            u = (x % t) / t
            p = y * size + x
            f = wr.fine.v[p]
            col = tw.mul((206, 198, 174), 0.86 + tone[j][i] + 0.1 * f)
            h, depth = 0.55, 0.2
            if u < 0.06 or v < 0.06:
                col, h, depth = tw.mul((120, 114, 100), 0.9 + 0.2 * f), 0.4, 0.8      # grout
            if (j, i) in gone:
                col, h, depth = tw.mul((128, 122, 110), 0.8 + 0.3 * f), 0.3, 1.0
            if y > size * 0.72:
                col = tw.mix(col, tw.GRIME, 0.35 + 0.25 * f)
            col = wr.on(x, y, col, depth)
            c.rgb[p], c.ht[p] = tw.grade(col), h
            if (j, i) in gone or u < 0.06 or v < 0.06:
                c.gloss[p] = 12
    return c


def _asphalt(size=512, seed=910):
    c = tw.concrete(colour=(78, 76, 72), size=size, seed=seed, boards=0, cracks_=0.9, spalls=0.05, gloss=14)
    return c


modelsets.TEXTURES.update({
    'tunnel/tile': lambda: _wall_tile(),
    'tunnel/concrete': lambda: tw.concrete(colour=(150, 146, 138), size=512, seed=901, boards=8, cracks_=0.7, spalls=0.3),
    'tunnel/broken': lambda: tw.concrete(colour=(132, 126, 116), size=512, seed=902, boards=0, cracks_=1.0, spalls=1.0),
    'tunnel/asphalt': lambda: _asphalt(),
    'tunnel/paint': lambda: tp.concrete(colour=(196, 182, 120), seed=903),
    'tunnel/steel': lambda: tw.steel((112, 116, 112), size=256, seed=904, rust=0.6),
})


def _looks():
    return {'tile': look('tunnel/tile', tile=256), 'concrete': look('tunnel/concrete', tile=512), 'broken': look('tunnel/broken', tile=384),
            'road': look('tunnel/asphalt', tile=512), 'paint': look('tunnel/paint', tile=128), 'steel': look('tunnel/steel', tile=128)}


def _box(P, x0, y0, z0, x1, y1, z1, lk, solid=True, material='stone'):
    P.append({'shape': 'box', 'size': [round(x1 - x0, 1), round(y1 - y0, 1), round(z1 - z0, 1)],
              'at': [round((x0 + x1) / 2, 1), round((y0 + y1) / 2, 1), round(z0, 1)], 'look': lk, 'solid': solid, 'material': material})


def _slab(P, a, b, y0, y1, thick, lk, solid=True):
    """A slab across the bore from a to b ((x, z) of its inner face), y0..y1 along, `thick` out from its inner face
    (to the left of a -> b)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dz)
    phi = math.degrees(math.atan2(dz, dx))
    P.append({'shape': 'box', 'size': [round(ln + 6.0, 1), round(y1 - y0, 1), thick], 'at': [round((a[0] + b[0]) / 2, 1), round((y0 + y1) / 2, 1), round((a[1] + b[1]) / 2, 1)],
              'turn': [0, round(-phi, 3), 0], 'look': lk, 'solid': solid, 'material': 'stone'})


def _arch_points():
    """The arch's inner face from the -x wall's top over the crown to the +x wall's."""
    b = CROWN - WALL_TOP
    return [(HALF * math.cos(math.pi * (1 - k / ARCH)), WALL_TOP + b * math.sin(math.pi * (1 - k / ARCH))) for k in range(ARCH + 1)]


def _section(P, y0, y1, gap=None, arch=True, lights=True):
    """A length of bore from y0 to y1. gap: (y0, y1) of a doorway in the +x wall to the passage's height."""
    _box(P, -ROAD, y0, -DEEP, ROAD, y1, 0.0, 'road')
    for s in (-1, 1):
        _box(P, min(s * ROAD, s * HALF), y0, -DEEP, max(s * ROAD, s * HALF), y1, KERB, 'concrete')
        x0, x1 = (HALF, HALF + THICK) if s > 0 else (-HALF - THICK, -HALF)
        if s > 0 and gap:
            g0, g1 = gap
            _box(P, x0, y0, -DEEP, x1, g0, WALL_TOP + 10, 'tile')
            _box(P, x0, g1, -DEEP, x1, y1, WALL_TOP + 10, 'tile')
            _box(P, x0, g0, KERB + PASS_H, x1, g1, WALL_TOP + 10, 'tile')
            _box(P, x0, g0, -DEEP, x1, g1, KERB, 'concrete')         # (the sill: the passage's floor meets the walkway's)
        else:
            _box(P, x0, y0, -DEEP, x1, y1, WALL_TOP + 10, 'tile')
    if arch:
        pts = _arch_points()
        for a, b in zip(pts, pts[1:]):
            _slab(P, a, b, y0, y1, THICK, 'concrete')
    # (a painted line down the middle, in dashes; lamp housings along the crown, long dark)
    L = y1 - y0
    for k in range(int(L // 256)):
        ya = y0 + k * 256 + 40
        _box(P, -6, ya, 0.0, 6, ya + 130, 0.6, 'paint', solid=False)
    if lights and arch:
        for k in range(int(L // 512)):
            ya = y0 + k * 512 + 200
            _box(P, -40, ya, CROWN - 22, 40, ya + 110, CROWN + 2, 'steel', solid=False, material='metal')


def bore():
    P = []
    _section(P, -STEP / 2, STEP / 2)
    return {'name': 'FOLabTunnelBore', 'looks': _looks(), 'parts': P}


def bore_cross():
    P = []
    _section(P, -STEP / 2, STEP / 2, gap=(-PASS_W / 2, PASS_W / 2))
    return {'name': 'FOLabTunnelBoreCross', 'looks': _looks(), 'parts': P}


def passage():
    """From one bore's +x wall's inner face (y 0) to the next's -x wall's inner face (y = APART - 2 HALF): along its own
    y, its floor's top at the walkways' height."""
    P = []
    L = APART - 2 * HALF
    w = PASS_W / 2
    _box(P, -w, 0.0, -DEEP, w, L, KERB, 'concrete')
    for s in (-1, 1):
        _box(P, min(s * w, s * (w + 30)), 0.0, -DEEP, max(s * w, s * (w + 30)), L, KERB + PASS_H + 30, 'concrete')
    _box(P, -w - 30, 0.0, KERB + PASS_H, w + 30, L, KERB + PASS_H + 30, 'concrete')
    _box(P, -30, L / 2 - 50, KERB + PASS_H - 14, 30, L / 2 + 50, KERB + PASS_H, 'steel', solid=False, material='metal')
    return {'name': 'FOLabTunnelPassage', 'looks': _looks(), 'parts': P}


def _wall_with(P, y0, y1, hole, lk, x_half=HALF + THICK + 20, top=CROWN + 60, recess=60.0):
    """A wall across the bore from y0 (its face) to y1, with a doorway (from x, to x, height) recessed `recess` deep and
    closed behind."""
    hx0, hx1, hh = hole
    _box(P, -x_half, y0, -DEEP, hx0, y0 + recess, top, lk)
    _box(P, hx1, y0, -DEEP, x_half, y0 + recess, top, lk)
    _box(P, hx0, y0, hh, hx1, y0 + recess, top, lk)
    _box(P, -x_half, y0 + recess, -DEEP, x_half, y1, top, lk)


def end_door():
    """A bulkhead across the bore at y 0..END_DEEP, the service doorway in it (UtlDoor01 stood at (0, DOOR_AT, 0))."""
    P = []
    _wall_with(P, 0.0, END_DEEP, UTL, 'concrete')
    _box(P, UTL[0] - 16, -6, 0.0, UTL[0], 0.0, UTL[2] + 16, 'steel', solid=False, material='metal')      # (the frame's edge)
    _box(P, UTL[1], -6, 0.0, UTL[1] + 16, 0.0, UTL[2] + 16, 'steel', solid=False, material='metal')
    _box(P, UTL[0] - 16, -6, UTL[2], UTL[1] + 16, 0.0, UTL[2] + 16, 'steel', solid=False, material='metal')
    return {'name': 'FOLabTunnelEndDoor', 'looks': _looks(), 'parts': P}


DOOR_AT = 30.0              # (the door's middle in the recess: along y from the wall's face)


def _heap(P, rnd, side, y_face, n=14, reach=560.0, x_half=HALF):
    """Fallen arch slabs and lumps heaped against a face, out along `side` (+1: +y, -1: -y)."""
    for k in range(n):
        x = rnd.uniform(-x_half + 60, x_half - 60)
        d = rnd.uniform(40, reach)
        hgt = max(30.0, (1 - d / reach) * (CROWN - 80) * rnd.uniform(0.5, 1.0))
        w, l = rnd.uniform(140, 320), rnd.uniform(120, 260)
        y = y_face + side * d
        P.append({'shape': 'box', 'size': [round(w, 1), round(l, 1), round(rnd.uniform(28, 60), 1)],
                  'at': [round(x, 1), round(y, 1), round(hgt * rnd.uniform(0.0, 0.6) - 10, 1)],
                  'turn': [round(rnd.uniform(-35, 35), 1), round(rnd.uniform(-30, 30), 1), round(rnd.uniform(0, 180), 1)],
                  'look': 'broken', 'solid': True, 'material': 'stone'})


def collapse():
    """The bore fallen in, across y -40..40: a plug to over the crown, slabs heaped both sides."""
    P = []
    _box(P, -HALF - THICK - 20, -40.0, -DEEP, HALF + THICK + 20, 40.0, CROWN + 60, 'broken')
    rnd = random.Random(921)
    _heap(P, rnd, -1, -40.0)
    _heap(P, rnd, 1, 40.0)
    return {'name': 'FOLabTunnelCollapse', 'looks': _looks(), 'parts': P}


def collapse_door():
    """The bore fallen in from y 0 on, the mine frame's doorway dug through its face (the frame stood at (0, 0, 0) turned
    so its out points -y), slabs heaped on the -y side away from the doorway."""
    P = []
    _wall_with(P, 0.0, 300.0, MINE, 'broken', recess=40.0)
    rnd = random.Random(922)
    for side_x in (-1, 1):
        for k in range(6):
            x = side_x * rnd.uniform(260, HALF - 40)
            d = rnd.uniform(40, 420)
            P.append({'shape': 'box', 'size': [round(rnd.uniform(120, 260), 1), round(rnd.uniform(100, 220), 1), round(rnd.uniform(28, 60), 1)],
                      'at': [round(x, 1), round(-d, 1), round(max(0.0, (1 - d / 420) * 260 * rnd.uniform(0.3, 1.0)) - 10, 1)],
                      'turn': [round(rnd.uniform(-35, 35), 1), round(rnd.uniform(-30, 30), 1), round(rnd.uniform(0, 180), 1)],
                      'look': 'broken', 'solid': True, 'material': 'stone'})
    return {'name': 'FOLabTunnelCollapseDoor', 'looks': _looks(), 'parts': P}


def _headwall(P, broken=False):
    PIER = 280.0
    _box(P, -HALF - PIER, 0.0, -60.0, -HALF, 140.0, CROWN + 360, 'concrete')
    _box(P, HALF, 0.0, -60.0, HALF + PIER, 140.0, CROWN + 360, 'concrete')
    if broken:
        _box(P, -HALF, 0.0, CROWN + 60, -80.0, 140.0, CROWN + 360, 'concrete')
        P.append({'shape': 'box', 'size': [560.0, 140.0, 300.0], 'at': [560.0, -200.0, -20.0], 'turn': [0, -18.0, 12.0], 'look': 'concrete', 'solid': True, 'material': 'stone'})
    else:
        _box(P, -HALF, 0.0, CROWN + 60, HALF, 140.0, CROWN + 360, 'concrete')
        _box(P, -HALF - PIER - 30, -30, CROWN + 320, HALF + PIER + 30, 150.0, CROWN + 360, 'concrete', solid=False)   # (a coping)
    _box(P, -ROAD, -420.0, -DEEP, ROAD, 0.0, 0.0, 'road')                       # (the road up to the portal)
    _section(P, 0.0, STUB, lights=False)


def portal():
    """Outside: the box portal, the bore's first STUB, the bulkhead at STUB with the service door (UtlDoor01 at
    (0, STUB + DOOR_AT, 0))."""
    P = []
    _headwall(P)
    _wall_with(P, STUB, STUB + END_DEEP, UTL, 'concrete')
    return {'name': 'FOLabTunnelPortal', 'looks': _looks(), 'parts': P}


def portal_ruin():
    """Outside: the portal fallen in, the mine frame's doorway dug through the broken concrete in its mouth (the frame at
    (0, 120, 0), its out to -y)."""
    P = []
    _headwall(P, broken=True)
    _wall_with(P, 120.0, STUB + 200.0, MINE, 'broken', recess=40.0)
    rnd = random.Random(923)
    for side_x in (-1, 1):
        for k in range(5):
            x = side_x * rnd.uniform(240, HALF + 200)
            d = rnd.uniform(-60, 360)
            P.append({'shape': 'box', 'size': [round(rnd.uniform(120, 300), 1), round(rnd.uniform(100, 240), 1), round(rnd.uniform(30, 70), 1)],
                      'at': [round(x, 1), round(-d, 1), round(rnd.uniform(-10, 160), 1)],
                      'turn': [round(rnd.uniform(-35, 35), 1), round(rnd.uniform(-30, 30), 1), round(rnd.uniform(0, 180), 1)],
                      'look': 'broken', 'solid': True, 'material': 'stone'})
    return {'name': 'FOLabTunnelPortalRuin', 'looks': _looks(), 'parts': P}


PIECES = {'tunnel_bore': ('Road tunnel', bore), 'tunnel_bore_cross': ('Road tunnel, a doorway to a cross passage', bore_cross),
          'tunnel_passage': ('Cross passage between two road tunnels', passage), 'tunnel_end_door': ('Road tunnel bulkhead with a service door', end_door),
          'tunnel_collapse': ('Road tunnel fallen in', collapse), 'tunnel_collapse_door': ('Road tunnel fallen in, a way dug through', collapse_door),
          'tunnel_portal': ('Road tunnel portal, closed, a service door', portal), 'tunnel_portal_ruin': ('Road tunnel portal, fallen in, a way dug through', portal_ruin)}
for _k, (_label, _fn) in PIECES.items():
    modelsets.PIECES.setdefault(_k, {'label': _label, 'set': SET, 'file': _k, 'describe': _fn, 'edid': _fn()['name'], 'no_far': _k not in ('tunnel_portal', 'tunnel_portal_ruin')})

# (walkcheck: along a bore and through a cross passage into the next)
WALK = {'goals': [('the far end of the bore', (0.0, STEP / 2 - 60, 0.0)), ('the walkway', (HALF - 50, 0.0, KERB))]}
