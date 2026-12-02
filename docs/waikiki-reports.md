# Waikiki: what the user has reported

Every problem the user reports in the game or in FOLab goes here the moment it is reported, in their words, with where
they saw it. An item is closed only when the user has seen it fixed in the game, not when a check says so. Read this
at the start of any Waikiki work, and before saying anything is ready.

## Open

- **Vespid hive: no entrance to be seen** (1 Dec 2026 ~20:10, the user, nv-rs 1.0.1 test copy, at night in rain, facing SE; picture `docs/waikiki-report-hive-entrance-1201.webp`): "the hive looks great. where's the entrance though?" and "also there's no entrance by this hive". Every hive has a metal door at its mouth on the downhill side, but on six of seven it couldn't be seen: hives seated on their footprint's lowest ground left hilltop mouths 94 to 415 under the hill, both cliff hives' doors stood ~100 inside the paper, every door (origin at its middle) half under the ground. Made (hivemouth.py, commit 5b26b6d on claude/vespid-poison): a pad dug to each hive's floor before its mouth, a ramp where the hill rises again, plants off the pad, doors clear of the paper with their foot on the sill, 11 cells to navmesh again. Rehearsed on D:\FOLab-vpoison; pictures hive-mouth and hive-cliff-before-after.jpg sent. Waits for the user's yes; then the story session installs it (vespid-hives-into-waikiki.md). Open.
- **Hive glow too faint at night** (1 Dec 2026, the user): "we wanted the green bits to really glow fron under the paper when it's dark out. as of yet it still is rather invisible". Made (hiveglow.py, hiveset.py, same commit): crack glow 1.6 to 4.0, the crack's, mouth's and comb's glow pictures brighter and wider (21 hive files, no records). Picture hive-glow-before-after.jpg sent. Waits for the user's yes, with the mouths. Open.
- **Blue Lagoon people: no Mandarin, one line each** (1 Dec 2026 ~20:30, the user, nv-rs 1.0.1 test copy): "nobody in the blue lagoon speaks Mandarin, and they all have one line". Sent to the story session (people and their lines). Open.
- **Huang walls invisible from a distance** (1 Dec 2026 ~20:15, the user, nv-rs 1.0.1 test copy, at night across a field at a Huang compound: the grey tiled roofs show far off, no wall round them): "why are the huang walls invisible from distance". Cause (first read, through the vespids session): wallset.py NO_FAR = set(PIECES), "a courtyard wall is too low to be seen from the next cell", so the wall pieces have no far version and vanish when their cell unloads; only the 6 m panels have one. Fix: far versions for the wall kinds, then the distant blocks rebuilt. Open.
- **Vespid poison is the Cazador's, far too strong and long** (1 Dec 2026 ~20:00, the user, nv-rs 1.0.1 test copy): "cazador poison is still a reference, we need to change that for vespids. Vespid poison should be much weaker, last less time or something. its way too strong and long lasting". Sent to the vespids session (local_1687ef42). Made: the Vespid's own sting (vespidpoison.py): workers 2 a second for 6 s and -10 AP, queens 3 for 10 s and -15 AP, against the Cazador's 5 for 30 s and -25; no dizzy script; Antivenom cures both. In the live mod since 1 Dec 20:00 (build 76e8e31e); not yet seen in game. Open.
- **~ (console) and F12 don't work with the pad in nv-rs 1.0.1** (1 Dec 2026 ~20:00, the user): "i still can't use ~ and f12 with controller enabled, did we set that true for new build?" The console-with-pad row (S0016) was part of lStewieAl's Tweaks built into nv-rs; 1.0.1 took the built-in Tweaks out (nv-rs #1023, 24 Nov): the string is in newest's FalloutNV.exe, not in 1.0.1's. No setting brings it back. Open.
- **Far plants stop at a line north of Waimanalo** (1 Dec 2026 ~19:50, the user, nv-rs 1.0.1 test copy, 60 fps, looking N from a height; picture `docs/waikiki-report-far-plants-cut-1201.webp`, red line where the far trees end): "why do the plants abruptly cut off in far draw here north of waimanalo?" Guess: the distant blocks (lodobj far plants) were made before the world grew north. Checked 2 Dec: wrong; every dry block has far plants. The game makes far object blocks only within fBlockLoadDistance (125,000, ~30 cells at Waikiki's scale; nv-rs bgsterrainnode.rs fn_006fdfc0). Set to 250,000 in both nv-rs copies' mods profile INIs (old ones kept as .before-far-*). Not yet seen in game. Open.
- **Large brown blocky blobs far off near the Pink Pearl** (1 Dec 2026 ~19:40, the user, nv-rs 1.0.1 test copy): "there are still some far away meshes that look large and blocky, like large brown blobs, somewhere near the coast by the pink pearl, not sure what the objects were". Likely far versions (farmake.py convex solids, or lodobj blocks) of things near there. To find which. Open.
- **Retaining walls read as tall black slabs with gaps** (1 Dec 2026 ~19:30, the user, nv-rs 1.0.1 test copy, grid (16, -2), 20 fps; picture `docs/waikiki-report-retaining-walls-1201.webp`: dark lava-rock lengths far taller than a person in front of a grassy hill, a bright slot of earth between two lengths, jagged fins of lengths at different turns and heights on the left): "What's the deal with these walls?" They are retainwall.py's lengths (27 Nov, option (a)): 26 near there, FOLabRetainLava 576/832/1088, each a separate 512-long block stood at its own land point and turn, so neighbours stand offset and leave earth showing, and heights jump in 256 steps. Second picture `-1201b.webp`, along the coast road: the lengths stand as separate fins at different turns in front of a grassy slope, the bare cut face beside them uncovered. Cause: each length takes its own turn from the land points round it (neighbours differ by up to 65 degrees: -70, -73, -49, -25, -7...), so a cut gets a sawtooth of fins, not one wall. Picture of the fix first. Open.
- **Terrain and placement polish** (26 Nov 2026 ~16:10, the user): "some uneven places around the beaches, the lakes,
  want everything to look good and level. The path from the beach to the road is still a little steep at the very end by
  the road at the start ... Make sure items aren't clipped into the ground. That sandbags and other items aren't hanging
  off the roofs." Sent to the roads-and-rubble session (local_0624117c), pictures first.
- **Scaffolding and stacked crates look low quality** (26 Nov 2026 ~16:10, the user): "some of the scaffolding, while the
  right shape, still have low definition textures and disconnected pieces ... The crates I see stacked around ... could
  also use revamping. Generally, all of our assets need to be high quality." Sent to own-models-cleanup (local_342c7555):
  scaffold and crate revamps, a quality audit of FOLab's models, and an itemset gap list.

- **Guide pictures look unfinished** (26 Nov 2026 ~09:55, the user): "update the guide to use attractive settings with
  assets actually in place. Like the huang fortress for instance. these unfinished shots look a little sloppy." Sent to
  the 3D-view session: clean shots in FOLab's view (no UI) of finished places, docs/guide-shots/; then the guide
  (claude.ai/artifact/JPqh2dDp6gvvofPsNGbrNb) was rebuilt with them, 26 Nov ~15:40 (version 5).

- **No flow from the start to the first bearings** (26 Nov 2026 ~07:20, the user): "there should be some more stuff that
  happens right near the start. you walk over the hill and onto the road. the natural way is to walk south towards the
  shore and hotel ... on the road at that refugee camp, someone should approach you and start a quest ... give a warning
  about the flotilla? the hotel? is that safe or hostile? ... there needs to be a little flow from the beginning to the
  first bearings". Sent to fo-quests: "First bearings", a refugee who walks up once, gives bearings (the Pearl, the
  Flotilla, Waikiki, Kuliʻouʻou), reveals markers, hands into the existing quests.
  More (~07:40): "add a couple quests in the pearl that reflect all this too. why they are there. who owns them. who the
  flotilla is ... could be a first 'in' with pirates, or a first way to make them mad, or a way to unlock a ride to
  waikiki after a quest ... and what relation does that camp have?" Sent to fo-quests: "The Pearl's business", 2-4
  quests; invented facts listed for the user.

- **Generic people have nothing to say** (26 Nov 2026 ~05:10, the user): "a lot of the random surfers i find in camps and
  such have no dialogue lines, nothing to say, no reason to exist basically ... they can drop tidbits about game lore, or
  point out a hidden cache somewhere. maybe just some humor about other npcs ... maybe they give bonuses according to your
  skills. eventually we need to add companions and maybe even romance options for castaway. for now we just need the non
  hostile world to feel like it has a reason to exist". Sent to fo-quests: voiced line pools per group (lore from what's
  decided only, real cache hints, gossip about named people, skill bonuses), after the Pink Pearl people. Companions and
  romance: later.

- **Pyramids beside the Flotilla from afar** (26 Nov 2026 ~04:55, the user, from the beach looking SW;
  `docs/reports-1126-flotilla-pyramids.webp`): "are these boat far-aways supposed to be pyramids?" Two tan pyramids by
  the Flotilla's boats: farmake's convex far versions of sails or tarps. Sent to the story session: far versions by
  parts, every thin model's far version checked.

- **The Pink Pearl up close and inside** (26 Nov 2026 ~04:45, the user, nv-rs-newest 02b05200;
  `docs/reports-1126-pinkpearl-lobby.webp`): "counter has naked edge. maybe we should make our own bar and counter sets that
  dont have naked edges ... none of the npcs have lines. or anything to do. the outside of the building, the windows look
  better from far away, but up close the hotel looks worse. way too simple. the door also doesnt fit the building. the
  halls and floors look good so far, but need more detail/relief/texture/baking". Also the NPCs in kit interiors "running
  around like chickens" (video `docs/reports-video/npcs-1126.mp4`). Sent: hotel-kit (closed bar/counter set, a door in the
  building's style, a richer near model, relief and baked shade inside), fo-quests (lines and routines for the Pearl's
  people), story session (the running NPCs).

- **Kit interiors: dead cellar doors, fake shelf items, simplistic look** (26 Nov 2026 ~04:25, the user, in House241
  after the door fix, nv-rs-newest 02b05200; `docs/reports-1126-house241.webp`): "is cellar door supposed to be traversable?
  its key only and awkwardly placed" (two DLC03CellarDoor in the floor, locked 255, no key, no link, 40 apart); "we should
  try to improve the textures and relief a bit, baked lighting and add some detail and grit on the interiors. they look
  good so far, but still simplistic. I like the work though. however, we need to do something about these artifically
  dressed shelves. real items should go on these instead. like the real game ... should not be generic cylinders devoid
  of detail". Sent to richer-interiors: remove dead prop doors, game clutter on shelves, relief/grime/baked shade.
  Also (~04:35, `docs/reports-1126-bed.webp`): "cant use this bed?" The kit's beds are STATs (1,014 bed-like STATs in
  the mod's places against 266 FURN), and the bed's striped sheet pokes through its blanket. Sent: beds as FURN with
  the game's sleep markers, blanket clipping fixed.
  **The door fix itself seen working by the user 26 Nov ~04:25** ("ok, thank you i was about to lose my mind").

- **Hanging chain bodies run up into the air** (found 26 Nov 2026 ~03:10 by the story session's start-area audit, not yet
  reported by the user): 109 RaiderCorpseDressingChain refs hang from a chain that runs up into nothing. Not touched; to
  fix when the user wants (pictures first).

- **The Pink Pearl by the start: windows pop, no inside, nothing to do** (25 Nov 2026 ~22:30, the user, in chat): "What about
  he big pink hotel right at the start. Does it have an interior? It always abruptly shifts from having like 1-0 windows (far
  texture) to many windows (close up) and its jarring. The building needs to look a little more consistent close up vs far
  away. and it needs an interior and activities for the player, maybe some early game things involving the pirates right
  next door." FOLabHotelPinkPearl (modelsets.pink_pearl, a SKYLINE piece), ref 0xa045546 at 81920,-33792, about 15,000 west
  of the start. Its far version is far_of's lean one (few windows). After the doorways.

- **The start area must hold up whichever way you walk** (25 Nov 2026 ~22:30, the user): "we need to really audit the
  experience near the origin. i don't want to experience too many glitches no matter which direction i choose to walk in.
  it needs to be interesting and free of experience ruining bugs." After the doorways and the Pink Pearl.

- **A doorway by the start that goes nowhere** (25 Nov 2026 ~21:50, nv-rs-newest build 13b66038, first door tried in a
  brand-new game; the user ended the game and their stream over it; screenshot `docs/reports-1125-black-doorway.webp`):
  "The very first door i tries by the start does this. it goes nowhere. meaning you did NOT check the interiors and the
  doors at all. I am very, very disppointed". A weathered wooden shack with mesh windows, a red building beside it,
  facing south-east: the doorway is plain black, no door, no prompt. Tonight's door checks covered linked doors only
  (one-way doors); doorways with no door at all were never checked. To do: find it, find every doorway like it on the
  island, fix, picture first.
  Found 22:55-23:10: the shack is dlc04shackbarrack01 (+013FB5, 89524,-28090); its front door is there and linked (to
  FOLabWaikikiHouse241, back again). The black was nv-rs stopping as the place loaded: the log's last line, "Game's main
  stopped in frame 54618: open function 0102f550: not translated yet (in 008b70d0 < 008a06c0 < 00867f90 < 0054cd20 ...)",
  an actor's animation reached while the cell's refs were processed; the frozen frame showed the door swung open on black.
  WRONG (26 Nov ~03:55: the user hit the same door again in a296359d, second stream ruined: "you literally did not fix
  the same door"). The real cause: the door inside, 0xA0C4424, has FOLabRuinDoor as its base, a STAT, not a DOOR, so
  the game can't take you there; the door swings open on black. 2,088 linked refs island-wide (every kit interior's way
  out) have that STAT base. The overnight checks only confirmed links exist both ways, never that both ends are doors.
  Fix: a DOOR record for the kit door swapped onto all 2,088; a final check that both ends of every link are DOORs.
  Being checked: whether something in the kit places sets it off. Separately, the island-wide audit found 67 empty
  doorways and doorways the game never fills (this shack's sides and back); being filled.

- **Hotel floors don't read as a hotel** (24 Nov 2026, with the ghoul tower): "the tower itself will be a leveled dungeon
  with its own interior, it needs to be laid out more like a hotel. the interiors of the royal hawaiian and the kilauea fail
  in this regard so far (the upstairs beyond the elevators i mean)". The ghoul tower's floors are laid out as a hotel's
  (`ghoultower.plan_floor`: one corridor, rooms both sides, lift lobby at one end, stairs up at the other); the Royal
  Hawaiian's and the Kilauea's upper floors are still the generated ones. Also: "penthouse when made should be a windowed
  room letting you see outside, like the hotel lobbies".

- **The first beach models look dated** (21 Nov 2026, night, in chat): "should mention that the beach chairs have always
  needed fixing. a few of the first models we made are a bit dated. surfboards, etc". The first waikikiset pieces (the
  loungers, surfboards, board racks, and with them likely the umbrella, cabanas and kiosk). Taken up by the island-things
  session (redo after the island set).

- **Distant copies showing up close, by the start** (21 Nov 2026 ~20:20, nv-rs-pad, from the rise above Hanauma Bay
  looking SE; screenshots `docs/waikiki-report-far-double-1.webp`, `-2.webp`): "are these distant plants or what?",
  "by start, that seems to be on a palm tree or something". On the ridge a few hundred units off: a grey blocky far
  model and a round green far-tree lump drawn among the real trees, i.e. far (LOD) copies not hidden though their
  cell is loaded. Likely from the far plants put in at 16:56 (farplants.py, 44,208 far things) or a far building block.
  Passed to the story session. Cause: the game's own far palms and Zion trees are crossed see-through cards, drawn
  solid in far blocks (7,274 of them). Fixed 20:46 (FOLab far models for them, density kept). **Seen fixed by the user
  21 Nov ~21:00: "wow. good job"** (`docs/waikiki-far-plants-fixed.webp`).

- **Boater still on the side of the head** (21 Nov 2026 ~17:50, nv-rs-pad main-d9243748, third person by a stream:
  "boater still on side of head???"; screenshot `docs/waikiki-report-boater-side-2.webp`): after the 17:07 install with
  the "no Prn" fix the player's boater still hangs against the left of the head, brim vertical. Checked: the new
  boater.nif (16:56, 681d3e2e…) is the one in nv-rs, nv-rs-pad (mods and modgame\Data) and the build, so the fix
  itself doesn't work. Passed to the people session. Then (18:03 hatfix) all three hats were invisible: skinned shapes
  without the shader's skinned flag (0x2), and strips where the game's skinned shapes are triangle lists. Fixed ~20:10
  (files only, D:\FOLab-safe-outfits\hats). **Seen fixed by the user 21 Nov ~20:15: "good job, you did it"** (the boater
  upright on the head, `docs/waikiki-boater-on-head.webp`). Lauhala and mahiole not yet looked at.

- **Distant trees too sparse** (21 Nov 2026, afternoon, 52 fps, looking NE at a green hill from a jungle rise; screenshot
  `docs/waikiki-report-far-foliage-sparse.webp`): "the distant foliage is a reallygood idea. its starting to look good. it
  should be a little denser though, maybe offer a few more sized to break monotony and big open stretches on distant
  landscapes". The far trees stand alone on bare slopes, all about one size. Passed to the story session (plantfar, lodobj).

- **The first quest's reward is lame** (21 Nov 2026, after 15:06): "captain;s lockbox loot is lame. it was like 4
  clipboards and some ammo", the reward "when u give box to beach comber". It was the game's duffle-bag lists
  (`castawayquest.REWARD`: LootDuffleBag100 once, LootDuffleBag25 three times), which are mostly junk. The user's choice: "Coat, pistol, stimpaks": the
  Officer's Coat, the QSZ-92 with 48 rounds of 9mm, five stimpaks (`REWARD`; `castawayquest.give_reward` compiles the
  script again, only the AddItem lines changed, so a save mid-quest goes on). A save past the reward keeps the old one.

- **Requests and feedback before going out** (21 Nov 2026, ~09:25), the user's words, each passed to a session:
  - "roads and rubble we made could use a little more detail. they're great so far, but look plain." (roads and rubble session)
  - "the trees in distance - the palm variety looks pretty good, the bulbous ones are still a little simplistic, and they
    need more variety - they all look like the same exact tree" (story session, `plantfar.py`)
  - "want to consider adding some custom armor types- would you suggest any? are there any that give hawaiian warrior
    vibe? pirate options? something for the Huang, neo-traditionalistic even?" and "maybe some unique chinese themed dress
    for the huang?" (people's dress session; suggestions first)
  - "at least a couple more types of chinese guns" (guns session)
  - "would like to see more neon lights, maybe some on the hotel signs, would be cool to see them from a distance glowing
    thru as storms roll in?" and "is it possible to get better, more stylized signage in general? text and theme is very
    simplistic." (own models session)

- **The QLZ-87 not seen when aiming** (21 Nov 2026, told to the guns session; seen earlier, game not yet said): "about the
  custom gun, i remember not seeing it when i zoomed down the barrel". The user, later: drawn in hand, then gone on aiming.
  Not yet known: nv-rs or the original game. Checked so far: the model's shape bounds are right (not culled by them);
  its sight line and ##SightingNode are the Light Machine Gun's exactly; no scope model (MOD3) on the record (nv-rs hides
  the first-person gun on aim only when there is one); the aim animations name none of its parts. Still different from the
  LMG's model: the shader's alpha-texture bit and the collision material. The check asked of the user: aim the game's own
  Light Machine Gun in the same game. The Huáng guns went in 21 Nov 15:06 (nv-rs, nv-rs-pad, MO2) with the QLZ-87's
  corrected model; not yet seen whether they show when aimed.
  Still gone on aim (the user, 21 Nov ~15:20, nv-rs-pad: the QLZ-87 and the QSZ-92, "could use enhanced texturing too").
  Cause found: every FOLab gun's parts had their unset pose written as +FLT_MAX (the game's is -FLT_MAX), a real pose
  10^38 away that the parts fly to once the controllers run; the QSZ-92 also kept the 9mm's scope overlay (MOD3). Fixed
  in gunmake/guns with tests; pictures 512 with machining, wear, stipple. Waiting for the game to close to go in.

- **Out of a house and into its walls** (21 Nov 2026, morning, in nv-rs-pad: "exiting a house placed me inside the
  building shell"; screenshot `docs/waikiki-report-inside-shell.webp`): coming out of a house's door left the player in a
  narrow dark gap between the building's walls and a row of stakes, not on the street. Suspect, not checked: the arrival
  point outside (`townbuild._arrive_out`, "a step outside the wall" for borrowed places, or a game arrival kept after
  groundfit moved or `restyle` swapped the building).
  Cause (story session, 21 Nov ~08:50): not the arrival. townbuild stood the game's `DoorBarricade` / boards for a doorway
  (`shut`) as well as the door itself, because the game stands its barricade 90-120 in front of the door and the catalogue
  counted only within 80 as the same doorway. 316 of 1,732 ways out had boards within 200. Fix rehearsed on a copy, not yet
  in the mod: `app/doorclear.py` takes out 542 pieces at 397 doors (316 -> 57 within 200; leftovers mostly the next
  doorway's), townbuild leaves them out from now on. Not checked: boards over a window beside a door.
  In the mod 21 Nov 08:57 (backup 'Waikiki before doors unbarred 1121-0856'); in nv-rs, nv-rs-pad and MO2 09:03 (MD5
  f5cbad00...; the plain game's Data too at 09:14, on the user's "Yes, update it"). Waiting for the user to see it.

- **Thin green lines across the view** (20 Nov 2026, ~21:00, in nv-rs-pad (main-d9243748) at night by the Natatorium and the Missouri: "why are these here again?", "see all these green lines?"; screenshots `docs/waikiki-report-green-lines-1.webp`, `-2.webp`): faint hairlines, long and nearly straight, drawn across the water and the air in front of the shore, as if a triangle or card had a corner pulled far away. Seen after tonight's installs (far trees remade, the city's grass thickened, guard towers, bamboo). Suspects, none checked: the new far tree models or rebuilt far blocks, a grass or plant model with a stray point, the bamboo or tower models' see-through edges. The user found it (screenshot `-3.webp`, marked in red): "its the top line of how this grass is drawn, it goes thru itself 3 ways, and the lines always appear at the top edge": a FOLab grass clump of three crossed cards, a thin line along each card's TOP edge. Likely the picture wrapping top-to-bottom: the stems kept opaque on the bottom rows (`modelsets.RIM_KEEP`, from the black-bars fix) are sampled at the top edge too (wrap mode, filtering and smaller mip levels). Fix to try: clamp the texture in v (the shader property's texture clamp mode) and/or keep the card's v inside half a pixel of each edge. Also in the first shot: grass blades growing up through a beach lounger (engine grass on sand under things); not yet confirmed with the user that this is what "these" meant.
- **A house with a wall missing inside** (20 Nov 2026, evening, in nv-rs-pad: "obviously interiors will need checking and work, but this house has a bare wall"; screenshot `docs/waikiki-report-bare-wall.webp`): inside a dark lent house, one whole wall opens onto blank white. The user wants interiors checked generally.
  Cause (proven 20 Nov 19:30 on the mod's data): `roomvary` (rooms not the same twice) took the game's whole house shell
  `UshomIntLight01` ("Light" means lightly worn in the game's house kit, read as a lamp) for a thing in the room and swapped
  it for `UshomIntLight02`, a shell of another shape: every copy after the first of the game's Usonian home, Goodsprings
  house and Nipton houses 3 and 4 stood with a side open. Not XESP / initially-off (the first guess): no copied place is
  missing a wall piece from what the game stands. Which house: the save's spot (nv-rs-pad autosave 19:19) is by
  FOLabWaikikiHouse330, a Nipton House 3 copy. Survey of all 1,787 places: 134 pieces in 105 places swapped that are part
  of the building (60 house shells in 53 houses, 4 army hut shells, wallpaper, rubble banks, signs). Code: `roomvary.MOST`
  (nothing over 600 across is ever swapped), `roomvary.mend` puts them back as the game has them; tests in
  `tests/test_roomvary.py`. In the mod 20 Nov 2026 ~20:05 (backup 'Waikiki before bare walls and Mojave things 1120-1954'), rehearsed first on a copy: 158 pieces in 126 places put back (also 24 Sunset Sarsaparilla posters the swaps had turned into the Strip's and McCarran's far walls: 'Imposter' read as 'poster'), health 0 errors, same warnings as before. Install: the story session's next.
  Found on the way: 61 places nothing leads to (left from buildings taken out); in the
  hotels' view worlds 18 copied city doors still lead into 12 places whose own door is locked and unlinked (you can't reach
  those doors from the hotels' rooms, but they're wrong); 60 shacks with no light of their own (the game's own are so);
  Mojave things on show inside (the user: "Mojave things out"; taken out in the same save, `townbuild.MOJAVE_SHOWN` / `mojave_out`, 370 in 179 places, Novac's dinosaur boxes made household boxes; copies made from now leave them out; `tests/test_mojaveout.py`): 59 Legion flags, 146 NCR posters, 35 Caesar bedrolls, 11 NCR decals, 10 Kings chalkboards,
  20 Novac dinosaur souvenir boxes and a few Primm, Lucky 38 and Gomorrah posters, in 186 places. Not checked: things floating or sunk.
- **Far trees look like lollipops** (20 Nov 2026, evening, in nv-rs-pad (main-d9243748) at Hanauma Bay, 45 fps: "right idea, but poor execution on distant foliage"; screenshot `docs/waikiki-report-far-trees.webp`): past the loaded cells FOLab's far trees are flat-shaded green blobs on bare poles, round tops sitting on the ridges like balls and a few hanging over the hills; they don't read as palms or forest beside the near trees. The far ground's green under them looks right. Passed to the story session. Fixed (~19:15): the far trees as lumps where each tree's leaves mass (broadleaf) or a fan of drooping fronds (palms), each in its own leaves' colour, every trunk 400 under its foot so a hilltop's coarser far ground can't leave it on air (`plantfar.py`); the blocks remade with the mod's own files seen (a bug of mine: without the overlay lodobj saw no FOLab far model; 175 blocks, 20,640 far things). Not yet in the game (it was running).
- **Desert plants on the dry ridges** (20 Nov 2026, the user via the build session: "yes, swap"; the list in waikiki-mojave-misfits.md): all 3,372 swapped: creosote and yucca to koa haole (FOLab's leafy shrubs) and kiawe (the game's mesquite), sagebrush to pili grass (FOLab's gold and dry tufts), the pickable banana yucca to pickable mesquite, barrel cactus to prickly pear; 609 on ground too steep for a FOLab plant became the game's mesquite in their own spot. None left. Reruns: `modelsets.DESERT` stand-ins on every dressing run, osmdress/understory lists changed. In MO2 and every nv-rs ~16:40. Not yet seen.
- **The Prospector Saloon in Waikiki, and other Mojave buildings** (20 Nov 2026, a screenshot in Mōʻiliʻili, the
  "PROSPECTOR SALOON" sign among plain wooden houses: "We should see about replacing more of the unique models in the
  Mojave, like the Prospector's Saloon ... This could be a tiki/luau themed beach bar about the same size. There are
  going to be other regionally flavored structures and statics in New Vegas that should get a restyle"). Surveyed:
  `docs/waikiki-mojave-misfits.md` (2 saloons, a general store, 22 Wild West shops, 8 billboards naming Boulder City and
  Helios One, the Nevada desert plants). The beach bar made (`restyleset.beach_bar`, picture `docs/waikiki-beach-bar.png`),
  walked and tested; in the mod 20 Nov 2026 13:00 (both saloons swapped, one Undo, 4 cells' navmesh remade,
  distant buildings redrawn, health 0 errors; backup 'Waikiki before beach bars 1120-1253'). Into nv-rs with the story
  session's next install (in every nv-rs ~13:15). Then the plantation town (general store, 22 Wild West shops, the
  schoolhouse and the Nipton hall, with their 10 hotel-world copies) and the 8 billboards naming Mojave places, in the
  mod 20 Nov 2026 13:45 (backup 'Waikiki before plantation town 1120-1335'); into nv-rs with the next install. Not yet
  seen by the user in the game.
- **People dressed for the Mojave** (20 Nov 2026: "prospectors and raiders need to become surfers and pirates ... more
  hawaiian shirts and sunglasses and boaters"; then "wastelanders are pirates ... we don't want jackal gang or wasters or
  raiders or whatever from the mojave, we need appropriate themed baddies"). Survey and plan `docs/waikiki-people-dress.md`;
  shirts and dresses in FOLab's own hibiscus prints on the game's Pre-War Spring outfit (the user's looks at the mock-up:
  the check pattern "looks like a hawaiian flannel", "a scarf or something over the shirt": both taken out). In the mod 20
  Nov 2026 13:55 (`peopledress.py`, two Undo steps; backup 'Waikiki before people dress 1120-1350'): 183 prospectors are
  Surfers, 382 Fiends, raiders, Vipers, Jackals and wastelanders are Pirates (one side, the Fiends' factions). In MO2 and
  every nv-rs 13:57. Not yet seen by the user in the game. The hotels' floors ("yes, all mojave themed enemies need to be
  replaced or removed please"; the user chose removed): 138 out (48 Fiends Royal Hawaiian, 39 Fiends + 1 raider Kilauea,
  51 Powder Gangers Moana), `peopledress.apply_clear`, one Undo, 16:44 (backup 'Waikiki before hotel gangs out
  1120-1640'), in MO2 and every nv-rs 16:46. Mojave animals left for now (the user's choice). Open: what a surfer is (a
  gang?). The boater and a lauhala sun hat made (`hats.py`, `docs/waikiki-hats.png`), the surfers' in place of the Rattan Cowboy Hat: in the mod 17:17 (one Undo; backup 'Waikiki before straw hats 1120-1714'), in MO2 and every nv-rs 17:18. Not yet seen in game. The user's look (21 Nov 2026): "havent seen any hats yet, the hawaiian shirts look good, but the shoes are also
  haweaiian printed like the shirts", "some variants with shorts", then of the first shorts tried "be sure those shorts look
  like beach shorts and not assless chaps. they almost seem risque". Found: the man's shoes' leather sits in his outfit's
  picture between the shirt fronts and was taken for a neckerchief, the woman's shoes where her sleeves were thought to be;
  now nothing below the ankle is printed (`garmentprint.FEET`). Shorts: Honest Hearts' Sorrows shorts were cut as high as
  briefs; now the Powder Gang's knee-length shorts on a bare-chested man (boots and belt plain, `docs/waikiki-board-shorts.png`),
  a woman in the same record in her printed dress, a third of surfers. Not yet in the mod. Hats: not yet looked into.
- **Hawaiian shirt with shorts, as well** (21 Nov 2026, via the beach kiosk session: "i like the swimming trunks you added,
  but i ALSO meant hawaiian shirt + short combos too, additionally, like the shirt/pants combos we have now. hawaiian
  shirt+shorts(like khaki or jean) would be cool to have too"). Wanted alongside the trunks and the shirt-and-trousers,
  not in their place. No game outfit is a collared shirt with shorts; mock-up of the shirt's top over the Powder Gang's
  knee-length shorts, khaki and denim: `docs/waikiki-shirt-shorts-mock.png`. The user's choices: the flap under the belt
  coloured in (it was the shirt outfit's own trousers: cut at the belt now), surfers an even mix (shirt and trousers,
  board shorts, shirt and shorts: "variety is good. some surfers having just shorts too"), and "maybe the shorts variant
  should be wearing sandals?": the game has none, so barefoot now (White Legs' feet), FOLab's own flip-flops later.
  Built (`outfitjoin.py`, `peopledress.combo_ops`, tests pass); into Waikiki through the story session (`dressup.py`, in
  17:07). Crashed when put on (21 Nov ~18:56, nv-rs-pad: "it was running great and then crashed when i equipped shorts and
  shirt"; "DrawIndexedPrimitive without an index buffer"): the joined model kept a shape with no triangles (the Powder
  Gang's belt and boots, all cut) and skin pieces with none. Fixed in outfitjoin (empty pieces and shapes left out,
  `empty_parts` checks); the six models again in `shortsfix.py`, waiting for the user's next build. Until then the six
  files in nv-rs-pad are a stopgap (the shirt-and-trousers model, 19:09). The fixed six crashed too (~19:24, "read of
  unmapped memory" freeing geometry on equip): the emptied shape was taken out of the root but its 7 blocks stayed in the
  file, held by nothing, which the game frees as it loads; none of the game's 498 worn models has such a block. Now
  `outfitjoin.compact` keeps only what the root reaches, and `empty_parts` flags unheld shapes (0 of the game's 498, both
  crashed versions 6 of 6). Proven on a copy; waits for the user's go. Equip one once after that build.
- **The boater sits on the side of the head** (21 Nov 2026, in game, the player from behind: "boater also is on side of
  head"; the hat on its edge against the left of the head). Found: FOLab's worn hats (boater, lauhala, mahiole) named
  'Bip01 Head' as their parent ('Prn'), as the Pre-War Hat does; that bone is turned a quarter in the game's skeleton
  (its z is the head's left), so a hat made along the world's axes lies on its side. The game's cowboy hats name no bone
  and hang on HeadAnims, square to the world. Fixed in code (`nifmake.build_worn`: no Prn); the three hats' files
  go into Waikiki with the shirts and shorts (`dressup.py`). That was wrong: "boater still on side of head???" (21 Nov
  ~17:50, nv-rs-pad). The real cause, from the exe: every hat slot's rigid model hangs on Bip01 Head itself, whose own x is
  the body's up. Now the hats are skinned to that bone in the body's space, as the game's gambler fedora is (checked against
  its skin numbers; `docs/waikiki-hats-on-head.png`, its "before" the user's screenshot). The user: "get it in asap";
  `hatfix.py` through the story session. Then the hats drew nothing at all ("hat doesnt appear now at all", "straw
  boater invisible too", 21 Nov evening): their lighting shader lacked the skinned flag (the fedora's is 0x82000003,
  ours 0x82000001), and they were strips where every skinned shape of the game is a triangle list. Fixed in
  `nifmake.build_worn`; `outfitjoin.empty_parts` flags a skinned shape whose shader isn't (0 of the game's 498). Files in
  D:\FOLab-safe-outfits\hats for the top session to copy on the user's word. Not yet seen in game.
- **Shirt and shorts: the safe way** (the user: "then do it the safe way for now", then "Shirt with trousers"): the six
  items' models are the shirt-and-trousers mesh with the trousers khaki or denim, texture only (D:\FOLab-safe-outfits\B).
  The board shorts' print now reaches the waistband ("these shorts are also colored imperfectly"; D:\FOLab-safe-outfits\boardshorts). Waiting for the user's word.
- **A glitched water tile up the shore** (20 Nov 2026, in nv-rs by the ruined freeway: "glitched water tile up shore"): a cell's own river level laid flat over a bank lower than it. 13 cells of 51 with their own water had such banks; the low pockets inside each cell raised 12 over the water (294 points, 50 things raised with them), one cell whose level was wrong written dry; none left inside a cell (pockets on a cell's edge, shared with its neighbour, left). In every nv-rs ~12:05. The user's look: "Better".
- **The city feels like the Mojave: "WHERE ARE THE PLANTS"** (20 Nov 2026, in nv-rs over the city, 21-27 fps: "this shit feels so unrealistic"; "i dont want a barren desert, but i dont want 10 fps. is this impossible?"). The grass grows on most wild ground (the census: about half the dry land by grassrule, more counting the mod's own twins it can't read; the rest roads and pavement) but thin. Made thick (`plantgrass.KINDS`: grasses 36-60, ferns 16-30, shrubs 12) and taro, heliconia and ti grown by the ground too; the far ground painted with what grows (`farfoliage.py`, through lodgen) next. Then the user's look at a lush stretch ("this has fewer trees and looks good too ... the answer isnt just more trees"): its ground is covered. Grass now right up to buildings (`plantgrass.BUILT_PTS`) and 384 from roads, not 512 (`CLEAR_PTS`). In every nv-rs ~12:05 with the thick grass. The user's look: "Better". Far ground green running.
- **Water banding at the start's bay** (20 Nov 2026, in nv-rs, looking over Hanauma's bay: "what causes this water banding?"): a straight-edged lighter band across the water. Ruled out: no cell there is dry (one in the whole map, (21, -7)), all the bay's cells the same water (XCWT FalloutNV 030009), the world's far water (NAM4) is 0 in the mod. Likely, not proven: the far ground under the sea (distant land, coarser) standing shallower than the near sea bed, so the water past the loaded cells is drawn as shallow water.
- **Round things floating beside the Missouri** (20 Nov 2026, in nv-rs: "floating objects that seem like they should be on ship"): three discs in the air level with her bridge. Ruled out: her model and far model drawn from the side (both right: the three domes sit on turret 2's roof), no placed thing high round her (the mod's or the plugin's), nv-rs's copy of her model the same file. Asked the user to point one out in the game.
- **The guard tower's floating, dangling parts** (20 Nov 2026, in nv-rs at the Flotilla: "your frequent reuse of this tower which has all this floating dangling shit on it"): NVGuardTower01 with panels hanging in the air round it; used by the Flotilla, the pirates' Kahala, the gun battery and the lookout. Being looked at.
- **The Flotilla's gangway, "sloppy"** (20 Nov 2026, in nv-rs): the rope-and-plank way from the dock up to the ship, its boards hanging at angles in the air beside the walk.
- **Can't get onto the road from the beach** (20 Nov 2026, in the game after the opening: "i asked for a path up to the road. you cant get on the road"). The user will fix it by hand: "ill fix it myself later". Nothing changed.
- **Black bars on top of FOLab's plants** (20 Nov 2026: "the plants here are still drawing these black lines on top of themselves", "its the fucking plants you made", "they carry the bars on top"). Solid pixels on the pictures' edges, wrapped to the other side of each card. The 19 plant pictures redrawn with a clear border (`dds.encode` `rim`, stems in `modelsets.RIM_KEEP` kept), in all four nv-rs copies. Not yet seen by the user.
- **"and no land was fixed"** (19 Nov 2026, same run): the land fix the story session was making isn't in the game.

- **The walls look bad in the game** (19 Nov 2026, in nv-rs with that day's build: "the walls look like literal shit in
  game?"; "they always look 90 degrees off in far view ... they dont even appear from far away"). My fault twice over:
  FOLab's model reader applied the root node's own turn, which the game leaves out, so FOLab drew McCarran's wallLong
  along y; I "fixed" the wall to look right in FOLab (10:58), which turned it wrong in the game. Reader fixed (`nif`,
  `hkshape`: the root's transform left out; 235 game models' bounds agree; 927 models have a turned root),
  `tests/test_nifroot.py`, the 115 pieces turned back, the code's turn undone. The far view hadn't been rebuilt since
  01:27, before the wall: rebuilt (the wall's pieces all have far models). Not yet seen in the game.
- **Gaps in the wall at every tower** (19 Nov 2026, asked three times: "every single one", "look at all these gaps",
  "it needs to look like something real"). I spaced the pieces by the towers' 660 foot; above the foot a tower is 348
  across and the wall 160 thick, so each end stood ~130 off the body; on the mountain, towers alone stood in a row with 288
  of air between. Two patch tries (scaled towers, filler pieces) measured boxes, not what's drawn, and changed nothing you
  could see. Fixed in the builder (`borderwall`: ends `INTO` the body, steps up steep ground, the wall stops at a cliff with
  a tower each side, the gate's towers at its ends) and the whole border wall laid again; the ridge square's sides laid
  evenly corner to corner (`ridgeplaces._wall_line`), its way in kept. Walking the line every 8 units: open only on three
  cliff faces (1,080, 1,080, 1,568). Not yet seen by the user.
- **Floating things** (19 Nov 2026: hovering billboard, boards over a trailer, "didn't check floating objects again").
  My checks read things' record bounds, which can be wrong (the billboard's says 62 under its origin, its mesh starts at
  it). Checked every thing in the world by its mesh against land and every thing's collision: 931 over land; 327 with
  nothing under them and nothing taller right beside them let down (boards 107, vines 77, rocks 32, mailboxes 31, trail
  signs 12, billboards 4, the two signs ...); doors, doorway boards and frames held by their walls left. Not yet seen.
- **The wall's pieces turned 90 degrees, all along it** (19 Nov 2026, in FOLab: "The wall looks correct from distance,
  but all pieces turned 90 degrees the wrong way up close", cells -31, 1 and -35, 9 and -33, 7). Cause: the McCarran
  wall's record says it runs along x, its mesh runs along y. Fixed 19 Nov 2026 10:58: all 113 pieces (wall and Alewa
  Fort) turned a quarter, the builders and test corrected. Waiting for the user to see it.
- **The Vault ledge's concrete blocks are sloppy** (19 Nov 2026, in FOLab, cell -4, 14: "this path by vault looks good.
  these concrete blocks are sloppy tho"). Short blocks with gaps, each on its own bit of slope, none following the climb.
  Fix ready: 42 blocks out, 46 sections of the game's road guardrail in, end to end at the path's height, tilted to its
  climb (vaultgate.py corrected too). Saved 19 Nov 2026 12:34 (backup `Waikiki before the look-round fixes 1119-1234`); waiting for the user to see it.
- **Trees clipping into buildings, "quite a few plants are grown into new buildings"** (19 Nov 2026, in FOLab, cell 19,
  18, the settlers' town: "we should double check for this generally"). Cause: the builders' room check knew only the
  game's things, not FOLab's own plants and models. Fix ready: a sweep of the whole city, 2,805 plants whose trunk is in
  a building or near enough a wall for its leaves to come through (tents, clotheslines, trucks, shacks, the settlers'
  walls and halls, the McCarran wall...); the builders now see FOLab's own things (ridgeplaces.Builder). To save when
  FOLab is closed.
- **A panel of water above the land on the east coast** (19 Nov 2026, in FOLab, cells 36, 8 and 36, 9: "there's a panel
  of water above the land here"). Cause: cells (35, 7) and (35, 8) carry a stream or pond level of 295 over the whole
  square, the beach under it. A sweep found 13 such cells by the sea; 11 hold no pond and go to the sea's level (saved
  19 Nov 2026 12:34); (-19, -6) and (21, 13) hold a pond behind the beach too: the user, 19 Nov 2026: "get rid of the one at 21,13 and
  keep the other one" (21, 13 to the sea's level: saved 19 Nov 2026 13:33). Also: the
  water at Hawaii Kai drew unevenly ("the lake is a cool effect with flooded buildings, but the water draws unevenly",
  cells 18, -4 and 16, -3): stream levels of 16 on ground at 16 beside the sea, and two dry cells under sea level;
  those 5 cells to the sea's level, saved 12:34.
- **Terrain shearing** (19 Nov 2026, in FOLab, cell 31, 1: "terrain shearing here"). Cause: 25 cell edges where the
  two neighbours' heights disagreed (lines along x 30|31, -31|-30, y 18|19: an earlier ground pass). Stitched (both
  sides to their average, blended four points in), saved 12:34; a scan finds none left. Waiting for the user to see it.
- **The Flotilla: boats sunk, and not grand** (19 Nov 2026: "shouldn't the boats be floating in a flotilla? Also, I was
  expecting something a bit more... grand"; then "make the flotilla a freighter with cargo crates on it ... a little
  more different than the settler's barge"). Rebuilt 19 Nov 2026 12:53 (`app/flotilla.py`): a cargo ship of FOLab's own
  (the freighter's hull, her house amidships, blue-grey) settled on the shelf, her deck stacked with shipping
  containers (`app/cargoset.py`, FOLab's own: the game has none), a planking ring, four gangplanks, rafts with a shack
  and a guard tower, six hulks lashed alongside, boats floating at their waterlines (walkcheck: ring, gangplanks, deck
  fore and aft, both rafts reached). The moored boats were too low everywhere: 89 raised to float (Kahala jetty, Koko
  Marina, the Ala Wai), and landmarks.MOORED corrected. Waiting for the user to see it.
- **Missing section of wall at the end** (19 Nov 2026, in FOLab, cell -34, -4: "missing section of wall at the end";
  the breakwater stops about 4,500 short of its last tower, standing alone in the sea at -132,710, -13,107). The user:
  "maybe you can level the terrain a little under the water there, to keep the breakwater above the sea level". Fix
  ready: a mound raised under the line to just under the wall's foot, two long pieces at the breakwater's height, the
  tower stood on the mound (top 468, the wall's 160). Saved 19 Nov 2026 12:34 (backup `Waikiki before the look-round fixes 1119-1234`); waiting for the user to see it.

- **Floating shacks, sandbags and crates, worst by the start** (reported many times, last 19 Nov 2026: "floating shanty
  shacks by the origin", "floating in midair again, i hate floating items", "its especially always by the start").
  Seen: a corrugated lean-to in the air in front of the Moana; sandbags `+0457BE` at z 1205 in cell -29, -1 by a
  scaffold. Cause: the roof camps (rooftops.py) were stood on roofs, then ground upwards (groundfit fit, close_gaps)
  moved the buildings and left the camps. Earlier float checks missed them (a building's bounding box counted as its
  roof; the mod's own pieces were skipped). Fix in hand: `app/settleup.py`, by real collision, the whole map.
- **Roof camps, lean-tos and scaffolds in the air: fix applied 19 Nov 2026 01:07** (`settleup.py`: 68 let down, 5
  lifted, 94 taken out, 13 ramp towers to nowhere taken out; navmesh remade, in MO2 and nv-rs). Waiting for the user to
  see it in the game before closing the floating item above.
- **57 rubble piles, barrels, crates and mailboxes 40-117 over the ground** (found 19 Nov by `origincheck.py`; not yet
  seen by the user): let down 19 Nov 2026 01:45 (`groundlet.py`), no navmesh remake (the piles already blocked the same
  spots; 51 cells now read "navmesh out of date" in health for that reason only). Also found: NVOfficeBldg03 `+0056A3` 90 over and NVNellisQuonsetHut01 `+013BF4` 63 over: buildings, to
  look at by hand (lowering may bury doors). One hotel view world cell (`Waikiki.esp:047352`) has an out-of-date navmesh.
- **Ten gaps under walls beside roads** remain after close_gaps (232 to 10): not yet looked at by the user.

## Closed (seen fixed by the user)

- **Distant hills look barren; trees and plants fade too soon** (20 Nov 2026: "is there no way to have a distant foliage trick or something, the distant hills look so barren and uninteresting"; via the other session: "trees and plants fade way too soon"). nv-rs's fade settings were already far out: the cut-off was the loaded cells' edge, and FOLab's plants had no far versions. Far versions of FOLab's trees, palms, tree ferns, bamboo, banana (`plantfar.py`, ~50 triangles each) in the distant blocks (175 blocks); the far ground painted with what grows (`farfoliage.py` through lodgen, 1,398 chunks). In every nv-rs ~13:15, files checked the same in each, far view clean. The user: "Looks good" (20 Nov 2026).
- **Plants floating, leaning, stems missing** (20 Nov 2026, in nv-rs-pad round the start: "whats with all these floating plants now", "why is it always the same plant", "the plant stems don't draw unless you're right up next to the plant, but the leaves do", "why are they all turned up at an angle", "more plants that fail to come down to the ground ... it feels like you didn't actually check any of this"; also a hovering mailbox, lamp post and power poles). Found: FOLab's jungle clumps (Undergrowth, Floor A/B, Thicket, Slope A/B, Log: 51,000 of 56,000 placed) are each one model of several plants, tilted to the slope as a whole, so on a crest or a bend in the ground the plants at its edges stand on air and every plant leans with the hill; the float check took a clump as one box (one corner on the ground = touching) so it never saw them. Stems: a thin stem down the middle of a see-through strip; in the far, smaller copies of the picture it fades out. Since 18 Nov at least, not new today. The beach path's two trail signs float 94 and 136 (mine, today). Measured over the whole city: 30,188 of 53,451 clumps have a plant more than 8 off the ground, 15,827 more than 50 ("you don't even lay them down intelligently"). Stems: the pictures' far copies keep the stem (checked), so that is not the cause; still unknown. Also "its always the same grass too" (20 Nov 2026): the slope clumps all use one grass tuft, one picture, five of every fifteen plants. Fixing (`plantsplit.py`): round the start (9 x 9 cells) clumps kept whole only on flat ground (124), the rest stood apart as single upright plants with six grasses (about 12,000), every FOLab plant there checked all round its lowest leaves (13,905, none over 6); stems solid at every size (`dds._keep_cover` over the cut, `texpaint.stick` halved plainly: nv-rs draws only alpha over 64, the stem's smaller copies were exactly 64). In every nv-rs 20 Nov 2026 ~09:00. Not yet seen by the user; the rest of the city waits for that. The user's look (20 Nov ~09:10): "overall its good", but "a bunch of them are buried into the dirt" (grass let down until nothing hung, on slopes its uphill side sank) and "back to barren dirt" (thinning and plants left out took ~9,000 away). Redoing it from the backup: each plant judged against how it sits on flat ground, neither hanging nor buried past a fifth of its height, leaning with banks (grass and ferns to 35 degrees), no thinning, a grass wherever the plant meant for a spot can't stand. Then frame rate ("frame rates are way too low now"): FOLab's grasses and small fern made the game's own grass (`plantgrass.py`, `nifmake.build_grass`), carried by the grass-bearing ground; round the start 51 hillside quarters given the grass twin of their rubble (none within 384 of a road, building, beach or water), 4,832 placed tufts and ferns taken out where grass grows now (6,324 kept where it doesn't); 19,075 things in the 81 cells. In every nv-rs ~09:40. The user's look: 12 fps on the rim road ("its awful right here"), 38-40 fps looking another way. Measured (the 5 x 5 cells loaded round a spot, each model's shapes a draw): the start 7,069 things, 12,693 draws, FOLab's plants 5,734 / 9,990 of them; the rim road 11,988 draws; Kalakaua 10,161 (FOLab plants 5,830). The game's own Mojave: Freeside's gate 1,691 things / 2,196 draws, Novac 1,109 / 1,403. Waikiki draws five times what the game ever does. Then (~10:00): FOLab's grasses on all wild ground round the start patch by patch (`plantgrass.paint`: 17,663 of 88,209 land points grow it, from 10,246), shrubs/ti/heliconia/hibiscus one draw each (`plantsheet.py`), placed plants held to `plantsplit.BUDGET` a cell (10,735 taken out, 3,448 kept). Draws round the start 12,693 -> 4,233, the rim road 11,988 -> 5,087 (FOLab plants ~1,530; the rest is the game's own things the dressing stood). In every nv-rs. Not yet seen; risk: bare ground where neither grass nor kept plants are. The game crashed with that build (~10:08, frame 6048: "heap exhausted allocating 1946157064 bytes", 0x74000008): FOLab's grass models' TallGrassShaderProperty was one byte short of the game's, so the picture path's first letter was read as its length. Fixed (`nifmake._GRASS_SHADER`), every grass model checked block for block against the game's; rebuilt into every nv-rs. The user then (~10:15): fps good, "the plants really seem thinned out"; low shrubs, ground ferns and small taro made game grass too, densities thicker, a quarter's spare layer reused: grass on 22,776 of 88,209 points round the start, draws 4,077. And "the whole plant is moving around": the grass shader sways a corner by its colour's alpha, the game's grass 0 at the ground, 0.1-0.3 up a blade, to 0.75 at a tip; FOLab's had 1 everywhere. Fixed (`nifmake.build_grass` sway, `plantgrass.SWAY`: grass 0.3 at the top, ferns 0.08, taro 0.05, shrubs 0.04), checked in every nv-rs. The user's look (~10:35): "the foliage is a little thin, but the grass looks better now, and it runs much better, too. the start works well now as well". Then the whole city the same way (~11:05-11:30, `plantsplit.rework`, `BUDGET_CITY`): grass on 1,108,004 of 4,116,420 land points, 51,305 clumps taken apart, 118,857 placed plants kept and every one checked on the ground (927 doubles on one spot out). Draws: the start 4,006, rim road 4,871, Kalakaua 5,901, inland 6,193, Waikiki beach 6,753. 542 clumps left in the hotels' view worlds. Health: the new warnings are navmesh signatures out of date (plants have no collision: the meshes stand) and one twin ground texture made twice. In every nv-rs. Not yet seen. The user, after the city build (20 Nov 2026 ~11:40): "Good".
- **The opening on the beach** (19-20 Nov 2026: "start is completely broken now"; the beachcomber said one line and looped, or left to fight a ghoul; no screens, no Pip-Boy). Hostiles near the start taken out, the talk moved on by dialogue closing (`MenuMode 1009`) instead of the lines' result scripts. Seen working 20 Nov 2026: "i was able to get through the opening fine".
- The Flotilla's containers clipping through the ship's side: the user looked in FOLab 19 Nov 2026, "that looks much
  better now".

- Floating shacks, sandbags and crates by the start and the Moana: the user looked in the game 19 Nov 2026, "It seems
  to be fine now". (Still open from the same work: the office building and Quonset hut over the ground, the shack, car
  hulks and rubble in cell `Waikiki.esp:00111E` 41-72 over it.)

- Barren ground east of Makai Tower and on the new land (18 Nov 2026): new land planted, bare ground filled (79,104).
- Freeway pillars on cars, buildings and on other sections (18 Nov 2026): "it look spretty good besides those two
  spots", then the two overlaps taken out.

- **nv-rs-pad crash logs, 21 Nov 2026** (the user asked the Workshop to check them; read by the story session ~19:30).
  Waikiki's data had 18 inventory or list entries holding a FORM LIST where an item belongs: AmmoList9mm,
  AmmoList556mm and AmmoList25mmGrenade, the gun's NAM0 copied into inventories. They were in the QLZ-87 test crate, the
  start footlocker, the Huang's 10 guards and 3 elders, and the Huang's ammo list.
  Fixed in code: `guns.ammo_item`, `factionfolk._ammo_of`, and a health check `not_an_item`, which finds all 18 in the
  installed plugin. The data fix is `fixammo_run.py`, queued for the next build the user asks for.
  Most of the day's stops go through ref clean-up in a cell, `00867f90` < `CellX::ProcessCellRefs`:
  - 08:08: inventory list read at 0x3a;
  - 09:14 and 17:45: a call through a bad pointer;
  - 08:37: a form lookup.
  The other two 00483714 stops (15:14, 17:27) are in marking a form deleted for the save. These fit a ref whose inventory
  holds a wrong-kind entry being cleaned up, but that is not proven. The 00483714 reads are of the game's own code
  address: a bad pointer chased. The game itself would read garbage there; nv-rs stops.
  Not Waikiki's: the frame-0 stops of the new nv-rs builds, "DrawIndexedPrimitive without an index buffer", and the
  heap free at frame 530 (a run on the Steam exe).

- **Hotel lobbies** (21 Nov 2026 ~22:15, the user): "a couple of the lobbies have counters that are too tall, and some of the
  objects on them float, generally the lobbies need to be made better looking for their uniqueness". Not yet known which
  lobbies (the open hotels' lobbies in their view worlds, hotelinside.VIEWS, or the lent places' lobbies). Sent to the
  hotel interiors session (local_c4483eaf).
  Also (~22:20): "also missing elevator doors. add those to the door task please": the hotels' lifts have no doors. Sent to
  the doors session (local_5afdf3a5).


- **Royal Hawaiian lobby windows and lift doors** (22 Nov 2026 ~06:30, the user, in the 05:25 build; picture
  `docs/waikiki-report-rh-lobby-windows-1122.webp`): "cant see thru windows of Royal Hawaiian lobby, from inside or
  outside. And the elevator doors are missing here". In the picture the arched openings along the lobby's sea side are
  filled with flat, solid tan panels, and tall solid slabs stand in front of the arches, with only slivers of sky at their
  edges. A tiki torch also stands on the lobby carpet. Sent to the hotel interiors session (local_c4483eaf) for the
  windows and to the doors session (local_5afdf3a5) for the lift doors.
  Same in nv-rs-pad (~07:00, the user, picture `docs/waikiki-report-rh-lobby-windows-pad-1122.webp`): "this is in pad,
  it's not the runtime, it's something YOU did to break it". So the 05:25 build broke it, not the new nv-rs.
  Cause and fix (07:04): the glass picture (hotelinside.glass, alpha 0.2-0.85) was drawn with the leaves' alpha TEST
  at 64 and no blending (0x12EC), so most of each pane drew solid and only the clean spots showed through. The glass
  shape's NiAlphaProperty was set to 0x12ED with threshold 0 in royal_hawaiian_open, moana_open and kilauea_open.
  SEEN FIXED by the user (~07:10, "they work"). Still to do: nifmake gives material='glass' this blend, so a rebuild keeps it.
  Outside still broken (~07:08, the user): the city's closed hotels (royal_hawaiian.nif, moana.nif, kilauea.nif) carry the
  same rhl_glass shape with the cut-out. Same fix put in at 07:09 (backup D:\FOLab-backups\glass-outside-before-1122-0709).
  A scan of every meshes\folab model (scratchpad halfglass.py) then finds no glass drawn as a cut-out. Not yet seen outside.
  Outside SEEN FIXED by the user (~07:20, nv-rs-next, "they work, good job").
- **People inside the Royal Hawaiian seen from the street** (22 Nov 2026 ~07:20, the user, picture in chat): through the
  street-side glass a man in a Hawaiian shirt stands in the lobby of the city's closed hotel. "are people supposed to spawn
  inside the building from the outside?" Not by design: the lobby you walk in is the hotel's own small world; the city's copy
  is only to look at. Sent to the hotel interiors session to find who is there (a local sandboxing, navmesh inside the shell?).
- **A lobby's door leads to a different outside** (22 Nov 2026 ~07:40, the user, nv-rs-next, three pictures
  docs/waikiki-report-lobby-door-*.webp): "something wrong with this lobby... using the door just takes you outside but its
  a different space". At night: a glass shop-front door named "Door to Waikiki", lava-rock planters, terrazzo walk (the
  Kilauea, by the look). Sent to the hotel interiors and doors sessions.
  The user (~07:45): it is the Kilauea. Also: "the kilauea needs stairs leading up its platform by the door, too".
- **Night-light fire pit flame** (22 Nov 2026 ~07:55, the user, nv-rs-next, picture `docs/waikiki-report-firepit-1122.webp`):
  "this fire... is it supposed to be animated? it looks like a glitchy lava lamp. and the three bars on the top show me its
  one of those drawing issues again". The flame is a still glowing shape with bars along its top edge (a cut-out card's
  edge). Sent to the night-lights session: flames to be the game's own animated fire.
- **Known fault in the 10:13 install** (found by the sessions, 22 Nov ~10:30, not yet reported by the user): the
  ways-in step linked 16 places using an early version that took the navmesh as "outside", but the city navmesh also
  covers floors inside hollow buildings. Going out of one of those 16 may put you inside a building. The doors session's
  fixed steps (17 ways in + 34 cut doorways) replace them at the next install, on the user's word.
- **New wall door only selectable at its very edge** (22 Nov 2026 ~14:30, the user, two pictures in chat): "only the very edge of the door is selectable??? are they all broken like this". A "Door to House" hung flat on a plastered wall by the cut-doorways step. Likely the wall's collision is in front of most of the door. Sent to the doors session.
- **Hovering water edges** (22 Nov 2026 ~14:45, the user, FOLab 3D view near cell 32, 0): a cell's own raised water shows a perfectly straight edge hanging in the air. "I DONT WANT TO SEE HOVERING WATER. IF THERE IS A LAKE, ALL EDGES OF THE RAISED WATER MUST BE HIDDEN OR IT ISNT A LAKE, PERIOD." Asked before. Rule: every cell with its own water above the world's level must have land above that water all along every edge of the cell where the neighbour's water is lower, or it loses its raised water.
- **Floating house** (22 Nov 2026 ~14:55, the user, nv-rs and FOLab 3D near cell 30, -1): a two-storey house with a porch stands above the ground, with daylight and a bank under its front. "must have missed the memo about floating houses too". groundfit.close_gaps was meant to end these (Waikiki 232 to 10 on 18 Nov). Sent with the water job: every building measured for daylight under its walls and fixed.
- **Naked edges on a rusted metal piece** (22 Nov 2026 ~16:40, the user, nv-rs, picture `docs/waikiki-report-naked-edges-1122.webp`): a big curved rusted-metal shelter on a hillside at night, made of thin sheets whose edges and missing back faces show. "none of our assets are supposed to have naked edges. this shit is very ugly". Not known yet if it is FOLab's (island set shelter?) or the game's. Sent to the island/models session.
  It was FOLab's lava rock B (ref +09E739, scale 6.7): the surface maker faced every triangle up, so half the rock's bulging
  sides faced in; the seam cracked; the foot was open. All three lava rocks are now closed solids with a skirt under the
  foot (0 open edges, test in `tests/test_islandset.py`), the 8 rocks that still stood over a drop taken out; picture
  `docs/waikiki-lava-rocks-closed.png`. Step handed to the story session 22 Nov ~17:30. Made, not yet seen in game.
- **Rule (the user, 22 Nov 2026 ~17:00):** rubble, roads and rocks must be CLOSED SOLIDS, no naked (open) edges, "so this is never ever a problem". Roads/rubble: the roads session; rocks: the island session; each with a test that fails on any open edge.
- **Rule extended (the user, ~17:10):** EVERY FOLab model, buildings and statics too, is a closed solid: "this isnt an xbox 360 ... i never want to see an incomplete shitty half model". Leaning towards replacing the game's half-models used in Waikiki: an audit list comes first. Sent to the own-models session (local_f90bace3).
- **Two scaffolds through each other** (22 Nov 2026 ~17:25, the user, nv-rs, picture `docs/waikiki-report-scaffolds-1122.webp`): rusty scaffold towers with plank ramps standing through/on top of one another beside a walled yard. "you placed two scaffolds through/on top of each other? please dont do this." Sent to the loot session (ramp towers / roof camps).
  Cause: rooftops.plan stood each raider camp's lookout tower by the gate with no look at the camp's two shanty stacks; 7 of the
  10 camps had the lookout through a stack (no other climbable pair anywhere: ramps, guard/bamboo/lifeguard towers all clear).
  Fix: `climbclear.py` (`part`: each lookout moved, with its finds, to the nearest clear level spot a fresh navmesh climbs to its
  hut; plants under it cleared; cells navmeshed), and rooftops.plan now refuses any climbable piece standing in another
  (`tests/test_climbclear.py`). Rehearsed on D:\FOLab-climb-b (7 pairs to 0, all 7 walked to the hut); step
  `D:\FOLab-climb\climb_into_waikiki.py apply` handed to the story session. Made, not yet seen in game.
- **Huáng lands** (22 Nov 2026 ~17:20, the user): "presence of pirates and random outsiders, it should be all huang around here" and "they should be speaking mandarin, or broken english in some cases". Sent to the people session: outsiders out of Huáng territory, Huáng lines in Mandarin (pinyin with the English meaning in brackets), a few in broken English.
- **Walks, can't run indoors** (22 Nov 2026 ~19:00, the user, nv-rs): entering a house, the character can only walk, not run; outside running works. Sent to the story session to find the cause (scripts, effects, encumbrance, or nv-rs losing Always Run on a cell load).
  Cause found (story session): 108 of the mod's own places (97 houses, 10 works places, Pele's Pipe) were copied with a game cell's water height (XCLW 14,095.9, from the Tops' penthouse and other wet rooms), about 6,700 units above their floors, so the game treats the player as swimming. Fix: those places set dry, and copies made dry by default with a health check. Installs when the game closes.
- **Huáng path looks terrible** (22 Nov 2026 ~19:30, the user, nv-rs, picture `docs/waikiki-report-huang-path-1122.webp`): "what on earth is this. the path looks terrible". Flat grey patchy paint, black basalt kerb lumps scattered loose across it, grass growing through. Sent to the people session to redo.
- **Doors still only usable at the edge, after the 21:26 door install** (23 Nov 2026 ~02:30, the user, nv-rs, two pictures:
  teal glazed leaf in grey liners on a concrete wall, no prompt at the middle, "Door to House" at the frame): "the VERY FIRST
  door i test after all that is still broken. the same exact way. you lied". The 21:26 fix was the blank-slab look only,
  never this. Cause (nv-rs's crosshair, fn_00631d60): a building's MOPP wall gets an exact ray, our door (layer 1, convex,
  no MOPP) only an NiPick of its drawn triangles; nearest wins, and our non-flush leaves sit at y 3.5-8.5 behind the wall's
  face (NoVac houses' collision at y 0 across the doorway, NVGoodSprhome02's at -5.8), so only the liners in front pick.
  Sent to the doors session: a check by nv-rs's rule at 5 x 5 spots per door, every door to 100%, then install.
  SEEN FIXED by the user for one door (23 Nov ~06:00, nv-rs-next, NoVac A ref 0A003B0C with the leaf brought in front of
  the wall, door_novac_a.nif e93174fe swapped in by hand): "door is fixed. proceed." The full step (every door) goes in next.
- **Naked edge on red rocks by a mountain door** (23 Nov 2026 ~06:20, the user, nv-rs, picture in chat: two tall red rocks over
  a dark rock mound at night, a plank frame between): "why is this edge naked". They are the game's Honest Hearts canyon rock
  NVDLC02RockCanyon16, stood by rockdoor.py beside each door into the mountain (Vault 50's back door, Pele's Pipe), sunk
  only 70-120; the game buries that model's open underside in canyon walls. Proposed: swap them for FOLab's closed lava
  rocks (islandset). The user: "ill fix them later, remind me" (by hand, 23 Nov ~06:25).
- **Stuck walking, nothing undoes it** (23 Nov 2026 ~06:40, the user, nv-rs-next, at 1136, 4625 'right by that broken cave'):
  loading another save clears it. Not water there: the outside cells round (0,1) are dry (-5632), Pele's Pipe and Vault 50
  dry. Still wet in the installed plugin (missed by the 108-place drying): 10 Works places at XCLW 14,095.9 (Works007,
  028, 065, 091, 098, 146, 150, 174, 91, Hale Noelani Works44): to dry next install. Cause of this report not found yet.
- **The map feels empty and hostile** (23 Nov 2026 ~06:50, the user, playing nv-rs-next): "random enemies just ... from the
  bushes, all over, there's nothing interesting, nothing to explore, no people to interact with yet. we added all these
  quests and people but it feels empty and all these encounters feel generic, might as well be random". Design feedback,
  not a bug: wildlife and hostiles everywhere, people and quests not met on the way, nothing that rewards going somewhere.
  Waits for the user's word on a plan.
  More (the user, same time): "player gets no breaks, no sense of progression, no consistent gear upgrades".
- **Vault climb's guardrails block the way up** (23 Nov 2026 ~07:00, the user, nv-rs-next, picture in chat: rusted road guardrails
  zigzagging up a steep green slope to the Vault, one length kinked across the path at a bend): "vault ramp needs work, it
  blocks access up". To look at: rails laid along the switchbacks cross the walkway at the turns. Waits for the user's word.
  Source: vaultgate.py guardrails() (GuardRailStraight01, RAIL_OUT 110 to the open side of each leg); at each turn-back the
  next leg's rails start where the last leg's walkway is, so a length lands across the way up.
- **Vault 50's entrance looks broken, daylight through the door** (23 Nov 2026 ~07:20, the user, nv-rs-next, picture in chat):
  "why does vault look like this?" The door is a copy of the game's VGearDoorR22, Vault 22's ruined, overgrown gear door
  (textures dungeons\vaultruined), stood as the game pairs it with Vault22Entrance (local -18,27,-4 vs the game's -21,25,-4).
  The game buries that portal's back in canyon rock and hill; at Ka'au nothing stands behind it, so the door's holes show
  sky and slope (and the climb's rail). Also 0 of 50 door-pick spots (the portal covers the leaf). Proposed: an intact gear
  door with the 50 plate (Vault 50 is kept clean), rock and land banked over the portal's back. Waits for the user.
- **Idea (the user, 23 Nov 2026 ~07:25):** "make parrots or indigenous hawaiian birds using the crows in fnv". First check the
  game has a crow (model, skeleton, animations: perched, hop, fly) to retexture and rescale, e.g. ʻiʻiwi (red), ʻapapane, nēnē
  (goose), ʻio (hawk), feral parrots. Waits for the user's word.
- **Huáng say English goodbyes** (23 Nov 2026 ~07:30, the user, nv-rs-next): "the huang all speak chinese, but say 'bye' and
  'see ya' when exiting conversation". The game's own GOODBYE lines for their voice type play. Fix: GOODBYE (and check HELLO,
  GREETING idles) lines of FOLab's own conditioned on the Huáng faction, said in Mandarin (zàijiàn, màn zǒu...), voiced like
  their other lines, Zhao Lei's in broken English. Waits for the user's word.
- **Cazador venom never ends** (23 Nov 2026 ~07:35, the user, nv-rs-next): "what ... is with cazador venom, it never ends".
  Vanilla stacks a dose per sting and wears off; if it truly never ends it's nv-rs's effect timing (unconfirmed). Also:
  cazadores (Mojave wasps) have no place on Oʻahu: part of the generic-wildlife feedback (worldlife by ground and tier).
  The user after (23 Nov ~07:45): "we might have our own kind of venomous bug, or put them in, but not randomly to poison the
  player. that kills fun". A venomous creature of the island's own, if any, only where it's a known danger with a reason
  (a nest, a cave, a quest), never scattered as random scrub wildlife.
- **No hurricane, no sideways rain ever seen** (23 Nov 2026 ~08:00, the user, nv-rs-next): "i dont think ive seen hurricane
  once ... just squall clouds and rain. our sideways rain never appears?" Even fw 0A0BEC34 (FOLabHurricaneWeather) shows only
  squall-like cloud and rain. To check: whether the big storm's steps ever run in a real save (bigdue), whether the rain
  activators (FOLabStormSheets/Scud/Fury) get enabled and draw in nv-rs, and whether the hurricane WTHR reads differently
  from the squall in nv-rs. Plus a debug item to start the peak. When usage allows.
  Found 25 Nov 03:00: the big storm's steps ran (the user's saves 20-22); the rain on you was made by PlaceAtMe at the
  game's start in Doc Mitchell's house and never left it (all four still there in Save 30), and the three weathers
  differed only in fog. Made (stormfix.py, `D:\FOLab-hurricane\hurricane_into_waikiki.py`, handed to the story session):
  persistent rain refs in the island world, the weathers plainly darker and closer step by step, the peak 6 h, the
  Storm Conch (`player.additem FOLabStormConch 1`), `set FOLabStormQuest.force to 1/2/3/4`. Not yet seen in game: open.
- **Huáng buildings have no far versions** (23 Nov 2026 ~08:10, the user, nv-rs-next, view from a ridge): "never did far
  buildings for Huang bldgs?" Right: meshes\folab\huang has 33 models and only 2 _lod.nif (settler: 11 of 16), so the halls
  vanish past the loaded cells. Fix: far versions for huangset's pieces (modelsets VWD), then the distant blocks again
  (lodobj). When usage allows.
- **Out of a door and inside a structure again** (23 Nov 2026 ~08:20, the user, nv-rs-next, picture: arrived under a rusted
  lean-to's posts and roof, a corrugated wall behind, clothesline): "how often have i pointed out this same issue, i exit an
  interior and im inside a building??" Third time (21 Nov doorclear, 22 Nov ways-in arrivals). Needed: one check of EVERY
  door's arrival point against everything solid round it (indoors.Buildings covers buildings, not shacks, lean-tos, scaffolds
  or anything placed later), run after every step that places things, failing the build. Spot not yet known.
  Spot (the user, ~08:25): x 96192, y 58800 (FOLabWaikiki, cell 23, 14). Fix this arrival first.
  The user (~08:30): "check all shacks like this one too. they all seem to have the same exact interior. and they always
  put me inside the shack when i leave". So: every shack-type building's door, arrival outside the shack's own footprint
  (arrive_out from the shack's real outline, not a step from its door); and the shacks' insides varied (roomvary only
  varies copies of one place it finds as twins: check shacks were covered, else give them several insides).
- **The map ends in a straight edge at the north** (23 Nov 2026 ~08:35, the user, nv-rs-next, x 70509 y 102280, cell 17, 24):
  land stops on a straight line into flat water, dark far hills beyond. "why does the map end here? there seems to be more
  north of mini map? didnt do the far terrain or soft barrier we talked about". To do: grow the world (or ground) north to
  where the map shows land, far terrain for it, and the soft barrier at the world's edge. When usage allows.
- **FOLab's own hotel floating, its shadow on the grass under it** (23 Nov 2026 ~08:45, the user, nv-rs-next, picture: a long
  front with three windowed bays standing above the lawn, a gap and shadow beneath, a Huáng pagoda and Shouwei beside):
  "youdid it again". Second report of a raised hotel (22 Nov). Needed: every FOLab building (own sets included, not only
  catalogue buildings) measured for daylight under its walls after every step that moves ground, failing the build.
  More (the user, ~09:00, second picture: a many-storeyed block on a raised platform, ground falling away under one end):
  lowering it buries the platform on the high side, so the fix is the ground raised to the platform's foot along the open
  side (as groundfit.close_gaps does for catalogue buildings), not moving the building. The user: promised on 22 Nov,
  nothing was tried. Owed, not the user's to fix.
- **Moana's inside full of gaps and missing sections** (23 Nov 2026 ~09:10, the user, nv-rs-next, picture: a hotel corridor
  of the game's kit, walls and ceiling panels missing, floor ending on a drop, the corridor seen through the gaps): "moana
  interior very glitched, full of gaps and missing sections. needs much work". The Moana's floors (hotelfloors.py) were
  never walked or looked at in game. Needed: every hotel floor checked for open edges and holes (kitplan walk_check,
  open_edges) and seen before it counts. Open.
- **Dr. Albright's shop doesn't open** (23 Nov 2026 ~09:15, the user, nv-rs-next): "you attempt to trade and it never opens
  a screen". waikikilife's "Let's trade." opens barter by a result script (ShowBarterMenu), never seen to run; the castaway
  quest notes an INFO result script that never ran in game either. Likely: result scripts on our dialogue lines don't run
  (nv-rs or how we write them). Same for the four storekeepers by the Royal Hawaiian. Open.
- **Vault 50's new door has leaves through it** (23 Nov 2026 ~14:30, the user, on docs/waikiki-vault50-door.jpg before install):
  "the vault door has a bunch of leaves clipped into it". Sent to the doors session: ivy/leaf triangles of the entrance copy
  inside the door's swept volume out, plants touching it cleared, new picture.
- **Vault 50's door and climb look rough** (23 Nov 2026 ~14:40, the user): "gotta tidy up the foliage around that door, the
  path up the vault, both looked rough". Sent to the story session (vaultgate): plants off the path, turns, landing, rails
  and the door's swing, the edges dressed with care, no grass on the path; pictures before and after.
- **Ground paint changes in hard straight lines on hills** (23 Nov 2026 ~15:00, the user, FOLab 3D at cell 23, -2): pale sand
  patches with straight edges against rock and grass along quadrant/cell lines on steep hillsides: "the types of ground paint
  shift abruptly and you see straight lines between types on hills". Sent to the land session: cause, smooth blends across
  quadrant and cell edges, no sand on hillsides, counted before/after, pictures.
- **Huáng goodbyes still English** (23 Nov 2026 ~18:00, the user, nv-rs-next, after the 14:37 install with huangtalk's 117 lines): "I say bye and they say 'Bye' or 'see ya' in English, despite speaking only Mandarin in dialogue". Our GOODBYE lines lose to the stock ones. Sent to the interiors session: find why from the plugin and nv-rs's dialogue code, fix, and the same for all people's lines.
- **Can't leave the Kilauea lobby** (23 Nov 2026 ~20:00, the user, nv-rs, screenshot: glass shop-front, four leaves, bronze frame; console pick 0A049AB3 = kilauea_open.nif, the building model): "i cant leave kilauea thru these doors. are you sure doors are fixed properly". The glass the player sees is drawn in the building model; the real door (+04A5EF) is elsewhere or covered. Sent to the doors session.
  Found (the user, second screenshot): the lobby's exit "Door to Waikiki" stands on the OUTSIDE face of the glass front, on the terrace by the lava planters; from inside there's only glass. "the exit has to face inside when inside". Fix: exit on the lobby side, facing in; check the Royal Hawaiian's and Moana's too.
- **The Blue Lagoon hotel still floats on its wings** (23 Nov 2026 ~20:30, the user, installed da004d65, screenshot: five-storey concrete block, the right wing hanging over grass with daylight under it): "I've asked about the Blue Lagoon many, many times ... a building would not hover like this on its wings ... I have asked many many times since yesterday about this hotel." The floats fix named the wrong building (a shanty at 19,17) as the user's and measured this one as fine (whole-building lowest point). Sent to the land session: find it, measure per wall, ground raised or the model's wings carried down into the ground, and the per-wall measure over every building.
- **The new land looks bare: did it get a plant pass?** (24 Nov 2026 ~11:00, the user, nv-rs-newest, Save 24 build 01b4b368, night, 60 fps; picture `docs/waikiki-report-bare-hill-1124.webp`: a smooth grassy-textured hill with three lone palms, a road, nothing growing between): "did the new land get a plant pass? this looks pretty empty". Spot not yet known (if north: the new land). Measured from the build: the north's 4,620 cells have 15.7 plants a cell against the old land's 53.4 (27 things a cell vs 73). The north got only osmdress's planting in the grow job; not the passes the old land had after (understory fill, plantgrass's engine grass, plantsplit's budget and seating, farplants). Open.
  More (the user, same time, second picture over a lake toward Huáng tents, ridge behind, palms and a wreck): "the land looks good so far, but it definitely needs more plants, more stuff to do, more life". Plants to the old land's level (the passes above, under the draw budget); stuff to do and life: the north-life session (Kailua and Kāneʻohe people, markers, guards, trade) and the gap map's empty stretches (`docs/waikiki-gaps/`).
- **The Kilauea seen from outside still shows the old casino** (24 Nov 2026 ~11:15, the user, nv-rs-newest build 01b4b368, 41 fps; picture `docs/waikiki-report-kilauea-outside-1124.webp`: from a doorway, rows of flat red-and-yellow slot boxes on a bare floor, dark block walls, a mottled ceiling): "view from the outside of the kilauea is still the same. needs updating to reflect whats now inside". The view from outside still has the old stand-in slots, not the casino floor made 23-24 Nov (kilaueafloor, kilaueapeople). Sent to the richer-interiors session. Open.
- **Casino people: same outfits, standing on the bar, 21 fps** (24 Nov 2026 ~11:20, the user, nv-rs-newest build 01b4b368, inside the Kilauea's casino; picture `docs/waikiki-report-casino-people-1124.webp`: two men in the same orange hibiscus shirt and pale trousers standing ON the round bar's counter, a third on a table by the stage, a woman in the printed dress walking; 21 fps, max 68 ms): "outfits need more variety. people standing on bars. etc". Sent to the doors session (kilaueapeople). Also: 21 fps in the casino. Open.
- **Naked edge at the casino stage's end** (24 Nov 2026 ~11:25, the user, nv-rs-newest build 01b4b368, the Kilauea casino, 24 fps; picture `docs/waikiki-report-casino-stage-edge-1124.webp`: the lifted stage's tiled front stops in a bare cut edge, its wooden deck runs on as a thin sheet over the floor to the lava-rock planter): "naked edge on the stage end. we either need to close it off, or create a new piece that can mask the edge and sit nicely inside this casino interior". Sent to the richer-interiors session (kilaueafloor). Open.
- **Floating marble frames outside the Kilauea lobby** (24 Nov 2026 ~11:30, the user, nv-rs-newest build 01b4b368, looking out through the casino's green glass, 29 fps; picture `docs/waikiki-report-kilauea-floating-frame-1124.webp`: a dark green marble two-bay frame with a tall column hangs in the air over the plaza, the city's shacks beyond): "what are these floating elements outside the lobby? they arent supposed to be there outside". Likely left from the open Kilauea's fins/frames cut at the casino's glass (KIL_FIN_OUT, 23 Nov). Sent to the richer-interiors session. Open.
- **The Pip-Boy map's arrow and markers in the wrong place** (24 Nov 2026 ~11:40, the user, nv-rs-newest build 01b4b368, by Battery Randolph on the coast; pictures `docs/waikiki-report-map-arrow-186.webp`, `-187.webp` with their red circle where they are): "the map feels off ... the minimap arrow should be by the coast facing diamond head". Cause found: the game puts a point at its fraction of MNAM's cells times 51/64 plus 13/128 (FalloutNV.exe 01075010/01075008, nv-rs MapMenu::WorldToMapCoord), leaving a border for the frame; FOLab's worldmap filled the whole picture, so everything sat pulled toward the middle (since the first map, 20 Nov). Fixed in `app/worldmap.py` (land drawn in the middle 51/64; `tests/test_worldmap.py` checks the exe's numbers), before/after `docs/waikiki-map-fix/markers-before-after.png`. Not yet redrawn in Waikiki or seen in game. Open.
- **No way out of some conversations** (27 Nov 2026 ~18:05, the user, nv-rs-newest build aadb67b3, F12 reports 001 and 002 at the Koko Marina Refugee Camp, cell 22, -7): FOLabKokoRefugee2 offers only "Heard anything? / What's new? / Tell me about this place."; "I can only exit conversations with an option". Refugee1 has the game's "Time for me to go." (GOODBYE INFO 0x1751C5, GenericAdult), which is only for the game's adult voice types (GetIsVoiceType); 69 of the mod's own NPC_ have voice types 0x94EEC/0x94EED outside that list. Sent to the story session: a goodbye of the mod's own for every speaker without one, audited. Also seen: the lauhala sun hat's brim covers the eyes (picture first, waits on the user). Open.
