"""A newscast on a station (radionews.py): breaks only when there's news, two readers, a jingle first, read back from the
written plugin with its script compiled and the songs' gate opened while there's nothing to say."""
import io
import math
import os
import struct
import sys
import wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import espwrite
import gamedata
import project
import questrec as qr
import radio
import radionews
import radiotalk
import recordio
import tes4

gd = gamedata.GameData()
pr = project.Project.create('News Test')


def check(what, ok):
    print(('PASS ' if ok else 'FAIL ') + what)


def edit(label, ops):
    return {'made': pr.apply(label, ops), 'state': {}}


def tone(hz):
    out = io.BytesIO()
    with wave.open(out, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes(b''.join(struct.pack('<h', int(9000 * math.sin(2 * math.pi * hz * k / 44100))) for k in range(6000)))
    return out.getvalue()


key = radio.make_station(gd, pr, edit, 'Test News', [('A.wav', tone(400)), ('B.wav', tone(500)), ('C.wav', tone(600)), ('D.wav', tone(700))])['station']
st = radio.station(gd, pr, key)
quest = st['quest']
# a map marker of the mod's own, and a game quest, for the facts
marker_base = gd.key(next(f for f, (i, r) in gd.forms.items() if r.tag == 'STAT' and gd.edid(f) == 'MapMarker'))
cell = gd.key(sorted(gd.interiors)[0])
mk = edit('marker', [{'op': 'add', 'cell': cell, 'base': marker_base, 'p': [0, 0, 0, 0, 0, 0],
                      'extra': {'persistent': True, 'marker': {'flags': 3, 'name': 'Test Cove', 'type': 1}}}])['made'][0]
q = gd.key(next(f for f, (i, r) in gd.forms.items() if r.tag == 'QUST' and gd.edid(f) == 'VMQ01'))
SPEC = {'readers': ['zm_yunyang', 'zf_xiaoxiao'], 'jingles': ['P', 'Q', 'S'], 'every': 3, 'on_air': True, 'pace': 0.9,
        'openings': [('Hǎixīn Dòngtài, xiànzài bōbào xīnwén.', 'Here is the news.')],
        'closings': [('Yǐshàng shì xīnwén.', 'That is the news.'), ('Xīnwén bōbào wánbì.', 'The news is over.')],
        'items': [('Yì míng lǚrén dào le.', 'A traveller has arrived.', [{'kind': 'done', 'quest': q}], 2),
                  ('Tèsī wān yǒu huǒ.', 'There is a fire at Test Cove.', [{'kind': 'found', 'marker': mk}], 1)]}
out = radionews.build(gd, pr, edit, key, SPEC)
news = radionews.news_of(gd, pr, quest)
check('two items, %d copies each: %d news lines' % (radionews.PER_ITEM, len(news)), len(news) == 2 * radionews.PER_ITEM)
names = [n for _k, n, _i in radiotalk.script_vars(pr, quest)]
check('the script: the songs\' three, iSince, iNewsReady, a count per item', names == ['iLastSong1', 'iLastSong2', 'iLastSong3', 'iSince', 'iNewsReady', 'iHeard1', 'iHeard2'])
src = next(bytes.fromhex(s['value']).decode('cp1252') for s in pr.records[recordio.field(pr.records[quest], 'SCRI')]['subs'] if s['tag'] == 'SCTX')
check('its GameMode block keeps iNewsReady from each item\'s facts and count',
      'if GetQuestCompleted VMQ01 == 1 && iHeard1 < 2' in src and 'FOLabMarkerTestCove.GetMapMarkerVisible == 1 && iHeard2 < 1' in src)
sc = pr.records[recordio.field(pr.records[quest], 'SCRI')]
scro = [s['value'] for s in sc['subs'] if s['tag'] == 'SCRO']
check('compiled, naming the game\'s quest and the marker\'s own ref', set(scro) == {q, mk})
check('the marker got the editor ID the script names it by', pr.cells[cell]['refs'][mk].get('edid') == 'FOLabMarkerTestCove')
gate = radiotalk.gate_of(pr, quest)
check('the gate knows the ready flag', gate and gate['every'] == 3 and gate.get('ready') == 5)
ok = True
for t in st['tracks']:
    c = qr.info_plain(pr.records[t['key']])['conditions']
    ok = ok and len(c) == 5 and c[3]['op'] == '<' and c[3]['or'] and c[4]['p2'] == 5 and c[4]['value'] == 0.0 and not c[4]['or']
check('songs play while iSince < 3 OR iNewsReady == 0: never silent for want of news', ok)
l = qr.info_plain(pr.records[news[0]['key']])
r1 = l['responses'][0]
check('a break is ONE response (the radio plays only the first): opening, item, closing in plain pinyin, with tones for the voice, English beside',
      len(l['responses']) == 1 and r1['text'] == 'Haixin Dongtai, xianzai bobao xinwen. Yi ming lüren dao le. ' + r1['text'].split('le. ')[1]
      and 'Yi4 ming2 lü3ren2 dao4 le5.' in r1['notes'] and r1['notes'].startswith('zh:') and 'A traveller has arrived.' in r1['edits'])
c = l['conditions']
check('it waits for iSince >= 3, iNewsReady == 1, the item\'s fact, its count',
      [(x['op'], x['p2'] if x['fn'] == 79 else x['fn']) for x in c] == [('>=', 4), ('=', 5), ('=', 546), ('<', 6)])
check('its result script resets iSince and counts the item', 'iSince to 0' in l['begin']['source'] and 'iHeard1 to' in l['begin']['source'])
import api_voices
plan = api_voices.load(pr)['npc'][key]['news']['lines']
check('one reader a whole break, both readers across the breaks, a jingle each',
      len(plan) == 8 and all(len(p['readers']) == 1 and len(p['parts']) == 3 and p['jingle'] in 'PQS' for p in plan.values())
      and len({r for p in plan.values() for r in p['readers']}) == 2)

# again: replaces, doesn't add
radionews.build(gd, pr, edit, key, SPEC)
check('building it again replaces the newscast', len(radionews.news_of(gd, pr, quest)) == 8 and len(radiotalk.script_vars(pr, quest)) == 7)

# written and read back
path = pr.plugin_path()
espwrite.write(gd, pr, path)
p = tes4.PluginFile(path)
recs = {rec.formid: (rec, list(tes4.iter_subrecords(p.data(rec))), pth) for rec, pth in p.walk()}
infos = [(f, s) for f, (r, s, pth) in recs.items() if r.tag == 'INFO']
check('written: 4 songs and 8 news lines', len(infos) == 12)
mrefs = [f for f, (r, s, pth) in recs.items() if r.tag == 'REFR' and dict(s).get('EDID') == b'FOLabMarkerTestCove\0']
scpt = next(s for f, (r, s, pth) in recs.items() if r.tag == 'SCPT')
scro = [struct.unpack('<I', d)[0] for t, d in scpt if t == 'SCRO']
check('the script written names the marker ref, which is written with its editor ID', len(mrefs) == 1 and mrefs[0] in scro)

# voiced: one line, jingle first
k1 = news[0]['key']
import library
got = radionews.voice(gd, pr, key, only=[radionews.news_of(gd, pr, quest)[0]['key']])
import soundfile
first = soundfile.info(os.path.join(library.assets_dir(pr), got[0][0] + '.ogg'))
check('voiced: one file, the jingle then the three parts (%.1f s)' % first.duration,
      len(got) == 1 and first.duration > 10 and all(os.path.isfile(os.path.join(library.assets_dir(pr), g + '.lip')) for g, _s in got))
# an English station with a host and everyday bits
radiotalk.set_host(pr, key, radiotalk.HOSTS['atoll'])
EN = {'lang': 'en', 'readers': ['host'], 'every': 3,
      'openings': [('Still here, still pouring.', ''), ('Evening, sleepyheads.', '')],
      'closings': [('Back to the records.', '')],
      'items': [('A traveller came in.', '', [{'kind': 'done', 'quest': q}], 2),
                ('The waves are good today.', '', [], 0, 2), ('Nothing new from the wall.', '', [], 0, 2)]}
radionews.build(gd, pr, edit, key, EN)
news = radionews.news_of(gd, pr, quest)
check('English: %d lines (4 for the news, 2 for each everyday bit)' % len(news), len(news) == 8)
l = qr.info_plain(pr.records[news[-1]['key']])
check('an English break: opening, the bit, the closing, as written, nothing in the notes',
      len(l['responses']) == 1 and l['responses'][0]['text'].endswith('Nothing new from the wall. Back to the records.') and not l['responses'][0]['notes'])
src = next(bytes.fromhex(x['value']).decode('cp1252') for x in pr.records[recordio.field(pr.records[quest], 'SCRI')]['subs'] if x['tag'] == 'SCTX')
body = src.split('begin GameMode')[1].replace('\r\n', '\n')
check('everyday bits set iNewsReady to 1 with no condition, so the host talks every few songs',
      '\n\tset iNewsReady to 1\n\tset iNewsReady to 1\n' in body)
plan = api_voices.load(pr)['npc'][key]['news']['lines']
check('every part is read by the host', all(p['readers'] == ['host'] and p['jingle'] is None for p in plan.values()))
radio.remove_station(gd, pr, edit, key)
check('removing the station takes the newscast too', not [r for r in pr.records.values() if r['type'] == 'INFO'])
