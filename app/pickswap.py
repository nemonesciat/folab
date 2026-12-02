"""The Mojave's pickable plants on the island made the island's (the Workshop for the user, 26 Nov 2026: "Mojave pickable
plants still stand on the island ... Propose a swap to island pickables ... or remove them").

osmdress's PLANTS sowed the game's harvestable plants (ACTI with the game's harvest script) and its crop statics all over
Waikiki's world. Each kind here (`PICK`) becomes an activator of the mod's own, a copy of the game's (same script: same ingredient and harvest), with an
island plant's model and an island name, and every ref of it swaps base; the kinds with no island likeness (`OUT`) become a
plain island plant that gives nothing; crop rows (`STATS`) become the island's. Maize is left everywhere: its rows stand
mostly round Kailua and Kane'ohe (245 of 377 rows by Kailua), which may be the Huáng's northern farms: the user decides.

`RENAME` (optional, `ops(rename=True)`): the ingredients the island's plants give renamed island-wise by an override of
the game's record (Honey Mesquite Pod is Kiawe Pod everywhere, recipes unchanged): that renames them in the Mojave too, so it's
the user's choice.

Left as they are, all grown in Hawai'i: prickly pear (panini), agave (century plant), honey mesquite trees (kiawe), aloe,
sacred datura, and the cave fungus and fungus stalks (Big MT's, not the Mojave's)."""
import collections
import math

TARO = 'folab\\island\\pick\\taro.nif'
TI = 'folab\\island\\pick\\ti.nif'
# game harvest activator editor ID: (island model or None to keep the game's, name shown when you look at it)
PICK = {
    # (FOLab's taro and ti have no collision: an activator with none can't be aimed at, so these get copies of the plant
    # with a box round its foot, `PICK_MODELS`; same ingredients, so healing powder still works)
    'XanderRootPlant': (TARO, 'Taro'),
    'BrocFlowerPlant': (TI, 'Ti'),
    'MaizePickable': (TARO, 'Taro'),                          # (only off the Huáng's farmland)
    'HoneyMesquitePickable': (None, 'Kiawe'),                 # (Hawai'i's mesquite: the same tree; model kept)
    'JalapenoPickable': (None, 'Chili Pepper Bush'),          # (Hawaiian chili peppers grow wild; model kept)
}
# game editor ID: an island plant of the mod's (by editor ID) that gives nothing
OUT = {
    'CoyoteTobaccoPickable': 'FOLabJungleTiGreen',
    'BuffaloGourdPickable': 'FOLabJungleTaroSmall',
    'PintoPickable': 'FOLabJungleShrubLowA',
}
# crop statics: game editor ID: island plant of the mod's
STATS = {
    'SCOLcoyoteTobaccoRow3sm': 'FOLabJungleTiGreen',
    'MaizeHealthyPGroup1': 'FOLabJungleTaro',            # (only off the Huáng's farmland: a taro patch)
    'SCOLmaizeRow1b': 'FOLabJungleTaro',
    'SCOLmaizeRow2b': 'FOLabJungleTaro',
}
HUANG_KEEP = ('MaizePickable', 'MaizeHealthyPGroup1', 'SCOLmaizeRow1b', 'SCOLmaizeRow2b')
# the harvestable copies: model path under meshes: (FOLab piece drawn, box round its foot: half width, height)
PICK_MODELS = {TARO: ('taro', 24, 56), TI: ('ti_red', 20, 90)}
KAILUA_FARMS = (8192, 143360, 40960, 176128)     # x0, y0, x1, y1: the Huáng's northern farms round Kailua (the Workshop, 26 Nov)
FARM_REACH = 6000.0    # (not used: every maize in KAILUA_FARMS is kept, the Huáng farm there being wider than their buildings)
# the game's ingredient (ALCH editor ID): its island name (only with rename=True)
RENAME = {
    'HoneyMesquitePod': 'Kiawe Pod',
    'Jalapeno': 'Hawaiian Chili Pepper',
}


def _own(pr):
    import recordio
    return {recordio.field(r, 'EDID'): k for k, r in pr.records.items() if r.get('type') in ('STAT', 'FLOR', 'TREE')}


def _flor(gd, game_edid, model, name, box=None):
    import recordio
    rec = recordio.load(gd, _by_edid(gd, game_edid))
    rec['src'] = ''
    subs = []
    for s in rec['subs']:
        s = dict(s)
        if s['tag'] == 'MODT' and model:
            continue
        if s['tag'] == 'EDID':
            s['value'] = 'FOLabIsland' + game_edid
        elif s['tag'] == 'MODL' and model:
            s['value'] = model
        elif s['tag'] == 'FULL':
            s['value'] = name
        elif s['tag'] == 'OBND' and box and s.get('fields'):
            s['fields'] = [dict(f, value=int(round(v))) for f, v in zip(s['fields'], box)]
        subs.append(s)
    rec['subs'] = subs
    return rec


def _box_solid(half, h):
    """A box round a plant's foot, corners anticlockwise from outside, z up (nifmake's solids)."""
    pts = [(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0),
           (-half, -half, h), (half, -half, h), (half, half, h), (-half, half, h)]
    faces = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return {'points': pts, 'faces': faces, 'material': 'organic'}


def pick_model(model):
    """(bytes, box) of a harvestable copy of a FOLab plant: the plant as modelsets draws it, with a box round its foot that
    the game aims at and the player only brushes (the game's own harvest plants carry one)."""
    import modelmake
    import modelsets
    import nifmake
    piece, half, h = PICK_MODELS[model]
    modelsets._all_sets()
    desc = modelsets.PIECES[piece]['describe']()
    made = modelmake.make(desc)
    solid = _box_solid(half, h)
    data = nifmake.build(desc['name'], made['shapes'], [solid])
    box = [min(made['box'][0], -half), min(made['box'][1], -half), 0, max(made['box'][3], half), max(made['box'][4], half),
           max(made['box'][5], h)]
    return data, box


def write_models(pr):
    """The harvestable copies into the mod's own files (only what differs). {model: box}"""
    import os
    import library
    root = library.assets_dir(pr)
    out = {}
    for model in PICK_MODELS:
        data, box = pick_model(model)
        rel = 'meshes\\' + model
        full = os.path.join(root, rel)
        if not os.path.isfile(full) or open(full, 'rb').read() != data:
            library._put(root, rel, data)
        out[model] = box
    return out


def _settlers(gd, pr):
    """Where the Huáng's buildings stand (settlerset's pieces), any world: [(x, y)]."""
    import recordio
    keys = {k for k, r in pr.records.items() if (recordio.field(r, 'EDID') or '').startswith(('FOLabSettler', 'FOLabHuang'))}
    return [(r['p'][0], r['p'][1]) for c in pr.cells.values() for r in c.get('refs', {}).values()
            if r.get('base') in keys and r.get('p') and not r.get('removed')]


_INDEX = {}


def _by_edid(gd, edid):
    if not _INDEX:
        for fid, (_p, r) in gd.forms.items():
            if r.tag in ('ACTI', 'FLOR', 'TREE', 'ALCH', 'INGR', 'STAT', 'SCOL'):
                _INDEX.setdefault(gd.edid(fid), fid)
    return _INDEX[edid]


def huang_farm(land, settlers, x, y):
    """Maize stays here: the Huáng's land (huangland.Land.inside), or near their buildings by Kailua (`KAILUA_FARMS`)."""
    if land is not None and land.inside(x, y):
        return True
    x0, y0, x1, y1 = KAILUA_FARMS
    return x0 <= x <= x1 and y0 <= y <= y1          # (all of it: the Huáng farm round Kailua; settlers is kept for later)


def ops(gd, pr, world=None, rename=False, write_files=True):
    """(ops, report): records first, then a 'swap' a ref. report: {'by_kind': {editor ID: [swapped, kept on Huáng
    farmland]}}. Writes the harvestable copies' models among the mod's files first unless write_files is False."""
    import islandswap
    import huangland
    want = {e: e for e in list(PICK) + list(OUT) + list(STATS)}
    found = islandswap.where(gd, pr, want=want)
    try:
        land = huangland.Land(gd, pr, world)
    except Exception:
        land = None
    settlers = _settlers(gd, pr)
    boxes = write_models(pr) if write_files else {m: None for m in PICK_MODELS}
    own = _own(pr)
    out, made = [], {}
    rep = collections.defaultdict(lambda: [0, 0])
    for ck, rk, p, e, _w in found:
        if e in HUANG_KEEP and huang_farm(land, settlers, p[0], p[1]):
            rep[e][1] += 1
            continue
        if e in PICK:
            if e not in made:
                model, name = PICK[e]
                made[e] = '$island_' + e
                out.append({'op': 'record_new', 'record': _flor(gd, e, model, name, boxes.get(model)), 'name': 'island_' + e})
            base = made[e]
        else:
            target = OUT.get(e) or STATS[e]
            if target not in own:
                raise ValueError('the mod has no %s' % target)
            base = own[target]
        out.append({'op': 'swap', 'cell': ck, 'ref': rk, 'base': base})
        rep[e][0] += 1
    renamed = []
    if rename:
        import recordio
        for e, name in RENAME.items():
            fid = _by_edid(gd, e)
            rec = recordio.load(gd, fid)
            for s in rec['subs']:
                if s['tag'] == 'FULL':
                    s['value'] = name
            out.append({'op': 'record', 'key': gd.key(fid), 'record': rec})
            renamed.append(e)
    return out, {'by_kind': dict(rep), 'records': len(made), 'refs': sum(v[0] for v in rep.values()),
                 'kept_huang': sum(v[1] for v in rep.values()), 'renamed': renamed}
