"""closedswap: the game's open models closed by drawing their open parts from the back as well. Every model on the open
list comes out closed by nifmake.open_edges and reads back; corners, bounds and collision are the game's; the copies'
normals face the other way; a two-sided stencil draws the front only; the list reads."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import gamedata  # noqa: E402
import nif  # noqa: E402
import nifmake  # noqa: E402
import closedswap as C  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


gd = gamedata.GameData()
L = C.listed()
check('the open list reads', len(L) >= 50 and L.get('Car01HulkBodyStatic') == 'vehicles\\wreckage\\car01hulkbodystatic.nif', len(L))
bad, frames, coll = [], [], []
for m in sorted(set(L.values())):
    d = gd.read_file('meshes\\' + m)
    try:
        out, info = C.close(d)
    except C.CloseError as x:
        bad.append((m, str(x)))
        continue
    if nifmake.open_edges(nif.mesh_from_nif(out)) > 0.01:
        bad.append((m, 'open'))
    a, b = nif.Nif(d), nif.Nif(out)
    if len(a.types) != len(b.types):
        frames.append(m)
    for i, t in enumerate(a.types):
        if t.startswith('bhk') or t.startswith('hk') or t in ('NiNode', 'BSFadeNode', 'BSXFlags'):
            if d[a.offsets[i]:a.offsets[i] + a.sizes[i]] != out[b.offsets[i]:b.offsets[i] + b.sizes[i]]:
                coll.append((m, i, t))
    lo = lambda s: [min(s['p'][k::3]) for k in range(3)] + [max(s['p'][k::3]) for k in range(3)]
    ba = [lo(s) for s in nif.mesh_from_nif(d)]
    bb = [lo(s) for s in nif.mesh_from_nif(out)]
    if any(abs(x - y) > 0.01 for p, q in zip(ba, bb) for x, y in zip(p, q)):
        frames.append(m)
check('every listed model closes to 0', not bad, bad[:3])
check('same blocks and bounds (same frame)', not frames, frames[:3])
check('collision and nodes byte for byte', not coll, coll[:3])

d = gd.read_file('meshes\\' + L['NVSassafras02'])
out, _ = C.close(d)
b = nif.Nif(out)
st = [b.block(i) for i, t in enumerate(b.types) if t == 'NiStencilProperty']
check('a two-sided stencil draws the front only', st and all((s['flags'] >> 10) & 3 == 1 for s in st))
di = next(i for i, t in enumerate(b.types) if t == 'NiTriShapeData')
f = C._parse_data(b, di)
n0 = nif.Nif(d).block(di)
n_old = len(n0['verts']) // 3
check('copies are on corners of their own, normals turned', f['n'] > n_old and
      all(abs(f['normals'][3 * f['tris'][-1] + k] + f['normals'][3 * next(v for v in range(n_old) if f['verts'][3 * v:3 * v + 3] == f['verts'][3 * f['tris'][-1]:3 * f['tris'][-1] + 3]) + k]) < 1e-5 for k in range(3)))
