# Caves in New Vegas, and what FOLab can plan with them

21 Nov 2026, read from the game's files with kitindex (`dungeons\caves` and the rest); nothing put in Waikiki.

## Yes: New Vegas has a cave kit, and its mines use it

- **`dungeons\caves`:** 190 pieces on a 512-unit grid, placed 3,090 times in the game's caves and mines (6,451 joins
  between its pieces in the game's own places, which FOLab keeps as `kit.seen`). The game's mines are this kit with
  mine clutter (supports, carts) on top; there is no mine kit of its own apart from one piece of Lonesome Road's.
- **Tunnels (512 a square):** straight, corner, T, cross, dead end (CaveHall2Way, 3Way, 1way, DeadEnd...), twists,
  doorways out to the sky (CaveHallSmallDoorSky), the way out (CaveExit01). Complete: FOLab's planner reads every one.
- **Caverns (1,024 a square):** the CaveEpic pieces, each 2 x 2 squares of the tunnels' grid: corners (placed 149
  times), walls (49), middles and inside corners (129). These are what make the game's big chambers.
- **Cave to vault:** `CaveHallVaultTrans01`, `CaveToVaultBroken01`: the game joins caves straight onto vault pieces.
  A back way into Kaʻau's Vault through rock (the settlers' cliff trail, proposed) could end in one of these.
- **Rocks and features:** RockCave01-11 boulders and slabs, sulfur variants (NVSulfur...), a crystal rock.
- **Others:** Lonesome Road's sea cave (`dlc04\dungeons\seacave`, 20 pieces, 1,024 a square; FOLab reads all its
  sides as closed, so it can't join them yet), Old World Blues' cave (4 pieces), metro tunnels (Fallout 3's).

## What FOLab can do with caves now

- **Fill an area with tunnels** (`kitplan.filled`, the Kit tab's Generate with the cave kit picked): the area tiled
  with tunnel pieces whose sides all agree, kept only if walking from one end reaches most of it and gets nowhere
  else. Samples: an 8 x 8 area gave 52 pieces, every one reached; 12 x 6 gave 48, 3 squares not reached (left out).
  Pictures: `waikiki-cave-sample-8x8.svg`, `waikiki-cave-sample-12x6.svg`.
- **Settled 22 Nov 2026: those "holes" weren't.** Every one was the same spot inside the same piece (168 in, 104
  across in the plain dead end, for one): the cave floor runs on under rock too low to stand under (an overhang 113 over
  the floor), so walking stops there, and the rock was 3 units too high to count as a wall. The check now counts floor
  running on (within a step) as no hole, and needs something to land on under every column of a gap. Both samples: 0.
- **Can't yet:** rooms. FOLab plans rooms on one grid, from one-square pieces; on the tunnels' grid the kit closes only
  a 2 x 2 chamber with no way in. The real chambers are the CaveEpic pieces on a grid twice as coarse.

## What a cave planner needs (in order)

1. ~~Settle the hole check on cave rock~~ (done 22 Nov 2026: they weren't holes).
2. Caverns as rooms on their own grid: read the CaveEpic pieces as one-square pieces of a 1,024 tileset (the same
   words: corner `..FF`, wall `.FFF`, middle `FFFF`), so a cavern of any size closes.
3. Joining the two grids: where a tunnel meets a cavern wall, as the game joins them (`kit.seen` has every such join),
   the way SetPiece joins the overseer's office.
4. A cave program: a way in, tunnels that wind (the planner's corridors with more bends), caverns along them, dead
   ends worth walking to, levels by the kit's ramps. Then the cave's own dressing (camps, bones, loot).

## A lava tube for Waikiki

A lava tube is one long tunnel, sometimes widening into a chamber, with skylights where the roof fell in. With the
cave kit: a long run of tunnel pieces (straight and gently turning), a cavern or two where it widens, and
CaveHallSmallDoorSky pieces where light comes down. Most of that is what the planner already does with corridors;
the caverns need step 2 above. Where on the island, and what's in it, isn't decided: a question for the user.

## A sea cave and the Pali Tunnels (26 Nov 2026)

The user's yes (through the Workshop) to two more kinds: sea caves along the cliffs, reached at the waterline, and the old
highway tunnels under the Ko'olau.

- **Makapu'u Sea Cave** (`seacave.py`, step `seacave_into_waikiki.py` in the Workshop's notes; pictures
  `docs/waikiki-seacave-*.png`). Where: `seacave.shore_cliffs` looks for shore points with the land 300 over the sea 500
  behind and the sea 60 deep 400 in front; the tallest plain one is north of Makapu'u point (the cliff 1,700 over the sea
  in 500). Inside: two fills of the cave kit, the flooded gallery at z 0 with the kit's cave mouth fixed at its far end
  (it seldom came by chance), the game's `CaveHallRamped01` between two `CaveHall1Way02`, joined as the game joins them
  (kit.seen: the low hall at the ramp's -y, the high one 256 up at its +y), the dry gallery at 256. The cell's own water
  (`kocave.wet_cell`, NVCleanWater) `WADE` 64 over the flooded floor; navbuild now reads a mod place's own water, so
  the triangles under it are water. Outside: rockdoor's frame at the cliff's foot, its sill 16 over the sea, and a shelf
  raised under the water in front (rockdoor's notch leaves the sea floor alone) so you wade up to it. Diamond Head's sea
  side under the lighthouse is the step's second place (`lighthouse`), not yet rehearsed.
- **The Pali Tunnels** (`tunnelset.py` pieces, `tunnelplace.py` layout, step `tunnel_into_waikiki.py`; pictures
  `docs/waikiki-tunnel-*.png`). The game has no road tunnel inside (Lonesome Road's is canyon and overpass pieces), so
  the bores are FOLab's own closed pieces; a tunnel's end is closed by what stands across it: a bulkhead with a service
  door, or a collapse (a plug of broken concrete to over the crown, slabs heaped against it). Walked with everything in
  from the leeward door round the collapse to the windward one before anything is applied.

## The Ridge Bunker: the second cave (26 Nov 2026)

The user (through the Workshop, away for Thanksgiving, no questions): "another type of cave", something to climb the
mountains for, in a quiet area. Of the two kinds offered, the cavern on the CaveEpic kit needs a planner on a second grid
(still to do, below); the Army bunker could be made solid and walkable now.

- **What:** a pre-war Army storage bunker cut into a ridge of the north-west uplands (between Alewa Fort and the Likelike and
  H-3 checkpoints: wild ground, quiet on waikiki-density-1126.png), laid with the game's concrete service-tunnel kit
  (`dungeons\utility`; this kit has no stairs FOLab can use, so it is one level). Rooms: guard post, main gallery, two
  ammunition stores, supply store, barracks, mess, command post, generator room (`armybunker.ROOMS`), dressed from the
  game's own tunnels with this story's scenes (`SCENES`: ammunition stacks, bunks, the command desk), a wrecked room or two,
  locks by how far in (`kitlife._depth` on one level: distance from the way in).
- **Its terminal** on the command post's desk: the duty log of 22-27 Oct 2077, the decided times only (see
  waikiki-decisions.md). Average lock.
- **Creatures:** two mole rats at rest in the far rooms; none by the door.
- **Outside:** rockdoor's mine door on a plain face high on a ridge (the spot with the most climb from the valley below, at
  least `QUIET_FROM_MARKERS` from every map marker, few things near), a path up, a military marker shown once found.
- Its own step: `bunker_into_waikiki.py` in the Workshop's notes (dry / rehearse / real).

## Pele's Pipe: the first cave, decided (22 Nov 2026)

The user's answers: a lava tube hideout called **Pele's Pipe**, its mouth on the Radar Dome's ridge as built. Whoever hid
there is long gone: their old camp and belongings, some loot, maybe a few creatures, no notes (the user, 22 Nov: "the camp speaks for itself"; at first a note or two, no names or lore beyond
"someone hid here long ago"; the notes' words come from the user, so none are in yet). A map marker that shows once found.

- **Inside** (`kocave.furnish`): the old camp in the square furthest from the mouth (a cold fire pit, two bedrolls, a crate, a
  lunchbox, cans: `CAMP`); the game's own loot containers with their levelled contents in the next furthest squares (a duffle
  bag, a footlocker, an ammo box, a suitcase: `LOOT`); three of the island's mole rats along the way in (`CREATURES`, as
  Waikiki's yards have them). Everything stood on the floor the walk found there, then walked again with all of it in.
- **The place:** EDID FOLabPelesPipe, named Pele's Pipe, its cell copied from one of the game's caves for its light and sound.
- **Outside:** as built (rockdoor), a cave map marker (type 5) named Pele's Pipe a step in front of the mouth, flags 2: it
  shows once found.
- Its own step: `D:\FOLab-vault2\pele_into_waikiki.py` (rehearse / real), one Undo "Pele's Pipe". Pictures:
  `waikiki-pele-inside.png` (the plan with the camp, loot and mole rats), `waikiki-cave-mouth.png`.

## The first cave: in the Ko'olau ridges (22 Nov 2026)

The user: "the first cave goes in the Ko'olau ridges". Made on a copy of Waikiki, not in it (`app/kocave.py`,
`app/rockdoor.py`, `tests/test_kocave.py`; rehearsed by `D:\FOLab-vault2\vault_cave_into_waikiki.py`).

- **Inside:** tunnels of the cave kit filling an area of 10 x 8 squares (about 73 by 58 m), kept only if walking from the
  way in reaches nearly all of it and nowhere else, and no hole. Its way out is the kit's cave mouth
  (`CaveHallAntagonizerEntrance`) where it opens on nothing, with the cave door the game hangs in that piece (CaveDoor01,
  FalloutNV's own: Honest Hearts hangs an invisible one there). Lights and things from the game's own caves, piece by piece
  (fungus, cave lights, rocks, some loot); bones and gore left out until the user says what happened there.
- **Outside:** the mouth is on the Wai'alae Nui ridge (the Radar Dome's ridge: "empty jungle", wild), on a steep slope a
  short climb above where its trail starts: the game's mine door frame and cave door set into a bank cut in the slope,
  Zion's canyon rocks round it, plants cleared off the pad, a path up from the trail's signpost. Which ridge was FOLab's
  pick: easy to move.
- **Not decided (the user's):** what the cave is (a lava tube? a hideout? whose?), its name (it's "Cave" for now), what
  lives in it, whether it has a map marker (none yet).
- Caverns (the 1,024 CaveEpic chambers) are still not planned: this cave is tunnels only.
