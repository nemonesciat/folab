"""valleyfinds: finds up the valleys are worth more the higher they stand; every valley has its finds with reasons; the
buildings' strongbox, safe and weapon locker are the game's models made closed; the quest spots of others are kept off;
the records are named apart from the little bonuses' own."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import valleyfinds as V  # noqa: E402
import bonusfinds as B  # noqa: E402

OK = []


def check(name, cond, info=''):
    OK.append(bool(cond))
    print(('ok  ' if cond else 'FAIL') + ' ' + name + (' (%s)' % (info,) if info and not cond else ''))


check('the valleys the user named are all there', {'manoa', 'palolo', 'nuuanu', 'kalihi', 'waimanalo', 'kailua', 'kaneohe'} == set(V.AREAS))
check('each has finds and a height to start from', set(V.FINDS) == set(V.AREAS) == set(V.MIN_Z))
check('each find has a known kind and a reason', all(k in {'stash', 'medicine', 'ammo', 'military', 'book', 'food', 'note', 'lookout', 'bridge'} and w
                                                    for v in V.FINDS.values() for k, _u, w in v))
check('higher is worth more', V.climb(500) == 0 and V.climb(V.CLIMB[0] + 1) == 1 and V.climb(V.CLIMB[1] + 1) == 2)
check('notes say who wrote them and name kala, never caps', all('\n- ' in w[1] and 'caps' not in w[1].lower() for v in V.FINDS.values() for k, _u, w in v if k == 'note'))
check('the buildings get a strongbox and a safe or a weapon locker', all('strongbox' in s for s in V.STOCK) and {k for s in V.STOCK for k in s} == {'strongbox', 'safe', 'locker'})
check('locks rise by band', all(V.LOCK[k][0] <= V.LOCK[k][1] <= V.LOCK[k][2] for k in V.LOCK))
check('named and lived-in places are left alone', all(V.NOT_PLACES.search(n) for n in ('Vault 50', 'Kahuna Palms Floor 3', 'Hawaii Kyokai Bentenshu', 'Royal Hawaiian Lobby'))
      and not V.NOT_PLACES.search('House') and not V.NOT_PLACES.search('Works'))
check('others\' quest spots are listed to keep off', len(V.AVOID) >= 10)

# the records' names apart from the little bonuses'
try:
    import gamedata
    import nif
    import nifmake
    import closedswap
    gd = gamedata.GameData()
except Exception as e:
    gd = None
    print('(no game files: %s)' % e)
if gd:
    R = B.Records(gd, 'FOLabValley')
    R.tin('stash', 1, None)
    check('valley tins are named apart from the bonuses\'', R.ops[-1]['name'].startswith('FOLabValley'))
    C = V.Closed(gd)
    for k in V.CLOSED:
        key = C.base(k, 2)
        rec = C.ops[-1]['record']
        mod = next(s['value'] for s in rec['subs'] if s['tag'] == 'MODL')
        data = C.files.get('meshes\\' + mod)
        check('%s: a closed copy of the game\'s %s' % (k, V.CLOSED[k][1]), data and nifmake.open_edges(nif.mesh_from_nif(data)) < 0.01 and mod.startswith(closedswap.DIR))
        check('%s: its record keeps the game container\'s contents' % k, any(s['tag'] == 'CNTO' for s in rec['subs']))
        check('%s: no MODT of the game\'s model' % k, not any(s['tag'] == 'MODT' for s in rec['subs']))

print('%d/%d' % (sum(OK), len(OK)))
sys.exit(0 if all(OK) else 1)
