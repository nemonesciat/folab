"""Waikiki's own walls in place of the Mojave's (the user, 26 Nov 2026: "yes to Waikiki's own walls"). FOLab's own pieces
(modelsets, set 'walls': meshes\\folab\\walls, textures\\folab\\walls), pictures painted here in numpy (DEV_ONLY), so a
mod with them can be handed round.

Counted over Waikiki's outdoor cells (26 Nov 2026, 1,229 walls of the game's): what reads as the Mojave is the
courtyard wall (UrbanCourtyardwallStr01, and Str02 its breached copy: 715) and McCarran's concrete wall (its 512 and 2048
panels, its round towers, its main gate: 188, the long wall to the west). Junk walls, jersey barriers, the burnt picket
gate and the slave pen are scrap anyone could stand anywhere: left.

Four kinds, each its own pictures (`KINDS`), by where a wall stands on the concept map (wallswap.area):
- 'lava': dry-stacked black basalt, the most Hawaiian (leeward and wild ground, the court's lands); and the great wall in
  McCarran's frames, mortared basalt.
- 'coral': coral block, whitewashed and weathered (old Waikiki round the historic hotels).
- 'huang': grey brick footing, rammed earth, a tiled coping (Huáng land, huangland.Land).
- 'plant': mortared fieldstone with a concrete cap (the plantation towns, restyleset's plantation kit).

Every piece is made in the frame of the game piece it stands in for (`FRAMES`): the courtyard wall along x from -128 to
128, its foot at z 0, 152 high and 62 through, its collision the game's box; a swap is the ref's base and nothing else,
so links, navmeshes and lines stay right. A run's joints are pillars: `run` has none, `run_a` one at its -x end, `run_b`
at its +x end, `run_ab` both; wallswap gives each joint exactly one (two pillars in one place would flicker) and a free
end or a corner its pillar. A pillar is wider than the wall, so a wall meeting another at an angle ends inside it, and on
a slope the step between two lengths at different heights is the pillar's face. `breach*` is the broken copy (Str02's
frame), `gate` a length of 512 with an opening and taller posts, `step` a length whose +x half stands a course higher
(builders' pieces: the swap uses pillars at steps). Every part closed; the wall goes `FOOT` into the ground, drawn only."""
import math

import numpy as np

import modelsets
import texwear as tw
from modelsets import look

SET = 'walls'
PX = 512                    # (a picture's side)
TILE = 256.0                # (game units one picture covers on a wall: 2 pixels a unit)

# ---------- painting ----------


def _pnoise(n, cells, seed, octaves=1):
    """Periodic value noise n x n in 0-1: `cells` lattice squares across, each octave twice as fine, half as strong."""
    rnd = np.random.RandomState(seed)
    out = np.zeros((n, n))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = max(1, int(cells * 2 ** o))
        g = rnd.rand(c, c)
        t = np.arange(n) * c / float(n)
        i0 = np.floor(t).astype(int) % c
        i1 = (i0 + 1) % c
        f = t - np.floor(t)
        f = f * f * (3 - 2 * f)
        a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, i1] * f[None, :]
        b = g[i1][:, i0] * (1 - f)[None, :] + g[i1][:, i1] * f[None, :]
        out += amp * (a * (1 - f)[:, None] + b * f[:, None])
        tot += amp
        amp *= 0.5
    return out / tot


def _voronoi(n, gx, gy, seed, jitter=0.9, warp=0.0, sizes=0.0):
    """Periodic cells: (d1, d2, id) per pixel: distance to the nearest point, to the second, and the nearest's number.
    gx x gy points, one jittered in each square of a grid (distances in pixels); `warp` bends the cells' edges by that
    many pixels (still periodic), so stones aren't polygons; `sizes` (0-1) gives each point a weight, so cells come in
    many sizes with curved edges (distances less each point's weight)."""
    rnd = np.random.RandomState(seed)
    px = (np.arange(gx)[None, :] + 0.5 + (rnd.rand(gy, gx) - 0.5) * jitter) * n / float(gx)
    py = (np.arange(gy)[:, None] + 0.5 + (rnd.rand(gy, gx) - 0.5) * jitter) * n / float(gy)
    wt = rnd.rand(gy, gx) ** 1.5 * sizes * 0.5 * n / float(min(gx, gy))
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    if warp:
        xx = xx + warp * (_pnoise(n, 6, seed + 51, 3) - 0.5) * 2
        yy = yy + warp * (_pnoise(n, 6, seed + 52, 3) - 0.5) * 2
    cx = np.floor(xx * gx / n).astype(int)
    cy = np.floor(yy * gy / n).astype(int)
    size = 0.5 * n / float(max(gx, gy))
    d1 = np.full((n, n), 1e9)
    d2 = np.full((n, n), 1e9)
    ids = np.zeros((n, n), int)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            jx, jy = cx + ox, cy + oy
            wx, wy = jx % gx, jy % gy
            qx = px[wy, wx] + (jx - wx) * n / float(gx)
            qy = py[wy, wx] + (jy - wy) * n / float(gy)
            d = np.hypot(xx - qx, (yy - qy) * gy / float(gx) * 0.62) - wt[wy, wx]
            closer = d < d1
            d2 = np.where(closer, d1, np.minimum(d2, d))
            ids = np.where(closer, wy * gx + wx, ids)
            d1 = np.where(closer, d, d1)
    return d1, d2, ids


def _stones(n, seed, row_h=(26, 48), wide=(1.0, 2.6), p=2.6, gap=0.92, wobble=0.18, chink=0):
    """Stones laid in rough courses, periodic: (f, ids): f per pixel how far inside the nearest stone it is (1 its middle, 0
    its edge, below 0 a void between stones), ids which stone. Each stone a rounded block (a superellipse of power p, its
    rim wobbling by `wobble`), a course's stones `wide` times as long as it is high, every course its own height."""
    rnd = np.random.RandomState(seed)
    heights = []
    while sum(heights) < n:
        heights.append(rnd.uniform(*row_h))
    heights = np.array(heights) * n / sum(heights)
    f = np.full((n, n), -1.0)
    ids = np.zeros((n, n), int)
    wob = _pnoise(n, 10, seed + 1, 3) - 0.5
    y0, k = 0.0, 0
    for h in heights:
        x = rnd.uniform(0, n)
        start = x
        while x < start + n - 1:
            w = h * rnd.uniform(*wide)
            if x + w > start + n:
                w = start + n - x
            cx, cy = x + w / 2.0, y0 + h / 2.0 + rnd.uniform(-0.12, 0.12) * h
            rx, ry = w / 2.0 * gap, h / 2.0 * gap * rnd.uniform(0.9, 1.08)
            xs = np.arange(int(cx - rx - 3), int(cx + rx + 4))
            ys = np.arange(int(cy - ry - 3), int(cy + ry + 4))
            X, Y = np.meshgrid(xs, ys)
            ix, iy = X % n, Y % n
            q = p * rnd.uniform(0.8, 1.25)
            r = (np.abs((X - cx) / rx) ** q + np.abs((Y - cy) / ry) ** q) ** (1.0 / q)
            v = 1 - r / (1 + wobble * 2 * wob[iy, ix])
            better = v > f[iy, ix]
            f[iy[better], ix[better]] = v[better]
            ids[iy[better], ix[better]] = k
            k += 1
            x += w
        y0 += h
    if chink:                                   # (small stones wedged into the voids)
        g, gids = _stones(n, seed + 77, row_h=(chink * 0.6, chink * 1.3), wide=(0.8, 1.6), p=2.0, gap=0.95, wobble=0.25)
        take = (f < 0.02) & (g * 0.7 > f) & (_pnoise(n, 9, seed + 78, 2) > 0.5)
        f = np.where(take, g * 0.7, f)
        ids = np.where(take, gids + k, ids)
    return f, ids


def _mix(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + np.asarray(b, float) * t


def _blur(v, r):
    """Periodic box blur, r pixels, twice (near enough a soft blur)."""
    for _ in range(2):
        acc = np.zeros_like(v)
        for k in range(-r, r + 1):
            acc += np.roll(v, k, 0)
        v = acc / (2 * r + 1)
        acc = np.zeros_like(v)
        for k in range(-r, r + 1):
            acc += np.roll(v, k, 1)
        v = acc / (2 * r + 1)
    return v


def _picture(rgb, ht, gloss):
    pic = tw.Picture(rgb.shape[1], rgb.shape[0])
    pic.rgb = [tuple(p) for p in np.clip(rgb, 0, 255).reshape(-1, 3).tolist()]
    pic.ht = np.clip(ht, 0, 1).ravel().tolist()
    pic.gloss = [int(v) for v in np.clip(gloss, 0, 255).ravel()]
    return pic


def _tone(ids, seed, lo, hi):
    """A number per cell in lo-hi."""
    rnd = np.random.RandomState(seed)
    t = rnd.uniform(lo, hi, ids.max() + 1)
    return t[ids]


def _pits(n, seed, count, r0, r1):
    """A mask of small round pits (vesicles in basalt, pores in coral): 1 in a pit."""
    rnd = np.random.RandomState(seed)
    m = np.zeros((n, n))
    for _ in range(count):
        x, y, r = rnd.uniform(0, n), rnd.uniform(0, n), rnd.uniform(r0, r1)
        x0, x1, y0, y1 = int(x - r - 1), int(x + r + 2), int(y - r - 1), int(y + r + 2)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = 1 - np.hypot(xx - x, yy - y) / r
        m[yy % n, xx % n] = np.maximum(m[yy % n, xx % n], np.clip(d * 3, 0, 1))
    return m


BASALT = np.array([46.0, 44, 44])
LICHEN = (160, 164, 140)
RUST = (116, 70, 50)


def lava_face(seed=7101, mortar=False):
    """Dry-stacked basalt: stones of many sizes laid in rough courses, each its own grey-black and bulging, pitted, worn
    grey where it stands out, a little rust where it weathers, pale lichen on some; deep dark voids where stones don't
    meet (or, `mortar`, grey mortar set back between them: the great wall)."""
    n = PX
    f, ids = _stones(n, seed, row_h=(48, 104), wide=(0.8, 2.2), p=3.4, gap=1.0, wobble=0.34, chink=0 if mortar else 22)
    body = np.clip(f / 0.08, 0, 1)                          # (1 on a stone, 0 in a void)
    form = np.sqrt(np.clip(f, 0, 1))                       # (how far each point of a stone stands out)
    big = _pnoise(n, 4, seed + 1, 3)
    lump = _pnoise(n, 16, seed + 10, 3)
    fine = _pnoise(n, 64, seed + 2, 2)
    tone = _tone(ids, seed + 3, 0.6, 1.3)
    lump = _pnoise(n, 7, seed + 10, 4)
    form = (0.55 * form + 0.45 * lump) * body       # (split faces, not river stones)
    rgb = BASALT[None, None, :] * (tone * (0.8 + 0.4 * big) * (0.88 + 0.24 * fine))[..., None]
    rgb = rgb * (0.62 + 0.55 * form)[..., None]
    worn = np.clip((form - 0.6) * 3.0, 0, 1) * np.clip(big * 1.6 - 0.3, 0, 1)
    rgb = _mix(rgb, (104, 100, 96), worn * 0.5)              # (where it stands out, worn grey)
    rust = np.clip((_pnoise(n, 6, seed + 4, 2) - 0.6) * 4, 0, 1) * _tone(ids, seed + 5, 0, 1.0) * body
    rgb = _mix(rgb, RUST, rust * 0.5)
    lich = np.clip((_pnoise(n, 12, seed + 6, 3) - 0.58) * 5, 0, 1) * (_tone(ids, seed + 7, 0, 1) > 0.6) * body
    rgb = _mix(rgb, LICHEN, lich * 0.65)
    pits = _pits(n, seed + 8, 420, 0.5, 1.6) * body * (_pnoise(n, 5, seed + 11, 2) > 0.45)
    rgb = rgb * (1 - 0.6 * pits)[..., None]
    ht = 0.3 + 0.55 * form * body + 0.03 * fine - 0.1 * pits
    if mortar:
        m = 1 - body
        rgb = _mix(rgb, (116, 112, 104), m * 0.92)
        rgb = rgb * (0.9 + 0.1 * fine)[..., None]
        ht = np.maximum(ht, 0.22 * m + 0.18)
    else:
        deep = 1 - body
        rgb = rgb * (1 - 0.85 * deep)[..., None]             # (voids: deep and dark)
        moss = np.clip((_pnoise(n, 8, seed + 9, 2) - 0.5) * 3, 0, 1) * deep
        rgb = _mix(rgb, (30, 44, 26), moss * 0.45)
        ht = ht * body
    gloss = 16 + 16 * form * (1 - lich)
    return _picture(rgb, ht, gloss)


def lava_cap(seed=7111):
    """Capstones' tops: the same basalt, rounder and more weathered (rain sits on them)."""
    return lava_face(seed)


def coral_face(seed=7201):
    """Coral block in courses, laid in lime: whitewashed, the wash peeling to grey-ochre coral full of pores, rain streaks
    run down, the joints a little proud of the worn blocks' edges."""
    n = PX
    rnd = np.random.RandomState(seed)
    rows = 10
    rh = n / float(rows)
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    yy = yy + 2.5 * (_pnoise(n, 12, seed + 21, 2) - 0.5) * 2       # (courses not ruled straight)
    yy = yy % n
    row = np.floor(yy / rh).astype(int)
    vy = yy - row * rh                                      # (within the course)
    # each course its own joints along it (periodic)
    ids = np.zeros((n, n), int)
    vx = np.zeros((n, n))
    bl = np.zeros((n, n))
    for r in range(rows):
        cuts = [0.0]
        while cuts[-1] < n:
            cuts.append(cuts[-1] + rnd.uniform(1.4, 3.8) * rh)
        cuts = np.array(cuts) * (n / cuts[-1])             # (stretched to close the row: it tiles)
        off = rnd.uniform(0, n)
        sel = row == r
        x = (xx[sel] + off) % n
        k = np.searchsorted(cuts, x, side='right') - 1
        ids[sel] = r * 100 + k
        vx[sel] = np.minimum(x - cuts[k], cuts[k + 1] - x)
        bl[sel] = cuts[k + 1] - cuts[k]
    jy = np.minimum(vy, rh - vy)
    j = np.minimum(vx, jy)
    edge = np.clip((j - 1.5) / 4.0, 0, 1)
    big = _pnoise(n, 4, seed + 1, 3)
    fine = _pnoise(n, 64, seed + 2, 2)
    coral = np.array([192.0, 176, 146]) * _tone(ids, seed + 3, 0.85, 1.12)[..., None] * (0.88 + 0.22 * fine)[..., None]
    pores = _pits(n, seed + 4, 2600, 0.6, 1.8)
    coral = coral * (1 - 0.45 * pores)[..., None]
    wash = np.array([242.0, 238, 226]) * (0.95 + 0.05 * fine)[..., None]
    peel = np.clip((_pnoise(n, 7, seed + 5, 4) - 0.56) * 7, 0, 1)
    peel = np.maximum(peel, (1 - edge) * 0.6)               # (the wash goes first at the blocks' edges)
    rgb = _mix(wash, coral, peel)
    streak = _pnoise(n, 3, seed + 6, 2)
    sx = _pnoise(n, 40, seed + 7, 1)
    runs = np.clip((np.roll(sx, 0, 0) * 0 + _blur(sx, 1)[0:1, :].repeat(n, 0) - 0.55) * 4, 0, 1) * streak
    rgb = _mix(rgb, (150, 148, 134), runs * 0.22)           # (rain streaks, down the wall)
    algae = np.clip((_pnoise(n, 5, seed + 8, 3) - 0.74) * 4, 0, 1)
    rgb = _mix(rgb, (98, 104, 84), algae * 0.25)
    mortar = np.array([214.0, 208, 192]) * (0.9 + 0.1 * fine)[..., None]
    rgb = _mix(mortar, rgb, edge)
    ht = 0.42 + 0.3 * np.sqrt(edge) + 0.06 * big - 0.08 * pores * peel - 0.05 * peel + 0.02 * fine
    gloss = 16 + 10 * (1 - peel)
    return _picture(rgb, ht, gloss)


def coral_cap(seed=7211):
    """The coping slab: lime-washed render, worn, rain-darkened."""
    n = PX
    big = _pnoise(n, 3, seed, 4)
    fine = _pnoise(n, 64, seed + 1, 2)
    rgb = np.array([226.0, 222, 208]) * (0.86 + 0.14 * big)[..., None] * (0.95 + 0.06 * fine)[..., None]
    dark = np.clip((_pnoise(n, 6, seed + 2, 3) - 0.55) * 3, 0, 1)
    rgb = _mix(rgb, (128, 128, 116), dark * 0.4)
    chips = np.clip((_pnoise(n, 24, seed + 3, 2) - 0.78) * 8, 0, 1)
    rgb = _mix(rgb, (170, 158, 134), chips)
    return _picture(rgb, 0.5 + 0.05 * big - 0.08 * chips + 0.02 * fine, 22 + 0 * big)


def brick_face(seed=7301):
    """The Huáng's footing: grey fired brick, stretcher bond, white lime joints, worn corners, a few spalled."""
    n = PX
    rows = 16
    rh = n / float(rows)
    bw = rh * 3.6
    per = int(round(n / bw))
    bw = n / float(per)
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    row = np.floor(yy / rh).astype(int)
    x = (xx + (row % 2) * bw / 2.0) % n
    col = np.floor(x / bw).astype(int)
    ids = row * 100 + col
    vx = np.minimum(x - col * bw, (col + 1) * bw - x)
    vy = np.minimum(yy - row * rh, (row + 1) * rh - yy)
    j = np.minimum(vx, vy)
    edge = np.clip((j - 1.2) / 3.0, 0, 1)
    big = _pnoise(n, 4, seed + 1, 3)
    fine = _pnoise(n, 64, seed + 2, 2)
    tone = _tone(ids, seed + 3, 0.8, 1.15)
    brick = np.array([112.0, 116, 120]) * (tone * (0.86 + 0.2 * big) * (0.9 + 0.14 * fine))[..., None]
    spall = (_tone(ids, seed + 4, 0, 1) > 0.9) * np.clip((_pnoise(n, 20, seed + 5, 2) - 0.45) * 4, 0, 1)
    brick = _mix(brick, (88, 84, 80), spall)
    mortar = np.array([206.0, 202, 190]) * (0.85 + 0.15 * fine)[..., None]
    rgb = _mix(mortar, brick, edge)
    ht = 0.36 + 0.3 * np.sqrt(edge) - 0.1 * spall + 0.03 * fine
    return _picture(rgb, ht, 20 + 6 * edge)


def earth_face(seed=7311):
    """Rammed earth: ochre-tan lifts in layers, the lines between the formwork lifts, a pebble here and there, rows of
    tie holes, rain-eroded down from the coping."""
    n = PX
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    big = _pnoise(n, 3, seed, 4)
    fine = _pnoise(n, 96, seed + 1, 2)
    lift = n / 4.0                                          # (four lifts a picture: one every 64 units)
    v = (yy % lift) / lift
    layers = 0.5 + 0.5 * np.sin(v * math.pi * 2 * 6 + 3 * _pnoise(n, 8, seed + 2, 2))
    rgb = np.array([178.0, 146, 104]) * (0.84 + 0.12 * layers + 0.12 * big)[..., None] * (0.94 + 0.1 * fine)[..., None]
    line = np.clip(1 - np.minimum(yy % lift, lift - yy % lift) / 2.5, 0, 1)
    rgb = _mix(rgb, (120, 96, 66), line * 0.6)
    peb = _pits(n, seed + 3, 500, 1.2, 3.2)
    rgb = _mix(rgb, (128, 118, 104), peb * 0.8)
    holes = np.zeros((n, n))
    for k in (1, 3):
        cy = k * lift + lift - 9
        for cx in np.arange(0, n, n / 3.0) + 60 * (k % 3):
            d = np.hypot(xx - cx % n, yy - cy)
            holes = np.maximum(holes, np.clip(1 - d / 5.0, 0, 1) * 1.5)
    holes = np.clip(holes, 0, 1)
    rgb = rgb * (1 - 0.6 * holes)[..., None]
    gully = np.clip((_blur(_pnoise(n, 32, seed + 4, 1), 1)[0:1, :].repeat(n, 0) - 0.62) * 5, 0, 1) * big
    rgb = _mix(rgb, (150, 118, 82), gully * 0.5)
    ht = 0.5 + 0.08 * layers - 0.1 * line + 0.1 * peb - 0.3 * holes - 0.08 * gully + 0.04 * fine
    return _picture(rgb, ht, 14 + 0 * big)


def roof_tile(seed=7321):
    """Grey clay roof tiles: rows of channels running down the slope (pictures' y), each row's lower edge dark where it
    laps the next, a few cracked or lichened."""
    n = PX
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    across = 16
    w = n / float(across)
    u = (xx % w) / w
    cyl = np.sin(u * math.pi)                               # (a round tile across each channel)
    rows = 8
    rh = n / float(rows)
    v = (yy % rh) / rh
    lap = np.clip((v - 0.86) * 8, 0, 1)
    ids = (yy // rh).astype(int) * 100 + (xx // w).astype(int)
    big = _pnoise(n, 4, seed + 1, 3)
    fine = _pnoise(n, 64, seed + 2, 2)
    tone = _tone(ids, seed + 3, 0.82, 1.12)
    rgb = np.array([104.0, 108, 110]) * (tone * (0.55 + 0.5 * cyl) * (0.9 + 0.16 * big))[..., None] * (0.94 + 0.08 * fine)[..., None]
    rgb = rgb * (1 - 0.55 * lap)[..., None]
    lich = np.clip((_pnoise(n, 9, seed + 4, 3) - 0.66) * 5, 0, 1)
    rgb = _mix(rgb, (150, 152, 120), lich * 0.6)
    ht = 0.3 + 0.45 * cyl - 0.2 * lap + 0.03 * fine
    return _picture(rgb, ht, 30 + 20 * cyl)


def fieldstone_face(seed=7401):
    """Mortared fieldstone: rounded stones of many colours (grey basalt, brown, tan) in rough courses, sandy grey mortar
    set back between them."""
    n = PX
    f, ids = _stones(n, seed, row_h=(26, 46), wide=(0.9, 2.0), p=2.8, gap=0.98, wobble=0.26, chink=12)
    body = np.clip(f / 0.1, 0, 1)
    dome = np.sqrt(np.clip(f, 0, 1))
    big = _pnoise(n, 4, seed + 1, 3)
    fine = _pnoise(n, 64, seed + 2, 2)
    pal = np.array([[112, 108, 102], [128, 114, 96], [146, 136, 118], [98, 96, 94], [136, 124, 108], [118, 110, 100]], float)
    pick = np.random.RandomState(seed + 3).randint(0, len(pal), ids.max() + 1)[ids]
    stone = pal[pick] * (_tone(ids, seed + 4, 0.85, 1.15) * (0.78 + 0.34 * dome) * (0.92 + 0.14 * fine))[..., None]
    mortar = np.array([150.0, 144, 132]) * (0.85 + 0.2 * big)[..., None] * (0.9 + 0.12 * fine)[..., None]
    rgb = _mix(mortar, stone, body)
    dirt = np.clip((_pnoise(n, 5, seed + 5, 3) - 0.55) * 3, 0, 1)
    rgb = _mix(rgb, (84, 80, 66), dirt * 0.3)
    ht = 0.22 + 0.6 * dome * body + 0.04 * fine
    return _picture(rgb, ht, 18 + 18 * dome * body)


def concrete_cap(seed=7411):
    """The plantation walls' poured cap: concrete, weathered, rust-stained here and there, a few cracks."""
    n = PX
    big = _pnoise(n, 3, seed, 4)
    fine = _pnoise(n, 96, seed + 1, 2)
    rgb = np.array([170.0, 166, 156]) * (0.84 + 0.18 * big)[..., None] * (0.92 + 0.12 * fine)[..., None]
    stain = np.clip((_pnoise(n, 7, seed + 2, 3) - 0.6) * 4, 0, 1)
    rgb = _mix(rgb, (126, 100, 76), stain * 0.35)
    crack = np.zeros((n, n))
    rgb = rgb * (1 - 0.5 * crack)[..., None]
    return _picture(rgb, 0.5 + 0.05 * big - 0.2 * crack + 0.03 * fine, 26 + 0 * big)


def timber(seed=7501):
    """Old heavy timber: dark koa-brown boards with grain along x, grey where the sun bleached them, iron-stained."""
    n = PX
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    boards = 6
    bh = n / float(boards)
    row = np.floor(yy / bh).astype(int)
    vy = np.minimum(yy - row * bh, (row + 1) * bh - yy)
    gap = np.clip((vy - 1.0) / 2.5, 0, 1)
    g = _pnoise(n, 3, seed, 3)
    grain = 0.5 + 0.5 * np.sin((yy * 0.9 + 18 * _pnoise(n, 4, seed + 1, 3) + row * 37) * 0.8)
    rgb = np.array([104.0, 74, 50]) * (0.75 + 0.25 * grain + 0.1 * g)[..., None]
    bleach = np.clip((_pnoise(n, 5, seed + 2, 3) - 0.45) * 2, 0, 1)
    rgb = _mix(rgb, (128, 120, 108), bleach * 0.55)
    rgb = rgb * (0.3 + 0.7 * gap)[..., None]
    return _picture(rgb, 0.3 + 0.5 * gap + 0.06 * grain, 14 + 0 * g)


modelsets.TEXTURES.update({
    'walls/lava': lambda: lava_face(),
    'walls/lava_cap': lambda: lava_cap(),
    'walls/lava_mortared': lambda: lava_face(seed=7121, mortar=True),
    'walls/coral': lambda: coral_face(),
    'walls/coral_cap': lambda: coral_cap(),
    'walls/brick': lambda: brick_face(),
    'walls/earth': lambda: earth_face(),
    'walls/tile': lambda: roof_tile(),
    'walls/fieldstone': lambda: fieldstone_face(),
    'walls/concrete': lambda: concrete_cap(),
    'walls/timber': lambda: timber(),
})


# ---------- the pieces ----------
#
# The courtyard wall's frame (UrbanCourtyardwallStr01/02): along x from -HALF to HALF, through y within +-THICK, foot at z 0,
# HIGH tall; its collision one box, ours the same. Pillars straddle a length's end (PIER square), so whichever way a wall
# meets another, its end is inside one.

HALF, THICK, HIGH = 128.0, 31.0, 152.0
FOOT = 90.0                 # (how far a wall goes on into the ground, drawn only: on a slope its foot doesn't show)
PIER = 74.0
GAP = 230.0                 # (a gate's opening)
STEP = 48.0                 # (how much higher a step's +x half stands)

# each kind: its pictures, the body's half thickness, its top, the pillar's top, how the top is finished
KINDS = {
    'lava': {'label': 'Lava-rock', 'face': 'walls/lava', 'cap': 'walls/lava_cap', 'half': 27.0, 'top': 128.0, 'pier_top': 168.0,
             'finish': 'capstones'},
    'coral': {'label': 'Coral block', 'face': 'walls/coral', 'cap': 'walls/coral_cap', 'half': 25.0, 'top': 138.0, 'pier_top': 164.0,
              'finish': 'slab'},
    'huang': {'label': 'Huáng brick and earth', 'face': 'walls/earth', 'plinth': 'walls/brick', 'cap': 'walls/tile', 'half': 26.0,
              'top': 128.0, 'pier_top': 158.0, 'finish': 'tiles'},
    'plant': {'label': 'Plantation stone', 'face': 'walls/fieldstone', 'cap': 'walls/concrete', 'half': 26.0, 'top': 136.0,
              'pier_top': 160.0, 'finish': 'slab'},
}
ENDS = {'': '', 'a': ', pillar at one end', 'b': ', pillar at the other end', 'ab': ', pillars'}


def _looks(k):
    K = KINDS[k]
    out = {'face': look(K['face'], tile=TILE), 'cap': look(K['cap'], tile=TILE / 2)}
    if 'plinth' in K:
        out['plinth'] = look(K['plinth'], tile=TILE / 2)
    return out


def _box(P, x0, y0, z0, x1, y1, z1, lk, solid=False, far=False, turn=None, **faces):
    p = {'shape': 'box', 'size': [x1 - x0, y1 - y0, z1 - z0], 'at': [(x0 + x1) / 2.0, (y0 + y1) / 2.0, z0], 'look': lk,
         'solid': solid, 'far': far, 'material': 'stone'}
    if turn:
        p['turn'] = list(turn)
    if faces:
        p['faces'] = faces
    P.append(p)
    return p


def _solid_box(P, x0, y0, z0, x1, y1, z1):
    """Collision alone: one box."""
    pts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    P.append({'shape': 'solid', 'points': pts, 'faces': faces, 'material': 'stone'})


def _body(P, k, x0, x1, top=None, low=None, seed=0):
    """A length of wall from x0 to x1: its body down into the ground, finished on top as its kind is."""
    K = KINDS[k]
    h = K['half']
    top = K['top'] if top is None else top
    bottom = -FOOT if low is None else low
    rnd = np.random.RandomState(seed)
    if 'plinth' in K:                                       # (Huáng: a grey brick footing, rammed earth on it)
        _box(P, x0, -h - 3, bottom, x1, h + 3, 40.0, 'plinth')
        _box(P, x0, -h, 40.0, x1, h, top, 'face')
    else:
        _box(P, x0, -h, bottom, x1, h, top, 'face')
    if K['finish'] == 'slab':                               # (a coping slab a little proud each side)
        _box(P, x0, -h - 4, top, x1, h + 4, top + 12, 'cap')
    elif K['finish'] == 'capstones':                        # (flat stones laid across the top, each its own)
        x = x0
        while x < x1 - 1:
            w = min(x1 - x, rnd.uniform(34, 66))
            if x1 - (x + w) < 20:
                w = x1 - x
            hh = rnd.uniform(14, 22)
            _box(P, x + 1, -h - rnd.uniform(1, 6), top - 4, x + w - 1, h + rnd.uniform(1, 6), top + hh, 'cap',
                 turn=(rnd.uniform(-2.5, 2.5), rnd.uniform(-2.5, 2.5), 0))
            x += w
    elif K['finish'] == 'tiles':                            # (a little tiled roof: two slopes, a ridge)
        _tiles(P, x0, x1, h + 14, top)


def _tiles(P, x0, x1, half, z):
    """A tiled coping from x0 to x1: two slopes from eaves `half` out each side at z up to a ridge, the tiles' channels
    running down the slopes; a block under them closes it."""
    rise = 22.0
    slope = math.hypot(half, rise)
    ang = math.degrees(math.atan2(rise, half))
    for side in (-1, 1):
        p = _box(P, x0, -slope / 2.0, 0, x1, slope / 2.0, 6.0, 'cap')
        p['at'] = [(x0 + x1) / 2.0, side * half / 2.0, z + rise / 2.0 - 3.0]
        p['turn'] = [side * ang, 0, 0]
    _box(P, x0, -7, z + rise - 4, x1, 7, z + rise + 7, 'cap')                 # (the ridge)
    _box(P, x0, -half + 8, z - 6, x1, half - 8, z + 2, 'face')                # (under the slopes)


def _pier(P, k, x, top=None, low=None):
    """A pillar straddling x: the kind's face, a cap on it."""
    K = KINDS[k]
    top = K['pier_top'] if top is None else top
    bottom = -FOOT if low is None else low
    s = PIER / 2.0
    lk = 'plinth' if 'plinth' in K else 'face'
    _box(P, x - s, -s, bottom, x + s, s, top, lk)
    _solid_box(P, x - s, -s, 0.0, x + s, s, top)
    if K['finish'] == 'tiles':                              # (a little hipped cap of tiles: a four-sided cone)
        P.append({'shape': 'cone', 'r': s * 1.5, 'h': 26.0, 'sides': 4, 'phase': 45.0, 'at': [x, 0, top], 'look': 'cap',
                  'solid': False, 'material': 'stone'})
    elif K['finish'] == 'capstones':
        _box(P, x - s - 4, -s - 4, top, x + s + 4, s + 4, top + 16, 'cap', turn=(1.5, -1.0, 3.0))
    else:
        _box(P, x - s - 5, -s - 5, top, x + s + 5, s + 5, top + 12, 'cap')
        _box(P, x - s + 8, -s + 8, top + 12, x + s - 8, s - 8, top + 20, 'cap')


def _rubble(P, k, seed, xs=(-70, 70), count=9):
    """Fallen stones by a breach, both sides of the wall, on the ground."""
    rnd = np.random.RandomState(seed)
    K = KINDS[k]
    for i in range(count):
        lk = 'plinth' if 'plinth' in K and rnd.rand() < 0.4 else 'face'
        x = rnd.uniform(*xs)
        side = 1 if i % 2 else -1
        y = side * rnd.uniform(K['half'] + 10, K['half'] + 70)
        a, b, c = rnd.uniform(22, 48), rnd.uniform(18, 36), rnd.uniform(12, 26)
        _box(P, x - a / 2, y - b / 2, -6, x + a / 2, y + b / 2, c - 6, lk,
             turn=(rnd.uniform(-14, 14), rnd.uniform(-14, 14), rnd.uniform(0, 180)))


def _bare(P, k, x0, x1, top):
    """A length broken off at `top`: the body alone, no coping (the courses that fell took it)."""
    K = KINDS[k]
    h = K['half']
    if 'plinth' in K:
        _box(P, x0, -h - 3, -FOOT, x1, h + 3, min(40.0, top), 'plinth')
        if top > 40:
            _box(P, x0, -h, 40.0, x1, h, top, 'face')
    else:
        _box(P, x0, -h, -FOOT, x1, h, top, 'face')


def run(k, ends=''):
    """A length in the courtyard wall's frame; `ends` 'a' a pillar at -x, 'b' at +x."""
    P = []
    _body(P, k, -HALF, HALF, seed=11)
    _solid_box(P, -HALF, -THICK, 0.0, HALF, THICK, HIGH)
    if 'a' in ends:
        _pier(P, k, -HALF)
    if 'b' in ends:
        _pier(P, k, HALF)
    return {'name': 'FOLabWall%sRun%s' % (k.capitalize(), ends.upper()), 'looks': _looks(k), 'parts': P}


def breach(k, ends=''):
    """The broken length (Str02's frame): its middle fallen to a low sill, the courses stepping down to it, stones fallen
    both sides."""
    K = KINDS[k]
    P = []
    t = K['top']
    for x0, x1, top in ((-HALF, -58.0, None), (-58.0, -26.0, t - 46), (-26.0, 26.0, 46.0), (26.0, 58.0, t - 58), (58.0, HALF, None)):
        if top is None:
            _body(P, k, x0, x1, seed=int(x0) + 200)
        else:
            _bare(P, k, x0, x1, top)
        _solid_box(P, x0, -THICK, 0.0, x1, THICK, HIGH if top is None else top)
    _rubble(P, k, seed=17)
    if 'a' in ends:
        _pier(P, k, -HALF)
    if 'b' in ends:
        _pier(P, k, HALF)
    return {'name': 'FOLabWall%sBreach%s' % (k.capitalize(), ends.upper()), 'looks': _looks(k), 'parts': P}


def gate(k):
    """A length of 512 with an opening of GAP in its middle between taller pillars (for builders: none of the game's
    frames is one)."""
    K = KINDS[k]
    P = []
    post = GAP / 2.0 + PIER / 2.0
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (GAP / 2.0 + PIER / 2.0), sx * 2 * HALF))
        _body(P, k, x0, x1, seed=31 + sx)
        _solid_box(P, x0, -THICK, 0.0, x1, THICK, HIGH)
        _pier(P, k, sx * post, top=K['pier_top'] + 50)
        _pier(P, k, sx * 2 * HALF)
    return {'name': 'FOLabWall%sGate' % k.capitalize(), 'looks': _looks(k), 'parts': P}


def step(k):
    """A length whose +x half stands STEP higher, a pillar at the step (for a wall up a slope)."""
    K = KINDS[k]
    P = []
    _body(P, k, -HALF, 0.0, seed=41)
    _body(P, k, 0.0, HALF, top=K['top'] + STEP, seed=42)
    _solid_box(P, -HALF, -THICK, 0.0, 0.0, THICK, HIGH)
    _solid_box(P, 0.0, -THICK, 0.0, HALF, THICK, HIGH + STEP)
    _pier(P, k, 0.0, top=K['pier_top'] + STEP)
    return {'name': 'FOLabWall%sStep' % k.capitalize(), 'looks': _looks(k), 'parts': P}


PIECES = {}
for _k, _K in KINDS.items():
    for _e in ('', 'a', 'b', 'ab'):
        _s = '_' + _e if _e else ''
        PIECES['wall_%s_run%s' % (_k, _s)] = ('%s wall%s' % (_K['label'], ENDS[_e]), (lambda k=_k, e=_e: run(k, e)))
        PIECES['wall_%s_breach%s' % (_k, _s)] = ('%s wall, breached%s' % (_K['label'], ENDS[_e]), (lambda k=_k, e=_e: breach(k, e)))
    PIECES['wall_%s_gate' % _k] = ('%s wall, gateway' % _K['label'], (lambda k=_k: gate(k)))
    PIECES['wall_%s_step' % _k] = ('%s wall, step up' % _K['label'], (lambda k=_k: step(k)))
NO_FAR = set(PIECES)        # (a courtyard wall is too low to be seen from the next cell)


def _register():
    for key, (label, fn) in PIECES.items():
        modelsets.PIECES.setdefault(key, {'label': label, 'set': SET, 'file': key, 'describe': fn, 'edid': fn()['name'],
                                          'no_far': key in NO_FAR})


_register()


# ---------- the great wall, in McCarran's frames (the long wall to the west), mortared basalt ----------
#
# wallReg (NVMcCarranWallReg01): x -256 to 256, collision +-79 through, z -250 to 441; wallLong (Reg02) the same from -256 to
# 1792; the round towers (Wall03 whole, Wall02 damaged: r 295, 1,050 high; Wall04 broken, r 345, 949); the main gate (x -261
# to 270, y +-603, 743 high, closed). A panel's ends are half pilasters, so two panels end to end make one whole one (their
# faces meet, none overlaps). Each has a far version (it stands 6 m tall over open ground).

GREAT_LOOKS = lambda: {'face': look('walls/lava_mortared', tile=TILE * 2), 'cap': look('walls/lava_cap', tile=TILE),
                       'wood': look('walls/timber', tile=TILE)}
G_LOW, G_TOP, G_HALF = -250.0, 441.0, 79.0
TIERS = ((G_LOW, 140.0, 79.0), (140.0, 300.0, 72.0), (300.0, 412.0, 66.0))       # (setbacks up the wall: z from, to, half)


def _panel(P, x0, x1, seed):
    for z0, z1, h in TIERS:
        _box(P, x0, -h, z0, x1, h, z1, 'face', far=True)
    rnd = np.random.RandomState(seed)
    x = x0
    while x < x1 - 1:                                       # (coping stones along the top)
        w = min(x1 - x, rnd.uniform(70, 120))
        if x1 - (x + w) < 40:
            w = x1 - x
        _box(P, x + 1, -74, 408, x + w - 1, 74, G_TOP + rnd.uniform(-6, 4), 'cap', far=True,
             turn=(rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), 0))
        x += w


def _pilaster(P, x0, x1):
    """A pilaster (a buttress) from x0 to x1, a little proud of the wall, up past its coping."""
    _box(P, x0, -86, G_LOW, x1, 86, G_TOP + 8, 'face', far=True)
    _box(P, x0 - 0.0, -92, G_TOP + 8, x1, 92, G_TOP + 26, 'cap', far=True)


def great_panel(long=False):
    P = []
    x1 = 1792.0 if long else 256.0
    _panel(P, -256.0, x1, 51 if long else 50)
    _solid_box(P, -253.0, -G_HALF, G_LOW, x1 - 3.0, G_HALF, G_TOP)
    _pilaster(P, -256.0, -216.0)
    _pilaster(P, x1 - 40.0, x1)
    if long:
        for x in (256.0, 768.0, 1280.0):
            _pilaster(P, x - 40.0, x + 40.0)
    return {'name': 'FOLabGreatWall%s' % ('Long' if long else ''), 'looks': GREAT_LOOKS(), 'parts': P}


def _rubble_ring(P, r, seed, count=14, lk='face'):
    rnd = np.random.RandomState(seed)
    for i in range(count):
        a = rnd.uniform(0, 2 * math.pi)
        d = r + rnd.uniform(10, 120)
        x, y = d * math.cos(a), d * math.sin(a)
        s = rnd.uniform(30, 80)
        _box(P, x - s / 2, y - s * 0.4, -10, x + s / 2, y + s * 0.4, s * 0.6, lk,
             turn=(rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 180)))


def _solid_round(P, r, z0, z1, n=16):
    """Collision alone: a round prism (n sides) from z0 to z1."""
    ring = lambda z: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    pts = ring(z0) + ring(z1)
    faces = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
    P.append({'shape': 'solid', 'points': pts, 'faces': faces, 'material': 'stone'})


def great_tower(state='whole'):
    """A round bastion, battered: 'whole' (Wall03), 'worn' (Wall02: merlons fallen, stones at its foot), 'broken'
    (Wall04: wider, its top gone, broken off unevenly)."""
    P = []
    broken = state == 'broken'
    r0, top = (345.0, 949.0) if broken else (300.0, 1050.0)
    body_top = 760.0 if broken else 990.0
    P.append({'shape': 'cylinder', 'r': r0, 'r2': r0 - 24, 'h': body_top + 80, 'sides': 28, 'at': [0, 0, -80], 'look': 'face',
              'solid': False, 'far': True, 'material': 'stone'})
    _solid_round(P, r0 - 5, 0.0, top)                      # (the game tower's: round, up to its top)
    rt = r0 - 24
    if not broken:
        P.append({'shape': 'cylinder', 'r': rt + 10, 'h': 18, 'sides': 28, 'at': [0, 0, body_top], 'look': 'cap', 'solid': False,
                  'far': True, 'material': 'stone'})
        rnd = np.random.RandomState(61)
        n = 12
        for i in range(n):
            if state == 'worn' and i in (2, 3, 7):
                continue
            a = 2 * math.pi * (i + 0.5) / n
            x, y = (rt - 30) * math.cos(a), (rt - 30) * math.sin(a)
            _box(P, -55, -30, 0, 55, 30, top - body_top - 18 + rnd.uniform(-6, 0), 'face', far=True)
            P[-1]['at'] = [x, y, body_top + 18]
            P[-1]['turn'] = [0, 0, math.degrees(a) + 90]
        if state == 'worn':
            _rubble_ring(P, r0, 62, count=10)
    else:
        rnd = np.random.RandomState(63)
        n = 9
        for i in range(n):
            a = 2 * math.pi * (i + rnd.uniform(-0.2, 0.2)) / n
            x, y = (rt - 60) * math.cos(a), (rt - 60) * math.sin(a)
            hgt = rnd.uniform(40, top - body_top)
            _box(P, -90, -55, 0, 90, 55, hgt, 'face', far=True)
            P[-1]['at'] = [x, y, body_top - 10]
            P[-1]['turn'] = [rnd.uniform(-4, 4), rnd.uniform(-4, 4), math.degrees(a) + 90]
        _rubble_ring(P, r0, 64, count=18)
    return {'name': 'FOLabGreatTower%s' % {'whole': '', 'worn': 'Worn', 'broken': 'Broken'}[state], 'looks': GREAT_LOOKS(), 'parts': P}


def great_gate():
    """The main gate (McCarran's MainGate frame): two square bastions, a stone lintel over the opening, heavy timber doors
    shut in it (the game's gate is closed: its collision is one block)."""
    P = []
    for sy in (-1, 1):
        y0, y1 = sorted((sy * 263.0, sy * 603.0))
        _box(P, -260.0, y0, -80.0, 270.0, y1, 743.0, 'face', far=True)
        _box(P, -272.0, y0 - 10 * (sy < 0), 743.0, 282.0, y1 + 10 * (sy > 0), 768.0, 'cap', far=True)
    _box(P, -150.0, -263.0, 560.0, 150.0, 263.0, 743.0, 'face', far=True)              # (over the opening)
    _box(P, -160.0, -270.0, 540.0, 160.0, 270.0, 562.0, 'wood', far=True)              # (the lintel beam)
    _box(P, -40.0, -263.0, -20.0, 40.0, 263.0, 540.0, 'wood', far=True)                # (the doors, shut)
    for y in (-180.0, -60.0, 60.0, 180.0):                                              # (iron-strapped battens)
        _box(P, -52.0, y - 14, 20.0, 52.0, y + 14, 520.0, 'wood')
    _solid_box(P, -261.0, -603.0, 0.0, 270.0, 603.0, 743.0)
    return {'name': 'FOLabGreatGate', 'looks': GREAT_LOOKS(), 'parts': P}


GREAT = {'great_wall': ('Great wall, mortared basalt', lambda: great_panel()),
         'great_wall_long': ('Great wall, mortared basalt, long', lambda: great_panel(True)),
         'great_tower': ('Great wall tower', lambda: great_tower('whole')),
         'great_tower_worn': ('Great wall tower, worn', lambda: great_tower('worn')),
         'great_tower_broken': ('Great wall tower, broken', lambda: great_tower('broken')),
         'great_gate': ('Great wall gate', great_gate)}
PIECES.update(GREAT)
_register()
