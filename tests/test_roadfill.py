"""The coast road filled (roadfill.py): every way through the three roadside quests plays to its end on the lines' own
conditions and end scripts and the quests' scripts; the scenes keep the start scenes' clearances; nothing undecided is said.
The road, the spots, compiling and voicing are rehearsed on a copy of the live mod."""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import roadfill as R  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


RT = R.routes()
bad = [n for n, (_l, ok) in RT.items() if not ok]
check('every way through reaches its end', not bad, bad or len(RT))
L = R.lines_spec()
check('every word written is said', set(R.W) == {l[2] for l in L} | set(R.TOPICS))
check('every topic offered has a line', all(any(l[1] == t for l in L) for l2 in L for t in l2[6]))
for q in R.QUESTS:
    check('%s: at least four ways through' % q, sum(1 for n in RT if n.startswith(q)) >= 4)
check('the traits hook in (Dread Name, Captain\'s Kin)', any(c[0] == 'perk' and c[1] == 'dread' for l in L for c in l[3])
      and any(c[0] == 'perk' and c[1] == 'kin' for l in L for c in l[3]))
check('the start scenes\' clearances', R.CLEAR == {'road': 700.0, 'door': 1000.0, 'named': 1200.0, 'trail': 700.0, 'climb': 800.0,
                                                    'building': 800.0, 'thing': 300.0})
check('no red canyon rocks in any scene', not any('rockcanyon' in e.lower() for r in R.KINDS.values() for e, *_x in r))
check('money is kala or cells, never caps', not any(re.search(r'\bcaps?\b', v.lower()) for v in list(R.W.values()) + R.HINT_WORDS))
check('rewards scaled to the start', max(R.PAY.values()) <= 60)
