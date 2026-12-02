"""No Mojave goods in Waikiki's containers (the user, 26 Nov 2026: "no Mojave stuff"; the Workshop's list: Gomorrah Bar Stock,
Chet Inventory, Gun Runner HQ Inventory, the Sunset Sarsaparilla crates). One Undo, "Island stock":

- **Vendor chests** (`TRADES`, by the chest's editor ID): every entry whose item is, or whose levelled list reaches, a
  Mojave thing (`mojave`: Sunset Sarsaparilla, NCR, Legion, Brotherhood, the casinos and towns, White Glove, caravan cards,
  Gun Runners...) is taken out, and the trader's island stock put in by what they sell: food and drink (pearllife's bar
  stock and more), the island's guns and clubs and their ammo, its clothes and hats, kala. The chest is named for its trade.
  Chests of the island already (the Huáng's, the Pearl's bar) are only swept.
- **Drink crates**: every Sunset Sarsaparilla crate placed (the game's and the mod's copies; its model has the brand on it)
  swapped for `DRINK_CRATE`, a record of the mod's own on the Lonesome Road crate (closed, plain) holding island drinks.
- **Other Mojave containers placed** (Boomer, Crimson Caravan, Nellis, the Kings...): swapped like for like for the game's
  plain container on the same model (`plain_twin`).
- **Every other container and levelled list of the mod's own**: Mojave items swapped like for like (`LIKE`), or taken out.

    plan(gd, pr)   {'ops', 'rows', 'report'}: nothing applied
"""
import collections
import copy
import re

import recordio

LABEL = 'Island stock'
# names that mean the Mojave (a thing's name, whole words) and editor ID parts that do (case kept: NCR, BoS...)
FULL_WORDS = re.compile(r'\b(sunset|sarsaparilla|ncr|legion|legionary|brotherhood|caesar|vegas|mojave|primm|goodsprings|novac|'
                        r'freeside|nellis|hoover|great khans?|powder gang(er)?|gomorrah|ultra-luxe|lucky 38|white glove|'
                        r'caravan card|crimson|kings|boomers?|followers|securitron|mr\.? house|bitter springs|red rock|'
                        r'gun runners?|chet|trudy|westside|camp mccarran|camp golf|cottonwood|searchlight|nipton)\b', re.I)
EDID_PARTS = re.compile(r'NCR|Legion|Brotherhood|BoS(?![a-z])|Sarsaparilla|Sunset|Caesar|Vegas|Mojave|Gomorrah|Primm|Novac|'
                        r'Freeside|Nellis|Hoover|GreatKhan|Khan(?![a-z])|PowderGang|UltraLuxe|Lucky38|WhiteGlove|Caravan|'
                        r'Crimson|Kings(?![a-z])|Boomer|Followers|Securitron|GunRunner|BitterSprings|RedRock|McCarran|'
                        r'Cottonwood|Searchlight|Nipton|SSCrate|Chet|Trudy')
NOT_MOJAVE = re.compile(r'^Caps\d|^Vendor(Caps|Stimpaks|Crafting|Chems|Doctor|Jar|Box)|^Loot(Chems|AmmoBox)|^Ammo|^Box|^Cond|'
                        r'^Weap(NV)?(10mm|9mm|Machete|Knife|Shotgun|Hunting|Varmint)', re.I)    # (plain goods whatever their lists' names)

# the traders: chest editor ID -> (trade, its chest's name)
TRADES = {
    'FOLabWaikikiGrocerChest': ('grocer', "Grocer's Stock"),
    'FOLabWaikikiGunsmithChest': ('gunsmith', "Gunsmith's Stock"),
    'FOLabPirateTraderMarinaChest': ('pirates', "Pirate Trader's Stock"),
    'FOLabWaikikiTraderChest': ('general', "Trader's Stock"),
    'FOLabPowerTraderTheTanksChest': ('general', "Trader's Stock"),
    'FOLabPowerTraderTheHoldoutsChest': ('general', "Trader's Stock"),
    'FOLabPowerTraderLoaGateChest': ('general', "Trader's Stock"),
    'FOLabPirateTraderKahalaChest': ('pirates', "Pirate Trader's Stock"),
    'FOLabWaikikiDoctorChest': ('doctor', "Doctor's Stock"),
    'FOLabTanStoreChest': ('island', "Store Stock"),
    'FOLabHuangTraderKailuaChest': ('island', "Trader's Stock"),
    'FOLabPearlBarChest': ('grocer', "Bar Stock"),       # (pearlrestock, when it runs, sets the bar's stock whole)
}
FOOD = [('FOLabItemCoconut', 4), ('FOLabItemPineapple', 3), ('FOLabGrilledReefFish', 4), ('FOLabRawReefFish', 3),
        ('FOLabSharkMeat', 2), ('FOLabRadHoney', 1), ('FOLabFishMaizeStew', 2), ('FOLabLuauPlate', 1), ('NVFreshMaize', 4),
        ('WaterPurified', 6), ('Beer', 4), ('Whiskey', 1)]
CLOTHES = [('FOLabHawaiianShirtBlue', 1), ('FOLabHawaiianShirtRed', 1), ('FOLabHawaiianShirtCream', 1), ('FOLabBoardShortsBlue', 1),
           ('FOLabBoardShortsRed', 1), ('FOLabHawaiianShirtKhakiCream', 1), ('FOLabHawaiianShirtDenimBlue', 1), ('FOLabBoater', 1),
           ('FOLabLauhala', 1)]
STOCK = {
    'grocer': FOOD + [('Caps90', 2)],
    'gunsmith': [('FOLabGunsIsland', 2), ('FOLabGunsIslandAmmo', 4), ('FOLabClubsCourt', 2)],
    'pirates': [('FOLabGunsIsland', 1), ('FOLabGunsIslandAmmo', 3), ('FOLabClubsSpoils', 1), ('FOLabSalvageArmor', 1),
                ('FOLabItemCoconut', 2), ('FOLabSharkMeat', 2)],
    'general': CLOTHES + [('FOLabItemCoconut', 2), ('FOLabGrilledReefFish', 2), ('WaterPurified', 3), ('FOLabGunsIslandAmmo', 2)],
    'doctor': [('FOLabRadHoney', 2)],
    'island': [],
}
DRINK_CRATE = ('FOLabIslandDrinkCrate', 'Drink Crate', 'VLootFoodWoodenCrateGen02',
               [('FOLabItemCoconut', 3), ('FOLabItemPineapple', 1), ('WaterPurified', 3), ('Beer', 2)])
SS_CRATE = re.compile(r'SSCrate|Sarsaparilla', re.I)
# like for like, by what the item is: (record type, slot words) -> the island's
LIKE = {'ALCH': 'FOLabItemCoconut', 'WEAP': 'FOLabGunsIsland', 'AMMO': 'FOLabGunsIslandAmmo', 'MISC': 'FOLabItemGlassFloat',
        'BOOK': None, 'NOTE': None, 'KEYM': None}
LIKE_ARMO = [(re.compile(r'glasses|goggles', re.I), 'GlassesShades'), (re.compile(r'hat|helmet|beret|cap\b', re.I), 'FOLabBoater'),
             (re.compile(r'.', re.I), 'FOLabHawaiianShirtKhakiBlue')]


class Names:
    def __init__(self, gd, pr):
        self.gd, self.pr = gd, pr
        self.cache = {}
        self.mod_by_edid = {}
        for k, r in pr.records.items():
            e = recordio.field(r, 'EDID')
            if e:
                self.mod_by_edid[e] = k
        self.game_by_edid = None

    def of(self, key):
        """(editor ID, name, type) of a form key."""
        if key not in self.cache:
            if key.startswith('+'):
                r = self.pr.records.get(key) or {}
                self.cache[key] = (recordio.field(r, 'EDID') or '', recordio.field(r, 'FULL') or '', r.get('type'))
            else:
                try:
                    f = self.gd.from_key(key)
                    fl = self.gd.fields(f)
                    self.cache[key] = (self.gd.edid(f) or '', (fl.get('FULL') or b'').rstrip(b'\0').decode('latin-1'), self.gd.forms[f][1].tag)
                except (KeyError, ValueError, IndexError):
                    self.cache[key] = ('', '', None)
        return self.cache[key]

    def key(self, edid, tags=None):
        """A form key by editor ID: the mod's own first, then the game's (lowest file)."""
        for one in edid.split('|'):
            if one in self.mod_by_edid:
                return self.mod_by_edid[one]
            if self.game_by_edid is None:
                self.game_by_edid = {}
                for f, (_i, r) in self.gd.forms.items():
                    e = self.gd.edid(f)
                    if e and (e not in self.game_by_edid or f >> 24 < self.game_by_edid[e][0] >> 24):
                        self.game_by_edid[e] = (f, r.tag)
            got = self.game_by_edid.get(one)
            if got and (tags is None or got[1] in tags):
                return self.gd.key(got[0])
        return None


def mojave(N, key):
    e, full, _t = N.of(key)
    if NOT_MOJAVE.search(e or ''):
        return False
    return bool(EDID_PARTS.search(e or '') or FULL_WORDS.search(full or ''))


def _entries(rec):
    """[(index in subs, item key)] of a CONT's CNTO or a LVLI's LVLO entries."""
    out = []
    for i, s in enumerate(rec.get('subs', ())):
        if s['tag'] in ('CNTO', 'LVLO'):
            for f in s.get('fields', ()):
                if f.get('code') == 'F':
                    out.append((i, f['value']))
    return out


def reaches_mojave(N, key, seen=None, depth=0):
    """Is this item Mojave, or does its levelled list reach one?"""
    seen = seen if seen is not None else {}
    if key in seen:
        return seen[key]
    seen[key] = False
    bad = mojave(N, key)
    _e, _f, t = N.of(key)
    if not bad and t == 'LVLI' and depth < 8:
        rec = N.pr.records.get(key) if key.startswith('+') else recordio.load(N.gd, N.gd.from_key(key))
        bad = any(reaches_mojave(N, k, seen, depth + 1) for _i, k in _entries(rec or {}))
    seen[key] = bad
    return bad


def _cnto(template, key, count):
    s = copy.deepcopy(template)
    for f in s['fields']:
        if f.get('name') == 'Item':
            f['value'] = key
        elif f.get('name') == 'Count':
            f['value'] = count
    return s


def _drop_entries(rec, idxs):
    """Take out entries (and a COED right after each)."""
    drop = set(idxs)
    for i in idxs:
        if i + 1 < len(rec['subs']) and rec['subs'][i + 1]['tag'] == 'COED':
            drop.add(i + 1)
    rec['subs'] = [s for i, s in enumerate(rec['subs']) if i not in drop]


def plain_twin(N, key):
    """The game's container on the same model as `key` whose name says nothing of the Mojave (a VLoot one first)."""
    gd = N.gd
    f = gd.from_key(key)
    m = (gd.fields(f).get('MODL') or b'').rstrip(b'\0').lower()
    best = None
    for g, (_i, r) in gd.forms.items():
        if r.tag != 'CONT' or g == f:
            continue
        if (gd.fields(g).get('MODL') or b'').rstrip(b'\0').lower() != m:
            continue
        k = gd.key(g)
        if mojave(N, k):
            continue
        e = gd.edid(g) or ''
        if re.search(r'quest|empty|vendor|test|unique|ms\d|vms|vfs', e, re.I):
            continue
        score = (not e.startswith('VLoot'), g >> 24, len(e))
        if best is None or score < best[0]:
            best = (score, k)
    return best[1] if best else None


def plan(gd, pr):
    N = Names(gd, pr)
    ops, rows = [], []
    rep = collections.Counter()
    # 1. the vendor chests
    for edid, (trade, title) in TRADES.items():
        k = N.mod_by_edid.get(edid)
        if not k:
            rep['chest not in the mod: ' + edid] += 1
            continue
        rec = copy.deepcopy(pr.records[k])
        ents = _entries(rec)
        bad = [(i, it) for i, it in ents if reaches_mojave(N, it)]
        template = next((rec['subs'][i] for i, _it in ents), None)
        _drop_entries(rec, [i for i, _it in bad])
        added = []
        if template is None:
            f = recordio.load(gd, gd.from_key(N.key('Footlocker01HouseholdNV')))
            template = next(s for s in f['subs'] if s['tag'] == 'CNTO')
        have = {it for _i, it in _entries(rec)}
        at = max([i for i, s in enumerate(rec['subs']) if s['tag'] in ('CNTO', 'COED')] or
                 [max(i for i, s in enumerate(rec['subs']) if s['tag'] in ('EDID', 'OBND', 'FULL', 'MODL', 'MODT', 'SCRI'))]) + 1
        for e, n in STOCK[trade]:
            ik = N.key(e)
            if ik is None:
                rep['no record ' + e] += 1
                continue
            if ik in have:
                continue
            rec['subs'].insert(at, _cnto(template, ik, n))
            at += 1
            added.append(e)
        old = recordio.field(rec, 'FULL') or ''
        if FULL_WORDS.search(old) or old.endswith('Inventory') or old in ('{}', ''):
            recordio.set_field(rec, 'FULL', title)
        ops.append({'op': 'record', 'key': k, 'record': rec})
        rows.append({'chest': edid, 'trade': trade, 'was': old, 'now': recordio.field(rec, 'FULL'),
                     'out': [N.of(it)[0] for _i, it in bad], 'in': added})
        rep['chests'] += 1
        rep['entries out'] += len(bad)
        rep['entries in'] += len(added)
    # 2. the drink crate, and every Sunset Sarsaparilla crate placed swapped for it
    name, title, src, goods = DRINK_CRATE
    crate = recordio.load(gd, gd.from_key(N.key(src)))
    crate['src'] = ''
    template = next((s for s in crate['subs'] if s['tag'] == 'CNTO'), None) or next(
        s for s in recordio.load(gd, gd.from_key(N.key('Footlocker01HouseholdNV')))['subs'] if s['tag'] == 'CNTO')
    crate['subs'] = [s for s in crate['subs'] if s['tag'] not in ('CNTO', 'COED')]
    recordio.set_field(crate, 'EDID', name)
    recordio.set_field(crate, 'FULL', title)
    at = max(i for i, s in enumerate(crate['subs']) if s['tag'] in ('EDID', 'OBND', 'FULL', 'MODL', 'MODT', 'SCRI')) + 1
    for e, n in goods:
        crate['subs'].insert(at, _cnto(template, N.key(e), n))
        at += 1
    ops.insert(0, {'op': 'record_new', 'record': crate, 'name': name})
    twins = {}
    swaps = collections.Counter()
    placed = _placed(gd, pr)
    for ck, rk, base in placed:
        e, full, t = N.of(base)
        if t != 'CONT':
            continue
        if SS_CRATE.search(e) or re.search(r'sarsaparilla', full, re.I):
            ops.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': '$' + name})
            swaps['drink crate for ' + e] += 1
            continue
        if base.startswith('+') or not mojave(N, base):
            continue
        if base not in twins:
            twins[base] = plain_twin(N, base)
        if twins[base]:
            ops.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': twins[base]})
            swaps['%s for %s' % (N.of(twins[base])[0], e)] += 1
        else:
            rep['no plain twin: ' + e] += 1
    # 3. the mod's other containers and levelled lists
    for k, r in pr.records.items():
        if r.get('type') not in ('CONT', 'LVLI') or recordio.field(r, 'EDID') in TRADES:
            continue
        ents = _entries(r)
        bad = [(i, it) for i, it in ents if mojave(N, it)]
        if not bad:
            continue
        rec = copy.deepcopy(r)
        for i, it in bad:
            _e, full, t = N.of(it)
            to = None
            if t == 'ARMO':
                for rx, cand in LIKE_ARMO:
                    if rx.search(full + ' ' + _e):
                        to = N.key(cand)
                        break
            elif LIKE.get(t):
                to = N.key(LIKE[t])
            for f in rec['subs'][i]['fields']:
                if f.get('code') == 'F':
                    if to:
                        f['value'] = to
            rows.append({'list': recordio.field(r, 'EDID'), 'item': _e, 'now': N.of(to)[0] if to else '(taken out)'})
        _drop_entries(rec, [i for i, it in bad if not N.of(it)[2] or (N.of(it)[2] not in ('ARMO',) and not LIKE.get(N.of(it)[2]))])
        ops.append({'op': 'record', 'key': k, 'record': rec})
        rep['own containers and lists mended'] += 1
    rep.update(swaps)
    rep['placed containers swapped'] = sum(swaps.values())
    return {'ops': ops, 'rows': rows, 'report': dict(rep)}


def _placed(gd, pr):
    """[(cell, ref, base)] of every container the mod leaves standing: its own refs everywhere, and the source plugin's
    outside (islandswap.where's way, for every base)."""
    out = []
    for ck, c in pr.cells.items():
        for rk, r in (c.get('refs') or {}).items():
            if r.get('base') and not r.get('removed') and rk.startswith('+'):
                out.append((ck, rk, r['base']))
    own = set()
    src = (pr.source_path() if getattr(pr, 'source', None) else '').replace('\\', '/').rsplit('/', 1)[-1].lower()
    for ck in list(pr.cells):
        if ck.startswith('+'):
            continue
        try:
            cid = gd.from_key(ck)
        except (KeyError, ValueError, IndexError):
            continue
        changed = (pr.cells.get(ck) or {}).get('refs') or {}
        for e in gd.refs(cid):
            rk = gd.key(e['ref'])
            if rk in changed and (changed[rk].get('removed') or changed[rk].get('base')):
                if changed[rk].get('base') and not changed[rk].get('removed'):
                    out.append((ck, rk, changed[rk]['base']))
                continue
            if not src or not rk.lower().startswith(src):
                continue
            out.append((ck, rk, gd.key(e['base'])))
    return out
