"""bonusfinds: each weak spot gets 8-15 finds with a reason; only closed models; a lockbox with a skill book holds it; a
note is a paper note of the mod's own with its words; the sense rules keep a find off roads, doors, markers, climbables
and buildings but on a way; a hint names a place and a direction."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import bonusfinds as B  # noqa: E402

OK = []


def check(name, cond, info=''):
    OK.append(bool(cond))
    print(('ok  ' if cond else 'FAIL') + ' ' + name + (' (%s)' % (info,) if info and not cond else ''))


KINDS = {'stash', 'medicine', 'ammo', 'military', 'book', 'food', 'note', 'lookout', 'bridge'}
check('weak spots 2-6 each have their finds', sorted(B.FINDS) == [2, 3, 4, 5, 6] == sorted(B.AREAS))
check('8 to 15 a weak spot', all(8 <= len(v) <= 15 for v in B.FINDS.values()), {k: len(v) for k, v in B.FINDS.items()})
check('every find has a kind and a reason', all(k in KINDS and w for v in B.FINDS.values() for k, _u, w in v))
notes = [w for v in B.FINDS.values() for k, _u, w in v if k == 'note']
check('every note has a title and words', all(isinstance(w, tuple) and len(w) == 2 and w[0] and w[1] for w in notes))
check('a note says who left it', all('\n- ' in w[1] for w in notes))
check('notes speak of kala, never caps', not any('caps' in w[1].lower() for w in notes))
check('each weak spot has a skill book and a note', all(any(k == 'book' for k, _u, _w in v) and any(k == 'note' for k, _u, _w in v) for v in B.FINDS.values()))

# sense rules on a made-up patch
S = B.Spots.__new__(B.Spots)
import collections  # noqa: E402
S.road, S.trail, S.doors, S.named, S.finds, S.buildings = (collections.defaultdict(list) for _ in range(6))
S.marks = {'Somewhere': (20000.0, 20000.0, 0.0)}
F = B.climbclear.Feet.__new__(B.climbclear.Feet)
F.items, F.grid = [], {}
S.feet = F
S.road[(0, 0)].append((0.0, 0.0))
check('beside a road but off it: allowed', S.why_not(1200.0, 0.0) is None, S.why_not(1200.0, 0.0))
check('on the road: no', S.why_not(300.0, 0.0) == 'road')
check('far from every way: no', S.why_not(5000.0, 0.0) == 'off the ways')
S.doors[(0, 0)].append((1500.0, 300.0))
check('by a door: no', S.why_not(1200.0, 0.0) == 'door')
S.doors.clear()
F.add([1700.0, 0.0, 0.0, 0, 0, 0.0], 1.0, [-100, -100, 0, 100, 100, 800], ('c', '+9', 'FOLabCityLookout768x0'))
check('by a climbable: no', S.why_not(1200.0, 0.0) == 'climbable')
F.items, F.grid = [], {}
S.buildings[(0, 0)].append(('+7', [(1500, -300), (2500, -300), (2500, 300), (1500, 300)]))
check('by a building, by its outline: no', S.why_not(1200.0, 0.0) == 'building')
check('...unless it is the anchor itself', S.why_not(1200.0, 0.0, mine={'+7'}) is None)

check('compass', B.compass(0, 1) == 'north' and B.compass(1, 1) == 'north-east' and B.compass(-1, 0) == 'west')
w = B.where_words(0.0, 0.0, 2000.0, 0.0, 'wrecked car')
check('a hint says by what, how far and which way from the note', w == 'by the wrecked car, a short walk east of here', w)
w = B.where_words(0.0, 0.0, -5000.0, 5000.0, 'roadside')
check('...the roadside in plain words', w == 'beside the road, a long walk north-west of here', w)
check('no note says a word twice', not any(' by by ' in t[1] or 'hidden {hint}' not in t[1] and 'put by {hint}' in t[1] for t in notes))
check('anchors read as words', B.anchor_word('Car01HulkBodyStatic') == 'wrecked car' and B.anchor_word('FOLabIslandTarpShelter') == 'rubbish')

try:
    import gamedata
    import nif
    import nifmake
    gd = gamedata.GameData()
except Exception as e:
    gd = None
    print('(no game files: %s)' % e)
if gd:
    R = B.Records(gd)
    for e in [B.TIN, B.LOCKBOX, B.CRATE, B.NOTE_FROM] + B.MAGAZINES:
        f = R.form(e)
        m = (gd.fields(f).get('MODL') or b'').rstrip(b'\0').decode('latin-1')
        check('%s is closed (%s)' % (e, m), nifmake.open_edges(nif.mesh_from_nif(gd.read_file('meshes\\' + m))) == 0)
    for b in B.BOOKS:
        check('skill book %s is the game\'s' % b, R.form(b) is not None)
    key = R.tin('book', 2, 50, 'BookSkillScience')
    rec = R.ops[-1]['record']
    items = [s['fields'][0]['value'] for s in rec['subs'] if s['tag'] == 'CNTO']
    check('the lockbox holds the skill book', R.key('BookSkillScience') in items, items)
    check('...and what a military footlocker holds', len(items) >= 2)
    mod = (dict((s['tag'], s.get('value')) for s in rec['subs']).get('MODL') or '').lower()
    check('...in the ammo box\'s model', mod.endswith('ammobox01.nif'), mod)
    check('the same tin twice is one record', R.tin('book', 2, 50, 'BookSkillScience') == key and len(R.ops) == 1)
    nk = R.note(2, 3, 'Note to Lani', 'Hello\nthere\n- Kekoa')
    n = R.ops[-1]['record']
    t = next(s for s in n['subs'] if s['tag'] == 'TNAM')
    check('a note of the mod\'s own with its words', bytes.fromhex(t['value']).rstrip(b'\0').decode('cp1252') == 'Hello\r\nthere\r\n- Kekoa')
    check('...and its title', any(s['tag'] == 'FULL' and s['value'] == 'Note to Lani' for s in n['subs']))

print('%d/%d' % (sum(OK), len(OK)))
sys.exit(0 if all(OK) else 1)
