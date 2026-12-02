"""Small things seated (seatfix.py), on made-up ground (no game files): the share of a model under the land is measured
right, a lift out of the ground stops before the model's underside hangs, what holds a spot is the highest surface not
over its underside, and the kinds that are never touched (vehicles, wrecks, plants, litter, rocks, piers, stilts, fire
pits, banners, footings) are told from the small things that are (crates, chairs, carts, sandbags)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import seatfix  # noqa: E402

bad = 0


def check(what, ok, detail=''):
    global bad
    bad += not ok
    print(('PASS ' if ok else 'FAIL ') + what + (' (%s)' % (detail,) if detail != '' else ''))


class Flat:
    def __init__(self, z=0.0, slope=0.0):
        self.z, self.slope = z, slope

    def at(self, x, y):
        return self.z + self.slope * x


# a box model 100 across, 40 high, its origin at its foot: points on a grid through it
vs = [(x, y, z) for x in (-50, -25, 0, 25, 50) for y in (-50, -25, 0, 25, 50) for z in (0, 10, 20, 30, 40)]
p = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
check('a thing on the ground has nothing under it', seatfix._sunk(Flat(0.0), p, 1.0, vs, 0.0) == 0.0)
f = seatfix._sunk(Flat(25.0), p, 1.0, vs, 0.0)
check('a thing 25 into the ground has its lower part under', 0.5 <= f <= 0.65, round(f, 2))
check('...and none once lifted 25', seatfix._sunk(Flat(25.0), p, 1.0, vs, 25.0) == 0.0)
room = seatfix._hover_room(Flat(25.0), p, 1.0, vs)
check('on flat ground it may go up until its foot is HOVER over the land', abs(room - (25.0 + seatfix.HOVER)) < 1e-6, room)
room2 = seatfix._hover_room(Flat(0.0, slope=0.5), p, 1.0, vs)
check('on a slope its low side limits it', room2 < seatfix.HOVER - 20, round(room2, 1))


class Solids:
    def __init__(self, tops):
        self._t = tops

    def tops(self, x, y):
        return [(z, 'ref') for z in self._t]


check('held by the highest surface not over its underside', seatfix._held(Solids([100.0, 300.0]), Flat(0.0), 0, 0, 110.0) == 100.0)
check('a surface just over it (within GAP) holds it too', seatfix._held(Solids([115.0]), Flat(0.0), 0, 0, 110.0) == 115.0)
check('the land holds what nothing else does', seatfix._held(Solids([]), Flat(5.0), 0, 0, 110.0) == 5.0)
spots = seatfix._spots([0, 0, 0, 0, 0, 0], 1.0, [-50, -50, 0, 50, 50, 40])
check('nine spots over the footprint, its middle fifth', len(spots) == 9 and spots[4] == (0.0, 0.0), spots[4])

never = ['Car01HulkBodyStatic', 'NVTruck', 'FOLabClosedCar01HulkBodyStatic', 'NVDLC03Leaves', 'BuffaloGourdPickable', 'LavaRock01',
         'DockPier01', 'StiltShack02', 'FOLabNightFirePit', 'FOLabGroundsBanner', 'FOLabGroundsMast', 'FOLabFootingConcrete128x64',
         'RubblePile02', 'NVHoneyMesquite', 'Barge', 'FOLabJungleBanyanB']
small = ['FOLabIslandBeachChair', 'ShoppingCart01', 'dlc04lawnchair01', 'SandbagStraight', 'CrateGenericNV', 'Barrel01',
         'NVBedrollL', 'LootAmmoBoxGenericNV']
check('the kinds never touched are told', all(seatfix.NOT_SMALL.search(e) for e in never),
      [e for e in never if not seatfix.NOT_SMALL.search(e)])
check('the small things are looked at', not any(seatfix.NOT_SMALL.search(e) for e in small),
      [e for e in small if seatfix.NOT_SMALL.search(e)])
print('%d failed' % bad)
