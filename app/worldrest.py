"""The world at rest (the user, 26 Nov 2026: "assume the world is in a sort of equilibrium before the player arrives ... you
want to feel like you're the cause for the ripples in the pond"; "i saw lots standing on furniture before"; "don't make it
so random monsters are spawning nearby and killing npcs without there being a reason"). Two fixes and a list:

- **Off the furniture** (`furniture`): every actor Waikiki places (its own plugin's and the mod's), inside and out, whose
  feet stand on the top of, or inside, a table, counter, bed, bedroll, shelf, crate, barrel or the like (`FURN_WORDS`, the
  game's FURN and CONT; a piece taller than `BUILDING` is a building, not furniture) is moved to the nearest clear spot of
  its own place's navmesh (`clear_spot`): not inside any such piece, `GAP` from anyone else, within `REACH` of where it
  stood, on the same floor. With no navmesh there, it stays, and is listed.
- **Hostiles kept from people** (`hostiles`): a hostile (an aggressive creature, or a pirate of the Fiends' factions)
  within `NEAR` of a friendly person (a civilian of the mod's) moves out to `CLEAR` from every friendly, its group with it,
  the nearest spot of walked ground the way it already faced from them. Kept as they are, and listed: those a quest
  switches on and off (a ref's parent; the Kahuna Palms' ghouls and its court are one or the other, never both), a named
  ref a quest sends you to (the Huáng's pests), and those in the same place inside (a lair or a pen with its keeper).
- **Started by your coming** (`approach_triggers`): every script of the mod that starts something when the player comes
  near (GetDistance to the player with an Enable, a StartCombat, a combat package or a move), for the Workshop's list.

    survey(gd, pr)       actors, pieces and navmeshes of every place with an actor
    plan(gd, pr)         {'rows', 'skipped', 'moves', 'kept', 'stay', 'triggers'}
    ops(gd, pr, P)       (ops, report): one Undo
"""
import collections
import json
import math
import re

import recordio

LABEL = 'The world at rest: people off the furniture, hostiles kept from people'
FURN_WORDS = re.compile(r'table|desk|counter|bar(?!rel|racks|ricade)|shelf|shelv|crate|box|bed|cabinet|dresser|locker|barrel|footlocker|stool|chair|'
                        r'couch|sofa|bench|trunk|cart|pallet|workbench|sink|stove|fridge|vending|machine|piano|toilet|tub|barricade|duffle|bag', re.I)
BUILDING = 250.0                      # (a piece this tall someone stands inside is a building: a shack, a booth)
GAP, REACH = 56.0, 480.0
NEAR, CLEAR, FAR = 3000.0, 3300.0, 7000.0
HOSTILE_F = {'FiendsFactionNV', 'SmokerFaction'}
NOT_VICTIMS = re.compile(r'Pirate|Fiend|Raider|Catcher|Collector|Parley|Kalihi|Shouwei|Guard|Knight|Missouri|Squire|Bouncer|Patrol|Feral|Ghoul|V50', re.I)


# ---------- what stands where ----------

def _rec(gd, pr, k):
    return pr.records.get(k) or recordio.load(gd, gd.from_key(k))


def _typ(gd, pr, k):
    if k in pr.records:
        return pr.records[k]['type']
    try:
        return gd.forms[gd.from_key(k)][1].tag
    except (ValueError, KeyError):
        return None


def _ed(gd, pr, k):
    try:
        return recordio.field(_rec(gd, pr, k), 'EDID')
    except (ValueError, KeyError):
        return k


def _source(gd, pr, r, flag, depth=0):
    """the record a part comes from: template flags followed, a levelled list's first entry"""
    import api_characters as ac
    tp = recordio.field(r, 'TPLT')
    if depth > 6 or not tp or not ac.num(r, 'ACBS', 'Template flags') & flag:
        return r
    t = _typ(gd, pr, tp)
    while t in ('LVLN', 'LVLC') and depth < 8:
        first = next((f['value'] for s in _rec(gd, pr, tp)['subs'] if s['tag'] == 'LVLO' for f in s.get('fields', ()) if f.get('code') == 'F'), None)
        if not first:
            return r
        tp, t, depth = first, _typ(gd, pr, first), depth + 1
    return _source(gd, pr, _rec(gd, pr, tp), flag, depth + 1) if t in ('NPC_', 'CREA') else r


def survey(gd, pr):
    """{'actors': [...], 'pieces': {cell: [...]}, 'nav': {cell: (verts, tris)}} over every place of Waikiki's (its plugin's
    cells and the mod's own), as the mod leaves them."""
    import api_characters as ac
    import navbuild
    wi = gd.names.index('waikiki.esp') if 'waikiki.esp' in gd.names else None
    cache = {}

    def who(b):
        if b not in cache:
            r = _rec(gd, pr, b)
            ai, fa = _source(gd, pr, r, 0x10), _source(gd, pr, r, 0x4)
            cache[b] = {'edid': _ed(gd, pr, b), 'type': r['type'], 'aggr': ac.num(ai, 'AIDT', 'Aggression'),
                        'facts': [_ed(gd, pr, f['value']) for s in fa['subs'] if s['tag'] == 'SNAM' for f in s.get('fields', ()) if f.get('code') == 'F' and f['value']]}
        return cache[b]

    def bounds(b):
        try:
            r = _rec(gd, pr, b)
        except (ValueError, KeyError):
            return None
        s = next((s for s in r['subs'] if s['tag'] == 'OBND' and s.get('kind') == 'struct'), None)
        if not s:
            return None
        v = {f['name']: f['value'] for f in s['fields'] if f.get('name')}
        return [v.get(k, 0) for k in ('X1', 'Y1', 'Z1', 'X2', 'Y2', 'Z2')]
    keys = ([gd.key(c) for c, (i, r) in gd.forms.items() if r.tag == 'CELL' and i == wi] if wi is not None else []) + [k for k in pr.cells if k.startswith('+')]
    actors, pieces = [], {}
    for ck in dict.fromkeys(keys):
        cell = None if ck.startswith('+') else gd.from_key(ck)
        mine = (pr.cells.get(ck) or {}).get('refs', {})
        rows = []
        if cell is not None:
            for r in gd.refs(cell):
                if r['base'] is None or not r['pos']:
                    continue
                k = gd.key(r['ref'])
                ch = mine.get(k) or {}
                if ch.get('removed'):
                    continue
                rows.append((k, ch.get('base') or gd.key(r['base']), ch.get('p') or list(r['pos']) + list(r['rot']), ch.get('s', r['scale']),
                             dict(ch.get('props') or {}), ch.get('edid') or (gd.edid(r['ref']) if r['ref'] in gd.forms else '')))
        for k, ch in mine.items():
            if k.startswith('+') and not ch.get('removed') and ch.get('p') and ch.get('base'):
                rows.append((k, ch['base'], ch['p'], ch.get('s', 1.0), dict(ch.get('props') or {}), ch.get('edid') or ''))
        world = gd.ext_cells.get(cell) if cell is not None else None
        here = []
        for k, b, p, s, props, redid in rows:
            t = _typ(gd, pr, b)
            if t in ('NPC_', 'CREA'):
                actors.append(dict(who(b), cell=ck, world=world, ref=k, base=b, p=list(p[:6]), props=props, ref_edid=redid))
            elif t in ('FURN', 'STAT', 'CONT', 'MSTT', 'ACTI', 'TERM', 'MISC'):
                bb = bounds(b)
                if bb and bb[5] - bb[2] > 8:
                    here.append((k, _ed(gd, pr, b), t, list(p[:6]), s or 1.0, bb))
        pieces[ck] = here
    cells = {a['cell'] for a in actors}
    nav = {}
    for ck in cells:
        try:
            s = navbuild.shape(gd, pr, ck)
        except Exception:
            continue
        if s.get('source'):
            v, T = s['verts'], s['tris']
            nav[ck] = [((v[a * 3], v[a * 3 + 1], v[a * 3 + 2]), (v[b * 3], v[b * 3 + 1], v[b * 3 + 2]), (v[c * 3], v[c * 3 + 1], v[c * 3 + 2]))
                       for a, b, c in (T[i:i + 3] for i in range(0, len(T), 3))]
    return {'actors': actors, 'pieces': {k: v for k, v in pieces.items() if k in cells}, 'nav': nav}


# ---------- off the furniture ----------

def _tri_z(t, x, y):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
    d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(d) < 1e-9:
        return None
    l1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
    l2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
    l3 = 1 - l1 - l2
    if min(l1, l2, l3) < -0.02:
        return None
    return l1 * az + l2 * bz + l3 * cz


def _local(piece, x, y):
    _k, _e, _t, p, s, bb = piece
    dx, dy = x - p[0], y - p[1]
    c, sn = math.cos(-p[5]), math.sin(-p[5])
    return (dx * c - dy * sn) / s, (dx * sn + dy * c) / s


def is_furniture(piece):
    """Something to stand on or in by mistake: not a building, and not a marker (a dance or sit marker is meant to be
    stood at: it's where its user goes)."""
    _k, e, t, _p, s, bb = piece
    if 'marker' in e.lower():
        return False
    return (t in ('FURN', 'CONT') or bool(FURN_WORDS.search(e))) and (bb[5] - bb[2]) * s < BUILDING


def on_furniture(pieces, x, y, z):
    """[(piece's editor ID, 'on' or 'inside')] an actor at x, y, z stands on top of or inside."""
    out = []
    for pc in pieces:
        if not is_furniture(pc):
            continue
        _k, e, _t, p, s, bb = pc
        lx, ly = _local(pc, x, y)
        if not (bb[0] - 4 <= lx <= bb[3] + 4 and bb[1] - 4 <= ly <= bb[4] + 4):
            continue
        top, bot = p[2] + bb[5] * s, p[2] + bb[2] * s
        if z - 40 <= top <= z + 12 and (bb[5] - bb[2]) * s > 14:
            out.append((e, 'on'))
        elif bot - 10 <= z <= top - 15 and top - bot > 30 and min(lx - bb[0], bb[3] - lx, ly - bb[1], bb[4] - ly) * s > 8:
            out.append((e, 'inside'))
    return out


def clear_spot(tris, pieces, others, x, y, z):
    """The nearest spot of the place's navmesh, on the floor the actor stood over, clear of every piece of furniture and
    of everyone else: (x, y, z) or None."""
    best = None
    for t in tris:
        cx, cy = sum(q[0] for q in t) / 3, sum(q[1] for q in t) / 3
        d = math.hypot(cx - x, cy - y)
        if d > REACH or (best and d >= best[0]):
            continue
        cz = _tri_z(t, cx, cy)
        if cz is None or not (z - 160 <= cz <= z + 24):
            continue
        if any(math.hypot(cx - o[0], cy - o[1]) < GAP for o in others):
            continue
        blocked = False
        for pc in pieces:
            if not is_furniture(pc):
                continue
            _k, _e, _t, p, s, bb = pc
            lx, ly = _local(pc, cx, cy)
            if bb[0] - 24 <= lx <= bb[3] + 24 and bb[1] - 24 <= ly <= bb[4] + 24 and p[2] + bb[2] * s - 10 <= cz + 60 and cz <= p[2] + bb[5] * s:
                blocked = True
                break
        if not blocked:
            best = (d, (round(cx, 1), round(cy, 1), round(cz, 1)))
    return best[1] if best else None


def furniture(S):
    moves, stay = [], []
    for ck in sorted({a['cell'] for a in S['actors']}):
        pcs = S['pieces'].get(ck, ())
        here = [a for a in S['actors'] if a['cell'] == ck]
        taken = [a['p'][:2] for a in here]
        for a in here:
            x, y, z = a['p'][:3]
            hit = on_furniture(pcs, x, y, z)
            if not hit:
                continue
            tris = S['nav'].get(ck)
            spot = clear_spot(tris, pcs, [q for q in taken if q != a['p'][:2]], x, y, z) if tris else None
            row = {'cell': ck, 'ref': a['ref'], 'who': a['edid'], 'on': hit[0][0], 'how': hit[0][1], 'from': [round(v) for v in a['p'][:3]]}
            if spot:
                moves.append(dict(row, to=list(spot), p=[spot[0], spot[1], spot[2]] + list(a['p'][3:6])))
                taken = [q for q in taken if q != a['p'][:2]] + [list(spot[:2])]
            else:
                stay.append(dict(row, why='no navmesh' if not tris else 'no clear spot within %d' % REACH))
    return moves, stay


# ---------- hostiles kept from people ----------

def hostile(a):
    if a['type'] == 'CREA':
        return a['aggr'] >= 1
    return bool(set(a['facts']) & HOSTILE_F) or a['aggr'] >= 2


def victim(a):
    return a['type'] == 'NPC_' and not hostile(a) and not NOT_VICTIMS.search(a['edid'])


def _never_together(h, f):
    """Switched one against the other by one parent (the Kahuna Palms' ghouls appear when its court is gone)."""
    ph, pf = h['props'].get('parent') or {}, f['props'].get('parent') or {}
    return ph.get('ref') and ph.get('ref') == pf.get('ref') and bool(ph.get('opposite')) != bool(pf.get('opposite'))


def hostiles(gd, pr, S):
    H = [a for a in S['actors'] if hostile(a)]
    F = [a for a in S['actors'] if victim(a)]
    near, kept = [], []
    for h in H:
        close = [(math.dist(h['p'][:2], f['p'][:2]), f) for f in F
                 if (h['world'] is None and f['cell'] == h['cell']) or (h['world'] is not None and h['world'] == f['world'])]
        close = [(d, f) for d, f in close if d < NEAR and not _never_together(h, f)]
        if not close:
            continue
        d, f = min(close, key=lambda c: c[0])
        row = {'cell': h['cell'], 'ref': h['ref'], 'who': h['edid'], 'near': f['edid'], 'apart': round(d)}
        if h['props'].get('parent') or h['props'].get('enabled') is False:
            kept.append(dict(row, why='a quest switches it on and off'))
        elif h['ref_edid']:
            kept.append(dict(row, why='a named ref a quest sends you to (%s)' % h['ref_edid']))
        elif h['world'] is None:
            kept.append(dict(row, why='inside the same place (a lair or a pen with its keeper)'))
        else:
            near.append((h, f))
    # groups: hostiles of one kind within 900 of each other move together
    groups, done = [], set()
    for h, f in near:
        if h['ref'] in done:
            continue
        g = [x for x, _f in near if x['ref'] not in done and x['edid'] == h['edid'] and math.dist(x['p'][:2], h['p'][:2]) < 900]
        done |= {x['ref'] for x in g}
        groups.append(g)
    moves, stay = [], []
    for g in groups:
        world = g[0]['world']
        friends = [f['p'][:2] for f in F if f['world'] == world]
        cx, cy = sum(a['p'][0] for a in g) / len(g), sum(a['p'][1] for a in g) / len(g)
        spot = _away(gd, pr, world, friends, cx, cy, [a['p'][2] for a in g])
        if not spot:
            stay += [{'cell': a['cell'], 'ref': a['ref'], 'who': a['edid'], 'why': 'no walked ground found %d away' % CLEAR} for a in g]
            continue
        for a in g:
            nx, ny = spot[0] + (a['p'][0] - cx), spot[1] + (a['p'][1] - cy)
            nz = _ground(gd, pr, world, nx, ny)
            if nz is None or nz < _water(gd, pr, world) + 16:
                nx, ny, nz = spot[0] + (a['p'][0] - cx) * 0.3, spot[1] + (a['p'][1] - cy) * 0.3, spot[2]
            moves.append({'cell': a['cell'], 'ref': a['ref'], 'who': a['edid'], 'from': [round(v) for v in a['p'][:3]],
                          'p': [round(nx, 1), round(ny, 1), round(nz if nz is not None else spot[2], 1)] + list(a['p'][3:6]),
                          'base': a['base'], 'props': a['props'], 'apart_now': round(min(math.dist((nx, ny), f) for f in friends))})
    return moves, kept, stay


def _ground(gd, pr, world, x, y):
    """The navmesh's height at x, y in the world's square there (the mod's or the game's), or None."""
    import navbuild
    c = gd.grid(world).get((int(math.floor(x / 4096.0)), int(math.floor(y / 4096.0))))
    if c is None:
        return None
    try:
        s = navbuild.shape(gd, pr, gd.key(c))
    except Exception:
        return None
    if not s.get('source'):
        return None
    v, T = s['verts'], s['tris']
    best = None
    for i in range(0, len(T), 3):
        a, b, cc = T[i:i + 3]
        t = ((v[a * 3], v[a * 3 + 1], v[a * 3 + 2]), (v[b * 3], v[b * 3 + 1], v[b * 3 + 2]), (v[cc * 3], v[cc * 3 + 1], v[cc * 3 + 2]))
        z = _tri_z(t, x, y)
        if z is not None and (best is None or z > best):
            best = z
    return best


def _water(gd, pr, world):
    """The world's water height (its DNAM's second number; 0 when it says none)."""
    import struct
    try:
        d = gd.fields(world).get('DNAM', b'')
        return struct.unpack_from('<f', d, 4)[0] if len(d) >= 8 else 0.0
    except (KeyError, struct.error):
        return 0.0


def _away(gd, pr, world, friends, cx, cy, zs):
    """The nearest walked spot at least CLEAR from every friendly, the way away from the nearest of them first, on dry
    ground (above the world's water, unless they stood in it)."""
    sea = _water(gd, pr, world)
    wet = min(zs) < sea
    fx, fy = min(friends, key=lambda f: math.dist(f, (cx, cy)))
    base = math.atan2(cy - fy, cx - fx)
    for r in range(512, int(FAR) + 1, 256):
        for da in (0, 0.35, -0.35, 0.7, -0.7, 1.05, -1.05, 1.4, -1.4, 1.75, -1.75, 2.1, -2.1, 2.45, -2.45, 2.8, -2.8, math.pi):
            x, y = cx + r * math.cos(base + da), cy + r * math.sin(base + da)
            if min(math.dist((x, y), f) for f in friends) < CLEAR:
                continue
            z = _ground(gd, pr, world, x, y)
            if z is not None and abs(z - sum(zs) / len(zs)) < 1200 and (wet or z > sea + 16):
                return (x, y, z)
    return None


# ---------- started by your coming ----------

def approach_triggers(pr):
    """[(script's editor ID, what it does)] of the mod's scripts that start something when the player comes near."""
    out = []
    for k, r in pr.records.items():
        if r.get('type') not in ('SCPT', 'QUST', 'INFO'):
            continue
        for s in r['subs']:
            if s['tag'] != 'SCTX':
                continue
            try:
                src = bytes.fromhex(s['value']).decode('cp1252', 'replace') if s.get('kind') == 'raw' else str(s.get('value'))
            except ValueError:
                continue
            near = re.search(r'GetDistance\s+player|player\.GetDistance', src, re.I)
            act = re.findall(r'\b(Enable|StartCombat|MoveTo|EvaluatePackage|AddScriptPackage|SetAlly|SetEnemy|PlaceAtMe)\b', src)
            if near and act:
                out.append((recordio.field(r, 'EDID') or k, sorted(set(act))))
    return sorted(out)


# ---------- the step ----------

def plan(gd, pr):
    S = survey(gd, pr)
    fm, fstay = furniture(S)
    hm, kept, hstay = hostiles(gd, pr, S)
    rows = [{'actors': len(S['actors']), 'off the furniture': len(fm), 'furniture left (no spot)': len(fstay), 'hostiles moved out': len(hm),
             'hostiles kept on purpose': len(kept), 'hostiles left (no ground)': len(hstay)}]
    rows += [dict(m, kind='furniture') for m in fm] + [dict({k: v for k, v in m.items() if k not in ('props', 'base')}, kind='hostile') for m in hm]
    return {'rows': rows, 'skipped': [], 'furniture': fm, 'hostiles': hm, 'kept': kept, 'stay': fstay + hstay, 'triggers': approach_triggers(pr)}


def ops(gd, pr, P=None):
    """One Undo: each move where it stands (its own square); a hostile moved into another square of the world is put
    down there anew (the mod's own taken out; a plugin's disabled and sunk, as the writer does any game ref removed)."""
    from activity import _new_key
    P = P or plan(gd, pr)
    out, rep = [], {'moved off furniture': 0, 'hostiles moved': 0, 'kept': len(P['kept']), 'stay': len(P['stay']), 'made': []}
    for m in P['furniture']:
        out.append({'op': 'move', 'cell': m['cell'], 'ref': m['ref'], 'p': m['p']})
        rep['moved off furniture'] += 1
        rep['made'].append('%s off %s' % (m['who'], m['on']))
    for m in P['hostiles']:
        cell = None if m['cell'].startswith('+') else gd.from_key(m['cell'])
        world = gd.ext_cells.get(cell)
        new = gd.grid(world).get((int(math.floor(m['p'][0] / 4096.0)), int(math.floor(m['p'][1] / 4096.0)))) if world is not None else None
        if new is None or gd.key(new) == m['cell']:
            out.append({'op': 'move', 'cell': m['cell'], 'ref': m['ref'], 'p': m['p']})
        else:
            out.append({'op': 'remove', 'cell': m['cell'], 'ref': m['ref']})
            ref = {'base': m['base'], 'p': m['p'], 's': 1.0}
            if m.get('props'):
                ref['props'] = m['props']
            out.append({'op': 'place', 'cell': gd.key(new), 'key': _new_key(pr), 'ref': ref})
        rep['hostiles moved'] += 1
        rep['made'].append('%s moved out' % m['who'])
    return out, rep
