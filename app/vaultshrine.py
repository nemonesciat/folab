"""Vault 50's offering hall: the faith the Vault made round its reactor (the user, 25 Nov 2026: "They believe in old volcano
gods or something after having to sacrifice people for so long ... The vault's reactor could demand human sacrifice and it
became a ritual for them"). FOLab's own pieces (modelsets, set 'shrine': meshes\\folab\\shrine, textures\\folab\\shrine).

What they look like is a proposal: the Vault's own making, nothing taken from real Hawaiian worship (no kiʻi, no heiau, no
real goddess's likeness). A goddess of the reactor's fire as vault people would make one from what they have: a figure of
dark rock cast round a frame, a robe falling to a pedestal, hair of fire swept back, arms open over the altar; the altar
a block of the same rock with a basin of glowing 'lava' (the reactor's heat, as they see it). Rock with glowing cracks,
lit by its own glow picture (a texture set's third slot and the material's emissive, as modelsets.neon).

    PIECES: 'vault_altar', 'vault_goddess'           (modelsets.put(pr, piece) writes one and gives its STAT op)
"""
import math
import random

import modelsets
import texpaint as tp
from modelsets import look

SET = 'shrine'
EMBER = (255, 120, 36)
MAGMA = (255, 168, 60)


def _cracked(size, seed, rock, glow_at, hot):
    """Rock with glowing seams: colour picture and its glow picture. glow_at: how much of it is seam (0..1)."""
    a, b, fine = tp.Noise(seed, 6), tp.Noise(seed + 5, 6), tp.Noise(seed + 1, 48)
    c, g = tp.Canvas(size, size), tp.Canvas(size, size)

    def seam(x, y):
        n1 = a.at(x * 6.0 / size, y * 6.0 / size)
        n2 = b.at(x * 6.0 / size + 1.7, y * 6.0 / size + 3.1)
        d = min(abs(n1 - 0.5), abs(n2 - 0.5))
        return max(0.0, 1.0 - d / glow_at)

    def fn(x, y):
        s = seam(x, y)
        gr = fine.at(x * 48.0 / size, y * 48.0 / size)
        stone = tp._shade(rock, 0.7 + 0.5 * gr)
        return tp._mix(stone, hot, min(1.0, s * 1.4)), 0.6 + 0.2 * gr - 0.3 * s

    def gfn(x, y):
        s = seam(x, y)
        return tp._mix((0, 0, 0), hot, min(1.0, s * 1.6)), 0.5
    c.paint(fn)
    g.paint(gfn)
    c.glow = g
    return c


def magma(size=128, seed=1501):
    """The basin's 'lava': molten orange with darker crust drifting on it; nearly all of it glows."""
    n, fine = tp.Noise(seed, 5), tp.Noise(seed + 2, 32)
    c, g = tp.Canvas(size, size), tp.Canvas(size, size)
    crust = lambda x, y: max(0.0, n.at(x * 5.0 / size, y * 5.0 / size) - 0.58) * 3.0
    c.paint(lambda x, y: (tp._mix(tp._shade(MAGMA, 0.85 + 0.3 * fine.at(x * 32.0 / size, y * 32.0 / size)), (48, 30, 24), min(1.0, crust(x, y))), 0.45))
    g.paint(lambda x, y: (tp._mix(MAGMA, (40, 12, 0), min(1.0, crust(x, y))), 0.5))
    c.glow = g
    return c


def hair(size=128, seed=1502):
    """Hair of fire: streaks running along the picture, ember red to gold, glowing at the tips."""
    rnd = random.Random(seed)
    streaks = [(rnd.random(), 0.004 + rnd.random() * 0.01) for _ in range(40)]
    c, g = tp.Canvas(size, size), tp.Canvas(size, size)

    def heat(x, y):
        u, v = x / size, y / size
        k = max((max(0.0, 1 - abs(u - s) / w) for s, w in streaks), default=0.0)
        return 0.35 + 0.65 * k * (0.4 + 0.6 * v)

    c.paint(lambda x, y: (tp._mix((120, 24, 10), (255, 190, 70), heat(x, y)), 0.5))
    g.paint(lambda x, y: (tp._mix((60, 6, 0), (255, 150, 40), heat(x, y)), 0.5))
    c.glow = g
    return c


modelsets.TEXTURES.update({
    'shrine/basalt': lambda: _cracked(256, 1503, (38, 34, 34), 0.03, EMBER),
    'shrine/basalt_hot': lambda: _cracked(256, 1504, (46, 30, 28), 0.05, EMBER),
    'shrine/magma': lambda: magma(),
    'shrine/hair': lambda: hair(),
})


def lit(name, mult, **how):
    return dict(look(name, **how), glow=modelsets.glow_path(name), glow_mult=mult)


def _looks():
    return {'rock': lit('shrine/basalt', 2.5, tile=96), 'hot': lit('shrine/basalt_hot', 3.0, tile=72),
            'magma': lit('shrine/magma', 4.0, tile=64), 'hair': lit('shrine/hair', 3.0, tile=48)}


def altar():
    """A block of dark rock, a step before it, a basin of glowing lava sunk in its top; its front towards -y."""
    W, D, H = 150.0, 64.0, 78.0
    parts = [
        {'shape': 'box', 'size': [W + 30, D + 30, 10], 'at': [0, 0, 0], 'look': 'rock', 'solid': True, 'material': 'stone'},
        {'shape': 'box', 'size': [W, D, H - 10], 'at': [0, 0, 10], 'look': 'hot', 'solid': True, 'material': 'stone'},
        {'shape': 'box', 'size': [W - 24, D - 20, 3], 'at': [0, 0, H - 1], 'look': 'magma'},
        # (a lip round the basin)
        {'shape': 'box', 'size': [W + 8, 10, 8], 'at': [0, -D / 2 + 1, H - 8], 'look': 'rock'},
        {'shape': 'box', 'size': [W + 8, 10, 8], 'at': [0, D / 2 - 1, H - 8], 'look': 'rock'},
        {'shape': 'box', 'size': [10, D, 8], 'at': [-W / 2 + 1, 0, H - 8], 'look': 'rock'},
        {'shape': 'box', 'size': [10, D, 8], 'at': [W / 2 - 1, 0, H - 8], 'look': 'rock'},
    ]
    return {'name': 'FOLabVaultAltar', 'looks': _looks(), 'parts': parts}


def goddess():
    """The reactor's goddess, as the Vault made her: about twice a person's height on a pedestal, a robe of rock, arms
    open and a little raised over the altar before her, hair of fire swept back. Front towards -y."""
    parts = [{'shape': 'cylinder', 'r': 46, 'r2': 42, 'h': 36, 'sides': 10, 'at': [0, 0, 0], 'look': 'rock', 'solid': True, 'material': 'stone'}]
    z = 36.0
    # the robe: wide at the hem, close at the waist
    parts.append({'shape': 'cylinder', 'r': 38, 'r2': 17, 'h': 120, 'sides': 12, 'at': [0, 0, z], 'look': 'hot', 'solid': True, 'material': 'stone'})
    z += 120
    parts.append({'shape': 'cylinder', 'r': 17, 'r2': 20, 'h': 34, 'sides': 10, 'at': [0, 0, z], 'look': 'hot'})      # (the chest)
    parts.append({'shape': 'cylinder', 'r': 20, 'r2': 9, 'h': 12, 'sides': 10, 'at': [0, 0, z + 34], 'look': 'rock'})   # (the shoulders)
    parts.append({'shape': 'cylinder', 'r': 6, 'r2': 6, 'h': 10, 'sides': 8, 'at': [0, 0, z + 44], 'look': 'rock'})     # (the neck)
    parts.append({'shape': 'ball', 'r': 12, 'sides': 10, 'rings': 7, 'at': [0, 0, z + 52], 'look': 'rock', 'scale': [0.9, 1.0, 1.15]})
    head = (0.0, 0.0, z + 66)
    # arms: from the shoulders out and forward, a little raised, open over the altar
    for side in (-1, 1):
        sh = (side * 19.0, 0.0, z + 38)
        el = (side * 44.0, -18.0, z + 30)
        ha = (side * 60.0, -44.0, z + 46)
        parts.append(modelsets.limb(sh, el, 7, 6, 'rock', sides=8))
        parts.append(modelsets.limb(el, ha, 6, 5, 'rock', sides=8))
        parts.append({'shape': 'ball', 'r': 6, 'sides': 8, 'rings': 5, 'at': [ha[0], ha[1], ha[2] - 6], 'look': 'hot'})
    # hair of fire, swept back and up from the head
    rnd = random.Random(15)
    for k in range(9):
        a = math.radians(-70 + k * 17.5)
        root = (head[0] + 9 * math.sin(a), head[1] + 4, head[2] + 6 * math.cos(a))
        tip = (root[0] + 22 * math.sin(a) + rnd.uniform(-4, 4), root[1] + 34 + rnd.uniform(0, 12), root[2] + 26 + rnd.uniform(-6, 14))
        parts.append(modelsets.limb(root, tip, 6, 1.5, 'hair', sides=6))
    return {'name': 'FOLabVaultGoddess', 'looks': _looks(), 'parts': parts}


PIECES = {'vault_altar': ('The offering altar', altar), 'vault_goddess': ("The reactor's goddess", goddess)}


def _register():
    for key, (label, fn) in PIECES.items():
        modelsets.PIECES[key] = {'label': label, 'set': SET, 'file': key, 'describe': fn, 'edid': fn()['name']}


_register()
