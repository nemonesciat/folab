"""The game's see-through models near Waikiki's start swapped for closed copies (the user, 26 Nov 2026, on the open models
by the start: "Replace with closed ones"; the list is docs/waikiki-game-open-models.md).

A game model with open edges shows nothing from behind its sheets: the game culls back faces, so a car hulk's missing
floor, a tree's bark ends or a house's wall seen from inside are holes onto the sky. `close` copies the model and draws
each open part from its back as well: every piece of a shape's triangles connected through shared edges (welded by
position across all shapes, as nifmake.open_edges does) that has an edge met only one way gets a copy of its triangles
turned round, on copies of their corners with the normal, tangent and bitangent turned round (so the inside is lit as a
surface facing you, its normal map read the right way). Pieces already closed are left. Strips the copy touches become
triangle lists (NiTriStrips -> NiTriShape, same fields); a stencil property set to draw both sides draws the front only
now (the back is drawn by the copy: both sides drawn twice flickered in tests of this kind). Nothing else in the file
changes: collision, controllers, extra data, textures and the frame keep the game's bytes, so `nifmake.open_edges` is 0
and the thing stands, collides and animates as the game's.

`ops` puts each copy under meshes\\folab\\closed\\<the game's path> (its `_lod.nif` beside it when the game has one, closed
the same way), a record of the mod's own per game base (a copy of the game's record of whatever type: STAT, TREE, DOOR,
FURN, ACTI...; EDID FOLabClosed<editor ID>, MODL changed, MODT dropped, so a door keeps its sounds, script and flags), and
a 'swap' of base for every placed one within `radius` of `START` (refs of the mod's plugin and the mod's added ones, as
islandswap). Nothing moves. One Undo."""
import math
import os
import re
import struct

import nif

LABEL = "Closed models near the start"
START = (96780.0, -36200.0)             # (WaikikiNewGameStart, 26 Nov 2026)
RADIUS = 30000.0
DIR = 'folab\\closed\\'                 # (under meshes\\)
DOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'waikiki-game-open-models.md')
TOL = 0.05                              # (nifmake.open_edges' weld)


class CloseError(ValueError):
    pass


# ---------- the model ----------

def _geometry_spots(N):
    """[(geometry block, data block, R, t, s)] of every shape the game draws, as nif.mesh_from_nif walks them."""
    I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    out, seen = [], set()

    def visit(i, R, t, s):
        if i in seen:
            return
        seen.add(i)
        b = N.block(i)
        if not b or b['flags'] & nif.APP_CULLED:
            return
        lR, lt, ls = b['R'], b['t'], b['s']
        if i == 0:
            lR, lt, ls = I3, [0.0, 0.0, 0.0], 1.0
        nR = nif._mul(R, lR)
        nt = [t[k] + s * v for k, v in enumerate(nif._apply(R, lt))]
        ns = s * ls
        if 'children' in b:
            for c in b['children']:
                visit(c, nR, nt, ns)
            return
        if b.get('skin', -1) >= 0:
            return
        d = N.block(b['data'])
        if d and d['verts'] and d['tris']:
            out.append((i, b['data'], nR, nt, ns))
    if N.blocks:
        visit(0, I3, [0.0, 0.0, 0.0], 1.0)
    return out


class _Weld:
    def __init__(self, tol=TOL):
        self.tol, self.cells, self.ids = tol, {}, 0

    def key(self, p):
        tol = self.tol
        c = (math.floor(p[0] / tol), math.floor(p[1] / tol), math.floor(p[2] / tol))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q, k in self.cells.get((c[0] + dx, c[1] + dy, c[2] + dz), ()):
                        if abs(q[0] - p[0]) <= tol and abs(q[1] - p[1]) <= tol and abs(q[2] - p[2]) <= tol:
                            return k
        self.ids += 1
        self.cells.setdefault(c, []).append((p, self.ids))
        return self.ids


def open_parts(N, spots):
    """{data block: set of its triangle numbers to draw from the back too}: every triangle of a connected piece (through
    shared edges, welded across shapes) with an edge not met the other way."""
    weld = _Weld()
    tris = []                                   # (data block, triangle number, (a, b, c) welded)
    for _g, di, R, t, s in spots:
        d = N.block(di)
        v, T = d['verts'], d['tris']
        flip = nif._det(R) < 0
        keys = []
        for k in range(0, len(v), 3):
            w = nif._apply(R, v[k:k + 3])
            keys.append(weld.key(tuple(round(t[a] + s * w[a], 3) for a in range(3))))
        for n in range(len(T) // 3):
            a, b, c = keys[T[3 * n]], keys[T[3 * n + 1]], keys[T[3 * n + 2]]
            tris.append((di, n, (a, c, b) if flip else (a, b, c)))
    parent = list(range(len(tris)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    by_edge = {}
    for k, (_d, _n, w) in enumerate(tris):
        for j in range(3):
            a, b = w[j], w[(j + 1) % 3]
            if a == b:
                continue
            e = (a, b) if a < b else (b, a)
            o = by_edge.get(e)
            if o is None:
                by_edge[e] = k
            else:
                ra, rb = find(o), find(k)
                if ra != rb:
                    parent[ra] = rb
    count = {}
    for k, (_d, _n, w) in enumerate(tris):
        for j in range(3):
            a, b = w[j], w[(j + 1) % 3]
            if a != b:
                count[(a, b)] = count.get((a, b), 0) + 1
    open_roots = set()
    for k, (_d, _n, w) in enumerate(tris):
        for j in range(3):
            a, b = w[j], w[(j + 1) % 3]
            if a != b and count.get((a, b), 0) != count.get((b, a), 0):
                open_roots.add(find(k))
                break
    out = {}
    for k, (di, n, _w) in enumerate(tris):
        if find(k) in open_roots:
            out.setdefault(di, set()).add(n)
    return out


def _parse_data(N, i):
    """A geometry data block's fields, raw enough to write again."""
    d, o = N.data, N.offsets[i]
    r = nif.Reader(d, o)
    f = {'group': r.i32()}
    n = r.u16()
    f['keep'], f['compress'] = r.u8(), r.u8()
    if not r.u8():
        raise CloseError('a shape keeps no corners')
    f['verts'] = list(r.many('f', 3 * n))
    f['vflags'] = r.u16()
    f['normals'] = list(r.many('f', 3 * n)) if r.u8() else None
    f['tan'] = f['bitan'] = None
    if f['normals'] is not None and f['vflags'] & 0x1000:
        f['tan'] = list(r.many('f', 3 * n))
        f['bitan'] = list(r.many('f', 3 * n))
    f['sphere'] = r.many('f', 4)
    f['colors'] = list(r.many('f', 4 * n)) if r.u8() else None
    nuv = f['vflags'] & 1 if N.user >= 11 else f['vflags'] & 63
    f['uvs'] = [list(r.many('f', 2 * n)) for _ in range(nuv)]
    f['consistency'] = r.u16()
    f['additional'] = r.i32()
    f['n'] = n
    end = o + N.sizes[i]
    blk = N.block(i)
    f['tris'] = list(blk['tris'])
    ntri = r.u16()
    if N.types[i] == 'NiTriShapeData':
        r.u32()
        has = r.u8()
        if has:
            r.p += 6 * ntri
        groups = []
        for _ in range(r.u16()):
            groups.append(r.many('H', r.u16()))
        f['groups'] = groups
    else:
        nst = r.u16()
        lengths = r.many('H', nst)
        if r.u8():
            r.p += 2 * sum(lengths)
        f['groups'] = []
    if r.p != end:
        raise CloseError('%s block %d read %d of %d bytes' % (N.types[i], i, r.p - o, N.sizes[i]))
    return f


def _write_data(f):
    n = f['n']
    out = struct.pack('<iHBBB', f['group'], n, f['keep'], f['compress'], 1)
    out += struct.pack('<%df' % (3 * n), *f['verts'])
    out += struct.pack('<H', f['vflags'])
    if f['normals'] is None:
        out += b'\0'
    else:
        out += b'\1' + struct.pack('<%df' % (3 * n), *f['normals'])
        if f['vflags'] & 0x1000:
            out += struct.pack('<%df' % (3 * n), *f['tan']) + struct.pack('<%df' % (3 * n), *f['bitan'])
    out += struct.pack('<4f', *f['sphere'])
    if f['colors'] is None:
        out += b'\0'
    else:
        out += b'\1' + struct.pack('<%df' % (4 * n), *f['colors'])
    for uv in f['uvs']:
        out += struct.pack('<%df' % (2 * n), *uv)
    out += struct.pack('<Hi', f['consistency'], f['additional'])
    T = f['tris']
    out += struct.pack('<HIB', len(T) // 3, len(T), 1) + struct.pack('<%dH' % len(T), *T)
    out += struct.pack('<H', len(f['groups']))
    for g in f['groups']:
        out += struct.pack('<H%dH' % len(g), len(g), *g)
    return out


def _backed(f, picked):
    """f with the picked triangles drawn from the back too, on copies of their corners."""
    T = f['tris']
    used = sorted({T[3 * k + j] for k in picked for j in range(3)})
    new = {v: f['n'] + m for m, v in enumerate(used)}
    if f['n'] + len(used) > 65535 or len(T) // 3 + len(picked) > 65535:
        raise CloseError('too many corners or triangles to draw both sides')

    def grow(arr, width, sign=1.0):
        if arr is None:
            return None
        add = []
        for v in used:
            add += [sign * x for x in arr[width * v:width * v + width]]
        return arr + add
    g = dict(f)
    g['verts'] = grow(f['verts'], 3)
    g['normals'] = grow(f['normals'], 3, -1.0)
    g['tan'] = grow(f['tan'], 3, -1.0)
    g['bitan'] = grow(f['bitan'], 3, -1.0)
    g['colors'] = grow(f['colors'], 4)
    g['uvs'] = [grow(uv, 2) for uv in f['uvs']]
    g['n'] = f['n'] + len(used)
    back = []
    for k in sorted(picked):
        a, b, c = T[3 * k], T[3 * k + 1], T[3 * k + 2]
        back += [new[a], new[c], new[b]]
    g['tris'] = list(T) + back
    g['groups'] = []                            # (match groups only help welding normals; the copies have none)
    return g


def _links_to(N, target):
    """Blocks other than geometry that link to block `target` (a 4-byte i32 equal to it anywhere in their bytes is taken
    as a link: only asked of collision blocks that could hold one)."""
    out = []
    for i, t in enumerate(N.types):
        if t.startswith('bhk') and 'Strips' in t and 'Packed' not in t:
            blob = N.data[N.offsets[i]:N.offsets[i] + N.sizes[i]]
            if struct.pack('<i', target) in blob:
                out.append(i)
    return out


def close(data, keep=None, strict=True):
    """(bytes, info): the model with its open parts drawn from both sides. info {'shapes', 'backed', 'added_tris',
    'converted'}. Raises CloseError where it can't. keep(N, geometry block) -> True leaves a shape out of it altogether
    (its blocks, its data, its properties keep their bytes; a stencil it shares with a closed shape isn't changed): the
    hotels' glass the user saw working, 26 Nov 2026. strict False: what's left open by kept shapes isn't an error."""
    import outfitjoin
    import nifmake
    N = nif.Nif(data)
    spots = _geometry_spots(N)
    kept = [g for g, _d, _R, _t, _s in spots if keep and keep(N, g)]
    kept_data = {N.block(g)['data'] for g in kept}
    kept_props = {pi for g in kept for pi in N.block(g)['props']}
    spots = [sp for sp in spots if sp[0] not in kept and sp[1] not in kept_data]
    picked = open_parts(N, spots)
    blocks = [N.data[o:o + s] for o, s in zip(N.offsets, N.sizes)]
    types = list(N.types)
    info = {'shapes': len(spots), 'backed': 0, 'added_tris': 0, 'converted': 0}
    geoms_of = {}
    for i, t in enumerate(N.types):
        if t in nif.GEOM_TYPES:
            b = N.block(i)
            if b:
                geoms_of.setdefault(b['data'], []).append(i)
    stencils = set()
    for di, ks in picked.items():
        if _links_to(N, di):
            raise CloseError('a collision shape uses drawn block %d' % di)
        f = _parse_data(N, di)
        blocks[di] = _write_data(_backed(f, ks))
        info['backed'] += 1
        info['added_tris'] += len(ks)
        if types[di] == 'NiTriStripsData':
            types[di] = 'NiTriShapeData'
            info['converted'] += 1
            for gi in geoms_of.get(di, ()):
                types[gi] = 'NiTriShape'
        for gi in geoms_of.get(di, ()):
            for pi in N.block(gi)['props']:
                if 0 <= pi < len(types) and types[pi] == 'NiStencilProperty' and pi not in kept_props:
                    stencils.add(pi)
    for pi in stencils:
        b = bytearray(blocks[pi])
        p = len(b) - 10                         # (flags u16, then stencil ref and mask, u32 each)
        flags = struct.unpack_from('<H', b, p)[0]
        if (flags >> 10) & 3 == 3:
            struct.pack_into('<H', b, p, (flags & ~(3 << 10)) | (1 << 10))   # (draw counter-clockwise: the front)
            blocks[pi] = bytes(b)
    out = outfitjoin._write(N, types, blocks, N.strings) if picked or stencils else data
    gap = nifmake.open_edges(nif.mesh_from_nif(out))
    info['open_after'] = round(gap, 1)
    if gap > 0.01 and strict:
        raise CloseError('still open by %.1f after closing' % gap)
    info['open_before'] = round(nifmake.open_edges(nif.mesh_from_nif(data)), 1)
    return out, info


# ---------- in the mod ----------

def listed(doc=DOC):
    """{editor ID: model path under meshes\\} from the open models' list."""
    out = {}
    for line in open(doc, encoding='utf-8'):
        m = re.match(r'\|\s*\d+\s*\|\s*(meshes\\[^|]+?\.nif)\s*\|\s*([^|]+?)\s*\|', line)
        if m:
            for e in m.group(2).split(','):
                out[e.strip()] = m.group(1)[7:]
    return out


def where(gd, pr, center=START, radius=RADIUS, want=None):
    """islandswap.where's list for the listed editor IDs, within radius of center (None: everywhere)."""
    import islandswap
    want = want or listed()
    found = islandswap.where(gd, pr, want={e: e for e in want})
    if radius is None:
        return found
    return [f for f in found if math.hypot(f[2][0] - center[0], f[2][1] - center[1]) <= radius]


def closed_path(model):
    return DIR + model.lower().replace('/', '\\')


def _record(gd, base_key, model):
    import recordio
    rec = recordio.load(gd, gd.from_key(base_key))
    rec['src'] = ''
    subs = []
    for s in rec['subs']:
        if s['tag'] == 'MODT':
            continue
        s = dict(s)
        if s['tag'] == 'EDID':
            s['value'] = 'FOLabClosed' + s['value']
        elif s['tag'] == 'MODL':
            s['value'] = closed_path(model)
        subs.append(s)
    rec['subs'] = subs
    return rec


def ops(gd, pr, center=START, radius=RADIUS, write_files=True):
    """(ops, report). Writes each closed model (and its far version) among the mod's files first unless write_files is
    False. report {'swapped': {editor ID: n}, 'models': {path: info}, 'failed': {path: why}, 'files': [...]}"""
    import library
    want = listed()
    found = where(gd, pr, center, radius, want)
    rep = {'swapped': {}, 'models': {}, 'failed': {}, 'files': [], 'refs': len(found)}
    root = library.assets_dir(pr)
    made = {}
    for _ck, _rk, _p, e, _w in found:
        model = want[e]
        if model in made or model in rep['failed']:
            continue
        try:
            data = gd.read_file('meshes\\' + model)
            out, info = close(data)
        except Exception as x:          # (a model that can't be closed is left as the game's, and said)
            rep['failed'][model] = str(x)
            continue
        files = {'meshes\\' + closed_path(model): out}
        far = 'meshes\\' + model[:-4] + '_lod.nif'
        try:
            fd = gd.read_file(far)
        except Exception:
            fd = None
        if fd:
            try:
                files['meshes\\' + closed_path(model)[:-4] + '_lod.nif'] = close(fd)[0]
            except Exception:
                files['meshes\\' + closed_path(model)[:-4] + '_lod.nif'] = fd
            info['far'] = True
        made[model] = files
        rep['models'][model] = info
    if write_files:
        for files in made.values():
            for rel, data in files.items():
                full = os.path.join(root, rel)
                if not os.path.isfile(full) or open(full, 'rb').read() != data:
                    library._put(root, rel, data)
                rep['files'].append(rel)
    out, name_of, cell_bases = [], {}, {}
    for ck, rk, _p, e, _w in found:
        model = want[e]
        if model not in made:
            continue
        base = ((pr.cells.get(ck) or {}).get('refs') or {}).get(rk, {}).get('base')
        if not base:
            if ck not in cell_bases:
                cell_bases[ck] = {gd.key(x['ref']): gd.key(x['base']) for x in gd.refs(gd.from_key(ck)) if x['base'] is not None}
            base = cell_bases[ck].get(rk)
        if not base:
            continue
        if base not in name_of:
            name_of[base] = 'closed_' + e
            out.append({'op': 'record_new', 'record': _record(gd, base, model), 'name': name_of[base]})
        out.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': '$' + name_of[base]})
        rep['swapped'][e] = rep['swapped'].get(e, 0) + 1
    rep['records'] = len(name_of)
    return out, rep
