"""Quests between the sides (crossquests.py): every way through plays to its end, on the lines' own conditions and end
scripts, both over the quests' scripts' mirror and over their own script text run on stormsched's interpreter; each quest
moves at least two sides, and differently by the way taken; traits open and close options; money is kala, tongbao or
cells; nothing starts by itself. The step's spots, compiling and voicing are rehearsed on a copy."""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import crossquests as X  # noqa: E402

FAILS = []


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))
    if not ok:
        FAILS.append(what)


for real in (False, True):
    R = X.routes(real)
    bad = [n for n, (_l, ok) in R.items() if not ok]
    check('every way through reaches its end (%s)' % ("the quests' own scripts" if real else 'the mirror'), not bad, bad or len(R))
L = X.lines_spec()
said = {l[3] for l in L}
check('every word written is said', set(X.W) == (said | set(X.TOPICS)) - {k for k in X.M if X.M[k]} | {'x_go'},
      sorted(set(X.W) ^ ((said | set(X.TOPICS)) - {k for k in X.M if X.M[k]} | {'x_go'})))
check('every topic offered and asked is made', all(t in X.TOPICS for l in L for t in l[7] + ([l[2]] if l[2] != 'G' else [])))
check('every topic has a line', all(any(l[2] == t for l in L) for t in X.TOPICS))
for w in X.QUESTS:
    ends = [e for _n, _l, e, done in X.STAGES[w] if done and e]
    sides = {s for e in ends for p in e.split('+') for s, *_r in X.STANDING[p]}
    moves = {tuple(sorted((s, sc) for p in e.split('+') for s, _k, _st, sc in X.STANDING[p])) for e in ends}
    check('%s: at least four endings' % X.NAMES[w], len(ends) >= 4, len(ends))
    check('%s: two or more sides moved' % X.NAMES[w], len(sides) >= 2, sorted(sides))
    check('%s: each ending moves the standings its own way' % X.NAMES[w], len(moves) == len(ends))
R = X.routes(True)
check('the four reputations are all used', {s for v in X.STANDING.values() for s, *_r in v} == set(X.REPS))
check('every trait opens or closes something', all(any(('perk', t, v) in l[4] for l in L for v in (0, 1)) for t in X.TRAITS))
skills = {l[6] for l in L if l[6]}
check('talk, skills: Speech, Lockpick, Medicine, Science, Barter', {'Speech', 'Lockpick', 'Medicine', 'Science', 'Barter'} <= skills, sorted(skills))
check('fights: Sam, Qian and Duarte can be fought or killed', all(any(k in n for n in R) for k in ('fight', 'factor killed', 'blood')))
check('sneaking: past the gate at night, the cut at night, the chest', R['cells: sneak past at night'][1] and R['catcher: cut loose at night'][1]
      and R['taxes: pick the chest'][1])
check('money is kala, tongbao or cells, never caps', not any(re.search(r'\bcaps?\b', v.lower()) for v in X.W.values()))
check('Lin Hao speaks Mandarin, shown as pinyin with the meaning', all(X.M[k][1] for k in X.ZH_SAID) and len(X.ZH_SAID) >= 4)
check('nothing starts by itself: no quest stage before you ask or act', all(X.Game().stage[w] == 0 for w in X.QUESTS)
      and not X.ScriptGame().stages['cells'] and (lambda g: (g.script(), g.stages)[1])(X.ScriptGame()) == {w: [] for w in X.QUESTS})
check("Zhao stops only a crate-carrier, and not a sneaker at night", R['cells: sneak past at night'][1] and R['cells: walking by at night still stopped'][1])
src = '\n'.join(X.SCRIPTS[w]() for w in X.QUESTS)
check('the scripts name only the refs of these quests and Zhao', set(re.findall(r'(FOLab\w+REF)', src)) <= set(X.REF.values()))
check('rewards scaled to the middle game', sum(n for i, n in X.TAX_REWARD if i == X.KALA) <= 60 and X.CS_RUN_PAY <= 40 and X.SA_PRICE <= 60)
sys.exit(1 if FAILS else 0)
