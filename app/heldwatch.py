"""The court's own people in its held lands, as dangers and as jobs you can take (the Workshop for the user, 25 Nov 2026:
"build the held-land dangers"; "you can work with them and follow them to the court?"). Decided lore:
docs/waikiki-story-plan.md, "How the areas work" 2 and 3:
- tribute day comes round every few weeks; before it, nerves and catchers out; on the day, the collectors on the roads;
- the people trade runs from the valleys to the Kahuna, then to the pirates at the ship.

The last leg, the pirates taking people up Palolo to the Vault, is the main story's secret: **not built here**. The chain
stops at the handover at the ship, and what comes after is the user's call.

**The tribute cycle:** `CYCLE` game days. Day `TRIBUTE` of each cycle is tribute day (the whole days passed, counted
from 0, leave TRIBUTE over); the `BEFORE` days ahead of it are when the catchers are out. Each step's quest script
enables its people on their days and disables them on the rest (named persistent refs).

**Held land:** the court's land on the concept map (territory.Map: 'court'), but not the safe land round the hotels
and the Missouri: farther than `SAFE_CELLS` cells from `SAFE_FROM` and Waikiki's hotel markers, outside activity's
Waikiki circle, and away from the start. Nobody here stands in safe land. The only exceptions are the walks' own ends:
the catchers' round ends at the court's holding place, the cages in the Natatorium's park ("where people wait for the
ship", decided), and the collectors' round ends at the Royal Hawaiian's tribute yard.

## Catchers (step `catchers`)
There are `CATCHERS` bands of a leader and `CREW` men: court fighters in FOLabCatchersFaction, neutral to you until a
fight, allied to the court's faction, and tied to the court's reputation, so killing them is infamy. Each band walks a
ring round its hunting ground, then to the cages and back (the game's patrol package on linked markers). Trailing
them at a distance (sneaking) shows where they go.

The leader stops you within `HAIL`, once a game day:
- at night (`NIGHT`), or at any hour once the court watches you closely (band 0-1 of FOLabNameOnWater, repstanding);
- never in safe land, and never while you're on a catch.

With the court's favour (band 3-4) he nods you through and offers you work. Otherwise:

| Choice | Check | Pass | Fail |
|---|---|---|---|
| "I'm known at the court." | Speech `SHOW_FAVOUR` | let go; court +2 | "pay, or come along" |
| "Take these and forget you saw me." | `PAY` Stimpaks | let go | "then you come along" |
| "All right. I'll come quietly." | - | taken to the cages; court -5 [proposal] | - |
| "No." | - | a fight; court -10 | - |
| "I'd rather work with you. Let me help." | Speech `JOIN` (none with the court's favour) | joined: A Catch | "pay, or come along" |

**A Catch (quest FOLabACatch), a job.** Each band has someone nobody will miss in its land (`FOLabCatchDrifterNN`: a
person of their own, enabled when you join that band). Once each:
1. Help take them: you talk to them, "You're coming with us", and they follow you (the game's follow-the-player
   package, added by script).
2. Walk them to the court's holding place, the cages at the Natatorium.
3. Be there on tribute night, when they're handed to the pirates at the ship (they go aboard: disabled).
4. You're paid (`CATCH_PAY`), court fame +1, court +5, karma -50 [proposal: it's dark work].

Or turn on the catchers at any point before the cages: "Run. Now." They're freed, the band turns on you, court infamy
+1, court -10. The freed person stays in their land and remembers you.

## Tribute-day collectors (step `collectors`)
There are `COLLECTORS` pairs of a Tribute Collector and a porter, in FOLabCollectorsFaction (as above), carrying goods
(`GOODS`). They're out on tribute day only. Each pair walks from one held settlement to another along FOLab's roads,
then to the Royal Hawaiian's tribute yard, and round again. You can:
- **Hide:** the collector hails you only if he sees you (GetDetected).
- **Help:** "Add this to the Kahuna's share" (`HELP` Stimpak): court fame +1, court +3.
- **Guard the round:** "Need a guard for the round?" Anyone the court isn't watching closely can (band 1 or more).
  This is the job **Tribute Day (quest FOLabTributeGuard)**:
  1. Walk the round with them. Each settlement hands over its share, a journal line each. On every third round the
     second settlement also gives a person (`FOLabTitheNN`), who waits at the cages until the next tribute night.
  2. At the tribute yard, take the round's tally to the tribute office in the Royal Hawaiian, where the ledger is: a
     menu item added to the Tribute Ledger terminal (tributeledger.py) when the mod has it, else the collector takes it
     at the yard.
  3. You're paid (`GUARD_PAY`): court fame +1, court +5. From then on the collectors take you on any tribute day.
- **Rob:** "Hand it all over." Speech `ROB` (or `ROB_ARMED` with a weapon out): their goods are yours, court infamy +1,
  court -10. A fail is a fight.
- Or let them by.

Every line is voiced by the step (VOICE: each person a record of their own, so a voice of their own; voicelines gives
a speaker with none one from the English pools). No line says goodbye (a closing line's script may not run).

    step(name).plan(gd, pr)       {'rows': [...], 'skipped': [...], 'world', ...}
    step(name).apply(pr, gd, P)   one Undo
"""
import json
import math

import recordio

CYCLE, TRIBUTE, BEFORE = 21, 20, (17, 18, 19)
SAFE_CELLS = 2.6                        # (the safe land: this many cells round the hotels and the Missouri)
SAFE_FROM = ('The Royal Hawaiian', 'USS Missouri', 'The Moana', 'The Kilauea', 'Kahuna Palms')   # (the hotels and the ship)
AVOID = (("Koko Marina", 9000.0), ('Kahala Reef', 9000.0), ("Crow's Nest", 9000.0), ("Makapu'u Gate", 9000.0),
         ("Settlers' Watchtower", 9000.0), ('Border Post', 9000.0), ('Hanauma Bay', 15000.0),
         ('Waystation', 12000.0), ('Vespid Nest', 9000.0))   # (the pirates' and the Huang's own places; the Palolo road's waystation; others' dangers)
SAFE_MARGIN = 2500.0                    # (a band walks no nearer the safe land than this)
RAIDER_CLEAR = 5000.0                   # (the collectors' road keeps this far from raider camps)
TOWN_NEAR = 15000.0                     # (a band's ground is this near a held settlement or camp)
PEOPLE_CLEAR = 2500.0                   # (a band's ground and the one they're after: this far from anyone standing)
HOLD_AT = ('Natatorium', 'Waikiki Natatorium')     # (the court's holding place: the cages by these)
HOLD_NEAR = 3000.0
TOWN_ROUTES = (("Manoa Squatters' Camp", 'The Tanks'), ('Alewa Fort', 'Pacific Heights Beacon'))   # (payers in the ledger)
HOTEL_NEAR = 16000.0                    # (a marker naming a hotel this near the Royal Hawaiian is one of Waikiki's hotels)
MARKER_CLEAR = 3000.0                   # (off every settlement, quest place and camp: the map's markers)
START_CLEAR = 15000.0
HAIL = 700.0
SPEECH = 43
SKILLS = {'Explosives': 35, 'Lockpick': 36, 'Medicine': 37, 'Repair': 39, 'Speech': 43}   # (actor value codes, Barter 32 on)
NIGHT = (20, 5)                         # (from 8 in the evening to 5 in the morning)
NEAR = 600                              # (a walker this near a point has reached it)

CATCHERS, CREW, CATCH_APART = 4, 2, 12000.0
RING = (900.0, 1300.0)                  # (a band's hunting ring: this far round its spot)
DRIFTER_AWAY = (1600.0, 2000.0, 2500.0)  # (the one they're after: this far from the ring's middle)
SHOW_FAVOUR, PAY, JOIN = 50, 2, 40
FAVOUR_LOW, FAVOUR_HIGH = 1, 3          # (FOLabNameOnWater.bandcourt: 0-1 watched closely; 3-4 the court's favour)
REFUSED, TAKEN, SHOWN, CAUGHT, FREED = -10, -5, 2, 5, -10
CATCH_PAY = [('ALCH', 'Stimpak', 3), ('ALCH', 'WaterPurified', 2)]
KARMA = -50
COUGH, SICK, PICK = 40, 50, 50          # (Medicine: you feign the sickness; the one they're after passed off as sick; Lockpick: the cage)

COLLECTORS = 2
ROUTE_STEP = 2500.0
TOWN_APART = 6000.0
HELP, ROB, ROB_ARMED = 1, 55, 40
HELPED, ROBBED, GUARDED = 3, -10, 5
WIRED, MEND, TITHE_PICK = 50, 45, 50    # (Explosives: the goods 'wired'; Repair: the porter's pack frame; Lockpick: a tithe's cage)
GOODS = [('ALCH', 'WaterPurified', 3), ('ALCH', 'Stimpak', 2), ('ALCH', 'NukaCola', 2), ('ALCH', 'Beer', 2), ('MISC', 'SensorModule', 1)]
GUARD_PAY = [('ALCH', 'Stimpak', 2), ('ALCH', 'WaterPurified', 2)]
TITHE_EVERY = 3
YARD_GOODS = ('CrateGenericNV', 'NVWaterCrateSqr01', 'CrateLarge01', 'Barrel03static', 'NVMilitaryCrate')

FACTIONS = {'catchers': ('FOLabCatchersFaction', 'Catchers'), 'collectors': ('FOLabCollectorsFaction', "The Kahuna's Collectors")}
LEDGER_TERMINAL = 'FOLabTributeLedgerTerminal'

WORDS = {
    'c_nod': "Kahuna's friend. Go on. We're not here for you.",
    'c_hold': "Out late, stranger. Nobody's going to miss you, are they?",
    'c_hold_low': "You. The court's had word about you. You'll do nicely.",
    'favour': "I'm known at the court. Ask the Kahuna's men.",
    'favour_yes': "[SUCCEEDED] Hm. Maybe you are. Walk on, and walk quick.",
    'favour_no': "[FAILED] Nobody at court knows that face. Pay, or come along.",
    'pay': "Take these and forget you saw me.",
    'pay_yes': "Never saw you. Go.",
    'pay_no': "Nothing? Then you come along with us.",
    'come': "All right. I'll come quietly.",
    'come_yes': "Smart. Hands where we can see them.",
    'refuse': "No.",
    'refuse_yes': "Then we do this the hard way.",
    'join': "I'd rather work with you. Let me help.",
    'join_yes': "Good. There's one out by the road we've had our eye on. Nobody'll miss them. Bring them in.",
    'join_check': "[SUCCEEDED] Fine. You do the talking, we'll be close. There's one out by the road. Bring them in.",
    'join_no': "[FAILED] You? You'd run at the first sign of trouble. Pay, or come along.",
    'd_hello': "What do you want? I've got nothing worth taking.",
    'd_walk': "Please. Let me go. Nobody has to know.",
    'd_caged': "What happens now? Where are they taking us?",
    'd_freed': "You. You're the one who cut me loose. I won't forget it.",
    'take': "You're coming with us.",
    'take_yes': "All right. All right. I'm coming.",
    'keep': "Keep walking.",
    'keep_yes': "...",
    'free': "Run. Now, while they're not looking.",
    'free_yes': "Thank you. I won't forget this.",
    't_hail': "Tribute for the Kahuna. Stand aside.",
    't_hail_known': "Tribute day. Walking the round with us again?",
    'help': "Here. Add this to the Kahuna's share.",
    'help_yes': "The court won't forget it. Neither will I.",
    'help_no': "Add what? You've got nothing to give.",
    'guard': "Need a guard for the round?",
    'guard_yes': "Could use one. Stay close. The settlements first, then the yard at the Royal Hawaiian.",
    'guard_no': "From you? The court's had word about you. No.",
    'rob': "Hand it all over. Now.",
    'rob_yes': "[SUCCEEDED] Take it! It's not worth dying for.",
    'rob_no': "[FAILED] Rob the Kahuna? You're a dead man.",
    'pass': "Go on, then.",
    'pass_yes': "Keep walking.",
    'tithe': "They took me for the quota. Nobody argued. Nobody ever does.",
    'cough': "(Cough.) Keep back. I caught the sickness off the last ship.",
    'cough_yes': "[SUCCEEDED] Get away from us. Go on, get! And keep that cough off the road.",
    'cough_no': "[FAILED] That's no sickness. Nice try. Pay, or come along.",
    'sick': "Hold still. If they think you've got the wasting sickness, nobody will want you aboard.",
    'sick_yes': "[SUCCEEDED] The catchers backed right off. They won't come near me now. Thank you.",
    'sick_no': "[FAILED] They looked twice and laughed. That won't work on them.",
    'pick': "Keep still. I'll have this cage open.",
    'pick_yes': "[SUCCEEDED] It's open. I'm gone before anyone sees. Thank you.",
    'pick_no': "[FAILED] It's no good. The lock's too stiff, and someone's coming.",
    'wired': "See that wire on the crate? Leave the goods and walk away, or we all go up.",
    'wired_yes': "[SUCCEEDED] All right! All right. Take it. Just don't touch anything.",
    'wired_no': "[FAILED] There's no wire. You think I'm stupid? Get them!",
    'mend': "Your porter's pack frame is about to give. Let me fix it.",
    'mend_yes': "[SUCCEEDED] Good as new. The court will hear you helped the round.",
    'mend_no': "[FAILED] Leave it. You'd only make it worse.",
    'tally_yard': "Here's your share. Come and find us next tribute day.",
}
DRIFTER_NAMES = ['Drifter', 'Stranger', 'Beachcomber', 'Wanderer']     # [proposal] (people nobody will miss: no names)


def _mod_key(pr, edid, tag=None):
    return next((k for k, r in pr.records.items() if (tag is None or r.get('type') == tag) and recordio.field(r, 'EDID') == edid), None)


def _cond(fn, op, value, p1=0, p2=0, run=0, orr=False):
    return {'or': orr, 'use_target': False, 'op': op, 'fn': fn, 'p1': p1, 'p2': p2, 'run': run, 'ref': '', 'value': float(value)}


def _vars(srec):
    out, last = {}, None
    for sub in srec['subs']:
        if sub['tag'] == 'SLSD':
            last = next(f['value'] for f in sub['fields'] if f.get('name') == 'Index')
        elif sub['tag'] == 'SCVR' and last is not None:
            out[sub['value'].lower()] = last
    return out


def cycle_lines(indent='\t'):
    """Script lines setting 'c', the day of the tribute cycle (0 .. CYCLE-1): the whole days passed leave it over."""
    return [indent + 'set d to GameDaysPassed', indent + 'set w to d / %d' % CYCLE, indent + 'set c to d - w * %d' % CYCLE]


# ---------- where: held land ----------
class Held:
    """held(x, y): the court's land by the concept map, out of the safe land round the hotels and the Missouri, out of
    Waikiki's circle and the start's reach."""

    def __init__(self, gd, pr):
        import activity
        import territory
        self.ctx = activity.Ctx(gd, pr)
        self.gd, self.pr = gd, pr
        self.T = territory.Map(gd, self.ctx.world)
        mk = self.ctx.mk
        royal = mk.get('The Royal Hawaiian', (None, None))[1]
        self.royal = royal
        self.safe_points = [mk[n][1] for n in SAFE_FROM if n in mk]
        if royal:
            self.safe_points += [p for n, (_c, p) in mk.items()
                                 if 'hotel' in n.lower() and math.hypot(p[0] - royal[0], p[1] - royal[1]) < HOTEL_NEAR]
        self.markers = {n: p for n, (_c, p) in mk.items()}
        self.people = list(self.ctx.sp.taken)       # (everyone standing outside now, before any spot is taken)

    @property
    def ok(self):
        return self.T.ok and bool(self.safe_points)

    def safe(self, x, y, margin=0.0):
        return any(math.hypot(x - p[0], y - p[1]) < SAFE_CELLS * 4096.0 + margin for p in self.safe_points)

    def held(self, x, y, margin=SAFE_MARGIN):
        st = self.ctx.start
        return (self.T.holder(x, y) == 'court' and not self.safe(x, y, margin) and self.ctx.safe_from(x, y)
                and not (st[0] is not None and math.hypot(x - st[0], y - st[1]) < START_CLEAR)
                and all(math.hypot(x - self.markers[n][0], y - self.markers[n][1]) >= d for n, d in AVOID if n in self.markers))

    def alone(self, x, y, d=PEOPLE_CLEAR):
        return all(math.hypot(x - a, y - b) >= d for a, b in self.people)

    def clear_of_markers(self, x, y, d=MARKER_CLEAR):
        return all(math.hypot(x - p[0], y - p[1]) >= d for p in self.markers.values())

    def nearest_marker(self, x, y):
        return min(((round(math.hypot(x - p[0], y - p[1])), n) for n, p in self.markers.items()), default=(None, None))

    def doors(self, x, y):
        import robots
        return robots._outside_doors(self.gd, self.pr, self.ctx.grid, {'a': (x, y)})

    def distances(self, x, y):
        """What a spot is clear of, for the hand-over."""
        d, name = self.nearest_marker(x, y)
        return {'marker': name, 'marker_d': d, 'door': round(min((math.hypot(x - q[0], y - q[1]) for q in self.doors(x, y)), default=1e9)),
                'safe_land': round(min(math.hypot(x - q[0], y - q[1]) for q in self.safe_points) - SAFE_CELLS * 4096.0),
                'people': round(min((math.hypot(x - a, y - b) for a, b in self.people), default=1e9))}

    def near_things(self, names, max_d=None, by=None):
        """(x, y, z) of open ground on a navmesh by the middle of these things (near the Royal Hawaiian when max_d, or within
        HOLD_NEAR of a marker named in by), or None."""
        pts = self.ctx.of(*names)
        if max_d and self.royal:
            pts = [p for p in pts if math.hypot(p[0] - self.royal[0], p[1] - self.royal[1]) < max_d]
        if by:
            at = [self.markers[n] for n in by if n in self.markers]
            pts = [p for p in pts if any(math.hypot(p[0] - q[0], p[1] - q[1]) < HOLD_NEAR for q in at)]
        if not pts:
            return None
        x, y = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        s = self.ctx.around(x, y, 1, radii=(300, 400, 550, 700), turns=12)
        return [round(v, 1) for v in s[0]] if s else None


def _ed(pr, b):
    return recordio.field(pr.records[b], 'EDID') if b in pr.records else ''


def _road(H):
    import secretcaches
    pr = H.pr
    return [r['p'] for _c, _k, r in secretcaches._outside_refs(H.gd, pr, lambda r: 'road' in _ed(pr, r.get('base', '')).lower()
                                                               and _ed(pr, r.get('base', '')).startswith('FOLab'))]


def _posts(H):
    import secretcaches
    pr = H.pr
    return [r['p'] for _c, _k, r in secretcaches._outside_refs(H.gd, pr, lambda r: _ed(pr, r.get('base', '')) == secretcaches.TRAIL_POST)]


def _spot_ok(H, s, posts):
    """In held land, clear of doors (robots.DOOR_CLEAR) and the trail's signposts (secretcaches.TRAIL_CLEAR)."""
    import secretcaches
    return H.held(s[0], s[1]) and secretcaches._clear(H.gd, H.pr, H.ctx.sp, s[0], s[1], H.doors(s[0], s[1]), posts)


def _ring(H, x, y, posts, n=4):
    out = []
    for r in RING:
        for t in range(12):
            a = (t + 0.3 * (r // 300)) * 2 * math.pi / 12
            s = H.ctx.spot(x + r * math.sin(a), y + r * math.cos(a), apart=400.0)
            if s and _spot_ok(H, s, posts) and H.clear_of_markers(s[0], s[1]) and all(math.hypot(s[0] - q[0], s[1] - q[1]) > 600 for q in out):
                out.append(s)
            if len(out) >= n:
                return out
    return out


def _group(H, s, n, posts):
    got = H.ctx.around(s[0], s[1], n + 4, radii=(150, 250, 350, 450), turns=10)
    return [g for g in got if _spot_ok(H, g, posts)][:n]


def _r(s):
    return [round(v, 1) for v in s]


def plan_catchers(gd, pr):
    H = Held(gd, pr)
    if not H.ok:
        return {'rows': [], 'skipped': [('catchers', "the concept map or the safe land's markers can't be read")]}
    posts = _posts(H)
    hold = H.near_things(('DeathClawCage',), by=HOLD_AT)
    if not hold:
        return {'rows': [], 'skipped': [('catchers', 'no cages at the Natatorium (seats.py) to bring people to')]}
    towns = [q for n, q in H.markers.items() if H.held(q[0], q[1], 0.0) and 'raider' not in n.lower()]
    # (catchers hunt where people live: near a held settlement or camp, not out in the empty edges)
    cands = [p for p in _road(H) if H.held(p[0], p[1]) and H.clear_of_markers(p[0], p[1]) and H.alone(p[0], p[1])
             and any(math.hypot(p[0] - q[0], p[1] - q[1]) < TOWN_NEAR for q in towns)]
    rows, taken = [], []
    while cands and len(rows) < CATCHERS:
        p = max(cands, key=lambda p: min((math.hypot(p[0] - a, p[1] - b) for a, b in taken), default=-math.hypot(p[0], p[1])))
        cands.remove(p)
        x, y = p[0], p[1]
        if any(math.hypot(x - a, y - b) < CATCH_APART for a, b in taken):
            continue
        ring = _ring(H, x, y, posts)
        if len(ring) < 3:
            continue
        people = _group(H, ring[0], 1 + CREW, posts)
        drifter = None
        for r in DRIFTER_AWAY:
            got = [s for s in H.ctx.around(x, y, 6, radii=(r,), turns=16)
                   if _spot_ok(H, s, posts) and H.clear_of_markers(s[0], s[1]) and H.alone(s[0], s[1])]
            if got:
                drifter = got[0]
                break
        if len(people) < 1 + CREW or not drifter:
            continue
        rows.append({'p': [round(x), round(y), round(p[2])], 'ring': [_r(s) for s in ring], 'people': [_r(s) for s in people],
                     'drifter': _r(drifter), 'near': H.distances(x, y), 'drifter_near': H.distances(drifter[0], drifter[1])})
        taken.append((x, y))
    skipped = [] if len(rows) >= CATCHERS else [('catchers', 'room for %d of %d bands' % (len(rows), CATCHERS))]
    return {'rows': rows, 'skipped': skipped, 'world': gd.key(H.ctx.world), 'hold': hold}


def plan_collectors(gd, pr):
    """Routes between held settlements (the map's markers standing in held land, `TOWN_APART` or more apart), along
    FOLab's roads near the straight way between them, then to the tribute yard."""
    H = Held(gd, pr)
    if not H.ok:
        return {'rows': [], 'skipped': [('collectors', "the concept map or the safe land's markers can't be read")]}
    yard = H.near_things(YARD_GOODS, 6000.0)
    hold = H.near_things(('DeathClawCage',), by=HOLD_AT)
    if not yard or not hold:
        return {'rows': [], 'skipped': [('collectors', 'no tribute yard or cages (seats.py) in the mod')]}
    towns = sorted((n, p) for n, p in H.markers.items() if H.T.holder(p[0], p[1]) == 'court' and not H.safe(p[0], p[1])
                   and 'raider' not in n.lower())
    road = [p for p in _road(H) if H.held(p[0], p[1])]
    posts = _posts(H)
    # (the ledger's payers first, as named; other held settlements only when those aren't in the mod)
    fixed = [((n1, H.markers[n1]), (n2, H.markers[n2])) for n1, n2 in TOWN_ROUTES if n1 in H.markers and n2 in H.markers]
    pairs = [(math.hypot(a[1][0] - b[1][0], a[1][1] - b[1][1]), a, b) for a, b in fixed] or         sorted(((math.hypot(a[1][0] - b[1][0], a[1][1] - b[1][1]), a, b) for i, a in enumerate(towns) for b in towns[i + 1:]), key=lambda t: t[0])
    rows, used = [], set()
    for d, a, b in pairs:
        if len(rows) >= COLLECTORS or a[0] in used or b[0] in used or d < TOWN_APART:
            continue
        (ax, ay), (bx, by) = a[1][:2], b[1][:2]
        ux, uy = (bx - ax) / d, (by - ay) / d
        on = []
        for p in road:
            t = (p[0] - ax) * ux + (p[1] - ay) * uy
            off = abs((p[0] - ax) * uy - (p[1] - ay) * ux)
            if 1500 < t < d - 1500 and off < 4000:
                on.append((t, p))
        on.sort(key=lambda q: q[0])
        pts, last = [], -1e9
        for t, p in on:
            if t - last < ROUTE_STEP:
                continue
            s = H.ctx.spot(p[0], p[1], apart=300.0) or (H.ctx.around(p[0], p[1], 1, radii=(150, 250, 400), turns=10) or [None])[0]
            if s and _spot_ok(H, s, posts) and H.clear_of_markers(s[0], s[1], 1500) and                     all(math.hypot(s[0] - q[0], s[1] - q[1]) >= RAIDER_CLEAR for n, q in H.markers.items() if 'raider' in n.lower()):
                pts.append(s)
                last = t
        if len(pts) < 3:
            continue
        people = _group(H, pts[0], 2, posts)
        if len(people) < 2:
            continue
        yard_n = H.ctx.around(yard[0], yard[1], 1, radii=(200, 300, 400, 550), turns=12)
        tithe = H.ctx.around(hold[0], hold[1], 1, radii=(250, 350, 450), turns=12)
        if not yard_n or not tithe:
            continue
        rows.append({'route': [a[0], b[0]], 'length': round(d), 'ring': [_r(s) for s in pts], 'yard': _r(yard_n[0]),
                     'people': [_r(s) for s in people], 'tithe': _r(tithe[0]), 'near': [H.distances(s[0], s[1]) for s in pts]})
        used |= {a[0], b[0]}
    skipped = [] if len(rows) >= COLLECTORS else [('collectors', 'room for %d of %d routes (held settlements: %s)' % (
        len(rows), COLLECTORS, [n for n, _p in towns]))]
    return {'rows': rows, 'skipped': skipped, 'world': gd.key(H.ctx.world), 'hold': hold}


# ---------- what: records, refs, lines ----------
def _faction(gd, pr, which):
    import factionfolk as ff
    import piratedeal
    fac = ff._faction(gd, *FACTIONS[which])
    court = ff._mod_key(pr, ff.FACTIONS['court'][0], 'FACT')
    if court:                                   # (allied to the court: its people help them, they help its people)
        fac['subs'].insert(2, {'tag': 'XNAM', 'label': 'Relation', 'kind': 'struct', 'fields': [
            {'name': 'Faction', 'code': 'F', 'value': court}, {'name': 'Modifier', 'code': 'i', 'value': 0},
            {'name': 'Group combat reaction', 'code': 'I', 'value': 2}]})
    rep = _mod_key(pr, piratedeal.REPS['court'][0], 'REPU')
    if rep:                                     # (killing them is infamy with the court)
        fac['subs'].append({'tag': 'WMI1', 'label': 'Reputation', 'kind': 'F', 'value': rep})
    return fac


# (the user, 25 Nov 2026: the catchers are all men, no face used twice. The game's ordinary men called only by a role, who
#  look like townspeople rather than a gang: no Kings, Omerta, Khans, Powder Gangers, Legion, Chairmen, Van Graff, Boomers.
#  Their look (face, hair) comes by template; their clothes are the court's own.)
ISLANDER_ROLES = {'New Vegas Citizen', 'Underpass Citizen', 'Traveler', 'Gambler', 'NCR Trooper', 'Wastelander', 'Squatter', 'Prospector',
                  'Sharecropper', 'Mojave Inhabitant', 'Traveling Merchant', 'Bartender', 'Card Dealer', 'Roulette Dealer', 'Engineer',
                  'Missionary', 'Guard', 'Followers Guard', 'Mercenary'}


def men_faces(gd, pr):
    """{race: [game NPC_]} of men for the court's fighters: factionfolk's faces, the game's ordinary men by role
    (`ISLANDER_ROLES`) and its race presets (raceHispanicM01 and the like), none with a template, none dead; with the
    faces the mod's people already have (copied from, or their look's template) left out."""
    import factionfolk as ff
    got = getattr(gd, '_held_men', None)
    if got is None:
        races = {f: gd.edid(f) for f, (_i, r) in gd.forms.items() if r.tag == 'RACE'}
        want = set(ff.GROUPS['court_fighter']['races'])
        got = {r: list(v) for (r, s), v in ff.faces(gd).items() if s == 'M' and r in want}
        have = {f for v in got.values() for f in v}
        for f, (i, r) in sorted(gd.forms.items()):
            if r.tag != 'NPC_' or i != 0 or f in have:
                continue
            e = gd.edid(f) or ''
            if e.lower().endswith(('dead', 'template')):
                continue
            rec = recordio.load(gd, f)
            full = recordio.field(rec, 'FULL')
            if recordio.field(rec, 'TPLT') or ff._num(rec, 'ACBS', 'Flags') & 1:
                continue
            if full not in ISLANDER_ROLES and not (full.startswith('race') and full[-3:-2] == 'M'):
                continue
            rn = recordio.field(rec, 'RNAM')
            race = races.get(gd.from_key(rn)) if rn else None
            if race in want:
                got.setdefault(race, []).append(f)
        gd._held_men = got
    used = set()
    for r in pr.records.values():
        if r.get('type') == 'NPC_':
            used.add(r.get('copied_from'))
            used.add(recordio.field(r, 'TPLT'))
    return {race: [f for f in v if gd.key(f) not in used] for race, v in got.items()}


def _man(gd, pr, ctx, n):
    """A man's face no one has, the court's races in turn (n: which one this is, so a band isn't all one race)."""
    import factionfolk as ff
    pool = men_faces(gd, pr)
    taken = getattr(ctx, '_held_taken', set())
    ctx._held_taken = taken
    races = list(ff.GROUPS['court_fighter']['races'])
    for k in range(len(races)):
        for f in pool.get(races[(n + k) % len(races)], ()):
            if gd.key(f) not in taken:
                taken.add(gd.key(f))
                return f
    return None


def _person(gd, pr, ctx, edid, name, fac, script=None, items=(), plain=False, n=0, men=False):
    """A court fighter (or, plain, an unarmed person in no faction) of a face no one else has; a leader has a script.
    men: a man of the court's races only (the catchers: the user's word), from the widened pool (men_faces)."""
    import api_characters as ac
    import factionfolk as ff
    g = dict(ff.GROUPS['court_fighter'])
    face = _man(gd, pr, ctx, n) if men else None
    if men and face is None:
        raise ValueError('no free face of a man left for %s (the widened pool is used up)' % edid)
    # (the court fighters' own races first, men then women (the court's fighters have women too: factionfolk 'MMMF'),
    #  then any grown person's race in the faces' pool: the live mod has used up most of the men's faces)
    for races in ((g['races'], None) if face is None else ()):
        for sex in ('M', 'F'):
            if races is None:                   # (the pool is read by the first free_face above)
                races = sorted({r for r, _s in getattr(ctx, '_pool', {}) if r and not any(w in r for w in ('Child', 'Ghoul', 'Mutant', 'Old'))})
            face = ctx.free_face(races, sex)
            while face is not None and gd.key(face) in getattr(ctx, '_held_taken', ()):     # (a face a catcher took)
                face = ctx.free_face(races, sex)
            if face is not None:
                getattr(ctx, '_held_taken', set()).add(gd.key(face))
                break
        if face is not None:
            break
    if face is None:
        raise ValueError('no free face left for %s' % edid)
    wear = []
    if not plain:
        for e in g['wear']['M']:                # (the court's koa armour, where the mod has it)
            try:
                wear.append((ff._item(gd, pr, e), 1))
            except Exception:
                pass
        arm = ff._mod_key(pr, g['arms'][0], 'WEAP')
        if arm:
            wear.append((arm, 1))
    rec = ff.person(gd, pr, face, edid, name, g, wear + list(items), [], fac or '')
    if plain:
        rec['subs'] = [s for s in rec['subs'] if s['tag'] != 'SNAM']     # (nobody's: no faction)
    if script:
        ac.insert(rec, {'tag': 'SCRI', 'label': 'Script', 'kind': 'F', 'value': script})
    ff._set_num(rec, 'AIDT', 'Aggression', 0 if plain else 1)
    ff._set_num(rec, 'AIDT', 'Confidence', 0 if plain else 3)
    ff._set_num(rec, 'AIDT', 'Assistance', 0 if plain else 1)
    return rec


def _follow_package(gd):
    """The game's plainest follow-the-player package (a companion's), to copy without its conditions."""
    import struct
    import tes4
    best = None
    for f, (i, r) in sorted(gd.forms.items()):
        if r.tag != 'PACK' or i != 0:
            continue
        fl = gd.fields(f)
        pk, pt = fl.get('PKDT'), fl.get('PTDT')
        if pk and pt and len(pk) >= 5 and pk[4] == 1 and len(pt) >= 8 and struct.unpack_from('<I', pt, 4)[0] == 0x14:
            n = len(list(tes4.iter_subrecords(gd.plugins[i].data(r))))
            if best is None or n < best[0]:
                best = (n, f)
    return best[1] if best else None


class _Step:
    WAYS = True                                 # (the skill ways: Medicine, Lockpick, Repair, Explosives)

    def __init__(self, name):
        self.name = name
        self.LABEL = {'catchers': "Catchers in the court's held land", 'collectors': 'Tribute-day collectors'}[name]
        self.QUEST = {'catchers': 'FOLabCatchers', 'collectors': 'FOLabTributeDay'}[name]
        self.JOB = {'catchers': 'FOLabACatch', 'collectors': 'FOLabTributeGuard'}[name]
        self.JOB_NAME = {'catchers': 'A Catch', 'collectors': 'Tribute Day'}[name]
        self.LEAD = {'catchers': 'FOLabCatcher', 'collectors': 'FOLabCollector'}[name]
        self.VOICE = [self.QUEST, self.JOB]

    def plan(self, gd, pr):
        return plan_catchers(gd, pr) if self.name == 'catchers' else plan_collectors(gd, pr)

    def apply(self, pr, gd, P=None):
        import api_quests as aq
        o, rep, lines, job = self.ops(gd, pr, P)
        pr.apply(self.LABEL, o)
        # (the job's stage scripts and the lines name records made above: compiled against them, in the same Undo)
        job_rec = self.job_record(gd, pr, job)
        pr.apply(self.LABEL, [{'op': 'record', 'key': job['key'], 'record': job_rec}] +
                 [{'op': 'record_new', 'record': aq._compiled_line(gd, pr, l)} for l in lines] + job.get('more', []), merge=True)
        return rep

    def ref(self, n, j):
        return '%s%02dRef%d' % (self.LEAD, n + 1, j)

    # ---------- the scripts ----------
    def leader_script(self, n):
        q, e = self.QUEST, '%s%02d' % (self.LEAD, n + 1)
        L = ['scn %sScript' % e, 'short night', '', 'Begin GameMode', '\tif GetDead == 0', '\t\tif IsInCombat == 0',
             '\t\t\tif GetDistance player < %d' % HAIL, '\t\t\t\tif %s.on == 0' % self.JOB]
        if self.name == 'catchers':
            L += ['\t\t\t\t\tif GameDaysPassed > %s.until%d' % (q, n),
                  '\t\t\t\t\t\tif GetDistance FOLabCatchersHoldRef > %d' % int(SAFE_CELLS * 4096),
                  '\t\t\t\t\t\t\tset night to 0',
                  '\t\t\t\t\t\t\tif GameHour >= %d' % NIGHT[0], '\t\t\t\t\t\t\t\tset night to 1', '\t\t\t\t\t\t\tendif',
                  '\t\t\t\t\t\t\tif GameHour < %d' % NIGHT[1], '\t\t\t\t\t\t\t\tset night to 1', '\t\t\t\t\t\t\tendif',
                  '\t\t\t\t\t\t\tif FOLabNameOnWater.bandcourt <= %d' % FAVOUR_LOW, '\t\t\t\t\t\t\t\tset night to 1', '\t\t\t\t\t\t\tendif',
                  '\t\t\t\t\t\t\tif night == 1',
                  '\t\t\t\t\t\t\t\tset %s.until%d to GameDaysPassed + 1' % (q, n),
                  '\t\t\t\t\t\t\t\tStartConversation player GREETING', '\t\t\t\t\t\t\tendif', '\t\t\t\t\t\tendif', '\t\t\t\t\tendif']
        else:
            L += ['\t\t\t\t\tif %s.hailed%d == 0' % (q, n), '\t\t\t\t\t\tif GetDetected player == 1',
                  '\t\t\t\t\t\t\tset %s.hailed%d to 1' % (q, n),
                  '\t\t\t\t\t\t\tStartConversation player GREETING', '\t\t\t\t\t\tendif', '\t\t\t\t\tendif']
        L += ['\t\t\t\tendif', '\t\t\tendif', '\t\tendif', '\tendif', 'End', '']
        return '\n'.join(L)

    def cycle_script(self, rows):
        """The step's quest: who is out today. Catchers the days before tribute day (and a band you're out with, until
        the job's done); collectors on tribute day."""
        q = self.QUEST
        L = ['scn %sScript' % q, 'short d', 'short w', 'short c', 'short out', 'short mine', 'short now', 'short was', 'short started',
             'short taken']
        if self.name == 'catchers':
            L += ['float until%d' % n for n in range(len(rows))]
        else:
            L += ['short hailed%d' % n for n in range(len(rows))]
        L += ['', 'Begin GameMode'] + cycle_lines() + ['\tset out to 0']
        if self.name == 'catchers':
            for b in BEFORE:
                L += ['\tif c == %d' % b, '\t\tset out to 1', '\tendif']
            L += ['\tset mine to 0', '\tif %s.on == 1' % self.JOB, '\t\tset mine to %s.band' % self.JOB, '\tendif']   # (a band you're out with stays)
            L += ['\tif taken == 1', '\t\tset taken to 0', '\t\tplayer.MoveTo FOLabCatchersHoldRef', '\tendif']
        else:
            L += ['\tif c == %d' % TRIBUTE, '\t\tset out to 1', '\tendif']
        if self.name != 'catchers':
            L += ['\tset mine to 0']
        L += ['\tset now to out * 10 + mine', '\tif started == 0 || now != was', '\t\tset started to 1', '\t\tset was to now']
        for n in range(len(rows)):
            refs = [self.ref(n, j) for j in range(len(rows[n]['people']))]
            if self.name == 'catchers':
                L += ['\t\tif out == 1 || mine == %d' % (n + 1)]
            else:
                L += ['\t\tset hailed%d to 0' % n, '\t\tif out == 1']
            L += ['\t\t\t%s.Enable' % r for r in refs] + ['\t\telse'] + ['\t\t\t%s.Disable' % r for r in refs] + ['\t\tendif']
        L += ['\tendif', 'End', '']
        return '\n'.join(L)

    def job_script(self, rows):
        """The job's watcher: what moves it on that only a script with the refs can see (where people are, the day)."""
        j = self.JOB
        L = ['scn %sScript' % j, 'short d', 'short w', 'short c', 'short on', 'short go', 'short started']
        if self.name == 'catchers':
            L += ['short band', 'short take', 'short free'] + ['short state%d' % (n + 1) for n in range(len(rows))] + (['short sick', 'short loose'] if self.WAYS else [])   # (new ones last: a save keeps its values' places)
            L += ['', 'Begin GameMode'] + cycle_lines()
            # (each band's one: out of sight until you join that band; freed, they stay)
            L += ['\tif started == 0', '\t\tset started to 1'] + ['\t\tFOLabCatchDrifter%02dRef.Disable' % (n + 1) for n in range(len(rows))] + ['\tendif']
            for n in range(len(rows)):
                b, dr, lead = n + 1, 'FOLabCatchDrifter%02dRef' % (n + 1), self.ref(n, 0)
                L += ['\tif band == %d' % b,
                      '\t\tif go == 1', '\t\t\tset go to 0', '\t\t\tset on to 1', '\t\t\tset state%d to 1' % b, '\t\t\t%s.Enable' % dr,
                      '\t\t\tSetStage %s 10' % j, '\t\tendif',
                      '\t\tif take == 1', '\t\t\tset take to 0', '\t\t\t%s.AddScriptPackage FOLabCatchFollow' % dr, '\t\t\tSetStage %s 20' % j, '\t\tendif',
                      '\t\tif free == 1', '\t\t\tset free to 0', '\t\t\tset on to 0', '\t\t\tset band to 0', '\t\t\tset state%d to 3' % b,
                      '\t\t\t%s.RemoveScriptPackage' % dr, '\t\t\t%s.EvaluatePackage' % dr, '\t\t\t%s.StartCombat player' % lead,
                      '\t\t\tSetStage %s 60' % j, '\t\tendif',
                      ] + ([
                      '\t\tif sick == 1', '\t\t\tset sick to 0', '\t\t\tset on to 0', '\t\t\tset band to 0', '\t\t\tset state%d to 3' % b,
                      '\t\t\t%s.RemoveScriptPackage' % dr, '\t\t\t%s.EvaluatePackage' % dr, '\t\t\tSetStage %s 65' % j, '\t\tendif',
                      '\t\tif loose == 1', '\t\t\tset loose to 0', '\t\t\tset on to 0', '\t\t\tset band to 0', '\t\t\tset state%d to 3' % b,
                      '\t\t\t%s.EvaluatePackage' % dr, '\t\t\tSetStage %s 60' % j, '\t\tendif',
                      ] if self.WAYS else []) + [
                      '\t\tif GetStage %s == 20' % j, '\t\t\tif %s.GetDistance FOLabCatchersHoldRef < %d' % (dr, NEAR),
                      '\t\t\t\t%s.RemoveScriptPackage' % dr, '\t\t\t\t%s.MoveTo FOLabCatchersHoldRef' % dr, '\t\t\t\tSetStage %s 30' % j,
                      '\t\t\tendif', '\t\tendif',
                      '\t\tif GetStage %s == 30' % j, '\t\t\tif c == %d' % TRIBUTE, '\t\t\t\tif GameHour >= %d' % NIGHT[0],
                      '\t\t\t\t\tif player.GetDistance FOLabCatchersHoldRef < 3000',
                      '\t\t\t\t\t\t%s.Disable' % dr, '\t\t\t\t\t\tset state%d to 2' % b, '\t\t\t\t\t\tset on to 0', '\t\t\t\t\t\tset band to 0',
                      '\t\t\t\t\t\tSetStage %s 40' % j,
                      '\t\t\t\t\tendif', '\t\t\t\tendif', '\t\t\tendif', '\t\tendif', '\tendif']
        else:
            L += ['short route', 'short hired', 'short tally', 'short handed'] + ['short rounds%d' % (n + 1) for n in range(len(rows))] + (['short loose'] if self.WAYS else [])
            L += ['', 'Begin GameMode'] + cycle_lines()
            L += ['\tif started == 0', '\t\tset started to 1'] + ['\t\tFOLabTithe%02dRef.Disable' % (n + 1) for n in range(len(rows))] + ['\tendif']
            for n in range(len(rows) if self.WAYS else 0):
                L += ['\tif loose == %d' % (n + 1), '\t\tset loose to 0', '\t\tFOLabTithe%02dRef.Disable' % (n + 1), '\tendif']
            # (every round counted, with you or without: each third round the second settlement gives a person, who waits at
            #  the cages till the next tribute night, when they're taken aboard)
            for n in range(len(rows)):
                r, col, yard, tithe = n + 1, self.ref(n, 0), 'FOLabTributeYard%02dRef' % (n + 1), 'FOLabTithe%02dRef' % (n + 1)
                L += ['\tif c == %d' % TRIBUTE,
                      '\t\tif GameHour >= %d' % (NIGHT[0] + 1), '\t\t\tif %s.GetDisabled == 0' % tithe, '\t\t\t\tif handed != d',
                      '\t\t\t\t\t%s.Disable' % tithe, '\t\t\t\tendif', '\t\t\tendif', '\t\tendif',
                      '\t\tif %s.GetDistance %s < %d' % (col, yard, NEAR), '\t\t\tif rounds%d < d' % r,
                      '\t\t\t\tset rounds%d to d' % r, '\t\t\t\tset w to d / %d' % (CYCLE * TITHE_EVERY),
                      '\t\t\t\tif d - w * %d >= %d' % (CYCLE * TITHE_EVERY, CYCLE * (TITHE_EVERY - 1)),
                      '\t\t\t\t\t%s.Enable' % tithe, '\t\t\t\t\tset handed to d', '\t\t\t\tendif', '\t\t\tendif', '\t\tendif', '\tendif']
            for n in range(len(rows)):
                r, col = n + 1, self.ref(n, 0)
                a, b, yard = 'FOLabTributeStop%02daRef' % r, 'FOLabTributeStop%02dbRef' % r, 'FOLabTributeYard%02dRef' % r
                L += ['\tif route == %d' % r,
                      '\t\tif go == 1', '\t\t\tset go to 0', '\t\t\tset on to 1', '\t\t\tSetStage %s 10' % j, '\t\tendif',
                      '\t\tif on == 1',
                      '\t\t\tif GetStage %s < 12' % j, '\t\t\t\tif %s.GetDistance %s < %d' % (col, a, NEAR), '\t\t\t\t\tSetStage %s 12' % j,
                      '\t\t\t\tendif', '\t\t\tendif',
                      '\t\t\tif GetStage %s == 12' % j, '\t\t\t\tif %s.GetDistance %s < %d' % (col, b, NEAR), '\t\t\t\t\tSetStage %s 14' % j,
                      '\t\t\t\tendif', '\t\t\tendif',
                      '\t\t\tif GetStage %s == 14' % j, '\t\t\t\tif %s.GetDistance %s < %d' % (col, yard, NEAR), '\t\t\t\t\tSetStage %s 20' % j,
                      '\t\t\t\tendif', '\t\t\tendif',
                      '\t\t\tif c != %d' % TRIBUTE, '\t\t\t\tif GetStage %s < 20' % j, '\t\t\t\t\tset on to 0', '\t\t\t\t\tSetStage %s 5' % j,
                      '\t\t\t\tendif', '\t\t\tendif', '\t\tendif', '\tendif']
            L += ['\tif tally == 1', '\t\tset tally to 0', '\t\tif GetStage %s == 20' % j, '\t\t\tset on to 0', '\t\t\tSetStage %s 30' % j,
                  '\t\tendif', '\tendif']
        L += ['End', '']
        return '\n'.join(L)

    def job_plain(self, gd, pr):
        """The job's quest, its stages and objectives (stage scripts compiled once the records exist)."""
        import piratedeal
        import repstanding as RS
        j, rep = self.JOB, piratedeal.REPS['court'][0]
        has_rep = bool(_mod_key(pr, rep, 'REPU'))
        fame = 'AddReputation %s 1 1\n' % rep if has_rep else ''
        obj = lambda n, on: 'SetObjectiveDisplayed %s %d %d\n' % (j, n, on)
        done = lambda n: 'SetObjectiveCompleted %s %d 1\n' % (j, n)
        undone = lambda ns: ''.join('SetObjectiveCompleted %s %d 0\nSetObjectiveDisplayed %s %d 0\n' % (j, n, j, n) for n in ns)

        def stage(n, log, src):
            return {'index': n, 'entries': [{'flags': {}, 'conditions': [], 'next': '', 'log': log, 'script': {'source': src, 'parts': None}}]}
        if self.name == 'catchers':
            pay = ''.join('player.AddItem %s %d\n' % (e, k) for _t, e, k in CATCH_PAY)
            stages = [
                stage(10, "I said I'd help the court's catchers. There's someone out by the road nobody will miss.",
                      undone((10, 20, 30)) + obj(10, 1)),
                stage(20, "They're coming along. I'm to walk them to the cages at the Natatorium, where people wait for the ship.",
                      done(10) + obj(20, 1)),
                stage(30, "They're in the cages now. On tribute night the pirates come from the ship for them.", done(20) + obj(30, 1)),
                stage(40, "The pirates took them aboard. The catchers paid me. It's dark work.",
                      done(30) + pay + fame + RS.bump('court', CAUGHT) + '\nRewardKarma %d\n' % KARMA),
                stage(60, "I let them go. The catchers won't forget it, and neither will the one I freed.",
                      obj(10, 0) + obj(20, 0) + obj(30, 0) + ('AddReputation %s 0 1\n' % rep if has_rep else '') + RS.bump('court', FREED)),
                stage(65, "I passed them off as sick. The catchers wouldn't touch them after that, and let them go.",
                      obj(10, 0) + obj(20, 0) + obj(30, 0)),
            ]
            objectives = [{'index': 10, 'text': "Help the catchers take someone nobody will miss", 'targets': []},
                          {'index': 20, 'text': "Walk them to the cages at the Natatorium", 'targets': []},
                          {'index': 30, 'text': "Be at the Natatorium on tribute night", 'targets': []}]
        else:
            pay = ''.join('player.AddItem %s %d\n' % (e, k) for _t, e, k in GUARD_PAY)
            stages = [
                stage(5, "The round ended without me.", obj(10, 0) + obj(20, 0)),
                stage(10, "I'm walking the tribute round with the Kahuna's collectors, as their guard.", undone((10, 20)) + obj(10, 1)),
                stage(12, "The first settlement handed over its share.", ''),
                stage(14, "The second settlement handed over its share.", ''),
                stage(20, "The round's done at the tribute yard. The tally goes to the tribute office in the Royal Hawaiian, where the ledger is.",
                      done(10) + obj(20, 1)),
                stage(30, "I'm paid for the round. The collectors will take me on again any tribute day.",
                      done(20) + pay + fame + RS.bump('court', GUARDED) + '\nset %s.hired to 1\n' % j),
            ]
            objectives = [{'index': 10, 'text': "Guard the collectors on their round", 'targets': []},
                          {'index': 20, 'text': "Hand the round's tally in at the tribute office", 'targets': []}]
        return {'edid': j, 'name': self.JOB_NAME, 'flags': {'start_enabled': True, 'repeat_stages': True}, 'priority': 55,
                'delay': 1.0, 'stages': stages, 'objectives': objectives, 'conditions': []}

    def job_record(self, gd, pr, job):
        import api_quests as aq
        import questrec as qr
        plain = json.loads(json.dumps(job['plain']))
        plain['script'] = job['script']
        for o in plain['objectives']:          # (map markers: each group's, shown for the one you're with)
            o['targets'] = job['targets'].get(o['index'], [])
        errors = aq.compile_quest(plain, aq.ModForms(gd, pr))
        if errors:
            raise ValueError('%s: %s' % (self.JOB, errors))
        return qr.quest_record(plain)

    # ---------- the records and refs ----------
    def ops(self, gd, pr, P=None):
        import activity
        import api_quests as aq
        import api_scripts
        import piratedeal
        import questrec as qr
        import repstanding as RS
        import tes4
        import worldrec
        from activity import _new_key
        if _mod_key(pr, self.QUEST, 'QUST'):
            raise ValueError('the mod already has %s (Undo first)' % self.QUEST)
        P = P or self.plan(gd, pr)
        rows = P['rows']
        if not rows:
            raise ValueError('nowhere to put them: %s' % P['skipped'])
        stand_q, stand_s = _mod_key(pr, RS.QUEST, 'QUST'), _mod_key(pr, RS.SCRIPT, 'SCPT')
        if not stand_q or not stand_s:
            raise ValueError('the standing step (repstanding) first')
        catchers = self.name == 'catchers'
        ctx = activity.Ctx.__new__(activity.Ctx)   # (only its faces and game lookups: no markers needed)
        ctx.gd, ctx.pr = gd, pr
        # (every face the mod's people already wear, by where they were copied from or their look's template: no face twice)
        ctx._held_taken = {v for r in pr.records.values() if r.get('type') == 'NPC_'
                           for v in (r.get('copied_from'), recordio.field(r, 'TPLT')) if v}
        grid = gd.grid(gd.from_key(P['world']))
        cell = lambda x, y: gd.key(grid[(int(x // 4096), int(y // 4096))])
        out, rep = [], {'made': [], 'skipped': P['skipped']}
        named = {}                              # (key of a ref scripts name: its editor ID)

        def record(rec, k=None):
            k = k or _new_key(pr)
            out.append({'op': 'record', 'key': k, 'record': rec})
            rep['made'].append(recordio.field(rec, 'EDID'))
            return k

        def place(base, s, edid=None, link=None, z_up=0.0):
            k = _new_key(pr)
            ref = {'base': base, 'p': [s[0], s[1], s[2] + z_up, 0.0, 0.0, 0.0], 's': 1.0, 'persistent': True}
            if edid:
                ref['edid'] = edid
                named[k] = edid
            if link:
                ref['link'] = link
            out.append({'op': 'place', 'cell': cell(s[0], s[1]), 'key': k, 'ref': ref})
            return k
        fac = record(_faction(gd, pr, self.name))
        prec = recordio.load(gd, worldrec._patrol_package(gd))
        prec['src'] = ''
        recordio.set_field(prec, 'EDID', '%sPatrol' % self.QUEST, label='Editor ID')
        pack = record(prec)
        follow = frec = None
        if catchers:
            frec = recordio.load(gd, _follow_package(gd))
            frec['src'] = ''
            frec['subs'] = [s for s in frec['subs'] if s['tag'] != 'CTDA']      # (a companion's conditions: not ours)
            recordio.set_field(frec, 'EDID', 'FOLabCatchFollow', label='Editor ID')
            follow = record(frec)
        goods = []
        for tag, e, n in GOODS:
            try:
                goods.append((gd.key(piratedeal._game(gd, e, tag)), n, e))
            except Exception:
                pass
        carry = [(k, n) for k, n, _e in goods] if not catchers else []
        xmh = ctx.game('STAT', 'XMarkerHeading')
        hold_ref = place(xmh, P['hold'], 'FOLabCatchersHoldRef') if catchers else None
        # the people's records, then their refs (keys taken now: scripts name the refs)
        crew = None if catchers else record(_person(gd, pr, ctx, '%sCrew' % self.QUEST, 'Porter', fac, items=carry))
        crews = {}                              # (the catchers' men: each his own record and face, no face twice)
        leaders, scripts, extras = [], [], []
        for n, row in enumerate(rows):
            scripts.append(_new_key(pr))
            leaders.append(record(_person(gd, pr, ctx, '%s%02d' % (self.LEAD, n + 1), 'Catcher' if catchers else 'Tribute Collector',
                                          fac, scripts[n], carry, n=n + 1, men=catchers)))
            if catchers:
                for jx in range(1, len(row['people'])):
                    crews[(n, jx)] = record(_person(gd, pr, ctx, 'FOLabCatcher%02dCrew%d' % (n + 1, jx), 'Catcher', fac, n=n + 1 + jx, men=True))
                extras.append(record(_person(gd, pr, ctx, 'FOLabCatchDrifter%02d' % (n + 1), DRIFTER_NAMES[n % len(DRIFTER_NAMES)], None, plain=True)))
            else:
                extras.append(record(_person(gd, pr, ctx, 'FOLabTithe%02d' % (n + 1), 'Tithe', None, plain=True)))
        for n, row in enumerate(rows):
            ring = [tuple(s) for s in row['ring']]
            pts = ring + ([tuple(P['hold'])] if catchers else [tuple(row['yard'])])
            marks = [_new_key(pr) for _ in pts]
            for m, s in enumerate(pts):
                edid = None
                if not catchers:
                    edid = {0: 'FOLabTributeStop%02daRef' % (n + 1), len(ring) - 1: 'FOLabTributeStop%02dbRef' % (n + 1),
                            len(pts) - 1: 'FOLabTributeYard%02dRef' % (n + 1)}.get(m)
                ref = {'base': xmh, 'p': [s[0], s[1], s[2], 0.0, 0.0, 0.0], 's': 1.0, 'persistent': True,
                       'patrol_wait': activity.PATROL_WAIT * (3 if m == len(pts) - 1 else 1), 'link': marks[(m + 1) % len(marks)]}
                if edid:
                    ref['edid'] = edid
                    named[marks[m]] = edid
                out.append({'op': 'place', 'cell': cell(s[0], s[1]), 'key': marks[m], 'ref': ref})
            for jx, s in enumerate(row['people']):
                place(leaders[n] if jx == 0 else crews.get((n, jx), crew), s, self.ref(n, jx), link=marks[0], z_up=4.0)
            if catchers:
                place(extras[n], row['drifter'], 'FOLabCatchDrifter%02dRef' % (n + 1), z_up=4.0)
            else:
                place(extras[n], row['tithe'], 'FOLabTithe%02dRef' % (n + 1), z_up=4.0)
        ext = {k: {'type': 'REFR' if ('Stop' in e or 'Yard' in e or 'Hold' in e) else 'ACHR', 'flags': tes4.PERSISTENT,
                   'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': e}]} for k, e in named.items()}
        sc = api_scripts.scripts()
        # the step's quest (who is out today) and the job's
        quest_key, qscript_key, job_key, jscript_key = _new_key(pr), _new_key(pr), _new_key(pr), _new_key(pr)
        quest = qr.quest_record({'edid': self.QUEST, 'script': qscript_key, 'flags': {'start_enabled': True},
                                 'priority': 60, 'delay': 1.0, 'stages': [], 'objectives': []})
        job_plain = self.job_plain(gd, pr)
        job_stub = qr.quest_record(dict(job_plain, script=jscript_key, stages=[], objectives=[]))
        known = dict(ext, **{quest_key: quest, job_key: job_stub})
        if catchers:
            known[follow] = frec
        cj = sc.compile(self.job_script(rows), jscript_key, 'quest', known)
        if not hasattr(cj, 'subrecords'):
            raise ValueError('the %s script: %s' % (self.JOB, cj))
        jrec = sc._record_of(cj, '%sScript' % self.JOB)
        known[jscript_key] = jrec
        cq = sc.compile(self.cycle_script(rows), qscript_key, 'quest', known)
        if not hasattr(cq, 'subrecords'):
            raise ValueError('the %s script: %s' % (self.QUEST, cq))
        qrec = sc._record_of(cq, '%sScript' % self.QUEST)
        known[qscript_key] = qrec
        record(qrec, qscript_key)
        record(quest, quest_key)
        record(jrec, jscript_key)
        record(job_stub, job_key)
        hold = qr.GREETING                      # (they stop you with it, and it's what you get walking up to them)
        for n in range(len(rows)):
            cc = sc.compile(self.leader_script(n), scripts[n], 'object', known)
            if not hasattr(cc, 'subrecords'):
                raise ValueError("a leader's script: %s" % (cc,))
            record(sc._record_of(cc, '%s%02dScript' % (self.LEAD, n + 1)), scripts[n])
        for o in out:                           # (the walkers' package: the patrol; the others keep their own)
            if o['op'] == 'record' and o['key'] in leaders + [crew] + list(crews.values()):
                for s in o['record']['subs']:
                    if s['tag'] == 'PKID':
                        s['value'] = pack
        T = {k: None for k in _Ways.ADDS[self.name]}
        keys = (('favour', 'pay', 'come', 'refuse', 'join', 'cough', 'take', 'keep', 'free', 'sick', 'pick') if catchers else
                ('help', 'mend', 'guard', 'rob', 'wired', 'pass', 'pick'))
        if not self.WAYS:
            keys = tuple(k for k in keys if k not in _Ways.ADDS[self.name])
        for k in keys:
            T[k] = record(qr.topic_record({'edid': '%s%s' % (self.QUEST, k.capitalize()), 'name': WORDS[k], 'priority': 50.0,
                                           'kind': 0, 'quests': [{'quest': quest_key, 'links': []}]}))
        # the lines
        speech = gd.key(next(f for f, (i, r) in gd.forms.items() if r.tag == 'AVIF' and gd.edid(f) == 'AVSpeech'))
        stim = gd.key(piratedeal._game(gd, 'Stimpak', 'ALCH'))
        rep_court = _mod_key(pr, piratedeal.REPS['court'][0], 'REPU')
        svars = _vars(pr.records[stand_s])
        jv = _vars(jrec)
        band = lambda op, v: _cond(79, op, v, stand_q, svars['bandcourt'])
        job = lambda var, op, v: _cond(79, op, v, job_key, jv[var])
        stage_is = lambda op, v: _cond(58, op, v, job_key)
        sp = lambda op, v: _cond(14, op, v, SPEECH, 0, 1)
        sk = lambda name, op, v: _cond(14, op, v, SKILLS[name], 0, 1)
        skill_of = {n: gd.key(next(f for f, (i, r) in gd.forms.items() if r.tag == 'AVIF' and gd.edid(f) == 'AV' + n)) for n in SKILLS}
        lines = []

        def line(topic, who, words, conds=(), end='', skill=False, choices=(), quest=None):
            if topic is None:                   # (a skill way left out)
                return
            choices = [c for c in choices if c is not None]
            l = aq.new_line_plain(gd, pr, topic, quest or quest_key, who, words, conditions=list(conds))
            if skill:
                l['skill'] = speech if skill is True else skill_of[skill]
            if end:
                l['end'] = {'source': end, 'parts': None}
            l['choices'] = list(choices)
            lines.append(l)
        fight = 'StartCombat player'
        fame = ('AddReputation %s 1 1\n' % piratedeal.REPS['court'][0]) if rep_court else ''
        infamy = ('AddReputation %s 0 1\n' % piratedeal.REPS['court'][0]) if rep_court else ''
        for n, who in enumerate(leaders):
            if catchers:
                b = n + 1
                free_to_join = job('state%d' % b, '=', 0)
                joined = 'set %s.band to %d\nset %s.go to 1' % (self.JOB, b, self.JOB)
                five = [T['favour'], T['pay'], T['cough'], T['come'], T['refuse'], T['join']]
                came = 'set %s.taken to 1\n' % self.QUEST + RS.bump('court', TAKEN)
                line(hold, who, WORDS['c_nod'], [band('>=', FAVOUR_HIGH)], choices=[T['join']])
                line(hold, who, WORDS['c_hold_low'], [band('<=', FAVOUR_LOW)], choices=five)
                line(hold, who, WORDS['c_hold'], [], choices=five)
                line(T['favour'], who, WORDS['favour_yes'], [sp('>=', SHOW_FAVOUR)], RS.bump('court', SHOWN), skill=True)
                line(T['favour'], who, WORDS['favour_no'], [sp('<', SHOW_FAVOUR)], skill=True, choices=[T['pay'], T['come'], T['refuse']])
                line(T['pay'], who, WORDS['pay_yes'], [_cond(47, '>=', PAY, stim, 0, 1)], 'player.RemoveItem Stimpak %d' % PAY)
                line(T['pay'], who, WORDS['pay_no'], [], choices=[T['come'], T['refuse']])
                line(T['come'], who, WORDS['come_yes'], [], came)
                line(T['refuse'], who, WORDS['refuse_yes'], [], fight + '\n' + RS.bump('court', REFUSED))
                line(T['cough'], who, WORDS['cough_yes'], [sk('Medicine', '>=', COUGH)], skill='Medicine')
                line(T['cough'], who, WORDS['cough_no'], [], skill='Medicine', choices=[T['pay'], T['come'], T['refuse']])
                line(T['join'], who, WORDS['join_yes'], [band('>=', FAVOUR_HIGH), free_to_join], joined)
                line(T['join'], who, WORDS['join_check'], [sp('>=', JOIN), free_to_join], joined, skill=True)
                line(T['join'], who, WORDS['join_no'], [], skill=True, choices=[T['pay'], T['come'], T['refuse']])
                # the one they're after
                dr = extras[n]
                st = lambda op, v, b=b: job('state%d' % b, op, v)
                line(qr.GREETING, dr, WORDS['d_freed'], [st('=', 3)], quest=job_key)
                line(qr.GREETING, dr, WORDS['d_hello'], [st('=', 1), stage_is('=', 10)], choices=[T['take'], T['sick'], T['free']], quest=job_key)
                line(qr.GREETING, dr, WORDS['d_walk'], [st('=', 1), stage_is('=', 20)], choices=[T['keep'], T['sick'], T['free']], quest=job_key)
                line(qr.GREETING, dr, WORDS['d_caged'], [st('=', 1), stage_is('=', 30)], choices=[T['pick']], quest=job_key)
                line(T['sick'], dr, WORDS['sick_yes'], [sk('Medicine', '>=', SICK), st('=', 1)], 'set %s.sick to 1' % self.JOB, skill='Medicine')
                line(T['sick'], dr, WORDS['sick_no'], [], skill='Medicine')
                line(T['pick'], dr, WORDS['pick_yes'], [sk('Lockpick', '>=', PICK), st('=', 1)], 'set %s.loose to 1' % self.JOB, skill='Lockpick')
                line(T['pick'], dr, WORDS['pick_no'], [], skill='Lockpick')
                line(T['take'], dr, WORDS['take_yes'], [], 'set %s.take to 1' % self.JOB)
                line(T['keep'], dr, WORDS['keep_yes'], [])
                line(T['free'], dr, WORDS['free_yes'], [], 'set %s.free to 1' % self.JOB)
            else:
                r = n + 1
                four = [T['help'], T['mend'], T['guard'], T['rob'], T['wired'], T['pass']]
                line(hold, who, WORDS['t_hail_known'], [job('hired', '=', 1)], choices=[T['guard'], T['pass']])
                line(hold, who, WORDS['t_hail'], [], choices=four)
                line(T['help'], who, WORDS['help_yes'], [_cond(47, '>=', HELP, stim, 0, 1)],
                     'player.RemoveItem Stimpak %d\n%s%s' % (HELP, fame, RS.bump('court', HELPED)))
                line(T['help'], who, WORDS['help_no'], [])
                go = 'set %s.route to %d\nset %s.go to 1' % (self.JOB, r, self.JOB)
                line(T['guard'], who, WORDS['guard_yes'], [band('>=', 1), job('on', '=', 0)], go)
                line(T['guard'], who, WORDS['guard_no'], [])
                take = '\n'.join(['RemoveItem %s %d' % (e, k2) for _k, k2, e in goods] + ['player.AddItem %s %d' % (e, k2) for _k, k2, e in goods])
                robbed = take + '\n' + infamy + RS.bump('court', ROBBED)
                line(T['rob'], who, WORDS['rob_yes'], [sp('>=', ROB)], robbed, skill=True)
                line(T['rob'], who, WORDS['rob_yes'], [sp('>=', ROB_ARMED), _cond(101, '=', 1, 0, 0, 1)], robbed, skill=True)
                line(T['rob'], who, WORDS['rob_no'], [], fight + '\n' + RS.bump('court', ROBBED), skill=True)
                line(T['mend'], who, WORDS['mend_yes'], [sk('Repair', '>=', MEND)], fame + RS.bump('court', HELPED), skill='Repair')
                line(T['mend'], who, WORDS['mend_no'], [], skill='Repair')
                line(T['wired'], who, WORDS['wired_yes'], [sk('Explosives', '>=', WIRED)], robbed, skill='Explosives')
                line(T['wired'], who, WORDS['wired_no'], [], fight + '\n' + RS.bump('court', ROBBED), skill='Explosives')
                line(T['pass'], who, WORDS['pass_yes'], [])
                line(qr.GREETING, extras[n], WORDS['tithe'], [], quest=job_key, choices=[T['pick']])
                line(T['pick'], extras[n], WORDS['pick_yes'], [sk('Lockpick', '>=', TITHE_PICK)], 'set %s.loose to %d' % (self.JOB, r), skill='Lockpick')
                line(T['pick'], extras[n], WORDS['pick_no'], [], skill='Lockpick')
        # map markers for the job: each group's, shown for the group you're with
        targets = {}
        if catchers:
            for n in range(len(rows)):
                dref = next(k for k, e in named.items() if e == 'FOLabCatchDrifter%02dRef' % (n + 1))
                targets.setdefault(10, []).append({'target': dref, 'flags': 0, 'conditions': [job('band', '=', n + 1)]})
            targets[20] = [{'target': hold_ref, 'flags': 0, 'conditions': []}]
            targets[30] = [{'target': hold_ref, 'flags': 0, 'conditions': []}]
        else:
            for n in range(len(rows)):
                cref = next(k for k, e in named.items() if e == self.ref(n, 0))
                targets.setdefault(10, []).append({'target': cref, 'flags': 0, 'conditions': [job('route', '=', n + 1)]})
        more, ledger = [], None
        if not catchers:
            ledger, more = self._ledger(gd, pr, job_key, job_stub, jscript_key, jrec)
            if ledger:
                targets[20] = [{'target': ledger, 'flags': 0, 'conditions': []}]
            else:                               # (no ledger in the mod: the collector takes the tally at the yard)
                for who in leaders:
                    line(hold, who, WORDS['tally_yard'], [stage_is('=', 20)], 'set %s.tally to 1' % self.JOB)
                    lines.insert(0, lines.pop())      # (said first: the round's end comes before the hail)
        rep.update({'lines': len(lines), 'leaders': len(leaders), 'groups': len(rows), 'goods': [e for _k, _n, e in goods],
                    'placed': sum(1 for o in out if o['op'] == 'place'), 'ledger': bool(ledger), 'named': sorted(named.values())})
        return out, rep, lines, {'key': job_key, 'script': jscript_key, 'plain': job_plain, 'targets': targets, 'more': more}

    def _ledger(self, gd, pr, job_key, job_stub, jscript_key, jrec):
        """The Tribute Ledger's terminal (tributeledger.py), when the mod has it, with one more menu item: the round's tally,
        handed in (it sets FOLabTributeGuard.tally; the job's script pays when you're at that stage). (ref key, ops)"""
        import terminals
        import tributeledger as TL
        tkey = _mod_key(pr, LEDGER_TERMINAL, 'TERM')
        if not tkey:
            return None, []
        ref = next((rk for c in pr.cells.values() for rk, r in (c.get('refs') or {}).items() if r.get('base') == tkey and not r.get('removed')), None)
        text = TL.TEXT.rstrip('\n') + "\n== Hand in a round's tally\nScript: set %s.tally to 1\nSays:\n  Tally entered. The clerk pays the guard.\n" % self.JOB
        spec = terminals.plan(text)
        from missouriterms import _WithScript
        forms = terminals.mod_forms(gd, pr, {job_key: job_stub, jscript_key: jrec})
        forms.pr = _WithScript(pr, jscript_key, jrec)       # (the item sets the job's variable: its script seen as in the mod)
        forms.pr.records[job_key] = job_stub
        made = terminals.records(gd, forms, spec)
        return ref, [{'op': 'record', 'key': tkey, 'record': made['terminal']}]


class _Ways(_Step):
    """The skill ways laid onto a mod that has the step already (the user's rule, 25 Nov 2026: many ways through every
    quest). Catchers: a Medicine cough when stopped, the one they're after passed off as sick (Medicine), the cage picked
    (Lockpick). Collectors: the porter's pack mended (Repair), the goods 'wired' (Explosives), a tithe's cage picked
    (Lockpick). New topics and lines, the new choices on the lines that lead to them, the job's script compiled again
    (its variables keep their numbers) and, for A Catch, stage 65. One Undo."""
    ADDS = {'catchers': ('cough', 'sick', 'pick'), 'collectors': ('mend', 'wired', 'pick')}

    def __init__(self, name):
        _Step.__init__(self, name)
        self.LABEL = {'catchers': 'More ways through: the catchers', 'collectors': 'More ways through: the collectors'}[name]

    def _have(self, gd, pr):
        q, j = _mod_key(pr, self.QUEST, 'QUST'), _mod_key(pr, self.JOB, 'QUST')
        if not q or not j:
            raise ValueError('the %s step first' % self.name)
        if _mod_key(pr, '%s%s' % (self.QUEST, self.ADDS[self.name][0].capitalize()), 'DIAL'):
            raise ValueError('the mod has these ways already')
        n = 0
        while _mod_key(pr, '%s%02d' % (self.LEAD, n + 1), 'NPC_'):
            n += 1
        return q, j, n

    def plan(self, gd, pr):
        _q, _j, n = self._have(gd, pr)
        return {'rows': [{'band': b + 1} for b in range(n)], 'skipped': []}

    def apply(self, pr, gd, P=None):
        import api_quests as aq
        import api_scripts
        import piratedeal
        import questrec as qr
        import repstanding as RS
        from activity import _new_key
        quest_key, job_key, n = self._have(gd, pr)
        catchers = self.name == 'catchers'
        rows = [{'people': [0, 0, 0]} for _ in range(n)]
        jscript_key = recordio.field(pr.records[job_key], 'SCRI')
        sc = api_scripts.scripts()
        import tes4
        known = {}                              # (the step's named refs, as the scripts see them: the mod's refs aren't forms to them)
        for c in pr.cells.values():
            for rk, r in (c.get('refs') or {}).items():
                e = r.get('edid') or ''
                if e.startswith(('FOLabCatch', 'FOLabTribute', 'FOLabCollector', 'FOLabTithe')) and not r.get('removed'):
                    base = pr.records.get(r.get('base')) or {}
                    known[rk] = {'type': 'ACHR' if base.get('type') == 'NPC_' else 'REFR', 'flags': tes4.PERSISTENT,
                                 'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': e}]}
        cj = sc.compile(self.job_script(rows), jscript_key, 'quest', known)
        if not hasattr(cj, 'subrecords'):
            raise ValueError('the %s script: %s' % (self.JOB, cj))
        jrec = sc._record_of(cj, '%sScript' % self.JOB)
        out, made = [{'op': 'record', 'key': jscript_key, 'record': jrec}], []
        T = {}
        for k in self.ADDS[self.name]:
            T[k] = _new_key(pr)
            edid = '%s%s' % (self.QUEST, k.capitalize())
            out.append({'op': 'record', 'key': T[k], 'record': qr.topic_record({'edid': edid, 'name': WORDS[k], 'priority': 50.0, 'kind': 0,
                                                                              'quests': [{'quest': quest_key, 'links': []}]})})
            made.append(edid)
        old = {k: pr.records[k] for k in (_mod_key(pr, '%s%s' % (self.QUEST, w.capitalize()), 'DIAL') for w in
                                          (('pay', 'free') if catchers else ('help', 'rob'))) if k}
        if len(old) != 2:
            raise ValueError("the step's own topics aren't all there")
        pay_or_help, free_or_rob = list(old)

        def choose(after, add, choices):
            out_ = list(choices)
            if add in out_:
                return out_
            out_.insert(out_.index(after) + 1 if after in out_ else len(out_), add)
            return out_
        texts = {WORDS[w]: w for w in ('c_hold', 'c_hold_low', 'd_hello', 'd_walk', 'd_caged', 't_hail', 'tithe')}
        changed = 0
        for k, rec in list(pr.records.items()):
            if rec.get('type') != 'INFO' or recordio.field(rec, 'QSTI') not in (quest_key, job_key):
                continue
            said = recordio.field(rec, 'NAM1')
            w = texts.get(said)
            if not w:
                continue
            ch = [s['value'] for s in rec['subs'] if s['tag'] == 'TCLT']
            if w in ('c_hold', 'c_hold_low'):
                ch = choose(pay_or_help, T['cough'], ch)
            elif w in ('d_hello', 'd_walk'):
                ch = choose(None, T['sick'], ch)
                ch.remove(T['sick'])
                ch.insert(ch.index(free_or_rob) if free_or_rob in ch else len(ch), T['sick'])
            elif w == 't_hail':
                ch = choose(pay_or_help, T['mend'], ch)
                ch = choose(free_or_rob, T['wired'], ch)
            else:                               # (d_caged, tithe)
                ch = choose(None, T['pick'], ch)
            new = json.loads(json.dumps(rec))
            subs = [s for s in new['subs'] if s['tag'] != 'TCLT']
            at = max(i for i, s in enumerate(subs) if s['tag'] in ('CTDA', 'NAM3', 'NAM2', 'NAM1', 'TRDT', 'NAME', 'PNAM', 'QSTI', 'DATA')) + 1
            subs[at:at] = [qr._F('TCLT', c, 'Choice') for c in ch]
            new['subs'] = subs
            out.append({'op': 'record', 'key': k, 'record': new})
            changed += 1
        pr.apply(self.LABEL, out)
        # the lines, compiled against the job's script as it is now
        jv = _vars(jrec)
        job = lambda var, op, v: _cond(79, op, v, job_key, jv[var])
        sk = lambda name, op, v: _cond(14, op, v, SKILLS[name], 0, 1)
        skill_of = {s: gd.key(next(f for f, (i, r) in gd.forms.items() if r.tag == 'AVIF' and gd.edid(f) == 'AV' + s)) for s in SKILLS}
        fight = 'StartCombat player'
        rep_court = _mod_key(pr, piratedeal.REPS['court'][0], 'REPU')
        fame = ('AddReputation %s 1 1\n' % piratedeal.REPS['court'][0]) if rep_court else ''
        infamy = ('AddReputation %s 0 1\n' % piratedeal.REPS['court'][0]) if rep_court else ''
        lines = []

        def line(topic, who_edid, words, conds, end, skill, choices=()):
            who = _mod_key(pr, who_edid, 'NPC_')
            l = aq.new_line_plain(gd, pr, topic, quest_key, who, words, conditions=list(conds))
            l['skill'] = skill_of[skill]
            if end:
                l['end'] = {'source': end, 'parts': None}
            l['choices'] = list(choices)
            lines.append(l)
        for b in range(1, n + 1):
            lead = '%s%02d' % (self.LEAD, b)
            if catchers:
                dr = 'FOLabCatchDrifter%02d' % b
                st = lambda op, v, b=b: job('state%d' % b, op, v)
                line(T['cough'], lead, WORDS['cough_yes'], [sk('Medicine', '>=', COUGH)], '', 'Medicine')
                back = [k for k in (_mod_key(pr, '%s%s' % (self.QUEST, w), 'DIAL') for w in ('Pay', 'Come', 'Refuse')) if k]
                line(T['cough'], lead, WORDS['cough_no'], [], '', 'Medicine', back)
                line(T['sick'], dr, WORDS['sick_yes'], [sk('Medicine', '>=', SICK), st('=', 1)], 'set %s.sick to 1' % self.JOB, 'Medicine')
                line(T['sick'], dr, WORDS['sick_no'], [], '', 'Medicine')
                line(T['pick'], dr, WORDS['pick_yes'], [sk('Lockpick', '>=', PICK), st('=', 1)], 'set %s.loose to 1' % self.JOB, 'Lockpick')
                line(T['pick'], dr, WORDS['pick_no'], [], '', 'Lockpick')
            else:
                goods = []
                for tag, e, k in GOODS:
                    try:
                        piratedeal._game(gd, e, tag)
                        goods.append((e, k))
                    except Exception:
                        pass
                take = '\n'.join(['RemoveItem %s %d' % g for g in goods] + ['player.AddItem %s %d' % g for g in goods])
                line(T['mend'], lead, WORDS['mend_yes'], [sk('Repair', '>=', MEND)], fame + RS.bump('court', HELPED), 'Repair')
                line(T['mend'], lead, WORDS['mend_no'], [], '', 'Repair')
                line(T['wired'], lead, WORDS['wired_yes'], [sk('Explosives', '>=', WIRED)], take + '\n' + infamy + RS.bump('court', ROBBED), 'Explosives')
                line(T['wired'], lead, WORDS['wired_no'], [], fight + '\n' + RS.bump('court', ROBBED), 'Explosives')
                tithe = 'FOLabTithe%02d' % b
                line(T['pick'], tithe, WORDS['pick_yes'], [sk('Lockpick', '>=', TITHE_PICK)], 'set %s.loose to %d' % (self.JOB, b), 'Lockpick')
                line(T['pick'], tithe, WORDS['pick_no'], [], '', 'Lockpick')
        more = []
        if catchers:                            # (A Catch's stage 65: passed off as sick)
            have = qr.quest_plain(pr.records[job_key])
            plain = self.job_plain(gd, pr)
            job_rec = self.job_record(gd, pr, {'key': job_key, 'script': jscript_key, 'plain': plain,
                                               'targets': {o['index']: o.get('targets', []) for o in have['objectives']}})
            more.append({'op': 'record', 'key': job_key, 'record': job_rec})
        pr.apply(self.LABEL, more + [{'op': 'record_new', 'record': aq._compiled_line(gd, pr, l)} for l in lines], merge=True)
        return {'made': made, 'lines': len(lines), 'choices_on': changed, 'bands': n}


def step(name):
    if name in ('catchers_ways', 'collectors_ways'):
        return _Ways(name.split('_')[0])
    if name not in ('catchers', 'collectors'):
        raise ValueError('a step of heldwatch: catchers, collectors, catchers_ways or collectors_ways')
    return _Step(name)
