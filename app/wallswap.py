"""The Mojave's walls in Waikiki swapped for the island's own (wallset), one Undo.

Each island piece is made in the frame of the game piece it stands in for, so a swap is the same ref with another base
('swap'): links, enable parents and where it stands are the game wall's. Which kind by where it stands (`area`, as the
concept map, docs/waikiki-territories.png, has it): Huáng land (huangland.Land) brick and earth; old Waikiki (within
OLD_R of the historic hotels' sets, landmarks.json) coral block; by a plantation town (within PLANT_R of a restyleset
plantation piece) plantation stone; anywhere else lava-rock. McCarran's long wall becomes the great wall (mortared basalt)
wherever it is.

Courtyard walls stand end to end in runs and meet at corners. Every end of one is a joint: ends of other walls within
JOIN of it (and within RISE up or down) are the same joint. A joint gets exactly one pillar (two in one place would
flicker): the wall standing highest there carries it, so on a slope the step down is the pillar's face. An end that meets
nothing, or the middle of another wall, carries its own. So a run reads as lengths between pillars, whichever way it was
laid.

`where` lists, `plan` decides, `ops` puts each piece's files and STAT (modelsets.put) first. Report: per kind and piece
how many; `cells` the cells whose walls' collision changed (the pillars stand a little past the game wall's ends): make
their navmeshes again."""
import collections
import json
import math
import os

import islandswap
import modelsets
import townbuild

COURT = {'UrbanCourtyardwallStr01': 'run', 'UrbanCourtyardwallStr02': 'breach'}
GREAT = {'NVMcCarranWallReg01': 'great_wall', 'NVMcCarranWallReg02': 'great_wall_long', 'NVMcCarranWall03': 'great_tower',
         'NVMcCarranWall02': 'great_tower_worn', 'NVMcCarranWall04': 'great_tower_broken', 'NVMcCarranMainGate': 'great_gate'}
HALF = 128.0                # (a courtyard wall's half length)
JOIN = 28.0                 # (ends this close are one joint)
RISE = 260.0                # (and no further apart up or down)
PLANT_R = 2500.0
OLD_R = 9000.0
OLD_SETS = ('royal_hawaiian', 'moana', 'kilauea', 'battery_randolph', 'natatorium')


class Areas:
    """Which kind of wall belongs where: area(x, y) -> 'huang', 'plant', 'coral' or 'lava'."""

    def __init__(self, gd, pr):
        import huangland
        import recordio
        modelsets._all_sets()
        try:
            self.land = huangland.Land(gd, pr)
        except ValueError:
            self.land = None
        plant_eds = {modelsets.PIECES[k]['edid'] for k in modelsets.PIECES if k.startswith('plantation')}
        self.plants = []
        for c in pr.cells.values():
            for r in (c.get('refs') or {}).values():
                if r.get('removed') or not r.get('p') or not str(r.get('base', '')).startswith('+'):
                    continue
                if (recordio.field(pr.records.get(r['base']) or {}, 'EDID') or '') in plant_eds:
                    self.plants.append(tuple(r['p'][:2]))
        self.old = []
        import project
        path = os.path.join(project.PROJECTS_DIR, pr.name + ' maps', 'landmarks.json')
        if os.path.isfile(path):
            for world in json.load(open(path, encoding='utf-8')).values():
                for v in world.get('stood', []):
                    if v.get('set') in OLD_SETS:
                        self.old.append((v['x'], v['y']))

    def area(self, x, y):
        if self.land is not None and self.land.inside(x, y):
            return 'huang'
        if any(math.hypot(x - q[0], y - q[1]) < OLD_R for q in self.old):
            return 'coral'                  # (old Waikiki first: restyle's plantation buildings stand there too)
        if any(math.hypot(x - q[0], y - q[1]) < PLANT_R for q in self.plants):
            return 'plant'
        return 'lava'


def where(gd, pr):
    """[(cell key, ref key, p, game editor ID)] of every Mojave wall this swaps that the mod's world stands outside."""
    want = dict(COURT, **GREAT)
    return [(ck, rk, p, e) for ck, rk, p, e, _x in islandswap.where(gd, pr, want=want)]


def swapped(gd, pr):
    """{(cell key, ref key): (p, piece)} of the walls already swapped (a run before this one: say lava-rock first, coral
    later), so a joint between the two is still given one pillar."""
    import recordio
    import wallset  # noqa: F401
    by_edid = {modelsets.PIECES[k]['edid']: k for k in modelsets.PIECES if k.startswith(('wall_', 'great_'))}
    ours = {}
    for k, r in pr.records.items():
        if k.startswith('+') and r.get('type') == 'STAT':
            e = recordio.field(r, 'EDID') or ''
            if e in by_edid:
                ours[k] = by_edid[e]
    out = {}
    if not ours:
        return out
    for ck, c in pr.cells.items():
        for rk, r in (c.get('refs') or {}).items():
            if not r.get('removed') and r.get('base') in ours and r.get('p'):
                out[(ck, rk)] = (r['p'], ours[r['base']])
    return out


def _ends(p):
    """The world points of a courtyard wall's two ends (-x, +x), from where it stands."""
    out = []
    for lx in (-HALF, HALF):
        u, v = townbuild.turn(lx, 0.0, p[5])
        out.append((p[0] + u, p[1] + v, p[2]))
    return out


def _seg_dist(q, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy or 1.0
    t = max(0.0, min(1.0, ((q[0] - ax) * dx + (q[1] - ay) * dy) / L))
    return math.hypot(q[0] - ax - t * dx, q[1] - ay - t * dy)


def plan(gd, pr, found=None, areas=None, done=None):
    """[(cell, ref, p, game editor ID, piece)] and a report. Walls already swapped (`done`, swapped()) count in the joints and
    keep their kind; they come back only if their pillars should change."""
    found = where(gd, pr) if found is None else found
    areas = areas or Areas(gd, pr)
    done = swapped(gd, pr) if done is None else done
    was = {}
    for (ck, rk), (p, piece) in done.items():
        if piece.startswith('wall_'):
            found = found + [(ck, rk, p, 'UrbanCourtyardwallStr02' if '_breach' in piece else 'UrbanCourtyardwallStr01')]
            was[rk] = piece
    court = [f for f in found if f[3] in COURT]
    ends = []                                           # (wall number, which end 0/1, x, y, z)
    for i, (_ck, _rk, p, _e) in enumerate(court):
        for j, q in enumerate(_ends(p)):
            ends.append((i, j, q[0], q[1], q[2]))
    by_sq = collections.defaultdict(list)
    for k, e in enumerate(ends):
        by_sq[(int(e[2] // 256), int(e[3] // 256))].append(k)
    owner = {}                                          # (wall, end) -> carries the pillar there
    seen = set()
    rep = collections.Counter()
    for k, e in enumerate(ends):
        if k in seen:
            continue
        group, todo = [], [k]
        seen.add(k)
        while todo:                                     # (ends within JOIN of each other, chained)
            a = todo.pop()
            group.append(a)
            ea = ends[a]
            sx, sy = int(ea[2] // 256), int(ea[3] // 256)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for b in by_sq.get((sx + dx, sy + dy), ()):
                        eb = ends[b]
                        if b not in seen and math.hypot(eb[2] - ea[2], eb[3] - ea[3]) < JOIN and abs(eb[4] - ea[4]) < RISE:
                            seen.add(b)
                            todo.append(b)
        walls = {ends[a][0] for a in group}
        if len(walls) == 1 and len(group) == 1:
            rep['free ends'] += 1
        else:
            rep['joints'] += 1
        def stands(a):                                  # (a pillar already there, from a run before, keeps it)
            piece = was.get(court[ends[a][0]][1], '')
            tail = piece.rsplit('_', 1)[-1]
            return tail in ('ab', 'ab'[ends[a][1]])
        best = max(group, key=lambda a: (round(ends[a][4], 1), stands(a), -ends[a][0], -ends[a][1]))
        owner[(ends[best][0], ends[best][1])] = True
    out = []
    for i, (ck, rk, p, e) in enumerate(court):
        kind = was[rk].split('_')[1] if rk in was else areas.area(p[0], p[1])
        sides = ('a' if owner.get((i, 0)) else '') + ('b' if owner.get((i, 1)) else '')
        piece = 'wall_%s_%s%s' % (kind, COURT[e], '_' + sides if sides else '')
        if was.get(rk) == piece:
            rep['kept'] += 1
            continue
        out.append((ck, rk, p, e, piece))
        rep['kind ' + kind] += 1
    for ck, rk, p, e in found:
        if e in GREAT:
            out.append((ck, rk, p, e, GREAT[e]))
            rep['great wall'] += 1
    return out, dict(rep)


def ops(gd, pr, kinds=None, found=None, areas=None):
    """(ops, report). kinds: only walls of these kinds ('lava', 'coral', 'huang', 'plant', 'great'), the plan made over
    all of them (so a joint's pillar is where it would be with every kind swapped)."""
    modelsets._all_sets()
    import wallset  # noqa: F401  (its pieces)
    planned, prep = plan(gd, pr, found, areas)
    keep = lambda piece: kinds is None or (piece.startswith('great') and 'great' in kinds) or \
        any(piece.startswith('wall_%s_' % k) for k in kinds)
    planned = [x for x in planned if keep(x[4])]
    out, rep = [], {'plan': prep, 'swapped': collections.Counter(), 'pieces': {}, 'cells': []}
    base_of = {}
    for _ck, _rk, _p, _e, piece in planned:
        if piece in base_of:
            continue
        put_ops, info = modelsets.put(pr, piece)
        out += put_ops
        base_of[piece] = info['key'] or '$model_' + piece
        rep['pieces'][piece] = {k: info[k] for k in ('edid', 'mesh', 'triangles')}
    cells = set()
    for ck, rk, _p, _e, piece in planned:
        out.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': base_of[piece]})
        rep['swapped'][piece] += 1
        if '_a' in piece or '_b' in piece or piece.endswith('ab') or 'breach' in piece:
            cells.add(ck)
    rep['cells'] = sorted(cells)
    rep['swapped'] = dict(rep['swapped'])
    return out, rep
