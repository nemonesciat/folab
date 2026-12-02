"""The Huáng's land all Huáng and their speech (huangland.py): every line's pinyin reads into sounds Kokoro knows and
shows in the game's font with its meaning in brackets, Zhao Lei's lines keep what they say in fewer words, the land
takes in the courtyards, the road from the Makapuʻu gate and the posts and nothing far off, who counts as Huáng, voices
by sex, and a Mandarin line kept as Mandarin by the Voice page (api_voices)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import g2pzh  # noqa: E402
sys.stdout.reconfigure(encoding='utf-8')
import huangland as H  # noqa: E402


def check(what, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


# speech
for role, takes in H.SAID.items():
    for en, zh in takes:
        s = g2pzh.sounds(zh)
        check('%s: "%s" reads' % (role, zh), bool(s) and s.count('.') == zh.count('.'), s)
        shown = H.shown(en, zh)
        check('%s: the subtitle is printable and ends with the meaning' % role,
              shown.endswith('(%s)' % en) and all(ord(c) < 128 for c in shown), shown)
check('every syllable of every line is pinyin', all(g2pzh.split(w.strip('.,!?')) for takes in H.SAID.values() for _en, zh in takes for w in zh.split()))
check('the Shouwei keep their greeting\'s words', H.SAID['guard'][0][0] == "Barbarian. Walk the road. Touch nothing.")
check('Zhao Lei\'s lines are shorter, never longer', all(len(b) < len(a) for a, b in H.ZHAO.items()))
check('and keep their ellipsis where he stops to look', all(('...' in a) == ('...' in b) for a, b in H.ZHAO.items()))
check('roles', [H.role_of(e) for e in ('FOLabMakapuuGuard', 'FOLabHuangGuard03', 'FOLabPatrolShouwei02', 'FOLabHuangElder01',
                                       'FOLabHuangFolk04', 'FOLabHuangFarmer02', 'FOLabNongminFill01', 'FOLabShouweiRoad01')]
      == ['zhao', 'guard', 'patrol', 'elder', 'nongmin', 'nongmin', 'nongmin', 'guard'])
check('women speak with the women\'s voices, men with the men\'s', H.zh_voice('+0BEBC0', True, 'guard') in H.ZH_WOMEN
      and H.zh_voice('+0BEBBC', False, 'guard') in H.ZH_MEN and H.zh_voice('+0BEBD2', False, 'elder') == 'zm_yunyang')
check('the same person always the same voice', H.zh_voice('+0BEBC6', False, 'nongmin') == H.zh_voice('+0BEBC6', False, 'nongmin'))

# the land
L = H.Land.__new__(H.Land)
L.middle = (83500.0, 73800.0)
L.posts = {'makapuu': (132238.0, 41926.0), 'border': (49988.0, 93442.0), 'watch': (123180.0, 20650.0)}
L.ship = [(93453.0, 80680.0)]
L.road = [(L.posts['makapuu'], L.middle), (L.middle, L.posts['border'])]
check('the courtyards are theirs', L.inside(83000, 74000) and L.in_compound(83000, 74000))
check('the maize round them', L.inside(83500 + 8000, 73800))
check('the road from the Makapuʻu gate', L.inside(108000, 58000) and not L.in_compound(108000, 58000))
check('the posts and the freighter', L.inside(123180, 21000) and L.inside(49988, 93000) and L.inside(93453, 82000))
check('Koko Marina is not', not L.inside(88202, -21622))
check('Waikiki is not', not L.inside(-93984, -23328))
check('off the road\'s side is not', not L.inside(108000 + 9000, 58000 + 9000))


# who is Huáng
class P:
    def __init__(self):
        self.records = {
            '+000001': {'type': 'FACT', 'subs': [{'tag': 'EDID', 'kind': 'z', 'value': 'FOLabHuangFaction'}]},
            '+000002': {'type': 'NPC_', 'subs': [{'tag': 'EDID', 'kind': 'z', 'value': 'FOLabSomeone'},
                                                 {'tag': 'SNAM', 'fields': [{'name': 'Faction', 'value': '+000001'}]}]},
            '+000003': {'type': 'NPC_', 'subs': [{'tag': 'EDID', 'kind': 'z', 'value': 'FOLabHuangFolk01'}]},
            '+000004': {'type': 'NPC_', 'subs': [{'tag': 'EDID', 'kind': 'z', 'value': 'FOLabPirateLvlFiend'}]},
            '+000005': {'type': 'CREA', 'subs': [{'tag': 'EDID', 'kind': 'z', 'value': 'FOLabHuangDog'}]},
        }


p = P()
check('their faction\'s person is Huáng', H.is_huang(p, '+000002'))
check('one named theirs is Huáng', H.is_huang(p, '+000003'))
check('a pirate is not', not H.is_huang(p, '+000004'))
check('a creature is not a person', not H.is_huang(p, '+000005'))
check('the game\'s people are not', not H.is_huang(p, 'FalloutNV.esm:000ABC'))

# the Voice page keeps a Mandarin line Mandarin
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app', 'api_voices.py'), encoding='utf-8').read()
check('line_info doesn\'t call a Mandarin line out of date for its English voice', "had.get('lang') == 'zh'" in src)
check('voice_line speaks a Mandarin line\'s pinyin again', "had['say']" in src and "lang='zh'" in src)

# clusters for filling
groups = H._clusters([(0, 0), (500, 0), (900, 300), (10000, 0), (10400, 0)])
check('people taken out are grouped by where they stood', sorted(len(g) for g in groups) == [2, 3], groups)

# path paint: on top, what was under faded so grass can't come through, a full quarter's faintest layer gives way
q = {'layers': [{'key': 'grassy', 'tex': 'g.dds', 'a': [1.0] * 289}]}
H.lay_paint(q, 10, 'path', 'p.dds', 1.0)
check('the path is the top layer', q['layers'][-1]['key'] == 'path')
check('a grass layer under a full path is gone there', q['layers'][0]['a'][10] == 0.0 and q['layers'][0]['a'][11] == 1.0)
H.lay_paint(q, 12, 'path', 'p.dds', 0.5)
check('under a faint edge, half', q['layers'][0]['a'][12] == 0.5)
full = {'layers': [{'key': 'k%d' % n, 'tex': 't', 'a': [0.1 * (n + 1)] * 289} for n in range(6)]}
gave = H.lay_paint(full, 0, 'path', 'p.dds', 1.0)
check('a quarter with six layers: the faintest gives way', gave == 1 and len(full['layers']) == 6 and 'k0' not in [l['key'] for l in full['layers']])
check('the edge reads worn: the roughness differs along a path', len({round(H._noise(x * 128.0, 0.0), 2) for x in range(20)}) > 10)
check('a path smoothed keeps its ends', H._smooth([(0, 0), (64, 0), (128, 64), (192, 64)])[0] == (0, 0) and H._smooth([(0, 0), (64, 0), (128, 64), (192, 64)])[-1] == (192, 64))

# the kerb: FOLab's own, closed
import modelmake  # noqa: E402
import modelsets  # noqa: E402
modelsets._all_sets()
d = modelsets.PIECES['huang_path_kerb']['describe']()
check('the kerb is a closed solid', modelmake.open_edges(d) == [])
b = modelmake.make(d)['box']
check('the kerb is 128 along, low, set in the ground', 120 <= b[3] - b[0] <= 128 and b[5] <= 12 and b[2] < 0, b)

# the three quests play through: each asked, done, brought back, rewarded, its things taken
import huangquests as Q  # noqa: E402
for k, spec in Q.SPECS.items():
    src = Q.script_source(spec)
    g = Q.run_through(src, spec)
    check('%s plays through to its end' % spec['name'], g.stage == 100 and g.done and g.shown == {10, 20} and g.completed == {10, 20},
          (g.stage, g.done, sorted(g.shown), sorted(g.completed)))
    check('%s: no line carries a script, the quest moves itself' % spec['name'], 'StartConversation' in src and 'MenuMode 1009' in src)
g = Q.run_through(Q.script_source(Q.SILK), Q.SILK)
check('the silk goes to Linda and the goods come back, and are given up', g.items.get('FOLabHuangSilkBundle') == 0 and g.items.get('FOLabHuangTradeGoods') == 0
      and [t[1] for t in g.talks] == list(Q.SILK['topics']), g.items)
check('a woman is given the gown, three stimpaks', g.items.get('FOLabSilkGown') == 1 and g.items.get('Stimpak') == 3)
g = Q.run_through(Q.script_source(Q.OIL), Q.OIL)
check('the two kits are taken, sixty rounds given', g.items.get('NVRepairKit') == 0 and g.items.get('Ammo556mm') == 60, g.items)
g = Q.run_through(Q.script_source(Q.PESTS), Q.PESTS)
check('the pests come on only when she asks, and all five must die', len(g.on) == 5 and g.items.get('NVFreshMaize') == 6, (sorted(g.on), g.items))
check('the askers have names of their own, in pinyin', sorted(Q.NAMES.values()) == ['Lin Meihua', 'Liu Wei', 'Zhou Lan'])

# the side gate to the landing: a wall length's frame, closed, open only in its middle
import settlerset  # noqa: E402
wg = modelsets.PIECES['settler_wall_gate']['describe']()
mw, mg = modelmake.make(modelsets.PIECES['settler_wall']['describe']()), modelmake.make(wg)
check('the side gate is a closed model', modelmake.open_edges(wg) == [])
check('it is as long as a wall length (swaps for one)', abs((mg['box'][3] - mg['box'][0]) - (mw['box'][3] - mw['box'][0])) < 40, (mg['box'], mw['box']))
spans = [(min(p[0] for p in s['points']), max(p[0] for p in s['points'])) for s in mg['solids']]
check('its collision is open in the middle, wide enough to walk', not any(a < 0 < b for a, b in spans)
      and min(a for a, b in spans if a > 0) - max(b for a, b in spans if b < 0) >= 200, spans)
check('a wall length between two points is found where the line crosses it', H._seg_cross((0, 0), (10, 0), (5, -1), (5, 1)) == 0.5
      and H._seg_cross((0, 0), (10, 0), (15, -1), (15, 1)) is None)


# the navmesh walk: two cells' meshes joined by a link, and one not
class NP:
    def __init__(self, joined):
        a = {'form': '+A', 'verts': [[0, 0, 0], [100, 0, 0], [0, 100, 0], [100, 100, 0]],
             'tris': [[0, 1, 2, 65535, 1, 65535, 0], [1, 3, 2, 0 if joined else 65535, 65535, 0, 1 if joined else 0]],
             'ext': [[0, '+B', 0]] if joined else []}
        b = {'form': '+B', 'verts': [[100, 0, 0], [200, 0, 0], [100, 100, 0]], 'tris': [[0, 1, 2, 65535, 65535, 65535, 0]], 'ext': []}
        self.navmesh = {'c1': a, 'c2': b}


ok, _n = H.nav_reach(None, NP(True), (20, 20), (150, 30), near=100)
check('walked across a link into the next cell\'s mesh', ok)
ok, _n = H.nav_reach(None, NP(False), (20, 20), (150, 30), near=100)
check('not walked where there is no link', not ok)

# the town's ground and courtyards
for k in ('settler_planter', 'settler_stone_lantern', 'settler_well', 'settler_bench', 'settler_water_jar'):
    d = modelsets.PIECES[k]['describe']()
    check('%s is a closed model' % k, modelmake.open_edges(d) == [])
box = (100.0, 200.0, 1.0, 0.0, -50.0, -30.0, 50.0, 30.0)
check('a point in the town box', H.in_box(box, 120.0, 210.0) and not H.in_box(box, 160.0, 200.0) and H.in_box(box, 160.0, 200.0, pad=20.0))
sq = [(0, 0), (10, 0), (10, 10), (0, 10)]
check('a point in a footprint', H._in_poly(5, 5, sq) and not H._in_poly(15, 5, sq))
fp = H._footprint([0, 0, 0, 0, 0, math.pi / 2], 2.0, (-10, -5, 0, 10, 5, 0))
check('a footprint is turned and scaled with its thing', round(max(abs(x) for x, _y in fp)) == 10 and round(max(abs(y) for _x, y in fp)) == 20, fp)
c = H.paving_canvas(128)
check('the paving picture is drawn', c.w == 128 and len(c.rgb) == 128 * 128)
mean = sum(sum(px) / 3 for px in c.rgb) / len(c.rgb)
check('the paving is a mid warm grey with joints a shade darker, nothing near black', 95 < mean < 160 and min(sum(px) / 3 for px in c.rgb) > 60, round(mean))
st = settlerset.dressed_stone(64)
check('the dressed stone is light grey, not lava black', sum(sum(px) / 3 for px in st.rgb) / len(st.rgb) > 130)
check('a planter\'s earth sits at its rim, where a plant is stood', abs(H.PLANTER_EARTH - modelmake.make(modelsets.PIECES['settler_planter']['describe']())['box'][5]) < 12)
check('the courtyard walk is kept clear', all(abs(lx) >= H.WALK or ly > -560 for _n, lx, ly, _t, _w in H.YARD))
