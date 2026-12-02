"""The Vespid's own sting (the user, 1 Dec 2026, after playing: "cazador poison is still a reference, we need to change that
for vespids. Vespid poison should be much weaker, last less time or something. its way too strong and long lasting").

vespid.creature copied the cazador whole, poison and all: EITM CazadorPoison, whose four effects are (game numbers)

    Poison              5 a second for 30 s     on the player (or anyone, in hardcore): 150 in all
    ReduceActionPoints  25 for 30 s
    CazadorPoisonEffect 30 s                    its script: "dizzy" message, a stinger sound every 5-25 s
    Poison              18 a second for 8 s     on everyone else: 144 in all

and every hit lays it on again. The stings (`STINGS`) are SPELs of the mod's own laid out as that one, its conditions
kept, with weaker, shorter numbers and no dizzy script; the workers' and the queens' differ. Each of the mod's creatures
carrying the cazador's poison takes the sting of its kind (`WHO`: queens by editor ID, everyone else the worker's).
The game's Antivenom cures poisons by name (AntivenomEffectSCRIPT: Dispel CazadorPoison, ...), so that script is compiled
again from its own source with the stings added after the cazador's: Antivenom, the island-herbs recipe, the kits and the
doctor's stock cure the sting as they cured the cazador's.

    plan(gd, pr)       {'rows', 'skipped'}
    ops(gd, pr, P)     (ops, report): one Undo
"""
import json

import recordio

LABEL = "The Vespid's own sting"
CAZ_POISON = 'CazadorPoison'
ANTIVENOM_SCRIPT = 'AntivenomEffectSCRIPT'

# kind: (editor ID, shown name, (player a second, seconds), (action points, seconds), (others a second, seconds))
STINGS = {
    'worker': ('FOLabVespidSting', 'Vespid Sting', (2, 6), (10, 6), (4, 5)),
    'queen': ('FOLabVespidQueenSting', 'Vespid Queen Sting', (3, 10), (15, 10), (6, 6)),
}
WHO = {'FOLabVespidQueen': 'queen', 'FOLabVespidBroodQueen': 'queen'}     # (anyone else carrying the cazador's: the worker's)
POISON, REDUCE_AP, DIZZY = 'Poison', 'ReduceActionPoints', 'CazadorPoisonEffect'


def _game(gd, tag, edid):
    got = [f for f, (_i, r) in gd.forms.items() if r.tag == tag and gd.edid(f) == edid]
    if not got:
        raise ValueError('the game has no %s %s' % (tag, edid))
    return min(got, key=lambda f: f >> 24)


def _mod_edids(pr):
    return {recordio.field(r, 'EDID'): k for k, r in pr.records.items() if r.get('subs')}


def plan(gd, pr):
    caz = gd.key(_game(gd, 'SPEL', CAZ_POISON))
    rows, skipped = [], []
    have = _mod_edids(pr)
    for kind, (edid, *_x) in STINGS.items():
        if edid in have:
            skipped.append(('all', 'the mod has %s already' % edid))
    for k, r in sorted(pr.records.items()):
        if r.get('type') == 'CREA' and any(s['tag'] == 'EITM' and s.get('value') == caz for s in r.get('subs') or []):
            e = recordio.field(r, 'EDID')
            rows.append({'what': 'creature', 'key': k, 'edid': e, 'sting': WHO.get(e, 'worker')})
    if not rows:
        skipped.append(('all', "nobody of the mod's carries the cazador's poison"))
    ak = gd.key(_game(gd, 'SCPT', ANTIVENOM_SCRIPT))
    rows.append({'what': 'antivenom', 'key': ak, 'changed before': ak in pr.records})
    return {'rows': rows, 'skipped': skipped}


def _numbers(subs, kind):
    """CazadorPoison's subrecords made into the kind's sting (in place)."""
    _e, _n, player, ap, others = STINGS[kind]
    out, drop, poisons = [], False, 0
    for s in subs:
        if s['tag'] == 'EFID':
            name = s['_name']
            drop = name == DIZZY
            if drop:
                continue
            want = {POISON: (player, others)[poisons] if name == POISON else None, REDUCE_AP: ap}.get(name)
            if name == POISON:
                poisons += 1
            if want is None:
                raise ValueError('the cazador poison has an effect not known here: %s' % name)
            s['_want'] = want
        elif drop:              # (the dizzy effect's EFIT and any conditions on it)
            continue
        out.append(s)
    last = None
    for s in out:
        if s['tag'] == 'EFID':
            last = s.pop('_want')
            s.pop('_name')
        elif s['tag'] == 'EFIT':
            for f in s['fields']:
                if f.get('name') == 'Magnitude':
                    f['value'] = last[0]
                elif f.get('name') == 'Duration':
                    f['value'] = last[1]
    return out


def sting(gd, kind):
    """The kind's SPEL: CazadorPoison's layout, the sting's numbers, no dizzy script."""
    rec = json.loads(json.dumps(recordio.load(gd, _game(gd, 'SPEL', CAZ_POISON))))
    rec['src'] = ''
    edid, shown = STINGS[kind][:2]
    for s in rec['subs']:
        if s['tag'] == 'EDID':
            s['value'] = edid
        elif s['tag'] == 'FULL':
            s['value'] = shown
        elif s['tag'] == 'EFID':
            s['_name'] = gd.edid(gd.from_key(s['value']))
    rec['subs'] = _numbers(rec['subs'], kind)
    return rec


def antivenom_source(gd, edids):
    """AntivenomEffectSCRIPT's own source with a Dispel of each sting after the cazador's."""
    i, r = gd.source(_game(gd, 'SCPT', ANTIVENOM_SCRIPT))
    import scriptc
    src = gd.plugins[i].fields(r).get('SCTX', b'').decode(scriptc.ENC)
    lines = src.split('\r\n') if '\r\n' in src else src.split('\n')
    at = next(n for n, l in enumerate(lines) if l.strip().lower() == ('dispel %s' % CAZ_POISON).lower())
    pad = lines[at][:len(lines[at]) - len(lines[at].lstrip())]
    lines[at + 1:at + 1] = ['%sDispel %s' % (pad, e) for e in edids]
    return '\r\n'.join(lines)


def ops(gd, pr, P=None):
    import api_scripts
    from activity import _new_key
    P = P or plan(gd, pr)
    if any(w == 'all' for w, _x in P['skipped']):
        raise ValueError(P['skipped'][0][1])
    out, extra, rep = [], {}, {'made': [], 'creatures': {}, 'numbers': {}}
    keys = {}
    for kind, (edid, shown, player, ap, others) in STINGS.items():
        k = keys[kind] = _new_key(pr)
        rec = sting(gd, kind)
        extra[k] = rec
        out.append({'op': 'record', 'key': k, 'record': rec})
        rep['made'].append(edid)
        rep['numbers'][edid] = {'you': '%d a second for %d s (%d)' % (player[0], player[1], player[0] * player[1]),
                                'action points': '-%d for %d s' % ap,
                                'others': '%d a second for %d s (%d)' % (others[0], others[1], others[0] * others[1])}
    for row in [r for r in P['rows'] if r['what'] == 'creature']:
        rec = json.loads(json.dumps(pr.records[row['key']]))
        caz = gd.key(_game(gd, 'SPEL', CAZ_POISON))
        for s in rec['subs']:
            if s['tag'] == 'EITM' and s.get('value') == caz:
                s['value'] = keys[row['sting']]
        out.append({'op': 'record', 'key': row['key'], 'record': rec})
        rep['creatures'][row['edid']] = STINGS[row['sting']][0]
    a = [r for r in P['rows'] if r['what'] == 'antivenom'][0]
    if a['changed before']:
        raise ValueError('the mod changed %s already: add the stings to it by hand' % ANTIVENOM_SCRIPT)
    sc = api_scripts.scripts()
    src = antivenom_source(gd, [STINGS[k][0] for k in STINGS])
    c = sc.compile(src, a['key'], 'effect', extra)
    if not hasattr(c, 'subrecords'):
        raise ValueError('%s again: %s' % (ANTIVENOM_SCRIPT, c))
    old = sc.record(a['key'])
    out.append({'op': 'record', 'key': a['key'], 'record': sc._record_of(c, ANTIVENOM_SCRIPT, old.get('flags', 0), old.get('src', ''))})
    rep['antivenom'] = src
    return out, rep
