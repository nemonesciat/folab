# Waikiki: story and worldbuilding plan

**Agreed by the user on 19 Nov 2026.** Building can start from it; what is still open is listed at the end.

The plan for who lives where on the Waikiki map, what each place is, and the storylines that tie them together, so
that people and places can be put in before the city's one long navmesh run. **Only what the user has said or chosen
goes in here.** The older lore notes (`waikiki-lore.md`, `waikiki-lore-additions.md`) hold a lot of brainstormed detail
the user doesn't recognise: none of it counts unless the user picks it.

Marks: **[decided]** the user has settled it. **[proposed]** suggested, not yet confirmed. Cells are the map's grid
squares (x, y) on FOLabWaikiki (cells -37..46 east-west, -20..24 south-north), worked out from the map's own street
file and height file; a cell named for a road is where that road ends highest.

## Settled so far

- **No super mutants on Oʻahu. [decided, 18 Nov 2026]** The mountains' dangers are the jungle, mutated animals and
  plants, feral ghouls, the weather, and people.
- **The court is a tourist-trap kingdom, not old Hawaiʻi. [decided]** Two centuries of resort hotels, postcards and
  American servicemen are what survived, so the "kingdom" is an imperfect imitation of Hawaiian royalty as tourism
  sold it: tiki, luau, hotel pageantry. Plain English words in game; no Hawaiian court titles to learn.
- **The Kahuna rules Waikiki. [decided]** The ruler is called the Kahuna, the word as English uses it ("the big
  kahuna", the man in charge). He holds court in the Royal Hawaiian hotel (cell -24, -7). His right-hand man runs the
  guns and the deal with the pirates from the battleship off the Natatorium (-21, -11). No third figure: just
  the Kahuna and the Captain (decided 19 Nov 2026).
- **The battleship is the USS Missouri. [decided]** She keeps her name. (The lore notes' renaming to the Kentucky or
  the Illinois is dropped.) Her story stands otherwise: brought back into service, coming home from the east, beached
  on the reef after the downtown blast.
- **A world of its own. [decided, 19 Nov 2026]** The east side of Oʻahu, self-contained: no New Vegas factions or
  people, no super mutants. Every detail has to agree with every other.
- **The wall in the west is a clean separation. [decided, 19 Nov 2026]** Tall enough that you know it divides here.
  Ground Zero (downtown, Pearl Harbor) will one day be a world of its own, entered through the wall; until then it
  is seen only as distant ground and ruins past the wall, and that distant view matters a lot. The history draft
  (`waikiki-history-draft.md`) is the user's liked ground to build on.
- **Where the wall runs. [decided, 19 Nov 2026]** The map's south-west corner holds part of downtown Honolulu
  (Downtown, Chinatown, the Capitol district, Kakaʻako, the harbour piers: about cells -37..-32, y -1..9). The wall runs
  from the sea off the Kakaʻako shore (about -32.4, -3.2, a breakwater out to deep water) north round downtown and Chinatown (-32.6, 4.6; -33.6, 8.6; -35.6, 9.6)
  to the map's west edge (-36.7, 10.4), then up that edge through Kalihi to the mountains (-36.7, 24.9). Downtown
  stands beyond it: real ruins you can see and never reach. Kalihi stays the court's border land, guarded from Alewa
  Fort. Sketch: `waikiki-wall-proposal.png`.
- **The north is the Huáng's. [decided, 24 Nov 2026; replaces the dead north below]** The user: "north is huang. we did
  away with dead north idea when we grew map", "more of the north map can be wild too now, but along the coast will be
  settled plantations and such, maybe some pirate activity too". So Kailua and Kāneʻohe are Huáng towns, the windward
  coast their plantations, the high ground inland wild; a little pirate activity on that coast is possible (not yet
  placed). Who holds the Pali and the other checkpoints: still the user's to say.
- ~~**Kāneʻohe was bombed too. [decided, 19 Nov 2026]**~~ (superseded 24 Nov: see above.) The Marine base just north of the map took a bomb; the trade
  winds (from the northeast) carried its fallout south-west over the Pali and down into downtown, missing Waimānalo
  and Waikiki. The north beyond Waimānalo and the Pali road are a second dead zone. How the edge keeps people out:
  see "The edges" below.
- **Keep it small and leave no dead ends. [decided]** Not so many places that the map feels crowded. Every road leads
  somewhere.

## The ridge roads [decided, 18 Nov 2026]

Ten switchback roads climb fingers of the Koʻolau. Six end in a settlement and four in a small stop (one building or
camp with a person, a secret or a fight). Every ridge end is also a trailhead onto the Crest Trail.

| Ridge (road) | Cell | What's there | Holds it |
|---|---|---|---|
| Alewa Heights (Alewa Dr) | -30, 18 | **Settlement: Alewa Fort.** The wall's hill fort, looking west over Ground Zero: the Kalihi lord's soldiers and his scouts into the ruins | the court |
| Pacific Heights (Pacific Heights Rd) | -26, 13 | *Stop:* a signal beacon, one of a chain of fires that warn Waikiki of pirate sails | the court |
| Tantalus / Round Top (a loop road) | -18, 13 | **Settlement: the Heights.** Ghoul aristocrats in their old mansions; they paid for the Vault and never got in | exempt |
| St. Louis Heights (St. Louis Dr) | -14, 2 | *Stop:* a watcher's hut over Pālolo; a man who counts who is marched up the slave road and sells what he sees | himself |
| Maunalani Heights (Wilhelmina Rise) | -10, 0 | **Settlement: the Tanks.** People living round the old city water tanks; whoever holds them holds Kaimukī's water | the court |
| Waiʻalae Iki (Halekoa Dr) | -4, 1 | **Settlement: the Holdouts.** People who refuse to pay anyone, walled, with trapped trails | no one |
| Waiʻalae Nui (Laukahi St) | 0, 0 | *Stop:* a pre-war radar dome and a crashed Vertibird with Vault-Tec delivery papers aboard | wild |
| Hawaiʻi Loa Ridge (Puuikena Dr) | 6, 1 | **Settlement: Loa Gate.** A shanty town inside an old gated estate (the real ridge is gated); it pays both sides and sells anyone | both |
| Mariner's Ridge (Kaluanui Rd) | 22, 4 | **Settlement: the Crow's Nest.** A pirate crew's hill camp watching Maunalua Bay and the marina | pirates |
| Kamehame Ridge (Kamehame Dr) | 30, 5 | *Stop:* a Huáng watchtower, their only post on the city side, looking down on the "barbarians" | the Huáng |

**The Heights [decided, 19 Nov 2026]:** the old rich who paid for places in the Vault and were shut out when it
sealed. They remember being shut out, but don't know what goes on up there: the Vault stayed sealed a long while, and
they have only heard rumours. Any chance of being let in, looking as they do now, is gone. They hate the Vault, and
may try to draft you into getting in somehow. **What for [decided, 19 Nov 2026]:** they want in. Not for what they
paid: they know it is still there 200 years later, going strong with lights and defences, while they have lived out
in the waste, and they feel taking it for themselves would give them the comfort and security denied them so long.
They don't know where its prosperity comes from.

**The Kalihi lord [decided, 19 Nov 2026]:** holds Kalihi and the wall for the Kahuna from Alewa Fort. Too close to the
court to be disloyal, but powerful in his own right, and he keeps the secrets of Ground Zero to himself: what his
scouts find beyond the wall goes no further than him.

**Loa Gate [decided, 19 Nov 2026]:** a market and the den of all the scum on the island: rogue pirates, random
scoundrels, Huáng outcasts, Vault outcasts. The only glue holding them together is their common revulsion from the
world outside. More a separate city in the hills for scoundrels than a shanty town: it has deceptively more manpower
than its outsider standing suggests. Its leader may be a charismatic founder (a Romulus) who built a city on the hill,
and Loa is growing into a swelling rival power the Kahuna can't face openly.

**The Holdouts [decided, 19 Nov 2026]:** "taxes due" people: owing, behind, refusing. If you side with the Kahuna,
your task may be bringing them to tribute.

**Rising with a side [decided, 19 Nov 2026]:** part of winning Waikiki over is helping bring the Holdouts back to
tribute and helping the Kahuna take the Kāhala Hotel and the fief round it (the pirates' land stronghold, nearest
Waikiki). To rise with Loa Gate instead, you take Kāhala for Loa.

**The Kahuna and the truth [decided, 19 Nov 2026]:** he can only guess what happens to the people sold, which is
nearly knowing, but he does what he must to keep his position secure. He has no direct knowledge or evidence, only
rumours and conspiracy talk; he has never been to the Vault, secretly or otherwise.

**The Vault's hand [decided, 19 Nov 2026]:** it plays on and manipulates the factions below without directing them
openly. The rise of Loa's Romulus, and the island's other troubles, may be its manipulation, experimenting and
manoeuvring.

**The balance of power [decided, 19 Nov 2026]:** Waikiki is not as powerful as it lets on (the guns don't work, and
more). The pirates are the island's raider faction: everywhere and disorganised.

## The Crest Trail [decided, 18 Nov 2026]

One long path along the top of the Koʻolau joins every ridge top, and leads on to Kaʻau Crater (the Vault, about cell
-3.6, 13.3; measured 19 Nov 2026) and to the Huáng's secret cliff trail down the windward side. **Kept wild, as the real crest is:** a knife edge
a metre or two wide in places, mostly in cloud and wind, deep mud, ferns and ʻōhiʻa forest, rope lines strung by
whoever uses it, broken here and there so the way drops down a side ridge and climbs back. On a clear day both sides of
the island show at once. The real southern crest has no proper trail: experienced hikers only, and people have died.

**The ridge is still a wall. [decided]** The crest splits the island (the Huáng's Great Wall), so the trail is a
precarious way along it, never an easy road over it. Going along the top is hard; getting down the windward side is
harder still, and only by the Huáng's secret cliff trail.

## Where each side stands [decided, 19 Nov 2026]

The territory map is `waikiki-territories.png` (the user found the split sound, 19 Nov 2026; the lines between
areas are guesses drawn round each place). The last five areas, settled 19 Nov 2026:
- **Mānoa pays the Kahuna:** Waikiki's breadbasket, the best water and farmland near the city, so the most watched
  and the most squeezed.
- **Waiʻalae Nui is wild:** empty jungle between the Holdouts and Loa Gate, where catchers hunt; the radar dome stop
  at its top.
- **Niu and Kuliʻouʻou pay both:** squeezed between Loa Gate and pirate Hawaiʻi Kai; poor, jumpy, sell you first.
- **Makapuʻu is the settlers' gate:** where the coast road enters their land, their one gate for trade with outsiders,
  watched from the lighthouse.

| Who | Where | Cell |
|---|---|---|
| The Kahuna's court | the Royal Hawaiian | -24, -7 |
| The Captain and the guns | the Missouri, off the Natatorium | -21, -11 |
| Pirates on land | the Kāhala Hotel: their stronghold, nearest to Waikiki, where the two sides meet and trade | -4, -9 |
| Pirate boats | Koko Marina, Hawaiʻi Kai: boatyard and harbour for the small boats | 20, -6 |
| The Flotilla | moored in Maunalua Bay, between Diamond Head and Koko Head, in sight of Waikiki and the marina | about 13, -9 |
| The Vault | Kaʻau Crater; the slave road up the Pālolo valley road (Waiomao Rd) to its door | -3.6, 13.3 (the bowl; road from -7, 6) |
| The settlers | their beached ship at Waimānalo Bay; farms round Waimānalo town; a border post facing the dead north | 22, 19 and 18, 16 |
| The wall's guard | Alewa Fort, top of Alewa Drive | -30, 18 |

Plus the ridge settlements and stops below.

## The settlers and the trade [decided, 19 Nov 2026]

- **Why they sell people, though they need nothing from outside: it's the price of being left alone.** The only way
  down the windward side is their secret cliff trail, so runaways from the Vault come down into Waimānalo; so do
  unwelcome outsiders who cross north of the mountains (all outsiders are barbarians to them). A stranger hiding in
  their fields would bring the pirates, and the Vault's own, over the ridge. So, by a quiet pact made long ago, every
  runaway and every unwelcome outsider is caught and handed to the pirates at Makapuʻu, and the pirates and the Vault
  leave Waimānalo alone: no raids, no catchers, no tribute. They take nothing for it, so they stay the one side whose
  power is its own.
- **They know the Vault's secret:** the runaways tell them before they're handed over. They know what they send
  people back to and do it anyway: better complicit than next.
- **The Castaway among them:** you can get on with them to an extent but will never be fully accepted; you must at
  least be free to walk round Waimānalo and do things. The Pip-Boy may let you get away with it, a "mandate of
  heaven" (data on the hand): you're no common rabble to be sold. Lose standing with them and you are quickly
  unwelcome, then hostile.

## The settlers' land: built like old China [decided, 19 Nov 2026: the user's idea]

Their makeshift buildings take the shapes of Chinese architecture, so crossing into Waimānalo feels like walking up
to the Forbidden City. Two hundred years of rebuilding what the first generation remembered of home, out of what the
island gives:
- **Roofs** of corrugated iron and ship plating bent into curved, upswept eaves; ridge ends finished with scrap
  ornaments.
- **Red** on posts, gates and doors (paint from the ship's stores at first, plant dyes since), with gold only on what
  matters most.
- **Walled courtyards:** houses face inward round a yard, behind blank walls, with a screen wall inside each gate so
  no one can see straight in.
- **One straight road through a row of gates,** each grander than the last, leading to the beached ship at the end:
  their palace and hall, the place you are least welcome.
- **Fields and farms** are plain; the order and the grandeur grow the nearer you get to the ship.
Needs pieces of FOLab's own (curved roofs, gates, walls); the game has nothing like them.

## Power [decided, 19 Nov 2026]

- **The Vault runs on its own reactor:** the one place on the island with full power, comfort and
  security, which makes its position unassailable. It is the Vault that plays the island's sides off against each
  other, through what it gives and withholds. Its lights high on the mountain are the only glow up there at night.
- **Not everything runs on fusion cores.** (Power armor in New Vegas needs only the perk, no fuel.)
- **The Vault recharges power cells** and pays the pirates partly in them, so power follows the same chain
  as the medicine and guns: anyone who wants light at night depends on the Vault, and it can let places go dark.
  Everything else runs on local, low-tech power.

| Area | Power from | How much |
|---|---|---|
| The Vault | its reactor | full: lights, machines, comfort |
| Waikiki and the Royal Hawaiian | salvaged rooftop solar by day, Vault cells by night | street lights on the main strip only: the Kahuna showing off |
| The Missouri | solar panels and a wind turbine on deck, Vault cells | searchlight, radio, the one working gun |
| The pirates | Vault cells first, wind and solar on the boats | patchy, but more than anyone outside Waikiki |
| The settlers | a generator on their ship, run on alcohol from their sugar cane | their radio, a few lights, the field pumps; the only side whose power doesn't hang on the Vault |
| The valleys | water wheels on the streams | grinding, a pump, a lamp or two |
| Ridge settlements | wind on the ridges, scraps of solar | a little; mostly fire |
| The Heights | the mansions' old solar, carefully kept | dim but steady |
| Wild land, dead zones | none | dark |

At night: the Vault glowing high on the mountain, Waikiki's strip lit, lanterns on the Flotilla, the settlers' ship
lit over Waimānalo, the valleys dark but for fires.

## How the areas work [decided, 19 Nov 2026]

Each valley and ridge is an area of its own (one valley, its ridge fort, its boss), as the history draft has it:
Waikiki has the guns but no farmland, so it lives off the valleys.

1. **Every area pays someone:** the Kahuna, the pirates, both, or nobody. That decides how it treats you. Paying the
   Kahuna: orderly, but a stranger counts toward the quota. Paying the pirates: rough, a crew in residence, hostile
   to the Kahuna's men. Paying both: poor and jumpy, will sell you first. Paying nobody: walled, slow to trust.
2. **Tribute day comes round** every few weeks of game time. Before: nerves, and catchers hunting anyone nobody will
   miss. On the day: the Kahuna's collectors on the roads (hide, help or rob them). After: someone you knew is gone.
3. **The people trade is the backbone:** valleys to the Kahuna, the Kahuna to the pirates at the ship, the pirates up
   Pālolo to the Vault, the Vault's medicine and guns back down. Who has Vault medicine tells you who's selling people.
4. **Areas need each other:** each makes one thing and lacks one (water, food, game, goods, people). Most errands come
   from that, and upsetting one area is felt by its neighbours.
5. **Areas can change hands:** a handful can move to another payer through your choices, with what follows (the
   Kahuna's men come to punish, the pirates offer protection, or it joins the Holdouts). It looks and acts different
   after. One hamlet, never a revolution.
6. **Danger comes from people with routines,** not camps cleared once: collectors, pirate press gangs on the coast,
   catchers before tribute day, runaways and their hunters on the Crest Trail, and the jungle's animals.
7. **Each area keeps something for later:** a person with a few quests spread over time, a trader who restocks, a
   door that opens only once they trust you.

## The Castaway [decided, 19 Nov 2026]

Drugged cargo on a pirate slave boat bound for the Vault, which sank in a storm; drugs and near-drowning took the
memory. Early on someone asks where you think you're from, and the player picks: another island (taken in a pirate
raid), a ship from the mainland (a trader the pirates took), somewhere on Oʻahu (sold by your own valley at
tribute), or "I don't remember". The answer changes a few lines later, nothing more. (Vertibirds and airships are
out: Hawaiʻi is about 4,000 km from California.)

**The start [decided, 19 Nov 2026]:**
- **Where:** Hanauma Bay, the sheltered bay inside Koko Head's broken crater, cliffs all round and one road out. The
  boat sank off Koko Head on its way in to the Flotilla; its wreck lies on the bay's reef.
- **Coming to:** you lie on the sand at dawn. Someone picking over what washed in finds you and shakes you awake,
  asks your name, looks you over and asks where you think you're from: the game's character screens happen as that
  talk (as Doc Mitchell does it in New Vegas).
- **The Pip-Boy isn't yours:** it washed up with the boat, on the wrist of someone who didn't make it, and is taken
  from them. **Whose it was [decided, 19 Nov 2026]:** a runaway from the Vault, being taken back: their own Pip-Boy,
  worn since the Vault gave it them, the one person in the story who has seen inside. Someone wanted them dead before
  they could talk, so the boat went down in the storm with all its cargo, the Castaway too; the storm made it look like
  an accident. **Who had it sunk [decided, 19 Nov 2026]: the Vault,** paying the pirates to do it (it is the only
  one that pays them, and the only one with a crew at sea to hire). So the question you carry all game is answered at
  the Vault's door, where every ending is. Along the way the Kahuna and the Captain can each look guilty (both lose if
  the truth gets out), but neither is the answer.
- **Why the whole boat was sunk, and why you were on it [decided, 19 Nov 2026]:** it was the regular run up to the
  Vault, and you were ordinary cargo, aboard by chance with the runaway being taken back. Killing the runaway at the
  door would have been enough, but **the runaway talked on the way:** told the captives chained beside them what
  waits at the top of the mountain. Once they knew, none of them could reach the door and be sold on, or escape and
  spread it, so the captain (one of the Vault's own) scuttled her in the storm and got away; cargo and crew drowned.
  **So you are a witness, not only a survivor:** you heard what the runaway said, and the drugs and the drowning took
  it away. That is what the Vault fears and the pirates hunt, and what the story slowly brings back to you. "Someone
  wanted you drowned" means you too.
- **What the runaway knew [decided, 19 Nov 2026, the user's words]:** what really happens at the end of the trade,
  and that the Vault is rotting from within.
  - **The end of the trade.** Every community below knows people are sold, traded and disappear; nobody below
    understands exactly what happens at the end. Many are kept below: to work the farms and fields, as slaves in lewder
    servitude, as wives or husbands, as labourers. The least useful go up the mountain and disappear, and so do the ones
    the Vault wants most for itself.
  - **What the Vault is [changed 25 Nov 2026, the user's words; replaces the cannibalism]:** "the vault would
    threaten to catastrophically fail if they didn't sacrifice a person periodically. First this began with servants,
    then unfavored vault dwellers were sacrificed, and eventually over time the vault opened the doors to find people
    outside. They believe in old volcano gods or something after having to sacrifice people for so long, it was
    ultimately part of the vault experiment all along. The vault's reactor could demand human sacrifice and it became a
    ritual for them. They trade charged power or other supplies for a steady stream of sacrifices that keep the reactor
    happy." So the steady stream of people up the mountain is the reactor's: Vault-Tec programmed it to demand them.
  - **Rotting from within.** Some of them are quite mad, from the way they live.
  - **The way to end it [the user, 25 Nov 2026]:** "with a very high science level, the castaway could potentially fix
    the vault and make it stop its experimental programming."
  - **The Castaway's way in.** The Vault's weakness is what could let the Castaway be the one who takes it over
    (ending 2). **The one who
  finds you hands it to you** in the talk (decided 19 Nov 2026): put on while the conversation is open, as Doc
  Mitchell's is, the one way the game takes it safely.
- **The opening, step by step [decided, 19 Nov 2026]** (Doc Mitchell's order, each step out of the beach and the
  wreck; the one who finds you is someone picking over it, no name or story yet):
  1. You lie on the sand, able only to look round. They crouch and shake you: "Still breathing. Don't try to get up yet."
  2. A shard of mirror from the flotsam held up: "Here. See what the sea left of you." (the face screen)
  3. "Got a name?" (the name screen)
  4. Looked over as a half-drowned person is: grip my hand, follow my finger, can you sit up. "You'll live. Let's
     see what's left." (SPECIAL)
  5. "Where'd they take you from?": another island, a ship from the mainland, somewhere on Oʻahu, I don't remember.
  6. "What were you, before? What could you do?" (tag skills)
  7. "Anything else wrong with you I should know about?" (traits)
  8. The Pip-Boy held out: "This was on the one by the rocks. He won't need it." Put on in the talk.
  9. You stand. "Road's up there, over the rim. Don't go north."

## The edges [decided, 19 Nov 2026]

Every edge is layered so the game's invisible stop comes where you would be dying anyway:
1. **Nature first:** the windward cliffs on the crest, the open sea.
2. **People and signs:** the settlers' fenced north border with its post; old warning signs, bones, wrecked carts on
   the road north; Alewa Fort's guards at the wall. Someone always tells you not to go.
3. **Radiation that climbs:** first a tick, then a steady climb, then sickness. A player who pushes on can feel it
   and turn back.
4. **The hard stop last:** the game's invisible edge (needs building in FOLab: it can't make one yet), with a message
   that it's too hot to go on, placed deep in the deadly ground.
Distant ground and ruins beyond every land edge, so the world looks like it goes on.

## Storylines [decided, 19 Nov 2026]

**The main story: the Castaway's thread.** You wash up, find out someone wanted you drowned, and follow the trade
you were cargo in up its chain (a valley, Waikiki, the ship, the pirates) to the Vault. It takes you to every side of
the island.

**The main quest, step by step [outline agreed, 19 Nov 2026]:**
1. **The beach:** the opening talk; "Road's up there, over the rim."
2. **Someone wanted you drowned:** a first clue on the wreck; who had the Pip-Boy is the thread.
3. **A valley:** the first place that pays someone; you see the trade from the bottom.
4. **Waikiki:** the Kahuna's court, the tribute going out.
5. **The ship:** the Captain and the deal with the pirates.
6. **The pirates:** the Kāhala Hotel, the slave road up Pālolo.
7. **The Vault:** the door high in the crater wall, and the ending.

**The early game [decided, 19 Nov 2026, the user's words]:** it is a while before you learn what the trade is even
about. The beginning keeps you down on the coast exploring for a while, most likely making your way to Waikiki (though
you could wander anywhere). The breadcrumbs lead you to a safer, quest-filled area, where you meet quest givers,
potential companions, storekeepers and the story's main actors. (So steps 3 and 4 above come the other way round:
the coast and Waikiki first.)

**The first place on the way [decided, 19 Nov 2026]:** on the coast, before Waikiki: a poor place on the way in (Niu
or Kuliʻouʻou, which pay both sides) where you see people being sold before you reach the safe city, without
understanding it yet. Its people mention Waikiki and the other factions and introduce you to how things work,
without thrusting you straight into the Kahuna's midst. **Kuliʻouʻou [decided, 19 Nov 2026]:** the first place
people live past the pirates' marina at Hawaiʻi Kai, so the pirates are fresh in mind when you see what being squeezed
between them and Waikiki does to people. Niu stays a smaller place further along. The coast road from Hanauma, in
order: Hawaiʻi Kai and Koko Marina (the pirates' boatyard, passed first), Kuliʻouʻou, Niu, the Kāhala Hotel, Waikiki.

**What you see in Kuliʻouʻou [decided, 19 Nov 2026]:**
- **As you arrive, catchers take a stranger** off the road, someone nobody will miss, before tribute day. It could as
  easily have been you.
- **A family sells one of its own:** they can't pay both sides this time, so a son goes to a pirate boat on the beach,
  and people treat it as ordinary.
- **Slaving is big business, not the town's one quest:** everyone there is at it, or greedy to be, to survive. It isn't
  one wrong to put right; it is how the town lives, which is the point.
- **Who has Pip-Boys [decided, 19 Nov 2026]:** they come only from the Vault, the island's one vault: made for its
  people, kept working in its workshops for 200 years; nowhere below can make or mend one. Ordinary pirates don't have
  them. **The pirate captains are the Vault's own [decided, 19 Nov 2026]:** those it exiles, those who failed their
  proving, and those who simply want to live outside, often its most violent and sociopathic, are allowed to set
  themselves up nicely outside, as pirate captains: they wear Pip-Boys, live out their worst impulses, and still belong
  to the few ancient families who feed the reactor. They are never allowed to reveal what the Vault does. (So the Vault's
  hold on the pirates is blood, not only payment.)
- **Sky people below [decided, 19 Nov 2026]:** now and then the Vault's people come down of their own accord: a coming
  of age (their proving), to trade, or other reasons. People who live in the sky with screens on their arms are a
  rare sight below, talked of for weeks after. Nobody below harms one: the Vault's medicine, power cells and guns are
  what everyone needs, and the pirates would come. Nobody asks what happens up there, as asking means owning that their
  own tribute goes there. **They must stay rare.**
- **One young companion from the Vault [decided, 19 Nov 2026]:** on their coming-of-age trip, not yet told the whole
  truth (the young grow up in comfort and are told what the reactor asks of their people only once they come of age), so they hide no
  secret from you because they don't know it; they know only that their people are better than those below. Their
  story runs beside yours toward finding out what they are, and they may be your way into the Vault. Other sky people
  only as quests need them.
- **Why the pirates attack you anyway [decided, 19 Nov 2026]:** ordinary people know the mark, not the faces; the
  pirates know their captains by face, and know which Pip-Boy went down with that boat (the Vault paid them to sink
  it). A survivor wearing the runaway's Pip-Boy is exactly who they've been told to find. So the mark keeps off those
  who don't know and marks you for those who do. **Reputation outgrows the mark:** as your name grows, people know you
  by what you've done, and the Pip-Boy matters less.
- **Why the finder hands it over [decided, 19 Nov 2026]:** mostly to get rid of it, a little to protect you. They
  know the rumour (a Pip-Boy means the Vault's people) and take it for a pirate captain's off the wreck: the pirates
  will come looking, and whoever has it then is dead, so it goes on the stranger. That it also keeps you from being
  sold is the little kindness in it. Nobody here does anything only to be kind.
- **"It was just given to me"** is true, and nobody believes it: they hear a captain's kin being cagey, or a liar who
  robbed a body. It goes on not working until someone who knows the truth hears it.
- **They don't try to sell you [decided, 19 Nov 2026]:** they see the Pip-Boy on your arm and take you for no random
  stranger to be sold.

So the main quest now runs: the beach; the wreck's first clue; the coast and the poor place on the way; Waikiki
(the court, the tribute going out); the ship; the pirates; the Vault.

**How it ends [decided, 19 Nov 2026]:** more than one ending, chosen by what you did along the way, and every one of
them turns on the Vault. Three, depending on what you did [decided, 19 Nov 2026]:
1. **Bring the Vault down:** the trade breaks; the island has to live without its medicine and power cells.
2. **Take the Vault's place:** you hold the door, and decide who gets light and medicine.
3. **Get in and get out:** you learn the truth about yourself and leave the island's sides to it.
What leads to each: still open.

Four side storylines run alongside, each from a pressure building in 2281:

| Storyline | What it is | Where it plays |
|---|---|---|
| The squeeze | The Vault wants more people every year and Waikiki needs more food, so the Kahuna raises the quota. Something will give. | the Royal Hawaiian, the Missouri, the Kāhala Hotel, every area that pays the Kahuna |
| A valley stops paying | One ridge refuses tribute. Help it, crush it or sell it out; if it gets away with it, others may follow. [proposed: the Tanks, which hold Kaimukī's water] | the Tanks, the Holdouts, the Kahuna's collectors |
| The Captain's bluff | The Missouri's big guns can't fire. Whoever finds out changes the balance. | the Missouri, the Kāhala Hotel, the Flotilla |
| The settlers' back way | The settlers sell runaways to the pirates and know a secret way up the cliffs to the Vault. | Waimānalo, the Kamehame watchtower, the cliff trail, Kaʻau Crater |

## What to build, and when [agreed, 19 Nov 2026]

**Before the long navmesh run** (anything people stand or walk on outside; run `walkcheck` on each first):
1. **The wall and Alewa Fort:** a tall wall across Kalihi with one gate; the fort at the top of Alewa Drive.
2. **The six ridge settlements and four stops,** as in the ridge table.
2a. **The two seats [added 19 Nov 2026]:** the Royal Hawaiian shown as the Kahuna's court (a guarded front, the
   tribute brought in, the strip lit), the Missouri as the Captain's (a guarded way aboard, solar and a wind turbine
   on deck, the searchlight).
2b. **Power you can see [added 19 Nov 2026]:** what the Power table says, on the ground: lights where there is power,
   water wheels in the valleys, windmills and scraps of solar on the ridges, dark where there is none.
2c. **The ridge shortfalls [added 19 Nov 2026]:** a lookout inside Alewa Fort and the Holdouts, a hut at the Watcher's Hut.
3. **The Crest Trail:** a narrow path along the top joining the ten ridge tops, Kaʻau Crater and the settlers' cliff
   trail down to Waimānalo; rope lines, broken stretches.
4. **The Vault's outside:** its door at Kaʻau Crater, a waystation and cages on the Pālolo valley road.
   **The door high in the north wall [decided, 19 Nov 2026]:** the road comes over the crater's low south-east lip onto
   the flat floor (a marsh that floods, so the door stands above it); a ledge path cut into the cliff switches back up
   about 33 m to a concrete landing and the vault door. Lit, so its lights show over the south-west rim to Waikiki at
   night. Everyone who comes up climbs it in full view of the door. Sketch: `waikiki-vault-door-sketch.png` (A);
   the crater: `waikiki-vault-crater.png`. Walk the path (walkcheck) before any navmesh.
5. **The pirates:** the Kāhala Hotel as their stronghold, Koko Marina's boats and boatyard, the Flotilla in
   Maunalua Bay (the biggest build: boats lashed round a wreck, walkable).
6. **The settlers:** their beached freighter (walkable inside), the town and fields built in the Chinese manner
   (FOLab's own roof, gate and wall pieces), the road of gates to the ship, the north border post.
7. **The Castaway's start:** the wreck and the beach where you wash up.
8. **The edges:** radiation climbing north and west, warning signs and bones, distant ground and ruins of Ground
   Zero and the dead north; the invisible stop (a FOLab feature still to make).

8a. **Shanties on the ruined freeway [decided, 19 Nov 2026]:** the old H-1's broken decks (ruinedfreeway.py) used at
   either end, the court and the pirates each watching the road the trade runs on, the broken middle left empty:
   - **The Kahuna's toll post** on the middle stretch at the mouth of Mānoa valley (about cells -25, 3 to -22, 1.5):
     the collectors watching the valley road down to Waikiki; a few shacks, a lookout, a scaffold stair to the road.
   - **The pirates' post** on the east end at Waiʻalae (about cells -10.6, -5.7 to -6.4, -5.8), over the Pālolo
     junction where the slave road turns up to the Vault, near the Kāhala Hotel: people held there before the climb,
     pens and shacks on the deck.
   - The west end by the wall in Kalihi stays an empty ruin looking over into Ground Zero (the wall is Alewa Fort's).
   Every stair and deck walked (walkcheck) before the navmesh run.

**After the navmesh run** (none of this changes the ground):
- The people of each place, with each area's payer (who it treats as friend or foe).
- Tribute day on a timer: collectors' rounds, catchers before, someone gone after.
- The main story and the four storylines: quests and dialogue.
- The Vault's inside (an interior: its own navmesh, any time).
- Traders, the things each area makes and lacks, doors that open with trust.

## Who carries what [decided, 20 Nov 2026: the user, through the loot session; the detail in waikiki-loot-plan.md]

- Hawaiian clubs: the Kahuna's court the leiomano, its heaviest men the pōhaku maul; the valley and ridge people the newa and
  the hoe paddle; pirates only now and then, as spoils; the settlers, the Vault and the Missouri none.
- "The Vault will have Vault tec weapons, the Missouri will have military gear, and the gate dude will also have some military
  gear from the ruins of ground zero and pearl harbor. Maybe even power armor? idk what the lore is behind that completely."
  ("The gate dude" read as the wall's guard at Alewa Fort: the loot session's reading, not yet confirmed.)
- Power armor (the user, 20 Nov 2026, through the loot session): "I think the missouri and the vault should both have an ability
  for some of their rank to wear armor, including the gate guard as well. it shouldn't be nonexistent exactly, but rare and a
  sign of high prestige. we won't have raider power armor like fallout 4".
- Applies when the people are put in.

- The Missouri and the Kalihi lord (the user, 20 Nov 2026, through the loot session): "keep it where she is. the kahili lord
  gets his power armor training from the missouri. no moving, but they should somehow be connected. if the right hand man is
  the defender of the beach, then the wall on the other side is just another front to defend. it could be a second in
  command, a forward base, something like that." So the Missouri stays off the Natatorium, and her crew trained the Kalihi
  lord in power armor.
- How they connect [the loot session's proposal, the user: "Yes, that", 20 Nov 2026; its wording in waikiki-loot-plan.md]:
  Alewa Fort is the Missouri's forward base and the Kalihi lord the Captain's second in command. The Kahuna rules; the
  Captain holds the guns and the fronts, the sea his own, the land front (the wall, Ground Zero) the Kalihi lord's. He came up
  on the ship and was trained aboard, power armor included: at the wall only he and his best wear it. Salvage from Pearl
  Harbor and Ground Zero goes to the ship; trained men, drill and orders come to the fort. He holds the wall for the Kahuna,
  now through the Captain, and keeps Ground Zero's secrets, some even from the Captain; he may know the big guns can't fire.
  No third figure at the top.
- How it came about and works [this session's proposal, the user: "that seems pretty reasonable", 20 Nov 2026]: when the
  Kahuna took Waikiki the Missouri was the threat that made everyone pay (the big guns), and holding the beach made the
  Captain his right hand. The Kalihi lord was one of the ship's young crew, sent up to the wall because Ground Zero is close,
  dangerous and rich in salvage and the Captain wanted his own man there; power armor at the wall marks him as the Captain's.
  The fort is a piece of the ship's discipline on land (drilled guards, the lord in armor, rare enough to stand out); going
  between ship and fort, the player sees one chain of command from both ends, and people speak of each other. What he
  knows of Ground Zero is his own leverage: knowing the guns can't fire, he knows the Kahuna's power is partly a bluff. That
  can matter on the Waikiki and Loa paths: whether he ever tells, and whom, could be the player's to bring about.
- Not yet agreed (each needs the user's yes when people are put in): the Missouri's gear and colours at the fort, a radio link.

## Still to settle
- Which valley stops paying (proposed: the Tanks).
- What leads to each of the three endings.
- **Later [the user, 19 Nov 2026]:** the real emergency bunker in Diamond Head crater (the Birkhimer Tunnel, the
  state's emergency centre in the history draft): its part in the story and what's built there, after the build list.

## Built so far

- **19 Nov 2026, the wall** (`app/borderwall.py`, `tests/test_borderwall.py`): the McCarran wall along the line above,
  a breakwater into the sea at Kakaʻako, a tower at every bend and every 12,000 units, the gate where North King Street
  crosses (shut), a guard tower and sandbags inside it. What it cut through was taken out (38 buildings; 19 doors into
  their rooms locked).
- **19 Nov 2026, the ridge places** (`app/ridgeplaces.py`): all ten, each on a level terrace eased into the hill, with
  its map marker (shown once found). Short of the recipe: no guard tower inside Alewa Fort or the Holdouts (the road
  runs through their middles), the Watcher's Hut has its camp but no hut (too steep), and the Settlers' Watchtower is
  the game's guard tower until FOLab's own Chinese-style pieces exist. Doors are locked (no rooms behind them yet);
  nobody lives in any of them until after the navmesh run.
- **19 Nov 2026, the two seats** (`app/seats.py`): the Royal Hawaiian's carriage porch fronts straight onto Kalākaua
  Avenue, so the court's front is its frontage: tiki torches along it, a sandbag guard post either side of the porch,
  a guard tower at the west end of the block, the tribute yard (crates, water, barrels) at the east end. The strip lit:
  24 of the Strip's street lamps with their lights along Kalākaua from the Kilauea to Kapahulu. The Missouri: a
  searchlight on the first funnel's port platform (the sea side), a wind turbine and three salvaged solar mirrors on the
  fantail, sandbags at the gangway. At the Natatorium, the way aboard: sandbag posts at the arch, and in its park four
  cages in a row where people wait for the ship (the game's slave pen is too big for the park).
- **19 Nov 2026, the Crest Trail** (`app/cresttrail.py`): the line worked out from the ground (the cheapest way that
  keeps to ridges and high ground): the crest from where the divide leaves the map's top edge, north of Kaʻau, round
  to the Settlers' Watchtower, about 235,000 units; and a climb from each ridge place and from Kaʻau's floor up its
  own finger to it (the three western places join it along the high ground under the map's top edge, as the divide
  runs off the map there). About 840,000 units in all (12 km in the game). A tread cut into the ridge tops (no step over
  36°, hardly ever built up; a knife edge widened a little), Zion's mud painted along it, 1,520 plants and vines
  cleared off it, 3,298 things on changed ground moved with it, a signpost with a hiking sign at each climb's start
  and where it meets the crest (14), 61 stacks of rocks along the crest. Measured: 44 steps in 11,600 still steeper
  than 45° (mostly at the map's top edge), cuts up to 21 m deep at a few humps. Not yet: rope lines (the game has no
  handrope: a piece of FOLab's own), broken stretches and rope bridges, the settlers' cliff trail down to Waimānalo
  (with the settlers' build). Not yet walked in the game or FOLab's 3D view.
- **19 Nov 2026, the Vault's outside** (`app/vaultgate.py`): the slave road's last stretch, a track cut up the valley
  from the end of Waiomao Road to the crater's low south-east lip (35,000 units, painted with mud); the waystation
  beside it near the road's end (a shack, four cages in a row, a fire, a map marker "Waystation"); on Kaʻau's north
  wall a ledge path of four legs switching back up the even stretch of the face (x -15,600 to -13,200) to a landing
  about 33 m over the floor; on it the game's Vault 22 entrance with its gear door (locked, needing a key, until
  the Vault's inside exists), a light at the door and lamps either side; concrete barriers along the ledge's open
  side (42), a lamp at each turn; a map marker "Kaʻau Crater" on the lip. Measured: 2 steps of the ledge steeper than
  45°, none across; the track none. Its lights show only near (loaded cells): the glow seen from Waikiki needs far
  lights of FOLab's own. A look from the lip: `waikiki-vault-built.png`. Not yet walked in the game or in 3D.
- **19 Nov 2026, the pirates** (`app/pirates.py`): the Kāhala Reef hotel (the Kāhala Hotel's place on the map) walled
  round with junk walls a little out from its grounds (33 pieces; gaps where a road and two houses stand on the line),
  a land gate on its town side with sandbag posts and the trade ground outside it (tables, chairs, crates, water,
  a fire, a lantern), a sea gate to the beach and a jetty with boats. Koko Marina: 8 new piers with 24 boats moored and
  some wrecks gone down in the basin, laid as the Ala Wai's were (`landmarks.Batch.harbour`), and the pirates' boatyard
  on the shore (boats up on the ground, a shack, a junk wall open to the water, marker "Koko Marina"). The Flotilla:
  not in the middle of Maunalua Bay (22 m deep there) but on the 6 m shelf off Koko Head (71,680, -46,208), round a
  wrecked boat aground on a sandbar raised under it: a ring of dock planking, one rope-bridge gangplank up to the
  wreck's deck, barges at the ring's ends, boats moored round, lanterns at the corners, marker "The Flotilla".
  walkcheck: the ring, the barges, the gangplank and the deck all reached (the wreck's hold and top decks not, having
  no way up). No guard towers at the Kāhala (no room at its corners). Picture: `waikiki-pirates-built.png`.
- **19 Nov 2026, the settlers** (`app/settlerset.py`, FOLab's own pieces; `app/settlers.py`): the pieces drawn in
  code: five gates (one bay and iron roofs at first; three bays, red roofs and a gold board by the last), the courtyard
  wall, the screen wall, a hall and a red-roofed hall (curved roofs of corrugated iron, one sheet a side, the eaves
  rising to the corners; red posts, plaster on lava stone, lattice windows), and the freighter (110 m, her house aft,
  hatches forward, a ramp from her bow). `modelmake` gained a `sheet` shape (a curved surface seen from both sides)
  for the roofs. Placed: the freighter run bow-first up Waimānalo's beach, her keel in the sand, the ramp down to a
  level plaza (walkcheck: up the ramp, over the bow, along her deck between the hatches; her house's upper levels
  and the deck aft of it have no way up yet, and her inside isn't made); the road of gates straight inland from her
  bow, the grandest by the ship, 2,200 apart; six walled courtyards (screen inside the gateway, hall facing the road,
  red roofs nearest the ship; two more had no room); maize fields beyond; the Border Post on the coast road north-west
  out of Waimānalo near the map's top edge and Makapuʻu Gate on it at Makapuʻu, each a gate across the road, walls,
  a guard tower, a marker. The city's houses where these stand were taken out. Picture: `waikiki-settlers-built.png`.
- **19 Nov 2026, the Castaway's start** (`app/castaway.py`): Hanauma Bay. A boat of the pirates' aground and heeled
  over on the bay's reef, the tideline either side of where you lie strewn with planks, broken crates, barrels, sacks
  and a cage on its side; the comber's camp at the back of the beach where the slope climbs to the road; three named
  heading markers for what comes later (FOLabHanaumaWake where you lie, FOLabHanaumaDrowned where the drowned slaver
  with the Pip-Boy lies, FOLabHanaumaComber where the one who wakes you stands); marker "Hanauma Bay". The mod's own
  new game now starts there, on the sand looking out at the wreck (it was in Waikiki by the Kilauea). Its opening
  line still says "Waikiki. The surf still comes in. Nothing else does." The comber, the drowned and the talk that
  carries the character screens come with the people and quests after the navmesh run; the start-based danger tiers
  (worldlife) were worked out from the old start and want doing again with the people.
- **19 Nov 2026, the edges** (`app/edges.py`): the game's radiation markers (worldrec gained a 'radiation' extra:
  their reach and rads a second, XRDS and XRAD), rising in three steps across the north from just past the Border
  Post to the map's top edge (1, 4, 12 rads a second; 171 markers), and behind the wall deeper into downtown the
  worse (1, 5, 12; 100 markers, none reaching back over the wall); none on the Crest Trail's line. On the coast road
  north of the Border Post: 19 radiation and keep-out signs, 35 of the dead, 15 wrecked carts and cars. Not yet: the
  invisible stop (FOLab can't make a border region), the distant ground and ruins past the edges.
- **19 Nov 2026, the Flotilla rebuilt grand** (`app/flotilla.py`, `app/cargoset.py`): the first one was a small dock
  round one wreck with its boats sunk to their cabins. Now: a captured cargo ship (the freighter's hull with her house
  amidships, blue-grey, `settlerset.FLOTILLA_SHIP`) settled on the shelf off Koko Head, her deck 3 m over the sea,
  stacked one to three high with shipping containers of FOLab's own, a lane down her middle; a ring of planking round
  her with four gangplanks up through gaps in her bulwarks; rafts of barges at each end with a shack and a guard
  tower; six of the big hulks lashed alongside (the first wreck among them); boats and rowboats floating round her.
  About 6,000 by 10,000. walkcheck: every goal reached. The look-round fixes of the same day are in
  `waikiki-reports.md` (the wall's turn, breakwater on a mound, water levels, the Vault's guardrail, torn cell edges,
  2,805 plants out of buildings, boats floating).
- **19 Nov 2026, the freeway posts** (`app/overpassposts.py`): the Kahuna's toll post on the section at the mouth of
  Mānoa (cell -24.8, 2.8) and the pirates' post over the Pālolo junction (cell -9.3, -5.6). The game's overpass
  collision reads with no level face (walkcheck and navgen find nothing to stand on), so each post stands on a platform
  of dock planking laid on the deck's road surface (2,048 over the section's origin): two shacks, the court's sandbag
  post, table and chairs; the pirates' cages, fire and crates; lanterns. A scaffold ramp tower of FOLab's own climbs
  from the ground (1,408 at the court's, where one city house gave way; 960 at the pirates'), its top landing over the
  deck's side and down onto the planking. walkcheck: from the ground to the platform at both. The pond at (21, 13)
  drained to the sea's level as the user chose; (-19, -6) keeps its pond.
