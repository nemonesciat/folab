import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
"""The world at rest (worldrest.py): who stands on furniture, the clear spot found for them, who counts as hostile and as
a victim, what's kept, on small made-up places. The audit of the whole island needs the live mod: rehearsed on a copy."""
import worldrest as wr


def check(what, ok):
    print(('PASS ' if ok else 'FAIL ') + what)


table = ('+T', 'TableWood01', 'STAT', [0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 1.0, [-60, -40, 0, 60, 40, 78])
bedroll = ('+B', 'NVBedrollL', 'FURN', [300.0, 0.0, 0.0, 0.0, 0.0, 0.0], 1.0, [-40, -100, 0, 40, 100, 125])
shack = ('+S', 'ShackSmallTable', 'STAT', [0.0, 900.0, 0.0, 0.0, 0.0, 0.0], 1.0, [-200, -200, 0, 200, 200, 400])
crate_turned = ('+C', 'CrateWood01', 'STAT', [600.0, 0.0, 0.0, 0.0, 0.0, 1.5708], 1.0, [-80, -20, 0, 80, 20, 60])
pcs = [table, bedroll, shack, crate_turned]
check('feet on a table top: on it', wr.on_furniture(pcs, 10, 5, 78) == [('TableWood01', 'on')])
check('standing in a bedroll: inside it (it can\'t be used, and the game may lift them)', wr.on_furniture(pcs, 300, 30, 2) == [('NVBedrollL', 'inside')])
check('beside the table on the floor: nothing', wr.on_furniture(pcs, 120, 0, 0) == [])
check('inside a building-sized piece: a building, not furniture', wr.on_furniture(pcs, 0, 900, 0) == [])
check('a crate turned a quarter: its bounds turn with it', wr.on_furniture(pcs, 600, 70, 60) == [('CrateWood01', 'on')] and wr.on_furniture(pcs, 670, 0, 60) == [])
# a floor of navmesh: a grid of triangles 64 apart over 0..640 x -320..320
tris = []
for i in range(10):
    for j in range(-5, 5):
        x, y = i * 64.0, j * 64.0
        tris += [((x, y, 0.0), (x + 64, y, 0.0), (x, y + 64, 0.0)), ((x + 64, y, 0.0), (x + 64, y + 64, 0.0), (x, y + 64, 0.0))]
spot = wr.clear_spot(tris, pcs, [(150.0, 0.0)], 10, 5, 78)
check('a clear spot off the table, on the floor', spot is not None and spot[2] == 0.0 and wr.on_furniture(pcs, *spot) == [])
check('not on top of anyone else', spot is not None and abs(spot[0] - 150) + abs(spot[1]) > wr.GAP)
check('within reach of where they stood', spot is not None and abs(spot[0] - 10) + abs(spot[1] - 5) < wr.REACH * 1.5)
check('no navmesh, no spot', wr.clear_spot([], pcs, [], 10, 5, 78) is None)
crab = {'type': 'CREA', 'aggr': 1, 'facts': [], 'edid': 'FOLabCoconutCrab'}
pirate = {'type': 'NPC_', 'aggr': 0, 'facts': ['FiendsFactionNV'], 'edid': 'FOLabPirateLvlFiend2GunVarNV'}
surfer = {'type': 'NPC_', 'aggr': 0, 'facts': [], 'edid': 'FOLabSurferVSpawnProspectorAll'}
guard = {'type': 'NPC_', 'aggr': 1, 'facts': ['FOLabKahunaCourtFaction'], 'edid': 'FOLabKahunaGuard'}
check('an aggressive creature and a pirate are hostile', wr.hostile(crab) and wr.hostile(pirate))
check('a surfer is someone they might hurt; a guard is neither', wr.victim(surfer) and not wr.hostile(guard) and not wr.victim(guard))
ghoul = {'props': {'parent': {'ref': '+P', 'opposite': False}}}
court = {'props': {'parent': {'ref': '+P', 'opposite': True}}}
check('switched one against the other by one parent: never together', wr._never_together(ghoul, court) and not wr._never_together(ghoul, ghoul))
