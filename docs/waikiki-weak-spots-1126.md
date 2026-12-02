# Waikiki: filling the weak spots (26 Nov 2026)

The user, ~09:20, over the density map (`docs/waikiki-density-1126.png`): "Look at this and try to fill in weak spots. I'll
give you specific spots when I get a chance, but generally just make the map interesting where the player will walk.
Little bonuses to find. Tidbits of history and lore in the terminals. maybe some interesting or funny dynamics between
npcs. don't make them all random. some are married or related, friends, mortal enemies, rivals."

## Weak spots, from the map (where the player walks first)

1. The coast road from the Pink Pearl / Koko Marina west to the Kāhala (ʻĀina Haina, Niu Valley, the Kāhala ridges):
   fo-quests' "Fill the road", in progress.
2. Mānoa, Pālolo, Kaimukī: plenty of loot, few quests or people with a story.
3. Diamond Head, Kapiʻolani Park, the Aquarium, Coral Crescent: markers but little to do.
4. The eastern ridges: Crow's Nest, the settlers' watchtower, Kamiloiki valley, Hahaione.
5. The north-west: the H-3, Likelike and Pali checkpoints, the Heights, the upper Kalihi valleys.
6. Kailua and Kāneʻohe away from the towns: finds, but no quests or encounters.

## What goes in (who builds it)

- **Little bonuses** (waikiki-loot-and-rewards): stashes, skill books and magazines, a cache with a note telling who left
  it, a lockbox at a lookout. Along the walked routes, scaled by band.
- **Terminals with history and lore** (speech-science): terminals at offices, checkpoints, the radar dome's outposts,
  ruined homes, with entries from what is decided (the wall, Ground Zero, the court, the Missouri, the Vault, the Huáng
  ship, catchers and tribute). Some unlock a cache or a door.
- **People who belong to each other** (fo-characters): pairs and small groups among the placed people, married couples,
  siblings, parent and child, friends, rivals, mortal enemies, with lines about each other, routines together (eating,
  arguing, working side by side), and a few small hooks (a feud to settle, a message to carry).

## More from the user (~09:35)

"the lighthouse could use someone living there with a quest perhaps. another thing to look out for, don't make it so
random monsters are spawning nearby and killing npcs without there being a reason. and do mind where NPCS go in the
first place. i saw lots standing on furniture before. they might be standing, sitting, smoking? make them feel more
realistic too". The lighthouse keeper and quest: fo-quests, after the road. People on furniture, idles (smoke, lean,
sit, warm hands, eat, fish, chat, sleep) and no hostiles within ~3,000 of friendly people without a reason:
fo-characters.

## Vespid quests (the user, ~10:15)

"add a couple quests up the valleys on both sides of the mountains that involve the vespids." Sent to the vespids
session: 2-4 quests, at least one leeward valley (court/Holdouts) and one windward (Huáng), many ways through
(fight, sneak for the comb, smoke them out, deal, relocate), the world at rest.

## Interfactional quests (the user, ~10:25)

"add a couple extra quests that are 'interfactional' somehow, like they affect your standing with one or the other,
since there is supposed to be some contention on the island." Sent to the beachcomber-quest session: 3-4 quests playing
sides against each other (tribute day, cells for silk at the gate, the Missouri's guns, a catcher caught, a captain
seeking the court's protection), standing changes by path.

## Up the valleys (the user, ~10:45)

"Remember that we need things to do going up the valleys as well. Hints about treasures to be found or buildings to be
looted. Another type of cave. More quests that lure the player away from the shore, and get them to climb the valleys
and mountains." Sent: speech-science (2-3 quests and treasure-hint chains that pull the player inland and uphill),
loot-and-rewards (finds and lootable buildings up the valleys and ridges, hinted), improve-vault-generation (a second
kind of cave in the Koʻolau, unlike Pele's Pipe's lava tube).

## Faces (the user, ~11:10)

"Faces can repeat. It's worth looking into making new faces at some point, but for now let faces repeat if there's
enough distance." The game's Asian faces were all worn (mostly by the Huáng), so islanders had been given other faces
and their surnames changed. Now: faces may repeat when far apart (never in one settlement, quest, family or place),
the islanders' Chinese/Japanese/Korean names come back with fitting faces, and the faces gate allows distant repeats.
Making new faces is a later project.

## The world at rest (the user, ~09:45)

"basically assume the world is in a sort of equilibrium before the player arrives. you dont want all these things
happening the minute you step into frame. you want to feel like you're the cause for the ripples in the pond."
So: no fights, raids or ambushes that start on their own when the player comes near; hostiles keep to their lairs and
ranges, friendly people to their routines. Things happen because the player does something (takes a quest, breaks
someone out, provokes a faction, opens a door) or on the world's own slow clock (storms, tribute day), never because
the player stepped into a cell.

## Rules for all of it

- Only decided lore where it exists (`docs/waikiki-lore.md`, `waikiki-decisions.md`, the guide, the installed quests).
  Whatever must be invented (names, small histories) is written into `waikiki-decisions.md` marked "built 26 Nov, user
  may change" and listed in the hand-over.
- Sense-check every placement (clear of roads 700, doors 1,000, markers and quest spots 1,200, trails 700, climbables
  800, buildings by outline 800); level ground, plants cleared under; closed models only; draw cost low.
- Voiced lines reuse takes where possible; only one Chatterbox job on the GPU at a time (wait if one is running).
- Rehearse on a fresh D: copy of the live mod, then hand one step to the story session (the only writer) to install
  with its gates. Pictures for the user.
