"""Hive mouths (hivemouth.py): where a hive's door stands clear of its paper. The dig itself is rehearsed on a copy of
Waikiki (it needs the mod's hives and land); this checks the hive models' own numbers."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import hiveset
import hivemouth as HM


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % detail if detail else ''))


for kind in hiveset.KINDS:
    sh = hiveset.shell(kind)
    y = HM.door_front(kind)
    # (no corner of the paper within the door's width and height stands in front of where the door goes, but the bulge above)
    inside = [p for row in sh['rings'] for p in row if abs(p[0]) < HM.DOOR_HALF and 0.0 <= p[2] <= HM.FOOT_BAND and p[1] < y]
    check('%s: the door stands in front of the paper\'s lowest band' % kind, not inside, str(len(inside)))
    check('%s: … never further in than vespidhives stood it' % kind, y <= hiveset.mouth_spot(kind)[1] + 30.0,
          '%.0f vs %.0f' % (y, hiveset.mouth_spot(kind)[1]))
cliff = HM.door_front('cliff') - hiveset.mouth_spot('cliff')[1]
check('the cliff hive\'s door comes out of the paper (it stood ~100 inside)', cliff < -80.0, '%.0f' % cliff)
