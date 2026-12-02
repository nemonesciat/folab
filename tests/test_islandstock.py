"""islandstock: what reads as the Mojave and what doesn't; every trade has island stock; the drink crate is the closed crate."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import islandstock as I  # noqa: E402

OK = []


def check(name, cond, info=''):
    OK.append(bool(cond))
    print(('ok  ' if cond else 'FAIL') + ' ' + name + (' (%s)' % (info,) if info and not cond else ''))


class FakeN:
    def __init__(self, rows):
        self.rows = rows

    def of(self, key):
        return self.rows[key]


N = FakeN({'a': ('SunsetSarsaparilla', 'Sunset Sarsaparilla', 'ALCH'), 'b': ('ArmorNCRRanger', 'NCR Ranger Combat Armor', 'ARMO'),
           'c': ('LegionArmorRecruit', 'Legion Recruit Armor', 'ARMO'), 'd': ('GunRunnerHQStoreGuns', '', 'LVLI'),
           'e': ('VLootFoodWoodenCrateGen05', 'Produce Crate', 'CONT'), 'f': ('Caps90', '', 'LVLI'), 'g': ('NukaCola', 'Nuka-Cola', 'ALCH'),
           'h': ('RandomCaravanBaseCards', '', 'LVLI'), 'i': ('FoodWhiteGloveNV100', '', 'LVLI'), 'j': ('WeapNV10mmPistol', '10mm Pistol', 'WEAP'),
           'k': ('Bobobby', 'Bobby pin', 'MISC'), 'l': ('ArmorBoS', 'Brotherhood of Steel Armor', 'ARMO')})
for k, want in (('a', True), ('b', True), ('c', True), ('d', True), ('h', True), ('i', True), ('l', True),
                ('e', False), ('f', False), ('g', False), ('j', False), ('k', False)):
    check('%s reads as %s' % (N.of(k)[0], 'the Mojave' if want else 'plain'), I.mojave(N, k) == want)
check('every trade has stock (but the ones already the island\'s)', all(I.STOCK[t] for t, _n in I.TRADES.values() if t != 'island'))
check('the Pearl\'s bar gets food and drink', I.TRADES['FOLabPearlBarChest'][0] == 'grocer')
check('the drink crate is on the Lonesome Road crate (closed)', I.DRINK_CRATE[2] == 'VLootFoodWoodenCrateGen02')
check('no Sunset in the island\'s food', not any('Sarsaparilla' in e or 'Sunset' in e for e, _n in I.FOOD))
print('%d/%d' % (sum(OK), len(OK)))
sys.exit(0 if all(OK) else 1)
