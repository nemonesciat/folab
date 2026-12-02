# Waikiki's weapons: Naits' list (24 Nov 2026)

What Naits asked for on Discord, passed on by the user: "please come up with working plans for all of these, a diagram
displaying all of them as a concept in game, then adding them appropriately". The list is in Naits' own words:
- Common weapons that should be added: an M14 (automatic version), an M2 carbine, a "Type 55 rifle (chinese version of
  k98)", an M1919 LMG, a PPSh.
- Rare uniques that are Japanese antiques: an Arisaka rifle, a Type 99 sniper rifle, a Type 100 submachine gun, a Type 4
  rifle ("japanese copy of m1 garand with different rear sights and 2 extra rounds"), a Type 14 Nambu pistol, an
  Experimental Model 2 submachine gun, a Type 99 light machine gun, and "some japanese ww2 sword and tanto".
- Melee: "Mostly just the unique Japanese WW2 sword and tanto and maybe some chinese inspired melee weapons. Fnv
  already has katana animations".
- "Besides this i think just add every fnv and fallout 3 weapon since we have those already".

## How each is made (as the QLZ-87 and the Huáng guns: `docs/folab-guns.md`)

Each gun is a model of FOLab's own riding on one of the game's guns. Riding on it gives our gun:
- that gun's hold, reload and firing animations;
- its moving parts, named and placed where that gun has them.

Each gun fires the rounds of a game gun. Each blade swings as a game weapon does (`blades.py`).

**Common guns:**

| Weapon | Rides on (its animations) | Fires | Holds | Notes |
|---|---|---|---|---|
| M14 (automatic) | Automatic Rifle (Dead Money's BAR: automatic, box magazine `##SRClip`) | .308 | 20 | wood stock, a long gas rod |
| M2 Carbine | Assault Carbine (automatic, `##Clip`) | 5mm | 30 | curved magazine. The game has no .30 Carbine round, and 5mm is the nearest light rifle round. |
| Type 55 rifle | Hunting Rifle (bolt action, `##HRBolt` worked every shot) | .308 | 5 | a Mauser-pattern bolt, its handle turned straight out |
| M1919 | Light Machine Gun (belt box `##riotClip`) | .308 | 100 | a perforated barrel jacket and a low tripod foot |
| PPSh | 9mm Submachine Gun (drum, `##Clip`) | 9mm | 71 | slanted muzzle compensator, wooden stock |

**Japanese uniques** (one of each, by name):

| Weapon | Rides on | Fires | Holds | Notes |
|---|---|---|---|---|
| Arisaka (Type 38) | Hunting Rifle | .308 | 5 | long rifle, a dust cover over the bolt |
| Type 99 sniper rifle | Boone's scoped Hunting Rifle | .308 | 5 | Its scope stays (its view through the glass is the game's). Mounted off to the left as the real one is. |
| Type 100 SMG | .45 Auto SMG (Honest Hearts) | 9mm | 30 | The magazine is on the left side, as the real gun's. The reload hand goes under the gun, so it can't match there. |
| Type 4 rifle | This Machine (an M1 Garand: its clip `##CClip`) | .308 | 10 | the Garand's shape, an aperture rear sight on a tall ladder |
| Type 14 Nambu | 9mm Pistol | 9mm | 8 | a long thin barrel, a round cocking knob at the back, a big trigger guard |
| Experimental Model 2 SMG | 12.7mm SMG (`##127SmgClip`) | 9mm | 30 | a wooden full stock and a long ribbed barrel |
| Type 99 LMG | Automatic Rifle (BAR) | .308 | 30 | magazine on top, bipod, a carrying handle. The reload hand goes under: same as the Type 100. |
| Shin guntō | Blade of the East (as the katana) | - | - | the army officer's sword: a sakura guard, a brown leather-wrapped grip |
| Tantō | Combat Knife | - | - | a short single-edged blade, a plain wooden mount |

**Chinese melee, for the Huáng** (beside the dao and jian they have):

| Weapon | Swings as | Notes |
|---|---|---|
| Dadao | Blade of the West (two-handed) | the big sabre of China's 1930s armies: broad, its tip cut square, a long two-hand grip and a ring pommel |
| Guandao | Fire Axe | a heavy crescent blade on a pole, a red tassel |
| Qiang | Dead Money's knife spear | a leaf spearhead, a red horsehair tassel under it |

**Triggerman's Chinese guns, for the Huáng** (Discord, 24 Nov: "there are more interesting Chinese firearms than their
ppsh and k98 copies imo ... the Type 79 submachine gun, Type 56C carbine, type 64 pistol, silenced type 64 pistol and the
wacky type 79 rocket grenade would be appropriate for Chinese marines"):

| Weapon | Rides on | Fires | Holds | Notes |
|---|---|---|---|---|
| Type 79 SMG | 10mm SMG | 9mm | 20 | already made, 21 Nov (in Waikiki with the QSZ-92 and Type 81) |
| Type 56C | Assault Carbine | 5.56mm | 30 | the short Kalashnikov: a short barrel, the stock folded along the right side |
| Type 64 pistol | 9mm Pistol | 9mm | 9 | small, blued, black grip panels |
| Type 64 silenced pistol | Silenced .22 Pistol | .22 | 9 | its thick suppressor built round the barrel, so it's as quiet as the .22 |
| Type 79 rocket grenade | ? | ? | ? | Not made: what Triggerman means is to be asked (see the end). |

They go to the Huáng's stores beside the QSZ-92, Type 79 and Type 81, together with the Type 55. Since the north was grown
(24 Nov map, `docs/waikiki-territory-1124/who-holds-what-concept.png`), that means stores in Waimānalo and also stores laid
against the halls of Kailua, Kāneʻohe and the checkpoints (the north had none). Shangren, Kailua's trader, sells all four
with their rounds.

**Prices and numbers:** each gun takes the numbers of the gun it fires as, as the Huáng guns do. Uniques get about 15%
more damage and better condition than the common ones, as the game's own uniques do.

## Where each is found ("appropriately")

- **The common guns** go into the island's loot: the gun finds `lootplace` laid, all three bands of how hard they are to
  reach. The Type 55 is Chinese, so it also goes to the Huáng's stores, as the user said for Chinese weapons.
- **The Japanese uniques** "belong to nobody, turn up in loot", as already decided for the Japanese blades (20 Nov). So
  each is one find, in one of the hardest spots already built, with nothing invented around it:

  | Unique | Where |
  |---|---|
  | Type 99 sniper rifle | Diamond Head's sniper nest |
  | Arisaka | Pele's Pipe, at the old camp furthest in |
  | Type 14 Nambu | the B-29 wreck's locked safe, out in deep water |
  | Type 4 rifle | the Missouri, in a locked locker |
  | Type 99 LMG | the Kilauea's observation deck safe |
  | Shin guntō | Kahuna Palms' penthouse, the reward for clearing the tower |
  | Tantō | Kahuna Palms' penthouse, with the shin guntō |
  | Type 100 and Model 2 | two wild finds in the north's inland ruins, far from any Huáng town, hall or checkpoint, and far apart |

  A spot not yet in Waikiki falls to the next hardest find of its band. The step says where each one went.
- **The Huáng's melee** (dadao, guandao, qiang) joins their blades list, so it turns up where their dao and jian do.

## Not done without the user's word

- **Every Fallout 3 weapon:** FOLab can borrow Fallout 3's files (`othergame.py`), but those are Fallout 3's own
  models. They are fine for the user's own play, but Nexus allows none in a mod handed round, and Naits plays Waikiki
  too. FOLab could instead make its own guns in the spirit of Fallout 3's that New Vegas lacks (the Chinese assault
  rifle and Chinese pistol would suit the Huáng), one at a time, as these are made.
- **Every New Vegas weapon:** already in. Waikiki's loot is the game's own containers with the game's own lists, so
  New Vegas's guns turn up across the island now.
- **Who carries the American guns:** nobody, until the user says. Pirates or the court are possible.
- **The "Type 79 rocket grenade":** left out, on the user's word (24 Nov: "leave it out for now"). Triggerman's pictures
  show a tiny rocket-launched hand grenade: the grenade's head on a short launch tube, a sight cover, a firing button.

## Built (24 Nov 2026)

- **Code:** all in `app/guns.py`, `app/blades.py` and `app/weaponsplace.py`, with tests in `tests/test_guns.py`,
  `test_blades.py` and `test_weaponsplace.py`.
- **Models:** every model is closed, its moving parts stand on the ride-on gun's nodes, and nothing crosses its sight
  line.
- **Not yet in Waikiki:** the story session runs the step, `weapons_run.py`, in the shared notes.
- **Not yet seen in either game.**
- **Known differences from the real guns:**
  - The Type 100's side magazine and the Type 99 LMG's top magazine sit where the real guns have them. The reload
    hand reaches under the gun, so it won't meet them.
  - The magazine of the Hunting Rifle and This Machine is shown or hidden by the game (a visibility key). FOLab's
    magazine has no visibility controller, so it stays shown throughout.
