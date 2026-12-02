"""Red rock and red rubble a mod stands, swapped for FOLab's black basalt and closed rubble heaps (the user, 23 Nov 2026:
"red canyon rocks generally have no place here"), and seated so none hangs.

`SWAPS` {game editor ID: piece, or pieces taken in turn by the ref}: islandset's rocks for the canyon rocks it was made
for (06/12/13, base game and Honest Hearts), islandset's low rock for the base game's pebble-block and seabed copies of
rock 12, basaltset's crags for Lonesome Road's crag and Honest Hearts' rock 16, rubbleset's low heaps for the red rubble
pile. Each piece is made in the frame of the game piece it stands in for (islandset.LIFT where it isn't), so a swap is the
same ref with another base; then it is seated (`seat_rock`: let down until no point of its skirt's foot is over the
ground; a rock whose foot is more than osmdress.SEAT_ON over the land stands on something and is left), a heap by
rubbleswap.seat_one (taken out where its skirt still hangs, rubbleswap.gone).

`ops(gd, pr, world)`: (ops, report) for one Undo (FOLab's rocks already standing whose skirt doesn't reach the ground
are let down too, 'reseated'); report 'swapped' per game editor ID, 'seated', 'lowered', 'hanging'
(after seating: should be 0), 'cells' whose navmeshes were made round the old collision (the crags'). `instead(gd, pr,
ops)`: a builder's ops with these pieces wherever they add the red ones (as guardtower.instead): the dress job, the
Crest Trail's cairns and the doors into the mountain go through it, so no rebuild brings red rock back.
`red_ground(gd, pr, world)`: where the land still wears the Mojave's red canyon ground (read only)."""
import math

import modelsets
import navgen

SWAPS = {'NVNRockCanyon06': 'lava_rock_a', 'NVNRockCanyon13': 'lava_rock_b', 'NVNRockCanyon12': 'lava_rock_c',
         'NVDLC02RockCanyon06': 'lava_rock_a', 'NVDLC02RockCanyon13': 'lava_rock_b', 'NVDLC02RockCanyon12': 'lava_rock_c',
         'NVNRockCanyon12Blk': 'lava_rock_c', 'UnderwaterRockCanyon12NV': 'lava_rock_c',
         'NVDLC04RockCanyon01': 'lava_crag', 'NVDLC02RockCanyon16': 'lava_crag_tall',
         'SuburbanRubblePileCanyon01': ('heap_low_a', 'heap_low_b', 'heap_low_c')}
BIG = ('lava_crag', 'lava_crag_tall')       # (collision a navmesh is cut round: their cells to make again)
HANG = 0.5                                  # (a skirt's foot this far under the ground at its highest ground)
ROCKS = ('lava_rock_a', 'lava_rock_b', 'lava_rock_c', 'lava_crag', 'lava_crag_tall', 'lava_boulder', 'lava_cliff', 'lava_cliff_low')


def _yaw_free(p):
    return navgen._turn(p[3], p[4], p[5])


def _local_to_world(p, R, s, q):
    return (p[0] + s * (R[0][0] * q[0] + R[0][1] * q[1] + R[0][2] * q[2]),
            p[1] + s * (R[1][0] * q[0] + R[1][1] * q[1] + R[1][2] * q[2]),
            s * (R[2][0] * q[0] + R[2][1] * q[1] + R[2][2] * q[2]))


def lies(g, p, s, piece):
    """(hang, over, bury) of a rock at p: how far its skirt's foot is over the ground at the worst (> 0: a gap shows),
    how far its visible foot is over the ground at the lowest (over SEAT_ON everywhere: it stands on something), how
    much of its height is under the ground at the deepest point of its foot."""
    import basaltset
    rim, tips, height = basaltset.foot(piece)
    R = _yaw_free(p)
    hang, over, bury = -1e9, 1e9, 0.0
    for q in tips:
        wx, wy, oz = _local_to_world(p, R, s, q)
        gz = g.at(wx, wy)
        if gz is not None:
            hang = max(hang, p[2] + oz - gz)
    for q in rim:
        wx, wy, oz = _local_to_world(p, R, s, q)
        gz = g.at(wx, wy)
        if gz is not None:
            over = min(over, p[2] + oz - gz)
            bury = max(bury, gz - (p[2] + oz))
    return hang, over, bury / max(1.0, height * s)


def seat_rock(g, p, s, piece):
    """p with z let down until no point of the skirt's foot is over the ground (HANG under it), or p as it was when it
    already is, or None when it stands on something (its whole foot over SEAT_ON above the land) or has no ground."""
    import osmdress
    hang, over, _bury = lies(g, p, s, piece)
    if hang == -1e9:
        return None
    if over > osmdress.SEAT_ON:
        return None
    if hang <= -HANG:
        return list(p)
    return [p[0], p[1], round(p[2] - hang - HANG, 1)] + list(p[3:])


def _game_keys(gd):
    """{form key: game editor ID} of every base SWAPS names."""
    want = {e.lower(): e for e in SWAPS}
    out = {}
    for fid, (_i, rec) in gd.forms.items():
        if rec.tag != 'STAT':
            continue
        e = gd.edid(fid)
        if e.lower() in want:
            out[gd.key(fid)] = want[e.lower()]
    return out


def _turn_of(rk, n):
    return sum(rk.encode()) % n


def _piece(edid, rk):
    p = SWAPS[edid]
    return p if isinstance(p, str) else p[_turn_of(rk, len(p))]


def _put(pr, piece, key_of, out):
    if piece not in key_of:
        put_ops, info = modelsets.put(pr, piece)
        out += put_ops
        key_of[piece] = info['key'] or '$model_' + piece
    return key_of[piece]


def instead(gd, pr, ops):
    """A builder's ops with FOLab's basalt and heaps wherever they add a red rock or the red rubble pile (raised by
    islandset.LIFT where the game piece stands differently): the pieces' files and records first. Others as they were."""
    import islandset
    if not any(o.get('op') == 'add' for o in ops):
        return ops
    keys = _game_keys(gd)
    if not any(o.get('op') == 'add' and o.get('base') in keys for o in ops):
        return ops
    modelsets._all_sets()
    out, key_of, rest = [], {}, []
    for n, o in enumerate(ops):
        e = keys.get(o.get('base')) if o.get('op') == 'add' else None
        if e:
            piece = _piece(e, '%s%d' % (o.get('cell', ''), n))
            o = dict(o, base=_put(pr, piece, key_of, out))
            lift = islandset.LIFT.get(e)
            if lift and o.get('p'):
                o['p'] = [o['p'][0], o['p'][1], round(o['p'][2] + lift * float(o.get('s') or 1.0), 1)] + list(o['p'][3:])
        rest.append(o)
    return out + rest


def where(gd, pr):
    """[(cell, ref, p, s, game editor ID)] of every red rock and red rubble pile the mod's world stands outside: the
    plugin's own refs as the mod leaves them, and the mod's added ones (islandswap.where's way)."""
    import islandswap
    found = islandswap.where(gd, pr, want={e: e for e in SWAPS})     # (outside only: places of the mod's own are left)
    out = []
    for ck, rk, p, e, _same in found:
        ch = ((pr.cells.get(ck) or {}).get('refs') or {}).get(rk) or {}
        s = ch.get('s')
        if s is None:
            s = _game_scale(gd, rk)
        out.append((ck, rk, p, float(s or 1.0), e))
    return out


def _game_scale(gd, rk):
    try:
        f = gd.fields(gd.from_key(rk))
    except (KeyError, ValueError, IndexError):
        return 1.0
    import struct
    x = f.get('XSCL')
    return struct.unpack('<f', x)[0] if x else 1.0


def ops(gd, pr, world, progress=None):
    """(ops, report): every red rock and red rubble pile of the world swapped and seated, for one Undo."""
    import islandset
    import roadgen
    import rubbleswap
    modelsets._all_sets()
    g = roadgen.Ground(gd, pr, world)
    found = where(gd, pr)
    out, key_of = [], {}
    rep = {'swapped': {}, 'seated': 0, 'lowered': 0, 'most_lowered': 0.0, 'stands_on_something': 0, 'no_ground': 0,
           'hanging': 0, 'taken_out': 0, 'cells': set(), 'by_piece': {}}
    moves = []
    for n, (ck, rk, p, s, e) in enumerate(found):
        piece = _piece(e, rk)
        base = _put(pr, piece, key_of, out)
        moves.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': base})
        rep['swapped'][e] = rep['swapped'].get(e, 0) + 1
        rep['by_piece'][piece] = rep['by_piece'].get(piece, 0) + 1
        lift = islandset.LIFT.get(e)
        p = list(p)
        if lift:
            p[2] = round(p[2] + lift * s, 1)
        if piece in BIG:
            rep['cells'].add(ck)
        if piece.startswith('heap'):
            new = rubbleswap.seat_one(g, p, s, piece)
            if new is None:
                rep['no_ground'] += 1
                continue
            if rubbleswap.gone(g, new, s, piece):
                moves.append({'op': 'remove', 'cell': ck, 'ref': rk})
                rep['taken_out'] += 1
                continue
            moves.append({'op': 'move', 'cell': ck, 'ref': rk, 'p': new})
            rep['seated'] += 1
            continue
        new = seat_rock(g, p, s, piece)
        if new is None:
            hang, over, _b = lies(g, p, s, piece)
            rep['no_ground' if hang == -1e9 else 'stands_on_something'] += 1
            if lift:
                moves.append({'op': 'move', 'cell': ck, 'ref': rk, 'p': p})
            continue
        if new[2] != p[2] or lift:
            moves.append({'op': 'move', 'cell': ck, 'ref': rk, 'p': new})
        if new[2] < p[2]:
            rep['lowered'] += 1
            rep['most_lowered'] = max(rep['most_lowered'], round(p[2] - new[2], 1))
        rep['seated'] += 1
        if lies(g, new, s, piece)[0] > 0:
            rep['hanging'] += 1
        if progress and n % 50 == 0:
            progress('%d of %d' % (n, len(found)))
    # (FOLab's rocks already standing, islandswap's among them: any whose skirt doesn't reach the ground let down too)
    done = {rk for _ck, rk, *_r in found}
    rocks = {k: p for p in ROCKS for k in [modelsets.record_of(pr, p)] if k}
    import osmdress
    cells = {gd.key(c) for c in gd.grid(world).values()}
    for ck, c in pr.cells.items():
        if ck not in cells:
            continue
        for rk, r in (c.get('refs') or {}).items():
            piece = rocks.get(r.get('base'))
            if not piece or rk in done or r.get('removed') or not r.get('p') or r['p'][2] < -20000:
                continue
            s = float(r.get('s') or 1.0)
            hang, over, _b = lies(g, r['p'], s, piece)
            if hang > 0 and over <= osmdress.SEAT_ON:
                new = seat_rock(g, r['p'], s, piece)
                if new:
                    moves.append({'op': 'move', 'cell': ck, 'ref': rk, 'p': new})
                    rep['reseated'] = rep.get('reseated', 0) + 1
    rep['most_lowered'] = round(rep['most_lowered'], 1)
    rep['cells'] = sorted(rep['cells'])
    return out + moves, rep


def check(gd, pr, world):
    """After: every FOLab basalt and island rock the world stands, how it lies: {'rocks', 'hanging' [(ref, by)]}."""
    import roadgen
    modelsets._all_sets()
    g = roadgen.Ground(gd, pr, world)
    rocks = {k: p for p in ROCKS for k in [modelsets.record_of(pr, p)] if k}
    import osmdress
    cells = {gd.key(c) for c in gd.grid(world).values()}
    out = {'rocks': 0, 'hanging': [], 'stand_on_something': 0}
    for ck, c in pr.cells.items():
        if ck not in cells:
            continue
        for rk, r in (c.get('refs') or {}).items():
            piece = rocks.get(r.get('base'))
            if not piece or r.get('removed') or not r.get('p') or r['p'][2] < -20000:
                continue
            out['rocks'] += 1
            hang, over, _b = lies(g, r['p'], float(r.get('s') or 1.0), piece)
            if over > osmdress.SEAT_ON:
                out['stand_on_something'] += 1
            elif hang > 0:
                out['hanging'].append((rk, round(hang, 1)))
    return out


SHOWS = 0.3             # (a layer counts where it is this strong at some point; a base where the layers over it leave this)


def red_ground(gd, pr, world):
    """Where the land wears the Mojave's red canyon ground (an LTEX whose editor ID says canyon), the mod's own land
    over the plugin's: {'cells': n, 'by_texture': {LTEX editor ID: cells}, 'areas': [{'near', 'cells', 'x', 'y'}]}
    (areas: cells that touch, each by the map marker nearest its middle). Read only."""
    import land as landmod
    import worldrec
    reds = {}
    for fid, (_i, rec) in gd.forms.items():
        if rec.tag == 'LTEX':
            e = gd.edid(fid)
            if 'canyon' in e.lower():
                reds[gd.key(fid)] = e
    by_tex, hit = {}, set()
    cache = {}
    for (x, y), cid in gd.grid(world).items():
        ck = gd.key(cid)
        form = (pr.land or {}).get(ck)
        if form is None:
            entry = gd.land.get(cid)
            if entry is None:
                continue
            form = landmod.decode(gd, entry, cache)
        shows = set()
        for q in form.get('q') or []:
            cover = [0.0] * (landmod.QSIDE * landmod.QSIDE)
            for lay in q.get('layers') or []:
                a = lay.get('a') or []
                if lay.get('key') in reds and a and max(a) > SHOWS:
                    shows.add(reds[lay['key']])
                for k, v in enumerate(a[:len(cover)]):
                    cover[k] += v
            if q.get('bkey') in reds and min(cover) < 1 - SHOWS:
                shows.add(reds[q['bkey']])
        if shows:
            hit.add((x, y))
            for e in shows:
                by_tex[e] = by_tex.get(e, 0) + 1
    marks = [(m['name'], m['p'][0], m['p'][1]) for m in worldrec.markers_list(gd, pr, world) if m.get('p')]
    areas, seen = [], set()
    for c in sorted(hit):
        if c in seen:
            continue
        group, todo = [], [c]
        seen.add(c)
        while todo:
            a = todo.pop()
            group.append(a)
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                b = (a[0] + d[0], a[1] + d[1])
                if b in hit and b not in seen:
                    seen.add(b)
                    todo.append(b)
        mx = (sum(g[0] for g in group) / len(group) + 0.5) * 4096
        my = (sum(g[1] for g in group) / len(group) + 0.5) * 4096
        near = min(marks, key=lambda m: math.hypot(m[1] - mx, m[2] - my))[0] if marks else ''
        areas.append({'near': near, 'cells': len(group), 'x': round(mx), 'y': round(my)})
    areas.sort(key=lambda a: -a['cells'])
    return {'cells': len(hit), 'by_texture': by_tex, 'areas': areas}
