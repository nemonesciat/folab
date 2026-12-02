"""stormsched: the storm script's own text run over game days, with waits, sleeps and other worlds; the rules held."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app'))
import stormsched as S


def test_schedule_keeps_its_rules():
    g, s, sm = S.run(S.REAL, days=12, fps=1, seed=5)
    sp = S.spells(sm)
    assert [m for _a, _b, m in sp].count(2) >= 1, sp
    assert [m for _a, _b, m in sp].count(1) >= 3, sp
    assert S.check(sm) == [], S.check(sm)
    assert 0.6 < S.fair_share(sm) < 0.9, S.fair_share(sm)
    big = [b for b in sp if b[2] == 2 and b is not sp[-1]]
    assert all(abs((b - a) * 24 - 34) < 0.2 for a, b, _m in big), big     # (the peak 6 h since 25 Nov)


def test_other_worlds_waits_and_sleeps():
    ev = [(0.40, ('go', 'mojave')), (0.45, ('go', 'island')), (0.50, ('go', 'view')), (0.55, ('go', 'inside')),
          (0.60, ('go', 'island')), (0.65, ('sleep', 12))]
    g, s, sm = S.run(S.TEST, days=1.5, fps=1, events=ev, seed=3)
    log = [(round(t - 10, 3), w, x) for t, w, x in g.log]
    at = lambda t0, t1: [(w, x) for t, w, x in log if t0 <= t < t1]
    assert ('releaseweatheroverride', None) in at(0.40, 0.41)          # (the Mojave: the storm let go)
    assert ('disable', 'sheets') in at(0.40, 0.41)
    assert ('forceweather', 'FOLabStormWeather') in at(0.45, 0.46)     # (back: given at once)
    assert ('disable', 'sheets') in at(0.50, 0.51)                     # (a hotel's small world: none on you)
    assert ('enable', 'fury') in at(0.60, 0.61)                        # (the peak)
    woke = at(1.15, 1.16)                                              # (asleep through the peak: only where it ended up)
    assert ('setweather', 'NVDLC02TheNarrowsWeather') in woke and ('enable', 'fury') not in woke, woke
    assert not [x for w, x in woke if w == 'setweather' and x != 'NVDLC02TheNarrowsWeather'], woke


def test_script_reads_as_the_game_does():
    text = S.script_source(S.REAL)
    lines = [l.strip().lower() for l in text.splitlines()]
    assert 'GetInWorldspace FOLabWaikiki' in text
    assert sum(l.startswith('if ') for l in lines) == sum(l == 'endif' for l in lines)
    s = S.Script(text)
    assert {'sheets', 'scud', 'fury', 'squall'} <= s.refs


def _changes(g):
    out, prev = [], None
    for d, sh, w in g.flags:
        if (sh, w) != prev:
            out.append((d - 10, sh, w))
            prev = (sh, w)
    return out


def test_what_a_storm_leaves():
    text = S.script_source(S.REAL, wrack='FOLabStormWrack', shelter='FOLabStormShelter')
    # (the variables stay where they were: a save from before keeps its values)
    old = [l for l in S.script_source(S.REAL, rain_refs=False).splitlines() if l.startswith(('ref ', 'short ', 'float '))]
    new = [l for l in text.splitlines() if l.startswith(('ref ', 'short ', 'float '))]
    assert new[:len(old)] == old and new[len(old):] == ['short wrack', 'float wrackgone', 'short ver', 'short force',
                                                        'short conch', 'short btn'], new
    # out on the island the whole time: shelter only through the storm, wrack from its second half to a day or two after
    g, s, sm = S.run(S.REAL, days=14, fps=1, seed=5, text=text)
    sp = [b for b in S.spells(sm) if b[2] == 2]
    ch = _changes(g)
    for a, b, _m in sp[:-1]:
        a, b = a - 10, b - 10
        on = [d for d, sh, _w in ch if sh == 1 and a <= d <= b]
        off = [d for d, sh, _w in ch if sh == 0 and a <= d <= b + 0.01]
        assert on and abs((on[0] - a) * 24 - 6) < 0.1, (a, ch)              # (from the building step, 6 h in)
        assert off and abs((off[0] - a) * 24 - 26) < 0.1, (a, ch)           # (to the storm's end, 26 h in)
        laid = [d for d, _sh, w in ch if w == 1 and a <= d <= b]
        assert laid and abs((laid[0] - a) * 24 - 20) < 0.1, (a, ch)        # (the second half of the storm)
        gone = [d for d, _sh, w in ch if w == 0 and d > laid[0]]
        assert gone and 1.0 + 14 / 24 + 1.0 - 0.01 <= gone[0] - laid[0] <= 2.0 + 14 / 24 + 1.0 + 0.01, (laid, gone)
    # asleep through a whole storm, then off to the Mojave: the wrack is laid all the same, taken up while away
    text = S.script_source(S.TEST, wrack='FOLabStormWrack', shelter='FOLabStormShelter')
    g, s, sm = S.run(S.TEST, days=4, fps=1, seed=3, text=text, events=[(0.01, ('sleep', 40)), (1.8, ('go', 'mojave'))])
    ch = _changes(g)
    assert any(w == 1 for _d, _sh, w in ch), ch
    assert ch[-1][2] == 0 and ch[-1][1] == 0, ch
    assert 1.8 <= [d for d, _sh, w in ch if w == 0][-1] <= 3.8, ch
    assert not [d for d, sh, _w in ch if sh == 1 and d > 1.0], ch            # (no shelter flag left up after the storm)


def test_fair_weather_keeps_a_sunny_sky():
    import gamedata
    gd = gamedata.GameData()

    class P:
        records = {}
    keys = {e: gd.key(S._game_form(gd, 'WTHR', e)) for e in ('NVDLC02ZionValleyWeather', 'NVDLC02ZVRainWeather', 'NVDLC02TheNarrowsWeather')}
    assert S._pleasant(gd, P, keys['NVDLC02ZionValleyWeather'])       # (filed as cloudy, kind 2: still a sunny day)
    assert S._pleasant(gd, P, keys['NVDLC02TheNarrowsWeather'])
    assert not S._pleasant(gd, P, keys['NVDLC02ZVRainWeather'])


def _conch_text():
    return S.script_source(S.REAL, wrack='FOLabStormWrack', shelter='FOLabStormShelter', conch=S.CONCH_MENU)


def test_rain_is_the_islands_own():
    # (a game from before 25 Nov: its rain refs were made where it began; they go off once, the island's own take over)
    text = _conch_text()
    s = S.Script(text)
    g = S.Game(seed=2)
    s.vars.update(started=1, sheets='oldsheets', scud='oldscud', fury='oldfury', squall='oldsquall', bigdue=12.0, squalldue=11.0)
    s.refs.update({'oldsheets', 'oldscud', 'oldfury', 'oldsquall'})
    s.frame(g)
    assert s.vars['sheets'] == 'FOLabStormSheetsRef' and s.vars['squall'] == 'FOLabSquallSheetsRef' and s.vars['ver'] == 2
    assert 'placeatme' not in text.lower()
    # (a new game never makes any)
    g, s, sm = S.run(S.REAL, days=0.01, fps=1, text=text)
    assert s.vars['fury'] == 'FOLabStormFuryRef' and not [x for _t, w, x in g.log if w == 'placeatme']


def test_conch_and_console():
    text = _conch_text()
    # the console: straight to the peak, then clear
    g, s, sm = S.run(S.REAL, days=0.6, fps=1, seed=4, text=text, events=[(0.10, ('set', ('force', 3))), (0.30, ('set', ('force', 4)))])
    at = lambda t0, t1: [x for d, _m, x, _r, _w in sm if t0 <= d - 10 < t1]
    assert set(at(0.105, 0.29)) == {4}, sorted(set(at(0.105, 0.29)))          # (the peak, its 6 hours not over by 0.29)
    assert set(at(0.305, 0.6)) == {0}                                            # (cleared)
    # the conch: its menu, then a big storm from its start
    g, s, sm = S.run(S.REAL, days=0.5, fps=1, seed=4, text=text,
                     events=[(0.10, ('set', ('conch', 1))), (0.101, ('button', 1))])
    assert ('showmessage', S.CONCH_MENU) in [(w, x) for _t, w, x in g.log]
    started = [d - 10 for d, m, _x, _r, _w in sm if m == 2]
    assert started and started[0] < 0.11, started[:3]
    assert at(0.11, 0.14) and set(at(0.11, 0.14)) == {2}                        # (its first squall band, an hour)
    # a squall now; "Put it away" does nothing
    g, s, sm = S.run(S.REAL, days=0.3, fps=1, seed=4, text=text, events=[(0.10, ('set', ('force', 1)))])
    assert 2 in at(0.105, 0.12)
    g, s, sm = S.run(S.REAL, days=0.3, fps=1, seed=4, text=text,
                     events=[(0.10, ('set', ('conch', 1))), (0.101, ('button', len(S.CONCH_BUTTONS) - 1))])
    assert set(at(0.1, 0.3)) == {0} and s.vars['conch'] == 0


def test_storm_darker_than_squall():
    import gamedata
    gd = gamedata.GameData()

    def light(e):
        r = S.weather_record(gd, e)
        n0 = next(s for s in r['subs'] if s['tag'] == 'NAM0')
        f = {x['name']: x['value'] for x in n0['fields'] if 'name' in x}
        fn = [x['value'] for x in next(s for s in r['subs'] if s['tag'] == 'FNAM')['fields'] if 'name' in x]
        return sum(f['Sunlight, day: ' + c] + f['Ambient light, day: ' + c] for c in ('red', 'green', 'blue')), fn[1]
    sq, st, hu = light('FOLabSquallWeather'), light('FOLabStormWeather'), light('FOLabHurricaneWeather')
    assert sq[0] > st[0] * 1.4 > 0 and st[0] > hu[0] * 1.6 > 0, (sq, st, hu)
    assert sq[1] > st[1] * 2 and st[1] > hu[1] * 2, (sq, st, hu)


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'):
            f()
            print('ok', n)
