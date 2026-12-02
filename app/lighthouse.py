"""The lighthouse keeper (the user, 26 Nov 2026: "the lighthouse could use someone living there with a quest perhaps"). The
Diamond Head light (coastset's FOLabCoastLighthouse: tower, keeper's cottage, a walled yard; its light StripLightKeyNeutral
at the lantern). Its pre-war terminal says "Light: automatic. Keeper: none since 1924", and that small craft run for Hawaii
Kai past the head in a blow (loreterminals.py).

Invented here (lean; in docs/waikiki-decisions.md, "built 26 Nov, user may change"):
- **Ezra Pike** keeps the light now, by hand, on lamp oil the court sends by boat; the court pays him; the light brings the
  court's boats home (Waikiki to the Kahala: the court's ferry line) and every small boat running for Hawaii Kai in a blow.
- The court's last oil boat went down in a storm (decided: storms; wrack on the shore).
- On storm nights the Flotilla's boats run dark past the head, and a lit head bothers them.

**His home** is the cottage's yard (the cottage is the lighthouse model's own solid: not a way in): a tarp lean-to with a
bedroll, a chair, a fire and his footlocker inside the walls. **His day** (`DAY`): by his fire by day, up at the tower door
from dusk tending the light, asleep from late night. **The light** burns from `DUSK` to `DAWN` (the quest's script switches
an enable parent `LIGHT_ON`), unless the oil has run out.

**Keep the Light** (`QUEST`): asked why he's worried, he says the oil's three nights from done (`NIGHTS`: from then, not
before: nothing changes until you ask). Then any of:
- the wrack on the shore below the head holds his lost oil, `OIL_N` cans (`WRACK`);
- the pirate trader at the Kahala sells three cans for `OIL_PRICE` cells (Barter `BARTER`: `OIL_BARTER`);
- Repair `REPAIR`: rig the old electric lamp to run on `CELLS` power cells, for good;
- mix them (found and bought).
Ignored past the three nights, the light goes dark until someone brings the oil. Paid in kala (`PAY`, `PAY_WIRED`), court
fame and standing. His traits: Dread Name, frightened; Captain's Kin, the court's own; a storm, he's up the tower.

He's in People worth talking to's topics too ("What's new?", "Tell me about this place.").

    plan(gd, pr)       {'rows', 'skipped', 'spots'}
    apply(pr, gd, P)   one Undo (VOICE)
    routes()           every way through
"""
import json
import math
import random
import re

import recordio

LABEL = 'The lighthouse keeper'
QUEST, QUEST_NAME, SCRIPT = 'FOLabLightKeep', 'Keep the Light', 'FOLabLightKeepScript'
VOICE = [QUEST]
VOICE_ONLY = None
REUSE_FROM = r'D:\FOLab-held\home22'     # (the rehearsal's FOLab home: its takes, by line words, onto these lines)
TOWER, LIGHT = 'FOLabCoastLighthouse', 'StripLightKeyNeutral'
KEEPER, KEEPER_NAME = 'FOLabLightKeeper', 'Ezra Pike'
REF = {'keeper': 'FOLabLightKeeperREF', 'light_on': 'FOLabLightOnREF', 'door': 'FOLabLightDoorMarkerREF', 'home': 'FOLabLightHomeREF'}
OIL, OIL_NAME = 'FOLabLampOil', 'Lamp Oil'
KALA, CELL = 'Caps001', 'AmmoSmallEnergyCell'
OIL_N, OIL_PRICE, OIL_BARTER, BARTER, REPAIR, CELLS = 3, 15, 10, 40, 50, 5
PAY, PAY_WIRED = 30, 40
NIGHTS = 3
DUSK, DAWN = 19, 6
TALK_G, THREAT_G = 'FOLabTraitTalk', 'FOLabTraitThreat'
TRAITS = {'dread': 'FOLabTraitDreadName', 'kin': 'FOLabTraitCaptainsKin', 'boats': 'FOLabTraitRaisedOnTheBoats'}
STORM = 'FOLabStormShelter'
KAHALA_TRADER = 'FOLabPirateTraderKahala'
REPS, NAME_Q = {'court': 'FOLabRepCourt'}, 'FOLabNameOnWater'
# in the tower model's own frame (coastset.lighthouse: tower at the origin, its door at y -151, the yard's open side at
# y -330, the cottage at x -1210..-310): the keeper's yard is the side away from the cottage
YARD = {'shelter': (440, 330, 0.0), 'bedroll': (470, 360, math.pi), 'chair': (320, 140, 2.4), 'fire': (400, 20, 0.0),
        'locker': (520, 480, math.pi), 'home': (380, 200, 0.0), 'door': (0, -260, 0.0)}
HOME_PIECES = {'shelter': 'FOLabIslandTarpShelter', 'bedroll': 'NVBedrollL', 'chair': 'dlc04lawnchair01', 'fire': 'CampfireCrafting03',
               'locker': 'Footlocker01HouseholdNV'}
WRACK_REACH = (900.0, 4500.0)
DAY = [('sleep', 'bedroll', 22, 8, 96), ('sandbox', 'door', DUSK, 3, 260), ('sandbox', 'home', -1, 0, 420)]

W = {
    'hi': "Mind the wall, it's older than both of us. Ezra Pike. I keep the light.",
    'hi_dread': "I know who you are. Take what you like. Just leave the light be.",
    'hi_kin': "A captain's people, out on the head. The light's for your boats too. Tell the court the oil didn't come.",
    'hi_storm': "Blow's coming in. I'll be up the tower all night. Say your piece quick.",
    'back': "Still burning. Mind the reef on your way.",
    'dark': "She's dark. Three nights I waited. Bring me oil, and I'll light her again.",
    'light': "Why keep a light at all?",
    'light_r': "The court's boats run home by it, Waikiki to the Kahala. And in a blow, every small boat on this coast runs for Hawaii Kai past this head. Dark, they'd be on the reef.",
    'worry': "You look worried.",
    'worry_r': "Oil. The court's oil boat went down in the last storm. I've three nights left in the tank. After that, she's dark.",
    'help': "I'll find you oil.",
    'help_r': "Three cans. The storm put wreck all along the shore below the head, and some of it was my oil. Or the pirate trader at the Kahala sells it, if you've cells.",
    'cans': "Here's your oil.",
    'cans_r': "That's three. She'll burn. Here. The court pays me, I pay you.",
    'cans_no': "That's not three cans. Three, or she goes dark.",
    'rewire': "That old electric lamp up there. I could make it run on power cells.",
    'rewire_yes': "You could? Go on, then. There. She's burning on cells. No more oil, ever. Ha! Here, take this.",
    'rewire_no': "That lamp hasn't run since before the war. Leave it be.",
    'flotilla': "Seen the Flotilla's boats out here?",
    'flotilla_r': "On storm nights they run dark past the head. A lit head bothers them. One more reason to keep her burning.",
    'new': "Swell's up off the head. Boats will be running for Hawaii Kai if it builds.",
    'place': "Diamond Head light. Automatic once, they say. Nothing's automatic now.",
    'oil': "Got any lamp oil?",
    'oil_r': "Lamp oil? Three cans, fifteen cells. Burns clean.",
    'oil_no': "Fifteen cells. Come back when you've got them.",
    'haggle': "Ten cells, and it's for the light on Diamond Head.",
    'haggle_yes': "The light, eh? Every boat needs it. Ten, then.",
    'haggle_no': "Fifteen. The light doesn't pay me.",
}
TOPICS = {'light': 'FOLabLightTopicWhy', 'worry': 'FOLabLightTopicWorry', 'help': 'FOLabLightTopicHelp', 'cans': 'FOLabLightTopicCans',
          'rewire': 'FOLabLightTopicRewire', 'flotilla': 'FOLabLightTopicFlotilla', 'oil': 'FOLabLightTopicOil', 'haggle': 'FOLabLightTopicHaggle'}
TOP = ('oil',)                          # (asked of the Kahala's trader in any talk)
TALK_TOPICS = {'new': 'FOLabTalkNew', 'place': 'FOLabTalkPlace'}    # (People worth talking to's own)


def lines_spec():
    """[(who, topic, words, conds, end, skill, choices, goodbye)]. Conditions: ('v', var, op, v), ('perk', t, 1), ('storm',),
    ('skill', s, op, v), ('items', item, op, v)."""
    L = []
    line = lambda who, topic, words, conds=(), end='', skill=None, choices=(), bye=False: L.append((who, topic, words, list(conds), end, skill, list(choices), bye))
    q = QUEST
    setv = lambda var, v=1: 'set %s.%s to %s' % (q, var, v)
    menu = ['light', 'worry', 'help', 'cans', 'rewire', 'flotilla']
    line('keeper', 'G', 'dark', [('v', 'dark', '==', 1), ('v', 'done', '==', 0)], '', None, ['cans', 'rewire', 'help'])
    line('keeper', 'G', 'back', [('v', 'done', '>', 0)], '', None, ['light', 'flotilla'])
    line('keeper', 'G', 'hi_dread', [('perk', 'dread', 1)], setv('met'), None, menu)
    line('keeper', 'G', 'hi_storm', [('storm',)], setv('met'), None, menu)
    line('keeper', 'G', 'hi_kin', [('perk', 'kin', 1)], setv('met'), None, menu)
    line('keeper', 'G', 'hi', [], setv('met'), None, menu)
    line('keeper', 'light', 'light_r', [], '', None, ['worry', 'flotilla'])
    line('keeper', 'worry', 'worry_r', [('v', 'done', '==', 0)], 'if %s.asked == 0\n\tset %s.asked to 1\n\tset %s.oilday to GameDaysPassed + %d\nendif' % (q, q, q, NIGHTS),
         None, ['help', 'rewire'])
    line('keeper', 'help', 'help_r', [('v', 'done', '==', 0)], 'if %s.asked == 0\n\tset %s.asked to 1\n\tset %s.oilday to GameDaysPassed + %d\nendif' % (q, q, q, NIGHTS),
         None, ['cans', 'rewire'])
    line('keeper', 'cans', 'cans_r', [('v', 'done', '==', 0), ('items', OIL, '>=', OIL_N)],
         'player.RemoveItem %s %d\nplayer.AddItem %s %d\n%s' % (OIL, OIL_N, KALA, PAY, setv('done', 1)))
    line('keeper', 'cans', 'cans_no', [('v', 'done', '==', 0)], '', None, ['help', 'rewire'])
    line('keeper', 'rewire', 'rewire_yes', [('v', 'done', '==', 0), ('skill', 'Repair', '>=', REPAIR), ('items', CELL, '>=', CELLS)],
         'player.RemoveItem %s %d\nplayer.AddItem %s %d\n%s' % (CELL, CELLS, KALA, PAY_WIRED, setv('done', 2)), 'Repair')
    line('keeper', 'rewire', 'rewire_no', [('v', 'done', '==', 0)], '', 'Repair', ['help', 'cans'])
    line('keeper', 'flotilla', 'flotilla_r', [], '', None, ['light', 'worry'])
    line('keeper', 'new', 'new', [])
    line('keeper', 'place', 'place', [])
    line('trader_k', 'oil', 'oil_r', [('v', 'asked', '==', 1), ('items', CELL, '>=', OIL_PRICE)],
         'player.RemoveItem %s %d\nplayer.AddItem %s %d' % (CELL, OIL_PRICE, OIL, OIL_N), None, ['haggle'])
    line('trader_k', 'oil', 'oil_no', [('v', 'asked', '==', 1)], '', None, ['haggle'])
    line('trader_k', 'haggle', 'haggle_yes', [('v', 'asked', '==', 1), ('skill', 'Barter', '>=', BARTER), ('items', CELL, '>=', OIL_BARTER)],
         'player.RemoveItem %s %d\nplayer.AddItem %s %d' % (CELL, OIL_BARTER, OIL, OIL_N), 'Barter')
    line('trader_k', 'haggle', 'haggle_no', [('v', 'asked', '==', 1)], '', 'Barter')
    return L


def quest_script():
    q, r = QUEST, REF
    return '\n'.join([
        'scn %s' % SCRIPT,
        'short met', 'short asked', 'float oilday', 'short dark', 'short done', 'short lit', 'short staged', 'short night', '',
        'Begin GameMode',
        '\tif met == 1', '\t\tif GetStage %s < 10' % q, '\t\t\tSetStage %s 10' % q, '\t\tendif', '\tendif',
        '\tif asked == 1', '\t\tif GetStage %s < 20' % q, '\t\t\tSetStage %s 20' % q, '\t\tendif', '\tendif',
        # (the oil runs out three nights after he says so, if nobody helped)
        '\tif asked == 1', '\t\tif done == 0', '\t\t\tif dark == 0', '\t\t\t\tif GameDaysPassed >= oilday', '\t\t\t\t\tset dark to 1',
        '\t\t\t\t\tSetStage %s 30' % q, '\t\t\t\tendif', '\t\t\tendif', '\t\tendif', '\tendif',
        '\tif done > 0', '\t\tif staged == 0', '\t\t\tset staged to 1', '\t\t\tset dark to 0',
        '\t\t\tif done == 2', '\t\t\t\tSetStage %s 102' % q, '\t\t\telse', '\t\t\t\tSetStage %s 100' % q, '\t\t\tendif', '\t\tendif', '\tendif',
        # (the light: on from dusk to dawn while there's oil, or cells)
        '\tset night to 0', '\tif GameHour >= %d' % DUSK, '\t\tset night to 1', '\telseif GameHour < %d' % DAWN, '\t\tset night to 1', '\tendif',
        '\tif night == 1', '\t\tif dark == 0', '\t\t\tif lit == 0', '\t\t\t\tset lit to 1', '\t\t\t\t%s.Enable' % r['light_on'], '\t\t\tendif',
        '\t\telseif lit == 1', '\t\t\tset lit to 0', '\t\t\t%s.Disable' % r['light_on'], '\t\tendif',
        '\telseif lit == 1', '\t\tset lit to 0', '\t\t%s.Disable' % r['light_on'], '\tendif',
        'End', ''])


def _stage(n, log, src=''):
    return {'index': n, 'entries': [{'flags': {}, 'conditions': [], 'next': '', 'log': log, 'script': {'source': src, 'parts': None}}]}


def quest_plain(qkey, skey, target, have):
    fame = ('AddReputation %s 1 1\n' % REPS['court']) if have.get('court') else ''
    bump = ('set %s.court to %s.court + 3\n' % (NAME_Q, NAME_Q)) if have.get('names') else ''
    obj = lambda n, on=1: 'SetObjectiveDisplayed %s %d %d\n' % (QUEST, n, on)
    done = lambda n: 'SetObjectiveCompleted %s %d 1\n' % (QUEST, n)
    stages = [
        _stage(10, "Ezra Pike keeps the Diamond Head light by hand, for the court's boats and every small boat running for Hawaii Kai in a blow."),
        _stage(20, "The court's oil boat went down in the last storm. Ezra has three nights of oil left. He needs three cans: there's wrack on the shore below the head, and the pirate trader at the Kahala sells it.", obj(10)),
        _stage(30, "The oil ran out. The Diamond Head light is dark until someone brings Ezra three cans."),
        _stage(100, "I brought Ezra three cans of oil. The light burns.", done(10) + fame + bump + 'CompleteQuest %s\n' % QUEST),
        _stage(102, "I rigged the old electric lamp to run on power cells. The light burns without oil now.", done(10) + fame + bump + 'CompleteQuest %s\n' % QUEST),
    ]
    return {'edid': QUEST, 'name': QUEST_NAME, 'script': skey, 'flags': {'start_enabled': True}, 'priority': 55, 'delay': 1.0, 'stages': stages,
            'objectives': [{'index': 10, 'text': "Bring Ezra Pike three cans of lamp oil", 'targets': [{'target': target, 'flags': 0, 'conditions': []}] if target else []}],
            'conditions': []}


# ---------- where ----------

def _mod_key(pr, edid, tag=None):
    return next((k for k, r in pr.records.items() if (tag is None or r.get('type') == tag) and recordio.field(r, 'EDID') == edid), None)


def plan(gd, pr):
    import floatfit
    import indoors
    rows, skipped, S = [], [], {}
    if _mod_key(pr, QUEST, 'QUST'):
        skipped.append('the mod has %s already' % QUEST)
    for e in [KAHALA_TRADER, 'FOLabTalkNew', 'FOLabTalkPlace'] + list(TRAITS.values()):
        if not _mod_key(pr, e):
            skipped.append('no %s in the mod' % e)
    world = next(x for x in gd.worlds() if gd.edid(x) == 'FOLabWaikiki')
    S['world'] = gd.key(world)
    grid = gd.grid(world)
    tower = light = None
    for xy, c in grid.items():
        ck = gd.key(c)
        for rk, r in ((pr.cells.get(ck) or {}).get('refs') or {}).items():
            if r.get('removed') or not r.get('base'):
                continue
            e = recordio.field(pr.records.get(r['base']) or {'subs': []}, 'EDID') if r['base'].startswith('+') else ''
            if e == TOWER:
                tower = (ck, rk, r['p'])
    if not tower:
        skipped.append('no %s placed' % TOWER)
        return {'rows': rows, 'skipped': skipped, 'spots': S}
    tx, ty, tz, rz = tower[2][0], tower[2][1], tower[2][2], (tower[2][5] if len(tower[2]) > 5 else 0.0)
    for rk, base, p, s in indoors.placed(gd, pr, tower[0]):
        bt, edid, model, ob = floatfit.base_info(gd, pr, base)
        if edid == LIGHT and math.hypot(p[0] - tx, p[1] - ty) < 100:
            light = (tower[0], rk)
    if not light:
        skipped.append('no light at the lighthouse')
    S['light'] = light
    L = floatfit.Land(gd, pr, world)
    c, s_ = math.cos(rz), math.sin(rz)
    to_world = lambda lx, ly: (tx + lx * c - ly * s_, ty + lx * s_ + ly * c)
    S['yard'] = {}
    for k, (lx, ly, yaw) in YARD.items():
        x, y = to_world(lx, ly)
        g = L.at(x, y)
        S['yard'][k] = (x, y, g if g is not None else tz, (rz + yaw) % (2 * math.pi))
        rows.append({'yard': k, 'p': [round(x), round(y), round(g or 0)]})
    S['tower'] = (tx, ty, tz, rz)
    # the wrack: dry sand just over the sea, below the head, three cans spread apart
    shore = []
    for rr in range(int(WRACK_REACH[0]), int(WRACK_REACH[1]), 150):
        for k in range(48):
            a = k * math.tau / 48
            x, y = tx + math.cos(a) * rr, ty + math.sin(a) * rr
            g = L.at(x, y)
            if g is not None and 5 < g < 140 and all(L.at(x + dx, y + dy) is not None for dx, dy in ((60, 0), (-60, 0), (0, 60), (0, -60))):
                sl = max(abs(L.at(x + dx, y + dy) - g) for dx, dy in ((60, 0), (-60, 0), (0, 60), (0, -60))) / 60
                if sl < 0.6:                 # (a cliff coast: the rocks at the water's edge)
                    shore.append((x, y, g, rr))
    picks = []
    for p in sorted(shore, key=lambda p: p[3]):
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 700 for q in picks):
            picks.append(p)
        if len(picks) == OIL_N:
            break
    if len(picks) < OIL_N:
        skipped.append('only %d wrack spots on the shore below the head' % len(picks))
    S['wrack'] = picks
    for p in picks:
        rows.append({'wrack': [round(v) for v in p[:3]], 'from tower': round(p[3])})
    return {'rows': rows, 'skipped': skipped, 'spots': S}


# ---------- the step ----------

def _cond(fn, op, value, p1=0, p2=0, run=0, orr=False):
    op = '=' if op == '==' else op
    return {'or': orr, 'use_target': False, 'op': op, 'fn': fn, 'p1': p1, 'p2': p2, 'run': run, 'ref': '', 'value': float(value)}


def apply(pr, gd, P=None):
    import api_characters as ac
    import api_quests as aq
    import api_scripts
    import factionfolk as ff
    import heldwatch
    import pearllife
    import pinkpearl as PP
    import piratedeal
    import questrec as qr
    import roadfill
    import tes4
    import worthtalk
    from activity import _new_key
    P = P or plan(gd, pr)
    if P['skipped']:
        raise ValueError('; '.join(P['skipped']))
    S = P['spots']
    world = gd.from_key(S['world'])
    grid = gd.grid(world)
    cell_of = lambda x, y: gd.key(grid[(int(math.floor(x / 4096.0)), int(math.floor(y / 4096.0)))])
    out, rep = [], {'made': []}

    def record(rec, k=None):
        k = k or _new_key(pr)
        out.append({'op': 'record', 'key': k, 'record': rec})
        rep['made'].append(recordio.field(rec, 'EDID'))
        return k

    def place(base, x, y, z, rz, edid=None, props=None, persistent=False):
        k = _new_key(pr)
        ref = {'base': base, 'p': [round(x, 1), round(y, 1), round(z, 1), 0.0, 0.0, round(rz, 4)], 's': 1.0}
        if persistent or edid:
            ref['persistent'] = True
        if edid:
            ref['edid'] = edid
        if props:
            ref['props'] = props
        out.append({'op': 'place', 'cell': cell_of(x, y), 'key': k, 'ref': ref})
        return k
    base = roadfill._bases(gd, pr, set(HOME_PIECES.values()) | {'XMarker', 'XMarkerHeading', 'SpareParts'})
    missing = [n for n in HOME_PIECES.values() if n not in base]
    if missing:
        raise ValueError('pieces missing: %s' % missing)
    # his home in the yard, the markers his day goes by
    Y = S['yard']
    home = {}
    for k, e in HOME_PIECES.items():
        x, y, z, rz = Y[k]
        home[k] = place(base[e], x, y, z, rz, persistent=(k == 'bedroll'))
    hx, hy, hz, hr = Y['home']
    home['home'] = place(base['XMarkerHeading'], hx, hy, hz, hr, REF['home'])
    dx, dy, dz, dr = Y['door']
    home['door'] = place(base['XMarkerHeading'], dx, dy, dz, dr, REF['door'])
    # the light: switched by an enable parent the quest holds (on from the start: dusk to dawn as before)
    tx, ty, tz, _r = S['tower']
    on = place(base['XMarker'], tx, ty, tz + 40, 0.0, REF['light_on'], persistent=True)
    lck, lrk = S['light']
    out.append({'op': 'props', 'cell': lck, 'ref': lrk, 'props': {'parent': {'ref': on, 'opposite': False}}})
    # the oil, and the cans in the wrack
    oil = record(PP._misc(gd, OIL, OIL_NAME, 'SpareParts'))
    for i, (x, y, g, _rr) in enumerate(S['wrack']):
        place(oil, x, y, g + 4, (i * 1.7) % (2 * math.pi))
    # the keeper: a face nobody wears (the court's land: western names, a Caucasian face first), his day's packages
    pool = heldwatch.men_faces(gd, pr)
    face = next((f for race in ('Caucasian', 'Hispanic', 'AfricanAmerican', 'Asian') for f in pool.get(race, ())), None)
    if face is None:
        raise ValueError('no free face for the keeper')
    taken = {recordio.field(r, 'FULL') for r in pr.records.values() if r.get('type') == 'NPC_'}
    if KEEPER_NAME in taken:
        raise ValueError('the name %s is taken' % KEEPER_NAME)
    packs = []
    for kind, tgt, hour, hours, radius in DAY:
        src = 'DefaultSleepAlways256' if kind == 'sleep' else 'DefaultSandboxEditorLocation256'
        edid = 'FOLabLightKeeper%s%s' % (kind.capitalize(), tgt.capitalize())
        rec = pearllife._pack(gd, src, edid, hour, hours, home[tgt], radius, pearllife.NO_SLEEP if kind == 'sandbox' else 0)
        packs.append(record(rec))
    g = dict(ff.GROUPS['court_fighter'], package='DefaultStayAtEditorLocation')
    wears = [(it, 1) for it in (PP._item_key(gd, pr, w) for w in ('OutfitPrewarCasualwear|OutfitWastelandWanderer',)) if it]
    npc = ff.person(gd, pr, face, KEEPER, KEEPER_NAME, g, wears, [], _mod_key(pr, 'FOLabKahunaCourtFaction', 'FACT') or '')
    ff._set_num(npc, 'AIDT', 'Aggression', 0)
    ff._set_num(npc, 'AIDT', 'Confidence', 2)
    pearllife._set_pkids(npc, packs)
    keeper = record(npc)
    kref = place(keeper, hx, hy, hz, hr, REF['keeper'])
    # the quest, its script, its topics; People worth talking to's topics gain the quest
    sc = api_scripts.scripts()
    qkey, skey = _new_key(pr), _new_key(pr)
    have = {'court': bool(_mod_key(pr, REPS['court'], 'REPU')), 'names': bool(_mod_key(pr, NAME_Q, 'QUST'))}
    plain = quest_plain(qkey, skey, kref, have)
    stub = qr.quest_record(dict(plain, stages=[], objectives=[]))
    ext = {k2: {'type': 'REFR', 'flags': tes4.PERSISTENT, 'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': e}]}
           for e, k2 in ((REF['light_on'], on), (REF['home'], home['home']), (REF['door'], home['door']))}
    ext[kref] = {'type': 'ACHR', 'flags': tes4.PERSISTENT, 'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': REF['keeper']}]}
    known = dict(ext)
    known[qkey] = stub
    known.update({x['key']: x['record'] for x in out if x['op'] == 'record'})
    c = sc.compile(quest_script(), skey, 'quest', known)
    if not hasattr(c, 'subrecords'):
        raise ValueError('%s: %s' % (SCRIPT, c))
    srec = sc._record_of(c, SCRIPT)
    known[skey] = srec
    out += [{'op': 'record', 'key': skey, 'record': srec}, {'op': 'record', 'key': qkey, 'record': stub}]
    V = PP._vars(srec)
    tkeys = {}
    for t, edid in TOPICS.items():
        k = _new_key(pr)
        rec = qr.topic_record({'edid': edid, 'name': W[t], 'priority': 50.0, 'kind': 0, 'flags': {'top_level': t in TOP},
                               'quests': [{'quest': qkey, 'links': []}]})
        tkeys[t] = k
        known[k] = rec
        out.append({'op': 'record', 'key': k, 'record': rec})
    for t, edid in TALK_TOPICS.items():
        k = _mod_key(pr, edid, 'DIAL')
        tp = qr.topic_plain(json.loads(json.dumps(pr.records[k])))
        if not any(x['quest'] == qkey for x in tp['quests']):
            tp['quests'].append({'quest': qkey, 'links': []})
        trec = qr.topic_record(tp)
        trec['src'] = pr.records[k].get('src', '')
        out.append({'op': 'record', 'key': k, 'record': trec})
        tkeys[t] = k
    rep['made'] += [QUEST, SCRIPT]
    # the lines
    avk = lambda e: gd.key(next(f for f, (i, r) in gd.forms.items() if r.tag == 'AVIF' and gd.edid(f) == e))
    AVI = {'Barter': 32, 'Repair': 39}
    SKILL = {'Barter': avk('AVBarter'), 'Repair': avk('AVRepair')}
    item_key = {OIL: oil, KALA: gd.key(piratedeal._game(gd, KALA, 'MISC')), CELL: gd.key(piratedeal._game(gd, CELL, 'AMMO'))}
    storm = _mod_key(pr, STORM, 'GLOB')

    def conds(cs):
        o = []
        for c2 in cs:
            k = c2[0]
            if k == 'v':
                o.append(_cond(79, c2[2], c2[3], qkey, V[c2[1]]))
            elif k == 'perk':
                o.append(_cond(449, '==', c2[2], _mod_key(pr, TRAITS[c2[1]], 'PERK'), 0, 1))
            elif k == 'storm':
                o.append(_cond(74, '==', 1, storm))
            elif k == 'skill':
                o.append(_cond(14, c2[2], c2[3], AVI[c2[1]], 0, 1))
            elif k == 'items':
                o.append(_cond(47, c2[2], c2[3], item_key[c2[1]], 0, 1))
        return o
    who_key = {'keeper': keeper, 'trader_k': _mod_key(pr, KAHALA_TRADER, 'NPC_')}
    lines = []
    for who, topic, words, cs, end, skill, choices, bye in lines_spec():
        tp = qr.GREETING if topic == 'G' else tkeys[topic]
        l = aq.new_line_plain(gd, pr, tp, qkey, who_key[who], W[words], goodbye=bye, conditions=conds(cs))
        if skill:
            l['skill'] = SKILL[skill]
        if end:
            l['end'] = {'source': end, 'parts': None}
        l['choices'] = [tkeys[t] for t in choices]
        l.setdefault('begin', None)
        l.setdefault('end', None)
        lines.append(l)
    forms = PP._forms(gd, pr, ext, {x['key']: x['record'] for x in out if x['op'] == 'record'})
    full = json.loads(json.dumps(plain))
    errors = aq.compile_quest(full, forms)
    if errors:
        raise ValueError('%s: %s' % (QUEST, errors))
    compiled = []
    for l in lines:
        errors = aq.compile_line(l, forms)
        if errors:
            raise ValueError('%s: %s (%s)' % (errors[0]['where'], errors[0]['message'], l['responses'][0]['text'][:40]))
        compiled.append(qr.info_record(l))
    before = {k for k, r in pr.records.items() if r.get('type') == 'INFO'}
    pr.apply(LABEL, out)
    pr.apply(LABEL, [{'op': 'record', 'key': qkey, 'record': qr.quest_record(full)}] + [{'op': 'record_new', 'record': r} for r in compiled], merge=True)
    global VOICE_ONLY
    VOICE_ONLY = sorted(k for k, r in pr.records.items() if r.get('type') == 'INFO' and k not in before) or ['+NOTHING']
    rep.update({'lines': len(compiled), 'keeper at': [round(hx), round(hy)], 'face': gd.key(face), 'wrack': len(S['wrack'])})
    import os
    here = os.path.normcase(os.path.abspath(os.path.dirname(os.path.dirname(worthtalk.library_dir(pr)))))
    if REUSE_FROM and os.path.isdir(REUSE_FROM) and os.path.normcase(os.path.abspath(REUSE_FROM)) != here:
        got = worthtalk.reuse(gd, pr, REUSE_FROM, VOICE, only=set(VOICE_ONLY))
        rep['reused'] = {k: v for k, v in got.items() if k != 'missing'}
        VOICE_ONLY = got['missing'] or ['+NOTHING']
    del ac
    return rep


# ---------- the run-through ----------

class Game:
    def __init__(self):
        self.q = {v: 0 for v in ('met', 'asked', 'oilday', 'dark', 'done', 'lit', 'staged', 'night')}
        self.perks, self.storm = set(), False
        self.skills = {'Barter': 0, 'Repair': 0}
        self.items = {OIL: 0, KALA: 0, CELL: 0}
        self.stage, self.day, self.hour = 0, 0.0, 12

    def holds(self, c):
        ops = {'==': lambda a, b: a == b, '>=': lambda a, b: a >= b, '>': lambda a, b: a > b, '<': lambda a, b: a < b}
        k = c[0]
        if k == 'v':
            return ops[c[2]](self.q[c[1]], c[3])
        if k == 'perk':
            return (c[1] in self.perks) == bool(c[2])
        if k == 'storm':
            return self.storm
        if k == 'skill':
            return ops[c[2]](self.skills[c[1]], c[3])
        if k == 'items':
            return ops[c[2]](self.items[c[1]], c[3])
        raise KeyError(k)

    def run(self, src):
        lines = src.split('\n')
        i = 0
        while i < len(lines):
            t = lines[i].strip()
            if t.startswith('if %s.asked == 0' % QUEST):
                if self.q['asked'] != 0:
                    while lines[i].strip() != 'endif':
                        i += 1
            m = re.match(r'set %s\.(\w+) to (.+)' % QUEST, t)
            if m:
                self.q[m.group(1)] = float(eval(m.group(2).replace('GameDaysPassed', repr(self.day))))
            elif t.startswith('player.AddItem'):
                _p, it, n = t.split()
                self.items[it] = self.items.get(it, 0) + int(n)
            elif t.startswith('player.RemoveItem'):
                _p, it, n = t.split()
                self.items[it] -= int(n)
            i += 1

    def script(self):
        q = self.q
        if q['met'] == 1 and self.stage < 10:
            self.stage = 10
        if q['asked'] == 1 and self.stage < 20:
            self.stage = 20
        if q['asked'] == 1 and q['done'] == 0 and q['dark'] == 0 and self.day >= q['oilday']:
            q['dark'] = 1
            self.stage = 30
        if q['done'] > 0 and q['staged'] == 0:
            q['staged'] = 1
            q['dark'] = 0
            self.stage = 102 if q['done'] == 2 else 100
        night = self.hour >= DUSK or self.hour < DAWN
        q['lit'] = 1 if (night and q['dark'] == 0) else 0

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
            elif st[0] == 'ask':
                who = st[1]
                w, offered = g.say(st[1], st[2])
                log.append(w)
                if w is None:
                    return log + ['%s silent on %s' % (st[1], st[2])], False
            elif st[0] == 'pick':
                g.items[OIL] += st[1]
            elif st[0] == 'days':
                g.day += st[1]
                g.script()
            elif st[0] == 'hour':
                g.hour = st[1]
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
    K = ('talk', 'keeper')
    return {
        'the light burns at night before anyone asks (at rest)': ({}, [('hour', 22)], lambda g: g.q['lit'] == 1 and g.stage == 0),
        'and is out by day': ({}, [('hour', 12)], lambda g: g.q['lit'] == 0),
        'wrack: three cans from the shore': ({}, [K, 'worry', 'help', ('pick', 3), ('talk', 'keeper'), 'cans'],
                                             lambda g: g.stage == 100 and g.items[KALA] == PAY),
        'bought at the Kahala': ({'items': {CELL: 15}}, [K, 'worry', ('ask', 'trader_k', 'oil'), ('talk', 'keeper'), 'cans'],
                                 lambda g: g.stage == 100 and g.items[CELL] == 0),
        'haggled at the Kahala': ({'items': {CELL: 10}, 'skills': {'Barter': 45}}, [K, 'worry', ('ask', 'trader_k', 'oil'), 'haggle', ('talk', 'keeper'), 'cans'],
                                  lambda g: g.stage == 100 and g.items[CELL] == 0),
        'one found, the rest bought': ({'items': {CELL: 15}}, [K, 'worry', ('pick', 1), ('ask', 'trader_k', 'oil'), ('talk', 'keeper'), 'cans'],
                                       lambda g: g.stage == 100 and g.items[OIL] == 1),
        'rewired on power cells': ({'items': {CELL: 5}, 'skills': {'Repair': 55}}, [K, 'rewire'], lambda g: g.stage == 102 and g.items[KALA] == PAY_WIRED),
        'rewire fails, then oil': ({'items': {CELL: 5}}, [K, 'rewire', 'help', ('pick', 3), ('talk', 'keeper'), 'cans'], lambda g: g.stage == 100),
        'ignored: dark after three nights, lit again with oil': ({}, [K, 'worry', ('days', NIGHTS), ('hour', 22), ('pick', 3), ('talk', 'keeper'), 'cans', ('hour', 23)],
                                                                 lambda g: g.stage == 100 and g.q['lit'] == 1),
        'dark at night while ignored': ({}, [K, 'worry', ('days', NIGHTS), ('hour', 22)], lambda g: g.stage == 30 and g.q['lit'] == 0),
        'never asked: nothing runs out': ({}, [K, 'light', ('days', 10), ('hour', 22)], lambda g: g.q['lit'] == 1 and g.stage == 10),
        'too few cans': ({}, [K, 'worry', ('pick', 2), ('talk', 'keeper'), 'cans'], lambda g: g.stage == 20),
        'no cells at the Kahala': ({}, [K, 'worry', ('ask', 'trader_k', 'oil'), 'haggle'], lambda g: g.stage == 20),
        'dread name: frightened': ({'perks': {'dread'}}, [K], lambda g: True),
        "captain's kin: the court's own": ({'perks': {'kin'}}, [K], lambda g: True),
        'a storm: up the tower': ({'storm': True}, [K, 'flotilla'], lambda g: True),
        'done: he greets you after': ({'items': {CELL: 5}, 'skills': {'Repair': 60}}, [K, 'rewire', ('talk', 'keeper')], lambda g: True),
        'people worth talking to: news and the place': ({}, [('ask', 'keeper', 'new'), ('ask', 'keeper', 'place')], lambda g: True),
    }


def routes():
    R = {}
    first = {'dread name: frightened': 'hi_dread', "captain's kin: the court's own": 'hi_kin', 'a storm: up the tower': 'hi_storm',
             'done: he greets you after': 'back'}
    for name, (kw, steps, after) in _routes().items():
        g = Game()
        for k, v in kw.items():
            if k == 'perks':
                g.perks = set(v)
            elif k == 'storm':
                g.storm = v
            else:
                getattr(g, k).update(v)
        log, ok = play(g, steps)
        ok = ok and bool(after(g))
        if name in first:
            ok = ok and first[name] in log
        R[name] = (log, ok)
    return R
