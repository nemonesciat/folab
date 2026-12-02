# Vault 50, redesigned: a design for the user (25 Nov 2026)

Everything here is a **proposal** for the user to say yes or no to. Nothing is built from it yet.

The user's words behind it:
- "Can start adding people, an overseer (instead of a council), designing what the inside and the altar and unique things look like, etc. Need to make this one look good ... make sure that the vault actually looks good on the inside too. If we need to consider our own unique interior for it, maybe that would be better, if you think you can do a better job than the in game pieces. Remember that this should be a big and impressive vault."
- The questline: "C leading into B".

Pictures:
- `waikiki-vault50-section.png`: a cut through the whole vault.
- `waikiki-vault50-levels.png`: each level from above, with the questline's moments pinned.
- `waikiki-vault50-reactor-hall-concept.png`: the reactor core with the goddess and the altar before it.
- `waikiki-vault50-atrium-concept.png`: the great atrium cut in half, its shape only (no pictures on it yet): five ring galleries round the well, two glass lifts, the Overseer's bridge and office over the well, a shrine on the well's floor.
- `waikiki-vault-goddess.png`, `waikiki-vault-altar.png`: those two pieces on their own.
- The Vault as it stands now, from FOLab's 3D view: `vault50-now\` in the Workshop's notes folder.

## Why not the game's pieces alone

The game's vault kit is 256-unit squares. Its tallest pieces, the atrium galleries, are about 690 high: two storeys and no more.

The Vault as laid now shows the limit:
- the "atrium" is a two-storey box with balconies;
- the "reactor" is a flat hall 256 high with consoles and no reactor in it;
- the rooms are big, grey and sparse.

So the design mixes the two:
- **FOLab's own shells** for the three spaces that must impress: the great atrium, the reactor hall, and the Overseer's office on its bridge.
- **The game's vault kit** for corridors, quarters and workrooms, where it reads right, lit warmer and furnished densely.
- **The game's own NVLucky38Reactor** as the heart of the reactor hall. It is the Lucky 38's reactor core, the biggest the game has: 2,040 tall and 1,281 across, with its own catwalks and stairs.

## The layout (down the crater wall)

| Where | What is there |
|---|---|
| **Gear door landing** | The intake: a receiving desk, gear lockers (where a captive's things go), a guard post. |
| **The great atrium** | FOLab's own shell: five ring galleries round an open well, about 1,800 across and 1,500 deep. Lifts and stairs; a shrine niche on each level (a small goddess, offerings, candles, red-amber light). The Overseer's office hangs over the well on a glazed bridge at the top. |
| **Level 1: the favoured** | The Overseer's office and suite, the founders' suites. |
| **Level 2: life** | The feast hall, the schoolroom, the clinic (medicine for trade), the chapel of the core (the daily rite). |
| **Level 3: work and trade** | The Pip-Boy workshop, the cell charging room (the power trade), the armoury, the trade office (the tally of people bought and what was paid), the engineers' bench. |
| **Level 4: service** | The kitchens (ordinary), laundry, the servants' quarters, the unfavoured's bunks with the lottery board, the back door to the cliff trail. |
| **Level 5: the way down** | The holding cell (the chosen wait), a store of offerings and candles, a guard post, the procession corridor. |
| **The reactor hall** | FOLab's own shell, about 2,400 high, round the Lucky 38's core. The goddess, about 600 tall (2.6 times the piece already made), stands on a dais before it, with the altar of glowing rock at her feet. The offering walk climbs the core's catwalks. Reactor control sits above, glazed: the engineers, the Directive archive (Science 100) and the override. |

The size: about 45 rooms on five levels plus the hall. The draw count would be kept under that of the game's busiest places (about 2,000 in view).

## The altar and the faith (the Vault's own making)

The goddess and the altar are made already (vaultshrine.py), so they don't have to be built twice:
- **The goddess:** a figure of dark rock with glowing seams, a robe falling to a pedestal, arms open over the altar, hair of fire.
- **The altar:** a block of the same rock with a basin of glowing lava, and the game's animated fire on it.

Their look is a proposal: nothing is taken from real Hawaiian worship (no kiʻi, no heiau, no real goddess's likeness).

The faith's dressing through the Vault:
- shrine niches on every atrium level;
- red-amber light only near shrines (the Vault stays lit and clean elsewhere, as decided);
- offering shelves of food and flowers;
- painted flame bands on the vault walls in the reactor hall and the chapel, FOLab's own pictures.

Unique things (all proposals):
- **The Overseer's key.**
- **Small goddess figurines:** ember-glass, something to find, misc items.
- **The Core Monitor's offering schedule:** the terminal already written.
- **The lottery board:** a terminal listing the unfavoured, and who goes next.
- **"Liturgy of the Core":** notes, or holotapes.
- **The engineers' notes:** their doubts, pointing at the radar dome's cargo and the Missouri's logs.
- **Vault 50 jumpsuits:** FOLab's own picture, a small flame sigil on the back.

## The people (built only after the user sees this)

Every group below is to be voiced (Chatterbox).

| Who | Where they live | Where they work or gather |
|---|---|---|
| **The Overseer** (replaces the council) | the Overseer's suite | the office over the well, choosing who is offered and handling the trade's politics |
| **The faith's keeper and the believers** | founders' suites and level 2 | the chapel of the core, the shrine niches, the offering at the altar |
| **The engineers (the doubters)** | level 3 | the engineers' bench, reactor control |
| **The servants** | the servants' quarters | the kitchens, laundry, feast hall, everywhere on chores |
| **The unfavoured** | their bunks on level 4 | the lottery board, the worst work |
| **Those held (the chosen)** | the holding cell | (they wait) |
| **Guards** | the guard posts | the intake, the holding cell, the procession |
| **The families' young** | the suites | the schoolroom |

Names come from the story session, for the user. The questline's dialogue is to be written with the quests session (heldwatch.py's author), once the user has seen this design.

## The questline in the layout: C "Bought and Brought" leading into B "Faith and Fission"

The pins match `waikiki-vault50-levels.png`.

| Pin | Where | Moment |
|---|---|---|
| C1 | the Natatorium cages | A captive, or the catchers' guard. Built: heldwatch.py. |
| C2 | the handover at the ship, then up the Pālolo valley road | The waystation and its cages are built; then the ledge path. |
| C3 | the gear door's intake | The receiving desk; taken captive, your gear goes in the intake lockers. |
| C4 | the trade office | The tally of people bought, and what the Vault paid. |
| C5 | the holding cell | You meet the chosen, as a guard on duty or as one of them. |
| C6 | the back door | The servants' way out, to the cliff trail. |
| B1 | the Overseer's office | The politics; the lottery. |
| B2 | the altar before the core | The scheduled offering, which you can witness. |
| B3 | the engineers' bench | The doubters. Fetch the radar dome's Vault-Tec cargo (the Waiʻalae Nui stop) and the Missouri's engine-room logs (built: missouriterms' power log). |
| B4 | the chapel of the core | The believers: keep the rites and the trade. |
| B5 | the unfavoured's bunks | The lottery board: who goes next. |
| B6 | reactor control | The endings. The Science fix: the archive and the override. The faith's ending. The two sides breaking open in the atrium. Or blowing the Vault up, with high Science and Explosives (the user, 25 Nov): an overload set at the core, then a run up through the atrium's five levels to the gear door, the atrium's galleries coming down behind you. |

**The Pālolo leg (the user's chosen way in), planned with the game's own commands** (nv-rs runs no extender):
- **As a guard:** the catchers' captain takes you on at the waystation. You walk the captives up the Pālolo road and the ledge path with the escort (travel packages to markers on the road), to the gear door's intake, then on duty at the holding cell.
- **Taken captive:** letting the catchers take you fades out. Your gear goes into the intake lockers (`RemoveAllItems` to the locker), and you are moved into the holding cell (`MoveTo`). Getting your things back is part of getting out.
- **Either way, C ends at the holding cell, and B starts there:** the chosen, the believers who come to prepare them, and an engineer who doesn't believe.

## One great Vault: the spine (after the user's "the vault layout needs work")

Everything hangs off one line you can follow: the gear door, the intake, then the great atrium (the lifts and the ring galleries going down five levels), then the procession corridor, then the reactor hall. From any gallery you can look across the well to the other wings and up to the Overseer's bridge; from the well's floor you look up through all five levels.

Wings open off the galleries by purpose, one purpose to a quarter of the ring:
- **Level 1:** the Overseer above, the favoured families' suites.
- **Level 2:** the families' life: the feast hall, the schoolroom, the chapel, the clinic.
- **Level 3:** work and trade: the workshops, the cell charging room, the trade office, the engineers' bench (their open workplace).
- **Level 4:** the servants' quarters and the unfavoured, service below the families.
- **Level 5:** the holding cell, near the reactor.
- **The engineers' hideaway:** behind the reactor control room, a cable gallery reached from level 5 through a maintenance hatch (Repair or Lockpick).

## Rooms sized to what is in them (never a hangar with one bed)

| Room | Size (game units) | What fills it |
|---|---|---|
| A founders' suite | 512 x 512 | a queen bed, wardrobe, a sitting corner, a shrine shelf |
| The Overseer's suite | 768 x 512 | a bedroom and a study |
| The Overseer's office | 512 x 384, glazed to the well | desk, terminal, a model of the reactor, the offering schedule on the wall |
| The feast hall | 768 x 512 | one long table for 16, sideboards, a serving hatch to the kitchens |
| The schoolroom | 512 x 384 | rows of 8 desks, a chalkboard, a globe, a shelf of readers |
| The chapel of the core | 512 x 512 | benches facing a small goddess and a lava basin |
| The clinic | 512 x 384 | 2 beds, an operating table, cabinets |
| The Pip-Boy workshop | 512 x 384 | benches along the walls, a parts rack, a test console |
| The cell charging room | 512 x 512 | racks of charging cells, a loading cart |
| The trade office | 384 x 256 | a counter, a ledger terminal, a strongbox |
| The servants' quarters | 768 x 384 | 12 bunks in rows, footlockers, a wash corner |
| The unfavoured's bunks | 512 x 256 | 8 bunks, close; the lottery board by the door |
| The kitchens | 512 x 384 | ranges, prep tables, a scullery, a pantry |
| The holding cell | 384 x 256 | 4 cots behind bars, a bucket |
| The engineers' hideaway | 256 x 384 | a cot, a bench of tools, the doubters' notes, a radio |
| The reactor hall | about 2,000 x 1,600, 2,400 high | the core, the goddess on her dais, the altar, the offering walk, reactor control above |

## Ways through (the user: "adding lots of options for stuff makes the game interesting")

| Step | Ways through |
|---|---|
| Getting in | Go along as the catchers' guard (Speech, or pay them); let them take you as a captive; sneak up the Pālolo road and the ledge path; force the gear door (Science, very hard, at its panel); come up the cliff trail to the back door. |
| The intake (as a captive) | Get your gear back from the lockers: Lockpick, Sneak, Speech with the guard, or kill him. |
| Out of the holding cell | Lockpick the bars, Repair the door's motor until it opens, talk a guard round (Speech), wait to be taken to the offering and break free there. |
| The believers | Speech to be trusted; keep the rite (be at the offering); bring them offerings from outside (trade). |
| The engineers | Find their hideaway (Repair or Lockpick at the hatch, or follow one at night); earn their trust with the radar dome's Vault-Tec cargo and the Missouri's engine-room logs, or with Science alone. |
| The Overseer | Talk (Speech or Barter on the trade); blackmail (the trade office's ledger); kill. |
| Endings | The Science fix (the override); the faith's ending (keep the rite and the trade); the two sides breaking open (lead one side against the other); blowing the Vault up (below). |

## Blowing it up (the user: "add an option to also EXPLODE the vault with high science and explosives. as an alternate")

- **Where it's set off:** reactor control, then the core itself. Science 75 to open the override and set the overload, and Explosives 75 to set charges on the core's coolant feeds, as the game reads both skills (proposal: the user may want them higher or lower).
- **The people:**
  - **Warning them:** sound the evacuation from the Overseer's office, or tell the engineers and the servants, and they head for the gear door and the back door with you.
  - **Not warning them:** they are caught.
  - Which you chose is remembered by the people who got out, and by the pirates.
- **The run:** a countdown from the core, up through the atrium's five levels with the galleries coming down behind you, out of the gear door. The game's own commands only: a timer in a quest script, the explosion and screen-shake effects, the atrium's ways closed by enabling rubble.
- **The aftermath:**
  - Kaʻau Crater changed: the gear door blown out, smoke for days, the lights on the mountain gone.
  - The trade's end: no more power cells, medicine or guns. Places that paid in people now have nobody to sell to; places that lived on Vault power go dark.
  - Who blames you: the pirates (their captains are the Vault's own), the Kahuna's court (its tribute's market gone), and the believers who got out. Some below call it freedom.
  - It is ending 1, "bring the Vault down", made literal.

## What the user is asked

1. **Own shells plus the game's kit, as above:** yes or no?
2. **The goddess and the altar's look:** as made, or changed? Should the goddess have a name in the faith?
3. **The Overseer:** who they are, man or woman, believer or cynic. The story session drafts this for the user.
4. **The size:** five levels and about 45 rooms. Bigger, or smaller?
5. **The two ways in:** both (guard and captive)?

## What exists now

- The live Vault has had the old story taken out: the kitchens are ordinary and the cold store is a holding cell (the small step).
- The offering hall is not in the live mod. It waits for this design.
- Made for it already, not placed:
  - `vaultshrine.py`: the goddess, the altar, their pictures;
  - `tools/vault_sacrifice_into_waikiki.py --hall`: the Core Monitor and the Directive archive terminals.
