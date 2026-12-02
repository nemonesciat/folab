"""The lighthouse keeper (lighthouse.py): every way through Keep the Light plays to its end on the lines' own conditions and
end scripts and the quest's script; the light burns dusk to dawn and nothing changes until you ask (the world at rest).
The step's spots, compiling and voicing are rehearsed on a copy of the live mod."""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import lighthouse as H  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


R = H.routes()
bad = [n for n, (_l, ok) in R.items() if not ok]
check('every way through reaches its end', not bad, bad or len(R))
L = H.lines_spec()
check('every word written is said', set(H.W) == {l[2] for l in L} | set(H.TOPICS))
check('every topic offered has a line', all(any(l[1] == t for l in L) for l2 in L for t in l2[6]))
check('at least four ways to keep the light', sum(1 for n in R if any(w in n for w in ('wrack', 'bought', 'haggled', 'rewired', 'one found'))) >= 4)
check('at rest: the light burns before anyone asks, and nothing runs out unasked',
      R['the light burns at night before anyone asks (at rest)'][1] and R['never asked: nothing runs out'][1])
check('the consequence is the player\'s: dark only after being asked and ignored', R['dark at night while ignored'][1])
check('traits and the storm heard', all(R[n][1] for n in ('dread name: frightened', "captain's kin: the court's own", 'a storm: up the tower')))
check('in People worth talking to', any(l[1] == 'new' for l in L) and any(l[1] == 'place' for l in L))
check('money is kala or cells, never caps', not any(re.search(r'\bcaps?\b', v.lower()) for v in H.W.values()))
check('the pre-war terminal kept true (the keeper is new since)', 'Automatic once' in H.W['place'])
