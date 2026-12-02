"""People, names and trade for the Huáng's north (the user, 24 Nov 2026: "we should try to make the land available feel as
replete with activity and intrigue as possible"; the north the map grew over the Koʻolau had nobody in it).

northhuang.py laid Kailua's and Kāneʻohe's courtyards, fields and lean-tos on the ruins. This puts in, for each town:

- **a map marker** (`MARKER_TYPE` settlement, shown once found as the mod's others are) by the courtyards' middle, named
  as the mod names places (ASCII apostrophe: the game's font has no ʻokina or macron);
- **a Zhanglao** (elder) standing at the porch of the town's first red-roofed hall (the grander), facing the yard;
- **a Nongmin** in each courtyard, working (the game's raking and yard markers) and wandering 512;
- **farmers** in the biggest fields of the town's crops (maize, cane, tobacco, taro, banana: northhuang's), two fields;
- **two Shouwei** standing at the town's edge toward the pass its road climbs to (Kailua: the Pali; Kāneʻohe: the
  Likelike), and **one walking the courtyards** (the patrol package the Waimānalo patrols use, a ring through every yard);
- **a trader** (`TRADERS`): Kailua's sells silk and the Chinese guns with their rounds, Kāneʻohe's herbal medicine and the
  game's Antivenom (the pacing plan, section 3); each by a bamboo market stall when the town has one, with a merchant chest
  buried under them as the game buries its own, the game's services and "Let's trade." (the Waikiki people's topic). They
  deal with outsiders, so they speak short broken English (as Zhao Lei at the gate); everyone else is given Mandarin by
  huangland.lines / huangtalk after these ops are in.

And at each of the three checkpoints (Pali, Likelike, H-3: the Huáng hold all three, the user, 24 Nov 2026) two Shouwei
standing at the gate, one on each face of it beside the road, looking down the way each comes up (`CHECKPOINTS`).

Faces: every person a record of the mod's own whose look is one game face by template, never one face twice
(huangland.face_pool), with the game's ten Asian men's and ten women's character-creation faces after them (`PRESETS`:
each has its painted face in the game's files; their voice type is VoiceDoNotRecordM/F, so their lines are written
there). Nobody inside a building, everyone over a navmesh (activity.Ctx.spot), clear of every door and its arrival
(`DOOR_CLEAR`, the source plugin's doors too).

    plan(gd, pr)          {'towns': {name: {...}}, 'ctx'}: where everything goes
    ops(gd, pr, P)        (ops, plan, report): one Undo; plan for huangland.voice once applied (the traders' lines)
    check(gd, pr)         what must hold after: names, people per town, nobody near a door, every trader with a chest

Nothing about the story is new here: the Huáng hold the windward coast and farm it."""
import json
import math
import struct

import recordio

NORTH_Y = 102400.0                     # (the map's old top edge: the land north of it is what mapgrow added)
TOWN_AT = {'Kailua': (33559.0, 155222.0), "Kane'ohe": (-57575.0, 192869.0)}    # (northhuang's report: where each was named)
TOWN_REACH = 16000.0                   # (a town's courtyards: halls this near its middle)
FARM_REACH = {'Kailua': 17000.0, "Kane'ohe": 12000.0}                             # (northhuang.TOWNS' 'farm')
PASS = {'Kailua': 'Pali Checkpoint', "Kane'ohe": 'Likelike Checkpoint'}           # (the pass each town's road climbs to)
# the checkpoints northhuang stood where the Pali, Likelike and H-3 roads top out (gate across the road, walls, a bamboo
# tower, a marker): the Huáng hold all three (the user, 24 Nov 2026). Two Shouwei each, one on each face of the gate,
# beside the road and facing down it. marker name -> editor ID's middle word
CHECKPOINTS = {'Pali Checkpoint': 'Pali', 'Likelike Checkpoint': 'Likelike', 'H-3 Checkpoint': 'H3'}
GATE = 'FOLabSettlerGate2'
GATE_NEAR = 1500.0                     # (the gate this near its marker)
AT_GATE = [(260.0, 420.0), (-260.0, -420.0)]   # (across, along the road: one each side and each face of the gate)
CHECKPOINT_REACH = 6000.0              # (people this near a checkpoint's marker are that checkpoint's, in the check)
MARKER_TYPE, MARKER_FLAGS = 2, 2       # (settlement; shown once found, as the mod's other markers)
DOOR_CLEAR = 300.0                     # (nobody and no marker this near a door or where its door puts you)
HALLS = ('FOLabSettlerHall', 'FOLabSettlerHallRed')
STALL = 'FOLabBambooMarketStall'
STALL_REACH = 9000.0                   # (a market stall this near the courtyards is the trader's)
CROPS = {'maize': ('SCOLmaizeRow1b', 'SCOLmaizeRow2b'), 'tobacco': ('SCOLcoyoteTobaccoRow3sm',), 'taro': ('FOLabJungleTaro',),
         'cane': ('FOLabCropCaneRow',)}       # (banana groves left out: FOLabBeachBanana grows wild everywhere too)
FIELDS, FARMERS_EACH = 2, 1            # (fields with someone working them, people a field)
FIELD_CLUSTER = 900.0
YARD_MID = (0.0, -1050.0)              # (a courtyard's middle in its hall's frame: -y out of the porch, settlerset)
PORCH = (160.0, -800.0)                # (where the elder stands, beside the steps: huangland.WALK keeps the steps clear)
GUARD_OUT = (1400, 1700, 2000, 2400, 2800)
PRESETS = ['CGPresetAsianM%02d' % n for n in range(1, 11)] + ['CGPresetAsianF%02d' % n for n in range(1, 11)]
SANDBOX, STAY = 'DefaultSandboxEditorLocation512', 'DefaultStayAtEditorLocation'
QUEST = 'FOLabWaikikiPeople'
TRADE_TOPIC = 'FOLabWaikikiTrade'
BARTER_GOLD = 800
# the traders: (town, editor ID, name on screen (pinyin), sex, chest's editor ID, the game chest copied for its kind,
# [(item editor ID, how many)], {topic: words}); items of the mod's own by editor ID, the game's by editor ID too; a
# weapon's rounds are added by the weapon (ammo count after it)
TRADERS = [
    ('Kailua', 'FOLabHuangTraderKailua', 'Shangren', 'M', 'FOLabHuangTraderKailuaChest', 'VendorContainerChet',
     [('FOLabSilkGown', 2), ('FOLabChangshan', 2), ('FOLabOfficialsRobe', 1), ('FOLabHuangLamellar', 1),
      ('FOLabWeapQSZ92', 1, 48), ('FOLabWeapTYPE79', 1, 60), ('FOLabWeapTYPE81', 1, 90)],
     {'GREETING': "Silk. Guns. Bullets. You pay caps, you look.",
      'trade': "Look. Good price.",
      'HELLO': "You. Buy something?",
      'GOODBYE': "Come back. Bring caps.",
      'IdleChatter': "Good silk. Best silk."}),
    ("Kane'ohe", 'FOLabHuangHerbalistKaneohe', 'Yaoshi', 'F', 'FOLabHuangHerbalistKaneoheChest', 'VendorContainerDocMitchell',
     [('NVHealingPowder', 6), ('NVDLC02HealingPoultice', 3), ('NVAntivenom', 5), ('NVBitterDrink', 3), ('BrocFlower', 4), ('XanderRoot', 4)],
     {'GREETING': "Medicine. Powder, bitter drink, antivenom. For wound, for sting. You buy?",
      'trade': "Look. Take what you need.",
      'HELLO': "You hurt?",
      'GOODBYE': "Stay well.",
      'IdleChatter': "Sting is bad. Antivenom is good."}),
]


def _edid(pr, k):
    return recordio.field(pr.records.get(k) or {}, 'EDID') or ''


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _frame(p, lx, ly):
    rz = p[5] if len(p) > 5 else 0.0
    s = p[6] if len(p) > 6 else 1.0
    c, sn = math.cos(rz), math.sin(rz)
    lx, ly = lx * s, ly * s
    return p[0] + lx * c + ly * sn, p[1] - lx * sn + ly * c


def facing(frm, to):
    return math.atan2(to[0] - frm[0], to[1] - frm[1])


# ---------- what's there ----------

def doors(gd, pr, cells):
    """[(x, y, 'door'|'arrival')] in these cells: the mod's linked refs and the game's (source plugin's) doors with XTEL."""
    out = []
    mine = {}
    for ck in cells:
        for rk, r in ((pr.cells.get(ck) or {}).get('refs') or {}).items():
            mine[rk] = r
            p, t = r.get('p'), r.get('tel')
            if r.get('removed') or not p or not t:
                continue
            out.append((p[0], p[1], 'door'))
            if isinstance(t, dict) and t.get('p'):
                out.append((t['p'][0], t['p'][1], 'arrival'))
        try:
            cell = gd.from_key(ck)
        except (KeyError, ValueError):
            continue
        for rfid, entry in (gd.cell_refs.get(cell) or {}).items():
            k = gd.key(rfid)
            ch = mine.get(k) or {}
            if ch.get('removed') or ch.get('tel') is not None:
                continue
            _i, f = gd.ref_fields(entry)
            if 'XTEL' not in f or 'DATA' not in f:
                continue
            x, y = struct.unpack_from('<2f', f['DATA'])
            out.append((x, y, 'door'))
            ax, ay = struct.unpack_from('<2f', f['XTEL'], 4)
            out.append((ax, ay, 'arrival'))
    return out


def town_of(x, y):
    return min(TOWN_AT, key=lambda n: _dist((x, y), TOWN_AT[n]))


def plan(gd, pr):
    import activity
    import huangland as HL
    ctx = activity.Ctx(gd, pr)
    pool, used = HL.face_pool(gd, pr)
    races = {f: gd.edid(f) for f, (_i, r) in gd.forms.items() if r.tag == 'RACE'}
    import factionfolk as ff
    by_edid = {gd.edid(f): f for f, (_i, r) in gd.forms.items() if r.tag == 'NPC_' and (f >> 24) == 0 and (gd.edid(f) or '').startswith('CGPresetAsian')}
    for e in PRESETS:
        f = by_edid.get(e)
        if f is None:
            continue
        rec = recordio.load(gd, f)
        rn = recordio.field(rec, 'RNAM')
        race = races.get(gd.from_key(rn)) if rn else None
        sex = 'F' if ff._num(rec, 'ACBS', 'Flags') & 0x1 else 'M'
        if race and f not in pool.get((race, sex), []):
            pool.setdefault((race, sex), []).append(f)
    ctx._pool, ctx._used = pool, {u for u in used if u}
    # halls of the north, by town
    towns = {n: {'halls': [], 'stalls': [], 'crops': {}} for n in TOWN_AT}
    for e in HALLS:
        for _ck, p in ctx.refs.get(e, []):
            if p[1] >= NORTH_Y:
                n = town_of(p[0], p[1])
                if _dist(p, TOWN_AT[n]) <= TOWN_REACH:
                    towns[n]['halls'].append((e, p))
    for n, t in towns.items():
        if not t['halls']:
            raise ValueError('no Huáng halls at %s (northhuang first)' % n)
        t['halls'].sort(key=lambda h: (h[0] != 'FOLabSettlerHallRed', round(h[1][0]), round(h[1][1])))
        t['middle'] = (sum(p[0] for _e, p in t['halls']) / len(t['halls']), sum(p[1] for _e, p in t['halls']) / len(t['halls']))
        t['stalls'] = sorted((p for _ck, p in ctx.refs.get(STALL, []) if p[1] >= NORTH_Y and _dist(p, t['middle']) <= STALL_REACH),
                             key=lambda p: _dist(p, t['middle']))
        for crop, edids in CROPS.items():
            pts = [p for e in edids for _ck, p in ctx.refs.get(e, []) if p[1] >= NORTH_Y and town_of(p[0], p[1]) == n
                   and _dist(p, t['middle']) <= FARM_REACH[n]]
            if pts:
                t['crops'][crop] = pts
        t['pass'] = ctx.mk.get(PASS[n], (None, None))[1]
    cells = {ck for n, t in towns.items() for _e, p in t['halls'] for ck in _cells_round(ctx, p, 2)}
    for t in towns.values():
        for pts in t['crops'].values():
            for p in pts[::25]:
                cells |= set(_cells_round(ctx, p, 1))
    passes = {}
    for label in CHECKPOINTS:
        m = ctx.mk.get(label)
        if not m:
            continue
        gates = [p for _ck, p in ctx.refs.get(GATE, []) if _dist(p, m[1]) <= GATE_NEAR]
        if gates:
            passes[label] = {'gate': min(gates, key=lambda p: _dist(p, m[1])), 'marker': m[1]}
            cells |= set(_cells_round(ctx, passes[label]['gate'], 1))
    hz = doors(gd, pr, cells)
    P = {'towns': towns, 'passes': passes, 'ctx': ctx, 'doors': hz, 'held': []}
    for n, t in towns.items():
        _place_town(P, n, t)
    for label, c in passes.items():
        _place_pass(P, label, c)
    return P


def _place_pass(P, label, c):
    """c['spots'] = [((x, y, z), facing)]: a Shouwei each side of the gate, beside the road, looking down it."""
    g = c['gate']
    rz = g[5] if len(g) > 5 else 0.0
    ux, uy = math.sin(rz), math.cos(rz)                 # (along the road through the gate)
    c['spots'] = []
    for across, along in AT_GATE:
        x = g[0] + ux * along + uy * across
        y = g[1] + uy * along - ux * across
        s = _spot(P, x, y, label + ' guard', radii=(0, 80, 160, 240, 340), turns=8, apart=200.0)
        if s:
            out = 1.0 if along > 0 else -1.0
            c['spots'].append((s, math.atan2(ux * out, uy * out)))


def _cells_round(ctx, p, r):
    cx, cy = int(p[0] // 4096), int(p[1] // 4096)
    out = []
    for i in range(cx - r, cx + r + 1):
        for j in range(cy - r, cy + r + 1):
            c = ctx.grid.get((i, j))
            if c is not None:
                out.append(ctx.gd.key(c))
    return out


def _clear(P, x, y, why):
    best = min(((_dist((x, y), d), d[2]) for d in P['doors']), default=(1e18, None))
    if best[0] < DOOR_CLEAR:
        P['held'].append({'at': [round(x), round(y)], 'what': why, 'why': '%s %d away' % (best[1], best[0])})
        return False
    return True


def _spot(P, x, y, why, radii=(0, 120, 240, 360, 500), turns=10, apart=200.0):
    """(x, y, z) open ground over a navmesh near (x, y), clear of doors, or None."""
    ctx = P['ctx']
    for r in radii:
        for t in range(turns if r else 1):
            a = (t + 0.41 * (r // 100)) * 2 * math.pi / turns
            px, py = x + r * math.sin(a), y + r * math.cos(a)
            if not _clear(P, px, py, why):
                continue
            s = ctx.spot(px, py, apart)
            if s:
                return s
    return None


def _place_town(P, n, t):
    """Spots for one town: t['spots'] = {'marker', 'elder', 'yard': [...], 'farm': [(spot, row)], 'guard': [...], 'ring':
    [...], 'trader'}."""
    ctx = P['ctx']
    S = t['spots'] = {'yard': [], 'farm': [], 'guard': [], 'ring': []}
    mx, my = t['middle']
    S['marker'] = _spot(P, mx, my, n + ' marker', radii=(0, 200, 400, 700, 1000, 1400, 1900, 2500), turns=12, apart=0.0)
    e0, h0 = t['halls'][0]
    ex, ey = _frame(h0, *PORCH)
    S['elder'] = _spot(P, ex, ey, n + ' elder', radii=(0, 80, 160, 240), turns=8)
    S['elder_faces'] = _frame(h0, 0.0, -1500.0)
    for e, h in t['halls']:
        yx, yy = _frame(h, *YARD_MID)
        s = _spot(P, yx, yy, n + ' yard', radii=(0, 120, 240, 360), turns=10)
        if s:
            S['yard'].append((s, (yx, yy), e))
    # fields: the biggest clusters of the town's crops, a farmer beside a row nearest each one's middle
    import activity
    fields = []
    for crop, pts in t['crops'].items():
        for g in activity.clusters(pts, reach=FIELD_CLUSTER):
            fields.append((len(g), crop, g))
    fields.sort(key=lambda f: -f[0])
    done = 0
    for size, crop, g in fields:
        if done >= FIELDS:
            break
        fmx, fmy = activity.middle_of(g)
        rows = sorted(g, key=lambda p: _dist(p, (fmx, fmy)))
        got = []
        for p in rows[:40]:
            for dx, dy in ((110, 0), (-110, 0), (0, 110), (0, -110)):
                s = _spot(P, p[0] + dx, p[1] + dy, n + ' field', radii=(0,), apart=250.0)
                if s:
                    got.append((s, p, crop))
                    break
            if len(got) >= FARMERS_EACH + 1:
                break
        if len(got) >= FARMERS_EACH:
            S['farm'].append(got)
            done += 1
    # guards: at the edge of town toward the pass, facing out along the way to it
    if t['pass']:
        px, py = t['pass'][:2]
        edge = min(((_frame(h, *YARD_MID)) for _e, h in t['halls']), key=lambda q: _dist(q, (px, py)))
        d = _dist(edge, (px, py)) or 1.0
        ux, uy = (px - edge[0]) / d, (py - edge[1]) / d
        for r in GUARD_OUT:
            if len(S['guard']) >= 2:
                break
            cx, cy = edge[0] + ux * r, edge[1] + uy * r
            for side in (1, -1):
                if len(S['guard']) >= 2:
                    break
                s = _spot(P, cx - uy * 160 * side, cy + ux * 160 * side, n + ' guard', radii=(0, 120, 240), turns=8, apart=250.0)
                if s:
                    S['guard'].append((s, facing(s[:2], (px, py))))
    # the patrol: a ring through the yards, round the town's middle
    ring = sorted([s for s, _m, _e in S['yard']], key=lambda s: math.atan2(s[1] - my, s[0] - mx))
    if len(ring) >= 3:
        S['ring'] = [(s[0] + 90, s[1], s[2]) for s in ring]
    # the trader: by a market stall (its front, -y), else beside the second yard's hall
    tr = next((x for x in TRADERS if x[0] == n), None)
    S['trader'] = None
    if tr:
        for st in t['stalls']:
            fx, fy = _frame(st, 0.0, -260.0)
            s = _spot(P, fx, fy, n + ' trader', radii=(0, 100, 200, 300), turns=8)
            if s:
                S['trader'] = (s, facing(s[:2], st[:2]) + math.pi)
                break
        if S['trader'] is None and len(t['halls']) > 1:
            _e, h = t['halls'][1]
            fx, fy = _frame(h, -520.0, -900.0)
            s = _spot(P, fx, fy, n + ' trader', radii=(0, 120, 240, 360), turns=10)
            if s:
                S['trader'] = (s, facing(s[:2], _frame(h, 0.0, -1500.0)))


# ---------- records ----------

def _game(gd, edid, tags):
    f = next((f for f, (_i, r) in gd.forms.items() if r.tag in tags and gd.edid(f) == edid), None)
    if f is None:
        raise ValueError('the game has no %s' % edid)
    return f


def _item_key(gd, pr, edid):
    import factionfolk as ff
    k = ff._mod_key(pr, edid)
    return k or gd.key(_game(gd, edid, ('ARMO', 'WEAP', 'ALCH', 'AMMO', 'MISC', 'INGR', 'BOOK', 'LVLI')))


def chest(gd, pr, edid, like, items):
    """A merchant chest of the mod's own: the game's chest of that kind copied, its contents ours (restocked as the game's)."""
    import api_characters as ac
    import factionfolk as ff
    rec = recordio.load(gd, _game(gd, like, ('CONT',)))
    rec['src'] = ''
    rec['subs'] = [s for s in rec['subs'] if s['tag'] not in ('CNTO', 'COED')]
    recordio.set_field(rec, 'EDID', edid, label='Editor ID')
    for it in items:
        key = _item_key(gd, pr, it[0])
        for k, n in [(key, it[1])] + ([(ff._ammo_of(gd, pr, key), it[2])] if len(it) > 2 else []):
            if not k:
                continue
            s = ff._sub('CONT', 'CNTO', struct.pack('<Ii', 0, n))
            ff._set_link(s, k)
            ac.insert(rec, s)
    return rec


def _person(gd, pr, ctx, group, edid, name, sex, package, extra_items=()):
    """One Huáng: a free face of that sex (the other if none), dressed as factionfolk's group, armed as its guards."""
    import factionfolk as ff
    g = ff.GROUPS[group]
    face = ctx.free_face(g['races'], sex) or ctx.free_face(g['races'], 'F' if sex == 'M' else 'M')
    if face is None and group == 'huang_elder':
        face = ctx.free_face(('Asian',), sex) or ctx.free_face(('Asian',), 'F' if sex == 'M' else 'M')
    if face is None and group == 'huang_guard':          # (the young faces used up: an older Shouwei)
        face = ctx.free_face(('AsianOld',), sex) or ctx.free_face(('AsianOld',), 'F' if sex == 'M' else 'M')
    if face is None:
        return None
    fem = ff._num(recordio.load(gd, face), 'ACBS', 'Flags') & 0x1
    items = [(ff._item(gd, pr, e), 1) for e in g['wear']['F' if fem else 'M']] + list(extra_items)
    game_pack = package if not package.startswith('+') else SANDBOX
    fac = ff._mod_key(pr, ff.FACTIONS['huang'][0], 'FACT')
    rec = ff.person(gd, pr, face, edid, name, dict(g, package=game_pack), items, [], fac)
    if package.startswith('+'):
        for s in rec['subs']:
            if s['tag'] == 'PKID':
                s['value'] = package
    return rec


def _arms(gd, pr, weap_edid, ammo):
    import factionfolk as ff
    w = ff._mod_key(pr, weap_edid, 'WEAP')
    if not w:
        return []
    out = [(w, 1)]
    a = ff._ammo_of(gd, pr, w)
    if a and ammo:
        out.append((a, ammo))
    return out


def ops(gd, pr, P):
    """(ops, plan, report). plan: [(line key, response number, None)] the traders' English lines, for huangland.voice."""
    import activity
    import api_characters as ac
    import api_quests as aq
    import questrec as qr
    import scriptc
    import waikikilife as WL
    import worldrec
    ctx = P['ctx']
    if any(e.startswith(('FOLabHuangElderKailua', 'FOLabHuangTraderKailua')) for e in ctx.edids):
        raise ValueError('the north already has its people (Undo first)')
    o = activity.Out(ctx)
    rep = {'towns': {}, 'held': P['held'], 'no face left': 0}
    pack = ctx.edids.get('FOLabPatrolPackage')
    quest = ctx.edids.get(QUEST)
    trade = ctx.edids.get(TRADE_TOPIC)
    if not (pack and quest and trade):
        raise ValueError('the mod lacks FOLabPatrolPackage, %s or %s' % (QUEST, TRADE_TOPIC))
    guns = ['FOLabWeapTYPE81', 'FOLabWeapTYPE79', 'FOLabWeapTYPE81', 'FOLabWeapQSZ92']
    lines, plan = [], []
    world = ctx.world
    n_guard = [0]

    def made(group, edid, name, sex, package, items=()):
        rec = _person(gd, pr, ctx, group, edid, name, sex, package, items)
        if rec is None:
            rep['no face left'] += 1
            return None
        return o.keys.add(rec)

    def guard_items():
        n_guard[0] += 1
        w = guns[n_guard[0] % len(guns)]
        return _arms(gd, pr, w, 60 if w != 'FOLabWeapQSZ92' else 36)
    for n, t in P['towns'].items():
        S = t['spots']
        tag = 'Kailua' if n == 'Kailua' else 'Kaneohe'
        r = rep['towns'][n] = {'courtyards': len(t['halls']), 'crops': {c: len(v) for c, v in t['crops'].items()}}
        # the map marker
        if S['marker']:
            x, y, z = S['marker']
            o.ops.append(worldrec.marker_op(gd, world, [round(x, 1), round(y, 1), round(z + 60, 1)], n, MARKER_TYPE, flags=MARKER_FLAGS))
            r['marker'] = [round(x), round(y), round(z)]
        # the elder
        if S['elder']:
            k = made('huang_elder', 'FOLabHuangElder' + tag, 'Zhanglao', 'M', STAY, _arms(gd, pr, 'FOLabWeapQSZ92', 24))
            if k:
                x, y, z = S['elder']
                o.person_rec(k, x, y, z, facing((x, y), S['elder_faces']), 'elder')
        # a Nongmin in each courtyard, working
        for i, (s, mid, e) in enumerate(S['yard']):
            x, y, z = s
            o.marker(('rake', 'yard')[i % 2], x, y, z, facing((x, y), mid))
            k = made('huang_folk', 'FOLabNongmin%s%02d' % (tag, i + 1), 'Nongmin', 'FMF'[i % 3], SANDBOX)
            if k:
                o.person_rec(k, x, y, z, facing((x, y), mid), 'nongmin')
        # farmers
        f_n = 0
        for got in S['farm']:
            for j, (s, row, crop) in enumerate(got):
                x, y, z = s
                o.marker(('rake', 'water', 'yard')[j % 3], x, y, z, facing((x, y), row[:2]))
            for s, row, crop in got[:FARMERS_EACH]:
                f_n += 1
                k = made('huang_folk', 'FOLabNongmin%sFarm%02d' % (tag, f_n), 'Nongmin', 'MF'[f_n % 2], 'DefaultSandboxEditorLocation1024')
                if k:
                    x, y, z = s
                    o.person_rec(k, x, y, z, facing((x, y), row[:2]), 'farmer (%s)' % crop)
        # Shouwei at the edge of town, and one walking the yards
        for i, (s, rz) in enumerate(S['guard']):
            k = made('huang_guard', 'FOLabHuangGuard%s%02d' % (tag, i + 1), 'Shouwei', 'M', STAY, guard_items())
            if k:
                x, y, z = s
                o.person_rec(k, x, y, z, rz, 'guard')
        if S['ring']:
            k = made('huang_guard', 'FOLabPatrolShouwei%s01' % tag, 'Shouwei', 'M', pack, guard_items())
            if k:
                activity._patrol_ring(ctx, o, k, S['ring'])
        # the trader
        tr = next((x for x in TRADERS if x[0] == n), None)
        if tr and S['trader']:
            _town, edid, name, sex, chest_edid, like, items, words = tr
            ck_rec = o.keys.add(chest(gd, pr, chest_edid, like, items))
            rec = _person(gd, pr, ctx, 'huang_folk', edid, name, sex, STAY)
            if rec is None:
                rep['no face left'] += 1
            else:
                ac.set_num(rec, 'AIDT', 'Services', WL._services(gd))
                ac.set_num(rec, 'ACBS', 'Barter gold', BARTER_GOLD)
                who = o.keys.add(rec)
                (x, y, z), rz = S['trader']
                chest_ref = activity._new_key(pr)
                o.ops.append({'op': 'place', 'cell': ctx.cell(x, y), 'key': chest_ref,
                              'ref': {'base': ck_rec, 'p': [round(x, 1), round(y, 1), round(z - 400, 1), 0.0, 0.0, 0.0], 's': 1.0, 'persistent': True}})
                o.ops.append({'op': 'place', 'cell': ctx.cell(x, y), 'key': activity._new_key(pr),
                              'ref': {'base': who, 'p': [round(x, 1), round(y, 1), round(z + 4, 1), 0.0, 0.0, round(rz, 4)], 's': 1.0,
                                      'persistent': True, 'merchant': chest_ref}})
                o.count['trader'] = o.count.get('trader', 0) + 1
                barter = {'source': 'ShowBarterMenu', 'parts': aq.compile_parts('ShowBarterMenu', scriptc.GameForms(gd))}
                for topic, text in words.items():
                    tk = trade if topic == 'trade' else _topic(gd, topic)
                    plain = aq.new_line_plain(gd, pr, tk, quest, who, text)
                    plain = dict(plain, begin=None, end=barter if topic == 'trade' else None)
                    lk = activity._new_key(pr)
                    lines.append({'op': 'record', 'key': lk, 'record': qr.info_record(plain)})
                    for resp in plain['responses']:
                        plan.append((lk, resp['number'], None))
                r['trader'] = {'name': name, 'at': [round(x), round(y), round(z)], 'stock': [i[0] for i in items]}
        r['spots'] = {'marker': bool(S['marker']), 'elder': bool(S['elder']), 'yards': len(S['yard']), 'fields': len(S['farm']),
                      'guards': len(S['guard']), 'ring': len(S['ring']), 'trader': bool(S['trader'])}
    # the checkpoints
    rep['checkpoints'] = {}
    for label, c in P.get('passes', {}).items():
        put = 0
        for i, (s, rz) in enumerate(c['spots']):
            k = made('huang_guard', 'FOLabHuangGuard%s%02d' % (CHECKPOINTS[label], i + 1), 'Shouwei', 'M', STAY, guard_items())
            if k:
                x, y, z = s
                o.person_rec(k, x, y, z, rz, 'checkpoint guard')
                put += 1
        rep['checkpoints'][label] = {'gate': [round(v) for v in c['gate'][:3]], 'guards': put}
    out, rep2 = o.done(rep)
    rep2['lines'] = len(lines)
    return out + lines, plan, rep2


def _topic(gd, name):
    return gd.key(next(f for f, (_i, r) in gd.forms.items() if r.tag == 'DIAL' and (f >> 24) == 0 and gd.edid(f) == name))


def people(pr):
    """{key: editor ID} of the north's Huáng this made (huangland.lines / huangtalk take these, traders apart)."""
    return {k: _edid(pr, k) for k, r in pr.records.items() if r.get('type') == 'NPC_'
            and _edid(pr, k).startswith(('FOLabHuangElderKailua', 'FOLabHuangElderKaneohe', 'FOLabNongminKailua', 'FOLabNongminKaneohe',
                                         'FOLabHuangGuardKailua', 'FOLabHuangGuardKaneohe', 'FOLabPatrolShouweiKailua',
                                         'FOLabPatrolShouweiKaneohe') + tuple('FOLabHuangGuard%s0' % w for w in CHECKPOINTS.values()))}


# ---------- after ----------

def check(gd, pr):
    """What must hold once applied: a marker per town, people placed per town (none within DOOR_CLEAR of a door or its
    arrival), every trader with a merchant chest that has stock, no face twice among the mod's people."""
    import activity
    import factionfolk as ff
    ctx = activity.Ctx(gd, pr)
    out = {'markers': {}, 'people': {}, 'near doors': [], 'traders': {}, 'faces twice': []}
    mk = ff._markers(pr)
    for n in TOWN_AT:
        out['markers'][n] = [round(v) for v in mk[n][1][:3]] if n in mk else None
    mine = people(pr)
    mine.update({k: _edid(pr, k) for k, r in pr.records.items() if r.get('type') == 'NPC_' and _edid(pr, k).startswith(tuple(t[1] for t in TRADERS))})
    placed = []
    for ck, c in pr.cells.items():
        for rk, r in (c.get('refs') or {}).items():
            if r.get('base') in mine and not r.get('removed') and r.get('p'):
                placed.append((ck, rk, r))
    cells = {ck for ck, _rk, _r in placed}
    hz = doors(gd, pr, {k for ck in cells for k in _cells_round(ctx, _xy_of(gd, ck), 1)})
    for ck, rk, r in placed:
        p = r['p']
        n = next((lb for lb in CHECKPOINTS if lb in mk and _dist(p, mk[lb][1]) <= CHECKPOINT_REACH), None) or town_of(p[0], p[1])
        out['people'][n] = out['people'].get(n, 0) + 1
        d = min((_dist(p, h) for h in hz), default=1e18)
        if d < DOOR_CLEAR - 1:
            out['near doors'].append([mine[r['base']], round(d)])
        if r.get('merchant'):
            ch = ((pr.cells.get(ck) or {}).get('refs') or {}).get(r['merchant'])
            base = ch.get('base') if ch else None
            stock = sum(1 for s in (pr.records.get(base) or {}).get('subs', ()) if s['tag'] == 'CNTO')
            out['traders'][mine[r['base']]] = {'chest': bool(ch), 'stock lines': stock}
    seen = {}
    for k, rec in pr.records.items():
        t = recordio.field(rec, 'TPLT') if rec.get('type') == 'NPC_' else None
        if t and not t.startswith('+'):
            try:
                if gd.forms[gd.from_key(t)][1].tag == 'NPC_':
                    seen.setdefault(t, []).append(_edid(pr, k))
            except (KeyError, ValueError):
                pass
    out['faces twice'] = [v for v in seen.values() if len(v) > 1 and any(e in mine.values() for e in v)]
    return out


def _xy_of(gd, ck):
    c = gd.from_key(ck)
    xy = gd.cell_grid(c)
    return ((xy[0] + 0.5) * 4096.0, (xy[1] + 0.5) * 4096.0) if xy else (0.0, 0.0)
