"""The scaffolding and crates revamp (26 Nov 2026): every member of a ramp tower, lookout and shanty meets another (no
part whose box touches nothing, above the foot), each is closed and draws as few shapes as it has looks; the crates'
collision is the one box each crate always was, drawn nowhere."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import modelmake  # noqa: E402
import modelsets  # noqa: E402
import nif  # noqa: E402
import nifmake  # noqa: E402
import citypieces as cp  # noqa: E402
import islandset  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


def loose(shapes):
    """Welded pieces whose box touches no other piece's and isn't at the foot."""
    pts, tris = {}, []
    for s in shapes:
        P = s['p']
        ids = [pts.setdefault((round(P[k], 1), round(P[k + 1], 1), round(P[k + 2], 1)), len(pts)) for k in range(0, len(P), 3)]
        tris += [(ids[s['i'][k]], ids[s['i'][k + 1]], ids[s['i'][k + 2]]) for k in range(0, len(s['i']), 3)]
    par = list(range(len(pts)))

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for a, b, c in tris:
        par[f(b)] = f(a)
        par[f(c)] = f(a)
    box = {}
    for i, p in enumerate(pts):
        r, b = f(i), box.get(f(i))
        box[r] = [min(b[0], p[0]), min(b[1], p[1]), min(b[2], p[2]), max(b[3], p[0]), max(b[4], p[1]), max(b[5], p[2])] if b else list(p) * 2
    bs = list(box.values())
    foot = min(b[2] for b in bs)
    return sum(1 for i, b in enumerate(bs) if b[2] > foot + 2 and not any(
        i != j and all(b[k] <= o[k + 3] + 0.5 and o[k] <= b[k + 3] + 0.5 for k in range(3)) for j, o in enumerate(bs)))


for piece in (cp.ramp_tower(704, 32)[0], cp.ramp_tower(448, 32, tight=True)[0], cp.lookout(768)[0], cp.shanty(3, 1)[0], cp.bridge(704)[0]):
    desc = modelsets.PIECES[piece]['describe']()
    made = modelmake.make(desc)
    shapes = nif.mesh_from_nif(made['nif'])
    check(piece + ' closed', nifmake.open_edges(shapes) < 0.5)
    check(piece + ' one shape a look', len(shapes) <= len(desc['looks']), len(shapes))
    check(piece + ' nothing loose', loose(shapes) == 0, loose(shapes))

for piece, boxes in (('fruit_crates', 5), ('cargo_crate', 1)):
    desc = modelsets.PIECES[piece]['describe']()
    solid = [p for p in desc['parts'] if p.get('solid', True)]
    check(piece + ': collision is its crate boxes alone', len(solid) == boxes and all(
        p.get('look') is None and all(v is None for v in p.get('faces', {}).values()) for p in solid), len(solid))
    made = modelmake.make(desc)
    check(piece + ' closed and one draw', nifmake.open_edges(nif.mesh_from_nif(made['nif'])) < 0.5 and len(nif.mesh_from_nif(made['nif'])) == 1)
