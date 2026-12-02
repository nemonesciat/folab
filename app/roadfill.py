"""Fill the road (the user's yes, 26 Nov 2026, to the Workshop's "fill the road": the coast road from the Pink Pearl and Koko
Marina west to the Kahala is the quietest stretch, and a new player's first walk). Along it:

1. **Three roadside quests**, from decided lore only (`QUESTS`; their people, lines and every way through below):
   - **The Court's Strongbox** (by Niu): a court porter's cart smashed in a storm's wrack, the porter hurt, the court's
     strongbox in the road. Carry it to the Kahuna's Guard at the Royal Hawaiian; or patch him up (Medicine) and he walks it
     in; or take it from him (Intimidate, Dread Name) and sell it to the pirate trader at the Kahala, or keep it.
   - **The Catcher's Cart** (by Paiko): a catcher's cart with a broken wheel and a captive tied to it, before tribute day
     (decided: catchers take people for the tribute). Bluff (Speech: "the court wants this one"), buy the captive, frighten
     the catcher off (Intimidate, Dread Name, Captain's Kin), fix his wheel for him (Repair), fight, or walk on.
   - **Goods for the Kahala** (by Aina Haina): a trader whose handcart broke, his bundle for the pirates' trade ground at the
     Kahala (decided: the two sides trade there, nobody fights). Carry it (paid at the far end), haggle first (Barter), fix
     the handcart (Repair) so he goes himself, or refuse.
2. **Scenes and finds** between them (`KINDS`), each sense-checked as the start scenes were (`CLEAR`, `FLAT`): small camps,
   car wrecks, an abandoned checkpoint, a roadside shrine of stacked stones, lookout camps on a rise, caches; one find each,
   the game's own containers by the loot band of the road (`FINDS`). Plants on a scene's own ground cleared.
3. **Hints**: the island's people (People worth talking to's island pool) tell of some of the new caches, in the rumours'
   "Heard anything?", once each, the nearest map marker shown.

    plan(gd, pr)       {'rows', 'skipped', 'spots'}
    apply(pr, gd, P)   one Undo (VOICE)
    routes()           every way through
"""
import collections
import json
import math
import random
import re

import recordio

LABEL = 'The coast road filled: three roadside quests, scenes and finds'
START, END = 'Koko Marina', 'Kahala Reef'
STEP = 600.0                            # (along the road)
OFF = (900.0, 1200.0, 1600.0, 2100.0)   # (either side of it)
SPACING = 4500.0                        # (scenes apart, along the road)
QUEST_AT = {'cart': 0.22, 'strongbox': 0.5, 'goods': 0.78}
QUEST_OFF = (450.0, 600.0, 800.0)       # (a quest stands by the road: seen from it)
CLEAR = {'road': 700.0, 'door': 1000.0, 'named': 1200.0, 'trail': 700.0, 'climb': 800.0, 'building': 800.0, 'thing': 300.0}
QUEST_CLEAR = dict(CLEAR, road=300.0, thing=250.0)
CLIMB = ('ramp', 'lookout', 'shanty', 'tower', 'scaffold', 'ladder', 'stair')
TRAIL = ('signpost', 'hikingsign', 'rockcanyon13', 'rockcanyon12', 'rockcanyon06')
FLAT, FLAT_SMALL = 0.12, 0.22
RAIDER_CLEAR = 3000.0                   # (from a pirates' raiding camp's marker; a quest half as far again)
PEARL = (81920.0, -33792.0, 4000.0)
KEEP_OFF = [PEARL, (58432.0, -2494.0, 2500.0), (1160.0, -17824.0, 2500.0), (-8680.0, -9572.0, 2500.0), (-19072.0, -32384.0, 3500.0)]
# (the Pink Pearl's grounds; Kuliouou's First Place people; the catchers' group; the parley group; the Kahala's trade ground)

# a scene: [(editor ID, count, near, far, facing)]; the find is added by band
KINDS = {
    'camp': [('CampfireCrafting03', 1, 0, 0, 'any'), ('NVBedrollL', 1, 170, 210, 'in'), ('Barrel01', 1, 240, 340, 'any'),
             ('CrateGenericNV', 1, 220, 320, 'any'), ('dlc04lawnchair01', 1, 150, 190, 'in')],
    'wreck': [('Car03HulkBodyStatic|Car01HulkBodyStatic', 1, 0, 0, 'any'), ('Tire01Static', 2, 200, 300, 'any'), ('Barrel01', 1, 260, 340, 'any')],
    'checkpoint': [('JerseyBarricade01', 2, 160, 220, 'in'), ('SandbagStraight', 2, 230, 290, 'in'), ('Barrel01', 1, 140, 220, 'any'),
                   ('CrateGenericNV', 1, 200, 280, 'any')],
    'shrine': [('GraveLantern', 1, 0, 0, 'any'), ('FOLabIslandLavaRockC|FOLabIslandLavaRockA', 4, 95, 120, 'in'),
               ('NVCandlestick', 3, 45, 65, 'any'), ('v22Flower', 3, 130, 170, 'any')],
    'lookout': [('CampfireCrafting03', 1, 0, 0, 'any'), ('NVBedrollR', 1, 160, 200, 'in'), ('CrateGenericNV', 1, 200, 280, 'any'),
                ('CampLog01', 1, 140, 180, 'in')],
    'cache': [('NVBedrollL', 1, 60, 100, 'in'), ('CrateGenericNV', 1, 90, 140, 'any')],
}
QUEST_PROPS = {'strongbox': [('NVWoodCart', 1, 160, 200, 'any'), ('TreeWastelandHardwoodLog01', 1, 120, 160, 'any')],
               'cart': [('NVWoodCart', 1, 120, 160, 'any'), ('Tire01Static', 1, 200, 240, 'any')],
               'goods': [('NVWoodCart', 1, 130, 170, 'any'), ('CrateGenericNV', 1, 170, 220, 'any')]}
CYCLE = ['camp', 'wreck', 'cache', 'checkpoint', 'shrine', 'camp', 'lookout', 'wreck', 'cache']
FINDS = {0: ['NVDuffleBagRandomLoot', 'LootAmmoBoxGenericNV'], 1: ['Footlocker01HouseholdNV', 'LootAmmoBoxGenericNV'],
         2: ['LootAmmoBoxGenericLockNV', 'Footlocker01HouseholdNV']}
FIND_LOCK = {0: 0, 1: 25, 2: 50}
CLEAR_PLANTS = 420.0
RNG = 26


def _mod_key(pr, edid, tag=None):
    return next((k for k, r in pr.records.items() if (tag is None or r.get('type') == tag) and recordio.field(r, 'EDID') == edid), None)


def _markers(pr):
    out = {}
    for ck, c in pr.cells.items():
        for rk, r in (c.get('refs') or {}).items():
            m = r.get('marker')
            name = m.get('name') if isinstance(m, dict) else m
            if name and not r.get('removed') and r.get('p'):
                out.setdefault(str(name), (ck, rk, r.get('edid'), r['p']))
    return out


_PLANT = re.compile(r'^FOLab(Jungle|Mountain)|^FOLabPlant(?!ation)|tree(?!t)|palm|fern|shrub|taro|heliconia|banana|ficus|'
                    r'birch|sassafras|aloe|bamboo|^v22|grass|agave|yucca|cactus|hibiscus|fungus', re.I)
_NOT_PLANT = re.compile(r'street|plantation|wall|house|hut|shop|stall|sign|light|lamp|crate|fence', re.I)


def is_plant(edid):
    e = edid or ''
    return bool(_PLANT.search(e)) and not _NOT_PLANT.search(e)


class Lay:
    """What stands along the road, sorted into what a scene keeps clear of (the start scenes' rules), the land, and
    buildings' outlines."""

    def __init__(self, gd, pr, world, cells):
        import floatfit
        import indoors
        self.L = floatfit.Land(gd, pr, world)
        self.B = indoors.Buildings(gd, pr, world)
        self.pts = collections.defaultdict(list)
        self.plants = []
        grid = gd.grid(world)
        for xy in cells:
            c = grid.get(xy)
            if c is None:
                continue
            ck = gd.key(c)
            mine = (pr.cells.get(ck) or {}).get('refs') or {}
            for rk, base, p, s in indoors.placed(gd, pr, ck):
                bt, edid, model, ob = floatfit.base_info(gd, pr, base)
                e = (edid or '').lower()
                k = floatfit.kind(bt, edid, model, ob, float(s or 1))
                ch = mine.get(rk) or {}
                xy2 = (p[0], p[1])
                if k == 'road':
                    self.pts['road'].append(xy2)
                elif bt == 'DOOR':
                    self.pts['door'].append(xy2)
                elif 'mapmarker' in e or ch.get('edid') or ch.get('marker'):
                    self.pts['named'].append(xy2)
                elif any(w in e for w in TRAIL):
                    self.pts['trail'].append(xy2)
                elif any(w in e for w in CLIMB):
                    self.pts['climb'].append(xy2)
                elif k == 'building':
                    self.pts['building'].append(xy2)
                elif bt == 'STAT' and is_plant(edid):
                    self.plants.append((p[0], p[1], ck, rk))
                elif bt in ('STAT', 'MSTT', 'SCOL', 'ACTI', 'FURN', 'CONT', 'NPC_', 'CREA', 'LVLN', 'LVLC'):
                    self.pts['thing'].append(xy2)
        self.taken = []
        self.raiders = []                     # (hostile pirate camps: by their map markers, RAIDER_CLEAR)

    def by_building(self, x, y, r=600.0):
        if self.B.inside(x, y):
            return True
        for k in range(8):
            a = k * math.pi / 4
            if self.B.inside(x + math.cos(a) * r, y + math.sin(a) * r) or self.B.inside(x + math.cos(a) * r / 2, y + math.sin(a) * r / 2):
                return True
        return False

    def clearance(self, x, y, clear=CLEAR):
        for kx, ky, kr in KEEP_OFF + self.raiders:
            if math.hypot(x - kx, y - ky) < (kr if clear is CLEAR else kr * 1.5):
                return -1, 'keep off'
        if self.by_building(x, y):
            return -1, 'building'
        for tx, ty in self.taken:
            if math.hypot(tx - x, ty - y) < 1500:
                return -1, 'taken'
        worst = 1e9
        for k, lst in self.pts.items():
            for a, b in lst:
                d = math.hypot(a - x, b - y)
                if d < clear[k]:
                    return -1, k
                worst = min(worst, d - clear[k])
        return worst, None

    def slope(self, x, y, r=300.0):
        g0 = self.L.at(x, y)
        hs = [self.L.at(x + dx, y + dy) for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r))]
        if g0 is None or any(h is None for h in hs):
            return 9.0
        return max(abs(h - g0) for h in hs) / r

    def dry(self, x, y):
        g, w = self.L.at(x, y), self.L.water(x, y)
        return g is not None and (w is None or g > w + 24)


def road_way(road, start, end):
    """The road pieces from near `start` to near `end` in order: waikikilife.way's shortest walk over pieces that touch
    (gaps cost more), over every piece placed (the source plugin's too, not only the mod's)."""
    import heapq
    pts = list(road)
    grid = collections.defaultdict(list)
    for n, (x, y) in enumerate(pts):
        grid[(int(x // 2000), int(y // 2000))].append(n)
    near = lambda q: min(range(len(pts)), key=lambda n: (pts[n][0] - q[0]) ** 2 + (pts[n][1] - q[1]) ** 2)
    a, b = near(start), near(end)
    dist, prev, todo = {a: 0.0}, {}, [(0.0, a)]
    while todo:
        d, n = heapq.heappop(todo)
        if n == b:
            break
        if d > dist.get(n, 1e18):
            continue
        x, y = pts[n]
        gx, gy = int(x // 2000), int(y // 2000)
        for ix in range(gx - 2, gx + 3):
            for iy in range(gy - 2, gy + 3):
                for m in grid.get((ix, iy), ()):
                    s = math.hypot(pts[m][0] - x, pts[m][1] - y)
                    if s > 4000 or m == n:
                        continue
                    nd = d + (s if s < 1400 else s * 4)
                    if nd < dist.get(m, 1e18):
                        dist[m], prev[m] = nd, n
                        heapq.heappush(todo, (nd, m))
    if b not in dist:
        raise ValueError('no road from %s to %s' % (start, end))
    out, n = [b], b
    while n != a:
        n = prev[n]
        out.append(n)
    return [pts[n] for n in reversed(out)]


def plan(gd, pr):
    import waikikilife
    rows, skipped, S = [], [], {}
    M = _markers(pr)
    for n in (START, END):
        if n not in M:
            skipped.append('no map marker %s' % n)
    if skipped:
        return {'rows': rows, 'skipped': skipped, 'spots': S}
    world = next(x for x in gd.worlds() if gd.edid(x) == 'FOLabWaikiki')
    S['world'] = gd.key(world)
    (ax, ay), (bx, by) = M[START][3][:2], M[END][3][:2]
    cells = {(cx, cy) for cx in range(int(min(ax, bx) // 4096) - 2, int(max(ax, bx) // 4096) + 3)
             for cy in range(int(min(ay, by) // 4096) - 3, int(max(ay, by) // 4096) + 6)}
    lay = Lay(gd, pr, world, cells)
    lay.raiders = [(p[0], p[1], RAIDER_CLEAR) for n, (_c, _r, _e, p) in M.items() if 'Raider Camp' in n]
    pts = road_way(lay.pts['road'], (ax, ay), (bx, by))
    way = waikikilife.Way(pts)
    rows.append({'road long': round(way.long), 'pieces': len(pts)})

    def at(share):
        d = share * way.long
        n = next(i for i, a in enumerate(way.at) if a >= d)
        (x0, y0), (x1, y1) = pts[max(0, n - 1)], pts[min(len(pts) - 1, n + 1)]
        L = math.hypot(x1 - x0, y1 - y0) or 1.0
        return pts[n], (-(y1 - y0) / L, (x1 - x0) / L)
    # the quests: by the road at their shares, nudged along it until a spot passes
    S['quests'] = {}
    for q, share in QUEST_AT.items():
        got = None
        for dshare in (0, 0.02, -0.02, 0.04, -0.04, 0.06, -0.06, 0.08, -0.08):
            (x, y), (nx, ny) = at(share + dshare)
            for off in QUEST_OFF:
                for side in (1, -1):
                    px, py = x + nx * off * side, y + ny * off * side
                    if not lay.dry(px, py) or lay.slope(px, py, 250.0) > FLAT:
                        continue
                    cl, why = lay.clearance(px, py, QUEST_CLEAR)
                    if cl >= 0:
                        got = (px, py, math.atan2(x - px, y - py))
                        break
                if got:
                    break
            if got:
                break
        if not got:
            skipped.append('no spot for %s near %.2f along the road' % (q, share))
            continue
        lay.taken.append(got[:2])
        S['quests'][q] = {'world': (got[0], got[1], lay.L.at(got[0], got[1])), 'rz': got[2]}
        rows.append({'quest': q, 'p': [round(got[0]), round(got[1])], 'along': share})
    for q, s in S['quests'].items():
        lay.taken.append(s['world'][:2])
    # the scenes: along the road every STEP, either side, the next kind in CYCLE that fits the ground
    import lootplace
    scenes, last, k = [], -1e9, 0
    d = 1500.0
    while d < way.long - 1500.0:
        if d - last < SPACING:
            d += STEP
            continue
        n = next(i for i, a in enumerate(way.at) if a >= d)
        (x0, y0), (x1, y1) = pts[max(0, n - 1)], pts[min(len(pts) - 1, n + 1)]
        L = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        x, y = pts[n]
        best = None
        for off in OFF:
            for side in (1, -1):
                px, py = x + nx * off * side, y + ny * off * side
                if not lay.dry(px, py):
                    continue
                s300, s150 = lay.slope(px, py), lay.slope(px, py, 150.0)
                small = s300 > FLAT
                if small and s150 > FLAT_SMALL:
                    continue
                cl, why = lay.clearance(px, py)
                if cl < 0:
                    continue
                if best is None or (best[3] and not small) or (best[3] == small and cl > best[0]):
                    best = (cl, px, py, small)
        if best:
            cl, px, py, small = best
            kind = 'cache' if small else CYCLE[k % len(CYCLE)]
            if not small:
                k += 1
            band = min(2, int(d / way.long * 3))
            scenes.append({'kind': kind, 'p': (px, py, lay.L.at(px, py)), 'along': round(d / way.long, 3), 'band': band, 'clear': round(cl)})
            lay.taken.append((px, py))
            last = d
        d += STEP
    S['scenes'] = scenes
    S['lay'] = lay
    S['pts'] = pts
    for s in scenes:
        rows.append({'scene': s['kind'], 'p': [round(v) for v in s['p'][:2]], 'along': s['along'], 'band': s['band'], 'clear': s['clear']})
    del lootplace
    return {'rows': rows, 'skipped': skipped, 'spots': S}


# ---------- the three quests ----------

QUESTS = {'strongbox': 'FOLabRoadCourtBox', 'cart': 'FOLabRoadCart', 'goods': 'FOLabRoadGoods'}
NAMES = {'strongbox': "The Court's Strongbox", 'cart': "The Catcher's Cart", 'goods': 'Goods for the Kahala'}
VOICE = list(QUESTS.values()) + ['FOLabRoadHints']
VOICE_ONLY = None
REUSE_FROM = r'D:\FOLab-held\home16'     # (the rehearsal's FOLab home: its takes, by line words, onto these lines)
HINTS_Q = 'FOLabRoadHints'
# who: key -> (editor ID, name, sex, wears, faction editor ID, package)
PEOPLE = {
    'porter': ('FOLabRoadPorter', 'Walter Ching', 'M', ('OutfitPrewarCasualwear',), 'FOLabKahunaCourtFaction', 'DefaultStayAtEditorLocation'),
    'catcher': ('FOLabRoadCatcher', 'Rory Kekona', 'M', ('ArmorLeather', 'Weap10mmPistol'), 'FOLabCatchersFaction', 'DefaultStayAtEditorLocation'),
    'captive': ('FOLabRoadCaptive', 'Noelani Pua', 'F', ('OutfitWastelandWanderer|OutfitPrewarCasualwear',), '', 'DefaultStayAtEditorLocation'),
    'trader': ('FOLabRoadTrader', 'Benny Oshiro', 'M', ('OutfitMerc02|OutfitPrewarCasualwear',), '', 'DefaultSandboxEditorLocation256'),
}
# the face pools tried first for each (a name and a face that go together: Ching and Oshiro, Kekona and Pua)
LOOKS = {'porter': ('Asian', 'Hispanic', 'Caucasian', 'AfricanAmerican'), 'catcher': ('Hispanic', 'Asian', 'AfricanAmerican', 'Caucasian'),
         'captive': ('Hispanic', 'Asian', 'AfricanAmerican', 'Caucasian'), 'trader': ('Asian', 'Hispanic', 'Caucasian', 'AfricanAmerican')}
GUARD, KAHALA_TRADER = 'FOLabKahunaGuard01', 'FOLabPirateTraderKahala'
BOX_ITEM, BUNDLE_ITEM = 'FOLabRoadCourtStrongbox', 'FOLabRoadTradersBundle'
KALA, CELL, MEAL = 'Caps001', 'AmmoSmallEnergyCell', 'FOLabGrilledReefFish'
MEDIC, REPAIR, TALK, THREAT, BARTER = 40, 40, 45, 50, 40
PAY = {'deliver': 40, 'patch': 15, 'sell': 60, 'wheel': 20, 'buy': 50, 'buy_barter': 35, 'carry': 20, 'carry_first': 10, 'axle': 15}
TALK_G, THREAT_G = 'FOLabTraitTalk', 'FOLabTraitThreat'
TRAITS = {'dread': 'FOLabTraitDreadName', 'kin': 'FOLabTraitCaptainsKin', 'boats': 'FOLabTraitRaisedOnTheBoats'}
REPS, NAME_Q = {'court': 'FOLabRepCourt', 'pirates': 'FOLabRepPirates'}, 'FOLabNameOnWater'
HINT_CACHES = 4                         # (new caches the island's people tell of)

W = {
    # the court's strongbox
    'p_hi': "Over here! The storm put a tree through the court's cart, and my leg under it. That box is the court's, for the Royal Hawaiian.",
    'p_wait': "The Royal Hawaiian. The Kahuna's Guard. Please.",
    'p_done': "The court won't forget the road, friend. Mind the storms.",
    'p_robbed': "You. The court will hear what you did.",
    'carry': "I'll carry it to the court.",
    'carry_r': "Give it to the Kahuna's Guard at the Royal Hawaiian. Tell them the road porter sent you.",
    'patch': "Let me see that leg.",
    'patch_yes': "That'll hold. I can walk it in myself now. Here, for your trouble.",
    'patch_no': "You'd only make it worse. Carry it, or leave me be.",
    'take': "Hand it over. It's mine now.",
    'take_yes': "Take it! Take it. The court will hear of this.",
    'take_no': "You'll have to kill me for it, and the court will know who did.",
    'leave': "Not my problem.",
    'leave_r': "Then the pirates will have it by nightfall.",
    'deliver': "The road porter sent the court's strongbox.",
    'deliver_r': "The porter's box, and still shut. The court thanks you. Here.",
    'sell': "I've got a court strongbox. Still shut.",
    'sell_r': "The court's own box? Sixty cells, and nobody asks where it came from.",
    # the catcher's cart
    'c_hi': "Keep walking. Wheel's off, that's all. Nothing to see.",
    'c_kin': "A captain's people, out here? I didn't know they were yours. Take them. I want no trouble with the court.",
    'c_done': "Road's clear. Move along.",
    'who': "Who's tied to your cart?",
    'who_r': "Tribute. Before tribute day the court wants its count, and I bring it in. That's the work.",
    'wheel': "I can fix that wheel.",
    'wheel_yes': "Huh. You're handy. Twenty kala, and we're on our way.",
    'wheel_no': "You'll only break it worse. Leave it.",
    'bluff': "The court wants this one back. A mistake was made.",
    'bluff_yes': "Is that right. Fine. Take them. I'll find another before tribute day.",
    'bluff_no': "Show me the court's word, or walk on.",
    'buy': "I'll buy the captive.",
    'buy_yes': "Fifty kala. Done. Take them.",
    'buy_no': "Fifty kala. You haven't got it.",
    'haggle': "Fifty for one tired fisher? Thirty five.",
    'haggle_yes': "Thirty five. Fine. Take them.",
    'haggle_no': "Fifty. The court pays more than that.",
    'threat': "Cut them loose and run.",
    'threat_yes': "All right! All right. They're yours. I'm going.",
    'threat_no': "You? I bring in men twice your size.",
    'fight': "Let them go, or I'll make you.",
    'fight_r': "Try it.",
    'x_held': "Please. He's taking me in for the tribute. I was only fishing.",
    'x_free': "You got me loose. I'm going home to Kuliouou. My uncle kept a stash off this road. Here, I'll mark it for you.",
    'x_home': "Thank you. I'm going home.",
    # goods for the Kahala
    't_hi': "My handcart's axle went. The bundle's for the trade ground at the Kahala. I can't carry it and the cart both.",
    't_wait': "The Kahala. The pirate trader there. He'll pay you the carrying.",
    't_done': "Rolling again, thanks to you.",
    'bring': "I'll carry it to the Kahala.",
    'bring_r': "Give it to the pirate trader at the Kahala. He'll pay you for the carrying.",
    'first': "Pay me something now, and I'll carry it.",
    'first_yes': "Fair. Ten now, and he'll pay you the rest.",
    'first_no': "Paid on delivery. That's how it's done.",
    'axle': "I'll fix your axle.",
    'axle_yes': "There. She rolls. Here, and thanks. I'll take it myself.",
    'axle_no': "No, you'll strip it. Leave it be.",
    'refuse': "Carry your own goods.",
    'refuse_r': "Then I'll sit here till someone kinder comes.",
    'bundle': "A bundle from the road, from a trader with a broken cart.",
    'bundle_r': "About time. Here's the carrying.",
}
TOPICS = {'carry': 'strongbox', 'patch': 'strongbox', 'take': 'strongbox', 'leave': 'strongbox', 'deliver': 'strongbox', 'sell': 'strongbox',
          'who': 'cart', 'wheel': 'cart', 'bluff': 'cart', 'buy': 'cart', 'haggle': 'cart', 'threat': 'cart', 'fight': 'cart',
          'bring': 'goods', 'first': 'goods', 'axle': 'goods', 'refuse': 'goods', 'bundle': 'goods'}
TOP = ('deliver', 'sell', 'bundle')            # (asked of the guard and the Kahala trader in any talk)


def topic_edid(t):
    return 'FOLabRoadTopic' + t.capitalize()


def lines_spec():
    """[(who, topic, words, conds, end, skill, choices, goodbye)]. Conditions: ('q', which, var, op, v), ('perk', t, 1),
    ('glob', g, op, v), ('skill', s, op, v), ('items', item, op, v)."""
    L = []
    line = lambda who, topic, words, conds=(), end='', skill=None, choices=(), bye=False: L.append((who, topic, words, list(conds), end, skill, list(choices), bye))
    Q = QUESTS
    qv = lambda w, var, op, v: ('q', w, var, op, v)
    setv = lambda w, var, v=1: 'set %s.%s to %s' % (Q[w], var, v)
    add = lambda it, n: 'player.AddItem %s %d' % (it, n)
    rem = lambda it, n: 'player.RemoveItem %s %d' % (it, n)
    # the strongbox
    open_ = qv('strongbox', 'done', '==', 0)
    line('porter', 'G', 'p_done', [qv('strongbox', 'done', '>=', 1), qv('strongbox', 'taken', '==', 0)])
    line('porter', 'G', 'p_robbed', [qv('strongbox', 'taken', '==', 1)])
    line('porter', 'G', 'p_wait', [qv('strongbox', 'carrying', '==', 1)])
    line('porter', 'G', 'p_hi', [open_], setv('strongbox', 'met'), None, ['carry', 'patch', 'take', 'leave'])
    line('porter', 'carry', 'carry_r', [open_, qv('strongbox', 'carrying', '==', 0)], '%s\n%s' % (add(BOX_ITEM, 1), setv('strongbox', 'carrying')))
    line('porter', 'patch', 'patch_yes', [open_, ('skill', 'Medicine', '>=', MEDIC)], '%s\n%s' % (add(KALA, PAY['patch']), setv('strongbox', 'done', 2)), 'Medicine')
    line('porter', 'patch', 'patch_no', [open_], '', 'Medicine', ['carry', 'take', 'leave'])
    take = '%s\n%s\n%s' % (add(BOX_ITEM, 1), setv('strongbox', 'taken'), setv('strongbox', 'carrying'))
    line('porter', 'take', 'take_yes', [open_, ('perk', 'dread', 1)], take, 'Speech', [], True)
    line('porter', 'take', 'take_yes', [open_, ('glob', THREAT_G, '>=', THREAT)], take, 'Speech', [], True)
    line('porter', 'take', 'take_no', [open_], '', 'Speech', ['carry', 'patch', 'leave'])
    line('porter', 'leave', 'leave_r', [], '', None, [], True)
    have_box = ('items', BOX_ITEM, '>=', 1)
    line('guard', 'deliver', 'deliver_r', [open_, have_box], '%s\n%s\n%s' % (rem(BOX_ITEM, 1), add(KALA, PAY['deliver']), setv('strongbox', 'done', 1)))
    line('trader_k', 'sell', 'sell_r', [open_, have_box], '%s\n%s\n%s' % (rem(BOX_ITEM, 1), add(CELL, PAY['sell']), setv('strongbox', 'done', 3)))
    # the catcher's cart
    held = qv('cart', 'freed', '==', 0)
    line('catcher', 'G', 'c_done', [qv('cart', 'freed', '!=', 0)])
    line('catcher', 'G', 'c_kin', [held, ('perk', 'kin', 1)], setv('cart', 'freed', 3), None, [], True)
    line('catcher', 'G', 'c_hi', [held], setv('cart', 'met'), None, ['who', 'wheel', 'bluff', 'buy', 'threat', 'fight'])
    line('catcher', 'who', 'who_r', [held], '', None, ['wheel', 'bluff', 'buy', 'threat', 'fight'])
    line('catcher', 'wheel', 'wheel_yes', [held, ('skill', 'Repair', '>=', REPAIR)], '%s\n%s' % (add(KALA, PAY['wheel']), setv('cart', 'freed', -1)), 'Repair', [], True)
    line('catcher', 'wheel', 'wheel_no', [held], '', 'Repair', ['bluff', 'buy', 'threat'])
    line('catcher', 'bluff', 'bluff_yes', [held, ('glob', TALK_G, '>=', TALK)], setv('cart', 'freed', 1), 'Speech', [], True)
    line('catcher', 'bluff', 'bluff_no', [held], '', 'Speech', ['buy', 'threat', 'fight'])
    line('catcher', 'buy', 'buy_yes', [held, ('items', KALA, '>=', PAY['buy'])], '%s\n%s' % (rem(KALA, PAY['buy']), setv('cart', 'freed', 2)), None, [], True)
    line('catcher', 'buy', 'buy_no', [held], '', None, ['haggle', 'bluff', 'threat'])
    line('catcher', 'haggle', 'haggle_yes', [held, ('skill', 'Barter', '>=', BARTER), ('items', KALA, '>=', PAY['buy_barter'])],
         '%s\n%s' % (rem(KALA, PAY['buy_barter']), setv('cart', 'freed', 2)), 'Barter', [], True)
    line('catcher', 'haggle', 'haggle_no', [held], '', 'Barter', ['bluff', 'threat'])
    line('catcher', 'threat', 'threat_yes', [held, ('perk', 'dread', 1)], setv('cart', 'freed', 3), 'Speech', [], True)
    line('catcher', 'threat', 'threat_yes', [held, ('glob', THREAT_G, '>=', THREAT + 5)], setv('cart', 'freed', 3), 'Speech', [], True)
    line('catcher', 'threat', 'threat_no', [held], '', 'Speech', ['fight', 'buy'])
    line('catcher', 'fight', 'fight_r', [held], '%s\n%s.StartCombat player' % (setv('cart', 'fought'), REF['catcher']), None, [], True)
    line('captive', 'G', 'x_home', [qv('cart', 'told', '==', 1)])
    line('captive', 'G', 'x_free', [qv('cart', 'freed', '>', 0)], '%s\nShowMap {cart_cache}' % setv('cart', 'told'))
    line('captive', 'G', 'x_held', [held])
    # goods for the Kahala
    shut = qv('goods', 'done', '==', 0)
    line('trader', 'G', 't_done', [qv('goods', 'done', '>=', 1)])
    line('trader', 'G', 't_wait', [qv('goods', 'carrying', '==', 1)])
    line('trader', 'G', 't_hi', [shut], setv('goods', 'met'), None, ['bring', 'first', 'axle', 'refuse'])
    bring = '%s\n%s' % (add(BUNDLE_ITEM, 1), setv('goods', 'carrying'))
    line('trader', 'bring', 'bring_r', [shut, qv('goods', 'carrying', '==', 0)], bring)
    line('trader', 'first', 'first_yes', [shut, qv('goods', 'carrying', '==', 0), ('skill', 'Barter', '>=', BARTER)],
         '%s\n%s\n%s' % (add(KALA, PAY['carry_first']), bring, setv('goods', 'paid')), 'Barter')
    line('trader', 'first', 'first_no', [shut], '', 'Barter', ['bring', 'axle', 'refuse'])
    line('trader', 'axle', 'axle_yes', [shut, qv('goods', 'carrying', '==', 0), ('skill', 'Repair', '>=', REPAIR)],
         '%s\n%s' % (add(KALA, PAY['axle']), setv('goods', 'done', 2)), 'Repair')
    line('trader', 'axle', 'axle_no', [shut], '', 'Repair', ['bring', 'refuse'])
    line('trader', 'refuse', 'refuse_r', [], '', None, [], True)
    line('trader_k', 'bundle', 'bundle_r', [shut, ('items', BUNDLE_ITEM, '>=', 1), qv('goods', 'paid', '==', 1)],
         '%s\n%s\n%s' % (rem(BUNDLE_ITEM, 1), add(CELL, PAY['carry'] - PAY['carry_first']), setv('goods', 'done', 1)))
    line('trader_k', 'bundle', 'bundle_r', [shut, ('items', BUNDLE_ITEM, '>=', 1)],
         '%s\n%s\n%s' % (rem(BUNDLE_ITEM, 1), add(CELL, PAY['carry']), setv('goods', 'done', 1)))
    return L


REF = {'porter': 'FOLabRoadPorterREF', 'catcher': 'FOLabRoadCatcherREF', 'captive': 'FOLabRoadCaptiveREF', 'trader': 'FOLabRoadTraderREF',
       'captive_gone': None}


def scripts():
    """{which: source}: each quest's script moves its stages from its variables."""
    Q = QUESTS
    s = {}
    s['strongbox'] = '\n'.join([
        'scn FOLabRoadCourtBoxScript', 'short met', 'short carrying', 'short taken', 'short done', 'short staged', '',
        'Begin GameMode',
        '\tif met == 1', '\t\tif GetStage %s < 10' % Q['strongbox'], '\t\t\tSetStage %s 10' % Q['strongbox'], '\t\tendif', '\tendif',
        '\tif carrying == 1', '\t\tif GetStage %s < 20' % Q['strongbox'], '\t\t\tif taken == 1', '\t\t\t\tSetStage %s 22' % Q['strongbox'],
        '\t\t\telse', '\t\t\t\tSetStage %s 20' % Q['strongbox'], '\t\t\tendif', '\t\tendif', '\tendif',
        '\tif done > 0', '\t\tif staged == 0', '\t\t\tset staged to 1', '\t\t\tif done == 1', '\t\t\t\tSetStage %s 100' % Q['strongbox'],
        '\t\t\telseif done == 2', '\t\t\t\tSetStage %s 102' % Q['strongbox'], '\t\t\telse', '\t\t\t\tSetStage %s 104' % Q['strongbox'], '\t\t\tendif',
        '\t\tendif', '\tendif', 'End', ''])
    s['cart'] = '\n'.join([
        'scn FOLabRoadCartScript', 'short met', 'short freed', 'short fought', 'short told', 'short staged', 'short gone', '',
        'Begin GameMode',
        '\tif met == 1', '\t\tif GetStage %s < 10' % Q['cart'], '\t\t\tSetStage %s 10' % Q['cart'], '\t\tendif', '\tendif',
        # (fought: the catcher down frees the captive)
        '\tif fought == 1', '\t\tif freed == 0', '\t\t\tif %s.GetDead == 1' % REF['catcher'], '\t\t\t\tset freed to 4', '\t\t\tendif', '\t\tendif', '\tendif',
        '\tif freed != 0', '\t\tif staged == 0', '\t\t\tset staged to 1',
        '\t\t\tif freed == -1', '\t\t\t\tSetStage %s 30' % Q['cart'], '\t\t\telseif freed == 4', '\t\t\t\tSetStage %s 24' % Q['cart'],
        '\t\t\telseif freed == 3', '\t\t\t\tSetStage %s 22' % Q['cart'], '\t\t\telse', '\t\t\t\tSetStage %s 20' % Q['cart'], '\t\t\tendif',
        '\t\tendif', '\tendif',
        # (once you're off, the catcher and his cart or the freed captive go on their way)
        '\tif staged == 1', '\t\tif gone == 0', '\t\t\tif player.GetDistance %s > 6000' % REF['captive'], '\t\t\t\tset gone to 1',
        '\t\t\t\tif freed == -1', '\t\t\t\t\t%s.Disable' % REF['captive'], '\t\t\t\tendif',
        '\t\t\t\tif %s.GetDead == 0' % REF['catcher'], '\t\t\t\t\t%s.Disable' % REF['catcher'], '\t\t\t\tendif',
        '\t\t\t\tif freed > 0', '\t\t\t\t\t%s.Disable' % REF['captive'], '\t\t\t\tendif', '\t\t\tendif', '\t\tendif', '\tendif',
        'End', ''])
    s['goods'] = '\n'.join([
        'scn FOLabRoadGoodsScript', 'short met', 'short carrying', 'short paid', 'short done', 'short staged', '',
        'Begin GameMode',
        '\tif met == 1', '\t\tif GetStage %s < 10' % Q['goods'], '\t\t\tSetStage %s 10' % Q['goods'], '\t\tendif', '\tendif',
        '\tif carrying == 1', '\t\tif GetStage %s < 20' % Q['goods'], '\t\t\tSetStage %s 20' % Q['goods'], '\t\tendif', '\tendif',
        '\tif done > 0', '\t\tif staged == 0', '\t\t\tset staged to 1', '\t\t\tif done == 1', '\t\t\t\tSetStage %s 100' % Q['goods'],
        '\t\t\telse', '\t\t\t\tSetStage %s 102' % Q['goods'], '\t\t\tendif', '\t\tendif', '\tendif',
        'End', ''])
    return s


def _stage(n, log, src=''):
    return {'index': n, 'entries': [{'flags': {}, 'conditions': [], 'next': '', 'log': log, 'script': {'source': src, 'parts': None}}]}


def quests_plain(keys, skeys, targets, have):
    fame = lambda side, n: ('AddReputation %s 1 %d\n' % (REPS[side], n)) if have.get(side) else ''
    infamy = lambda side, n: ('AddReputation %s 0 %d\n' % (REPS[side], n)) if have.get(side) else ''
    bump = lambda side, n: ('set %s.%s to %s.%s %s %d\n' % (NAME_Q, side, NAME_Q, side, '+' if n >= 0 else '-', abs(n))) if have.get('names') else ''
    Q = QUESTS
    obj = lambda w, n, on=1: 'SetObjectiveDisplayed %s %d %d\n' % (Q[w], n, on)
    done = lambda w, n: 'SetObjectiveCompleted %s %d 1\n' % (Q[w], n)
    fin = lambda w: 'CompleteQuest %s\n' % Q[w]
    tgt = lambda n: [{'target': targets[n], 'flags': 0, 'conditions': []}] if targets.get(n) else []
    st = {
        'strongbox': [_stage(10, "A court porter on the coast road, his leg under a fallen tree after the storm, asked for the court's strongbox to reach the Royal Hawaiian."),
                      _stage(20, "I'm carrying the court's strongbox to the Kahuna's Guard at the Royal Hawaiian.", obj('strongbox', 10)),
                      _stage(22, "I took the court's strongbox from the porter. The court will hear of it.", obj('strongbox', 10) + infamy('court', 1) + bump('court', -5)),
                      _stage(100, "I gave the court's strongbox to the Kahuna's Guard, still shut. The court paid me.", done('strongbox', 10) + fame('court', 1) + bump('court', 5) + fin('strongbox')),
                      _stage(102, "I patched up the porter's leg. He's walking the strongbox in himself.", fame('court', 1) + fin('strongbox')),
                      _stage(104, "I sold the court's strongbox to the pirate trader at the Kahala, unopened.", obj('strongbox', 10, 0) + fame('pirates', 1) + infamy('court', 1) + fin('strongbox'))],
        'cart': [_stage(10, "A catcher's cart lost a wheel on the coast road. Tied to it is someone he's bringing in for the tribute."),
                 _stage(20, "The catcher let his captive go, talked round or paid. She's going home to Kuliouou.", fin('cart')),
                 _stage(22, "I frightened the catcher off. His captive is going home to Kuliouou.", fin('cart')),
                 _stage(24, "I killed the court's catcher to free his captive. The court will want to know who.", infamy('court', 1) + bump('court', -5) + fin('cart')),
                 _stage(30, "I fixed the catcher's wheel. He took his captive on to the tribute.", fin('cart'))],
        'goods': [_stage(10, "A trader on the coast road broke his handcart's axle. His bundle is for the pirates' trade ground at the Kahala."),
                  _stage(20, "I'm carrying the trader's bundle to the pirate trader at the Kahala.", obj('goods', 10)),
                  _stage(100, "I carried the trader's bundle to the Kahala and was paid for it.", done('goods', 10) + fame('pirates', 1) + bump('pirates', 3) + fin('goods')),
                  _stage(102, "I fixed the trader's axle. He's taking his goods to the Kahala himself.", fin('goods'))],
    }
    objectives = {'strongbox': [{'index': 10, 'text': "Take the court's strongbox to the Kahuna's Guard at the Royal Hawaiian", 'targets': tgt('guard')}],
                  'cart': [], 'goods': [{'index': 10, 'text': "Take the trader's bundle to the pirate trader at the Kahala", 'targets': tgt('trader_k')}]}
    return {w: {'edid': Q[w], 'name': NAMES[w], 'script': skeys[w], 'flags': {'start_enabled': True}, 'priority': 55, 'delay': 1.0,
                'stages': st[w], 'objectives': objectives[w], 'conditions': []} for w in Q}


# ---------- the hints: the island's people tell of some of the new caches ----------

HINT_WORDS = [
    "Somebody left a stash off the coast road past Niu, by the old camp. Nobody's been back for it.",
    "Out on the coast road toward the Kahala there's a wrecked car with something stashed by it. Pirates missed it.",
    "There's a roadside shrine on the way to the Kahala. People leave things there. Some leave more than flowers.",
    "Past the old checkpoint on the coast road, somebody's bag is still lying there. Or it was last week.",
]


# ---------- the step ----------

def _cond(fn, op, value, p1=0, p2=0, run=0, orr=False):
    op = '=' if op == '==' else op
    return {'or': orr, 'use_target': False, 'op': op, 'fn': fn, 'p1': p1, 'p2': p2, 'run': run, 'ref': '', 'value': float(value)}


def _bases(gd, pr, names):
    out = {}
    for k, r in pr.records.items():                 # (the mod's own pieces: islandset's lava stones)
        e = recordio.field(r, 'EDID') if r.get('type') == 'STAT' else None
        if e and e in names:
            out.setdefault(e, k)
    for f, (i, r) in gd.forms.items():
        if (f >> 24) == 0 and r.tag not in ('REFR', 'ACHR', 'NAVM', 'LAND', 'CELL', 'INFO', 'DIAL', 'QUST', 'SCPT'):
            e = gd.edid(f)
            if e in names:
                out.setdefault(e, gd.key(f))
    return out


ROOM = {'Sandbag': 170.0, 'Jersey': 170.0, 'Car0': 300.0, 'Car1': 300.0, 'Car3': 300.0, 'NVWoodCart': 210.0, 'TreeWasteland': 220.0,
        'Lawnchair': 110.0, 'lawnchair': 110.0, 'Candlestick': 30.0, 'Flower': 40.0, 'LavaRock': 60.0}


def _room(edid):
    """How far another piece keeps from this one: wide pieces need more (a sandbag wall stood on a barrel, 26 Nov)."""
    return next((v for k, v in ROOM.items() if k in edid), 80.0)


def _props(gd, recipe, base, x, y, z0, lay, rng, grid, cell_of):
    """ops adding a scene's things round (x, y), each on the land, facing in or any way."""
    out, items = [], []
    for edid, count, near, far, face in recipe:
        e = next((n for n in edid.split('|') if n in base), None)
        if not e:
            continue
        for _n in range(count):
            for _t in range(10):
                a, d = (0.0, 0.0) if far == 0 else (rng.uniform(0, math.tau), rng.uniform(near, far))
                px, py = x + math.sin(a) * d, y + math.cos(a) * d
                g = lay.L.at(px, py)
                if g is None or not lay.dry(px, py):
                    continue
                if any(math.hypot(px - q[0], py - q[1]) < max(_room(e), _room(q[2])) for q in items):
                    continue
                yaw = rng.uniform(0, math.tau) if face == 'any' else (a + math.pi) % math.tau
                ck = cell_of(px, py)
                if not ck:
                    continue
                out.append({'op': 'add', 'cell': ck, 'base': base[e], 'p': [round(px, 1), round(py, 1), round(g, 1), 0.0, 0.0, round(yaw, 4)], 's': 1.0})
                items.append((px, py, e))
                break
    return out, items


def apply(pr, gd, P=None):
    import api_quests as aq
    import api_scripts
    import factionfolk as ff
    import heldwatch
    import missouriguns
    import pinkpearl as PP
    import questrec as qr
    import scriptc
    import tes4
    import worthtalk
    from activity import _new_key
    P = P or plan(gd, pr)
    if P['skipped']:
        raise ValueError('; '.join(P['skipped']))
    for q in list(QUESTS.values()) + [HINTS_Q]:
        if _mod_key(pr, q, 'QUST'):
            raise ValueError('the mod has %s already' % q)
    S = P['spots']
    lay = S['lay']
    world = gd.from_key(S['world'])
    grid = gd.grid(world)

    def cell_of(x, y):
        c = grid.get((int(math.floor(x / 4096.0)), int(math.floor(y / 4096.0))))
        return gd.key(c) if c is not None else None
    rng = random.Random(RNG)
    out, rep = [], {'made': [], 'scenes': collections.Counter()}
    names = {n for r in list(KINDS.values()) + list(QUEST_PROPS.values()) for e, *_x in r for n in e.split('|')}
    names |= {n for v in FINDS.values() for n in v} | {'Lunchbox', 'SpareParts', 'XMarker'}
    base = _bases(gd, pr, names)
    rep['missing props'] = sorted(n for n in names if n not in base)

    def record(rec, k=None):
        k = k or _new_key(pr)
        out.append({'op': 'record', 'key': k, 'record': rec})
        rep['made'].append(recordio.field(rec, 'EDID'))
        return k
    # the scenes, each with its find; plants on their ground cleared
    finds = []
    cut = set()
    for n, sc in enumerate(S['scenes']):
        x, y, z = sc['p']
        rng = random.Random(RNG * 1000 + n)
        o, items = _props(gd, KINDS[sc['kind']], base, x, y, z, lay, rng, grid, cell_of)
        out += o
        # the find: by the loot band of the road, a step off the middle
        kind = FINDS[sc['band']][n % len(FINDS[sc['band']])]
        for _t in range(30):
            a, d = rng.uniform(0, math.tau), rng.uniform(90, 90 + 8 * (_t + 1) + 100)
            fx, fy = x + math.sin(a) * d, y + math.cos(a) * d
            g = lay.L.at(fx, fy)
            if g is not None and lay.dry(fx, fy) and all(math.hypot(fx - q[0], fy - q[1]) > 80 for q in items):
                fk = _new_key(pr)
                ref = {'base': base[kind], 'p': [round(fx, 1), round(fy, 1), round(g, 1), 0.0, 0.0, round((a + math.pi) % math.tau, 4)], 's': 1.0}
                if FIND_LOCK[sc['band']]:
                    ref['props'] = {'lock': {'level': FIND_LOCK[sc['band']], 'key': '', 'leveled': False}}
                out.append({'op': 'place', 'cell': cell_of(fx, fy), 'key': fk, 'ref': ref})
                finds.append({'scene': n, 'kind': sc['kind'], 'ref': fk, 'p': (fx, fy, g), 'band': sc['band'], 'along': sc['along']})
                break
        else:                                   # (no free ground round it: the find a step from the scene's middle, on its own ground)
            for fx, fy in ((x + 60, y), (x - 60, y), (x, y + 60), (x, y - 60), (x, y)):
                g = lay.L.at(fx, fy)
                if g is not None:
                    fk = _new_key(pr)
                    ref = {'base': base[kind], 'p': [round(fx, 1), round(fy, 1), round(g, 1), 0.0, 0.0, 0.0], 's': 1.0}
                    if FIND_LOCK[sc['band']]:
                        ref['props'] = {'lock': {'level': FIND_LOCK[sc['band']], 'key': '', 'leveled': False}}
                    out.append({'op': 'place', 'cell': cell_of(fx, fy), 'key': fk, 'ref': ref})
                    finds.append({'scene': n, 'kind': sc['kind'], 'ref': fk, 'p': (fx, fy, g), 'band': sc['band'], 'along': sc['along']})
                    break
        for px, py, pck, prk in lay.plants:
            if math.hypot(px - x, py - y) < CLEAR_PLANTS and prk not in cut:
                cut.add(prk)
                out.append({'op': 'remove', 'cell': pck, 'ref': prk})
        rep['scenes'][sc['kind']] += 1
    rep['plants cleared'] = len(cut)
    rep['finds'] = len(finds)
    # the quests' people and things
    import surffish
    box_item = record(PP._misc(gd, BOX_ITEM, "Court Strongbox", 'Lunchbox' if 'Lunchbox' in base else 'SpareParts'))
    bundle_item = record(PP._misc(gd, BUNDLE_ITEM, "Trader's Bundle", 'SpareParts'))
    wf, mf = missouriguns.women_faces(gd, pr), heldwatch.men_faces(gd, pr)
    taken_names = {recordio.field(r, 'FULL') for r in pr.records.values() if r.get('type') == 'NPC_'}
    clash = [v[1] for v in PEOPLE.values() if v[1] in taken_names]
    if clash:
        raise ValueError('names already used: %s' % clash)
    used = set()
    people = {}
    for n, (k, (edid, name, sex, wears, fac, package)) in enumerate(PEOPLE.items()):
        pool = wf if sex == 'F' else mf
        order = LOOKS[k]                          # (a face that fits the name: islanders, by the presets nearest)
        face = next((f for race in order for f in pool.get(race, ()) if gd.key(f) not in used), None)
        if face is None:
            raise ValueError('no free face for %s' % edid)
        used.add(gd.key(face))
        g = dict(ff.GROUPS['court_fighter'], package=package)
        items = [(it, 1) for it in (PP._item_key(gd, pr, w) for w in wears) if it]
        rec = ff.person(gd, pr, face, edid, name, g, items, [], _mod_key(pr, fac, 'FACT') if fac else '')
        if not fac:
            rec['subs'] = [x for x in rec['subs'] if not (x['tag'] == 'SNAM' and not next((y.get('value') for y in x.get('fields', ()) if y.get('name') == 'Faction'), None))]
        ff._set_num(rec, 'AIDT', 'Aggression', 1 if k == 'catcher' else 0)
        ff._set_num(rec, 'AIDT', 'Confidence', 3 if k == 'catcher' else 1)
        people[k] = record(rec)
    refs = {}
    for q, spot in S['quests'].items():
        x, y, z = spot['world']
        rng = random.Random(RNG * 1000 + 500 + sorted(QUESTS).index(q))
        o, items = _props(gd, QUEST_PROPS[q], base, x, y, z, lay, rng, grid, cell_of)
        out += o
        who = {'strongbox': ['porter'], 'cart': ['catcher', 'captive'], 'goods': ['trader']}[q]
        stood = []
        for i, k in enumerate(who):
            # (each on open ground: never in a prop (the captive stood in the cart), never on another)
            px, py = x, y
            for ring in (0, 90, 130, 170, 220, 280):
                cand = [(x + math.sin(a) * ring, y + math.cos(a) * ring) for a in [j * math.tau / 12 for j in range(12)]] if ring else [(x, y)]
                ok = [c for c in cand if all(math.hypot(c[0] - q2[0], c[1] - q2[1]) > 150 for q2 in items)
                      and all(math.hypot(c[0] - q2[0], c[1] - q2[1]) > 90 for q2 in stood) and lay.dry(*c)]
                if ok:
                    px, py = ok[0]
                    break
            stood.append((px, py))
            g = lay.L.at(px, py) or z
            rk = _new_key(pr)
            out.append({'op': 'place', 'cell': cell_of(px, py), 'key': rk,
                        'ref': {'base': people[k], 'p': [round(px, 1), round(py, 1), round(g, 1), 0.0, 0.0, round(spot['rz'], 4)], 's': 1.0,
                                'persistent': True, 'edid': REF[k]}})
            refs[k] = rk
    # the hints: the nearest finds to the quests and along the far half of the road
    chosen = sorted(finds, key=lambda f: -f['along'])[:HINT_CACHES]
    M = _markers(pr)
    def near_marker(p):
        name, (mck, mrk, medid, mp) = min(M.items(), key=lambda kv: math.hypot(kv[1][3][0] - p[0], kv[1][3][1] - p[1]))
        return name, mck, mrk, medid or worthtalk.marker_edid(name)
    marks = {}
    for f in chosen + [min(finds, key=lambda f: math.hypot(f['p'][0] - S['quests']['cart']['world'][0], f['p'][1] - S['quests']['cart']['world'][1]))]:
        name, mck, mrk, medid = near_marker(f['p'])
        f['marker'] = medid
        if medid not in marks:
            marks[medid] = (mck, mrk, any(r.get('edid') == medid for r in ((pr.cells.get(mck) or {}).get('refs') or {}).values()))
    cart_cache = min(finds, key=lambda f: math.hypot(f['p'][0] - S['quests']['cart']['world'][0], f['p'][1] - S['quests']['cart']['world'][1]))
    for medid, (mck, mrk, named) in marks.items():
        if not named:
            out.append({'op': 'ref_set', 'cell': mck, 'ref': mrk, 'set': {'edid': medid, 'persistent': True}})
    # the quests, their scripts and topics
    sc = api_scripts.scripts()
    keys = {w: _new_key(pr) for w in QUESTS}
    skeys = {w: _new_key(pr) for w in QUESTS}
    have = {'court': bool(_mod_key(pr, REPS['court'], 'REPU')), 'pirates': bool(_mod_key(pr, REPS['pirates'], 'REPU')),
            'names': bool(_mod_key(pr, NAME_Q, 'QUST'))}
    from castawayquest import _ref_by_edid
    targets = {'guard': _ref_by_edid(pr, 'FOLabKahunaGuard01REF')[1] or _ref_by_edid(pr, 'FOLabKahunaGuard01Ref')[1],
               'trader_k': _ref_by_edid(pr, 'FOLabPirateTraderKahalaREF')[1] or _ref_by_edid(pr, 'FOLabPirateTraderKahalaRef')[1]}
    plains = quests_plain(keys, skeys, targets, have)
    stubs = {w: qr.quest_record(dict(plains[w], stages=[], objectives=[])) for w in QUESTS}
    ext = {rk: {'type': 'ACHR', 'flags': tes4.PERSISTENT, 'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': REF[k]}]} for k, rk in refs.items()}
    known = dict(ext)
    known.update({keys[w]: stubs[w] for w in QUESTS})
    known.update({x['key']: x['record'] for x in out if x['op'] == 'record'})
    srcs = scripts()
    srecs = {}
    for w in QUESTS:
        c = sc.compile(srcs[w], skeys[w], 'quest', known)
        if not hasattr(c, 'subrecords'):
            raise ValueError('%s: %s' % (srcs[w].split('\n')[0], c))
        srecs[w] = sc._record_of(c, srcs[w].split('\n')[0][4:])
        known[skeys[w]] = srecs[w]
    out += [{'op': 'record', 'key': skeys[w], 'record': srecs[w]} for w in QUESTS]
    out += [{'op': 'record', 'key': keys[w], 'record': stubs[w]} for w in QUESTS]
    rep['made'] += list(QUESTS.values())
    V = {w: PP._vars(srecs[w]) for w in QUESTS}
    tkeys = {}
    for t, w in TOPICS.items():
        k = _new_key(pr)
        rec = qr.topic_record({'edid': topic_edid(t), 'name': W[t], 'priority': 50.0, 'kind': 0, 'flags': {'top_level': t in TOP},
                               'quests': [{'quest': keys[w], 'links': []}]})
        tkeys[t] = k
        known[k] = rec
        out.append({'op': 'record', 'key': k, 'record': rec})
    # the hints' own quest: a variable a cache, its lines in the rumours' "Heard anything?"
    hq, hs = _new_key(pr), _new_key(pr)
    hquest = qr.quest_record({'edid': HINTS_Q, 'script': hs, 'name': '', 'flags': {'start_enabled': True}, 'priority': 47, 'delay': 5.0,
                              'stages': [], 'objectives': []})
    hsrc = '\n'.join(['scn FOLabRoadHintsScript'] + ['short told%d' % i for i in range(len(chosen))] + ['', 'Begin GameMode', 'End', ''])
    c = sc.compile(hsrc, hs, 'quest', {hq: hquest})
    if not hasattr(c, 'subrecords'):
        raise ValueError('the hints script: %s' % (c,))
    hrec = sc._record_of(c, 'FOLabRoadHintsScript')
    out += [{'op': 'record', 'key': hs, 'record': hrec}, {'op': 'record', 'key': hq, 'record': hquest}]
    known[hq], known[hs] = hquest, hrec
    HV = PP._vars(hrec)
    heard = _mod_key(pr, 'FOLabRumoursAsk', 'DIAL')
    hplain = qr.topic_plain(json.loads(json.dumps(pr.records[heard])))
    hplain['quests'].append({'quest': hq, 'links': []})
    htop = qr.topic_record(hplain)
    htop['src'] = pr.records[heard].get('src', '')
    out.append({'op': 'record', 'key': heard, 'record': htop})
    # the lines
    avk = lambda e: gd.key(next(f for f, (i, r) in gd.forms.items() if r.tag == 'AVIF' and gd.edid(f) == e))
    AVI = {'Barter': 32, 'Medicine': 37, 'Repair': 39, 'Speech': 43}
    SKILL = {'Barter': avk('AVBarter'), 'Medicine': avk('AVMedicine'), 'Repair': avk('AVRepair'), 'Speech': avk('AVSpeech')}
    item_key = {BOX_ITEM: box_item, BUNDLE_ITEM: bundle_item, KALA: gd.key(next(f for f, (i, r) in gd.forms.items() if (f >> 24) == 0 and gd.edid(f) == KALA)),
                CELL: gd.key(next(f for f, (i, r) in gd.forms.items() if (f >> 24) == 0 and gd.edid(f) == CELL and r.tag == 'AMMO'))}

    def conds(cs):
        o = []
        for c in cs:
            k = c[0]
            if k == 'q':
                o.append(_cond(79, c[3], c[4], keys[c[1]], V[c[1]][c[2]]))
            elif k == 'perk':
                o.append(_cond(449, '==', c[2], _mod_key(pr, TRAITS[c[1]], 'PERK'), 0, 1))
            elif k == 'glob':
                o.append(_cond(74, c[2], c[3], _mod_key(pr, c[1], 'GLOB')))
            elif k == 'skill':
                o.append(_cond(14, c[2], c[3], AVI[c[1]], 0, 1))
            elif k == 'items':
                o.append(_cond(47, c[2], c[3], item_key[c[1]], 0, 1))
        return o
    who_key = dict(people)
    who_key['guard'] = _mod_key(pr, GUARD, 'NPC_')
    who_key['trader_k'] = _mod_key(pr, KAHALA_TRADER, 'NPC_')
    lines = []
    for who, topic, words, cs, end, skill, choices, bye in lines_spec():
        if who_key.get(who) is None:
            raise ValueError('no speaker %s' % who)
        tp = qr.GREETING if topic == 'G' else tkeys[topic]
        quest = keys[TOPICS[topic]] if topic != 'G' else keys[{'porter': 'strongbox', 'catcher': 'cart', 'captive': 'cart', 'trader': 'goods'}[who]]
        l = aq.new_line_plain(gd, pr, tp, quest, who_key[who], W[words], goodbye=bye, conditions=conds(cs))
        if skill:
            l['skill'] = SKILL[skill]
        if end:
            l['end'] = {'source': end.replace('{cart_cache}', cart_cache['marker']), 'parts': None}
        l['choices'] = [tkeys[t] for t in choices]
        l.setdefault('begin', None)
        l.setdefault('end', None)
        lines.append(l)
    island = worthtalk._speakers(gd, pr)['island']['all']
    for i, f in enumerate(chosen):
        sp = [_cond(72, '==', 1, k, orr=n < len(island) - 1) for n, k in enumerate(island)]
        l = aq.new_line_plain(gd, pr, heard, hq, None, HINT_WORDS[i % len(HINT_WORDS)], conditions=sp + [_cond(79, '==', 0, hq, HV['told%d' % i])])
        l['flags'].update({'random': True, 'random_end': i == len(chosen) - 1})
        l['end'] = {'source': 'set %s.told%d to 1\nShowMap %s' % (HINTS_Q, i, f['marker']), 'parts': None}
        l.setdefault('begin', None)
        lines.append(l)
    # compile everything first
    forms = PP._forms(gd, pr, ext, {x['key']: x['record'] for x in out if x['op'] == 'record'})
    for medid, (mck, mrk, _n) in marks.items():
        forms.own[medid.lower()] = (mrk, {'type': 'REFR', 'flags': tes4.PERSISTENT, 'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': medid}]})
    forms.is_map_marker = lambda f: f.rec is not None and recordio.field(f.rec, 'EDID') in marks
    plain = forms.find_edid

    def find_edid(name, plain=plain):
        hit = forms.own.get(name.lower())
        if hit and not hit[0].startswith('+'):
            return scriptc.Form(forms, gd.from_key(hit[0]), 'REFR', True, None, hit[1])
        return plain(name)
    forms.find_edid = find_edid
    compiled_q = {}
    for w in QUESTS:
        full = json.loads(json.dumps(plains[w]))
        errors = aq.compile_quest(full, forms)
        if errors:
            raise ValueError('%s: %s' % (QUESTS[w], errors))
        compiled_q[w] = full
    compiled = []
    for l in lines:
        errors = aq.compile_line(l, forms)
        if errors:
            raise ValueError('%s: %s (%s)' % (errors[0]['where'], errors[0]['message'], l['responses'][0]['text'][:40]))
        compiled.append(qr.info_record(l))
    before = {k for k, r in pr.records.items() if r.get('type') == 'INFO'}
    pr.apply(LABEL, out)
    pr.apply(LABEL, [{'op': 'record', 'key': keys[w], 'record': qr.quest_record(compiled_q[w])} for w in QUESTS] +
             [{'op': 'record_new', 'record': r} for r in compiled], merge=True)
    global VOICE_ONLY
    VOICE_ONLY = sorted(k for k, r in pr.records.items() if r.get('type') == 'INFO' and k not in before) or ['+NOTHING']
    rep.update({'lines': len(compiled), 'quests at': {q: [round(v) for v in s['world'][:2]] for q, s in S['quests'].items()},
                'hinted finds': [(f['kind'], [round(v) for v in f['p'][:2]], f['marker']) for f in chosen], 'cart cache': cart_cache['marker']})
    rep['scenes'] = dict(rep['scenes'])
    import os
    here = os.path.normcase(os.path.abspath(os.path.dirname(os.path.dirname(worthtalk.library_dir(pr)))))
    if REUSE_FROM and os.path.isdir(REUSE_FROM) and os.path.normcase(os.path.abspath(REUSE_FROM)) != here:
        got = worthtalk.reuse(gd, pr, REUSE_FROM, VOICE, only=set(VOICE_ONLY))
        rep['reused'] = {k: v for k, v in got.items() if k != 'missing'}
        VOICE_ONLY = got['missing'] or ['+NOTHING']
    del surffish
    return rep


# ---------- the run-through ----------

class Game:
    def __init__(self):
        self.q = {'strongbox': {v: 0 for v in ('met', 'carrying', 'taken', 'done', 'staged')},
                  'cart': {v: 0 for v in ('met', 'freed', 'fought', 'told', 'staged', 'gone')},
                  'goods': {v: 0 for v in ('met', 'carrying', 'paid', 'done', 'staged')}}
        self.perks, self.globs = set(), {TALK_G: 0, THREAT_G: 0}
        self.skills = {'Barter': 0, 'Medicine': 0, 'Repair': 0, 'Speech': 0}
        self.items = {BOX_ITEM: 0, BUNDLE_ITEM: 0, KALA: 0, CELL: 0}
        self.stage = {w: 0 for w in QUESTS}
        self.shown, self.catcher_dead, self.fight = [], False, False

    def holds(self, c):
        ops = {'==': lambda a, b: a == b, '!=': lambda a, b: a != b, '>=': lambda a, b: a >= b, '<=': lambda a, b: a <= b,
               '<': lambda a, b: a < b, '>': lambda a, b: a > b}
        k = c[0]
        if k == 'q':
            return ops[c[3]](self.q[c[1]][c[2]], c[4])
        if k == 'perk':
            return (c[1] in self.perks) == bool(c[2])
        if k == 'glob':
            return ops[c[2]](self.globs[c[1]], c[3])
        if k == 'skill':
            return ops[c[2]](self.skills[c[1]], c[3])
        if k == 'items':
            return ops[c[2]](self.items[c[1]], c[3])
        raise KeyError(k)

    def run(self, src):
        for line in src.split('\n'):
            t = line.strip()
            m = re.match(r'set (\w+)\.(\w+) to (-?\d+)', t)
            if m:
                w = next(k for k, v in QUESTS.items() if v == m.group(1))
                self.q[w][m.group(2)] = int(m.group(3))
            elif t.startswith('player.AddItem'):
                _p, it, n = t.split()
                self.items[it] = self.items.get(it, 0) + int(n)
            elif t.startswith('player.RemoveItem'):
                _p, it, n = t.split()
                self.items[it] -= int(n)
            elif t.startswith('ShowMap'):
                self.shown.append(t.split()[1])
            elif t.endswith('StartCombat player'):
                self.fight = True

    def script(self):
        B, C, G = self.q['strongbox'], self.q['cart'], self.q['goods']
        if B['met'] == 1 and self.stage['strongbox'] < 10:
            self.stage['strongbox'] = 10
        if B['carrying'] == 1 and self.stage['strongbox'] < 20:
            self.stage['strongbox'] = 22 if B['taken'] == 1 else 20
        if B['done'] > 0 and B['staged'] == 0:
            B['staged'] = 1
            self.stage['strongbox'] = {1: 100, 2: 102}.get(B['done'], 104)
        if C['met'] == 1 and self.stage['cart'] < 10:
            self.stage['cart'] = 10
        if C['fought'] == 1 and C['freed'] == 0 and self.catcher_dead:
            C['freed'] = 4
        if C['freed'] != 0 and C['staged'] == 0:
            C['staged'] = 1
            self.stage['cart'] = {-1: 30, 4: 24, 3: 22}.get(C['freed'], 20)
        if G['met'] == 1 and self.stage['goods'] < 10:
            self.stage['goods'] = 10
        if G['carrying'] == 1 and self.stage['goods'] < 20:
            self.stage['goods'] = 20
        if G['done'] > 0 and G['staged'] == 0:
            G['staged'] = 1
            self.stage['goods'] = 100 if G['done'] == 1 else 102

    def say(self, who, topic):
        for w, t, words, cs, end, _sk, choices, bye in lines_spec():
            if w == who and t == topic and all(self.holds(c) for c in cs):
                if end:
                    self.run(end)
                self.script()
                return words, choices
        return None, []


def play(g, steps):
    log, offered, who = [], [], None
    for st in steps:
        if isinstance(st, tuple):
            if st[0] == 'talk':
                who = st[1]
                w, offered = g.say(who, 'G')
                log.append(w)
                if w is None:
                    return log + ['%s has no greeting' % who], False
            elif st[0] == 'ask':                    # (a top-level topic asked of someone)
                who = st[1]
                w, offered = g.say(st[1], st[2])
                log.append(w)
                if w is None:
                    return log + ['%s silent on %s' % (st[1], st[2])], False
            elif st[0] == 'kill':
                g.catcher_dead = True
                g.script()
            continue
        if st not in offered:
            return log + ['%s not offered (%s)' % (st, offered)], False
        w, offered = g.say(who, st)
        log.append(w)
        if w is None:
            return log + ['%s said nothing' % st], False
    return log, True


def _routes():
    P, C, T = ('talk', 'porter'), ('talk', 'catcher'), ('talk', 'trader')
    return {
        'strongbox: carry it to the court': ({}, [P, 'carry', ('ask', 'guard', 'deliver')],
                                             lambda g: g.stage['strongbox'] == 100 and g.items[KALA] == PAY['deliver'] and g.items[BOX_ITEM] == 0),
        'strongbox: patch the porter': ({'skills': {'Medicine': 45}}, [P, 'patch'], lambda g: g.stage['strongbox'] == 102 and g.items[KALA] == PAY['patch']),
        'strongbox: patch fails, carry': ({}, [P, 'patch', 'carry', ('ask', 'guard', 'deliver')], lambda g: g.stage['strongbox'] == 100),
        'strongbox: take it, sell to the pirates': ({'globs': {THREAT_G: 60}}, [P, 'take', ('ask', 'trader_k', 'sell')],
                                                     lambda g: g.stage['strongbox'] == 104 and g.items[CELL] == PAY['sell']),
        'strongbox: dread name takes it, keeps it': ({'perks': {'dread'}}, [P, 'take'], lambda g: g.stage['strongbox'] == 22 and g.items[BOX_ITEM] == 1),
        'strongbox: carry it, then sell it instead': ({}, [P, 'carry', ('ask', 'trader_k', 'sell')], lambda g: g.stage['strongbox'] == 104),
        'strongbox: take fails, leave': ({}, [P, 'take', 'leave'], lambda g: g.stage['strongbox'] == 10),
        'cart: bluff': ({'globs': {TALK_G: 50}}, [C, 'bluff', ('talk', 'captive')],
                        lambda g: g.stage['cart'] == 20 and g.shown == ['{cart_cache}']),
        'cart: buy': ({'items': {KALA: 50}}, [C, 'buy', ('talk', 'captive')], lambda g: g.stage['cart'] == 20 and g.items[KALA] == 0),
        'cart: haggle': ({'items': {KALA: 35}, 'skills': {'Barter': 45}}, [C, 'buy', 'haggle'], lambda g: g.stage['cart'] == 20 and g.items[KALA] == 0),
        "cart: captain's kin": ({'perks': {'kin'}}, [C, ('talk', 'captive')], lambda g: g.stage['cart'] == 22),
        'cart: dread name frightens him': ({'perks': {'dread'}}, [C, 'threat'], lambda g: g.stage['cart'] == 22),
        'cart: intimidate': ({'globs': {THREAT_G: 60}}, [C, 'who', 'threat'], lambda g: g.stage['cart'] == 22),
        'cart: intimidate fails, fight': ({}, [C, 'threat', 'fight', ('kill',), ('talk', 'captive')],
                                          lambda g: g.fight and g.stage['cart'] == 24),
        "cart: fix the catcher's wheel": ({'skills': {'Repair': 45}}, [C, 'wheel'], lambda g: g.stage['cart'] == 30 and g.items[KALA] == PAY['wheel']),
        'cart: no money, no skill, walk on': ({}, [C, 'buy', 'bluff', 'threat'], lambda g: g.stage['cart'] == 10),
        'goods: carry to the Kahala': ({}, [T, 'bring', ('ask', 'trader_k', 'bundle')], lambda g: g.stage['goods'] == 100 and g.items[CELL] == PAY['carry']),
        'goods: paid first, then carry': ({'skills': {'Barter': 45}}, [T, 'first', ('ask', 'trader_k', 'bundle')],
                                          lambda g: g.stage['goods'] == 100 and g.items[KALA] == PAY['carry_first'] and g.items[CELL] == PAY['carry'] - PAY['carry_first']),
        'goods: fix the axle': ({'skills': {'Repair': 45}}, [T, 'axle'], lambda g: g.stage['goods'] == 102 and g.items[KALA] == PAY['axle']),
        'goods: refuse': ({}, [T, 'refuse'], lambda g: g.stage['goods'] == 10),
        'goods: keep the bundle': ({}, [T, 'bring'], lambda g: g.stage['goods'] == 20 and g.items[BUNDLE_ITEM] == 1),
    }


def routes():
    R = {}
    for name, (kw, steps, after) in _routes().items():
        g = Game()
        for k, v in kw.items():
            if k == 'perks':
                g.perks = set(v)
            else:
                getattr(g, k).update(v)
        log, ok = play(g, steps)
        try:
            ok = ok and bool(after(g))
        except Exception as e:                  # noqa: BLE001
            log.append(repr(e))
            ok = False
        R[name] = (log, ok)
    return R
