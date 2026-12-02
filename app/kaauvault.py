"""The Vault in Kaʻau Crater, inside: a generated layout over the game's vault kit, laid by kitplan and dressed by kitlife.

What the user decided (docs/waikiki-story-plan.md, 19 Nov 2026) and only that, unless `proposed` asks for more: the island's
one vault, still sealed and running on its own reactor (full power, comfort, security), the deepest thing in it; its
workshops keep the Pip-Boys working; it recharges power cells and pays in them, in medicine and in guns; its founding
families are an aristocracy, and its young grow up in comfort. Its experiment (the user, 25 Nov 2026, replacing the
cannibalism of earlier drafts): "the vault would threaten to catastrophically fail if they didn't sacrifice a person
periodically. First this began with servants, then unfavored vault dwellers were sacrificed, and eventually over time the
vault opened the doors to find people outside. They believe in old volcano gods or something after having to sacrifice
people for so long, it was ultimately part of the vault experiment all along. The vault's reactor could demand human
sacrifice and it became a ritual for them. They trade charged power or other supplies for a steady stream of sacrifices
that keep the reactor happy." A very high Science can end the programming (the quest for it is to come). The user's
answers of 22 Nov 2026 (docs/waikiki-decisions.md): a council of the founding families rules (the council chamber, its key
the Council Key); lit and clean (kitdress keeps a `kept` story's rooms free of rubble and anything dirty or broken); the way
in is the gear door and a back door off the settlers' cliff trail (`back`: a second way out of the place, from a room of
its own); servants remain (their quarters). The kitchens are an ordinary kitchen, and the cold store of the old story is
the holding cell, where the chosen wait. The offering hall by the reactor (FOLab's own goddess and altar, vaultshrine.py;
the reactor's terminals) is laid on the live Vault by tools/vault_sacrifice_into_waikiki.py, not by this layout.
docs/waikiki-vault-plan.md is the plan and its open questions.

    program(size, rng, proposed=False)      the rooms, as kitplan Specs (each with its own `name`)
    make(game, kits, size, seed, store, cache, survey, proposed=False)   a walked, dressed layout (kitplan.vault_place)
    ops(...)                                the same as changes for a mod (never applied here)

Each room keeps its own name (`o['name']`): kitlife lays scenes and finds by that name (STORY) before its furnishing
purpose, so a founders' suite is dressed as a bedroom of the rich and the feast hall as a dining hall."""
import kitlife
import kitplan as P

STORY_KEY = 'kaau'
# rooms: (name, furnished as, width, depth, wing, on the main route, decided or proposed); 'back' is the back door's room
ROOMS = [
    ('the door landing', 'entrance', (4, 5), (4, 4), None, True, 'decided'),
    ('the atrium', 'atrium', None, None, None, True, 'decided'),
    ("a founders' suite", 'quarters', (4, 5), (4, 4), 'families', False, 'decided'),
    ("the servants' quarters", 'quarters', (4, 5), (3, 4), 'servants', False, 'decided'),
    ('the schoolroom', 'classroom', (4, 5), (3, 4), 'families', False, 'decided'),
    ('the feast hall', 'mess', (6, 7), (5, 6), 'families', False, 'decided'),
    ('the kitchens', 'mess', (4, 6), (4, 5), 'kitchens', False, 'decided'),
    ('the holding cell', 'store', (4, 5), (3, 4), 'power', False, 'decided'),
    ('the Pip-Boy workshop', 'workroom', (4, 6), (4, 5), 'works', False, 'decided'),
    ('the cell charging room', 'workroom', (4, 5), (3, 4), 'power', False, 'decided'),
    ('the armoury', 'store', (3, 4), (3, 4), 'works', False, 'decided'),
    ('the clinic', 'clinic', (4, 5), (3, 4), 'works', False, 'decided'),
    ('the council chamber', 'office', (4, 5), (3, 4), 'council', False, 'decided'),
    ('the back door', 'entrance', (3, 4), (3, 3), None, False, 'back'),
    ('the reactor', 'reactor', (6, 8), (6, 7), 'power', False, 'decided'),
]
SUITES = 3              # (founders' suites at size 1; one more for every two of the dial)
SERVANTS = 1            # (servants' quarters at size 1; one more for every four of the dial: how many servants is open)
HELD = 1                # (holding cells at size 1; one more for every five of the dial)
KEY_NAME = 'Council Key'
NAME = 'Vault 50'        # (the user's pick, 22 Nov 2026: the place's name, and its number wherever the game shows one)
# (doors the furnishing may bring that don't fit a vault kept clean and numbered 50: the ruined sliding door's picture has
# other vaults' numbers on it (106, 108, 112, 87, 92). Each swapped for the plain one of the same opening)
CLEAN_DOORS = {'VDoorSlidingVault11': 'VDoorSlidingVault03'}
SEED_APART = 101       # (vault_place tries seed, seed + 1...: seeds one apart would share their tries)

# what each room has in it, over what kitdress stands there: scenes of the game's own things (kitlife's form)
SCENES = {
    'suite': [('NVbedqueen01', 0, 70, None, None), ('TLPainting01', 0, 118, 2, 'wall'), ('NVCandlestick', 70, 30, 0, None), ('RugSmall01', 0, -10, 0, None)],
    'dressing room': [('TLPainting03', -60, 118, 2, 'wall'), ('Footlocker01HouseholdNV', 50, 84, None, None), ('Wine', 50, 84, 0, 1), ('RugSmall02', 0, -10, 0, None)],
    'banquet': [('NVULBanquetTable01', 0, 30, None, None), ('Plate01', -40, 30, 0, 0), ('Plate01', 40, 30, 0, 0), ('Wine', 0, 30, 0, 0), ('NVCandlestick', -10, 36, 0, 0),
                ('NVFreshMaize', -40, 30, 0, 0), ('Mutfruit1', 40, 30, 1, 0)],
    'sideboard': [('Table01', 0, 60, None, None), ('Wine', -20, 60, 0, 0), ('Wine', 10, 60, 0, 0), ('Plate01', 30, 64, 0, 0), ('TLPainting02', 0, 118, 2, 'wall')],
    'lessons, kept': [('ChalkboardDirty01', 0, 118, 2, 'wall'), ('BenchMuseumStatic01', 0, -20, None, None), ('BookGeneric01', 40, -20, 0, 1), ('Globe00', 70, 70, 0, None)],
    'pip-boy bench': [('WorkBench', 0, 84, 2, None), ('ScrapElectronics', -30, 70, 0, 0), ('SpareParts', 30, 70, 0, 0), ('ComputerRack01', 90, 90, 2, None)],
    'charging': [('ComputerRack01', -60, 90, 2, None), ('ComputerRack01', 0, 90, 2, None), ('DrainedMicrofusionCell', 60, 40, 0, None), ('DrainedSmallEnergyCell', 40, 30, 0, None),
                 ('LootAmmoBoxMicroFusionCellsLock', 70, 80, None, None)],
    'gun racks': [('ToolCabinetMetal', -60, 84, 2, None), ('ReloadingBench', 40, 84, 2, None), ('LootAmmoBoxGenericLockNV', 80, 50, None, None)],
    'surgery': [('OperatingTableR01', 0, 50, None, None), ('SurgicalCart01', 70, 70, None, None), ('SurgicalTray01', 70, 70, 0, 1), ('SurgicalCartR01', -70, 70, None, None)],
    'council table': [('NVULBanquetTable02', 0, 40, None, None), ('ChairVaultStatic', -50, 0, 0, None), ('ChairVaultStatic', 50, 0, 0, None), ('TLPainting04', 0, 118, 2, 'wall')],
    # an ordinary kitchen (the user, 25 Nov 2026: the cannibalism replaced by the reactor's sacrifice)
    'kitchen range': [('OvenRangeClean01', -50, 84, 2, None), ('PotCookingMetal', -50, 84, 0, 0), ('Table01', 64, 60, None, None), ('BoardCutting', 54, 60, 0, 2),
                      ('Knife02', 76, 60, 0, 2), ('Potato', 44, 64, 0, 2)],
    'scullery': [('DrinkSinkClean02Good', -40, 90, 2, None), ('LockerVault01Kitchen', 60, 92, 2, None), ('PressureCooker', 20, 40, 0, None)],
    'kitchen table': [('Table01', 0, 50, None, None), ('BoardCutting', -10, 50, 0, 0), ('NVFreshMaize', 12, 54, 0, 0), ('Carrot', -26, 46, 1, 0),
                      ('Bucket01', -76, 70, 0, None)],
    # servants who remain (the user, 22 Nov 2026): plain bunks, kept
    "servants' bunks": [('BedFrame01BunkStatic', -50, 70, None, None), ('Footlocker01HouseholdNV', 60, 84, None, None)],
    'held': [('NVBedrollL', -30, 40, None, None), ('Bucket01', 70, 70, 0, None), ('TinCan01', 30, -20, 0, None)],
}
STORY = {'given': True, 'kept': True, 'said': "Ka'au Crater's Vault: full power, the founding families' comfort, and what it runs on.",
         "a founders' suite": ('suite', 'dressing room'), 'the schoolroom': ('lessons, kept',), 'the feast hall': ('banquet', 'sideboard', 'banquet'),
         'the Pip-Boy workshop': ('pip-boy bench', 'charging'), 'the cell charging room': ('charging',), 'the armoury': ('gun racks',),
         'the clinic': ('surgery',), 'the council chamber': ('council table',), 'the reactor': ('charging',),
         'the kitchens': ('kitchen table', 'kitchen range', 'scullery'), 'the holding cell': ('held', 'held'),
         "the servants' quarters": ("servants' bunks", "servants' bunks"),
         'the atrium': ('sideboard',), 'the door landing': (), 'the back door': (),
         'finds': {'the armoury': ('LootGunCabinetNVGunsLocked', 'LootAmmoBoxGenericLockNV'), 'the clinic': ('LootFirstAidKitLockNV', 'NVLootMedicalCabinet'),
                   'the cell charging room': ('LootAmmoBoxMicroFusionCellsLock', 'LootAmmoBoxPowerCellsRNDLock'), "a founders' suite": ('GenericSafeFloor01', 'Footlocker01HouseholdNV'),
                   'the Pip-Boy workshop': ('VLootStashToolboxAbandonedHi',), 'the kitchens': ('LockerVault01Kitchen',),
                   "the servants' quarters": ('Footlocker01HouseholdNV',)}}
WANT = {'entrance', 'atrium', 'reactor', 'quarters', 'mess', 'workroom'}


def _register():
    kitlife.SCENES.update(SCENES)
    kitlife.STORIES[STORY_KEY] = STORY


_register()


def program(size, rng, proposed=False, back=True):
    """The rooms for a dial of 1 to 10, as kitplan Specs. Every wing starts down a flight; the reactor is last and deepest.
    back: a room with the back door (a second way out)."""
    size = max(1, min(10, int(size)))
    out, seen = [], set()
    for name, purpose, w, h, wing, main, kind in ROOMS:
        if kind == 'proposed' and not proposed or kind == 'back' and not back:
            continue
        if purpose == 'atrium':
            a = (7 + size // 3, 9 + size // 3), (6 + size // 3, 8 + size // 3)
            out.append(P.Spec(purpose, a[0], a[1], True, fam='roomu', shape='box', tall=(a[1], (3, 4 + size // 3)), name=name))
            continue
        n = {"a founders' suite": SUITES + size // 2, "the servants' quarters": SERVANTS + size // 4, 'the holding cell': HELD + size // 5}.get(name, 1)
        for _ in range(n):
            s = P.Spec(purpose, w, h, main, fam='roomu' if main else 'room', wing=wing, name=name,
                       whole='overseer' if purpose == 'office' else None, stairs=purpose in ('office', 'reactor'), back=kind == 'back')
            out.append(s)
    # the reactor last, at the end of the power wing: what's laid last is furthest along, and every way on goes down
    out.sort(key=lambda s: s.purpose == 'reactor')
    for s in out[2:]:
        if s.whole or s.back:
            continue
        s.down = True
        if s.wing and s.wing not in seen:
            seen.add(s.wing)
            s.stairs = True
    return out


def make(game, kits, size, seed, store, cache, survey=None, proposed=False, back=True):
    """A walked, dressed layout: kitplan.vault_place's {'plan', 'made', 'items', 'walk', ...} or None."""
    return P.vault_place(game, kits, size, seed * SEED_APART, store, cache, survey, program=lambda sz, rng: program(sz, rng, proposed, back),
                         story=STORY_KEY, want=WANT, better=lambda g: wanted_most(g, back))


def wanted_most(g, back=True):
    """What a layout of the Vault wants most, best first: a back door if asked for and the reactor deepest."""
    r = reactor_deepest(g)
    has = 1 if not back or g['plan'].back else 0
    return (has * r[0], has, r[1])


def reactor_deepest(g):
    """(1 if the reactor is the deepest room, how near it is to that): what a layout of the Vault wants most."""
    plan = g['plan']
    low = min(c[2] for c in plan.squares())
    r = [o for o in plan.rooms() if o['purpose'] == 'reactor']
    if not r:
        return (0, -99)
    at = min(c[2] for c in r[0]['cells'])
    return (1 if at == low else 0, low - at)


def ops(game, kits, size, seed, at, store, cache, survey=None, proposed=False, back=True):
    """As changes for a mod ({'ops', 'start', 'said', 'plan'} or {'note'}): for a copy, never applied here."""
    name = 'dungeons' + chr(92) + 'vault'
    ts = P.tiles_for(game, kits, name, store, survey)
    best = make(game, kits, size, seed, store, cache, survey, proposed, back)
    if not best:
        return {'note': 'No layout passed the walk this time: try another seed.'}
    origin = (float(at[0]), float(at[1]), float(at[2]))
    out = P._with_key(game, P._report(ts, best['plan'], best['made'], origin, 'a', best['items']), seed)
    for o in out.get('ops', ())[:1]:
        if o['op'] == 'record_new':
            import recordio
            recordio.set_field(o['record'], 'FULL', KEY_NAME)
    swap = {}
    for old, new in CLEAN_DOORS.items():
        f_old = next((f for f, (_i, r) in game.forms.items() if r.tag == 'DOOR' and game.edid(f) == old), None)
        f_new = next((f for f, (_i, r) in game.forms.items() if r.tag == 'DOOR' and game.edid(f) == new), None)
        if f_old is not None and f_new is not None:
            swap[game.key(f_old)] = game.key(f_new)
    for o in out.get('ops', ()):
        if o.get('op') == 'add' and o.get('base') in swap:
            o['base'] = swap[o['base']]
    # (a terminal named for another vault says that vault's things: the overseer's office brings Vault 3's. Left out: the
    # Vault's own terminals are to come)
    import re
    def other_terminal(base):
        try:
            f = game.from_key(base)
        except Exception:
            return False
        return game.forms.get(f, (None, None))[1] is not None and game.forms[f][1].tag == 'TERM' and             bool(re.match(r'(V\d\d|Vault\d+)', game.edid(f) or '')) and NAME.split()[-1] not in (game.edid(f) or '')
    out['ops'] = [o for o in out.get('ops', ()) if not (o.get('op') == 'add' and isinstance(o.get('base'), str) and other_terminal(o['base']))]
    out['said'] = ' '.join(s for s in (STORY['said'], out['said'], kitlife.locks_said(best['plan'])) if s)
    return P._keep(store, ts, best, origin, out)
