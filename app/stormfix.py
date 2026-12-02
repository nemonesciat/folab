"""The hurricanes mended (the user, 23-25 Nov 2026: "just squall clouds and rain. our sideways rain never appears?"), for a
mod that has its storms already (stormsched.ops, stormafter.ops). One Undo.

- The rain on you: four persistent refs of the island world (stormsched.RAIN_REFS), off until the script wants them.
  The script had made its own by PlaceAtMe where the game began (Doc Mitchell's house, before the mod's own new game
  moved the player) and MoveTo never brought them out; a save from before has them switched off once (`ver`).
- The weathers made again (stormsched.WEATHERS): the storm and the peak plainly darker and closer than a squall, with
  Honest Hearts' storm clouds, faster clouds, no sun glare, more thunder.
- The peak lasts 6 hours (stormsched.BIG_STEPS; the frequency as before).
- The Storm Conch (`CONCH`): an aid item of the mod's own nobody sells, finds or carries; `player.additem` gives it (its
  form ID is in the report). Using it shows a menu (stormsched.CONCH_BUTTONS): a squall now, a big storm now, straight
  to the peak, clear the sky; it comes back to the inventory each time. The console does the same with
  `set FOLabStormQuest.force to 1` (squall), 2 (big storm), 3 (the peak), 4 (clear).

    ops(gd, pr, L=stormsched.REAL)    (ops, report): nothing applied"""
import json

import recordio
import stormsched as S

CONCH = 'FOLabStormConch'
CONCH_NAME = 'Storm Conch'
CONCH_EFFECT = 'FOLabStormConchEffect'
CONCH_SCRIPT = 'FOLabStormConchScript'
CONCH_FROM = 'NVVEFR01NCRGood2Radio'         # (the game's aid item whose effect is a script: the NCR emergency radio)
CONCH_EFFECT_FROM = 'NVVEFR01NCRRadioEffect'
CONCH_WORDS = 'You lift the conch and blow. Out over the water the sky listens. What should it do?'


def _sub(tag, label, kind, value):
    return {'tag': tag, 'label': label, 'kind': kind, 'value': value}


def menu_record():
    subs = [_sub('EDID', 'Editor ID', 'z', S.CONCH_MENU), _sub('DESC', 'Description', 'z', CONCH_WORDS),
            _sub('FULL', 'Name', 'z', CONCH_NAME), _sub('INAM', 'Icon', 'F', ''),
            {'tag': 'DNAM', 'label': 'Flags', 'kind': 'struct', 'fields': [{'name': 'Flags', 'code': 'I', 'value': 1}]}]
    subs += [_sub('ITXT', 'Button text', 'z', label) for label, _f in S.CONCH_BUTTONS]
    return {'type': 'MESG', 'flags': 0, 'src': '', 'subs': subs}


def effect_record(gd, script_key):
    rec = json.loads(json.dumps(recordio.load(gd, S._game_form(gd, 'MGEF', CONCH_EFFECT_FROM))))
    rec['src'] = ''
    rec['flags'] = 0
    for s in rec['subs']:
        if s['tag'] == 'EDID':
            s['value'] = CONCH_EFFECT
        elif s['tag'] == 'FULL':
            s['value'] = CONCH_NAME
        elif s['tag'] == 'DATA':
            for f in s['fields']:
                if f.get('name') == 'Associated item':
                    f['value'] = script_key
    return rec


def item_record(gd, effect_key):
    rec = json.loads(json.dumps(recordio.load(gd, S._game_form(gd, 'ALCH', CONCH_FROM))))
    rec['src'] = ''
    rec['flags'] = 0
    for s in rec['subs']:
        if s['tag'] == 'EDID':
            s['value'] = CONCH
        elif s['tag'] == 'FULL':
            s['value'] = CONCH_NAME
        elif s['tag'] == 'EFID':
            s['value'] = effect_key
        elif s['tag'] == 'ENIT':
            for f in s['fields']:
                if f.get('name') == 'Value':
                    f['value'] = 0
    return rec


def effect_source():
    return '\r\n'.join(['scn %s' % CONCH_SCRIPT, '', '; the Storm Conch (stormfix.py): the storm script shows its menu', '',
                        'begin ScriptEffectStart', '\tset FOLabStormQuest.conch to 1', '\tplayer.AddItem %s 1 1' % CONCH,
                        'end', ''])


def _ref_extra(pr, edids):
    """{key: a REFR as the compiler wants it} for refs placed in cells with these editor IDs (refs aren't records)."""
    out = {}
    for c in pr.cells.values():
        for rk, r in c.get('refs', {}).items():
            if r.get('edid') in edids:
                out[rk] = {'type': 'REFR', 'flags': 0x400, 'subs': [_sub('EDID', 'Editor ID', 'z', r['edid'])]}
    return out


def ops(gd, pr, L=None):
    import api_scripts
    import stormafter
    L = L or S.REAL
    edid = {recordio.field(r, 'EDID'): k for k, r in pr.records.items()}
    if 'FOLabStormScript' not in edid or 'FOLabStormQuest' not in edid:
        raise ValueError('the mod has no storms yet (stormsched.ops first)')
    if CONCH in edid:
        raise ValueError('the mod has the mended storms already (%s)' % CONCH)
    out = []
    # the weathers made again, in place
    for w in S.WEATHERS:
        out.append({'op': 'record', 'key': edid[w], 'record': S.weather_record(gd, w)})
    # the keys the adds and record_news below take, in order
    keys = stormafter.Keys(pr)
    rain_keys = [keys.take() for _v in S.RAIN_REFS]
    menu_key, script_key, effect_key, item_key = keys.take(), keys.take(), keys.take(), keys.take()
    acti = {kind: edid[e] for kind, e in S.ACTIVATORS.items() if kind in S.RAIN_REFS}
    rain_ops, extra = S.rain_ref_ops(gd, acti, rain_keys)
    out += rain_ops
    menu = menu_record()
    out.append({'op': 'record_new', 'record': menu})
    extra[menu_key] = menu
    # the storm script again: the rain refs, the 6-hour peak, the conch's menu and the console's force
    extra.update(_ref_extra(pr, {stormafter.PARENT, 'FOLabStormViewRain'}))
    has = {r.get('edid') for c in pr.cells.values() for r in c.get('refs', {}).values()}
    sc = api_scripts.scripts()
    text = S.script_source(L, view_parent='FOLabStormViewRain' if 'FOLabStormViewRain' in has else None,
                           wrack=stormafter.PARENT if stormafter.PARENT in has else None,
                           shelter=stormafter.FLAG if stormafter.FLAG in edid else None, rain_refs=True, conch=S.CONCH_MENU)
    c = sc.compile(text, edid['FOLabStormScript'], 'quest', extra)
    if not hasattr(c, 'subrecords'):
        raise ValueError('the storm script does not compile: %s' % (c,))
    storm = sc._record_of(c, 'FOLabStormScript')
    # the conch: its effect's script, the effect, the item
    item = item_record(gd, effect_key)
    extra2 = dict(extra, **{edid['FOLabStormScript']: storm, item_key: item})
    ce = sc.compile(effect_source(), script_key, 'effect', extra2)
    if not hasattr(ce, 'subrecords'):
        raise ValueError('the conch\'s script does not compile: %s' % (ce,))
    out.append({'op': 'record_new', 'record': sc._record_of(ce, CONCH_SCRIPT)})
    out.append({'op': 'record_new', 'record': effect_record(gd, script_key)})
    out.append({'op': 'record_new', 'record': item})
    out.append({'op': 'record', 'key': edid['FOLabStormScript'], 'record': storm})
    return out, {'rain refs': rain_keys, 'menu': menu_key, 'conch script': script_key, 'effect': effect_key, 'conch': item_key,
                 'script': edid['FOLabStormScript'], 'script_bytes': len(c.data), 'text': text}
