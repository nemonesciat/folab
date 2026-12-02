"""Quests up the valleys with the Vespids (the user, 26 Nov 2026 ~10:15: "add a couple quests up the valleys on both sides of
the mountains that involve the vespids"; the Workshop's brief: one leeward valley at least, one windward, tied to the hives,
many ways through, only decided lore, the world at rest). Three quests on hives already in the mod (vespidhives.py: each
hive's life marker `FOLabHiveLife%02d`, its outside swarm under `FOLabHivePool%02d`, its nest inside with a queen whose death
switches the life off). Nothing here moves until you take a quest and act: the Vespids keep to their hives.

1. **The Spring Above the Holdouts** (`SPRING`, leeward: the Holdouts pay nobody, decided). Noelani [invented] of the
   Holdouts: the hill hive up the valley (`HIVE_SPRING`) sits over their spring. Ways through:
   - kill the brood queen in the nest (the hive dies, vespidhives burns it): the Holdouts pay;
   - smoke the swarm off (Survival or Science `SMOKE`: she gives a smoke pot; lit within `SMOKE_NEAR` of the hive, the
     swarm outside goes, the nest stays): paid less;
   - pipe water from the old seep instead (Repair `PIPE` and `SCRAP_N` scrap metal): the Vespids never touched;
   - bring the Holdouts to tribute (Speech `TRIBUTE`): the court's fighters burn the nest a day later while you're away,
     and the Holdouts pay the Kahuna from then on (the court's standing; the decided task "bring the Holdouts back to
     tribute", done one way). Or refuse.
2. **A Feast for the Kahuna** (`FEAST`, leeward Manoa, the Kahuna's feasts and his court, decided). Kaleo [invented],
   the Kahuna's steward, at the Manoa camp: he wants a jar of Glowing Royal Jelly from the Great Hive for the feast. Ways:
   bring it (fight to the combs or sneak to them); Barter `HAGGLE` for more; pass off two Rad Honey as the jelly (Science
   `FAKE`); keep it (the court's standing falls). Keoni [invented], his gatherer, went up and didn't come back: his pack
   lies in the Great Hive by the combs, his lei in it; bring the lei down.
3. **Fengfang** (`HERB`, windward below the Pali, the Huang's land; Mandarin, subtitled). Hu Xiulan [invented], a Huang
   herbalist (the hand-over's missing Huang herbalist), gathers on the cliffs below the Pali road; the cliff hive
   (`HIVE_HERB`) took her ledge. Wasp-nest comb (fengfang) is medicine to her. Ways: bring comb from inside the nest
   (fight or sneak; it lies by the brood queen); smoke the swarm off (as above); talk the Pali Shouwei into burning it
   (Speech `GUARD`, eased for an Asian player character and Island Tongue as the An questline's checks); lead the swarm
   up to the next cliff nest with honey (Survival `LEAD` and two Rad Honey: the swarm outside goes, three Vespids join the
   other cliff hive `HIVE_ON`, placed off and switched on then).

    plan(gd, pr)       {'rows', 'skipped', 'spots'}: every person and thing's spot, with what it's clear of
    apply(pr, gd, P)   one Undo (VOICE: the three quests' lines; ZH: Mandarin lines' words)
    routes()           every way through, on the lines' own conditions and end scripts and the quests' scripts
"""
import json
import math
import re

import recordio

LABEL = 'Vespid quests up the valleys'
SPRING, FEAST, HERB = 'FOLabVQSpring', 'FOLabVQFeast', 'FOLabVQFengfang'
QUESTS = [SPRING, FEAST, HERB]
VOICE = QUESTS
VOICE_ONLY = None
REUSE_FROM = r'D:\FOLab-vq\home'      # (the rehearsal's FOLab home, 27 Nov 2026: its takes, by line text, onto these lines)
NAMES = {SPRING: 'The Spring Above the Holdouts', FEAST: 'A Feast for the Kahuna', HERB: 'Fengfang'}
SCRIPTS = {q: q + 'Script' for q in QUESTS}
ZH = {}

# the hives (vespidhives' numbering: 1 the great hive, 4 and 5 the north cliffs, 7 the hill above Waialae Iki)
HIVE_SPRING, HIVE_GREAT, HIVE_HERB, HIVE_ON = 7, 1, 4, 5
LIFE, POOL = 'FOLabHiveLife%02d', 'FOLabHivePool%02d'
NEST = 'FOLabVespidNest%02d'
GREAT_NEST = 'FOLabVespidGreatHive01'
AWAY = 6000                             # (a burning ordered by talk happens only while you're this far off)
SMOKE_NEAR = 1500

# checks and pay
SMOKE, PIPE, SCRAP_N, TRIBUTE = 45, 45, 5, 70
HAGGLE, FAKE, FAKE_HONEY = 50, 55, 2
GUARD, EASIER, LEAD, LEAD_HONEY = 60, 15, 60, 2
KALA = 'Caps001'
PAY = {'queen': [(KALA, 60), ('WaterPurified', 3)], 'smoke': [(KALA, 40), ('WaterPurified', 2)], 'pipe': [(KALA, 25)],
       'lei': [(KALA, 30)], 'comb': [('$cake', 3), ('$tongbao', 6)], 'herb_smoke': [('$cake', 2), ('$tongbao', 4)],
       'burned': [('$tongbao', 2)], 'led': [('$cake', 3), ('$tongbao', 2)]}
PRICE, PRICE_HAGGLED = 80, 120
COURT_UP, COURT_DOWN, HUANG_UP = 3, 5, 3
TRIBUTE_COURT = 5
SKILLS = {'Barter': (32, 'AVBarter'), 'Repair': (39, 'AVRepair'), 'Science': (40, 'AVScience'), 'Speech': (43, 'AVSpeech'),
          'Survival': (44, 'AVThrowing')}
FN = {'GetActorValue': 14, 'GetItemCount': 47, 'GetStage': 58, 'GetIsRace': 69, 'GetQuestVariable': 79, 'HasPerk': 449}
TONGUE = 'FOLabPerkIslandTongue'

# items
POT, LEI, COMB, PACK = 'FOLabVQSmokePot', 'FOLabVQKeoniLei', 'FOLabVQNestComb', 'FOLabVQKeoniPack'
ITEM_NAMES = {POT: 'Smoke Pot', LEI: "Keoni's Shell Lei", COMB: 'Vespid Nest Comb', PACK: "Keoni's Pack"}
ITEM_LIKE = {POT: ('TinCan', 'JournalGeneric'), LEI: ('BrocFlower', 'JournalGeneric'),
             COMB: ('CazadorEgg', 'JournalGeneric'), PACK: ('NVDuffleBagRandomLoot', 'Footlocker01Empty')}
HONEY, JELLY, CAKE, TONGBAO = 'FOLabRadHoney', 'FOLabGlowingRoyalJelly', 'FOLabRadHoneyCake', 'FOLabTongbao'
SCRAP = ('SpareParts',)                    # (the game's Scrap Metal)
SMOKED_MSG = ('FOLabVQSmokedMsg', 'The smoke pot catches. The swarm boils out of the nest and away over the ridge.')

# people
WHO = {'noe': ('FOLabVQNoelani', 'Noelani', 'F'), 'kal': ('FOLabVQKaleo', 'Kaleo', 'M'), 'hu': ('FOLabVQHuXiulan', 'Hu Xiulan', 'F')}
REF = {'noe': 'FOLabVQNoelaniREF', 'kal': 'FOLabVQKaleoREF', 'hu': 'FOLabVQHuXiulanREF', 'spring': 'FOLabVQSpringREF'}
MOVED = ['FOLabVQMoved%02d' % n for n in (1, 2, 3)]
SHOUWEI = 'FOLabHuangGuardPali01'       # (one of the two Shouwei at the Pali Checkpoint: the one asked)
SURFER = 'FOLabSurferVSpawnProspectorAll'
ANCHOR = {'noe': 'The Holdouts', 'kal': "Manoa Squatters' Camp", 'hu': 'Pali Checkpoint'}
NEAR = {'noe': (1250, 1450, 1650, 1900, 2200), 'kal': (1250, 1450, 1650, 1900, 2200), 'hu': (1600, 1900, 2200, 2600, 3000)}
# what a placed person or thing keeps clear of (the weak-spots rules, 26 Nov)
CLEAR = {'road': 700.0, 'door': 1000.0, 'marker': 1200.0, 'named': 1200.0, 'trail': 700.0}

# ---------- words ----------
T = {   # (what you say: the topics)
    'sp_what': "What happened to your water?",
    'sp_kill': "I'll kill their queen.",
    'sp_smoke': "Could the swarm be smoked off the spring?",
    'sp_pipe': "Is there water anywhere else?",
    'sp_court': "The court would burn that nest for you, if the Holdouts paid tribute.",
    'sp_no': "Not my problem.",
    'sp_clear': "The spring is clear.",
    'fe_where': "The great hive?",
    'fe_pay': "What does the court pay?",
    'fe_haggle': "The court can pay more than that.",
    'fe_yes': "I'll bring the jelly.",
    'fe_no': "Find someone else.",
    'fe_jelly': "Here's the royal jelly.",
    'fe_fake': "This is the royal jelly. Look how it glows.",
    'fe_keep': "I'm keeping the jelly.",
    'fe_lei': "I found Keoni's lei.",
    'fg_what': "What do you need?",
    'fg_comb': "Here's comb from the nest.",
    'fg_smoke': "Could the wasps be smoked off your cliff?",
    'fg_guard': "Why don't the Shouwei clear it?",
    'fg_lead': "Could the swarm be led away, alive?",
    'fg_no': "I can't help you.",
    'fg_clear': "Your cliff is clear.",
    'sw_ask': "The herbalist below the road needs that nest cleared.",
}
W = {   # (what they say, in English)
    'sp_hail': "You came up the Waialae road? Then you've seen the troughs. Dry. The wasps took our spring.",
    'sp_what_r': "There's a nest on the rocks above the spring, up the valley. The Vespids came down this dry season and nobody goes "
                 "near the water now. We haul it from the Tanks, and the Tanks want paying. The Holdouts pay nobody.",
    'sp_kill_r': "Their queen sits deep in the nest. Kill her and the rest die off. Bring the spring back and the Holdouts owe you. "
                 "We don't owe anybody.",
    'sp_smoke_yes': "[SUCCEEDED] You know smoke. Take this pot: green fern and pitch. Light it under the nest and get clear. They won't "
                    "come back to a hive that stinks of it.",
    'sp_smoke_no': "[FAILED] Smoke, and then what? They'd come straight down on whoever lit it.",
    'sp_pipe_yes': "[SUCCEEDED] The seep under the old road? Run pipe from there and we'd never need the nest's water. Leave that scrap "
                   "with us. We'll lay it.",
    'sp_pipe_no': "[FAILED] The old seep under the road is mud. It would take pipe, and someone who knows pipe.",
    'sp_court_yes': "[SUCCEEDED] The Kahuna's men up our valley... We swore we'd pay nobody. But a dry year kills more of us than a tax "
                    "ever would. Tell them yes. We'll pay.",
    'sp_court_no': "[FAILED] The Kahuna? We'd sooner drink mud. Don't say that word up here again.",
    'sp_no_r': "No. It's ours. It always is.",
    'sp_again': "Have you been up the valley? The kids say the rocks are still thick with them.",
    'sp_done_queen': "The water's running. I went up this morning, filled two jugs, and nothing came at me. Here. It's what the Holdouts "
                     "have, and we don't give it to anybody.",
    'sp_done_smoke': "The swarm's gone off the spring. The nest is still up there, but they've no reason to come down now. That's "
                     "enough. Here.",
    'sp_not_yet': "Not from what I can see. Go and look.",
    'sp_after': "The spring's ours again. Drink, if you're passing.",
    'sp_after_pipe': "The pipe runs. Thin, but ours. And nobody went near that nest.",
    'sp_after_court': "The court's fighters went up with torches. Now we wait for the collectors. Don't stand near me when they come.",
    'fe_hail': "You have the look of someone who goes where others won't. The Kahuna holds a feast at the new moon, and he wants "
               "something no one has served before: the glowing jelly of the great hive.",
    'fe_where_r': "Up past the Heights, at the head of the valley. The Vespids built it over a whole hillside. My gatherer, Keoni, "
                  "went up for comb a week ago. He hasn't come back.",
    'fe_pay_r': "Eighty kala for one jar, and the court's thanks. Up here the court's thanks count for more than kala.",
    'fe_haggle_yes': "[SUCCEEDED] A hundred and twenty, then. The Kahuna won't miss it, and I'd rather pay you than bury another "
                     "gatherer.",
    'fe_haggle_no': "[FAILED] Eighty. The court doesn't haggle with porters.",
    'fe_yes_r': "Good. And if you find Keoni up there, bring him home. Or bring me something of his, so his mother knows.",
    'fe_no_r': "Then I'll find someone hungrier.",
    'fe_again': "The feast won't wait. Have you the jelly?",
    'fe_paid': "It glows. It really glows. The Kahuna will hold it up for the whole hall. Here, eighty, as we said.",
    'fe_paid_more': "It glows. It really glows. The Kahuna will hold it up for the whole hall. Here, a hundred and twenty, as we said.",
    'fe_not_jelly': "That's not it. The jelly glows. You'll know it when you see it.",
    'fe_fake_yes': "[SUCCEEDED] It does glow... thinner than I'd heard. Well, it came from the hive. Here's your pay.",
    'fe_fake_no': "[FAILED] That's honey. Did you think the Kahuna's steward has never seen honey?",
    'fe_keep_r': "Then you're a thief at the Kahuna's table, and the court has a long memory.",
    'fe_lei_r': "His lei... He was always first up the rocks. Thank you for bringing it down. This was his share. His mother would "
                "want you to have it.",
    'fe_after': "The feast is set. The Kahuna will talk about that jelly for a year.",
    'fe_after_keep': "I've nothing to say to you.",
}
M = {   # (the Huang's lines: English shown, pinyin said)
    'fg_hail': ("You walk the Pali road? Then help an old woman. The yellow wasps took my cliff.",
                "Nǐ zǒu Pālì lù? Nà bāngbang wǒ zhège lǎo tàitai. Huángfēng zhàn le wǒ de shānyá."),
    'fg_what_r': ("Their nest. Fengfang is medicine, for swelling, for pain. Bring me a piece of the comb from inside the nest.",
                  "Tāmen de cháo. Fēngfáng shì yào, zhì zhǒng, zhì tòng. Gěi wǒ dài yí kuài cháo lǐ de fēngfáng."),
    'fg_comb_r': ("Good, good. This heals many things. Take this medicine, and these coins.",
                  "Hǎo, hǎo. Zhège zhì hěn duō bìng. Ná zhe zhèxiē yào, hái yǒu qián."),
    'fg_no_comb': ("You have no comb. It is inside the nest, by their queen.",
                   "Nǐ méiyǒu fēngfáng. Zài cháo lǐ, fēngwáng pángbiān."),
    'fg_smoke_yes': ("[SUCCEEDED] You know smoke. Burn this under the nest: wormwood and pine pitch. The swarm will leave the cliff.",
                     "Nǐ dǒng yān. Zài cháo xiàmiàn shāo zhège: àicǎo hé sōngzhī. Fēng huì líkāi shānyá."),
    'fg_smoke_no': ("[FAILED] Smoke, without knowing how? They will sting you to death.",
                    "Bù dǒng zěnme yòng yān? Tāmen huì bǎ nǐ zhē sǐ."),
    'fg_guard_r': ("The Shouwei guard the road, not an old woman's herbs. Ask them. They will say no.",
                   "Shǒuwèi shǒu lù, bù shǒu lǎo tàitai de cǎoyào. Nǐ qù wèn. Tāmen huì shuō bù."),
    'fg_lead_yes': ("[SUCCEEDED] You know the old way: honey on the wind, and they follow. Good. We lead them up to the other nest, "
                    "and this cliff is mine again.",
                    "Nǐ dǒng lǎo bànfǎ: fēng chuī mì xiāng, tāmen jiù gēn zhe. Hǎo. Wǒmen bǎ tāmen yǐn dào shàngmiàn nàge cháo, "
                    "zhè piàn yá yòu shì wǒ de le."),
    'fg_lead_no': ("[FAILED] Without honey and a steady hand, they follow you, not the honey.",
                   "Méiyǒu mì, shǒu yě bù wěn, tāmen gēn de shì nǐ, bú shì mì."),
    'fg_no_r': ("Then go. The Pali road is long.", "Nà nǐ zǒu ba. Pālì lù hěn cháng."),
    'fg_again': ("Back? The cliff is still theirs.", "Huílái le? Shānyá hái shì tāmen de."),
    'fg_done_smoke': ("My herbs are mine again. Thank you, outsider. Take these.",
                      "Wǒ de cǎoyào yòu shì wǒ de le. Xièxie nǐ, wàirén. Ná zhe."),
    'fg_done_burned': ("Burned. All that medicine, ashes. Still, the cliff is mine. Here.",
                       "Shāo le. Nàme duō yào, dōu chéng le huī. Bùguò shānyá shì wǒ de le. Gěi."),
    'fg_not_yet': ("No. I can see them from here.", "Méiyǒu. Wǒ cóng zhèlǐ kàn de jiàn tāmen."),
    'fg_after': ("Come, outsider. If a Vespid stings you, I have medicine.", "Lái, wàirén. Bèi huángfēng zhē le, wǒ yǒu yào."),
    'sw_hi': ("We guard the road. What do you want?", "Wǒmen shǒu lù. Nǐ yào shénme?"),
    'sw_yes': ("[SUCCEEDED] For the old woman, then. Tonight we burn it. Not for you.",
               "Wèile lǎo tàitai. Jīnwǎn wǒmen shāo le tā. Bú shì wèile nǐ."),
    'sw_no': ("[FAILED] It is not our post. Go away.", "Nà bú shì wǒmen de gǎngwèi. Zǒu kāi."),
    'sw_after': ("The nest burns tonight. Tell the old woman.", "Jīnwǎn shāo cháo. Gàosù lǎo tàitai."),
}


def shown(k):
    """A Mandarin line as shown: its check tag, then the pinyin and the meaning (huangland's way)."""
    import huangland
    english, pinyin = M[k]
    tag = ''
    for t in ('[SUCCEEDED] ', '[FAILED] '):
        if english.startswith(t):
            tag, english = t, english[len(t):]
    return tag + huangland.shown(english, pinyin)


def _zh():
    for k, (_e, pinyin) in M.items():
        ZH[shown(k)] = pinyin


def words(k):
    return shown(k) if k in M else W[k]


def topic_edid(t):
    return 'FOLabVQ' + ''.join(p.capitalize() for p in t.split('_'))


# ---------- the lines ----------

def lines_spec():
    """[(quest, speaker, topic, words key, conditions, end, skill, choices, goodbye)] in the order the game tries them; topic 'G'
    is the greeting. Conditions: ('st', quest, op, n) its stage; ('v', quest, var, op, n) its variable; ('skill', name, op, n);
    ('items', item, op, n); ('asian',) / ('tongue',) the player's race / Island Tongue perk."""
    L = []

    def line(q, who, topic, wk, conds=(), end='', skill=None, choices=(), bye=False):
        L.append((q, who, topic, wk, list(conds), end, skill, list(choices), bye))

    stage = lambda q, n: 'SetStage %s %d' % (q, n)
    first = lambda q: 'if GetStage ' + q + ' < 10' + chr(10) + chr(9) + 'SetStage ' + q + ' 10' + chr(10) + 'endif'
    pay = lambda key: '\n'.join('player.AddItem %s %d' % (e, n) for e, n in PAY[key])
    setv = lambda q, var, v: 'set %s.%s to %s' % (q, var, v)
    # ---- the spring (Noelani)
    q = SPRING
    ways = ['sp_kill', 'sp_smoke', 'sp_pipe', 'sp_court', 'sp_no']
    open_ = [('st', q, '>=', 10), ('st', q, '<', 100)]
    line(q, 'noe', 'G', 'sp_hail', [('st', q, '==', 0)], '', None, ['sp_what', 'sp_no'])
    line(q, 'noe', 'G', 'sp_after_court', [('st', q, '==', 120)], '', None, [], True)
    line(q, 'noe', 'G', 'sp_after_pipe', [('st', q, '==', 110)], '', None, [], True)
    line(q, 'noe', 'G', 'sp_after', [('st', q, '>=', 100)], '', None, [], True)
    line(q, 'noe', 'G', 'sp_again', open_, '', None, ['sp_clear', 'sp_smoke', 'sp_pipe', 'sp_court', 'sp_kill'])
    line(q, 'noe', 'sp_what', 'sp_what_r', [('st', q, '<', 100)], first(q), None, ways)
    line(q, 'noe', 'sp_kill', 'sp_kill_r', [], '', None, [], True)
    have_pot = 'if player.GetItemCount %s < 1\n\tplayer.AddItem %s 1\nendif\n' % (POT, POT)
    for sk in ('Survival', 'Science'):
        line(q, 'noe', 'sp_smoke', 'sp_smoke_yes', [('st', q, '<', 100), ('v', q, 'smoked', '==', 0), ('skill', sk, '>=', SMOKE)],
             have_pot + 'if GetStage %s < 20\n\tSetStage %s 20\nendif' % (q, q), sk, [], True)
    line(q, 'noe', 'sp_smoke', 'sp_smoke_no', [], '', 'Survival', ['sp_pipe', 'sp_court', 'sp_kill'])
    line(q, 'noe', 'sp_pipe', 'sp_pipe_yes', [('st', q, '<', 100), ('skill', 'Repair', '>=', PIPE), ('items', '$scrap', '>=', SCRAP_N)],
         'player.RemoveItem {scrap} %d\n%s\n%s' % (SCRAP_N, pay('pipe'), stage(q, 110)), 'Repair', [], True)
    line(q, 'noe', 'sp_pipe', 'sp_pipe_no', [], '', 'Repair', ['sp_smoke', 'sp_court', 'sp_kill'])
    line(q, 'noe', 'sp_court', 'sp_court_yes', [('st', q, '<', 100), ('skill', 'Speech', '>=', TRIBUTE)],
         '%s\n%s\n%s' % (setv(q, 'burnorder', 1), setv(q, 'burnday', 'GameDaysPassed'), stage(q, 120)), 'Speech', [], True)
    line(q, 'noe', 'sp_court', 'sp_court_no', [], '', 'Speech', ['sp_smoke', 'sp_pipe', 'sp_kill'])
    line(q, 'noe', 'sp_no', 'sp_no_r', [], '', None, [], True)
    line(q, 'noe', 'sp_clear', 'sp_done_queen', open_ + [('v', q, 'cleared', '==', 1)], pay('queen') + '\n' + stage(q, 100), None, [], True)
    line(q, 'noe', 'sp_clear', 'sp_done_smoke', open_ + [('v', q, 'smoked', '==', 1)], pay('smoke') + '\n' + stage(q, 105), None, [], True)
    line(q, 'noe', 'sp_clear', 'sp_not_yet', [], '', None, [], True)
    # ---- the feast (Kaleo)
    q = FEAST
    open_ = [('st', q, '>=', 10), ('st', q, '<', 100)]
    has_lei = ('items', LEI, '>=', 1)
    line(q, 'kal', 'G', 'fe_hail', [('st', q, '==', 0)], '', None, ['fe_where', 'fe_pay', 'fe_no'])
    line(q, 'kal', 'G', 'fe_after_keep', [('st', q, '==', 110)], '', None, [], True)
    line(q, 'kal', 'G', 'fe_after', [('st', q, '>=', 100), has_lei, ('v', q, 'keoni', '==', 0)], '', None, ['fe_lei'])
    line(q, 'kal', 'G', 'fe_after', [('st', q, '>=', 100)], '', None, [], True)
    line(q, 'kal', 'G', 'fe_again', open_, '', None, ['fe_jelly', 'fe_fake', 'fe_keep', 'fe_lei', 'fe_where'])
    line(q, 'kal', 'fe_where', 'fe_where_r', [('st', q, '==', 0)], '', None, ['fe_pay', 'fe_yes', 'fe_no'])
    line(q, 'kal', 'fe_where', 'fe_where_r', [], '', None, ['fe_jelly', 'fe_lei'])
    line(q, 'kal', 'fe_pay', 'fe_pay_r', [], '', None, ['fe_haggle', 'fe_yes', 'fe_no', 'fe_where'])
    line(q, 'kal', 'fe_haggle', 'fe_haggle_yes', [('skill', 'Barter', '>=', HAGGLE)], setv(q, 'price', 1), 'Barter', ['fe_yes', 'fe_no'])
    line(q, 'kal', 'fe_haggle', 'fe_haggle_no', [], '', 'Barter', ['fe_yes', 'fe_no'])
    line(q, 'kal', 'fe_yes', 'fe_yes_r', [], first(q), None, [], True)
    line(q, 'kal', 'fe_no', 'fe_no_r', [], '', None, [], True)
    take_jelly = 'player.RemoveItem %s 1\n' % JELLY
    court = lambda n: '{court%+d}' % n
    line(q, 'kal', 'fe_jelly', 'fe_paid_more', open_ + [('items', JELLY, '>=', 1), ('v', q, 'price', '==', 1)],
         take_jelly + 'player.AddItem %s %d\n%s\n%s' % (KALA, PRICE_HAGGLED, court(COURT_UP), stage(q, 100)), None, [], True)
    line(q, 'kal', 'fe_jelly', 'fe_paid', open_ + [('items', JELLY, '>=', 1)],
         take_jelly + 'player.AddItem %s %d\n%s\n%s' % (KALA, PRICE, court(COURT_UP), stage(q, 100)), None, [], True)
    line(q, 'kal', 'fe_jelly', 'fe_not_jelly', [], '', None, ['fe_fake', 'fe_keep', 'fe_lei'])
    line(q, 'kal', 'fe_fake', 'fe_fake_yes', open_ + [('items', HONEY, '>=', FAKE_HONEY), ('skill', 'Science', '>=', FAKE)],
         'player.RemoveItem %s %d\nplayer.AddItem %s %d\n%s\n%s' % (HONEY, FAKE_HONEY, KALA, PRICE, setv(q, 'faked', 1), stage(q, 105)),
         'Science', [], True)
    line(q, 'kal', 'fe_fake', 'fe_fake_no', [], '', 'Science', ['fe_jelly', 'fe_keep'])
    line(q, 'kal', 'fe_keep', 'fe_keep_r', open_, court(-COURT_DOWN) + '\n' + stage(q, 110), None, [], True)
    line(q, 'kal', 'fe_lei', 'fe_lei_r', [has_lei, ('v', q, 'keoni', '==', 0)],
         'player.RemoveItem %s 1\n%s\n%s\nSetObjectiveCompleted %s 20 1' % (LEI, pay('lei'), setv(q, 'keoni', 1), q), None,
         ['fe_jelly', 'fe_where'])
    line(q, 'kal', 'fe_lei', 'fe_where_r', [], '', None, ['fe_jelly'])
    # ---- fengfang (Hu Xiulan, Mandarin; the Pali Shouwei)
    q = HERB
    open_ = [('st', q, '>=', 10), ('st', q, '<', 100)]
    ways = ['fg_comb', 'fg_smoke', 'fg_guard', 'fg_lead', 'fg_no']
    line(q, 'hu', 'G', 'fg_hail', [('st', q, '==', 0)], '', None, ['fg_what', 'fg_no'])
    line(q, 'hu', 'G', 'fg_after', [('st', q, '>=', 100)], '', None, [], True)
    line(q, 'hu', 'G', 'fg_again', open_, '', None, ['fg_comb', 'fg_clear', 'fg_smoke', 'fg_guard', 'fg_lead'])
    line(q, 'hu', 'fg_what', 'fg_what_r', [('st', q, '<', 100)], 'if GetStage %s < 10\n\tSetStage %s 10\nendif' % (q, q), None, ways)
    line(q, 'hu', 'fg_comb', 'fg_comb_r', open_ + [('items', COMB, '>=', 1)],
         'player.RemoveItem %s 1\n%s\n{huang%+d}\n%s' % (COMB, pay('comb'), HUANG_UP, stage(q, 100)), None, [], True)
    line(q, 'hu', 'fg_comb', 'fg_no_comb', [], '', None, ['fg_smoke', 'fg_guard', 'fg_lead'])
    for sk in ('Survival', 'Science'):
        line(q, 'hu', 'fg_smoke', 'fg_smoke_yes', [('st', q, '<', 100), ('v', q, 'smoked', '==', 0), ('skill', sk, '>=', SMOKE)],
             have_pot + 'if GetStage %s < 20\n\tSetStage %s 20\nendif' % (q, q), sk, [], True)
    line(q, 'hu', 'fg_smoke', 'fg_smoke_no', [], '', 'Survival', ['fg_comb', 'fg_guard', 'fg_lead'])
    line(q, 'hu', 'fg_guard', 'fg_guard_r', [], '', None, ['fg_comb', 'fg_smoke', 'fg_lead'])
    line(q, 'hu', 'fg_lead', 'fg_lead_yes', [('st', q, '<', 100), ('v', q, 'ledoff', '==', 0), ('skill', 'Survival', '>=', LEAD),
                                            ('items', HONEY, '>=', LEAD_HONEY)],
         'player.RemoveItem %s %d\n%s\n%s\n{huang%+d}\n%s' % (HONEY, LEAD_HONEY, setv(q, 'ledoff', 1), pay('led'), HUANG_UP, stage(q, 110)),
         'Survival', [], True)
    line(q, 'hu', 'fg_lead', 'fg_lead_no', [], '', 'Survival', ['fg_comb', 'fg_smoke', 'fg_guard'])
    line(q, 'hu', 'fg_no', 'fg_no_r', [], '', None, [], True)
    line(q, 'hu', 'fg_clear', 'fg_done_burned', open_ + [('v', q, 'burnorder', '==', 2)], pay('burned') + '\n' + stage(q, 120), None, [], True)
    line(q, 'hu', 'fg_clear', 'fg_done_smoke', open_ + [('v', q, 'smoked', '==', 1)], pay('herb_smoke') + '\n' + stage(q, 105), None, [], True)
    line(q, 'hu', 'fg_clear', 'fg_done_smoke', open_ + [('v', q, 'cleared', '==', 1)], pay('herb_smoke') + '\n' + stage(q, 105), None, [], True)
    line(q, 'hu', 'fg_clear', 'fg_not_yet', [], '', None, [], True)
    sw_open = open_ + [('v', q, 'burnorder', '==', 0), ('v', q, 'smoked', '==', 0), ('v', q, 'cleared', '==', 0)]
    line(q, 'sw', 'G', 'sw_after', open_ + [('v', q, 'burnorder', '==', 1)], '', None, [], True)
    line(q, 'sw', 'G', 'sw_hi', sw_open, '', None, ['sw_ask'])
    order = '%s\n%s\n{huang%+d}\n%s' % (setv(q, 'burnorder', 1), setv(q, 'burnday', 'GameDaysPassed'), HUANG_UP, stage(q, 30))
    line(q, 'sw', 'sw_ask', 'sw_yes', sw_open + [('skill', 'Speech', '>=', GUARD)], order, 'Speech', [], True)
    line(q, 'sw', 'sw_ask', 'sw_yes', sw_open + [('skill', 'Speech', '>=', GUARD - EASIER), ('asian',)], order, 'Speech', [], True)
    line(q, 'sw', 'sw_ask', 'sw_yes', sw_open + [('skill', 'Speech', '>=', GUARD - EASIER), ('tongue',)], order, 'Speech', [], True)
    line(q, 'sw', 'sw_ask', 'sw_no', [], '', 'Speech', [], True)
    return L


# ---------- the scripts ----------

def _smoke_and_burn(q, hive):
    """A hive's swarm smoked off by the pot lit near it; the hive marked cleared once its life is off (its queen dead, or burnt);
    a burning ordered by talk done a day later while you're away."""
    life, pool = LIFE % hive, POOL % hive
    return ['\tif GetStage %s >= 10' % q,
            '\t\tif smoked == 0',
            '\t\t\tif player.GetItemCount %s >= 1' % POT,
            '\t\t\t\tif player.GetDistance %s < %d' % (life, SMOKE_NEAR),
            '\t\t\t\t\tplayer.RemoveItem %s 1 1' % POT,
            '\t\t\t\t\t%s.Disable' % pool,
            '\t\t\t\t\tShowMessage %s' % SMOKED_MSG[0],
            '\t\t\t\t\tset smoked to 1',
            '\t\t\t\tendif',
            '\t\t\tendif',
            '\t\tendif',
            '\t\tif cleared == 0',
            '\t\t\tif %s.GetDisabled' % life,
            '\t\t\t\tset cleared to 1',
            '\t\t\tendif',
            '\t\tendif',
            '\t\tif GetStage %s < 30' % q,
            '\t\t\tif smoked || cleared',
            '\t\t\t\tSetStage %s 30' % q,
            '\t\t\tendif',
            '\t\tendif',
            '\tendif',
            '\tif burnorder == 1',
            '\t\tif GameDaysPassed - burnday >= 1',
            '\t\t\tif player.GetDistance %s > %d' % (life, AWAY),
            '\t\t\t\t%s.Disable' % life,
            '\t\t\t\tset burnorder to 2',
            '\t\t\t\tset cleared to 1',
            '\t\t\tendif',
            '\t\tendif',
            '\tendif']


def script_source(q):
    if q == SPRING:
        L = ['scn %s' % SCRIPTS[q], "; Made by FOLab (vespidquests.py): the Holdouts' spring.",
             'short smoked', 'short cleared', 'short burnorder', 'float burnday', '', 'Begin GameMode']
        L += _smoke_and_burn(q, HIVE_SPRING)
    elif q == FEAST:
        L = ['scn %s' % SCRIPTS[q], "; Made by FOLab (vespidquests.py): jelly for the Kahuna's feast, and Keoni.",
             'short price', 'short faked', 'short keoni', 'short found', '', 'Begin GameMode',
             '\tif found == 0', '\t\tif GetStage %s >= 10' % q, '\t\t\tif player.GetItemCount %s >= 1' % LEI,
             '\t\t\t\tset found to 1', '\t\t\t\tSetObjectiveDisplayed %s 20 1' % q, '\t\t\tendif', '\t\tendif', '\tendif']
    else:
        L = ['scn %s' % SCRIPTS[q], "; Made by FOLab (vespidquests.py): Hu Xiulan's cliff.",
             'short smoked', 'short cleared', 'short burnorder', 'float burnday', 'short ledoff', 'short found', '', 'Begin GameMode']
        L += _smoke_and_burn(q, HIVE_HERB)
        L += ['\tif ledoff == 1', '\t\tset ledoff to 2', '\t\t%s.Disable' % (POOL % HIVE_HERB)] + ['\t\t%s.Enable' % m for m in MOVED] + ['\tendif',
              # (the led swarm goes with the hive it joined)
              '\tif ledoff == 2', '\t\tif %s.GetDisabled' % (LIFE % HIVE_ON), '\t\t\tif player.GetDistance %s > %d' % (LIFE % HIVE_ON, AWAY),
              '\t\t\t\tset ledoff to 3'] + ['\t\t\t\t%s.Disable' % m for m in MOVED] + ['\t\t\tendif', '\t\tendif', '\tendif',
              '\tif found == 0', '\t\tif GetStage %s >= 10' % q, '\t\t\tif player.GetItemCount %s >= 1' % COMB,
              '\t\t\t\tset found to 1', '\t\t\t\tSetObjectiveDisplayed %s 20 1' % q, '\t\t\tendif', '\t\tendif', '\tendif']
    L += ['End', '']
    return '\r\n'.join(L)


def _stage(n, log, src=''):
    return {'index': n, 'entries': [{'flags': {}, 'conditions': [], 'next': '', 'log': log, 'script': {'source': src, 'parts': None}}]}


def quest_plain(q, skey, targets):
    obj = lambda n, on=1: 'SetObjectiveDisplayed %s %d %d\n' % (q, n, on)
    done = lambda n: 'SetObjectiveCompleted %s %d 1\n' % (q, n)
    end = lambda *ns: ''.join(obj(n, 0) for n in ns) + 'CompleteQuest %s\n' % q
    tg = lambda *ks: [{'target': targets[k], 'flags': 0, 'conditions': []} for k in ks if targets.get(k)]
    if q == SPRING:
        stages = [_stage(10, "Noelani of the Holdouts says a Vespid nest on the rocks above their spring, up the valley, keeps them from "
                             "their water. The Holdouts pay nobody, and haul water from the Tanks.", obj(10)),
                  _stage(20, "Noelani gave me a smoke pot of green fern and pitch. Lit under the nest, it should drive the swarm off the "
                             "spring.", obj(20)),
                  _stage(30, "The swarm is gone from the spring.", done(10) + done(20) + obj(30)),
                  _stage(100, "The queen is dead and the Holdouts' spring runs again. Noelani paid me in kala and water.", end(10, 20, 30)),
                  _stage(105, "The swarm is smoked off the spring, though the nest still stands. Noelani paid me in kala and water.",
                         end(10, 20, 30)),
                  _stage(110, "I laid scrap for a pipe from the old seep under the road. The Holdouts have water without going near "
                              "the nest.", end(10, 20, 30)),
                  _stage(120, "I talked Noelani into paying the Kahuna's tribute in return for the court burning the nest. The "
                              "court's fighters will go up with torches. The Holdouts pay the Kahuna now.",
                         end(10, 20, 30) + '{court%+d}\n' % TRIBUTE_COURT)]
        objectives = [{'index': 10, 'text': "Free the Holdouts' spring from the Vespid nest above it", 'targets': tg('spring', 'hive')},
                      {'index': 20, 'text': "Light the smoke pot under the nest", 'targets': tg('hive')},
                      {'index': 30, 'text': "Tell Noelani the spring is clear", 'targets': tg('noe')}]
    elif q == FEAST:
        stages = [_stage(10, "Kaleo, the Kahuna's steward at the Manoa camp, wants a jar of glowing royal jelly from the Great Hive for "
                             "the Kahuna's feast. His gatherer Keoni went up a week ago and never came back.", obj(10)),
                  _stage(100, "I brought Kaleo the Great Hive's royal jelly for the Kahuna's feast, and he paid me.", end(10, 20)),
                  _stage(105, "I passed off rad honey as the Great Hive's royal jelly. Kaleo paid me. The Kahuna's guests will be "
                              "none the wiser, for now.", end(10, 20)),
                  _stage(110, "I kept the royal jelly. Kaleo called me a thief at the Kahuna's table.", end(10, 20))]
        objectives = [{'index': 10, 'text': "Bring a jar of Glowing Royal Jelly from the Great Hive to Kaleo", 'targets': tg('hive', 'kal')},
                      {'index': 20, 'text': "Bring Keoni's lei to Kaleo", 'targets': tg('kal')}]
    else:
        stages = [_stage(10, "Hu Xiulan, a Huang herbalist below the Pali road, says the yellow wasps took her cliff. She wants comb "
                             "from inside their nest: fengfang, a medicine.", obj(10)),
                  _stage(20, "Hu Xiulan gave me a smoke pot of wormwood and pine pitch to burn under the nest.", obj(25)),
                  _stage(30, "The cliff below the Pali is clear of the swarm, or soon will be.", done(25) + obj(30)),
                  _stage(100, "I brought Hu Xiulan comb from the nest. She paid me in medicine and coin.", end(10, 20, 25, 30)),
                  _stage(105, "Hu Xiulan's cliff is clear of the swarm. She paid me in medicine and coin.", end(10, 20, 25, 30)),
                  _stage(110, "Hu Xiulan and I led the swarm off her cliff with honey, up to the next nest along the cliffs.",
                         end(10, 20, 25, 30)),
                  _stage(120, "The Pali Shouwei burned the nest. Hu Xiulan mourned the medicine, but her cliff is hers again.",
                         end(10, 20, 25, 30))]
        objectives = [{'index': 10, 'text': "Bring Hu Xiulan comb from the Vespid nest below the Pali", 'targets': tg('hive', 'hu')},
                      {'index': 20, 'text': "Take the comb to Hu Xiulan", 'targets': tg('hu')},
                      {'index': 25, 'text': "Light the smoke pot under the nest", 'targets': tg('hive')},
                      {'index': 30, 'text': "Tell Hu Xiulan her cliff is clear", 'targets': tg('hu')}]
    return {'edid': q, 'name': NAMES[q], 'script': skey, 'flags': {'start_enabled': True}, 'priority': 60, 'delay': 1.0,
            'stages': stages, 'objectives': objectives, 'conditions': []}


# ---------- where ----------

def _mod_key(pr, edid, tag=None):
    return next((k for k, r in pr.records.items() if (tag is None or r.get('type') == tag) and recordio.field(r, 'EDID') == edid), None)


def _named_refs(pr):
    """{edid: (cell, ref, p)} of every named ref of the mod."""
    out = {}
    for ck, c in pr.cells.items():
        for rk, r in (c.get('refs') or {}).items():
            e = r.get('edid') or (r.get('extra') or {}).get('edid')
            if e and not r.get('removed') and r.get('p'):
                out[e] = (ck, rk, r['p'])
    return out


def _cell_of(pr, edid):
    k = _mod_key(pr, edid, 'CELL')
    return k if k in pr.cells else None


class Clear:
    """What a spot outside is clear of, measured (the weak-spots rules): roads, doors and their arrivals, map markers, named refs,
    trail marks."""

    def __init__(self, gd, pr, world):
        import vespidhives as VH
        self.spots = VH.keep_off(gd, pr, world, why=True)
        self.roads = VH._roads(gd, pr, world)

    def of(self, x, y, mine=()):
        best = {}
        for a, b, _d, what in self.spots:
            kind = 'marker' if what.startswith('marker') else 'door' if what.startswith(('door', 'arrival')) else \
                'named' if what.startswith('named') else 'trail'
            if kind == 'named' and any(m in what for m in mine):
                continue
            d = math.hypot(a - x, b - y)
            if kind not in best or d < best[kind][0]:
                best[kind] = (d, what)
        best['road'] = (min((math.hypot(a - x, b - y) for a, b in self.roads), default=1e9), 'road piece')
        return {k: (round(v[0]), v[1]) for k, v in best.items()}

    def ok(self, x, y, mine=()):
        got = self.of(x, y, mine)
        return all(got.get(k, (1e9,))[0] >= v for k, v in CLEAR.items()), got


def plan(gd, pr):
    """{'rows', 'skipped', 'spots'}."""
    import activity
    rows, skipped, S = [], [], {}
    for q in QUESTS:
        if _mod_key(pr, q, 'QUST'):
            skipped.append('the mod has %s already' % q)
    if not _mod_key(pr, 'FOLabVespidHives', 'QUST'):
        skipped.append('no Vespid hives in the mod (vespidhives first)')
    named = _named_refs(pr)
    for e in [LIFE % HIVE_SPRING, POOL % HIVE_SPRING, LIFE % HIVE_GREAT, LIFE % HIVE_HERB, POOL % HIVE_HERB, LIFE % HIVE_ON,
              POOL % HIVE_ON]:
        if e not in named:
            skipped.append('no %s in the mod' % e)
    for e in (HONEY, JELLY, CAKE, 'FOLabVespid', 'FOLabVespidBroodQueen'):
        if not _mod_key(pr, e):
            skipped.append('no %s in the mod' % e)
    if not _mod_key(pr, SHOUWEI, 'NPC_'):
        skipped.append('no %s (the Pali Shouwei)' % SHOUWEI)
    taken = {(recordio.field(r, 'FULL') or '').lower() for r in pr.records.values() if r.get('type') in ('NPC_', 'CREA')}
    for _e, name, _s in WHO.values():       # (names are each person's own: nobody else in the mod is called so)
        if name.lower() in taken:
            skipped.append('someone in the mod is already called %s' % name)
    if skipped:
        return {'rows': rows, 'skipped': skipped, 'spots': S}
    ctx = activity.Ctx(gd, pr)
    world = ctx.world
    CL = Clear(gd, pr, world)
    mk = {n: p for n, (_c, p) in ctx.mk.items()}
    mine = tuple(REF.values()) + tuple(MOVED)

    def person(k):
        a = mk.get(ANCHOR[k])
        if a is None:
            skipped.append('no map marker %s' % ANCHOR[k])
            return
        toward = named[LIFE % (HIVE_HERB if k == 'hu' else HIVE_SPRING if k == 'noe' else HIVE_GREAT)][2]
        head = math.atan2(toward[0] - a[0], toward[1] - a[1])
        best = None
        for r in NEAR[k]:
            for t in range(16):
                ang = head + (t // 2 + 0.5) * (0.35 if t % 2 else -0.35)     # (toward the hive first, then fanning out)
                x, y = a[0] + r * math.sin(ang), a[1] + r * math.cos(ang)
                ok, got = CL.ok(x, y, mine)
                if not ok:
                    continue
                s = ctx.spot(x, y)
                if s:
                    best = (s, got)
                    break
            if best:
                break
        if not best:
            skipped.append('no clear ground by %s for %s' % (ANCHOR[k], WHO[k][1]))
            return
        s, got = best
        S[k] = {'p': s, 'rz': math.atan2(a[0] - s[0], a[1] - s[1])}
        rows.append({'what': WHO[k][1], 'p': [round(v) for v in s], 'from %s' % ANCHOR[k]: round(math.hypot(s[0] - a[0], s[1] - a[1])),
                     'clear': {kk: v[0] for kk, v in got.items()}})
    for k in ('noe', 'kal', 'hu'):
        person(k)
    # the spring: down from the hill hive toward the Holdouts, on open ground
    h = named[LIFE % HIVE_SPRING][2]
    a = mk.get(ANCHOR['noe'])
    if a:
        head = math.atan2(a[0] - h[0], a[1] - h[1])
        got = None
        for r in (1800, 2100, 2400, 2800, 3200):
            for t in range(8):
                ang = head + (t // 2 + 0.5) * (0.3 if t % 2 else -0.3)
                x, y = h[0] + r * math.sin(ang), h[1] + r * math.cos(ang)
                if CL.ok(x, y, mine)[0]:
                    got = ctx.spot(x, y)
                    if got:
                        break
            if got:
                break
        if got:
            S['spring'] = {'p': got}
            rows.append({'what': 'the spring (marker)', 'p': [round(v) for v in got], 'from the hive': round(math.hypot(got[0] - h[0], got[1] - h[1])),
                         'clear': {kk: v[0] for kk, v in CL.of(got[0], got[1], mine).items()}})
        else:
            skipped.append('no open ground below the hill hive for the spring')
    # the led swarm: three Vespids by the next cliff hive, off until led there (that hive's own ring, already a hive's ground)
    p5 = named[POOL % HIVE_ON][2]
    got = ctx.around(p5[0], p5[1], 3, radii=(700, 850, 1000, 1150), turns=12, apart=220.0)
    if len(got) < 3:                         # (a cliff hive has no navmesh ground: beside its own swarm, which stands on the land)
        pool_ref = named[POOL % HIVE_ON][1]
        swarm = [r['p'] for c in pr.cells.values() for r in (c.get('refs') or {}).values()
                 if not r.get('removed') and r.get('p') and (((r.get('props') or (r.get('extra') or {}).get('props') or {}).get('parent') or {})
                                                             .get('ref') == pool_ref)]
        got = list(got)
        for p in swarm:
            if len(got) >= 3:
                break
            for t in range(8):
                a_ = t * math.pi / 4
                x, y = p[0] + 200 * math.sin(a_), p[1] + 200 * math.cos(a_)
                if all(math.hypot(x - g[0], y - g[1]) > 180 for g in got + swarm):    # (the hive's own ring: its nest door is its own)
                    got.append((x, y, p[2]))
                    break
    if len(got) < 3:
        skipped.append('room for only %d led Vespids by hive %d' % (len(got), HIVE_ON))
    else:
        S['moved'] = [{'p': g} for g in got[:3]]
        rows.append({'what': 'led Vespids (off until led)', 'p': [[round(v) for v in g] for g in got[:3]], 'by hive': HIVE_ON})
    # inside: the comb by the cliff nest's queen; Keoni's pack by the Great Hive's combs
    brood = _mod_key(pr, 'FOLabVespidBroodQueen', 'CREA')
    nest = _cell_of(pr, NEST % HIVE_HERB)
    if not nest:
        skipped.append('no %s place' % (NEST % HIVE_HERB))
    else:
        q = next((r['p'] for r in pr.cells[nest].get('refs', {}).values() if r.get('base') == brood and not r.get('removed')), None)
        if not q:
            skipped.append('no brood queen in %s' % (NEST % HIVE_HERB))
        else:
            S['comb'] = {'cell': nest, 'p': (q[0] + 90.0 * math.sin(q[5] + math.pi), q[1] + 90.0 * math.cos(q[5] + math.pi), q[2] + 4.0)}
            rows.append({'what': 'nest comb', 'place': NEST % HIVE_HERB, 'p': [round(v) for v in S['comb']['p']], 'from the queen': 90})
    jelly = _mod_key(pr, JELLY)
    great = _cell_of(pr, GREAT_NEST)
    if not great:
        skipped.append('no %s place' % GREAT_NEST)
    else:
        js = sorted((r['p'] for r in pr.cells[great].get('refs', {}).values() if r.get('base') == jelly and not r.get('removed')),
                    key=lambda p: (p[0], p[1]))
        if not js:
            skipped.append('no royal jelly in %s' % GREAT_NEST)
        else:
            j = js[0]
            S['pack'] = {'cell': great, 'p': (j[0] + 70.0, j[1] + 40.0, j[2] + 2.0)}
            rows.append({'what': "Keoni's pack", 'place': GREAT_NEST, 'p': [round(v) for v in S['pack']['p']], 'by the jelly at': [round(v) for v in j[:3]]})
    # the hives, for the hand-over's distances
    for name, n in (('spring hive', HIVE_SPRING), ('great hive', HIVE_GREAT), ('cliff hive', HIVE_HERB)):
        p = named[LIFE % n][2]
        who = {'spring hive': 'noe', 'great hive': 'kal', 'cliff hive': 'hu'}[name]
        if who in S:
            rows.append({'what': '%s to %s' % (WHO[who][1], name), 'distance': round(math.hypot(p[0] - S[who]['p'][0], p[1] - S[who]['p'][1]))})
    S['world'] = world
    S['named'] = {e: named[e] for e in named if e.startswith(('FOLabHive',))}
    return {'rows': rows, 'skipped': skipped, 'spots': S}


# ---------- the step ----------

def _cond(fn, op, value, p1=0, p2=0, run=0, orr=False):
    op = '=' if op == '==' else op
    return {'or': orr, 'use_target': False, 'op': op, 'fn': FN.get(fn, fn), 'p1': p1, 'p2': p2, 'run': run, 'ref': '', 'value': float(value)}


def _game_key(gd, tag, edid):
    f = next((f for f, (i, r) in gd.forms.items() if r.tag == tag and gd.edid(f) == edid), None)
    return gd.key(f) if f is not None else None


def _item(gd, edid, name, likes, tag='MISC'):
    """A MISC (or CONT) of the mod's own: the first of `likes` the game has, renamed, no script."""
    for like in likes:
        for t in ((tag,) if tag != 'MISC' else ('MISC', 'ALCH', 'INGR')):
            k = _game_key(gd, t, like)
            if not k:
                continue
            rec = recordio.load(gd, gd.from_key(k))
            rec['src'] = ''
            rec['subs'] = [s for s in rec['subs'] if s['tag'] not in ('SCRI', 'CNTO', 'COED')]
            if t in ('ALCH', 'INGR'):       # (a look borrowed from food or a flower: kept as a MISC with that model)
                rec = _misc_like(gd, rec)
            recordio.set_field(rec, 'EDID', edid, label='Editor ID')
            recordio.set_field(rec, 'FULL', name)
            for s in rec['subs']:
                if s['tag'] == 'DATA':
                    for f in s.get('fields', ()):
                        if f.get('name') == 'Value':
                            f['value'] = 0
                        if tag == 'CONT' and f.get('name') == 'Flags':
                            f['value'] = int(f['value']) & ~0x2          # (no respawn: Keoni's lei is there once)
            return rec
    raise ValueError('the game has none of %s' % (likes,))


def _misc_like(gd, alch):
    """A MISC with an ALCH's name, model and icon (the nest comb looks like the cazador's egg cluster)."""
    base = recordio.load(gd, gd.from_key(_game_key(gd, 'MISC', 'JournalGeneric')))
    base['src'] = ''
    take = {s['tag']: s for s in alch['subs'] if s['tag'] in ('MODL', 'ICON', 'MICO', 'OBND')}
    base['subs'] = [take.get(s['tag'], s) for s in base['subs'] if s['tag'] not in ('SCRI', 'MODT')]
    return base


def _person(gd, pr, k, items, face):
    import factionfolk as ff
    edid, name, _sex = WHO[k]
    g = dict(ff.GROUPS['court_fighter'])
    g['package'] = 'DefaultSandboxEditorLocation256'
    rec = ff.person(gd, pr, face, edid, name, g, items, [], '')
    rec['subs'] = [s for s in rec['subs'] if not (s['tag'] == 'SNAM' and not next((f.get('value') for f in s.get('fields', ()) if f.get('name') == 'Faction'), None))]
    ff._set_num(rec, 'AIDT', 'Aggression', 0)
    ff._set_num(rec, 'AIDT', 'Confidence', 1)
    return rec


def _hu(gd, pr, spot):
    """Hu Xiulan: one of the Huang already standing and nobody in particular (the An questline's pool: a face of her own),
    a Nongmin woman nearest her spot, renamed and moved; else a Huang of the mod's own."""
    import anquest
    pool = anquest._standing(gd, pr)
    fem = lambda p: bool(__import__('factionfolk')._num(p[1], 'ACBS', 'Flags') & 1)
    fit = [p for p in pool if recordio.field(p[1], 'FULL') == 'Nongmin' and fem(p)]
    if not fit:                              # (25 Nov on: no Nongmin left; a woman Shouwei whose gate keeps her partner gives up her
        import factionfolk as ff             #  face: Hu is a record of her own, dressed as Huang folk, and the Shouwei leaves)
        tf = lambda p: recordio.field(p[1], 'TPLT')
        fem_t = lambda p: bool(tf(p) and not str(tf(p)).startswith('+') and ff._num(recordio.load(gd, gd.from_key(tf(p))), 'ACBS', 'Flags') & 1)
        guards = [p for p in pool if recordio.field(p[1], 'FULL') == 'Shouwei']
        paired = [p for p in guards if fem_t(p) and any(q is not p and math.hypot(q[4][0] - p[4][0], q[4][1] - p[4][1]) < 1200 for q in guards)]
        if not paired:
            return None
        key, rec, ck, rk, _xy = min(paired, key=lambda p: math.hypot(p[4][0] - spot[0], p[4][1] - spot[1]))
        g = dict(ff.GROUPS['huang_folk'])
        g['package'] = 'DefaultSandboxEditorLocation256'
        wear = []
        for e in g['wear']['F']:
            try:
                wear.append((ff._item(gd, pr, e), 1))
            except Exception:
                pass
        new = ff.person(gd, pr, gd.from_key(tf((key, rec))), WHO['hu'][0], WHO['hu'][1], g, wear, [], _mod_key(pr, 'FOLabHuangFaction', 'FACT') or '')
        ff._set_num(new, 'AIDT', 'Aggression', 0)
        ff._set_num(new, 'AIDT', 'Confidence', 1)
        return None, new, (ck, rk), recordio.field(rec, 'EDID')
    key, rec, ck, rk, _xy = min(fit, key=lambda p: math.hypot(p[4][0] - spot[0], p[4][1] - spot[1]))
    rec = json.loads(json.dumps(rec))
    recordio.set_field(rec, 'FULL', WHO['hu'][1])
    return key, rec, (ck, rk), recordio.field(rec, 'EDID')


def apply(pr, gd, P=None):
    import api_quests as aq
    import api_scripts
    import missouriguns
    import heldwatch
    import pinkpearl as PP
    import questrec as qr
    import repstanding as RS
    import tes4
    import vespidhives as VH
    from activity import _new_key
    _zh()
    P = P or plan(gd, pr)
    if P['skipped']:
        raise ValueError('; '.join(P['skipped']))
    S = P['spots']
    world = S['world']
    grid = gd.grid(world if not isinstance(world, str) else gd.from_key(world))
    cell = lambda x, y: gd.key(grid[(int(math.floor(x / 4096.0)), int(math.floor(y / 4096.0)))])
    out, rep, known = [], {'made': [], 'quests': {}}, {}
    pers = lambda e, t='REFR': {'type': t, 'flags': tes4.PERSISTENT, 'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': e}]}

    def record(rec, k=None):
        k = k or _new_key(pr)
        out.append({'op': 'record', 'key': k, 'record': rec})
        known[k] = rec
        rep['made'].append(recordio.field(rec, 'EDID'))
        return k

    def place(ck, base, p, rz=0.0, edid=None, props=None, actor=False):
        k = _new_key(pr)
        ref = {'base': base, 'p': [round(p[0], 1), round(p[1], 1), round(p[2], 1), 0.0, 0.0, round(rz, 4)], 's': 1.0}
        if edid:
            ref.update({'persistent': True, 'edid': edid})
            known[k] = pers(edid, 'ACHR' if actor else 'REFR')
        if props:
            ref['props'] = props
        out.append({'op': 'place', 'cell': ck, 'key': k, 'ref': ref})
        return k
    # items
    keys = {}
    for e in (POT, LEI, COMB):
        keys[e] = record(_item(gd, e, ITEM_NAMES[e], ITEM_LIKE[e]))
    pack = _item(gd, PACK, ITEM_NAMES[PACK], ITEM_LIKE[PACK], tag='CONT')
    import api_characters as ac
    import sidequests
    ac.insert(pack, sidequests._cnto(gd, keys[LEI], 1))
    ac.insert(pack, sidequests._cnto(gd, _mod_key(pr, HONEY), 1))
    keys[PACK] = record(pack)
    msg_key = record(VH._message(*SMOKED_MSG))
    # people: Noelani and Kaleo of the mod's own (faces nobody wears, the island's clothes); Hu Xiulan a Huang already standing
    sk = _mod_key(pr, SURFER, 'NPC_')
    clothes = [(next(f['value'] for f in x['fields'] if f.get('name') == 'Item'), 1) for x in pr.records[sk]['subs']
               if x['tag'] == 'CNTO'] if sk else []
    women, men = missouriguns.women_faces(gd, pr), heldwatch.men_faces(gd, pr)
    used = set()

    def face(pool, races):
        f = next((f for race in races for f in pool.get(race, ()) if gd.key(f) not in used), None)
        if f is None:
            raise ValueError('no free face left')
        used.add(gd.key(f))
        return f
    people, refs = {}, {}
    people['noe'] = record(_person(gd, pr, 'noe', clothes, face(women, ('Hispanic', 'Caucasian', 'AfricanAmerican', 'Asian'))))
    people['kal'] = record(_person(gd, pr, 'kal', clothes, face(men, ('Hispanic', 'Caucasian', 'AfricanAmerican', 'Asian'))))
    for k in ('noe', 'kal'):
        s = S[k]
        refs[k] = place(cell(*s['p'][:2]), people[k], s['p'], s['rz'], REF[k], actor=True)
    got = _hu(gd, pr, S['hu']['p'])
    if got:
        hk, hrec, (hck, hrk), was = got
        out.append({'op': 'remove', 'cell': hck, 'ref': hrk})
        if hk is None:                       # (a Shouwei's face: a record of her own)
            people['hu'] = record(hrec)
        else:
            out.append({'op': 'record', 'key': hk, 'record': hrec})
            known[hk] = hrec
            people['hu'] = hk
        rep['hu recast from'] = was
    else:
        import anquest
        fc = anquest._faces(gd, pr)
        people['hu'] = record(anquest._huang(gd, pr, fc, WHO['hu'][0], WHO['hu'][1], 'tenant', 'F', _mod_key(pr, 'FOLabHuangFaction', 'FACT')))
    refs['hu'] = place(cell(*S['hu']['p'][:2]), people['hu'], S['hu']['p'], S['hu']['rz'], REF['hu'], actor=True)
    people['sw'] = _mod_key(pr, SHOUWEI, 'NPC_')
    rep['faces'] = {k: (gd.edid(gd.from_key(recordio.field(known.get(people[k]) or pr.records[people[k]], 'TPLT')))
                        if recordio.field(known.get(people[k]) or pr.records[people[k]], 'TPLT') else None) for k in ('noe', 'kal', 'hu')}
    # the spring, the led Vespids, the comb, Keoni's pack
    xmh = _game_key(gd, 'STAT', 'XMarkerHeading')
    sp = S['spring']['p']
    refs['spring'] = place(cell(sp[0], sp[1]), xmh, sp, 0.0, REF['spring'])
    vespid = _mod_key(pr, 'FOLabVespid', 'CREA')
    for e, m in zip(MOVED, S['moved']):
        p = m['p']
        place(cell(p[0], p[1]), vespid, (p[0], p[1], p[2] + 8.0), (p[0] * 0.01) % math.tau, e, {'disabled': True}, actor=True)
    place(S['comb']['cell'], keys[COMB], S['comb']['p'])
    place(S['pack']['cell'], keys[PACK], S['pack']['p'], 0.4)
    named = S['named']
    targets = {'spring': refs['spring'], 'noe': refs['noe'], 'kal': refs['kal'], 'hu': refs['hu']}
    # (the hive each quest is about: its life marker, the objective's arrow)
    hive_of = {SPRING: HIVE_SPRING, FEAST: HIVE_GREAT, HERB: HIVE_HERB}
    for e, (ck, rk, _p) in named.items():
        known.setdefault(rk, pers(e))
    # the quests, their scripts, the topics
    sc = api_scripts.scripts()
    qkeys = {q: _new_key(pr) for q in QUESTS}
    skeys = {q: _new_key(pr) for q in QUESTS}
    plains = {}
    for q in QUESTS:
        t = dict(targets, hive=named[LIFE % hive_of[q]][1])
        plains[q] = quest_plain(q, skeys[q], t)
        known[qkeys[q]] = qr.quest_record(dict(plains[q], stages=[], objectives=[]))
    tkeys = {}
    topic_quest = {}
    for (q, _who, topic, *_rest) in lines_spec():
        if topic != 'G':
            topic_quest.setdefault(topic, q)
    for t, q in topic_quest.items():
        rec = qr.topic_record({'edid': topic_edid(t), 'name': T[t], 'priority': 50.0, 'kind': 0, 'quests': [{'quest': qkeys[q], 'links': []}]})
        tkeys[t] = record(rec)
    srecs = {}
    for q in QUESTS:
        c = sc.compile(script_source(q), skeys[q], 'quest', known)
        if not hasattr(c, 'subrecords'):
            raise ValueError('%s: %s' % (SCRIPTS[q], c))
        srecs[q] = sc._record_of(c, SCRIPTS[q])
        known[skeys[q]] = srecs[q]
        out += [{'op': 'record', 'key': skeys[q], 'record': srecs[q]}, {'op': 'record', 'key': qkeys[q], 'record': known[qkeys[q]]}]
        rep['made'] += [q, SCRIPTS[q]]
    V = {q: PP._vars(srecs[q]) for q in QUESTS}
    # conditions
    av = {s: _game_key(gd, 'AVIF', e) for s, (_n, e) in SKILLS.items()}
    asian = _game_key(gd, 'RACE', 'Asian')
    tongue = _mod_key(pr, TONGUE, 'PERK')
    scrap = next((k for k in (_game_key(gd, 'MISC', e) for e in SCRAP) if k), None)
    if not scrap:
        raise ValueError('no scrap metal in the game (%s)' % (SCRAP,))
    item_key = lambda e: keys.get(e) or _mod_key(pr, e) or _game_key(gd, 'ALCH', e) or _game_key(gd, 'MISC', e) or (scrap if e == '$scrap' else None)

    def conds(cs):
        o = []
        for c in cs:
            if c[0] == 'st':
                o.append(_cond('GetStage', c[2], c[3], qkeys[c[1]]))
            elif c[0] == 'v':
                o.append(_cond('GetQuestVariable', c[3], c[4], qkeys[c[1]], V[c[1]][c[2]]))
            elif c[0] == 'skill':
                o.append(_cond('GetActorValue', c[2], c[3], SKILLS[c[1]][0], 0, 1))
            elif c[0] == 'items':
                o.append(_cond('GetItemCount', c[2], c[3], item_key(c[1]), 0, 1))
            elif c[0] == 'asian':
                o.append(_cond('GetIsRace', '==', 1, asian, 0, 1))
            elif c[0] == 'tongue':
                o.append(_cond('HasPerk', '==', 1, tongue, 0, 1))
        return o
    # what the end scripts name: kala, tongbao, the cakes, the scrap, the court's and the Huang's standing
    rep_court = _mod_key(pr, 'FOLabRepCourt', 'REPU')
    stand = _mod_key(pr, RS.QUEST, 'QUST')
    tong = _mod_key(pr, TONGBAO)

    def fill(src):
        def side(m):
            who, n = m.group(1), int(m.group(2))
            o = []
            if stand:
                o.append(RS.bump(who, n))
            if who == 'court' and rep_court and n > 0:
                o.append('AddReputation FOLabRepCourt 1 %d' % max(1, n // 3))
            elif who == 'court' and rep_court and n < 0:
                o.append('AddReputation FOLabRepCourt 0 %d' % max(1, -n // 3))
            return '\n'.join(o) or ''
        src = re.sub(r'\{(court|huang)([+-]\d+)\}', side, src)
        src = src.replace('{scrap}', gd.edid(gd.from_key(scrap)))
        src = re.sub(r'player\.AddItem \$tongbao (\d+)', (lambda m: 'player.AddItem %s %s' % (TONGBAO, m.group(1))) if tong else
                     (lambda m: 'player.AddItem %s %d' % (KALA, 10 * int(m.group(1)))), src)
        src = src.replace('$cake', CAKE)
        return '\n'.join(x for x in src.split('\n') if x.strip())
    for q in QUESTS:
        for st in plains[q]['stages']:
            for e in st['entries']:
                if e.get('script') and e['script'].get('source'):
                    e['script']['source'] = fill(e['script']['source'])
    lines = []
    for q, who, topic, wk, cs, end, skill, choices, bye in lines_spec():
        tp = qr.GREETING if topic == 'G' else tkeys[topic]
        l = aq.new_line_plain(gd, pr, tp, qkeys[q], people[who], words(wk), goodbye=bye, conditions=conds(cs))
        if skill:
            l['skill'] = av[skill]
        l['end'] = {'source': fill(end), 'parts': None} if end else None
        l['begin'] = None
        l['choices'] = [tkeys[t] for t in choices]
        lines.append(l)
    forms = PP._forms(gd, pr, {k: v for k, v in known.items() if v.get('type') in ('REFR', 'ACHR')},
                      {x['key']: x['record'] for x in out if x['op'] == 'record'})
    fulls = {}
    for q in QUESTS:
        full = json.loads(json.dumps(plains[q]))
        errors = aq.compile_quest(full, forms)
        if errors:
            raise ValueError('%s: %s' % (q, errors))
        fulls[q] = full
    compiled = []
    for l in lines:
        errors = aq.compile_line(l, forms)
        if errors:
            raise ValueError('%s: %s (%s)' % (errors[0]['where'], errors[0]['message'], l['responses'][0]['text'][:50]))
        compiled.append(qr.info_record(l))
    before = {k for k, r in pr.records.items() if r.get('type') == 'INFO'}
    pr.apply(LABEL, out)
    pr.apply(LABEL, [{'op': 'record', 'key': qkeys[q], 'record': qr.quest_record(fulls[q])} for q in QUESTS] +
             [{'op': 'record_new', 'record': r} for r in compiled], merge=True)
    global VOICE_ONLY
    VOICE_ONLY = sorted(k for k, r in pr.records.items() if r.get('type') == 'INFO' and k not in before) or ['+NOTHING']
    import os
    if REUSE_FROM and os.path.isdir(REUSE_FROM):
        import library
        import worthtalk
        here = os.path.normcase(os.path.abspath(os.path.dirname(os.path.dirname(library.assets_dir(pr)))))
        if os.path.normcase(os.path.abspath(REUSE_FROM)) != here:
            got = worthtalk.reuse(gd, pr, REUSE_FROM, VOICE, only=set(VOICE_ONLY))
            rep['reused'] = {k: v for k, v in got.items() if k != 'missing'}
            VOICE_ONLY = got['missing'] or ['+NOTHING']
    rep.update({'lines': len(compiled), 'people': {k: recordio.field(known.get(v) or pr.records.get(v) or {}, 'EDID') for k, v in people.items()},
                'quests': {q: NAMES[q] for q in QUESTS}})
    rep['made'] += ['%d lines' % len(compiled)]
    return rep


# ---------- the run-through ----------

class Game:
    """The quests as the game plays them, from the lines' own conditions and end scripts and the scripts' steps."""

    def __init__(self, **kw):
        self.st = {q: 0 for q in QUESTS}
        self.q = {SPRING: {'smoked': 0, 'cleared': 0, 'burnorder': 0, 'burnday': 0.0},
                  FEAST: {'price': 0, 'faked': 0, 'keoni': 0, 'found': 0},
                  HERB: {'smoked': 0, 'cleared': 0, 'burnorder': 0, 'burnday': 0.0, 'ledoff': 0, 'found': 0}}
        self.skills = {s: 0 for s in SKILLS}
        self.items = {POT: 0, LEI: 0, COMB: 0, HONEY: 0, JELLY: 0, '$scrap': 0, KALA: 0, '$tongbao': 0,
                      'WaterPurified': 0, '$cake': 0}
        self.asian = self.tongue = False
        self.disabled = set()
        self.at = None                       # (the hive the player stands by)
        self.days, self.far = 0.0, False
        self.standing = {'court': 0, 'huang': 0}
        self.__dict__.update(kw)

    def holds(self, c):
        ops = {'==': lambda a, b: a == b, '>=': lambda a, b: a >= b, '<=': lambda a, b: a <= b, '<': lambda a, b: a < b, '>': lambda a, b: a > b}
        if c[0] == 'st':
            return ops[c[2]](self.st[c[1]], c[3])
        if c[0] == 'v':
            return ops[c[3]](self.q[c[1]][c[2]], c[4])
        if c[0] == 'skill':
            return ops[c[2]](self.skills[c[1]], c[3])
        if c[0] == 'items':
            return ops[c[2]](self.items[c[1]], c[3])
        if c[0] == 'asian':
            return self.asian
        if c[0] == 'tongue':
            return self.tongue
        raise KeyError(c[0])

    def run(self, src):
        lines = [x.strip() for x in src.split('\n')]
        skip = 0
        for s in lines:
            if skip:
                skip = skip + 1 if s.startswith('if ') else skip - 1 if s == 'endif' else skip
                continue
            m = re.match(r'if player\.GetItemCount (\S+) < (\d+)', s)
            if m:
                if not self.items.get(m.group(1), 0) < int(m.group(2)):
                    skip = 1
                continue
            m = re.match(r'if GetStage (\S+) < (\d+)', s)
            if m:
                if not self.st[m.group(1)] < int(m.group(2)):
                    skip = 1
                continue
            if s == 'endif':
                continue
            m = re.match(r'set (\w+)\.(\w+) to (\S+)', s)
            if m:
                self.q[m.group(1)][m.group(2)] = self.days if m.group(3) == 'GameDaysPassed' else float(m.group(3))
            m = re.match(r'SetStage (\S+) (\d+)', s)
            if m:
                self.st[m.group(1)] = int(m.group(2))
            m = re.match(r'player\.(Add|Remove)Item (\S+) (\d+)', s)
            if m:
                it = '$scrap' if m.group(2) == '{scrap}' else m.group(2)
                self.items[it] = self.items.get(it, 0) + (1 if m.group(1) == 'Add' else -1) * int(m.group(3))
            m = re.match(r'\{(court|huang)([+-]\d+)\}', s)
            if m:
                self.standing[m.group(1)] += int(m.group(2))

    def script(self):
        """Each quest script's steps, once."""
        for q, hive in ((SPRING, HIVE_SPRING), (HERB, HIVE_HERB)):
            v = self.q[q]
            if self.st[q] >= 10:
                if v['smoked'] == 0 and self.items[POT] >= 1 and self.at == hive:
                    self.items[POT] -= 1
                    self.disabled.add(POOL % hive)
                    v['smoked'] = 1
                if v['cleared'] == 0 and (LIFE % hive) in self.disabled:
                    v['cleared'] = 1
                if self.st[q] < 30 and (v['smoked'] or v['cleared']):
                    self.st[q] = 30
            if v['burnorder'] == 1 and self.days - v['burnday'] >= 1 and self.far:
                self.disabled.add(LIFE % hive)
                v['burnorder'] = 2
                v['cleared'] = 1
        v = self.q[HERB]
        if v['ledoff'] == 1:
            v['ledoff'] = 2
            self.disabled.add(POOL % HIVE_HERB)
            self.disabled -= set(MOVED)
        for q in (FEAST, HERB):
            item = LEI if q == FEAST else COMB
            if self.q[q]['found'] == 0 and self.st[q] >= 10 and self.items[item] >= 1:
                self.q[q]['found'] = 1

    def say(self, who, topic):
        for q, w, t, wk, cs, end, _sk, choices, bye in lines_spec():
            if w == who and t == topic and all(self.holds(c) for c in cs):
                if end:
                    self.run(end)
                self.script()
                return wk, choices, bye
        return None, [], True


def play(game, steps):
    """A route: ('talk', who) greets; a topic must be offered by the line before; ('do', what) acts in the world:
    'smoke7' / 'smoke4' stand by a hive with the pot, 'kill7' / 'kill4' / 'kill1' its queen dies, 'jelly' / 'comb' / 'lei'
    picked up, 'day' a day passes far away. (log, ok)."""
    log, offered = [], []
    for s in steps:
        if isinstance(s, tuple) and s[0] == 'talk':
            who = s[1]
            w, offered, bye = game.say(who, 'G')
            log.append(w)
            if w is None:
                return log + ['%s said nothing' % who], False
            continue
        if isinstance(s, tuple) and s[0] == 'do':
            what = s[1]
            if what.startswith('smoke'):
                game.at = int(what[5:])
            elif what.startswith('kill'):
                game.disabled.add(LIFE % int(what[4:]))
            elif what == 'day':
                game.days += 1.5
                game.far = True
            else:
                game.items[{'jelly': JELLY, 'comb': COMB, 'lei': LEI}[what]] += 1
            game.script()
            game.at, game.far = None, False
            continue
        who, t = s
        if t not in offered:
            return log + ['%s not offered' % t], False
        w, offered, bye = game.say(who, t)
        log.append(w)
        if w is None:
            return log + ['%s said nothing' % t], False
    return log, True


ROUTES = {
    # (game settings, route, what must hold after)
    'spring: kill the queen': (dict(), [('talk', 'noe'), ('noe', 'sp_what'), ('do', 'kill7'), ('talk', 'noe'), ('noe', 'sp_clear')],
                               lambda g: g.st[SPRING] == 100 and g.items[KALA] == 60),
    'spring: smoke (Survival)': (dict(skills={'Survival': 50}), [('talk', 'noe'), ('noe', 'sp_what'), ('noe', 'sp_smoke'), ('do', 'smoke7'),
                                                                ('talk', 'noe'), ('noe', 'sp_clear')],
                                 lambda g: g.st[SPRING] == 105 and POOL % HIVE_SPRING in g.disabled and LIFE % HIVE_SPRING not in g.disabled),
    'spring: smoke (Science)': (dict(skills={'Science': 50}), [('talk', 'noe'), ('noe', 'sp_what'), ('noe', 'sp_smoke'), ('do', 'smoke7'),
                                                              ('talk', 'noe'), ('noe', 'sp_clear')], lambda g: g.st[SPRING] == 105),
    'spring: smoke fails, then pipe': (dict(skills={'Repair': 50}, items={'$scrap': 6}),
                                       [('talk', 'noe'), ('noe', 'sp_what'), ('noe', 'sp_smoke'), ('noe', 'sp_pipe')],
                                       lambda g: g.st[SPRING] == 110 and g.items['$scrap'] == 1 and not (g.disabled - set(MOVED))),
    'spring: pipe without scrap fails': (dict(skills={'Repair': 50}), [('talk', 'noe'), ('noe', 'sp_what'), ('noe', 'sp_pipe')],
                                         lambda g: g.st[SPRING] == 10),
    'spring: bring them to tribute': (dict(skills={'Speech': 75}), [('talk', 'noe'), ('noe', 'sp_what'), ('noe', 'sp_court'), ('do', 'day'),
                                                                    ('talk', 'noe')],
                                      lambda g: g.st[SPRING] == 120 and LIFE % HIVE_SPRING in g.disabled),
    'spring: tribute refused, then kill': (dict(skills={'Speech': 40}), [('talk', 'noe'), ('noe', 'sp_what'), ('noe', 'sp_court'),
                                                                        ('noe', 'sp_kill'), ('do', 'kill7'), ('talk', 'noe'), ('noe', 'sp_clear')],
                                           lambda g: g.st[SPRING] == 100),
    'spring: not yet': (dict(), [('talk', 'noe'), ('noe', 'sp_what'), ('noe', 'sp_kill'), ('talk', 'noe'), ('noe', 'sp_clear')],
                        lambda g: g.st[SPRING] == 10),
    'spring: refuse': (dict(), [('talk', 'noe'), ('noe', 'sp_no')], lambda g: g.st[SPRING] == 0),
    'feast: bring the jelly': (dict(), [('talk', 'kal'), ('kal', 'fe_where'), ('kal', 'fe_yes'), ('do', 'jelly'), ('talk', 'kal'), ('kal', 'fe_jelly')],
                               lambda g: g.st[FEAST] == 100 and g.items[KALA] == PRICE),
    'feast: haggle, then the jelly': (dict(skills={'Barter': 55}), [('talk', 'kal'), ('kal', 'fe_pay'), ('kal', 'fe_haggle'), ('kal', 'fe_yes'),
                                                                   ('do', 'jelly'), ('talk', 'kal'), ('kal', 'fe_jelly')],
                                      lambda g: g.st[FEAST] == 100 and g.items[KALA] == PRICE_HAGGLED),
    'feast: haggle fails': (dict(), [('talk', 'kal'), ('kal', 'fe_pay'), ('kal', 'fe_haggle'), ('kal', 'fe_yes'), ('do', 'jelly'),
                                     ('talk', 'kal'), ('kal', 'fe_jelly')], lambda g: g.items[KALA] == PRICE),
    'feast: pass off honey': (dict(skills={'Science': 60}, items={HONEY: 2}), [('talk', 'kal'), ('kal', 'fe_where'), ('kal', 'fe_yes'),
                                                                              ('talk', 'kal'), ('kal', 'fe_fake')],
                              lambda g: g.st[FEAST] == 105 and g.items[HONEY] == 0 and g.q[FEAST]['faked'] == 1),
    'feast: the fake seen through': (dict(skills={'Science': 30}, items={HONEY: 2}), [('talk', 'kal'), ('kal', 'fe_where'), ('kal', 'fe_yes'),
                                                                                     ('talk', 'kal'), ('kal', 'fe_fake')],
                                     lambda g: g.st[FEAST] == 10 and g.items[HONEY] == 2),
    'feast: keep it': (dict(), [('talk', 'kal'), ('kal', 'fe_where'), ('kal', 'fe_yes'), ('do', 'jelly'), ('talk', 'kal'), ('kal', 'fe_keep')],
                       lambda g: g.st[FEAST] == 110 and g.items[JELLY] == 1 and g.standing['court'] < 0),
    "feast: Keoni's lei, then the jelly": (dict(), [('talk', 'kal'), ('kal', 'fe_where'), ('kal', 'fe_yes'), ('do', 'lei'), ('do', 'jelly'),
                                                    ('talk', 'kal'), ('kal', 'fe_lei'), ('kal', 'fe_jelly')],
                                           lambda g: g.st[FEAST] == 100 and g.q[FEAST]['keoni'] == 1 and g.items[KALA] == PRICE + 30),
    "feast: the lei after the feast": (dict(), [('talk', 'kal'), ('kal', 'fe_where'), ('kal', 'fe_yes'), ('do', 'jelly'), ('talk', 'kal'),
                                                ('kal', 'fe_jelly'), ('do', 'lei'), ('talk', 'kal'), ('kal', 'fe_lei')],
                                       lambda g: g.q[FEAST]['keoni'] == 1),
    'feast: refuse': (dict(), [('talk', 'kal'), ('kal', 'fe_no')], lambda g: g.st[FEAST] == 0),
    'fengfang: the comb': (dict(), [('talk', 'hu'), ('hu', 'fg_what'), ('do', 'comb'), ('talk', 'hu'), ('hu', 'fg_comb')],
                           lambda g: g.st[HERB] == 100 and g.items['$cake'] == 3),
    'fengfang: no comb yet': (dict(), [('talk', 'hu'), ('hu', 'fg_what'), ('hu', 'fg_comb')], lambda g: g.st[HERB] == 10),
    'fengfang: smoke': (dict(skills={'Survival': 50}), [('talk', 'hu'), ('hu', 'fg_what'), ('hu', 'fg_smoke'), ('do', 'smoke4'),
                                                       ('talk', 'hu'), ('hu', 'fg_clear')],
                        lambda g: g.st[HERB] == 105 and POOL % HIVE_HERB in g.disabled),
    'fengfang: the queen killed': (dict(), [('talk', 'hu'), ('hu', 'fg_what'), ('do', 'kill4'), ('talk', 'hu'), ('hu', 'fg_clear')],
                                   lambda g: g.st[HERB] == 105),
    'fengfang: the Shouwei burn it': (dict(skills={'Speech': 65}), [('talk', 'hu'), ('hu', 'fg_what'), ('hu', 'fg_guard'), ('talk', 'sw'),
                                                                   ('sw', 'sw_ask'), ('do', 'day'), ('talk', 'hu'), ('hu', 'fg_clear')],
                                      lambda g: g.st[HERB] == 120 and LIFE % HIVE_HERB in g.disabled and g.standing['huang'] > 0),
    'fengfang: the Shouwei eased (Asian)': (dict(skills={'Speech': 47}, asian=True), [('talk', 'hu'), ('hu', 'fg_what'), ('talk', 'sw'),
                                                                                     ('sw', 'sw_ask')],
                                            lambda g: g.q[HERB]['burnorder'] == 1),
    'fengfang: the Shouwei refuse': (dict(skills={'Speech': 47}), [('talk', 'hu'), ('hu', 'fg_what'), ('talk', 'sw'), ('sw', 'sw_ask')],
                                     lambda g: g.q[HERB]['burnorder'] == 0 and g.st[HERB] == 10),
    'fengfang: lead them off': (dict(skills={'Survival': 65}, items={HONEY: 2}), [('talk', 'hu'), ('hu', 'fg_what'), ('hu', 'fg_lead')],
                                lambda g: g.st[HERB] == 110 and POOL % HIVE_HERB in g.disabled and not (set(MOVED) & g.disabled)),
    'fengfang: lead without honey fails': (dict(skills={'Survival': 65}), [('talk', 'hu'), ('hu', 'fg_what'), ('hu', 'fg_lead')],
                                           lambda g: g.st[HERB] == 10),
    'fengfang: refuse': (dict(), [('talk', 'hu'), ('hu', 'fg_no')], lambda g: g.st[HERB] == 0),
}


def routes():
    R = {}
    for name, (kw, steps, after) in ROUTES.items():
        g = Game()
        g.disabled = set(MOVED)              # (the led Vespids are placed off)
        for k, v in kw.items():
            if isinstance(v, dict):
                getattr(g, k).update(v)
            else:
                setattr(g, k, v)
        log, ok = play(g, steps)
        R[name] = (log, ok and after(g))
    return R
