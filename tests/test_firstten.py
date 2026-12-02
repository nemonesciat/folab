"""firstten: a Fiend-faction pirate's copy is neutral (parley's crew faction, aggression 1, own AI data); lairs keep off
the road, people and the start."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import firstten as F  # noqa: E402


def _rec():
    return {'type': 'NPC_', 'subs': [
        {'tag': 'EDID', 'kind': 'z', 'value': 'FOLabPirateLvlFiend2GunVarNV'},
        {'tag': 'ACBS', 'kind': 'struct', 'fields': [{'name': 'Level', 'value': 1}, {'name': 'Template flags', 'value': 91}]},
        {'tag': 'SNAM', 'kind': 'struct', 'fields': [{'name': 'Faction', 'code': 'F', 'value': 'FiendsFactionNV'}]},
        {'tag': 'SNAM', 'kind': 'struct', 'fields': [{'name': 'Faction', 'code': 'F', 'value': 'SmokerFaction'}]},
        {'tag': 'AIDT', 'kind': 'struct', 'fields': [{'name': 'Aggression', 'value': 0}, {'name': 'Assistance', 'value': 0}]},
    ]}


def test_marina_record():
    snam = {'tag': 'SNAM', 'kind': 'struct', 'fields': [{'name': 'Faction', 'code': 'F', 'value': '+NEUTRAL'}]}
    src = _rec()
    r = F.marina_record(src, 'FOLabPirateMarinaGun', snam)
    tags = [s['tag'] for s in r['subs']]
    assert tags == ['EDID', 'ACBS', 'SNAM', 'AIDT'], tags
    assert r['subs'][0]['value'] == 'FOLabPirateMarinaGun'
    assert F._sub(r, 'SNAM')['fields'][0]['value'] == '+NEUTRAL'
    assert F._field(F._sub(r, 'AIDT'), 'Aggression')['value'] == 1
    assert F._field(F._sub(r, 'ACBS'), 'Template flags')['value'] == 91 & ~0x10
    # (the game's record is left as it was)
    assert F._field(F._sub(src, 'AIDT'), 'Aggression')['value'] == 0 and len([s for s in src['subs'] if s['tag'] == 'SNAM']) == 2


class _G:
    """flat dry ground at 200 everywhere, the sea at 0"""
    land = None

    def at(self, x, y):
        return (200.0, 0.0)

    def sea(self, x, y):
        return 0.0


class _SP:
    def __init__(self, road):
        self.road = {(0, 0): road}
        self.trail, self.doors, self.named, self.marks = {}, {}, {}, {}

        class Feet:
            def near(self, box):
                return []
        self.feet = Feet()

    def nearest(self, table, x, y, r):
        return min(((abs(p[0] - x) ** 2 + abs(p[1] - y) ** 2) ** 0.5 for v in table.values() for p in v), default=None)


def test_lair_rules():
    x, y = F.START[0] + 5000.0, F.START[1]
    G = _G()
    assert F.lair_why_not(G, _SP([]), x, y, 'dry', [], [], []) is None
    assert F.lair_why_not(G, _SP([(x + 500.0, y)]), x, y, 'dry', [], [], []) == 'road'
    assert F.lair_why_not(G, _SP([]), x, y, 'dry', [(x, y + 2000.0)], [], []) == 'near people'
    assert F.lair_why_not(G, _SP([]), x, y, 'dry', [], [], [(x + 1000.0, y)]) == 'near another lair'
    assert F.lair_why_not(G, _SP([]), F.START[0] + 1000.0, F.START[1], 'dry', [], [], []) == 'too near the start'


if __name__ == '__main__':
    test_marina_record()
    test_lair_rules()
    print('ok')
