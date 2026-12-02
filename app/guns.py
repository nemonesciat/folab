"""FOLab's own guns (docs/folab-guns.md): models made in FOLab, each riding on one of the game's guns for its hold and
its animations (the moving parts named and placed as that gun's), firing what another of the game's guns fires.

  qlz87     the QLZ-87, China's 35 mm automatic grenade launcher: stock, pistol grip, a drum under the receiver ahead of
            the grip, a bipod folded under the barrel, a big muzzle brake. Rides on the Light Machine Gun (its drum is the
            LMG's box, `##riotClip`, taken off and put back by ReloadI; its charging handle is `##riotMechanism`, which
            every shot of AttackLoop slides back); fires the Grenade Machinegun's 25mm grenades.
  qsz92     the QSZ-92, the Chinese army's service pistol: polymer frame, steel slide, exposed hammer, a rail under the
            dust cover. Rides on the 9mm Pistol (slide `##nmBar`, hammer `##nmHammer`, magazine `##nmClip`, trigger
            `##nmTrigger`, as ReloadL moves them); fires the 9mm Pistol's rounds, 15 to the magazine.
  type81    the Type 81 rifle: Kalashnikov-like, wooden stock, grip and handguards, a gas tube over the barrel, a tall front
            sight, a curved 30-round magazine. Rides on the Assault Carbine (magazine `##Clip`, bolt carrier and its
            handle on the right `##ChargingHandle`, trigger `##Trigger`: ReloadF and AttackLoop); fires as the Assault
            Carbine fires, automatic, with the Service Rifle's 5.56mm rounds (`OVERRIDES`).
  type79    the Type 79 submachine gun: small, gas-worked, a straight 20-round magazine ahead of the guard, a wire stock
            folded along its left side. Rides on the 10mm Submachine Gun (held in one hand; magazine `##SMGClip`, trigger
            `##SMGTrigger`: ReloadG); fires the 9mm Submachine Gun's rounds.

    build(name)                 {'nif', 'files', 'mesh', 'box', 'parts': {node: shapes}, ...}
    weapon(gd, name, made, fp)  the WEAP record; fp the key of its first-person static (first_person)
    put_in(pr, gd, name)        its files among the mod's own and its two records, one Undo: returns the weapon's key

Who carries them is the user's (Waikiki: Huang's people carry the Chinese weapons)."""
import math

import gunmake
from gunmake import Mesh, box, prism, turned, ring, rod, rounded
import texpaint as tp

TEX = 'textures\\folab\\weapons\\%s.dds'
NORMAL = 'textures\\folab\\weapons\\%s_n.dds'

# name: (shown name, the game gun it rides on, the game gun whose ammo and projectile it fires, clip, weight, value, mass)
GUNS = {
    'qlz87': ('QLZ-87', 'WeapNVLightMachineGun', 'WeapNVGrenadeMachinegun', 15, 18.0, 6000, 9.0),
    'qsz92': ('QSZ-92', 'WeapNV9mmPistol', 'WeapNV9mmPistol', 15, 1.8, 900, 2.0),
    'type81': ('Type 81', 'WeapNVAssaultCarbine', 'WeapNVAssaultCarbine', 30, 8.0, 3200, 6.0),
    'type79': ('Type 79', 'Weap10mmSubmachineGun', 'WeapNV9mmSubmachineGun', 20, 4.0, 1400, 3.0),
    # Naits' list (docs/waikiki-weapons-plan.md): the common ones
    'm14': ('M14', 'NVDLC01WeapAutomaticRifle', 'NVDLC01WeapAutomaticRifle', 20, 11.0, 3500, 7.0),
    'm2carbine': ('M2 Carbine', 'WeapNVAssaultCarbine', 'WeapNVAssaultCarbine', 30, 6.0, 2400, 5.0),
    'type55': ('Type 55 Rifle', 'WeapHuntingRifle', 'WeapHuntingRifle', 5, 9.0, 2200, 6.0),
    'm1919': ('M1919', 'WeapNVLightMachineGun', 'WeapNVLightMachineGun', 100, 22.0, 5500, 10.0),
    'ppsh': ('PPSh-41', 'NVDLC02Weap45AutoSubmachineGun', 'WeapNV9mmSubmachineGun', 71, 8.0, 1800, 5.0),
    # and the Japanese antiques, one of each
    'arisaka': ('Arisaka Type 38', 'WeapHuntingRifle', 'WeapHuntingRifle', 5, 8.5, 4000, 6.0),
    'type99s': ('Type 99 Sniper Rifle', 'WeapBooneSniperRifle', 'WeapHuntingRifle', 5, 10.0, 6000, 7.0),
    'type100': ('Type 100 Submachine Gun', 'NVDLC02Weap45AutoSubmachineGun', 'WeapNV9mmSubmachineGun', 30, 8.5, 4500, 5.0),
    'type4': ('Type 4 Rifle', 'WeapNVBattleRifleUnique', 'WeapNVBattleRifleUnique', 10, 10.0, 5500, 7.0),
    'nambu': ('Type 14 Nambu', 'WeapNV9mmPistol', 'WeapNV9mmPistol', 8, 2.0, 3000, 2.0),
    'model2': ('Experimental Model 2', 'WeapNVAssaultCarbine', 'WeapNV9mmSubmachineGun', 30, 8.0, 4500, 5.0),
    'type99l': ('Type 99 Light Machine Gun', 'NVDLC01WeapAutomaticRifle', 'WeapNVLightMachineGun', 30, 20.0, 7000, 9.0),
    # Triggerman's for the Huang (Discord, 24 Nov 2026): "more interesting Chinese firearms than their ppsh and k98 copies"
    'type56c': ('Type 56C', 'WeapNVAssaultCarbine', 'WeapNVAssaultCarbine', 30, 6.5, 2600, 5.0),
    'type64': ('Type 64 Pistol', 'WeapNV9mmPistol', 'WeapNV9mmPistol', 9, 1.4, 700, 1.5),
    'type64s': ('Type 64 Silenced Pistol', 'WeapNVSilenced22Pistol', 'WeapNVSilenced22Pistol', 9, 2.4, 1600, 2.0),
}
UNSHADED = ('qlz87', 'qsz92', 'type81', 'type79')       # (the first four, in Waikiki as they are: their files left alone)
COMMON = ('m14', 'm2carbine', 'type55', 'm1919', 'ppsh')
UNIQUE = ('arisaka', 'type99s', 'type100', 'type4', 'nambu', 'model2', 'type99l')
CHINESE = ('qsz92', 'type79', 'type81', 'type56c', 'type64', 'type64s', 'type55')     # (the Huang's)
# where a gun takes something from neither: 'ammo' the rounds of that game gun, 'damage' its own, 'boost' its fire gun's
# damage times this (a unique's, as the game's own uniques run ~15% over their kind), 'scope' keeps the ride-on gun's scope
# overlay (MOD3: looking through it hides the gun, rightly)
OVERRIDES = {
    'type81': {'ammo': 'WeapNVServiceRifle', 'damage': 17},
    'm1919': {'ammo': 'WeapHuntingRifle'},
    'type99l': {'ammo': 'WeapHuntingRifle', 'boost': 1.15},
    'arisaka': {'boost': 1.15}, 'type99s': {'boost': 1.15, 'scope': True}, 'type100': {'boost': 1.15},
    'type4': {'damage': 52}, 'nambu': {'boost': 1.15}, 'model2': {'boost': 1.15},
    'type56c': {'ammo': 'WeapNVServiceRifle', 'damage': 17},
}
# parts of ours a ride-on gun's animation moves from somewhere else, on purpose: the Type 100's magazine is on its left side and
# the Type 99's on top, as the real guns', so the reload's hand meets them there only roughly
AWAY = {('type100', '##riotClip'), ('type99l', '##SRClip')}

# Where the ride-on gun's moving parts lie, in its frame (read from its model: tests/test_guns.py checks these against the
# game's file). A part of ours that the animations move must sit where that part sits, near enough for the hands.
BASE_PARTS = {
    'WeapNVLightMachineGun': {
        '##riotClip': ((6.19, -1.04, -3.25), (12.87, 5.34, 3.17)),
        '##riotMechanism': ((11.17, 4.63, 1.56), (12.54, 6.44, 4.39)),
        '##Trigger': ((3.2, -0.04, -0.25), (4.16, 1.83, 0.19)),
        'ProjectileNode': (53.59, 7.28, 0.0),
        '##SightingNode': (-18.44, 10.68, -0.04),
    },
    'WeapNV9mmPistol': {
        '##nmBar': ((-2.88, 2.83, -0.94), (15.37, 6.6, 0.94)),
        '##nmHammer': ((-4.26, 2.93, -0.34), (-1.43, 5.95, 0.34)),
        '##nmTrigger': ((2.18, 0.14, -0.35), (4.76, 2.58, 0.35)),
        '##nmClip': ((-3.59, -6.07, -0.82), (2.29, 3.86, 0.82)),
        'ProjectileNode': (15.44, 5.16, 0.0),
        '##SightingNode': (-25.28, 6.56, 0.0),
    },
    'WeapNVAssaultCarbine': {
        '##Clip': ((5.83, -4.25, -0.5), (10.07, 3.28, 0.48)),
        '##ChargingHandle': ((5.67, 4.42, -1.15), (10.33, 5.85, 0.98)),
        '##Trigger': ((2.95, 0.82, -0.18), (4.06, 2.64, 0.18)),
        'ProjectileNode': (39.43, 4.99, 0.0),
        '##SightingNode': (-7.81, 9.56, 0.0),
    },
    'Weap10mmSubmachineGun': {
        '##SMGClip': ((6.49, -8.13, -0.75), (14.44, 2.42, 0.77)),
        '##SMGTrigger': ((2.95, 0.66, -0.15), (3.88, 2.72, 0.29)),
        'ProjectileNode': (22.05, 7.17, 0.02),
        '##SightingNode': (-14.37, 9.56, 0.02),
    },
    'NVDLC01WeapAutomaticRifle': {
        '##SRClip': ((8.47, -3.47, -0.91), (13.84, 2.89, 0.91)),
        '##SRLever': ((12.09, 6.17, 1.81), (14.12, 6.98, 3.5)),
        '##SRTrigger': ((2.59, 0.49, -0.31), (3.72, 2.68, 0.31)),
        'ProjectileNode': (70.5716, 6.4086, -0.0007),
        '##SightingNode': (-13.9422, 9.6775, -0.0),
    },
    'WeapHuntingRifle': {
        '##HRBolt': ((3.31, 3.12, -0.89), (15.42, 8.15, 2.8)),
        '##HRTrigger': ((3.19, 0.42, -0.22), (3.96, 2.06, 0.22)),
        '##HRClip': ((10.3, 2.54, -0.7), (16.74, 6.47, 0.63)),
        'ProjectileNode': (61.3061, 6.9991, 0.0),
        '##SightingNode': (-11.2455, 8.5603, -0.0254),
    },
    'WeapBooneSniperRifle': {           # (no ##SightingNode: you look through the scope)
        '##HRClip': ((10.31, 2.36, -0.7), (16.74, 6.04, 0.63)),
        '##HRBolt': ((3.31, 3.12, -0.89), (15.42, 8.15, 2.8)),
        '##HRTrigger': ((3.19, 0.42, -0.22), (3.96, 2.06, 0.22)),
        'ProjectileNode': (61.3061, 6.9991, 0.0),
    },
    'NVDLC02Weap45AutoSubmachineGun': {
        '##riotClip': ((5.94, -10.23, -0.48), (9.4, 5.06, 1.44)),
        '##riotMechanism': ((-3.33, 4.9, -0.48), (10.76, 6.82, 3.05)),
        '##Trigger': ((2.4, 0.39, 0.16), (4.1, 2.53, 0.81)),
        'ProjectileNode': (34.996, 5.6612, 0.5),
        '##SightingNode': (-24.9804, 8.7915, 0.5),
    },
    'WeapNVSilenced22Pistol': {
        '##nmBar': ((-3.76, 3.62, -0.98), (4.88, 4.68, 0.88)),
        '##nmClip': ((-2.86, -6.1, -0.86), (2.07, 3.83, 0.76)),
        '##nmTrigger': ((2.57, 0.36, -0.35), (5.26, 2.56, 0.25)),
        'ProjectileNode': (16.6111, 4.1426, -0.0463),
        '##SightingNode': (-25.578, 5.5046, -0.0463),
    },
    'WeapNVBattleRifleUnique': {
        '##CClip': ((9.54, 2.55, -0.65), (13.83, 5.84, 0.65)),
        '##Cover': ((9.15, 5.91, -0.63), (15.62, 6.51, 0.64)),
        '##PullRod': ((12.76, 5.41, 0.87), (24.91, 7.28, 3.24)),
        '##Trigger': ((4.63, 0.78, -0.28), (5.63, 2.48, 0.28)),
        'ProjectileNode': (58.3112, 6.555, -0.0),
        '##SightingNode': (-5.0002, 8.1402, 0.0274),
    },
}
# Nodes the ride-on gun stands off its origin or turned: {node: (place, turn)}. The animations' keys are the node's whole
# place (ReloadF's first key for ##Clip is x 10, as the model stands it), so ours stand exactly there and turn there.
_I = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
BASE_NODES = {
    'WeapNVLightMachineGun': {'##riotMechanism': ((0.0, 0.0, -0.5374), _I)},
    'WeapNV9mmPistol': {'##nmHammer': ((-2.1291, 3.5473, 0.0), _I)},
    'WeapNVAssaultCarbine': {'##Clip': ((10.0, 0.0, 0.0), _I), '##Trigger': ((3.255, 2.739, 0.0), _I)},
    'Weap10mmSubmachineGun': {'##SMGClip': ((10.4937, -2.3306, 0.0093), _I),
                              '##SMGTrigger': ((3.5169, 3.3638, -0.2796), ((0.9848, -0.1736, 0.0), (0.1736, 0.9848, 0.0), (0.0, 0.0, 1.0)))},
    'NVDLC01WeapAutomaticRifle': {'##SRClip': ((10.867, 1.519, -0.0162), _I), '##SRLever': ((13.4498, 7.2236, 1.6508), _I),
                                  '##SRTrigger': ((1.6311, 3.0042, 0.0056), _I)},
    'WeapHuntingRifle': {'##HRBolt': ((9.4536, 7.2219, -0.0221), _I), '##HRTrigger': ((3.2914, 2.2718, 0.0), _I), '##HRClip': ((13.5, 4.5, 0.0), _I)},
    'WeapBooneSniperRifle': {'##HRBolt': ((9.4536, 7.2219, -0.0221), _I), '##HRTrigger': ((3.2914, 2.2718, 0.0), _I), '##HRClip': ((13.5, 4.5, 0.0), _I)},
    'WeapNVBattleRifleUnique': {'##CClip': ((10.2217, 4.191, 0.0), _I), '##Cover': ((9.1467, 6.214, 0.0), _I), '##PullRod': ((0.0007, 0.0, 0.0), _I),
                                '##Trigger': ((0.0007, 0.0, 0.0), _I)},
}
# where the cases fly from, as the ride-on gun has it
BASE_CASE = {
    'WeapNV9mmPistol': ((1.3801, 5.454, 0.3861), ((-0.1496, 0.9109, -0.3845), (-0.932, 0.0, 0.3625), (0.3302, 0.4126, 0.8489))),
    'WeapNVAssaultCarbine': ((7.7722, 5.1636, 0.6898), ((0.0, 0.9848, 0.1736), (-0.7996, -0.1043, 0.5915), (0.6006, -0.1388, 0.7874))),
    'Weap10mmSubmachineGun': ((1.4459, 7.5087, 1.5429), ((0.0, 1.0, 0.0), (-0.9962, 0.0, 0.0872), (0.0872, 0.0, 0.9962))),
    'NVDLC01WeapAutomaticRifle': ((12.0469, 5.2054, 1.6972), ((-0.0213, 0.9998, -0.0038), (-0.9416, -0.0187, 0.3363), (0.3361, 0.0107, 0.9418))),
    'WeapHuntingRifle': ((10.9734, 7.1625, 0.0013), ((0.0117, 0.9991, 0.0398), (-0.9962, 0.0151, -0.0858), (-0.0864, -0.0387, 0.9955))),
    'WeapBooneSniperRifle': ((10.9734, 7.1625, 0.0013), ((0.0117, 0.9991, 0.0398), (-0.9962, 0.0151, -0.0858), (-0.0864, -0.0387, 0.9955))),
    'NVDLC02Weap45AutoSubmachineGun': ((8.5297, 6.4141, 0.8089), ((-0.1496, 0.9109, -0.3845), (-0.932, -0.0, 0.3625), (0.3302, 0.4126, 0.8489))),
    'WeapNVSilenced22Pistol': ((2.5901, 4.6506, 0.3861), ((-0.1496, 0.9109, -0.3845), (-0.766, 0.1391, 0.6276), (0.6252, 0.3884, 0.677))),
    'WeapNVBattleRifleUnique': ((12.9422, 6.5709, 0.0012), ((0.0, 0.866, -0.5), (-0.2588, 0.483, 0.8365), (0.9659, 0.1294, 0.2241))),
}
# the stretch of the sight line between the rear sight and the front post, which nothing may cross
SIGHTS = {'qlz87': (-0.6, 42.7), 'qsz92': (-1.6, 13.9), 'type81': (12.5, 34.5), 'type79': (-4.0, 19.7),
          'm14': (1.0, 67.4), 'm2carbine': (2.6, 35.6), 'type55': (24.0, 59.0), 'm1919': (0.6, 47.6), 'ppsh': (5.6, 33.0),
          'arisaka': (22.0, 58.8), 'type100': (2.2, 31.6), 'type4': (1.8, 56.4), 'nambu': (-2.6, 13.6), 'model2': (3.6, 36.0),
          'type99l': (2.6, 60.8), 'type56c': (12.5, 27.0), 'type64': (-1.6, 9.0), 'type64s': (-3.0, 15.3)}


# ---------- textures ----------
# 512 a picture over `Mesh.per` (12 units): ~42 pixels a unit, as sharp as the game's own guns (the first pictures were 128,
# plain noise: "could use enhanced texturing", 21 Nov 2026). Every pattern repeats exactly across the picture's edges: a
# Noise is sampled at its own period, a line pattern at whole cycles.
SIZE = 512


def _lines(u, v, n, wob, k):
    """Fine lines along u (n of them across v), their phase wandering by the noise `wob` (sampled at its own period k)."""
    return math.sin((v * n + 0.8 * wob.at(u * k, v * k)) * math.pi * 2)


def steel(size=SIZE, seed=301, tint=(54, 57, 54), worn=(132, 134, 130)):
    """Machined steel, phosphated dark: tool marks along the part, a mottle in the finish, pits, fine scratches and the
    finish rubbed through to bright metal where hands and holsters wear it."""
    c = tp.Canvas(size, size)
    big, mid, fine, scr, wob, rub = (tp.Noise(seed, 8), tp.Noise(seed + 1, 32), tp.Noise(seed + 2, 128), tp.Noise(seed + 3, 64),
                                     tp.Noise(seed + 4, 16), tp.Noise(seed + 5, 4))

    def fn(x, y):
        u, v = x / float(size), y / float(size)
        b, m, f = big.at(u * 8, v * 8), mid.at(u * 32, v * 32), fine.at(u * 128, v * 128)
        ln = _lines(u, v, 180, wob, 16)
        col = tp._shade(tint, 0.8 + 0.22 * b + 0.08 * m + 0.05 * f + 0.04 * ln)
        r = 0.6 * rub.at(u * 4, v * 4) + 0.4 * m                            # (ragged, not round)
        if r > 0.62:                                                        # worn through
            col = tp._mix(col, worn, min(1.0, (r - 0.62) * 5) * (0.35 + 0.2 * ln))
        s = scr.at(u * 64, v * 64)
        if 0.495 < s < 0.505 and b > 0.45:                                  # hair-fine scratches
            col = tp._mix(col, worn, 0.6)
        h = 0.5 + 0.015 * ln + 0.01 * f
        if f > 0.93:                                                        # pits
            col, h = tp._shade(col, 0.7), h - 0.05
        return col, h
    c.paint(fn)
    return c


def blued(size=SIZE, seed=322):
    """Blued steel: blue-black, a little sheen of colour, worn grey at the edges of use."""
    return steel(size, seed, tint=(40, 43, 50), worn=(118, 122, 128))


def olive(size=SIZE, seed=302):
    """Olive drab paint over steel: an orange-peel finish, chips to the dark metal with a paler rim, dust settled in."""
    c = tp.Canvas(size, size)
    big, fine, peel, chip, dust = tp.Noise(seed, 6), tp.Noise(seed + 1, 64), tp.Noise(seed + 3, 128), tp.Noise(seed + 2, 24), tp.Noise(seed + 4, 12)

    def fn(x, y):
        u, v = x / float(size), y / float(size)
        b, f, pl = big.at(u * 6, v * 6), fine.at(u * 64, v * 64), peel.at(u * 128, v * 128)
        k = chip.at(u * 24, v * 24)
        if k > 0.8:
            return tp._shade((60, 60, 56), 0.85 + 0.15 * f), 0.42
        col = tp._shade((86, 92, 60), 0.86 + 0.18 * b + 0.06 * f + 0.05 * pl)
        if k > 0.76:                                                        # the paint's lifted rim round a chip
            col = tp._mix(col, (118, 122, 92), (k - 0.76) * 20)
        col = tp._mix(col, (150, 136, 104), max(0.0, dust.at(u * 12, v * 12) - 0.66) * 1.2)
        return col, 0.5 + 0.02 * pl + 0.01 * f
    c.paint(fn)
    return c


def black(size=SIZE, seed=303):
    """Black polymer: a moulded stipple that catches the light, the high spots polished a little by hands."""
    c = tp.Canvas(size, size)
    dot, fine, big = tp.Noise(seed, 128), tp.Noise(seed + 2, 64), tp.Noise(seed + 1, 8)

    def fn(x, y):
        u, v = x / float(size), y / float(size)
        d, f, b = dot.at(u * 128, v * 128), fine.at(u * 64, v * 64), big.at(u * 8, v * 8)
        col = tp._shade((34, 34, 33), 0.8 + 0.3 * d + 0.08 * f + 0.1 * b)
        if d > 0.72:
            col = tp._mix(col, (70, 70, 68), (d - 0.72) * 1.5)
        return col, 0.42 + 0.16 * d
    c.paint(fn)
    return c


def wood(size=SIZE, seed=311, tint=(112, 58, 30), pale=(150, 96, 58)):
    """Oiled, aged gunstock wood (24 Nov 2026, after a look beside the game's Hunting Rifle: the first wood was too bright,
    too orange, its stripes stiff and repeating). Growth rings along the picture's width that wander and bunch (a warp
    of two sizes, the rings' spacing itself varying), each ring pale earlywood into a dark latewood line; pores drawn
    out along the grain; the colour drifting over the board; decades of oil and hands darkening it unevenly, rubbed
    paler where it's held. `tint` is the wood's middle colour, `pale` its worn colour; the whole is kept muted."""
    c = tp.Canvas(size, size)
    big, warp, fine, pore, drift, grime = (tp.Noise(seed, 3), tp.Noise(seed + 1, 6), tp.Noise(seed + 2, 64), tp.Noise(seed + 3, 16),
                                           tp.Noise(seed + 4, 4), tp.Noise(seed + 5, 8))
    lum = sum(tint) / 3.0
    base = tuple(int(lum + (t - lum) * 0.72) for t in tint)             # (muted: less saturated than the first wood)
    dark = tuple(int(v * 0.52) for v in base)

    def fn(x, y):
        u, v = x / float(size), y / float(size)
        wv = 2.2 * big.at(u * 3, v * 3) + 0.7 * warp.at(u * 6, v * 6)
        ph = v * 17 + wv
        ring = ph - math.floor(ph)
        late = max(0.0, (ring - 0.62) / 0.38) ** 1.6                     # (earlywood to a dark latewood line)
        col = tp._mix(base, dark, 0.55 * late)
        col = tp._shade(col, 0.86 + 0.16 * drift.at(u * 4, v * 4) + 0.05 * fine.at(u * 64, v * 64))
        p = pore.at(u * 16, v * 256)                                    # (pores: long and thin along the grain)
        h = 0.5 - 0.04 * late
        if p > 0.78:
            col, h = tp._shade(col, 0.8 - 0.4 * (p - 0.78)), h - 0.03
        g = grime.at(u * 8, v * 8)
        col = tp._shade(col, 0.82 + 0.18 * (1 - max(0.0, g - 0.5) * 1.4))  # (oil and grime, uneven)
        col = tp._mix(col, pale, max(0.0, g - 0.8) * 1.2)                # (and rubbed pale where it's held)
        return col, h
    c.paint(fn)
    return c


def _old_wood(size=SIZE, seed=311, tint=(112, 58, 30), pale=(150, 96, 58)):
    """The first wood (kept for comparison)."""
    c = tp.Canvas(size, size)
    grain, wav, fine, pore = tp.Noise(seed, 4), tp.Noise(seed + 1, 8), tp.Noise(seed + 2, 64), tp.Noise(seed + 3, 128)

    def fn(x, y):
        u, v = x / float(size), y / float(size)
        w = wav.at(u * 8, v * 8)
        g = math.sin((v * 22 + 1.6 * grain.at(u * 4, v * 4) + 0.3 * w) * math.pi * 2)
        f = fine.at(u * 64, v * 64)
        col = tp._shade(tint, 0.8 + 0.14 * g + 0.06 * f + 0.04 * _lines(u, v, 140, wav, 8))
        col = tp._mix(col, pale, max(0.0, w - 0.72) * 0.9)
        p = pore.at(u * 128, v * 128)
        h = 0.5 + 0.03 * g
        if p > 0.82 and g < 0.2:                                            # open pores in the darker grain
            col, h = tp._shade(col, 0.72), h - 0.04
        return col, h
    c.paint(fn)
    return c


TEXTURES = {'qlz_steel': steel, 'qlz_olive': olive, 'qlz_black': black,
            'cn_steel': lambda: steel(seed=321), 'cn_blued': blued, 'cn_black': lambda: black(seed=323),
            'cn_wood': wood,
            # the older guns: American parkerized steel and walnut, Japanese blued steel and pale oak, a lacquered brown
            'us_park': lambda: steel(seed=341, tint=(66, 70, 62), worn=(124, 128, 118)), 'us_walnut': lambda: wood(seed=342, tint=(84, 50, 30), pale=(124, 84, 54)),
            'jp_blued': lambda: steel(seed=351, tint=(38, 40, 46), worn=(112, 116, 122)), 'jp_wood': lambda: wood(seed=352, tint=(120, 76, 42), pale=(156, 112, 72)),
            'jp_leather': lambda: wood(seed=353, tint=(74, 48, 30), pale=(104, 72, 46)),
            'ru_wood': lambda: wood(seed=361, tint=(106, 60, 34), pale=(146, 100, 62))}
GLOSS = {'qlz_steel': 40.0, 'qlz_olive': 18.0, 'qlz_black': 10.0, 'cn_steel': 40.0, 'cn_blued': 50.0, 'cn_black': 10.0, 'cn_wood': 22.0,
         'us_park': 22.0, 'us_walnut': 24.0, 'jp_blued': 50.0, 'jp_wood': 20.0, 'jp_leather': 14.0, 'ru_wood': 26.0}
SHINE = {'qlz_steel': 60, 'qlz_olive': 25, 'qlz_black': 12, 'cn_steel': 60, 'cn_blued': 70, 'cn_black': 12, 'cn_wood': 30,
         'us_park': 30, 'us_walnut': 32, 'jp_blued': 70, 'jp_wood': 26, 'jp_leather': 16, 'ru_wood': 34}
_drawn = {}


def texture_files(key):
    if key not in _drawn:
        _drawn[key] = TEXTURES[key]().files(game=True, shine=SHINE[key])
    return _drawn[key]


WOOD_PER = 24.0            # (a wood picture spans this many units: the grain runs on, not repeating every hand's width)


def _m(key):
    return Mesh(TEX % key, NORMAL % key, gloss=GLOSS[key], per=WOOD_PER if 'wood' in key or 'walnut' in key else 12.0)


# ---------- the QLZ-87 ----------

BORE = 7.0              # (the barrel's axis: y; the LMG's muzzle is at 7.28)
SIGHT = 10.68           # (the sight line: the LMG's ##SightingNode)
MUZZLE = 51.6


def qlz87():
    """(parts, marks) in the Light Machine Gun's frame: x forward, y up, z right, the grip at the origin."""
    st, ol, bk = _m('qlz_steel'), _m('qlz_olive'), _m('qlz_black')
    # the receiver: a long box, its top edges cut off
    prism(ol, [(-6.0, 4.2), (14.0, 4.2), (14.0, 9.0), (13.0, 9.6), (-5.0, 9.6), (-6.0, 8.8)], -2.3, 2.3)
    box(st, (-4.0, 9.6, -0.9), (12.0, 10.0, 0.9))                       # the top rail
    box(bk, (5.0, 6.2, 2.3), (9.0, 8.2, 2.42))                          # the ejection port (right side)
    box(st, (1.0, 6.4, -2.42), (3.2, 7.6, -2.3))                        # the selector (left side)
    # the stock: a skeleton of a butt, its comb below the sight line, a rubber pad
    prism(ol, [(-6.0, 4.2), (-6.0, 8.8), (-20.0, 8.0), (-21.0, 7.4), (-21.0, 0.8), (-20.0, 0.2), (-15.0, 1.2), (-8.0, 3.6)], -1.6, 1.6)
    box(bk, (-17.0, 8.0, -1.4), (-9.0, 8.7, 1.4))                       # cheek rest
    box(bk, (-22.2, 0.3, -1.9), (-21.0, 7.9, 1.9))                      # butt pad
    # the pistol grip and the trigger guard
    prism(bk, [(-0.8, 4.2), (2.4, 4.2), (1.6, 0.0), (0.6, -5.2), (-0.4, -5.9), (-2.6, -5.6), (-2.0, -1.0), (-1.2, 2.4)], -1.25, 1.25)
    box(st, (1.4, -0.9, -0.45), (6.2, -0.3, 0.45))
    box(st, (5.6, -0.9, -0.45), (6.2, 4.2, 0.45))
    # the barrel, its handguard (an octagon, banded), the collar the bipod hangs from, the muzzle brake
    turned(st, 'x', (0, BORE, 0), [(14.0, 1.8), (46.5, 1.8)], sides=16)
    turned(ol, 'x', (0, BORE, 0), [(14.0, 2.9), (31.0, 2.9)], sides=8, flat=True)
    for x in (17.0, 22.0, 27.0):
        turned(st, 'x', (0, BORE, 0), [(x, 3.05), (x + 0.8, 3.05)], sides=8, flat=True)
    turned(st, 'x', (0, BORE, 0), [(33.0, 2.3), (35.6, 2.3)], sides=12)
    turned(st, 'x', (0, BORE, 0), [(46.3, 2.0), (46.8, 2.5), (49.0, 2.5), (49.2, 2.2), (49.6, 2.2), (49.8, 2.5), (51.6, 2.5)], sides=12)
    ring(st, 'x', (0, BORE, 0), 51.5, 51.65, 1.0, 2.45, sides=12)       # (the brake's mouth: the bore shows dark)
    box(bk, (46.9, BORE - 0.6, -2.6), (48.8, BORE + 0.6, 2.6))          # its side ports
    # the bipod, folded forward under the barrel
    box(st, (33.4, 3.9, -1.3), (35.2, 4.8, 1.3))
    for side in (-1.0, 1.0):
        rod(st, (34.3, 4.3, side * 1.0), (47.6, 4.5, side * 1.5), 0.42, sides=6)
        box(st, (47.2, 3.9, side * 1.5 - 0.6), (48.6, 5.1, side * 1.5 + 0.6))
    # the sights: a ring at the back, a post between ears at the front, on the sight line
    box(st, (-1.3, 9.6, -0.35), (-0.7, 10.0, 0.35))
    ring(st, 'x', (0, SIGHT, 0), -1.3, -0.7, 0.42, 0.95)
    turned(st, 'x', (0, BORE, 0), [(42.4, 2.0), (43.6, 2.0)], sides=12)
    box(st, (42.85, BORE + 1.8, -0.17), (43.2, SIGHT - 0.05, 0.17))
    for side in (-1.0, 1.0):
        box(st, (42.8, BORE + 1.8, side * 0.9 - 0.18), (43.3, SIGHT + 0.5, side * 0.9 + 0.18))
    body = [st.shape(), ol.shape(), bk.shape()]

    # the drum (the LMG's box): a round drum, its face to the sides, hubs, a winding key; the neck goes up into the receiver
    dr, dk = _m('qlz_olive'), _m('qlz_steel')
    turned(dr, 'z', (11.4, 0.4, 0), [(-3.3, 4.6), (-3.0, 5.0), (3.0, 5.0), (3.3, 4.6)], sides=20)
    for z in (-1.4, 1.4):
        turned(dk, 'z', (11.4, 0.4, 0), [(z - 0.3, 5.12), (z + 0.3, 5.12)], sides=20)
    turned(dk, 'z', (11.4, 0.4, 0), [(-3.9, 1.4), (3.9, 1.4)], sides=12)
    box(dk, (10.9, -0.6, -4.4), (11.9, 1.4, -3.9))                      # winding key (left)
    box(dr, (8.6, 4.2, -2.0), (14.0, 5.0, 2.0))                         # neck
    drum = [dr.shape(), dk.shape()]

    # the charging handle (right side), which each shot slides back
    ch = _m('qlz_steel')
    box(ch, (10.6, 6.6, 2.3), (12.2, 7.6, 3.2))
    box(ch, (11.0, 6.7, 3.2), (12.0, 7.5, 4.1))
    handle = [ch.shape()]

    # the trigger
    tr = _m('qlz_steel')
    prism(tr, [(3.3, 4.2), (3.9, 4.2), (4.3, 2.5), (4.1, 0.4), (3.6, 0.1), (3.7, 1.4), (3.5, 3.0)], -0.22, 0.22)
    trigger = [tr.shape()]

    parts = [('##riotClip', drum), ('##riotMechanism', handle), ('##Trigger', trigger), (None, body)]
    marks = [('ProjectileNode', (MUZZLE, BORE, 0.0), gunmake.FORWARD),
             ('ShellCasingNode', (7.0, 7.2, 2.5), gunmake.CASE_OUT),
             ('##SightingNode', (-18.44, SIGHT, 0.0), gunmake.FORWARD)]
    return parts, marks


# ---------- the QSZ-92 ----------

def _swivels(m, spots):
    """Sling swivels: a loop under the stock at each (x, y) (the loop's middle), its plane along the gun."""
    for x, y in spots:
        ring(m, 'z', (x, y, 0.0), -0.12, 0.12, 0.3, 0.48, sides=10)
        box(m, (x - 0.15, y + 0.4, -0.12), (x + 0.15, y + 0.75, 0.12))


def _screws(m, dk, spots, z):
    """Slotted screw heads on a side at z (the face's outward side by its sign), at each (x, y)."""
    sg = 1.0 if z > 0 else -1.0
    for x, y in spots:
        rings = [(z, 0.26), (z + sg * 0.07, 0.24)]                       # (the head, its face a little smaller)
        turned(m, 'z', (x, y, 0.0), rings if sg > 0 else rings[::-1], sides=10)
        box(dk, (x - 0.2, y - 0.03, min(z, z + sg * 0.075)), (x + 0.2, y + 0.03, max(z, z + sg * 0.075)))


def _pair(m, lo, hi, gap):
    """Two blades of a rear sight, either side of a notch `gap` wide each way of the middle: lo, hi for the right one."""
    box(m, lo, hi)
    box(m, (lo[0], lo[1], -hi[2]), (hi[0], hi[1], -lo[2]))


def qsz92():
    """(parts, marks) in the 9mm Pistol's frame. Slide, hammer, magazine and trigger lie where its parts lie; the slide's
    top stays under the sight line (6.56), only the sights reach it."""
    fr, dk = _m('cn_black'), _m('cn_steel')
    eye, bore = 6.5606, 5.1554
    # the frame: dust cover over the guard, a grip raked back, a beavertail under the hammer
    prism(fr, [(-3.9, 2.85), (13.0, 2.85), (13.0, 1.7), (6.6, 1.7), (6.2, 2.3), (1.9, 2.3), (1.5, 1.0), (-1.0, -5.4),
               (-4.0, -5.4), (-3.7, -2.0), (-3.3, 1.6), (-4.1, 2.3)], -0.85, 0.85)
    prism(fr, [(1.3, 1.6), (-0.9, -5.0), (-3.6, -5.0), (-3.2, 1.6)], -1.05, 1.05)        # grip panels
    box(fr, (1.0, -0.1, -0.45), (6.2, 0.5, 0.45))                                        # the guard: under the finger
    prism(fr, [(6.2, -0.1), (6.6, -0.1), (6.8, 0.3), (6.8, 0.5), (6.2, 0.5)], -0.45, 0.45)
    box(fr, (6.2, 0.5, -0.45), (6.8, 1.9, 0.45))                                         # and in front, square
    box(fr, (8.0, 1.2, -0.75), (12.8, 1.7, 0.75))                                        # the rail
    for x in (8.4, 9.8, 11.2):
        box(fr, (x, 1.05, -0.8), (x + 0.6, 1.2, 0.8))
    box(dk, (-0.5, 2.4, -0.97), (4.6, 2.85, -0.85))                                      # slide lock (left)
    box(dk, (-4.0, -5.3, -0.3), (-3.6, -4.9, 0.3))                                       # lanyard loop
    # the barrel, seen at the slide's mouth and when the slide is back
    turned(dk, 'x', (0, bore, 0), [(13.0, 0.62), (15.25, 0.62)], sides=16)
    turned(fr, 'x', (0, bore, 0), [(15.3, 0.45), (15.34, 0.45)], sides=12)               # the bore, dark
    body = [fr.shape(), dk.shape()]

    # the slide: square, a narrower top, serrations front and back, the port on the right, the sights
    sl, sd = _m('cn_blued'), _m('cn_black')
    box(sl, (-2.9, 2.85, -0.9), (15.3, 5.8, 0.9))
    box(sl, (-2.6, 5.8, -0.6), (15.0, 6.1, 0.6))
    for x0 in [-2.5 + 0.4 * k for k in range(6)] + [10.6 + 0.4 * k for k in range(5)]:
        for side in (-1.0, 1.0):
            box(sd, (x0, 3.4, side * 0.9 - 0.04), (x0 + 0.16, 5.6, side * 0.9 + 0.04))
    box(sd, (2.6, 4.5, 0.86), (6.2, 5.75, 0.94))                                         # ejection port
    box(sl, (-2.0, 4.6, -1.05), (-1.0, 5.1, 1.05))                                       # decocker
    box(sl, (13.95, 6.1, -0.15), (14.35, eye - 0.03, 0.15))                              # front post
    _pair(sl, (-2.4, 6.1, 0.33), (-1.7, eye + 0.3, 0.75), 0.33)                          # rear notch
    slide = [sl.shape(), sd.shape()]

    hm = _m('cn_steel')                                                                  # the hammer, a round spur
    prism(hm, [(-1.6, 3.0), (-1.5, 4.4), (-2.2, 5.6), (-3.4, 5.9), (-4.1, 5.5), (-3.3, 4.9), (-2.6, 4.0), (-2.4, 3.0)], -0.3, 0.3)
    mg, mb = _m('cn_steel'), _m('cn_black')                                              # the magazine, in the grip
    prism(mg, [(1.2, 2.5), (-1.25, -5.4), (-3.45, -5.4), (-1.0, 2.5)], -0.7, 0.7)
    box(mb, (-4.1, -6.0, -0.95), (-0.9, -5.4, 0.95))
    tr = _m('cn_steel')
    prism(tr, [(3.3, 2.3), (3.9, 2.3), (4.3, 1.4), (4.0, 0.7), (3.4, 0.6), (3.6, 1.2), (3.5, 1.9)], -0.25, 0.25)
    parts = [('##nmBar', slide), ('##nmHammer', [hm.shape()]), ('##nmClip', [mg.shape(), mb.shape()]),
             ('##nmTrigger', [tr.shape()]), (None, body)]
    t, R = BASE_CASE['WeapNV9mmPistol']
    marks = [('ProjectileNode', (15.4404, bore, 0.0), gunmake.FORWARD), ('ShellCasingNode', t, R),
             ('##SightingNode', (-25.2817, eye, 0.0), gunmake.FORWARD)]
    return parts, marks


# ---------- the Type 81 ----------

def type81():
    """(parts, marks) in the Assault Carbine's frame. Its sight line (9.56) is high, as the carbine's carrying handle has
    it: the rear sight stands on a block and the front post on a tall base, as a Kalashnikov's does."""
    st, wd, dk = _m('cn_steel'), _m('cn_wood'), _m('cn_black')
    eye, bore = 9.5598, 4.9928
    # the receiver, its cover, the magazine well
    prism(st, [(-4.2, 2.9), (14.6, 2.9), (14.6, 7.0), (13.8, 7.6), (-3.0, 7.6), (-4.2, 6.6)], -1.45, 1.45)
    box(st, (-3.4, 7.6, -1.2), (11.4, 8.0, 1.2))
    box(st, (6.0, 2.4, -1.2), (10.4, 2.9, 1.2))
    box(st, (1.0, 5.8, 1.45), (6.4, 6.3, 1.58))                                          # selector (right)
    box(dk, (6.6, 4.9, 1.45), (10.4, 5.9, 1.52))                                         # ejection port
    # grip, guard, stock and butt plate
    rounded(wd, [(0.3, 2.9), (2.3, 2.9), (1.0, -1.0), (-0.3, -4.2), (-2.5, -4.0), (-1.9, -0.5), (-1.5, 2.0)], -0.95, 0.95)
    box(st, (1.6, 0.0, -0.4), (6.2, 0.45, 0.4))
    box(st, (5.8, 0.45, -0.4), (6.25, 2.9, 0.4))
    rounded(wd, [(-4.2, 6.6), (-4.2, 3.2), (-7.0, 2.4), (-18.0, 0.0), (-18.0, 6.2), (-9.0, 6.6)], -1.1, 1.1)
    box(st, (-18.5, -0.2, -1.2), (-18.0, 6.4, 1.2))
    # handguards, gas tube and block, barrel, cleaning rod, front sight, muzzle
    rounded(wd, [(14.6, 2.6), (25.0, 3.0), (25.0, 5.4), (14.6, 5.6)], -1.35, 1.35)
    turned(st, 'x', (0, 6.5, 0), [(14.0, 0.7), (27.5, 0.7)], sides=12)
    turned(wd, 'x', (0, 6.5, 0), [(14.6, 1.05), (23.0, 1.05)], sides=8, flat=True)
    box(st, (27.0, 4.0, -0.8), (28.6, 7.3, 0.8))
    turned(st, 'x', (0, bore, 0), [(14.6, 0.72), (37.6, 0.72)], sides=12)
    rod(st, (25.0, 3.7, 0.0), (33.6, 3.85, 0.0), 0.18, sides=6)
    prism(st, [(33.6, 3.4), (35.8, 3.4), (35.8, 5.8), (35.2, 8.6), (34.2, 8.6), (33.6, 5.8)], -0.7, 0.7)
    box(st, (34.55, 8.6, -0.14), (34.85, eye - 0.06, 0.14))
    _pair(st, (34.2, 8.6, 0.62), (35.2, 9.9, 0.9), 0.62)                                 # the post's ears
    turned(st, 'x', (0, bore, 0), [(37.4, 0.95), (39.38, 0.95)], sides=12)
    turned(dk, 'x', (0, bore, 0), [(39.38, 0.45), (39.42, 0.45)], sides=12)
    # the rear sight: a block on the receiver's front, a notch between two blades
    box(st, (11.4, 7.6, -0.9), (13.6, 8.6, 0.9))
    box(st, (11.6, 8.6, -0.9), (12.0, 8.9, 0.9))
    _pair(st, (12.0, 8.6, 0.33), (12.4, eye + 0.3, 0.8), 0.33)
    body = [st.shape(), wd.shape(), dk.shape()]

    mg, mr = _m('cn_steel'), _m('cn_black')                                              # the curved magazine
    prism(mg, [(6.3, 2.9), (9.9, 2.9), (10.3, 0.0), (11.1, -2.3), (12.0, -4.3), (8.5, -4.6), (7.3, -2.4), (6.5, 0.0)], -0.85, 0.85)
    for x, y in ((7.0, -1.2), (8.0, -3.4)):
        box(mr, (x, y, -0.9), (x + 2.8, y + 0.4, 0.9))
    ch = _m('cn_steel')                                                                  # bolt carrier and handle (right)
    box(ch, (6.6, 6.0, 1.45), (10.4, 6.8, 1.6))
    rod(ch, (10.0, 6.4, 1.6), (10.0, 6.4, 2.6), 0.32, sides=8)
    tr = _m('cn_steel')
    prism(tr, [(3.2, 2.9), (3.8, 2.9), (4.2, 2.0), (3.9, 1.0), (3.3, 0.9), (3.5, 1.6), (3.4, 2.4)], -0.18, 0.18)
    parts = [('##Clip', [mg.shape(), mr.shape()]), ('##ChargingHandle', [ch.shape()]), ('##Trigger', [tr.shape()]), (None, body)]
    t, R = BASE_CASE['WeapNVAssaultCarbine']
    marks = [('ProjectileNode', (39.433, bore, 0.0), gunmake.FORWARD), ('ShellCasingNode', t, R),
             ('##SightingNode', (-7.8104, eye, 0.0), gunmake.FORWARD)]
    return parts, marks


# ---------- the Type 79 ----------

def type79():
    """(parts, marks) in the 10mm Submachine Gun's frame (held in one hand). The real gun's stock folds over its top;
    here it lies along the left side, out of the sight line."""
    st, bk, dk = _m('cn_steel'), _m('cn_black'), _m('cn_blued')
    eye, bore = 9.5648, 7.1721
    prism(st, [(-6.4, 5.0), (14.4, 5.0), (14.4, 8.2), (13.8, 8.7), (-5.8, 8.7), (-6.4, 8.1)], -1.25, 1.25)
    box(st, (-3.4, 8.7, -0.9), (13.5, 8.95, 0.9))
    box(dk, (-1.0, 2.9, -1.0), (8.6, 5.0, 1.0))                                          # trigger housing
    box(dk, (8.6, 3.0, -1.0), (12.2, 5.0, 1.0))                                          # magazine well
    prism(bk, [(-0.4, 2.9), (1.8, 2.9), (0.8, -0.5), (-0.4, -4.6), (-2.6, -4.4), (-2.0, 0.0), (-1.7, 2.4)], -0.95, 0.95)
    box(st, (1.2, 0.0, -0.4), (6.2, 0.4, 0.4))
    box(st, (5.8, 0.4, -0.4), (6.2, 2.9, 0.4))
    box(bk, (0.8, 6.6, 1.25), (4.6, 8.0, 1.3))                                           # ejection port
    box(st, (0.5, 6.0, -1.32), (3.0, 6.5, -1.25))                                        # selector (left)
    rod(st, (11.0, 7.6, 1.25), (11.0, 7.6, 2.1), 0.28, sides=8)                          # cocking knob (right)
    # gas cylinder over the barrel, barrel, muzzle, front sight
    turned(st, 'x', (0, 8.3, 0), [(14.4, 0.55), (18.6, 0.55)], sides=10)
    turned(st, 'x', (0, bore, 0), [(14.4, 0.6), (21.2, 0.6)], sides=12)
    turned(st, 'x', (0, bore, 0), [(21.0, 0.75), (21.98, 0.75)], sides=12)
    turned(bk, 'x', (0, bore, 0), [(21.98, 0.35), (22.02, 0.35)], sides=10)
    prism(st, [(19.2, 6.6), (20.6, 6.6), (20.6, 8.4), (20.2, 8.8), (19.6, 8.8), (19.2, 8.4)], -0.6, 0.6)
    box(st, (19.75, 8.8, -0.13), (20.05, eye - 0.06, 0.13))
    _pair(st, (19.4, 8.4, 0.6), (20.4, 9.8, 0.85), 0.6)
    # the rear sight, a notch between blades on a little base
    box(st, (-4.8, 8.7, -0.7), (-3.6, 9.2, 0.7))
    _pair(st, (-4.6, 9.2, 0.33), (-4.1, eye + 0.4, 0.7), 0.33)
    # the wire stock, folded forward along the left side; its hinge at the back
    box(dk, (-6.9, 5.4, -1.3), (-6.4, 8.4, 1.3))
    for y in (6.0, 7.8):
        rod(st, (-6.2, y, -1.55), (9.5, y, -1.55), 0.22, sides=6)
    box(st, (9.4, 5.4, -1.95), (10.0, 8.4, -1.25))
    body = [st.shape(), bk.shape(), dk.shape()]

    mg, mb = _m('cn_steel'), _m('cn_blued')                                              # the 20-round magazine
    prism(mg, [(8.9, 5.0), (11.9, 5.0), (12.0, -1.0), (12.4, -7.4), (9.6, -7.6), (9.0, -1.0)], -0.7, 0.7)
    box(mb, (9.3, -8.1, -0.85), (12.7, -7.4, 0.85))
    tr = _m('cn_steel')
    prism(tr, [(3.0, 2.9), (3.6, 2.9), (3.9, 1.9), (3.6, 0.8), (3.0, 0.7), (3.2, 1.4), (3.1, 2.3)], -0.15, 0.15)
    parts = [('##SMGClip', [mg.shape(), mb.shape()]), ('##SMGTrigger', [tr.shape()]), (None, body)]
    t, R = BASE_CASE['Weap10mmSubmachineGun']
    marks = [('ProjectileNode', (22.0457, bore, 0.0249), gunmake.FORWARD), ('ShellCasingNode', t, R),
             ('##SightingNode', (-14.3737, eye, 0.0249), gunmake.FORWARD)]
    return parts, marks


# ---------- Naits' list: shared pieces ----------

def _marks(base, muzzle, eye):
    """The muzzle, the case port as the ride-on gun has it, the eye (None for a scoped gun: no ##SightingNode)."""
    t, R = BASE_CASE[base]
    out = [('ProjectileNode', muzzle, gunmake.FORWARD), ('ShellCasingNode', t, R)]
    if eye:
        out.append(('##SightingNode', eye, gunmake.FORWARD))
    return out


def _post(m, x, bore, eye, z=0.0, ears=True, hood=False):
    """A front sight: a post from the barrel's top to just under the eye, at x (its front face), with ears or a hood."""
    box(m, (x, bore, z - 0.13), (x + 0.3, eye - 0.03, z + 0.13))
    if ears:
        _pair(m, (x - 0.1, bore + 0.2, z + 0.6), (x + 0.4, eye + 0.3, z + 0.85), 0.6)
    if hood:
        _pair(m, (x - 0.1, bore + 0.2, z + 0.72), (x + 0.6, eye + 0.6, z + 0.9), 0.72)
        box(m, (x - 0.1, eye + 0.6, z - 0.9), (x + 0.6, eye + 0.78, z + 0.9))


def _aperture(m, x, eye, z=0.0, floor=None):
    """A rear aperture: a ring round the sight line at x..x+0.5 on a base down to `floor`."""
    ring(m, 'x', (0, eye, z), x, x + 0.5, 0.36, 0.9, sides=12)
    if floor is not None:
        box(m, (x, floor, z - 0.5), (x + 0.5, eye - 0.85, z + 0.5))


def _notch(m, x, eye, floor, z=0.0):
    """A rear notch: two blades either side of the sight line at x..x+0.45 on a base."""
    box(m, (x - 0.2, floor, z - 0.8), (x + 0.65, eye - 0.55, z + 0.8))
    _pair(m, (x, eye - 0.55, z + 0.33), (x + 0.45, eye + 0.3, z + 0.78), 0.33)


def _guard(m, x0, x1, y0, y1, z=0.0):
    """A trigger guard: the bow under the finger and its front."""
    box(m, (x0, y0, z - 0.38), (x1, y0 + 0.42, z + 0.38))
    box(m, (x1 - 0.42, y0 + 0.42, z - 0.38), (x1, y1, z + 0.38))


def _trigger(m, x, y_top, y_low, z=0.0):
    """A curved trigger blade from the frame down, its face toward the grip."""
    prism(m, [(x, y_top), (x + 0.6, y_top), (x + 0.95, (y_top + y_low) / 2 + 0.3), (x + 0.65, y_low), (x + 0.05, y_low - 0.1),
              (x + 0.25, (y_top + y_low) / 2), (x + 0.15, y_top - 0.4)], z - 0.2, z + 0.2)


# ---------- M14 (on the Automatic Rifle) ----------

def m14():
    """(parts, marks) in the Automatic Rifle's frame (Dead Money's BAR): walnut stock with a half pistol grip, parkerized
    receiver, a long barrel with a gas cylinder under it and a flash hider; box magazine `##SRClip`, the operating rod's
    handle on the right `##SRLever`, trigger `##SRTrigger`."""
    st, wd, dk = _m('us_park'), _m('us_walnut'), _m('cn_black')
    eye, bore, muzzle = 9.6775, 6.4086, 70.5716
    rounded(wd, [(-19.7, -1.2), (-19.7, 7.6), (-7.0, 7.4), (-2.0, 6.0), (16.0, 5.2), (44.0, 5.2), (44.6, 4.4), (44.0, 3.2), (14.0, 3.0),
               (6.4, 3.2), (1.2, 2.0), (0.2, -1.6), (-2.0, -3.0), (-4.0, -2.4), (-6.0, 0.6), (-12.0, -0.4)], -1.15, 1.15)
    box(st, (-20.2, -1.3, -1.2), (-19.7, 7.7, 1.2))                                     # butt plate
    rounded(wd, [(16.0, 5.6), (36.0, 5.6), (36.0, 7.6), (35.2, 7.9), (16.6, 7.9)], -0.85, 0.85)  # upper handguard
    prism(st, [(-2.0, 5.4), (16.0, 5.4), (16.0, 8.4), (15.2, 8.8), (-1.2, 8.8), (-2.0, 8.2)], -1.05, 1.05)
    box(dk, (4.6, 7.2, 1.0), (10.0, 8.6, 1.1))                                          # the bolt's opening (right)
    box(st, (-0.8, 7.0, 1.05), (0.6, 7.6, 1.3))                                         # the selector (right)
    turned(st, 'x', (0, bore, 0), [(16.0, 0.72), (44.0, 0.66), (66.0, 0.6)], sides=14)
    turned(st, 'x', (0, bore - 1.25, 0), [(42.0, 0.55), (50.0, 0.55)], sides=10)          # gas cylinder
    box(st, (43.6, bore - 1.9, -0.8), (44.8, bore + 0.75, 0.8))                         # front band
    rod(st, (14.0, 5.95, 1.15), (41.0, 5.75, 1.0), 0.24, sides=6)                       # the operating rod, along the right
    turned(st, 'x', (0, bore, 0), [(66.0, 0.86), (70.5, 0.86)], sides=6, flat=True)       # flash hider
    for k in range(5):
        box(dk, (67.0, bore - 0.12, -0.9 if k % 2 else 0.8), (69.6, bore + 0.12, -0.8 if k % 2 else 0.9))
    turned(dk, 'x', (0, bore, 0), [(70.5, 0.4), (70.56, 0.4)], sides=10)
    _post(st, 67.45, bore + 0.8, eye)
    _aperture(st, 0.3, eye, floor=8.8)
    _guard(st, 1.8, 6.4, 0.0, 3.2)
    _swivels(st, [(-14.0, -1.1), (40.0, 2.65)])
    _screws(st, dk, [(1.0, 6.0), (14.0, 6.0)], 1.05)
    body = [st.shape(), wd.shape(), dk.shape()]
    mg, mb = _m('us_park'), _m('cn_black')
    prism(mg, [(9.0, 5.2), (13.6, 5.2), (13.9, -3.0), (9.4, -3.2)], -0.9, 0.9)
    box(mb, (9.1, -3.7, -1.0), (14.1, -3.0, 1.0))
    lv = _m('us_park')
    box(lv, (12.2, 6.2, 1.1), (14.0, 7.0, 1.9))
    box(lv, (12.5, 6.3, 1.9), (13.7, 6.9, 3.3))
    tr = _m('us_park')
    _trigger(tr, 2.7, 3.0, 0.6)
    parts = [('##SRClip', [mg.shape(), mb.shape()]), ('##SRLever', [lv.shape()]), ('##SRTrigger', [tr.shape()]), (None, body)]
    return parts, _marks('NVDLC01WeapAutomaticRifle', (muzzle, bore, -0.0007), (-13.9422, eye, 0.0))


# ---------- Type 99 light machine gun (on the Automatic Rifle) ----------

def type99l():
    """(parts, marks) in the Automatic Rifle's frame: a square receiver, a finned barrel, the magazine on top (leaning to
    the right of the sight line, where the real gun's sights lean left of it), a pistol grip, a butt with a monopod folded
    under it, a bipod folded under the barrel, a carrying handle folded down on the left, a conical flash hider."""
    st, wd, dk = _m('jp_blued'), _m('jp_wood'), _m('cn_black')
    eye, bore, muzzle = 9.6775, 6.4086, 70.5716
    prism(st, [(-3.0, 4.0), (17.0, 4.0), (17.0, 8.4), (-2.4, 8.4), (-3.0, 7.8)], -1.3, 1.3)
    box(st, (8.4, 8.4, 0.4), (12.8, 8.9, 2.4))                                          # magazine well
    box(dk, (4.4, 6.0, 1.3), (8.6, 7.6, 1.38))                                          # ejection port (right)
    rounded(wd, [(-3.0, 4.4), (-3.0, 8.0), (-19.7, 7.2), (-19.7, 1.4), (-15.0, 2.0), (-6.0, 3.6)], -1.2, 1.2)
    box(st, (-20.2, 1.2, -1.3), (-19.7, 7.4, 1.3))
    rod(st, (-17.4, 1.7, 0.0), (-8.0, 3.2, 0.0), 0.3, sides=6)                         # monopod, folded
    rounded(wd, [(-0.6, 4.0), (1.8, 4.0), (0.8, 0.0), (-0.2, -4.4), (-2.4, -4.2), (-1.8, -0.6), (-1.4, 2.6)], -1.0, 1.0)
    _guard(st, 1.4, 6.0, -0.2, 4.0)
    # barrel: cooling fins, then plain, gas cylinder under, flash hider
    rings = []
    for k in range(20):
        x = 17.0 + 0.85 * k
        rings += [(x, 1.35), (x + 0.42, 1.35), (x + 0.43, 0.95), (x + 0.84, 0.95)]
    turned(st, 'x', (0, bore, 0), rings, sides=16)
    turned(st, 'x', (0, bore, 0), [(34.0, 0.7), (64.0, 0.62)], sides=14)
    turned(st, 'x', (0, bore - 1.4, 0), [(34.0, 0.55), (56.0, 0.55)], sides=10)
    box(st, (55.5, bore - 2.0, -0.7), (56.6, bore + 0.7, 0.7))                          # gas block
    turned(st, 'x', (0, bore, 0), [(64.0, 0.75), (70.5, 1.25)], sides=14)
    turned(dk, 'x', (0, bore, 0), [(70.5, 0.5), (70.56, 0.5)], sides=10)
    for side in (-1.0, 1.0):                                                            # bipod, folded back
        rod(st, (56.0, bore - 1.8, side * 0.6), (38.0, bore - 2.4, side * 1.0), 0.32, sides=6)
        box(st, (37.4, bore - 2.9, side * 1.0 - 0.45), (38.8, bore - 1.9, side * 1.0 + 0.45))
    rod(st, (20.0, 6.8, -1.4), (28.0, 6.4, -2.6), 0.28, sides=6)                        # carrying handle, folded left
    rod(st, (28.0, 6.4, -2.6), (32.0, 6.6, -1.4), 0.28, sides=6)
    _post(st, 60.9, bore + 0.62, eye)
    _aperture(st, 1.6, eye, floor=8.4)
    body = [st.shape(), wd.shape(), dk.shape()]
    mg, mb = _m('jp_blued'), _m('cn_black')
    prism(mg, [(8.6, 8.4), (12.6, 8.4), (13.2, 12.8), (12.6, 13.6), (9.4, 13.6), (8.9, 12.6)], 0.6, 2.2)
    box(mb, (9.2, 13.6, 0.5), (12.8, 14.0, 2.3))
    lv = _m('jp_blued')
    box(lv, (12.2, 6.2, 1.3), (14.0, 7.0, 1.9))
    box(lv, (12.5, 6.3, 1.9), (13.7, 6.9, 3.3))
    tr = _m('jp_blued')
    _trigger(tr, 2.7, 3.0, 0.6)
    parts = [('##SRClip', [mg.shape(), mb.shape()]), ('##SRLever', [lv.shape()]), ('##SRTrigger', [tr.shape()]), (None, body)]
    return parts, _marks('NVDLC01WeapAutomaticRifle', (muzzle, bore, -0.0007), (-13.9422, eye, 0.0))


# ---------- bolt-action rifles (on the Hunting Rifle) ----------

HR_EYE, HR_BORE, HR_MUZZLE = 8.5603, 6.9991, 61.3061


def _bolt_rifle(kind):
    """Type 55 ('type55': a Mauser, its bolt handle turned down, a hooded front post, a tangent notch), Arisaka Type 38
    ('arisaka': a straight handle with an oval knob, a dust cover riding on the bolt, a long upper handguard, a ladder) or
    the Type 99 sniper ('type99s': the Arisaka's action, a bent handle, a short handguard, a monopod and a scope off to the
    left). (parts, marks) in the Hunting Rifle's frame; bolt `##HRBolt`, magazine `##HRClip`, trigger `##HRTrigger`."""
    jp = kind != 'type55'
    st = _m('jp_blued' if jp else 'cn_blued')
    wd = _m('jp_wood' if jp else 'cn_wood')
    dk = _m('cn_black')
    eye, bore = HR_EYE, HR_BORE
    fore = 57.0 if kind == 'arisaka' else 52.0
    rounded(wd, [(-22.86, -0.8), (-22.86, 7.3), (-8.0, 7.1), (-3.0, 6.0), (17.0, 6.0), (fore, 6.25), (fore + 0.6, 5.6), (fore, 4.2), (17.0, 3.0),
               (9.4, 3.0), (2.0, 2.6), (-1.5, 0.2) if kind != 'type55' else (-1.5, 1.0), (-4.5, -0.6), (-9.0, -0.4)], -1.0, 1.0)
    box(st, (-23.3, -0.9, -1.05), (-22.86, 7.4, 1.05))                                  # butt plate
    hg_end = 45.0 if kind == 'arisaka' else 32.0
    rounded(wd, [(17.5, 6.6), (hg_end, 6.6), (hg_end, 7.6), (hg_end - 0.6, 7.95), (18.1, 7.95)], -0.75, 0.75)    # upper handguard
    for x in ((40.0, fore - 1.2) if kind != 'type99s' else (30.0, fore - 1.2)):          # bands
        box(st, (x, 3.9, -1.05), (x + 0.9, 7.85, 1.05))
    # the receiver: the bridge behind, the ring in front, the bolt runs between
    box(st, (2.0, 5.6, -0.95), (6.0, 7.7, 0.95))
    box(st, (6.0, 5.6, -0.95), (14.0, 6.4, 0.95))
    turned(st, 'x', (0, bore, 0), [(14.0, 1.12), (17.4, 1.12)], sides=16)
    if jp:
        turned(dk, 'y', (15.6, 0, 0), [(bore + 1.1, 0.45), (bore + 1.14, 0.45)], sides=12)  # the ring's emblem, ground off
    turned(st, 'x', (0, bore, 0), [(17.4, 0.85), (40.0, 0.7), (HR_MUZZLE, 0.56)], sides=14)
    turned(dk, 'x', (0, bore, 0), [(HR_MUZZLE - 0.02, 0.3), (HR_MUZZLE, 0.3)], sides=10)
    rod(st, (fore + 0.6, bore - 1.35, 0.0), (59.6, bore - 1.2, 0.0), 0.17, sides=6)      # cleaning rod
    _guard(st, 2.0, 8.4, 0.5, 3.0)
    _swivels(st, [(-14.0, -1.1), (fore - 6.0, 3.45)])
    _screws(st, dk, [(3.0, 6.1), (13.0, 5.9)], 0.95)
    if kind == 'type55':
        _post(st, 59.1, bore + 0.5, eye, ears=False, hood=True)
        _notch(st, 23.4, eye, bore + 0.8)
    else:
        _post(st, 58.9, bore + 0.5, eye)
        if kind == 'arisaka':                                                            # the ladder, folded
            box(st, (19.6, 7.9, -0.7), (22.0, 8.1, 0.7))
            _pair(st, (21.4, 7.6, 0.33), (21.85, eye + 0.3, 0.75), 0.33)
        else:
            _notch(st, 21.4, eye, bore + 0.8)
    if kind == 'type99s':
        for side in (-1.0, 1.0):                                                         # monopod, folded along the forend
            rod(st, (fore - 2.0, 3.6, side * 0.4), (fore - 14.0, 3.4, side * 0.4), 0.2, sides=6)
        # the scope, off to the left of the bore: tube, bells, turrets, two mounts
        sz, sy = -1.75, 9.4
        turned(st, 'x', (0, sy, sz), [(3.5, 0.95), (5.0, 0.95), (6.2, 0.62), (17.5, 0.62), (19.0, 0.95), (21.5, 0.95)], sides=16)
        turned(dk, 'x', (0, sy, sz), [(21.48, 0.8), (21.52, 0.8)], sides=16)
        turned(st, 'z', (11.5, sy, 0), [(sz - 1.42, 0.38), (sz - 0.62, 0.38)], sides=10)
        turned(st, 'y', (11.5, 0, sz), [(sy + 0.5, 0.38), (sy + 1.2, 0.38)], sides=10)
        for x in (5.4, 15.0):
            box(st, (x, 7.2, sz - 0.5), (x + 1.2, sy - 0.5, sz + 0.5))
    body = [st.shape(), wd.shape(), dk.shape()]
    # the bolt: body along the receiver, the handle on the right, a dust cover for the Arisaka
    bt = _m('jp_blued' if jp else 'cn_steel')
    turned(bt, 'x', (0, 7.22, 0), [(3.8, 0.78), (15.0, 0.78)], sides=14)
    turned(bt, 'x', (0, 7.22, 0), [(2.6, 0.55), (3.8, 0.55)], sides=10)                  # cocking piece
    if kind == 'type55':
        rod(bt, (6.0, 7.1, 0.6), (6.0, 5.6, 2.4), 0.24, sides=8)
        turned(bt, 'z', (6.0, 5.4, 0), [(2.2, 0.35), (2.45, 0.55), (2.95, 0.55), (3.15, 0.3)], sides=12)
    elif kind == 'arisaka':
        rod(bt, (5.6, 7.22, 0.6), (5.6, 6.9, 2.5), 0.24, sides=8)
        turned(bt, 'z', (5.6, 6.9, 0), [(2.3, 0.4), (2.5, 0.6), (3.0, 0.6), (3.2, 0.35)], sides=12)
        box(bt, (6.5, 7.75, -0.95), (14.3, 8.1, 0.95))                                   # dust cover
    else:
        rod(bt, (5.6, 7.1, 0.6), (5.6, 5.9, 2.4), 0.24, sides=8)
        turned(bt, 'z', (5.6, 5.7, 0), [(2.2, 0.4), (2.4, 0.6), (2.9, 0.6), (3.1, 0.35)], sides=12)
    mg = _m('jp_blued' if jp else 'cn_blued')                                            # the floorplate and the box above it
    box(mg, (10.6, 2.6, -0.65), (16.4, 3.1, 0.65))
    box(mg, (11.0, 3.1, -0.55), (16.0, 6.2, 0.55))
    tr = _m('jp_blued' if jp else 'cn_steel')
    _trigger(tr, 3.25, 2.7, 0.5)
    parts = [('##HRBolt', [bt.shape()]), ('##HRClip', [mg.shape()]), ('##HRTrigger', [tr.shape()]), (None, body)]
    base = 'WeapBooneSniperRifle' if kind == 'type99s' else 'WeapHuntingRifle'
    return parts, _marks(base, (HR_MUZZLE, bore, 0.0), None if kind == 'type99s' else (-11.2455, eye, -0.0254))


# ---------- Type 4 rifle (on This Machine, the game's M1) ----------

def type4():
    """(parts, marks) in This Machine's frame: the Garand's shape in pale oak and blued steel, ten rounds, a tall ladder
    aperture at the back (its "different rear sights"). The receiver is open on top so the clip `##CClip` and the bolt
    `##Cover` show as they move; the operating rod and its handle on the right `##PullRod`; trigger `##Trigger`."""
    st, wd, dk = _m('jp_blued'), _m('jp_wood'), _m('cn_black')
    eye, bore, muzzle = 8.1402, 6.555, 58.3112
    rounded(wd, [(-23.1, -1.0), (-23.1, 6.6), (-9.0, 6.4), (-3.6, 5.2), (1.6, 4.8), (17.5, 5.2), (48.0, 5.6), (48.6, 4.8), (48.0, 3.4),
               (17.0, 3.0), (9.0, 2.6), (2.4, 2.4), (0.6, 0.0), (-2.2, -2.4), (-4.6, -2.0), (-8.0, -0.6)], -1.05, 1.05)
    box(st, (-23.6, -1.1, -1.1), (-23.1, 6.7, 1.1))
    for x0, x1 in ((17.5, 28.0), (31.0, 46.0)):                                          # upper handguards
        turned(wd, 'x', (0, bore, 0), [(x0, 0.95), (x1, 0.95)], sides=8, flat=True)
    box(st, (1.6, 4.4, -1.0), (9.0, 7.6, 1.0))                                           # receiver: the heel
    for side in (-1.0, 1.0):
        box(st, (9.0, 4.4, side * 1.0 - (0.25 if side > 0 else 0.0)), (15.6, 7.2, side * 1.0 + (0.0 if side > 0 else 0.25)))
    box(st, (9.0, 4.4, -0.75), (15.6, 5.0, 0.75))
    turned(st, 'x', (0, bore, 0), [(15.6, 1.05), (17.6, 1.05)], sides=16)
    turned(st, 'x', (0, bore, 0), [(17.6, 0.68), (58.3, 0.6)], sides=14)
    turned(st, 'x', (0, bore - 0.9, 0), [(50.0, 0.5), (58.0, 0.5)], sides=10)            # gas cylinder
    box(st, (48.4, bore - 1.4, -1.0), (49.3, bore + 0.75, 1.0))                          # front band
    turned(dk, 'x', (0, bore, 0), [(58.29, 0.3), (58.31, 0.3)], sides=10)
    _post(st, 56.5, bore + 0.6, eye)
    # the ladder at the back: two cheeks, the ladder's leaf, the aperture at the eye
    for side in (-1.0, 1.0):
        box(st, (0.2, 7.6, side * 0.95 - 0.2), (1.8, eye + 0.9, side * 0.95 + 0.2))
    ring(st, 'x', (0, eye, 0.0274), 0.9, 1.5, 0.36, 0.82, sides=12)
    box(st, (0.9, eye + 0.82, -0.75), (1.5, eye + 1.25, 0.75))
    _guard(st, 2.8, 8.4, 0.2, 2.6)
    _swivels(st, [(-14.0, -1.2), (44.0, 2.85)])
    body = [st.shape(), wd.shape(), dk.shape()]
    cl, rd = _m('jp_blued'), _m('jp_leather')                                            # the clip and its rounds
    box(cl, (9.8, 2.7, -0.55), (13.6, 5.7, 0.55))
    for k in range(5):
        turned(rd, 'x', (0, 5.95, -0.45 + 0.225 * k), [(10.0, 0.2), (13.0, 0.2), (13.4, 0.08)], sides=8)
    bo = _m('jp_blued')                                                                  # the bolt, seen from the top
    box(bo, (9.2, 5.9, -0.6), (15.5, 6.5, 0.6))
    op = _m('jp_blued')
    rod(op, (13.5, 5.9, 1.0), (24.5, 5.6, 1.0), 0.28, sides=8)
    box(op, (13.0, 5.6, 1.0), (14.6, 6.8, 2.0))
    rod(op, (13.8, 6.2, 2.0), (13.8, 6.2, 3.1), 0.36, sides=8)
    tr = _m('jp_blued')
    _trigger(tr, 4.7, 2.4, 0.8)
    parts = [('##CClip', [cl.shape(), rd.shape()]), ('##Cover', [bo.shape()]), ('##PullRod', [op.shape()]), ('##Trigger', [tr.shape()]),
             (None, body)]
    return parts, _marks('WeapNVBattleRifleUnique', (muzzle, bore, 0.0), (-5.0002, eye, 0.0274))


# ---------- Type 14 Nambu (on the 9mm Pistol) ----------

def nambu():
    """(parts, marks) in the 9mm Pistol's frame: a long thin barrel and the receiver behind it recoil together (`##nmBar`,
    with the round cocking knob at the back), a grip raked far back with wooden panels, the big round trigger guard,
    the magazine in the grip `##nmClip`, trigger `##nmTrigger`. No hammer: the Nambu is striker-fired."""
    fr, wd, dk = _m('jp_blued'), _m('jp_wood'), _m('cn_black')
    eye, bore = 6.5606, 5.1554
    box(fr, (-3.4, 2.4, -0.8), (4.6, 3.8, 0.8))                                          # the frame under the receiver
    prism(fr, [(-1.0, 2.4), (1.6, 2.4), (-0.6, -5.2), (-3.6, -5.2), (-3.2, -2.0), (-2.4, 1.6)], -0.75, 0.75)
    rounded(wd, [(0.9, 1.8), (-1.0, -4.6), (-3.2, -4.6), (-2.2, 1.6)], -0.95, 0.95)        # grip panels
    ring(fr, 'z', (3.4, 0.8, 0), -0.3, 0.3, 1.5, 1.85, sides=16)                         # the round guard
    box(fr, (-3.8, -5.0, -0.25), (-3.5, -4.4, 0.25))                                     # lanyard loop
    box(fr, (4.0, 2.4, -0.95), (5.6, 3.0, -0.8))                                         # safety (left)
    body = [fr.shape(), wd.shape()]
    br = _m('jp_blued')
    box(br, (-3.2, 3.8, -0.75), (4.8, 5.9, 0.75))                                         # receiver
    turned(br, 'x', (0, bore, 0), [(4.8, 0.62), (6.0, 0.5), (14.9, 0.46)], sides=14)
    turned(br, 'x', (0, bore, 0), [(14.9, 0.62), (15.44, 0.62)], sides=12)
    turned(dk, 'x', (0, bore, 0), [(15.42, 0.28), (15.44, 0.28)], sides=10)
    turned(br, 'x', (0, 4.85, 0), [(-4.4, 0.55), (-3.2, 0.55)], sides=12, flat=True)    # the cocking knob
    _post(br, 13.7, bore + 0.4, eye, ears=False)
    _pair(br, (-3.0, 5.9, 0.33), (-2.6, eye + 0.3, 0.7), 0.33)
    mg, mb = _m('jp_blued'), _m('jp_wood')
    prism(mg, [(0.9, 2.3), (-1.3, -5.3), (-3.3, -5.3), (-1.2, 2.3)], -0.6, 0.6)
    box(mb, (-3.7, -5.9, -0.7), (-0.9, -5.3, 0.7))
    tr = _m('jp_blued')
    _trigger(tr, 3.1, 2.4, 0.4)
    parts = [('##nmBar', [br.shape(), dk.shape()]), ('##nmClip', [mg.shape(), mb.shape()]), ('##nmTrigger', [tr.shape()]), (None, body)]
    return parts, _marks('WeapNV9mmPistol', (15.4404, bore, 0.0), (-25.2817, eye, 0.0))


# ---------- M2 Carbine and Experimental Model 2 (on the Assault Carbine) ----------

AC_EYE, AC_BORE, AC_MUZZLE = 9.5598, 4.9928, 39.433


def _carbine(kind):
    """The M2 Carbine ('m2carbine': walnut, a curved 30 magazine, a tall aperture with wings, the slide handle on the right)
    or the Experimental Model 2 ('model2': a Japanese submachine gun in a carbine's stock, a perforated barrel jacket, a
    straight magazine, a tangent notch). (parts, marks) in the Assault Carbine's frame; its sight line stands high over the
    bore, as the carbine's carrying handle has it, so both sights stand tall. Magazine `##Clip`, handle `##ChargingHandle`."""
    us = kind == 'm2carbine'
    st, wd, dk = _m('us_park' if us else 'jp_blued'), _m('us_walnut' if us else 'jp_wood'), _m('cn_black')
    eye, bore = AC_EYE, AC_BORE
    rounded(wd, [(-18.55, -0.6), (-18.55, 5.6), (-6.0, 5.4), (-2.0, 4.4), (14.0, 4.4), (30.0, 4.2), (30.6, 3.4), (30.0, 1.8), (12.6, 1.6),
               (6.6, 1.8), (1.6, 1.6), (0.4, -1.0), (-1.8, -2.4), (-3.8, -1.8), (-8.0, -0.2)], -1.0, 1.0)
    box(st, (-19.0, -0.7, -1.05), (-18.55, 5.7, 1.05))
    prism(st, [(-2.0, 3.8), (14.0, 3.8), (14.0, 6.6), (13.2, 7.0), (-1.4, 7.0), (-2.0, 6.4)], -0.95, 0.95)
    box(dk, (5.8, 5.4, 0.94), (10.0, 6.4, 1.0))
    box(st, (3.4, 1.6, -1.1), (5.0, 2.4, -1.0))                                          # magazine catch / selector (left)
    if us:
        rounded(wd, [(14.0, 5.0), (27.0, 5.0), (27.0, 6.0), (26.4, 6.3), (14.6, 6.3)], -0.8, 0.8)
        turned(st, 'x', (0, bore, 0), [(14.0, 0.6), (AC_MUZZLE, 0.52)], sides=14)
        box(st, (28.6, 1.6, -1.05), (30.4, 5.7, 1.05))                                   # band with the bayonet lug
        box(st, (30.4, 2.4, -0.35), (32.2, 3.4, 0.35))
    else:
        turned(st, 'x', (0, bore, 0), [(14.0, 1.0), (34.0, 1.0)], sides=16)              # jacket
        for k in range(7):
            for side in (-1.0, 1.0):
                box(dk, (16.0 + 2.6 * k, bore - 0.35, side * 1.0 - 0.06), (17.2 + 2.6 * k, bore + 0.35, side * 1.0 + 0.06))
        turned(st, 'x', (0, bore, 0), [(34.0, 0.6), (AC_MUZZLE, 0.6)], sides=14)
        box(st, (31.6, 1.6, -0.35), (33.6, 3.6, 0.35))                                   # bayonet bar under the jacket
    turned(dk, 'x', (0, bore, 0), [(AC_MUZZLE - 0.02, 0.3), (AC_MUZZLE, 0.3)], sides=10)
    prism(st, [(35.6, bore + 0.4), (37.6, bore + 0.4), (37.6, bore + 1.2), (36.4, eye - 0.7), (35.6, eye - 0.7)], -0.55, 0.55)
    _post(st, 35.7 if us else 36.1, eye - 0.7, eye)
    if us:
        box(st, (0.4, 7.0, -0.6), (2.6, eye - 0.85, 0.6))
        _aperture(st, 1.7, eye)
        _pair(st, (1.2, 7.0, 0.9), (2.4, eye + 0.6, 1.15), 0.9)
    else:
        _notch(st, 3.0, eye, 7.0)
    _guard(st, 1.8, 6.4, 0.0, 1.8)
    _swivels(st, [(-12.0, -0.85), (26.0, 1.25)])
    _screws(st, dk, [(-0.6, 5.6), (12.6, 5.0)], 0.95)
    body = [st.shape(), wd.shape(), dk.shape()]
    mg, mb = _m('us_park' if us else 'jp_blued'), _m('cn_black')
    if us:
        prism(mg, [(7.0, 3.8), (9.8, 3.8), (10.4, 0.0), (11.2, -3.4), (8.4, -3.8), (7.6, -0.2)], -0.75, 0.75)
        box(mb, (8.2, -4.3, -0.85), (11.4, -3.6, 0.85))
    else:
        prism(mg, [(7.0, 3.8), (9.8, 3.8), (9.8, -4.0), (7.0, -4.0)], -0.75, 0.75)
        box(mb, (6.8, -4.6, -0.85), (10.0, -4.0, 0.85))
    ch = _m('us_park' if us else 'jp_blued')
    box(ch, (6.0, 4.6, 0.95), (10.2, 5.2, 1.25))
    box(ch, (6.4, 4.6, 1.25), (7.6, 5.4, 1.9))
    tr = _m('us_park' if us else 'jp_blued')
    _trigger(tr, 3.0, 2.6, 0.9)
    parts = [('##Clip', [mg.shape(), mb.shape()]), ('##ChargingHandle', [ch.shape()]), ('##Trigger', [tr.shape()]), (None, body)]
    return parts, _marks('WeapNVAssaultCarbine', (AC_MUZZLE, bore, 0.0), (-7.8104, eye, 0.0))


# ---------- PPSh-41 and Type 100 (on the .45 Auto SMG; its middle is at z 0.5) ----------

S45_EYE, S45_BORE, S45_MUZZLE, ZC = 8.7915, 5.6612, 34.996, 0.5


def _smg(kind):
    """The PPSh-41 ('ppsh': a wooden stock, a slotted barrel jacket ending in the slanted muzzle brake, the 71 drum) or the
    Type 100 ('type100': a pale wooden stock, a round receiver, a perforated jacket, a muzzle brake, the curved magazine
    standing out on its LEFT side). (parts, marks) in the .45 Auto SMG's frame; magazine `##riotClip`, bolt handle on the
    right `##riotMechanism`, trigger `##Trigger`."""
    ru = kind == 'ppsh'
    st, wd, dk = _m('cn_steel' if ru else 'jp_blued'), _m('ru_wood' if ru else 'jp_wood'), _m('cn_black')
    eye, bore = S45_EYE, S45_BORE
    rounded(wd, [(-26.37, -1.2), (-26.37, 5.8), (-14.0, 5.6), (-4.0, 5.2), (-2.0, 4.6), (13.0, 4.6), (13.4, 3.8), (12.0, 3.0), (6.0, 3.0),
               (1.4, 2.8), (0.0, 0.2), (-1.6, -2.2), (-3.4, -1.8), (-6.0, 0.6), (-14.0, -0.4)], ZC - 1.0, ZC + 1.0)
    box(st, (-26.8, -1.3, ZC - 1.05), (-26.37, 5.9, ZC + 1.05))
    if ru:
        prism(st, [(-2.0, 4.6), (12.4, 4.6), (12.4, 7.4), (11.6, 7.8), (-1.4, 7.8), (-2.0, 7.0)], ZC - 0.95, ZC + 0.95)
        turned(st, 'x', (0, bore, ZC), [(12.4, 1.1), (31.0, 1.1)], sides=16)
        for k in range(6):
            for side in (-1.0, 1.0):
                box(dk, (14.0 + 2.8 * k, bore - 0.3, ZC + side * 1.1 - 0.06), (15.8 + 2.8 * k, bore + 0.3, ZC + side * 1.1 + 0.06))
        prism(st, [(31.0, 4.4), (34.0, 4.4), (35.0, 6.9), (31.0, 6.9)], ZC - 1.15, ZC + 1.15)   # the slanted brake
        _post(st, 33.1, 6.9, eye, ears=False, hood=True, z=ZC)
        _notch(st, 4.6, eye, 7.8, z=ZC)
    else:
        turned(st, 'x', (0, 6.3, ZC), [(-2.0, 1.15), (12.4, 1.15)], sides=16)              # round receiver
        box(st, (-2.0, 4.6, ZC - 0.9), (12.4, 5.6, ZC + 0.9))
        turned(st, 'x', (0, bore, ZC), [(12.4, 1.0), (30.0, 1.0)], sides=16)
        for k in range(6):
            for side in (-1.0, 1.0):
                turned(dk, 'z', (14.0 + 2.8 * k, bore, 0), [(ZC + side * 1.0 - 0.05, 0.32), (ZC + side * 1.0 + 0.05, 0.32)], sides=10)
        turned(st, 'x', (0, bore, ZC), [(30.0, 0.85), (35.0, 0.85)], sides=8, flat=True)
        box(st, (28.0, 3.6, ZC - 0.35), (30.2, 4.6, ZC + 0.35))                           # bayonet bar
        box(dk, (32.2, bore - 0.12, ZC - 0.9), (34.2, bore + 0.12, ZC + 0.9))              # the brake's ports
        _post(st, 33.1, bore + 0.8, eye, z=ZC)
        _notch(st, 4.6, eye, 7.4, z=ZC)
        box(st, (6.8, 5.0, ZC - 1.4), (9.8, 6.6, ZC - 1.0))                                # magazine housing (left)
    turned(dk, 'x', (0, bore, ZC), [(S45_MUZZLE - 0.02, 0.35), (S45_MUZZLE, 0.35)], sides=10)
    _guard(st, 1.4, 6.0, -0.2, 2.9, z=ZC)
    body = [st.shape(), wd.shape(), dk.shape()]
    mg, mb = _m('cn_steel' if ru else 'jp_blued'), _m('cn_black')
    if ru:                                                                              # the drum, its face to the sides
        turned(mg, 'z', (8.4, -1.4, 0), [(ZC - 0.9, 3.9), (ZC - 0.7, 4.2), (ZC + 1.7, 4.2), (ZC + 1.9, 3.9)], sides=24)
        turned(mb, 'z', (8.4, -1.4, 0), [(ZC - 1.05, 1.0), (ZC - 0.9, 1.0)], sides=12)
        box(mg, (7.2, 2.6, ZC - 0.6), (9.6, 4.8, ZC + 0.6))
    else:                                                                               # the curved magazine out to the left
        prism(mg, [(7.0, ZC - 1.0), (9.6, ZC - 1.0), (10.6, ZC - 8.4), (8.0, ZC - 8.6)], 5.0, 6.4)
        box(mb, (7.7, 4.9, ZC - 9.1), (10.9, 6.5, ZC - 8.4))
    bh = _m('cn_steel' if ru else 'jp_blued')
    box(bh, (2.0, 6.0, ZC + 0.95), (4.0, 6.8, ZC + 1.15))
    rod(bh, (3.0, 6.4, ZC + 1.15), (3.0, 6.4, ZC + 2.2), 0.34, sides=8)
    tr = _m('cn_steel' if ru else 'jp_blued')
    _trigger(tr, 2.5, 2.6, 0.5, z=ZC)
    parts = [('##riotClip', [mg.shape(), mb.shape()]), ('##riotMechanism', [bh.shape()]), ('##Trigger', [tr.shape()]), (None, body)]
    return parts, _marks('NVDLC02Weap45AutoSubmachineGun', (S45_MUZZLE, bore, ZC), (-24.9804, eye, ZC))


# ---------- M1919 (on the Light Machine Gun) ----------

def m1919():
    """(parts, marks) in the Light Machine Gun's frame, as the A6 is: a square receiver, a perforated barrel jacket, the
    muzzle booster, a pistol grip and a butt, a bipod folded under the jacket; the belt's ammunition box on the left
    (`##riotClip`), the cocking handle on the right (`##riotMechanism`), trigger `##Trigger`."""
    st, wd, dk = _m('us_park'), _m('us_walnut'), _m('cn_black')
    eye, bore = 10.68, 7.28
    box(st, (-4.0, 3.4, -1.6), (16.0, 9.4, 1.6))
    box(dk, (-4.02, 4.0, -1.0), (-3.98, 8.6, 1.0))                                       # back plate
    box(st, (-3.6, 9.4, -1.3), (14.0, 9.8, 1.3))                                         # top cover
    turned(st, 'x', (0, bore, 0), [(16.0, 1.25), (42.0, 1.25)], sides=16)
    for k in range(8):
        for side in (-1.0, 1.0):
            turned(dk, 'z', (18.0 + 3.0 * k, bore, 0), [(side * 1.24 - 0.05, 0.42), (side * 1.24 + 0.05, 0.42)], sides=10)
    turned(st, 'x', (0, bore, 0), [(42.0, 0.7), (50.0, 0.7), (50.0, 1.1), (53.6, 1.3)], sides=16)
    turned(dk, 'x', (0, bore, 0), [(53.58, 0.5), (53.6, 0.5)], sides=10)
    _post(st, 47.7, bore + 0.75, eye)
    box(st, (46.6, bore + 0.6, -0.6), (49.0, bore + 1.2, 0.6))
    _aperture(st, -0.6, eye, floor=9.8)
    rounded(wd, [(-4.0, 4.2), (-4.0, 8.6), (-21.0, 8.0), (-21.76, 7.2), (-21.76, 1.0), (-20.0, 0.4), (-12.0, 2.2), (-6.0, 3.4)], -1.3, 1.3)
    rounded(wd, [(-0.8, 3.4), (2.4, 3.4), (1.6, 0.0), (0.6, -5.2), (-0.4, -5.9), (-2.6, -5.6), (-2.0, -1.0), (-1.2, 2.4)], -1.2, 1.2)
    _guard(st, 1.4, 6.2, -0.9, 3.4)
    for side in (-1.0, 1.0):                                                            # bipod, folded back under the jacket
        rod(st, (40.0, bore - 1.4, side * 0.8), (24.0, bore - 2.2, side * 1.1), 0.34, sides=6)
        box(st, (23.4, bore - 2.8, side * 1.1 - 0.5), (24.8, bore - 1.7, side * 1.1 + 0.5))
    body = [st.shape(), wd.shape(), dk.shape()]
    bx, bl = _m('us_park'), _m('jp_leather')
    box(bx, (6.4, -1.0, -3.6), (12.6, 4.0, -0.9))
    box(bx, (6.6, 4.0, -3.4), (12.4, 4.3, -1.1))                                         # lid
    for k in range(6):                                                                  # the belt going up into the feed
        turned(bl, 'z', (8.6 + 0.4 * k, 4.8 + 0.3 * k, 0), [(-2.4, 0.16), (-1.5, 0.16)], sides=8)
    ch = _m('us_park')
    box(ch, (11.2, 4.8, 1.6), (12.6, 6.2, 2.2))
    box(ch, (11.4, 5.0, 2.2), (12.4, 6.0, 4.2))
    tr = _m('us_park')
    _trigger(tr, 3.3, 1.8, 0.0)
    parts = [('##riotClip', [bx.shape(), bl.shape()]), ('##riotMechanism', [ch.shape()]), ('##Trigger', [tr.shape()]), (None, body)]
    return parts, _marks_lmg(bore, eye)


def _marks_lmg(bore, eye):
    return [('ProjectileNode', (53.59, bore, 0.0), gunmake.FORWARD), ('ShellCasingNode', (7.0, 7.2, 2.5), gunmake.CASE_OUT),
            ('##SightingNode', (-18.44, eye, 0.0), gunmake.FORWARD)]


# ---------- Triggerman's Chinese guns ----------

def type56c():
    """(parts, marks) in the Assault Carbine's frame: the Type 56's short carbine, a Kalashnikov cut down: a short barrel
    with its flash hider, a short wooden handguard under the gas tube, the front sight on the gas block, the stock folded
    along the right side; magazine `##Clip`, carrier handle on the right `##ChargingHandle`, trigger `##Trigger`."""
    st, wd, dk = _m('cn_steel'), _m('cn_wood'), _m('cn_black')
    eye, bore, muzzle = AC_EYE, AC_BORE, 31.0
    prism(st, [(-4.2, 2.9), (14.6, 2.9), (14.6, 7.0), (13.8, 7.6), (-3.0, 7.6), (-4.2, 6.6)], -1.45, 1.45)
    box(st, (-3.4, 7.6, -1.2), (11.4, 8.0, 1.2))
    box(st, (6.0, 2.4, -1.2), (10.4, 2.9, 1.2))
    box(st, (1.0, 5.8, 1.45), (6.4, 6.3, 1.58))
    box(dk, (6.6, 4.9, 1.45), (10.4, 5.9, 1.52))
    rounded(wd, [(0.3, 2.9), (2.3, 2.9), (1.0, -1.0), (-0.3, -4.2), (-2.5, -4.0), (-1.9, -0.5), (-1.5, 2.0)], -0.95, 0.95)
    _guard(st, 1.6, 6.25, 0.0, 2.9)
    box(st, (-5.4, 3.4, -1.0), (-4.2, 6.8, 1.0))                                        # the stock's hinge
    for y in (3.9, 6.3):                                                                # the stock, folded along the right
        rod(st, (-4.8, y, 1.6), (13.0, y, 1.85), 0.26, sides=6)
    box(st, (12.6, 3.4, 1.4), (13.6, 6.8, 2.2))                                         # its butt plate, by the receiver
    rounded(wd, [(14.6, 2.6), (21.6, 3.0), (21.6, 5.4), (14.6, 5.6)], -1.3, 1.3)          # short handguard
    turned(st, 'x', (0, 6.5, 0), [(14.0, 0.7), (23.4, 0.7)], sides=12)                  # gas tube
    turned(wd, 'x', (0, 6.5, 0), [(14.6, 1.0), (21.0, 1.0)], sides=8, flat=True)
    box(st, (23.0, 4.0, -0.8), (24.6, 7.3, 0.8))                                        # gas block
    turned(st, 'x', (0, bore, 0), [(14.6, 0.72), (28.0, 0.72)], sides=12)
    prism(st, [(27.2, 3.6), (29.0, 3.6), (29.0, 5.8), (28.6, 8.6), (27.6, 8.6), (27.2, 5.8)], -0.7, 0.7)
    _post(st, 27.5, 8.6, eye)
    turned(st, 'x', (0, bore, 0), [(28.0, 0.9), (30.0, 1.05), (31.0, 1.05)], sides=12)   # flash hider
    turned(dk, 'x', (0, bore, 0), [(30.98, 0.5), (31.0, 0.5)], sides=10)
    box(st, (11.4, 7.6, -0.9), (13.6, 8.6, 0.9))
    _pair(st, (12.0, 8.6, 0.33), (12.4, eye + 0.3, 0.8), 0.33)
    body = [st.shape(), wd.shape(), dk.shape()]
    mg, mr = _m('cn_steel'), _m('cn_black')
    prism(mg, [(6.3, 2.9), (9.9, 2.9), (10.3, 0.0), (11.1, -2.3), (12.0, -4.3), (8.5, -4.6), (7.3, -2.4), (6.5, 0.0)], -0.85, 0.85)
    for x, y in ((7.0, -1.2), (8.0, -3.4)):
        box(mr, (x, y, -0.9), (x + 2.8, y + 0.4, 0.9))
    ch = _m('cn_steel')
    box(ch, (6.6, 6.0, 1.45), (10.4, 6.8, 1.6))
    rod(ch, (10.0, 6.4, 1.6), (10.0, 6.4, 2.6), 0.32, sides=8)
    tr = _m('cn_steel')
    _trigger(tr, 3.2, 2.9, 0.9)
    parts = [('##Clip', [mg.shape(), mr.shape()]), ('##ChargingHandle', [ch.shape()]), ('##Trigger', [tr.shape()]), (None, body)]
    return parts, _marks('WeapNVAssaultCarbine', (muzzle, bore, 0.0), (-7.8104, eye, 0.0))


def _type64(silenced):
    """The Type 64 pistol: a small blowback pistol, a short slide, a hammer, a grip with black panels. Plain ('type64', on
    the 9mm Pistol: slide `##nmBar`, hammer `##nmHammer`, magazine, trigger) or the silenced one ('type64s', on the
    Silenced .22 Pistol: the thick suppressor its barrel is built into, the slide a short bolt behind it)."""
    fr, pn, dk = _m('cn_blued'), _m('cn_black'), _m('cn_black')
    if silenced:
        eye, bore, z, muzzle = 5.5046, 4.1426, -0.0463, 16.6111
        top = 3.62
    else:
        eye, bore, z, muzzle = 6.5606, 5.1554, 0.0, 10.6
        top = 2.85
    prism(fr, [(-3.6, top), (6.4, top), (6.4, top - 1.0), (5.8, top - 1.0), (5.4, 0.5), (1.6, 0.5), (1.2, top - 1.4), (-0.8, -5.0),
               (-3.6, -5.0), (-3.4, -1.8), (-3.0, top - 1.2), (-3.8, top - 0.6)], z - 0.8, z + 0.8)
    rounded(pn, [(0.9, top - 1.6), (-1.0, -4.6), (-3.2, -4.6), (-2.6, top - 1.6)], z - 0.95, z + 0.95)    # grip panels
    box(fr, (1.2, 0.0, z - 0.4), (5.8, 0.5, z + 0.4))                                   # guard
    sl, sd = _m('cn_blued'), _m('cn_black')
    if silenced:
        turned(fr, 'x', (0, bore, z), [(4.8, 0.95), (16.5, 0.95)], sides=16)             # the suppressor
        turned(dk, 'x', (0, bore, z), [(16.5, 0.85), (muzzle, 0.85)], sides=16)
        turned(dk, 'x', (0, bore, z), [(muzzle - 0.01, 0.3), (muzzle, 0.3)], sides=10)
        box(fr, (15.4, bore + 0.9, z - 0.13), (15.75, eye - 0.03, z + 0.13))             # front post on the suppressor
        box(sl, (-3.6, top, z - 0.85), (4.8, 4.68, z + 0.85))                            # the bolt behind
        for x0 in [-3.3 + 0.4 * k for k in range(5)]:
            for side in (-1.0, 1.0):
                box(sd, (x0, top + 0.1, z + side * 0.85 - 0.04), (x0 + 0.16, 4.5, z + side * 0.85 + 0.04))
        _pair(sl, (-3.4, 4.68, z + 0.33), (-3.0, eye + 0.3, z + 0.7), 0.33)
    else:
        turned(sl, 'x', (0, bore, 0), [(9.2, 0.55), (10.6, 0.55)], sides=14)             # the barrel's end out of the slide
        turned(dk, 'x', (0, bore, 0), [(10.59, 0.28), (10.6, 0.28)], sides=10)
        box(sl, (-2.9, top, -0.85), (9.6, 5.8, 0.85))
        box(sl, (-2.6, 5.8, -0.55), (9.3, 6.1, 0.55))
        for x0 in [-2.5 + 0.4 * k for k in range(6)]:
            for side in (-1.0, 1.0):
                box(sd, (x0, 3.4, side * 0.85 - 0.04), (x0 + 0.16, 5.6, side * 0.85 + 0.04))
        box(sd, (2.4, 4.5, 0.82), (5.6, 5.75, 0.9))
        box(sl, (9.1, 6.1, -0.13), (9.4, eye - 0.03, 0.13))
        _pair(sl, (-2.4, 6.1, 0.33), (-1.8, eye + 0.3, 0.7), 0.33)
    body = [fr.shape(), pn.shape(), dk.shape()]                                         # (after the suppressor went on the frame)
    slide = [sl.shape(), sd.shape()]
    mg, mb = _m('cn_steel'), _m('cn_black')
    prism(mg, [(0.8, top - 0.4), (-1.3, -5.0), (-3.2, -5.0), (-1.2, top - 0.4)], z - 0.6, z + 0.6)
    box(mb, (-3.6, -5.6, z - 0.75), (-0.9, -5.0, z + 0.75))
    tr = _m('cn_steel')
    _trigger(tr, 2.9 if silenced else 3.1, top - 0.6, 0.6, z=z)
    parts = [('##nmBar', slide), ('##nmClip', [mg.shape(), mb.shape()]), ('##nmTrigger', [tr.shape()])]
    if not silenced:
        hm = _m('cn_steel')
        prism(hm, [(-1.6, 3.0), (-1.5, 4.4), (-2.2, 5.4), (-3.3, 5.6), (-3.8, 5.2), (-3.1, 4.7), (-2.5, 3.9), (-2.4, 3.0)], -0.3, 0.3)
        parts.append(('##nmHammer', [hm.shape()]))
    parts.append((None, body))
    base = 'WeapNVSilenced22Pistol' if silenced else 'WeapNV9mmPistol'
    return parts, _marks(base, (muzzle, bore, z), ((-25.578 if silenced else -25.2817), eye, z))


SHAPES = {'qlz87': qlz87, 'qsz92': qsz92, 'type81': type81, 'type79': type79,
          'm14': m14, 'type99l': type99l, 'type55': lambda: _bolt_rifle('type55'), 'arisaka': lambda: _bolt_rifle('arisaka'),
          'type99s': lambda: _bolt_rifle('type99s'), 'type4': type4, 'nambu': nambu, 'm2carbine': lambda: _carbine('m2carbine'),
          'model2': lambda: _carbine('model2'), 'ppsh': lambda: _smg('ppsh'), 'type100': lambda: _smg('type100'), 'm1919': m1919,
          'type56c': type56c, 'type64': lambda: _type64(False), 'type64s': lambda: _type64(True)}


def build(name):
    shown, base, fires, clip, weight, value, mass = GUNS[name]
    parts, marks = SHAPES[name]()
    if name not in UNSHADED:
        gunmake.bake_shade([sh for _n, ss in parts for sh in ss], seed=sum(name.encode()))
    nif = gunmake.build_gun('FOLab%s' % name.upper(), parts, marks, mass=mass, frames=BASE_NODES.get(base))
    mesh = 'meshes\\folab\\weapons\\%s.nif' % name
    files = {mesh: nif}
    for _n, ss in parts:
        for s in ss:
            key = s['tex'].split('\\')[-1][:-4]
            files[TEX % key], files[NORMAL % key] = texture_files(key)
    pts = [(s['p'][k], s['p'][k + 1], s['p'][k + 2]) for _n, ss in parts for s in ss for k in range(0, len(s['p']), 3)]
    bx = [int(math.floor(min(q[k] for q in pts))) for k in range(3)] + [int(math.ceil(max(q[k] for q in pts))) for k in range(3)]
    return {'nif': nif, 'files': files, 'mesh': mesh, 'box': bx, 'base': base, 'fires': fires, 'shown': shown,
            'parts': {n: ss for n, ss in parts}, 'marks': {n: t for n, t, _r in marks}}


# ---------- records ----------

def _game(gd, edid, tag):
    """The game's record of that editor ID: FalloutNV.esm's, else the DLC's that has it (the BAR is Dead Money's, the .45 Auto
    SMG Honest Hearts')."""
    found = [f for f, (_i, r) in gd.forms.items() if r.tag == tag and gd.edid(f) == edid]
    return min(found, key=lambda f: f >> 24)


def first_person(name, made):
    """The first-person model's record: a static naming the same model, as the game's 1stPerson statics do."""
    return {'type': 'STAT', 'flags': 0, 'src': '', 'subs': [
        {'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': 'FOLab1stPerson%s' % name.upper()},
        {'tag': 'OBND', 'label': 'Bounds', 'kind': 'struct', 'fields': [{'name': n, 'code': 'h', 'value': 0} for n in ('X1', 'Y1', 'Z1', 'X2', 'Y2', 'Z2')]},
        {'tag': 'MODL', 'label': 'Model', 'kind': 'z', 'value': made['mesh'][7:]}]}


# what the weapon takes from the gun whose rounds it fires: whole subrecords, and these of DNAM's numbers
FROM_FIRES = ('NAM0', 'REPL', 'ETYP', 'MOD2', 'INAM', 'SNAM', 'XNAM', 'TNAM', 'ICON', 'MICO', 'CRDT', 'VATS', 'VNAM')
DNAM_FROM_FIRES = ('Projectile', 'Skill', 'Min spread', 'Spread', 'Min range', 'Max range', 'Fire rate', 'Attack shots per second',
                   'Override action points', 'V.A.T.S. to-hit chance', 'Rumble left motor', 'Rumble right motor', 'Rumble duration',
                   'Rumble pattern', 'Rumble wavelength', 'Strength needed')
# what it has of neither: the ride-on gun's mods are its own
# (MOD3 is the scope's overlay: with mods gone it can never be fitted, and a weapon that has one shows no gun when aimed in nv-rs)
DROP = ('MODT', 'MODS', 'MOD3', 'MO3T', 'MO3S', 'MOD4', 'MO4T', 'MO4S', 'MWD1', 'MWD2', 'MWD3', 'MWD4', 'MWD5', 'MWD6', 'MWD7', 'WNM1', 'WNM2', 'WNM3', 'WNM4',
        'WNM5', 'WNM6', 'WNM7', 'WMI1', 'WMI2', 'WMI3', 'WMS1', 'WMS2', 'EITM', 'EAMT')
NO_MODS = {'Mod 1 effect': 0, 'Mod 2 effect': 0, 'Mod 3 effect': 0, 'Mod 1 value': 0.0, 'Mod 2 value': 0.0, 'Mod 3 value': 0.0,
           'Mod 1 value B': 0.0, 'Mod 2 value B': 0.0, 'Mod 3 value B': 0.0}


def weapon(gd, name, made, fp_key):
    """The weapon: the ride-on gun's record (its hold, reload and fire animations, its pick-up sounds), with the fire gun's
    rounds, projectile, sounds and numbers, this model, name, clip, weight and value, and no mods."""
    import recordio
    shown, base, fires, clip, weight, value, _mass = GUNS[name]
    rec = recordio.load(gd, _game(gd, base, 'WEAP'))
    other = recordio.load(gd, _game(gd, fires, 'WEAP'))
    rec['src'] = ''
    theirs = {}
    for s in other['subs']:
        theirs.setdefault(s['tag'], []).append(s)
    their_dnam = {f.get('name'): f.get('value') for f in theirs['DNAM'][0]['fields']}
    subs, taken = [], set()
    for s in rec['subs']:
        t = s['tag']
        if t in DROP and not (OVERRIDES.get(name, {}).get('scope') and t in ('MOD3', 'MO3T', 'MO3S')):
            continue
        if t in FROM_FIRES:
            if t not in taken:
                subs += [dict(q) for q in theirs.get(t, [])]
                taken.add(t)
            continue
        s = dict(s)
        if t == 'EDID':
            s['value'] = 'FOLabWeap%s' % name.upper()
        elif t == 'FULL':
            s['value'] = shown
        elif t == 'MODL':
            s['value'] = made['mesh'][7:]
        elif t == 'WNAM':
            s['value'] = fp_key
        elif t == 'OBND':
            s['fields'] = [dict(f, value=v) for f, v in zip(s['fields'], made['box'])]
        elif t == 'DATA':
            want = {'Value': value, 'Weight': weight, 'Clip size': clip,
                    'Damage': OVERRIDES.get(name, {}).get('damage', int(round({f.get('name'): f.get('value') for f in theirs['DATA'][0]['fields']}['Damage']
                                                                              * OVERRIDES.get(name, {}).get('boost', 1.0))))}
            s['fields'] = [dict(f, value=want.get(f.get('name'), f.get('value'))) for f in s['fields']]
        elif t == 'DNAM':
            s['fields'] = [dict(f, value=NO_MODS[f['name']] if f.get('name') in NO_MODS else their_dnam[f['name']] if f.get('name') in DNAM_FROM_FIRES else f.get('value'))
                           for f in s['fields']]
        subs.append(s)
    # (what the fire gun has that the ride-on gun hasn't, put after the model: its own order isn't the game's concern)
    for t in FROM_FIRES:
        if t not in taken and t in theirs:
            subs += [dict(q) for q in theirs[t]]
    if OVERRIDES.get(name, {}).get('ammo'):
        ammo = rounds_of(gd, OVERRIDES[name]['ammo'])
        subs = [dict(s, value=ammo) if s['tag'] == 'NAM0' else s for s in subs]
    rec['subs'] = subs
    return rec


def rounds_of(gd, edid):
    """The ammunition (a key) a game gun fires: as its NAM0 names it, most often a form list of the kinds it takes
    (AmmoList9mm: plain, +P, hollow point, hand load). Right for a weapon's NAM0; never put it in an inventory (ammo_item)."""
    import recordio
    return next(s['value'] for s in recordio.load(gd, _game(gd, edid, 'WEAP'))['subs'] if s['tag'] == 'NAM0')


def ammo_item(gd, key, pr=None):
    """What goes in a crate, an actor's inventory or a levelled list for ammo `key`: the AMMO itself, or a form list's first
    kind (its plain rounds). A list put in an inventory is a record of the wrong kind where the game wants an item: Waikiki
    had 18 such (crates, the Huang's guards and loot list), and nv-rs crashed in inventory code, 21 Nov 2026."""
    import recordio
    if not key:
        return key
    if isinstance(key, str) and key.startswith('+'):
        rec = pr.records.get(key) if pr else None
    else:
        f = gd.from_key(key) if isinstance(key, str) else key
        if gd.forms[f][1].tag != 'FLST':
            return key
        rec = recordio.load(gd, f)
    if not rec or rec.get('type') not in (None, 'FLST'):
        return key
    first = next((s['value'] for s in rec['subs'] if s['tag'] == 'LNAM'), None)
    return first or key


CRATE = 'VLootGunsFootlocker01Gen05'      # (a footlocker: no script, doesn't refill)


def test_crate(gd, edid, things):
    """TEST ONLY: a footlocker of the mod's own holding exactly `things` [(item key, count)], for a look at a gun in game;
    taken out again afterwards."""
    import recordio
    rec = recordio.load(gd, _game(gd, CRATE, 'CONT'))
    rec['src'] = ''
    one = next(s for s in rec['subs'] if s['tag'] == 'CNTO')
    subs, put = [], False
    for s in rec['subs']:
        if s['tag'] in ('MODT', 'CNTO', 'COED'):
            if s['tag'] == 'CNTO' and not put:
                subs += [dict(one, fields=[dict(f, value=ammo_item(gd, k) if f.get('name') == 'Item' else n if f.get('name') == 'Count' else f.get('value'))
                                           for f in one['fields']]) for k, n in things]
                put = True
            continue
        s = dict(s)
        if s['tag'] == 'EDID':
            s['value'] = edid
        elif s['tag'] == 'FULL':
            s['value'] = 'Footlocker'
        subs.append(s)
    rec['subs'] = subs
    return rec


def put_in(pr, gd, name):
    """The gun's files among the mod's own (written afresh) and its first-person static and weapon, one Undo. Returns
    (the weapon's key, what build made)."""
    import os
    import library
    made = build(name)
    root = library.assets_dir(pr)
    for rel, data in made['files'].items():
        full = os.path.join(root, rel)
        if not os.path.isfile(full) or open(full, 'rb').read() != data:
            library._put(root, rel, data)
    ops, key = gun_ops(pr, gd, name, made)
    pr.apply('Gun: ' + GUNS[name][0], ops)
    return key, made


# ---------- the Huang's (Waikiki) ----------

HUANG_GUNS = ('qsz92', 'type79', 'type81')
# the Huang's own stores (blades.py's containers, found by editor ID) that may hold one of their guns
HUANG_STORES = ('FOLabNVDuffleBagRandomLootHuang', 'FOLabFootlocker01HospitalHuang')
HUANG_NONE = 75                 # (chance in 100 a store holds no gun: they're rarer than the blades)
AMMO_NONE = 40
AMMO = {'qsz92': 12, 'type79': 20, 'type81': 15}       # (rounds found beside a gun's kind)


def _lvli(edid, none, entries):
    """A levelled item list of the mod's own: [(item key, count)], one picked (flag 1: from all levels, at or under)."""
    return {'type': 'LVLI', 'flags': 0, 'src': '', 'subs': [
        {'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': edid},
        {'tag': 'OBND', 'label': 'Bounds', 'kind': 'struct', 'fields': [{'name': n, 'code': 'h', 'value': 0} for n in ('X1', 'Y1', 'Z1', 'X2', 'Y2', 'Z2')]},
        {'tag': 'LVLD', 'label': 'Chance none', 'kind': 'struct', 'fields': [{'name': 'Percent', 'code': 'B', 'value': none}]},
        {'tag': 'LVLF', 'label': 'Flags', 'kind': 'struct', 'fields': [{'name': 'Flags', 'code': 'B', 'value': 1}]}]
        + [{'tag': 'LVLO', 'label': 'Entry', 'kind': 'struct', 'fields': [
            {'name': 'Level', 'code': 'h', 'value': 1}, {'pad': 'd703'}, {'name': 'Item', 'code': 'F', 'value': k},
            {'name': 'Count', 'code': 'h', 'value': n}, {'pad': 'd703'}]} for k, n in entries]}


def huang_ops(pr, gd, names=HUANG_GUNS):
    """Ops putting the guns in the mod and among the Huang's own stores, if they're the first ops applied: each gun's two
    records, a list of the guns (FOLabGunsHuang) and one of their rounds (FOLabGunsHuangAmmo), both added to each of
    `HUANG_STORES`. Returns (ops, {name: weapon key}, what build made {name: made}, report). The files are the caller's
    to write (made[name]['files'] among the mod's own)."""
    import copy
    have = {next((s.get('value') for s in r.get('subs', []) if s.get('tag') == 'EDID'), None) for r in pr.records.values() if isinstance(r, dict)}
    there = sorted(have & ({'FOLabWeap' + x.upper() for x in names} | {'FOLabGunsHuang', 'FOLabGunsHuangAmmo'}))
    if there:
        raise ValueError('in the mod already: ' + ', '.join(there))
    ops, keys, made = [], {}, {}
    n = pr.next_id
    for name in names:
        m = build(name)
        fp = '+%06X' % n
        ops += [{'op': 'record_new', 'record': first_person(name, m)},
                {'op': 'record_new', 'record': weapon(gd, name, m, fp), 'name': 'gun_' + name}]
        keys[name], made[name] = '+%06X' % (n + 1), m
        n += 2
    rounds = {}
    for name in names:
        r = ammo_item(gd, rounds_of(gd, OVERRIDES.get(name, {}).get('ammo', GUNS[name][2])))
        rounds[r] = max(rounds.get(r, 0), AMMO[name])
    guns_list, ammo_list = '+%06X' % n, '+%06X' % (n + 1)
    ops += [{'op': 'record_new', 'record': _lvli('FOLabGunsHuang', HUANG_NONE, [(keys[x], 1) for x in names])},
            {'op': 'record_new', 'record': _lvli('FOLabGunsHuangAmmo', AMMO_NONE, sorted(rounds.items()))}]
    stores = []
    for key, rec in pr.records.items():
        if not isinstance(rec, dict) or rec.get('type') != 'CONT':
            continue
        e = next((s.get('value') for s in rec.get('subs', []) if s.get('tag') == 'EDID'), None)
        if e not in HUANG_STORES:
            continue
        rec = copy.deepcopy(rec)
        if any(f.get('value') == guns_list for s in rec['subs'] if s['tag'] == 'CNTO' for f in s['fields']):
            continue
        one = next(s for s in rec['subs'] if s['tag'] == 'CNTO')
        last = max(i for i, s in enumerate(rec['subs']) if s['tag'] == 'CNTO')
        add = [dict(one, fields=[dict(f, value=k if f.get('name') == 'Item' else 1 if f.get('name') == 'Count' else f.get('value'))
                                 for f in one['fields']]) for k in (guns_list, ammo_list)]
        rec['subs'][last + 1:last + 1] = add
        ops.append({'op': 'record', 'key': key, 'record': rec})
        stores.append(e)
    return ops, keys, made, {'guns': {GUNS[x][0]: keys[x] for x in names}, 'lists': [guns_list, ammo_list], 'stores': stores,
                             'rounds': rounds}


def gun_ops(pr, gd, name, made):
    """The ops making the gun's two records, if they're the first ops applied: (ops, the weapon's key to be)."""
    fp_key = '+%06X' % pr.next_id
    return ([{'op': 'record_new', 'record': first_person(name, made)},
             {'op': 'record_new', 'record': weapon(gd, name, made, fp_key), 'name': 'gun_' + name}], '+%06X' % (pr.next_id + 1))
