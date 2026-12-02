# Waikiki: the ghoul tower (24 Nov 2026; built on a practice copy, not yet in Waikiki)

## What the user said (Discord, 24 Nov 2026; screenshots in `waikiki-ideas-discord-1124/`)

- "one of the towers could be infested with feral ghouls and we have to take it back. it'll be a big dungeon sized encounter"
- "I have plans to make those hotels actual dungeons, so ghouls can go in one or some"; "The Royal Hawaiian and Kilauea are
  settled hotels tho, actual people living there". The Moana is lived in too (the court's floors, `ourpeople.court_ops`).
- Naits: "having one closed off and have tons of ghouls in a highrise hotel would be great gameplay", "maybe make it a quest
  to recover something". The user: "Great idea", and closer to the Waikiki strip rather than down the beach.
- Naits: taking it back "would actually show a bit of change", "maybe you get the best suite as a player home aswell, the
  penthouse". The user: "that's a solid way to use the hotels and introduce a gameplay loop", and "you can have it depend on
  the quest stages", as the storms' wrack and the flotilla already do.
- Settled since 19 Nov: feral ghouls hold no territory on the map, only places like this.

**Decided (the user, 24 Nov 2026): Kahuna Palms.** Map: `waikiki-ghoul-tower-where.png`.

## Which tower (measured from the newest build, nv-rs-next 24 Nov 08:51)

Only one tall tower that nobody holds stands on the strip. The others are FOLab's own hotels past Diamond Head.

| | Tower | Where | Height | Pictures |
|---|---|---|---|---|
| **A** | **Kahuna Palms** (round, 14 floors, a saucer restaurant on top) | the strip's west end (-119808, -7168), ~30,000 units from the Royal Hawaiian, in the Kahuna's land | 5,224 | `hotels-check/1-kahuna-palms.png` |
| B | Coral Crescent (a curved slab) | past Diamond Head on the shore (-37888, -49664), ~57,000 from the Royal Hawaiian | 4,272 | none yet |
| C | Lani Moku (the tallest, a square tower with a screen wall) | past Diamond Head (-26624, -43008), ~68,000 from the Royal Hawaiian | 6,752 | `hotels-check/4-lani-moku.png` |

Only A is "closer to the strip". B and C are "down the beach a little", which the user weighed too.

## Naits' further ideas, not yet answered by the user (`waikiki-ideas-discord-1124/5-ghoul-hotel-clear-it.png`)

- "one of the bigger hotels": A and C are the big ones (C the tallest).
- "maybe optionally you can clear the entire building for extra rewards and then people will start to inhabit it": the
  quest's goal is reaching the thing you recover; clearing every floor is optional, pays extra, and only a full clear
  brings people in.

## The shape [proposed]

- **Closed off.** The doors at the foot chained and barricaded (`DoorBarricade`, boards), one way in (a service door or a
  break in the drum's wall), the lobby dark.
- **Floors of the mod's own, up the tower.** `hotelfloors.make` already builds a hotel's floors from the game's kits, the
  lift between floors, locks harder higher up, and a penthouse at the top. Here every floor gets feral ghouls instead of
  rats and a gang, thickest near the top: four or five floors and the penthouse. Walked before any navmesh.
- **The quest.** Who gives it and what you recover are the user's to say (questions 2 and 3). It is built as the recipe says
  (`waikiki-quest-recipe.md`): the quest's own script moves every step, silent lines, one Undo.
- **Afterwards [the user's yes in chat, details open]:** once the quest's last stage is set, the tower changes. The ghouls'
  bodies and the barricades go, it is cleaned up and gets people (an enable parent switched by the quest, as the storms'
  wrack does), and the penthouse becomes a player home (a bed that saves, containers that keep).

## Questions for the user, one at a time

1. ~~Which tower.~~ Answered: **Kahuna Palms** (the user, 24 Nov 2026).
2. ~~What do you recover inside.~~ Answered: "they want the tower itself back" (the user, 24 Nov 2026): the goal is
   taking the tower, not an item; Naits' optional full clear is the quest itself.
3. ~~Who gives the quest.~~ Answered: **the Kahuna's court** (the user, 24 Nov 2026).
4. ~~Who moves in.~~ Answered: **the court's people on the floors, the penthouse yours** (the user, 24 Nov 2026).

## The build, as decided [steps proposed]

1. A way in: a door on Kahuna Palms' lava drum (it has no inside today), barricaded doors elsewhere round it.
2. Inside, places of the mod's own: a lobby, four or five floors (`hotelfloors.make`, every floor ghouls, thicker higher
   up), the penthouse on top. Walked before navmeshing.
3. The quest: a court man by the tower (or at the Royal Hawaiian) asks you to take it back; the script counts the ghouls
   left floor by floor (objectives per floor), done when every one is dead; you report back; reward.
4. After the last stage: the barricades and bodies go, the court's people (guards, retainers, as on the Moana's floors)
   switched on, the penthouse unlocked as your home (a bed, containers that keep, its key given).
5. Rehearsed on a D: copy; into Waikiki only on the user's go, through the install session.

## Built on a practice copy (24 Nov 2026, D:\FOLabScratch\ghoul; `app/ghoultower.py`, `tests/test_ghoultower.py` 11 pass)

The user, when saying start: "penthouse when made should be a windowed room letting you see outside, like the hotel
lobbies", and the floors "laid out more like a hotel" (the Royal Hawaiian's and Kilauea's upper floors fail at it).

- **Floors** (`floor-*.png`, `guest-floor-corridor.png`): the lobby (front lobby, bar, manager's office, restrooms,
  luggage rooms, stairs) and four floors above, each one corridor with rooms both sides, the lift lobby you arrive in at
  one end and the way up at the far end, so every floor is crossed through its ghouls. Each walked and navmeshed.
- **Ghouls**: 10, 12, 14, 16, 16 a floor (69), tougher higher up: glowing ones on the last two, reavers on the top.
- **The quest** "Kahuna Palms": the court watchman by the locked front door asks, gives the door key; an objective a
  floor, done when its ghouls are dead; back to him: the penthouse key. Then the ghouls' bodies and the barricades go and
  the court's people (20, never one face twice) are on the floors.
- **The penthouse** (`penthouse-*.jpg`, `tower-*.jpg`): the tower's fourteenth floor glazed all round in a small world of its own with
  Waikiki round it (4,161 of its things, the far view), a bed, wardrobes, a footlocker, desk, workbench, water, a couch;
  the top floor's lift up (locked on the penthouse key) brings you there.
- **Proposed, the user to say**: the watchman's words; who the watchman is (a court guard posted at the door); no reward
  beyond the penthouse.
- Not yet seen in the game. Its install: `ghoultower_into_waikiki.py` in the shared notes (about 35 minutes).
