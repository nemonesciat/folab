"""People with things to do (the user, 26 Nov 2026: "they might be standing, sitting, smoking? make them feel more
realistic"). Where the mod's civilians spend the day (a group of them within `GROUP` of each other, inside a place or out
in a camp or a market), the game's own markers and seats go down by the things that are there, placed as the game places
its own (learnt from every one in its files: `idle_learn`):

- round a campfire: two sit-on-the-ground seats (FloorSitMarker, a FURN: 102 from the fire's middle, at its stones,
  facing it) and someone warming their hands (DefaultFireBarrelIdleMarker, 115 off, facing it); by a fire barrel, the
  hand-warming marker;
- at a counter, a bar, a stall's front: someone leaning on it (CounterLean, a FURN, at its face, facing it); at a bar
  inside, someone drinking standing (DefaultBarIdleMARKER);
- at a table inside: someone reading over it (DefaultReadPaperOnHand; no marker named for a Mojave quest: the user, "Stop using Mojave stuff");
- anywhere the group stands about: a smoker (DefaultSmokingIdleMarker, one for every three people, two at most), someone
  with their arms folded (DefaultStandingArmsFoldedIdleMarker), someone shifting about (DefaultHumanIdleMarker); someone on
  their own, one of these.

Every spot is on the place's navmesh, on the floor they stand on, clear of furniture and of everyone (`clear`), and walked
to from one of them where the mod keeps the navmesh (pearllife's `_mesh_reach`). The mod's own sandbox packages they use
are let use idle markers and furniture (their type flags' No Idle Markers and No Furniture cleared; nothing else
changed). Chatting in pairs, eating and sleeping at night are their sandboxes' own (left on). Not done, and why: fishing
(the game has no fishing animation), leaning on walls and rails (the game does it 4 times in all, not enough to learn
from: they lean on counters and stalls instead).

    plan(gd, pr)             {'rows', 'skipped', 'markers', 'packages', 'groups'}
    ops(gd, pr, P)           (ops, report): one Undo
    picture(P, group, after) a top-down drawing of a group's ground, before or after (PIL)
"""
import math
import re

import recordio
import worldrest as wr

LABEL = 'People with things to do: seats by the fires, leaning, smoking, warming hands'
GROUP = 700.0
NEAR_THING = 600.0
GAP_PEOPLE, GAP_MARK = 64.0, 72.0
MARK = {'sit': 'FloorSitMarker', 'warm': 'DefaultFireBarrelIdleMarker', 'lean': 'CounterLean', 'drink': 'DefaultBarIdleMARKER',
        'read': 'DefaultReadPaperOnHand', 'smoke': 'DefaultSmokingIdleMarker', 'arms': 'DefaultStandingArmsFoldedIdleMarker',
        'idle': 'DefaultHumanIdleMarker'}
# how the game sets them against what they belong to (learnt from its own placements: the median of each)
FROM_MIDDLE = {'sit': 102.0, 'warm': 115.0}
FIRE = re.compile(r'campfire|firepit|bonfire|cookfire', re.I)
FIRE_BARREL = re.compile(r'barrel\w*fire|firebarrel', re.I)
COUNTER = re.compile(r'counter|backbar|bar0|barcounter|stall|kiosk|reception|desk', re.I)
TABLE = re.compile(r'table', re.I)
NO_IDLE_MARKERS, NO_FURNITURE = 0x8, 0x10


def _groups(S):
    civ = [a for a in S['actors'] if wr.victim(a)]
    out, done = [], set()
    for a in civ:
        if a['ref'] in done:
            continue
        g, todo = [], [a]
        while todo:
            x = todo.pop()
            if x['ref'] in done:
                continue
            done.add(x['ref'])
            g.append(x)
            todo += [y for y in civ if y['ref'] not in done and (y['cell'] == x['cell'] if x['world'] is None else y['world'] == x['world'])
                     and math.dist(y['p'][:2], x['p'][:2]) < GROUP and abs(y['p'][2] - x['p'][2]) < 200]
        out.append(g)
    return out


def _face(px, py, tx, ty):
    """the heading (z turn, radians) from p toward t, as the game turns refs (0 north, clockwise)"""
    return math.atan2(tx - px, ty - py) % (2 * math.pi)


def _piece_mid(pc):
    _k, _e, _t, p, s, bb = pc
    lx, ly = (bb[0] + bb[3]) / 2.0 * s, (bb[1] + bb[4]) / 2.0 * s
    c, sn = math.cos(p[5]), math.sin(p[5])
    return p[0] + lx * c + ly * sn, p[1] - lx * sn + ly * c, p[2] + bb[5] * s


def _on_floor(tris, x, y, z):
    best = None
    for t in tris:
        tz = wr._tri_z(t, x, y)
        if tz is not None and abs(tz - z) < 48 and (best is None or abs(tz - z) < abs(best - z)):
            best = tz
    return best


def _clear(S, ck, tris, x, y, z, people, marks, furn=False, skip=None):
    """Whether a spot is on this floor's navmesh, clear of furniture (seats need a little more room) and of everyone."""
    fz = _on_floor(tris, x, y, z)
    if fz is None:
        return None
    if any(math.dist((x, y), q) < GAP_PEOPLE for q in people) or any(math.dist((x, y), q) < GAP_MARK for q in marks):
        return None
    pad = 30 if furn else 12
    for pc in S['pieces'].get(ck, ()):
        if not wr.is_furniture(pc) or pc[0] == skip:     # (the counter leant on is meant to be close)
            continue
        _k, _e, _t, p, s, bb = pc
        lx, ly = wr._local(pc, x, y)
        if bb[0] - pad / s <= lx <= bb[3] + pad / s and bb[1] - pad / s <= ly <= bb[4] + pad / s and p[2] + bb[2] * s - 10 <= fz + 60 and fz <= p[2] + bb[5] * s:
            return None
    return fz


def _ring(S, ck, tris, cx, cy, z, r, n, people, marks, furn, start=0.0):
    """Up to n clear spots round (cx, cy) at r, facing it."""
    got = []
    for k in range(16):
        a = start + k * (2 * math.pi / 16)
        x, y = cx + r * math.sin(a), cy + r * math.cos(a)
        fz = _clear(S, ck, tris, x, y, z, people, marks + [g[:2] for g in got], furn)
        if fz is not None:
            got.append((round(x, 1), round(y, 1), round(fz, 1), round(_face(x, y, cx, cy), 4)))
            if len(got) >= n:
                break
    return got


def _face_spot(S, ck, tris, pc, people, marks):
    """A spot at a counter's long face, on the floor, facing it (CounterLean's place)."""
    _k, _e, _t, p, s, bb = pc
    w, d = (bb[3] - bb[0]) * s, (bb[4] - bb[1]) * s
    mx, my, _top = _piece_mid(pc)
    c, sn = math.cos(p[5]), math.sin(p[5])
    # (the long faces, each side; out from it by half the depth and a little)
    off = (d if w >= d else w) / 2.0 + 18
    for sign in (1, -1):
        nx, ny = (sn * sign, c * sign) if w >= d else (c * sign, -sn * sign)
        x, y = mx + nx * off, my + ny * off
        fz = _clear(S, ck, tris, x, y, p[2] + bb[2] * s, people, marks, True, skip=pc[0])
        if fz is not None:
            return (round(x, 1), round(y, 1), round(fz, 1), round(_face(x, y, mx, my), 4))
    return None


def _free(S, ck, tris, cx, cy, z, people, marks, n):
    """n clear standing spots among the group, from near its middle outward."""
    got = []
    for r in (140, 200, 260, 320, 380):
        got += _ring(S, ck, tris, cx, cy, z, r, n - len(got), people, marks + [g[:2] for g in got], False, start=0.4 * r)
        if len(got) >= n:
            break
    return got


def plan(gd, pr):
    import api_characters as ac
    S = wr.survey(gd, pr)
    groups = _groups(S)
    marks, rows, skipped, pk_seen = [], [], [], {}
    for n, g in enumerate(groups):
        ck = g[0]['cell']
        tris = S['nav'].get(ck)
        if not tris:
            skipped.append('group %d (%d at %s): no navmesh' % (n, len(g), g[0]['edid']))
            continue
        people = [a['p'][:2] for a in S['actors'] if a['cell'] == ck]
        here = [m['p'][:2] for m in marks] + [pc[3][:2] for pc in S['pieces'].get(ck, ()) if 'marker' in pc[1].lower()]   # (the game's markers already there)
        cx, cy = sum(a['p'][0] for a in g) / len(g), sum(a['p'][1] for a in g) / len(g)
        z = sorted(a['p'][2] for a in g)[len(g) // 2]
        near = lambda pc: min(math.dist(_piece_mid(pc)[:2], a['p'][:2]) for a in g) < NEAR_THING
        pcs = [pc for pc in S['pieces'].get(ck, ()) if near(pc)]
        mine = []

        def add(kind, spots):
            for x, y, zz, rz in spots:
                mine.append({'kind': kind, 'cell': ck, 'p': [x, y, zz, 0.0, 0.0, rz], 'group': n})
        inside = g[0]['world'] is None
        for pc in [pc for pc in pcs if FIRE.search(pc[1])][:2]:
            fx, fy, _t = _piece_mid(pc)
            add('sit', _ring(S, ck, tris, fx, fy, z, FROM_MIDDLE['sit'], 2, people, here + [m['p'][:2] for m in mine], True))
            add('warm', _ring(S, ck, tris, fx, fy, z, FROM_MIDDLE['warm'], 1, people, here + [m['p'][:2] for m in mine], False, start=math.pi))
        for pc in [pc for pc in pcs if FIRE_BARREL.search(pc[1])][:2]:
            fx, fy, _t = _piece_mid(pc)
            add('warm', _ring(S, ck, tris, fx, fy, z, FROM_MIDDLE['warm'], 1, people, here + [m['p'][:2] for m in mine], False))
        counters = [pc for pc in pcs if COUNTER.search(pc[1]) and 60 <= (pc[5][5] - pc[5][2]) * pc[4] <= 140][:2]
        for pc in counters:
            s = _face_spot(S, ck, tris, pc, people, here + [m['p'][:2] for m in mine])
            if s:
                add('lean', [s])
                if inside and re.search('bar', pc[1], re.I):
                    add('drink', _free(S, ck, tris, s[0], s[1], z, people, here + [m['p'][:2] for m in mine], 1))
        if inside:
            for pc in [pc for pc in pcs if TABLE.search(pc[1]) and wr.is_furniture(pc)][:1]:
                tx, ty, _t = _piece_mid(pc)
                add('read', _ring(S, ck, tris, tx, ty, z, 90, 1, people, here + [m['p'][:2] for m in mine], False))
        if len(g) == 1:                      # (someone on their own: one thing to do, a smoke or a fidget)
            add('smoke' if n % 2 else 'idle', _free(S, ck, tris, cx, cy, z, people, here + [m['p'][:2] for m in mine], 1))
        else:
            smokers = min(2, max(1, len(g) // 3))
            add('smoke', _free(S, ck, tris, cx, cy, z, people, here + [m['p'][:2] for m in mine], smokers))
            add('arms', _free(S, ck, tris, cx, cy, z, people, here + [m['p'][:2] for m in mine], 1))
            add('idle', _free(S, ck, tris, cx, cy, z, people, here + [m['p'][:2] for m in mine], 1))
        # walked to from one of them, where the mod keeps the navmesh
        if pr.navmesh.get(ck):
            import pearllife
            mine = [m for m in mine if any(pearllife._mesh_reach(pr, ck, a['p'], m['p'], near=300.0, reach=96.0) for a in g[:3])]
        marks += mine
        rows.append({'group': n, 'people': len(g), 'who': sorted({re.sub(r'\d+$', '', a['edid']) for a in g})[:3], 'cell': ck,
                     'middle': [round(cx), round(cy), round(z)], 'markers': {k: sum(1 for m in mine if m['kind'] == k) for k in MARK if any(m['kind'] == k for m in mine)}})
        for a in g:
            r = ac.get_record(gd, pr, a['base'])
            for s in r['subs']:
                if s['tag'] == 'PKID' and s['value']:
                    pk_seen[s['value']] = True
    # the mod's own sandbox packages these people use, let use markers and furniture
    packages = []
    for k in pk_seen:
        rec = pr.records.get(k)
        if not rec or rec.get('type') != 'PACK':
            continue
        if ac.num(rec, 'PKDT', 'Type') != 12:
            continue
        tf = ac.num(rec, 'PKDT', 'Type flags')
        if tf & (NO_IDLE_MARKERS | NO_FURNITURE):
            packages.append({'key': k, 'edid': recordio.field(rec, 'EDID'), 'flags': tf, 'to': tf & ~(NO_IDLE_MARKERS | NO_FURNITURE)})
    rows.insert(0, {'groups': len(groups), 'markers': len(marks), 'by kind': {k: sum(1 for m in marks if m['kind'] == k) for k in MARK},
                    'packages opened': len(packages)})
    return {'rows': rows, 'skipped': [], 'markers': marks, 'packages': packages, 'groups': [[a['ref'] for a in g] for g in groups], 'survey_skipped': skipped,
            'S': S}


def ops(gd, pr, P=None):
    import copy
    import api_characters as ac
    import piratedeal
    from activity import _new_key
    P = P or plan(gd, pr)
    base = {k: gd.key(piratedeal._game(gd, e, 'FURN' if k in ('sit', 'lean') else 'IDLM')) for k, e in MARK.items()}
    out, rep = [], {'made': [], 'packages': []}
    for m in P['markers']:
        ck = m['cell']
        cell = None if ck.startswith('+') else gd.from_key(ck)
        world = gd.ext_cells.get(cell) if cell is not None else None
        if world is not None:           # (outside: the square it stands in)
            c = gd.grid(world).get((int(math.floor(m['p'][0] / 4096.0)), int(math.floor(m['p'][1] / 4096.0))))
            ck = gd.key(c) if c is not None else ck
        out.append({'op': 'place', 'cell': ck, 'key': _new_key(pr), 'ref': {'base': base[m['kind']], 'p': m['p'], 's': 1.0}})
        rep['made'].append(m['kind'])
    for p in P['packages']:
        rec = copy.deepcopy(pr.records[p['key']])
        ac.set_num(rec, 'PKDT', 'Type flags', p['to'])
        out.append({'op': 'record', 'key': p['key'], 'record': rec})
        rep['packages'].append(p['edid'])
    rep['by kind'] = {k: rep['made'].count(k) for k in MARK}
    return out, rep


# ---------- a picture of a group's ground ----------

COLOUR = {'sit': (214, 120, 40), 'warm': (230, 60, 40), 'lean': (60, 140, 220), 'drink': (150, 90, 200), 'read': (90, 170, 90),
          'smoke': (120, 120, 120), 'arms': (200, 170, 60), 'idle': (60, 180, 170)}


def picture(P, group, after, size=640, title=''):
    """A top-down drawing of one group's ground: navmesh grey, furniture outlined, people blue, and (after) the new
    markers in colour with a key."""
    from PIL import Image, ImageDraw
    S = P['S']
    refs = set(P['groups'][group])
    g = [a for a in S['actors'] if a['ref'] in refs]
    ck = g[0]['cell']
    cx, cy = sum(a['p'][0] for a in g) / len(g), sum(a['p'][1] for a in g) / len(g)
    half = 900.0
    k = size / (2 * half)
    pt = lambda x, y: ((x - cx + half) * k, (half - (y - cy)) * k)
    im = Image.new('RGB', (size, size + 70), (26, 24, 20))
    d = ImageDraw.Draw(im)
    for t in S['nav'].get(ck, ()):
        if all(abs(q[0] - cx) < half + 200 and abs(q[1] - cy) < half + 200 for q in t):
            d.polygon([pt(q[0], q[1]) for q in t], fill=(58, 56, 50), outline=(70, 68, 60))
    for pc in S['pieces'].get(ck, ()):
        _k, e, _t, p, s, bb = pc
        if abs(p[0] - cx) > half + 300 or abs(p[1] - cy) > half + 300:
            continue
        c, sn = math.cos(p[5]), math.sin(p[5])
        corners = []
        for lx, ly in ((bb[0], bb[1]), (bb[3], bb[1]), (bb[3], bb[4]), (bb[0], bb[4])):
            corners.append(pt(p[0] + (lx * c + ly * sn) * s, p[1] + (-lx * sn + ly * c) * s))
        col = (210, 150, 70) if FIRE.search(e) or FIRE_BARREL.search(e) else (180, 170, 150) if wr.is_furniture(pc) else (100, 96, 88)
        d.polygon(corners, outline=col)
    for a in S['actors']:
        if a['cell'] == ck and abs(a['p'][0] - cx) < half and abs(a['p'][1] - cy) < half:
            x, y = pt(a['p'][0], a['p'][1])
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(80, 140, 240) if a['ref'] in refs else (160, 160, 200))
    if after:
        for m in P['markers']:
            if m['group'] == group:
                x, y = pt(m['p'][0], m['p'][1])
                col = COLOUR[m['kind']]
                d.rectangle([x - 5, y - 5, x + 5, y + 5], fill=col)
                h = m['p'][5]
                d.line([x, y, x + 14 * math.sin(h), y - 14 * math.cos(h)], fill=col, width=2)
    d.text((10, size + 6), (title or ck) + (' - after' if after else ' - before'), fill=(235, 226, 207))
    if after:
        x0 = 10
        for kind, col in COLOUR.items():
            d.rectangle([x0, size + 30, x0 + 10, size + 40], fill=col)
            d.text((x0 + 14, size + 29), kind, fill=(200, 190, 170))
            x0 += 75
        d.text((10, size + 50), 'people blue; furniture outlined; fires orange; navmesh grey; 1,800 units across', fill=(160, 150, 130))
    return im
