"""A station that reads the news: a newscast laid on a station radio.py made (Haixin Dongtai's, the user's yes of 22 Nov 2026
to D:\\FOLab-radio-chatter\\listen6.html: two newsreaders, a man and a woman, "randomly assort them as if they are
newscasters rather than personalities"; one reads a break or both do, "either works").

A break is one line of the station's in RadioHello with three responses, an opening, a news item, a closing, so the
game plays them in order with nothing to chain (radiotalk's docstring has how Radio New Vegas chains topics instead).
A whole break is read by one reader (the user, 22 Nov 2026: "between songs and jingles, its either the male or the
female", never taking turns sentence by sentence); the copies of an item take the readers in turn, so each item comes
in both voices and the game's random pick decides who reads it this time. A jingle (radiojingle) is laid before the opening in its voice file, with the .lip moved to match. Every news
item is made `PER_ITEM` times over, each with its own opening, closing, readers and jingle, and the copies share the
item's count of airings (iHeard<n>), so the game's random pick among the lines that hold gives the variety.

When it breaks: the station's script gains `iNewsReady`, which its GameMode block sets to 1 while any item could air
(its facts hold, its count not run out) and 0 otherwise. A break waits for iSince >= every and iNewsReady == 1; songs
play while iSince < every OR iNewsReady == 0 (radio.line_conditions). So the station plays music until it has news,
then gives it after the next few songs, and never falls silent for want of something to say.

English, with a host (Radio Atoll's, the user's yes of 22 Nov 2026): 'lang' 'en', 'readers' ['host'] (the station's
radiotalk host recipe, set with radiotalk.set_host), no jingle. Items with no facts and no times are everyday bits,
always there to be said ("a few generic ones too that don't revolve around the castaway ... not ... like its a fan
club"), so such a station breaks every few songs; an item's own 'copies' (a fifth element) says how many lines it gets.
Each distinct sentence is spoken once and its take used for every line that says it (Chatterbox is slow).

A spec:
    {'lang': 'zh', 'readers': ['zm_yunyang', 'zf_xiaoxiao'], 'jingles': ['P', 'Q', 'S'], 'every': 3, 'on_air': True, 'pace': 0.9,
     'openings': [(pinyin, English)], 'closings': [(pinyin, English)],
     'items': [(pinyin, English, [facts as radiotalk's], times)]}
`build` replaces any newscast the station had (one Undo); `voice` makes every response's .ogg and .lip into the mod's
own files (voices.json keeps who reads each and which jingle). A fact that names a place found needs the marker's ref to
have an editor ID (scripts name refs by it): `build` gives one (`MARKER_EDID`) to a marker that has none."""
import json
import os
import random
import re

import questrec as qr
import radio
import radiotalk
import recordio
import scriptc

READY = radiotalk.READY
PER_ITEM = 4
GAP = 0.35                      # seconds between the jingle and the opening
MARKER_EDID = 'FOLabMarker%s'


def _plain_ascii(s):
    return re.sub(r'[^A-Za-z0-9]', '', s.title())


def _marker_names(pr, facts):
    """{marker ref key: (cell, editor ID, had one)} for the places the facts name."""
    out = {}
    for f in facts:
        if f['kind'] == 'found':
            k = f['marker']
            for ck, c in pr.cells.items():
                r = c['refs'].get(k)
                if r is not None:
                    name = r.get('edid') or MARKER_EDID % _plain_ascii((r.get('marker') or {}).get('name') or k[1:])
                    out[k] = (ck, name, bool(r.get('edid')))
    return out


def _fact_script(f, quest_edid, markers):
    k = f['kind']
    if k == 'stage':
        return 'GetStageDone %s %d == 1' % (f['quest_edid'], int(f['stage']))
    if k == 'not_stage':
        return 'GetStageDone %s %d == 0' % (f['quest_edid'], int(f['stage']))
    if k == 'done':
        return 'GetQuestCompleted %s == 1' % f['quest_edid']
    if k == 'found':
        return '%s.GetMapMarkerVisible == 1' % markers[f['marker']][1]
    if k in ('dead', 'alive'):
        return '%s.GetDead == %d' % (f['ref_edid'], 1 if k == 'dead' else 0)
    raise radio.RadioProblem('A news item can hang on a quest stage, a quest done or a place found, not %r.' % k)


def _edid_of(gd, pr, key):
    r = pr.records.get(key) if key.startswith('+') else None
    return recordio.field(r, 'EDID') if r else gd.edid(gd.from_key(key))


def script_source(edid, items, quest_edid, markers):
    """The station's script with the newscast's variables and the GameMode block that keeps iNewsReady."""
    lines = ['scn %s' % edid, ''] + ['int iLastSong%d' % n for n in range(1, radio.HISTORY + 1)]
    lines += ['short %s' % radiotalk.SINCE, 'short %s' % READY]
    lines += ['short %s' % (radiotalk.HEARD % (n + 1)) for n in range(len(items))]
    lines += ['', 'begin GameMode', '\tset %s to 0' % READY]
    for n, it in enumerate(items):
        conds = [_fact_script(f, quest_edid, markers) for f in it['facts']]
        if it['times']:
            conds.append('%s < %d' % (radiotalk.HEARD % (n + 1), int(it['times'])))
        if not conds:
            lines.append('\tset %s to 1' % READY)
            continue
        lines.append('\tif %s' % ' && '.join(conds))
        lines += ['\t\tset %s to 1' % READY, '\tendif']
    lines.append('end')
    return '\r\n'.join(lines) + '\r\n'


def _compile_script(gd, pr, key, rec, source, extra):
    """(record) the station's script compiled again with the mod's forms (its quests, the markers' stand-ins in extra);
    old variables keep their numbers."""
    import api_scripts
    import schema
    forms = api_scripts.ModForms(gd).refresh(pr, extra)
    have = api_scripts.vars_of(rec)
    _t, count = api_scripts.header_of(rec)
    c = scriptc.compile_script(source, forms, scriptc.SCRIPT_QUEST, old_vars=have, old_count=count)
    subs = [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': recordio.field(rec, 'EDID')}]
    subs += schema.decode_record('SCPT', c.subrecords(lambda _fid: 0))
    refs = iter((f.fid if isinstance(f.fid, str) else gd.key(f.fid)) for _n, f, var in c.refs if not var)
    for s in subs:
        if s['tag'] == 'SCRO':
            s['value'] = next(refs)
    return {'type': 'SCPT', 'flags': rec.get('flags', 0), 'src': rec.get('src', ''), 'subs': subs}


def news_of(gd, pr, quest):
    """The station's newscast lines: talk lines whose condition asks iNewsReady."""
    names = {name.lower(): n for n, name, _i in radiotalk.script_vars(pr, quest)}
    ready = names.get(READY.lower())
    if ready is None:
        return []
    out = []
    for t in radiotalk.talk_of(gd, pr, quest):
        l = qr.info_plain(pr.records[t['key']])
        if any(c['fn'] == radiotalk.FN['qvar'] and c['p2'] == ready for c in l['conditions']):
            out.append(t)
    return out


def build(gd, pr, edit, key, spec, seed=1):
    """Lays the newscast on the station (one Undo), replacing any it had; returns {'lines': [(key, plan)], ...}."""
    import api_quests
    import g2pzh
    st = radio.station(gd, pr, key)
    quest = st['quest']
    qedid = recordio.field(pr.records[quest], 'EDID')
    items = []
    for entry in spec['items']:
        text, eng, facts, times = entry[:4]
        fs = []
        for f in facts:
            f = dict(f)
            if f['kind'] in ('stage', 'not_stage', 'done'):
                f['quest_edid'] = _edid_of(gd, pr, f['quest'])
            fs.append(f)
        items.append({'text': text, 'en': eng, 'facts': fs, 'times': int(times or 0), 'copies': int(entry[4]) if len(entry) > 4 else PER_ITEM})
    zh = spec.get('lang', 'zh') == 'zh'
    for t in [o[0] for o in spec['openings']] + [c[0] for c in spec['closings']] + [i['text'] for i in items]:
        try:
            if zh:
                g2pzh.sounds(t)
        except ValueError as e:
            raise radio.RadioProblem("That isn't pinyin FOLab can read: %s" % e)
    markers = _marker_names(pr, [f for it in items for f in it['facts']])
    ops = []
    extra = {}
    for mk, (ck, name, had) in markers.items():
        if not had:
            ops.append({'op': 'ref_set', 'cell': ck, 'ref': mk, 'set': {'edid': name}})
        extra[mk] = {'type': 'REFR', 'flags': 0x400, 'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': name}]}
    # the old newscast goes; talk that isn't news stays
    ops += [{'op': 'record_revert', 'key': t['key']} for t in news_of(gd, pr, quest)]
    skey = recordio.field(pr.records[quest], 'SCRI')
    srec = _compile_script(gd, pr, skey, pr.records[skey], script_source(recordio.field(pr.records[skey], 'EDID'), items, qedid, markers), extra)
    extra[skey] = srec
    ops.append({'op': 'record', 'key': skey, 'record': srec})
    var = {n.lower(): k for k, n, _i in radiotalk.script_vars(pr, quest, extra)}
    every = int(spec.get('every') or radiotalk.EVERY)
    gate = {'var': var[radiotalk.SINCE.lower()], 'name': radiotalk.SINCE, 'every': every, 'ready': var[READY.lower()]}
    ops += radio._relined(gd, pr, quest, radio._depth(len(st['tracks'])), gate=gate, extra=extra)
    rnd = random.Random(seed)
    plans = []
    for n, it in enumerate(items):
        heard = radiotalk.HEARD % (n + 1)
        conds = [radiotalk._cond(radiotalk.FN['qvar'], every, '>=', quest, gate['var']),
                 radiotalk._cond(radiotalk.FN['qvar'], 1, '=', quest, gate['ready'])]
        conds += [radiotalk.fact_condition(f) for f in it['facts']]
        if it['times']:
            conds.append(radiotalk._cond(radiotalk.FN['qvar'], it['times'], '<', quest, var[heard.lower()]))
        src = radiotalk.talk_source(qedid, heard if it['times'] else None)
        parts = api_quests.compile_parts(src, radio._forms(gd, pr, extra))
        for copy in range(it['copies']):
            o = spec['openings'][(copy + n) % len(spec['openings'])]
            c = spec['closings'][rnd.randrange(len(spec['closings']))]
            readers = [spec['readers'][(copy + n) % len(spec['readers'])]] * 3      # (one reader a whole break)
            jingle = spec['jingles'][rnd.randrange(len(spec['jingles']))] if spec.get('jingles') else None
            l = radio.line_plain(gd, quest, 0, '', '')
            base = dict(l['responses'][0], sound='')
            base.pop('pads', None)
            three = (o, (it['text'], it['en']), c)
            # ONE response: the game's radio plays only a line's first (766 of its 769 radio lines have one; a three-response
            # break played the jingle and the opening, then music, in the user's test of 22 Nov 2026)
            if zh:
                said = ['zh:' + g2pzh.numbered(t) for t, _e in three]
                l['responses'] = [dict(base, number=1, text=' '.join(g2pzh.shown(t) for t, _e in three),
                                       notes='zh:' + ' '.join(g2pzh.numbered(t) for t, _e in three), edits=' '.join(e for _t, e in three))]
            else:
                said = [t for t, _e in three]
                l['responses'] = [dict(base, number=1, text=' '.join(said), notes='', edits='')]
            l['conditions'] = conds
            l['begin'] = {'source': src, 'parts': parts}
            l['end'] = qr.empty_script()
            rec = qr.info_record(l)
            rec['topic'] = l['topic']
            ops.append({'op': 'record_new', 'record': rec})
            plans.append({'readers': readers[:1], 'jingle': jingle, 'item': n, 'parts': said})
    out = edit('Newscast on %s' % st['name'], ops)
    lines = [k for k in out['made'] if (pr.records.get(k) or {}).get('type') == 'INFO']
    assert len(lines) == len(plans), (len(lines), len(plans))
    import api_voices
    voices = api_voices.load(pr)
    c = voices['npc'].setdefault(key, {})
    c['news'] = {'readers': list(spec['readers']), 'on_air': bool(spec.get('on_air', True)), 'pace': float(spec.get('pace', 0.9)),
                 'lines': {k: p for k, p in zip(lines, plans)}}
    api_voices.save(pr, voices)
    out.update(station=key, lines=list(zip(lines, plans)))
    return out


PART_GAP = 0.6                  # seconds between the opening, the item and the closing in a break's one file


def voice(gd, pr, key, only=None):
    """Every newscast line into the mod's own files, its one voice file the jingle (if any), the opening, the item and the
    closing in a row: [(path, seconds)]. A sentence voiced before for this station by the same reader (in voices.json, its
    file still there) is taken from that file, not spoken again; its lip timings come from Kokoro reading it, laid on it."""
    import numpy as np
    import soundfile
    import api_voices
    import library
    import lipwrite
    import radiofx
    import radiojingle
    import voicefx
    import voicegen
    voices = api_voices.load(pr)
    news = (voices['npc'].get(key) or {}).get('news')
    if not news:
        raise radio.RadioProblem('That station has no newscast.')
    root = library.assets_dir(pr)
    R = voicegen.RATE
    out = []
    host = (voices['npc'].get(key) or {}).get('host')
    takes = {}                                  # (words, reader) -> (audio, timed): each sentence spoken once
    before = {}                                 # (words, reader) -> a file it was voiced into before
    for entries in voices['lines'].values():
        for e in entries.values():
            if e.get('voice') and e.get('path') and os.path.isfile(os.path.join(root, e['path'] + '.ogg')) and not e.get('parts'):
                if not e.get('jingle'):
                    before.setdefault((e['text'], e['voice']), e['path'])

    def take(said, reader, n):
        k = (said, reader)
        if k not in takes and k in before:
            import g2p
            import voicealign
            a, _r = soundfile.read(os.path.join(root, before[k] + '.ogg'), dtype='float32')
            if reader == 'host':
                known, t = voicegen.kokoro().create(g2p.phonemes(said), host['voice'], speed=float(host['ref_pace']))
                t = voicegen.merge_marks(voicealign.carry(t, known, a))
            else:
                _a, t = voicegen.speak_zh(said[3:], reader, news['pace'])
                t = [(p, x * len(a) / len(_a), y * len(a) / len(_a)) for p, x, y in t]
            takes[k] = (a, t)
        if k not in takes:
            if reader == 'host':
                if not host:
                    raise radio.RadioProblem('The station has no host: radiotalk.set_host first.')
                a, t = voicegen.speak_host(said, host)
                a = voicefx.master(a, voicegen.is_female(host['voice']))
                if host.get('on_air'):
                    a = radiofx.air(a, R, seed=len(takes))
            else:
                a, t = voicegen.speak_zh(said[3:], reader, news['pace'])
                a = voicefx.master(a, voicegen.is_female(reader))
                if news.get('on_air'):
                    a = radiofx.air(a, R, seed=n)
            takes[k] = (a, t)
        return takes[k]
    for line, plan in news['lines'].items():
        if only and line not in only:
            continue
        kept = voices['lines'].setdefault(line, {})
        (n, _said, rel), = radiotalk.voice_paths(gd, pr, key, line)
        reader = plan['readers'][0]
        gap = np.zeros(int(PART_GAP * R), dtype=np.float32)
        pieces, timed, at = [], [], 0.0
        if plan.get('jingle'):
            j = radiojingle.jingle(plan['jingle'])
            pieces += [j, np.zeros(int(GAP * R), dtype=np.float32)]
            at = len(j) / R + GAP
        for k, said in enumerate(plan['parts']):
            a, t = take(said, reader, k)
            if k:
                pieces.append(gap)
                at += PART_GAP
            pieces.append(a)
            timed += [(p, x + at, y + at) for p, x, y in t]
            at += len(a) / R
        audio = np.concatenate(pieces).astype(np.float32)
        base = os.path.join(root, rel)
        os.makedirs(os.path.dirname(base), exist_ok=True)
        with soundfile.SoundFile(base + '.ogg', 'w', R, 1, format='OGG', subtype='VORBIS') as f:
            for k in range(0, len(audio), R):
                f.write(audio[k:k + R])
        secs = len(audio) / R
        with open(base + '.lip', 'wb') as f:
            f.write(lipwrite.write(lipwrite.from_timeline(timed, seconds=secs)))
        kept.clear()
        kept['1'] = {'text': ' '.join(plan['parts']), 'parts': plan['parts'], 'voice': reader, 'path': rel, 'mood': [0, 50],
                     'engine': 'chatterbox' if reader == 'host' else 'kokoro', 'lang': 'zh' if plan['parts'][0].startswith('zh:') else 'en',
                     'jingle': plan.get('jingle'), 'on_air': news.get('on_air') if reader != 'host' else (host or {}).get('on_air')}
        out.append((rel, secs))
    api_voices.save(pr, voices)
    return out
