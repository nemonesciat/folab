"""Kahuna Palms' feral ghouls dressed as the hotel's old guests and staff (the user, 24 Nov 2026: "Ferals, make them wear
hawaiians and stuff"; ghoultower.py, docs/waikiki-ghoul-tower.md).

A feral ghoul is a creature: it can't put anything on. What it wears is part of its body model, the CREA's model list
(NIFZ, beside the ghouls' skeleton in meshes\\creatures\\ghoul\\): the game's own dressed ferals are the same skinned body
with clothes in the mesh (ghoulvariant.nif's torn shirt on GhoulShirt.dds, holes by its alpha; jumpsuitferalghoul.nif in
the RobCo jumpsuit; securityferalghoul.nif). So a look here is one of those bodies retextured (nifwrite: texture paths
only, every other byte the game's), nothing joined or cut, which is what crashed nv-rs on 21 Nov:

    guest_<print>   ghoulvariant.nif, its torn shirt printed with FOLab's hibiscus (`PRINTS`, garmentprint.printed,
                    worn: stains and fading show through), the tears kept (the picture's own alpha, cut as the game's)
    staff           jumpsuitferalghoul.nif, the jumpsuit dyed the hotel staff's cream (`STAFF`), its RobCo letters gone

Each look a ghoul wears is a CREA of the mod's own (a copy of its kind with NIFZ the look's model: `dress_ops`), so the
quest still counts each floor's dead by base (ghoultower.script_source, compiled again by `quest_again`). Glowing ones
and reavers keep their own bodies. numpy and PIL (garmentprint): run from the developer's Python, DEV_ONLY in packaging.

    make(gd, pr)                    every look's pictures and models into the mod's own files: {look: model name}
    check(gd, pr, models)           each model as the game draws it (outfitjoin.empty_parts, nifwrite.prove): [] is good
    dress_ops(gd, pr, models, seed) the tower's ghouls re-based onto dressed copies of their kinds, and the quest script
                                    compiled again with the new counts: (ops, report)"""
import collections
import json
import struct
import random

import recordio

B = chr(92)
GHOUL = 'meshes' + B + 'creatures' + B + 'ghoul' + B
SHIRT_BODY, SHIRT_PIC = 'ghoulvariant.nif', 'textures' + B + 'creatures' + B + 'ghoulferal' + B + 'GhoulShirt.dds'
# (the staff: the security feral, sleeves and trousers whole; the jumpsuit feral's arms and neck are raw skin and, in cream,
# read as a man in his underwear: the user, 24 Nov 2026, "this one looks wrong")
STAFF_BODY, STAFF_PIC = 'securityferalghoul.nif', 'textures' + B + 'armor' + B + 'vaultsecurity' + B + 'outfitm.dds'
OUT_PIC = 'textures' + B + 'folab' + B + 'ghouls' + B
# (ground, flower, leaf): peopledress's surfers' three and two more for the hotel's guests
PRINTS = {'red': ((200, 60, 50), (250, 240, 225), (40, 110, 70)), 'blue': ((30, 70, 140), (225, 60, 70), (40, 120, 80)),
          'cream': ((235, 225, 200), (220, 90, 60), (60, 120, 90)), 'yellow': ((226, 182, 60), (196, 50, 60), (50, 110, 70)),
          'teal': ((30, 120, 120), (245, 200, 120), (30, 80, 60))}
STAFF = (122, 34, 40)                   # (the staff's maroon, before the grime: sleeves and trousers; the vest stays black, the collar gold)
LOGO = (115, 160, 250, 280)             # (the vault's number on the vest's front, in its 1024 picture)
LOGO_FROM = (255, 160)                  # (plain vest beside it, laid over the number)
CUT = 128                               # (the shirt's tears: drawn where alpha is at least this, as the game's)
STAFF_SHARE = 0.25                      # (a quarter of the dressed ghouls are staff, the rest guests)
DRESSED = ('Tier1', 'Tier2')            # (kinds that are dressed: the plain ferals; glowing ones and reavers keep theirs)


def _pic(gd, rel):
    import dds
    from PIL import Image
    w, h, rgba = dds.decode(gd.read_file(rel), 4096)[:3]
    return Image.frombytes('RGBA', (w, h), bytes(rgba))


def shirt_picture(gd, style, seed=1):
    """The torn shirt printed: RGBA, the tears (alpha) as the game's."""
    import garmentprint
    from PIL import Image
    base = _pic(gd, SHIRT_PIC)
    rgb, alpha = base.convert('RGB'), base.getchannel('A')
    mask = Image.new('L', base.size, 255)
    out = garmentprint.printed(rgb, mask, style, worn=True, seed=seed).convert('RGBA')
    out.putalpha(alpha)
    return out


def staff_picture(gd):
    """The security feral's outfit as the hotel's staff uniform: the blue sleeves and trousers dyed maroon (their own
    light and grime kept), the black vest and gold collar as they were, the vault's number painted over with plain vest."""
    import numpy as np
    from PIL import Image
    base = _pic(gd, STAFF_PIC)
    rgb = base.convert('RGB')
    k = rgb.size[0] / 1024.0
    x0, y0, x1, y1 = [int(v * k) for v in LOGO]
    fx, fy = [int(v * k) for v in LOGO_FROM]
    rgb.paste(rgb.crop((fx, fy, fx + x1 - x0, fy + y1 - y0)), (x0, y0))
    a = np.asarray(rgb, dtype=np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    cloth = (b > r + 18) & (b > g + 4)                       # (the blue cloth; the black vest, the gold collar and red stitching aren't)
    lum = a.max(axis=2, keepdims=True) / 110.0
    dyed = np.clip(np.array(STAFF, dtype=np.float32) * np.clip(lum, 0.3, 1.5), 0, 255)
    a = np.where(cloth[..., None], dyed, a)
    out = Image.fromarray(a.astype(np.uint8), 'RGB').convert('RGBA')
    out.putalpha(base.getchannel('A'))
    return out


def make(gd, pr):
    """Every look's picture and model into the mod's own files (written afresh each time). {look: model file name, as
    NIFZ names it (beside the skeleton)}."""
    import dds
    import library
    import nifwrite
    root = library.assets_dir(pr)
    out = {}
    jobs = [('guest_' + k, SHIRT_BODY, SHIRT_PIC, shirt_picture(gd, v, seed=n + 1)) for n, (k, v) in enumerate(sorted(PRINTS.items()))]
    jobs.append(('staff', STAFF_BODY, STAFF_PIC, staff_picture(gd)))
    for look, body, pic, im in jobs:
        rel_pic = OUT_PIC + 'ghoul_%s.dds' % look
        cut = CUT if look.startswith('guest') else None
        library._put(root, rel_pic, dds.compress(dds.encode(im.size[0], im.size[1], im.tobytes(), cut=cut)))
        data = gd.read_file(GHOUL + body)
        changes = {pic: rel_pic}
        wrong = nifwrite.prove(data, changes)
        if wrong:
            raise ValueError('%s: %s' % (look, '; '.join(wrong)))
        name = 'folab_ghoul_%s.nif' % look
        library._put(root, GHOUL + name, nifwrite.retexture(data, changes))
        out[look] = name
    return out


def check(gd, pr, models):
    """Each dressed model as the game draws it: [] when every one is whole (outfitjoin.empty_parts: no shape with nothing
    to draw, no block nothing holds, skinned shapes flagged skinned) and only its texture paths differ from the game's."""
    import os
    import library
    import nifwrite
    import outfitjoin
    root = library.assets_dir(pr)
    bad = []
    for look, name in models.items():
        data = open(os.path.join(root, GHOUL + name), 'rb').read()
        body = SHIRT_BODY if look.startswith('guest') else STAFF_BODY
        game = gd.read_file(GHOUL + body)
        for what in outfitjoin.empty_parts(data):
            bad.append((look, what))
        pic = SHIRT_PIC if look.startswith('guest') else STAFF_PIC
        want = [OUT_PIC + 'ghoul_%s.dds' % look if p.lower() == pic.lower() else p for p in _paths(game)]
        if _paths(data) != want:
            bad.append((look, "its textures are not the game body's with the one picture changed"))
    return bad


def _paths(data):
    import nifwrite
    return [(t.get('path') if isinstance(t, dict) else t) for t in nifwrite.textures_in(data)]


def dress_ops(gd, pr, models, seed=1):
    """The tower's plain ferals (DRESSED kinds) each given a look, a CREA of the mod's own per kind and look (NIFZ its
    model), and the quest's script compiled again with each floor's bases and counts: (ops, report)."""
    import ghoultower as GT
    from activity import _Reserve
    rng = random.Random(seed * 53 + 1)
    res = _Reserve(pr)
    by_edid = {recordio.field(r, 'EDID'): k for k, r in pr.records.items() if r.get('type') == 'CREA'}
    looks = sorted(models)
    guests = [l for l in looks if l.startswith('guest')]
    made, recs, ops, floors, counts = {}, {}, [], [], collections.Counter()
    for n, kinds in enumerate(GT.GHOULS):
        floor = collections.Counter()
        for game_edid, _c in kinds:
            name = GT.ghoul_name(n, game_edid)
            base = by_edid.get(name)
            if base is None:
                raise ValueError('the mod has no %s (the tower first)' % name)
            refs = [(ck, rk) for ck, c in pr.cells.items() for rk, r in c.get('refs', {}).items() if r.get('base') == base and not r.get('removed')]
            if not any(w in name for w in DRESSED):
                floor[name] += len(refs)
                continue
            for ck, rk in refs:
                look = 'staff' if rng.random() < STAFF_SHARE else rng.choice(guests)
                new = '%s%s' % (name, ''.join(p.capitalize() for p in look.split('_')))
                if new not in made:
                    rec = dict(pr.records[base], subs=[dict(s) for s in pr.records[base]['subs']], src='')
                    rec['subs'] = [s for s in rec['subs'] if s['tag'] != 'NIFT']
                    recordio.set_field(rec, 'EDID', new)
                    recordio.set_field(rec, 'NIFZ', models[look])
                    made[new] = res.add(rec)
                    recs[made[new]] = rec
                ops.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': made[new]})
                floor[new] += 1
                counts[look] += 1
        floors.append(sorted(floor.items()))
    q_ops, q_rep = quest_again(gd, pr, floors, recs)
    return res.ops + ops + q_ops, {'looks': dict(counts), 'records': len(made), 'floors': floors, 'script_bytes': q_rep}


def quest_again(gd, pr, floors, recs):
    """The quest's script compiled again for these floors (bases and counts), against the dressed records about to exist."""
    import api_scripts
    import ghoultower as GT
    key = next(k for k, r in pr.records.items() if r.get('type') == 'SCPT' and recordio.field(r, 'EDID') == GT.SCRIPT)
    import newgame
    extra = dict(recs)
    for ref_edid in (GT.WATCHMAN_REF, GT.MARKER_REF):
        for ck, c in pr.cells.items():
            for rk, r in c.get('refs', {}).items():
                if r.get('edid') == ref_edid:
                    extra[rk] = {'type': 'REFR', 'flags': newgame.PERSISTENT, 'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': ref_edid}]}
    sc = api_scripts.scripts()
    c = sc.compile(GT.script_source(floors), key, 'quest', extra)
    if not hasattr(c, 'subrecords'):
        raise ValueError('the quest script does not compile: %s' % (c,))
    return [{'op': 'record', 'key': key, 'record': sc._record_of(c, GT.SCRIPT)}], len(getattr(c, 'data', b'') or b'')


# ---------- every feral on the island (the user, 24 Nov 2026: "All ghouls around the island should be updated for this") ----------

PLAIN = ('feralghoul.nif', 'ghoulvariant.nif')     # (bodies that get dressed; glowing ones and reavers keep theirs)
USE_MODEL = 0x40                                   # (a creature's template flag: its body from its template)


def _form(gd, edid, tags=('CREA', 'LVLC')):
    for f, (_i, r) in gd.forms.items():
        if r.tag in tags and (f >> 24) == 0 and gd.edid(f) == edid:
            return f
    for f, (_i, r) in gd.forms.items():
        if r.tag in tags and gd.edid(f) == edid:
            return f
    return None


def _template_flags(rec):
    s = next((s for s in rec['subs'] if s['tag'] == 'ACBS'), None)
    f = next((f for f in (s or {}).get('fields', []) if f.get('name') == 'Template flags'), None)
    return f


class Wardrobe:
    """Dressed copies of the game's ferals and of the levelled lists they come from, made once each (records with keys
    taken as planned: `res.ops`). models: make()'s {look: model}."""

    def __init__(self, gd, pr, models, seed=1):
        from activity import _Reserve
        self.gd, self.pr, self.models = gd, pr, models
        self.res, self.recs, self.made = _Reserve(pr), {}, {}
        self.looks = sorted(models)
        self.rng = random.Random(seed * 71 + 5)
        self.taken = {(recordio.field(r, 'EDID') or '') for r in pr.records.values()}

    def _new(self, name, rec):
        if name in self.taken and name not in self.made:
            k = next(k for k, r in self.pr.records.items() if recordio.field(r, 'EDID') == name)
            self.made[name] = k
            return k
        if name not in self.made:
            rec = dict(rec, subs=[dict(s) for s in rec['subs']], src='')
            recordio.set_field(rec, 'EDID', name)
            self.made[name] = self.res.add(rec)
            self.recs[self.made[name]] = rec
        return self.made[name]

    def plain(self, f):
        """Is this creature a plain feral whose own body is drawn (one to dress)?"""
        fl = self.gd.fields(f)
        body = (fl.get('NIFZ', b'').split(b'\0')[0] or b'').decode('latin1').lower()
        tf = struct.unpack_from('<H', fl.get('ACBS', b''), 22)[0] if len(fl.get('ACBS', b'')) >= 24 else 0
        return body in PLAIN and not (fl.get('TPLT') and tf & USE_MODEL)

    def creature(self, f, look):
        """A dressed copy of a plain feral in this look."""
        name = 'FOLabDressed%s%s' % (self.gd.edid(f), ''.join(p.capitalize() for p in look.split('_')))
        if name in self.made:
            return self.made[name]
        rec = recordio.load(self.gd, f)
        rec['subs'] = [s for s in rec['subs'] if s['tag'] != 'NIFT']
        recordio.set_field(rec, 'NIFZ', self.models[look])
        return self._new(name, rec)

    def levelled(self, f):
        """A dressed copy of a levelled list: each plain feral in it once in every look at its level, lists within dressed
        too, anything else as it was."""
        name = 'FOLabDressed%s' % self.gd.edid(f)
        if name in self.made:
            return self.made[name]
        rec = recordio.load(self.gd, f)
        subs = []
        for s in rec['subs']:
            if s['tag'] != 'LVLO':
                subs.append(s)
                continue
            fld = {x.get('name'): x for x in s['fields']}
            target = self.gd.from_key(fld['Creature']['value'])
            tag = self.gd.forms[target][1].tag if target in self.gd.forms else None
            if tag == 'LVLC':
                subs.append(self._entry(s, self.levelled(target)))
            elif tag == 'CREA' and self.plain(target):
                subs += [self._entry(s, self.creature(target, look)) for look in self.looks]
            else:
                subs.append(s)
        rec['subs'] = subs
        return self._new(name, rec)

    @staticmethod
    def _entry(s, key):
        s = json.loads(json.dumps(s))
        next(x for x in s['fields'] if x.get('name') == 'Creature')['value'] = key
        return s

    def templated(self, f):
        """A dressed copy of a creature whose body comes from a levelled list: the same, its template the dressed list."""
        name = 'FOLabDressed%s' % self.gd.edid(f)
        if name in self.made:
            return self.made[name]
        rec = recordio.load(self.gd, f)
        tp = self.gd.from_key(recordio.field(rec, 'TPLT'))
        recordio.set_field(rec, 'TPLT', self.levelled(tp))
        rec['subs'] = [s for s in rec['subs'] if s['tag'] != 'NIFT']
        return self._new(name, rec)

    def base_for(self, f):
        """The dressed base a placed feral of this base becomes, or None (glowing ones, reavers, anything else)."""
        fl = self.gd.fields(f)
        tf = struct.unpack_from('<H', fl.get('ACBS', b''), 22)[0] if len(fl.get('ACBS', b'')) >= 24 else 0
        if fl.get('TPLT') and tf & USE_MODEL:
            tp = self.gd.to_global(self.gd.forms[f][0], struct.unpack('<I', fl['TPLT'])[0])
            if tp in self.gd.forms and self.gd.forms[tp][1].tag == 'LVLC':
                return self.templated(f)
            return None
        if self.plain(f):
            return self.creature(f, self.rng.choice(self.looks))
        return None


def ferals(gd, pr):
    """Every feral ghoul placed in the mod's worlds and places (its own plugin's and the mod's added), not the mod's own
    records: [(cell key, ref key, base form)]."""
    import os
    me = next(i for i, p in enumerate(gd.plugins) if os.path.normcase(p.path) == os.path.normcase(pr.source_path()))
    worlds = {w for w in gd.worlds() if (gd.forms.get(w, (None,))[0] == me) or (gd.edid(w) or '').startswith('FOLab')}
    cells = [c for c, w in gd.ext_cells.items() if w in worlds] + [c for c in gd.interiors if (c >> 24) == me]
    out, seen = [], set()

    def ok(f):
        if f is None or f not in gd.forms or gd.forms[f][1].tag not in ('CREA',):
            return False
        e = (gd.edid(f) or '').lower()
        return 'ghoul' in e and 'feral' in e or 'glowingone' in e
    for c in cells:
        ck = gd.key(c)
        over = pr.cells.get(ck, {}).get('refs', {})
        for r in gd.refs(c):
            rk = gd.key(r['ref'])
            seen.add(rk)
            ch = over.get(rk, {})
            if ch.get('removed'):
                continue
            b = ch.get('base') or (gd.key(r['base']) if r['base'] else None)
            if b and not b.startswith('+') and ok(gd.from_key(b)):
                out.append((ck, rk, gd.from_key(b)))
    for ck, cc in pr.cells.items():
        for rk, r in cc.get('refs', {}).items():
            b = r.get('base')
            if rk in seen or r.get('removed') or not b or b.startswith(('+', '$')):
                continue
            if ok(gd.from_key(b)):
                out.append((ck, rk, gd.from_key(b)))
    return out


def island_ops(gd, pr, models, seed=1):
    """Every feral on the island dressed (see `Wardrobe`): (ops, report). Kahuna Palms' are the mod's own already
    (dress_ops) and aren't touched here."""
    w = Wardrobe(gd, pr, models, seed)
    ops, rep = [], collections.Counter()
    for ck, rk, f in ferals(gd, pr):
        b = w.base_for(f)
        if b is None:
            rep['kept: ' + gd.edid(f)] += 1
            continue
        ops.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': b})
        rep['dressed: ' + gd.edid(f)] += 1
    return w.res.ops + ops, {'refs': dict(rep), 'records': len(w.recs), 'names': sorted(w.made)}
