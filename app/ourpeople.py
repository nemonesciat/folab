"""Only Waikiki's own people (the user, 23 Nov 2026: "we shouldn't have any Mojave people, actually. only our people. or new
generic NPCs for the mod").

`placed(gd, pr)` lists every actor standing in the mod's cells (its source plugin's and its changes) whose base is the game's
own NPC_ or levelled list, not a record of the mod's. `ops(gd, pr)` decides each, one Undo:

  a gang's man (Fiends, Powder Gangers, raiders, Jackals, Vipers, Khans by faction, peopledress.mojave_side)
        swapped for one of the mod's pirates (`PIRATES`, by turn): same ref, so its spot, links and enable parent stay; the
        pirate's own packages, and peopletalk's pirate pool speaks for it
  a child (a child race, or a list of them)
        swapped for a child of the mod's own (`child`): a copy of one of the game's ordinary children, its look by template,
        named Child, no faction, no script, sandboxing where it stands; never one face twice
  anyone else (the Mojave's named people, NCR, Legion, the game's townsfolk)
        removed: none of it makes sense on the island
The Moana's guest and top floors (the user, 23 Nov 2026: "court and guests: the Kahuna rules Waikiki, so the Moana is
lived in") are `court_ops`'s instead: the gang there removed, and court retainers, servants, guests and a few court guards
of the mod's own (`COURT`, new records, a face each never used before) stood on the best of the gang's spots (on the
navmesh, clear of the way in): guards nearest the doors, the rest by beds, chairs and the game's idle markers. All
friendly, in the Kahuna's Court, sandboxing (sleeping, eating, sitting) where they stand.
One another ref names (an enable parent, a link) is never removed, only reported. `own_base` is the same choice for a
builder about to place someone (hotelfloors, activity): it gives the mod's record to place instead, or None to leave out.
"""
import json
import re
import struct
import zlib

import recordio

PIRATES = ('FOLabPirateLvlFiend2GunVarNV', 'FOLabPirateLvlRaider1GunVar', 'FOLabPirateLvlFiend2RifleVarNV',
           'FOLabPirateLvlFiend2MeleeVarNV', 'FOLabPirateLvlRaider1MeleeVar')
CHILD_FACES = 'EncVBSRefugeeChild'           # (the game's ordinary children: one record each look)
CHILD_NAME = 'Child'
CHILD_PACKAGE = 'DefaultSandboxEditorLocation512'
ACTORS = ('NPC_', 'LVLN')
USE_TRAITS, USE_INVENTORY = 0x01, 0x100


def _edid(gd, pr, key):
    if key.startswith('+'):
        return recordio.field(pr.records.get(key) or {'subs': []}, 'EDID')
    return gd.edid(gd.from_key(key))


def _src_index(gd, pr):
    import os
    mine = pr.plugin.lower()
    return next((i for i, p in enumerate(gd.plugins) if os.path.basename(p.path).lower() == mine), None)


def _game_actor(gd, pr, base, src_i, memo):
    """True when base is the game's NPC_ or LVLN (not the mod's own, nor one its source plugin holds)."""
    if base in memo:
        return memo[base]
    got = False
    if base and not base.startswith('+'):
        try:
            f = gd.from_key(base)
            i, r = gd.forms[f]
            got = r.tag in ACTORS and i != src_i
        except (KeyError, ValueError):
            got = False
    memo[base] = got
    return got


def placed(gd, pr):
    """[{cell, ref, base, edid, type}] of every game actor standing in the mod's cells (removed ones not counted)."""
    import indoors
    src_i = _src_index(gd, pr)
    cells = set(pr.cells)
    if src_i is not None:
        for f, (i, r) in gd.forms.items():
            if i == src_i and r.tag == 'CELL':
                cells.add(gd.key(f))
    memo, rows = {}, []
    for ck in sorted(cells):
        for rk, base, _p, _s in indoors.placed(gd, pr, ck):
            if _game_actor(gd, pr, base, src_i, memo):
                f = gd.from_key(base)
                rows.append({'cell': ck, 'ref': rk, 'base': base, 'edid': gd.edid(f), 'type': gd.forms[f][1].tag})
    return rows


# ---------- what each is ----------

def _entries(gd, fid, depth=0):
    """The NPC_ forms a levelled list (or an NPC_) can give."""
    r = gd.forms[fid][1]
    if r.tag == 'NPC_' or depth > 6:
        return [fid]
    out = []
    for s in recordio.load(gd, fid)['subs']:
        if s['tag'] == 'LVLO':
            k = next((f['value'] for f in s['fields'] if f.get('code') == 'F'), None)
            if k:
                try:
                    out += _entries(gd, gd.from_key(k), depth + 1)
                except (KeyError, ValueError):
                    pass
    return out


def is_child(gd, fid):
    """Every NPC_ it can give is of a child race."""
    got = _entries(gd, fid)
    if not got:
        return False
    for f in got:
        race = recordio.field(recordio.load(gd, f), 'RNAM')
        try:
            if 'child' not in gd.edid(gd.from_key(race)).lower():
                return False
        except (KeyError, ValueError, AttributeError):
            return False
    return True


def kind_of(gd, base):
    """'gang', 'child' or 'other' for a game actor's base."""
    import peopledress as PD
    fid = gd.from_key(base)
    if is_child(gd, fid):
        return 'child'
    side = PD.mojave_side(gd, base)
    return 'gang' if side and side not in ('Legion',) else 'other'


# ---------- the mod's own ----------

def _mod_keys(pr, edids):
    by = {recordio.field(r, 'EDID'): k for k, r in pr.records.items() if r.get('type') == 'NPC_'}
    return [by[e] for e in edids if e in by]


def child_faces(gd):
    """The game's ordinary children, one record each look, in a set order."""
    from castawayquest import _game_form
    return sorted(set(_entries(gd, _game_form(gd, CHILD_FACES, 'LVLN'))))


def child(gd, pr, face, edid):
    """A child of the mod's own: the game child's record with its look and clothes, named Child, no faction, script or
    template, sandboxing where it stands."""
    import api_characters as ac
    import peopledress as PD
    rec = recordio.load(gd, face)
    flags = ac.num(rec, 'ACBS', 'Template flags')
    if flags & USE_TRAITS:
        raise ValueError('%s takes its look from a template' % gd.edid(face))
    inv = recordio.load(gd, PD.inventory_source(gd, face)) if flags & USE_INVENTORY else rec
    clothes = [json.loads(json.dumps(s)) for s in inv['subs'] if s['tag'] == 'CNTO']
    rec['src'] = ''
    rec['copied_from'] = gd.key(face)
    rec['subs'] = [s for s in rec['subs'] if s['tag'] not in ('SCRI', 'PKID', 'CNTO', 'SNAM', 'TPLT', 'EITM', 'COED')]
    recordio.set_field(rec, 'EDID', edid, label='Editor ID')
    if ac.one(rec, 'FULL'):
        recordio.set_field(rec, 'FULL', CHILD_NAME)
    else:
        ac.insert(rec, {'tag': 'FULL', 'label': 'Name', 'kind': 'z', 'value': CHILD_NAME})
    for s in clothes:
        ac.insert(rec, s)
    ac.insert(rec, {'tag': 'PKID', 'label': 'AI package', 'kind': 'F', 'value': gd.key(ac._find(gd, 'PACK', CHILD_PACKAGE))})
    # (its look by template, traits only, so the game's painted face for that child comes with it: factionfolk's way)
    import factionfolk as ff
    ac.insert(rec, ff._set_link(ff._sub('NPC_', 'TPLT', struct.pack('<I', 0)), gd.key(face)))
    ac.set_num(rec, 'ACBS', 'Template flags', USE_TRAITS)
    ac.set_num(rec, 'ACBS', 'Flags', ac.num(rec, 'ACBS', 'Flags') & ~0x20)        # (not unique)
    ac.set_num(rec, 'AIDT', 'Aggression', 0)
    ac.set_num(rec, 'AIDT', 'Confidence', 0)
    ac.set_num(rec, 'AIDT', 'Services', 0)
    return rec


def _child_edid(gd, face):
    e = gd.edid(face)
    for w in ('VBSRefugee', 'Child'):
        e = e.replace(w, '')
    return 'FOLabChild' + (e or '%06X' % (face & 0xFFFFFF))


class Children:
    """Children of the mod's own, a face each in turn: those the mod has first, new ones made (and their keys reserved)
    as they run out; a face once only while there are faces left."""

    def __init__(self, gd, pr, reserve):
        self.gd, self.pr, self.reserve = gd, pr, reserve
        self.faces = child_faces(gd)
        have = {recordio.field(r, 'EDID'): k for k, r in pr.records.items() if r.get('type') == 'NPC_'}
        self.ready = {f: have.get(_child_edid(gd, f)) for f in self.faces}
        self.n = 0
        self.made = []

    def next(self):
        f = self.faces[self.n % len(self.faces)]
        self.n += 1
        if not self.ready[f]:
            e = _child_edid(self.gd, f)
            self.ready[f] = self.reserve(child(self.gd, self.pr, f, e))
            self.made.append(e)
        return self.ready[f]


def own_base(gd, pr, base, n=0, children=None):
    """For a builder: the mod's record to place where it would have placed the game's `base`, or None to leave it out.
    The mod's own records pass as they are."""
    if not base or base.startswith('+'):
        return base
    k = kind_of(gd, base)
    if k == 'gang':
        got = _mod_keys(pr, PIRATES)
        return got[n % len(got)] if got else None
    if k == 'child' and children is not None:
        return children.next()
    return None


def _names(value, keys):
    import peopledress as PD
    return PD._names(value, keys)


OUT_RADII = (150, 250, 350, 500, 700, 900)        # (rings searched round one standing inside a building)


def _out_of_buildings(gd, pr, swaps, rep):
    """'move' ops for swapped people outside who stand inside a building (indoors): to the nearest open ground on the
    navmesh round them (waikikilife.Spots, factionfolk._on_mesh). One with no such spot is reported."""
    import factionfolk as ff
    import waikikilife as WL
    out = []
    by_world = {}
    for o in swaps:
        ch = pr.cells[o['cell']]['refs'][o['ref']]
        p = ch['p']
        try:
            world = gd.ext_cells[gd.from_key(o['cell'])]
        except (KeyError, ValueError):
            continue
        if world not in by_world:
            sp = WL.Spots(gd, pr, world)
            sp.gd, sp.pr, sp.grid = gd, pr, gd.grid(world)
            by_world[world] = sp
        sp = by_world[world]
        if not sp.B.inside(p[0], p[1], p[2]):
            continue
        got = None
        for r in OUT_RADII:
            for t in range(16):
                a = t * 2 * 3.141592653589793 / 16
                import math
                x, y = p[0] + r * math.sin(a), p[1] + r * math.cos(a)
                z = sp.stand(x, y, apart=150.0)
                if z is not None and not ff._on_mesh(sp, x, y, z):
                    sp.taken.pop()
                    z = None
                if z is not None:
                    got = (x, y, z)
                    break
            if got:
                break
        if not got:
            rep.setdefault('inside_left', []).append(o['ref'])
            continue
        x, y, z = got
        grid = gd.grid(world)
        ck = gd.key(grid[(int(x // 4096), int(y // 4096))])
        if ck != o['cell']:                     # (another cell: a ref of the mod's own goes again there)
            out.append({'op': 'remove', 'cell': o['cell'], 'ref': o['ref']})
            out.append({'op': 'add', 'cell': ck, 'base': o['base'], 'p': [round(x, 1), round(y, 1), round(z + 4, 1)] + list(p[3:6]), 's': 1.0})
        else:
            out.append({'op': 'move', 'cell': ck, 'ref': o['ref'], 'p': [round(x, 1), round(y, 1), round(z + 4, 1)] + list(p[3:6])})
        rep.setdefault('moved_out', []).append({'ref': o['ref'], 'from': [round(v) for v in p[:3]], 'to': [round(x), round(y), round(z)]})
    return out


def ops(gd, pr):
    """(ops, report) as the docstring says. Keys of new records are taken now (a 'record' op each)."""
    from activity import _Reserve
    court = court_places(gd, pr)
    rows = [r for r in placed(gd, pr) if r['cell'] not in court]     # (the court's places are court_ops's)
    res = _Reserve(pr)
    kids = Children(gd, pr, res.add)
    pirates = _mod_keys(pr, PIRATES)
    kinds = {}
    rep = {'before': len(rows), 'swapped': {}, 'removed': {}, 'kept_named': [], 'children_made': kids.made}
    swaps, gone = [], []
    for r in rows:
        k = kinds.setdefault(r['base'], kind_of(gd, r['base']))
        turn = zlib.crc32(r['ref'].encode()) & 0xFFFF
        if k == 'gang' and pirates:
            to = pirates[turn % len(pirates)]
        elif k == 'child':
            to = kids.next()
        else:
            gone.append(r)
            continue
        swaps.append({'op': 'swap', 'cell': r['cell'], 'ref': r['ref'], 'base': to})
        word = '%s -> %s' % (r['edid'], _edid(gd, pr, to) if to.startswith('+') and to in pr.records else
                             next((recordio.field(o['record'], 'EDID') for o in res.ops if o['key'] == to), to))
        rep['swapped'][word] = rep['swapped'].get(word, 0) + 1
    swaps += _out_of_buildings(gd, pr, [o for o in swaps if not o['cell'].startswith('+')], rep)
    keys = {r['ref'] for r in gone}
    named = set()
    for ck, cell in pr.cells.items():
        for rk, ch in (cell.get('refs') or {}).items():
            if rk not in keys and not ch.get('removed'):
                named |= _names(ch, keys)
    removes = []
    for r in gone:
        if r['ref'] in named:
            rep['kept_named'].append(r['ref'])
            continue
        removes.append({'op': 'remove', 'cell': r['cell'], 'ref': r['ref']})
        rep['removed'][r['edid']] = rep['removed'].get(r['edid'], 0) + 1
    return res.ops + swaps + removes, rep


# ---------- the Moana: the court's people ----------

COURT_PLACES = ('FOLabMoanaFloor',)            # (editor IDs of the places the court lives in, by start)
# kind: name on screen, how many on a guest floor and on the top floor, races and sexes in turn, what they wear by sex
# (sets in turn), what they carry, package, level
COURT = {
    'guard': {'name': 'Court Guard', 'count': {'guest': 1, 'top': 2}, 'races': ('Hispanic', 'Asian', 'AfricanAmerican', 'Caucasian'),
              'sexes': 'MMF', 'wear': {'M': [['FOLabKoaArmor']], 'F': [['FOLabKoaArmor']]},
              'arms': ['FOLabWeapNewa', 'FOLabWeapHoe'], 'package': 'DefaultSandboxEditorLocation256', 'level': 8},
    'retainer': {'name': 'Court Retainer', 'count': {'guest': 1, 'top': 3}, 'races': ('Asian', 'Hispanic', 'Caucasian', 'AfricanAmerican'),
                 'sexes': 'MF', 'wear': {'M': [['FOLabHawaiianShirtDenimBlue', 'FOLabBoater'], ['FOLabHawaiianShirtKhakiRed', 'FOLabBoater']],
                                         'F': [['FOLabHawaiianShirtCream', 'FOLabLauhala'], ['FOLabHawaiianShirtRed', 'FOLabLauhala']]},
                 'arms': [], 'package': 'DefaultSandboxEditorLocation512', 'level': 6},
    'servant': {'name': 'Servant', 'count': {'guest': 3, 'top': 3}, 'races': ('Asian', 'Hispanic', 'AfricanAmerican', 'Caucasian'),
                'sexes': 'FM', 'wear': {'M': [['FOLabHawaiianShirtKhakiCream'], ['FOLabHawaiianShirtKhakiBlue']],
                                        'F': [['FOLabHawaiianShirtBlue'], ['FOLabHawaiianShirtCream']]},
                'arms': [], 'package': 'DefaultSandboxEditorLocation512', 'level': 3},
    'guest': {'name': 'Guest', 'count': {'guest': 6, 'top': 4}, 'races': ('Caucasian', 'Asian', 'Hispanic', 'AfricanAmerican'),
              'sexes': 'MF', 'wear': {'M': [['FOLabHawaiianShirtDenimRed', 'GlassesShades'], ['FOLabHawaiianShirtKhakiCream', 'FOLabBoater'],
                                            ['FOLabHawaiianShirtDenimCream']],
                                      'F': [['FOLabHawaiianShirtRed', 'GlassesShades'], ['FOLabHawaiianShirtBlue', 'FOLabLauhala'],
                                            ['FOLabHawaiianShirtCream']]},
              'arms': [], 'package': 'DefaultSandboxEditorLocation512', 'level': 4},
}
COURT_ORDER = ('guard', 'retainer', 'servant', 'guest')
NOT_FACES = re.compile('khan|king|fiend|legion|powder|raider', re.I)     # (faces painted for a Mojave side: tattoos, paint)
SEAT_REACH = 512.0           # (beds, chairs and idle markers this near a spot count for it: the sandbox's own reach)
DOOR_CLEAR = 300.0           # (nobody but a guard this near a door)
APART = 200.0                # (people at least this far apart)


def court_places(gd, pr):
    """{place key: 'guest' | 'top'} of the Moana's floors the court lives in."""
    out = {}
    for k, r in pr.records.items():
        if r.get('type') != 'CELL' or not k.startswith('+'):
            continue
        if (recordio.field(r, 'EDID') or '').startswith(COURT_PLACES):
            name = (recordio.field(r, 'FULL') or '').lower()
            kind = 'top' if 'top floor' in name else 'guest' if 'guest floor' in name else None
            if kind:
                out[k] = kind
    return out


def _tag(gd, pr, base):
    if base.startswith('+'):
        return (pr.records.get(base) or {}).get('type', '')
    try:
        return gd.forms[gd.from_key(base)][1].tag
    except (KeyError, ValueError):
        return ''


def _spots(gd, pr, ck, gang):
    """(by the doors, the rest, distance to a door, seats near): the gang's spots in a place, guards' nearest its doors,
    the rest scored by beds, chairs and idle markers near and none by a door."""
    import math
    import indoors
    things = list(indoors.placed(gd, pr, ck))
    doors = [p for _rk, b, p, _s in things if _tag(gd, pr, b) == 'DOOR']
    seats = [p for _rk, b, p, _s in things if _tag(gd, pr, b) in ('FURN', 'IDLM')]

    def near_door(p):
        return min((math.dist(p[:3], d[:3]) for d in doors), default=1e9)

    def score(p):
        return sum(1 for q in seats if math.dist(p[:3], q[:3]) < SEAT_REACH)
    by_door = sorted(gang, key=lambda r: near_door(r['p']))
    rest = sorted((r for r in gang if near_door(r['p']) > DOOR_CLEAR), key=lambda r: (-score(r['p']), r['ref']))
    return by_door, rest, near_door, score


def court_person(gd, pr, face, edid, kind, n, faction):
    """One of the court's people: factionfolk's person (the face's look by template, its own everything else)."""
    import factionfolk as ff
    from castawayquest import _game_form
    g = COURT[kind]
    sex = 'F' if ff._num(recordio.load(gd, face), 'ACBS', 'Flags') & 1 else 'M'
    items = []
    for e in g['wear'][sex][n % len(g['wear'][sex])]:
        items.append((ff._mod_key(pr, e) or gd.key(_game_form(gd, e, 'ARMO')), 1))
    if g['arms']:
        w = ff._mod_key(pr, g['arms'][n % len(g['arms'])], 'WEAP')
        if not w:
            raise ValueError('the mod has no %s' % g['arms'][n % len(g['arms'])])
        items.append((w, 1))
    spec = {'level': g['level'], 'package': g['package'], 'aggression': 0, 'confidence': 3 if kind == 'guard' else 1,
            'faction': 'court'}
    return ff.person(gd, pr, face, edid, g['name'], spec, items, None, faction)


def court_ops(gd, pr):
    """(ops, report): the Moana's floors given to the court, as the docstring says; new records' keys reserved."""
    import math
    import factionfolk as ff
    import huangland as HL
    from activity import _Reserve
    places = court_places(gd, pr)
    fac = ff._mod_key(pr, ff.FACTIONS['court'][0], 'FACT')
    if not fac:
        raise ValueError('the mod has no %s (factionfolk first)' % ff.FACTIONS['court'][0])
    taken = {(recordio.field(r, 'EDID') or '') for r in pr.records.values()}
    pool, used = HL.face_pool(gd, pr)
    used = {u for u in used if u}
    res = _Reserve(pr)
    rows = [r for r in placed(gd, pr) if r['cell'] in places]
    out, rep = [], {'places': {}, 'records': {}, 'removed': 0}
    count = {k: 0 for k in COURT}
    for ck in sorted(places):
        floor = places[ck]
        gang = [dict(r, p=list(pr.cells[ck]['refs'][r['ref']]['p'])) for r in rows if r['cell'] == ck]
        by_door, rest, near_door, score = _spots(gd, pr, ck, gang)
        stood, got = [], {}
        for kind in COURT_ORDER:
            g = COURT[kind]
            got[kind] = 0
            for r in (by_door if kind == 'guard' else rest):
                if got[kind] >= g['count'][floor]:
                    break
                if any(math.dist(r['p'][:3], q[:3]) < APART for q in stood):
                    continue
                n = count[kind]
                sex = g['sexes'][n % len(g['sexes'])]
                face = None
                for j in range(len(g['races'])):
                    race = g['races'][(n + j) % len(g['races'])]
                    free = [f for f in pool.get((race, sex), []) if gd.key(f) not in used and not NOT_FACES.search(gd.edid(f) or '')]
                    if free:
                        face = free[(n * 7) % len(free)]
                        break
                if face is None:
                    rep.setdefault('short', []).append('%s %s: no face left' % (kind, sex))
                    break
                used.add(gd.key(face))
                edid = 'FOLabCourt%s%02d' % (kind.capitalize(), n + 1)
                while edid in taken:
                    n += 1
                    edid = 'FOLabCourt%s%02d' % (kind.capitalize(), n + 1)
                taken.add(edid)
                count[kind] = n + 1
                key = res.add(court_person(gd, pr, face, edid, kind, n, fac))
                rep['records'][edid] = key
                out.append({'op': 'add', 'cell': ck, 'base': key, 'p': r['p'][:6], 's': 1.0})
                stood.append(r['p'])
                got[kind] += 1
        for r in gang:
            out.append({'op': 'remove', 'cell': ck, 'ref': r['ref']})
            rep['removed'] += 1
        rep['places'][recordio.field(pr.records[ck], 'FULL')] = {
            'gang_was': len(gang), 'now': got, 'seats_near': [score(q) for q in stood],
            'from_door': [round(near_door(q)) for q in stood]}
    return res.ops + out, rep
