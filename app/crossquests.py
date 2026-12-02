"""Quests between the sides (the user, 26 Nov 2026 ~10:25: "add a couple extra quests that are 'interfactional' somehow, like
they affect your standing with one or the other, since there is supposed to be some contention on the island. since you
are creative, i know you'll think of some fun scenarios"). Four quests, each playing two or more sides against each other,
each way through moving the island's standings its own way: fame and infamy on the four reputations (piratedeal.REPS and
the Captain's Guard's, AddReputation) and the hidden scores of Your Name on the Water (repstanding.bump).

Built on what is decided (docs/waikiki-lore.md, waikiki-decisions.md, the installed quests): the Holdouts refuse tribute
and bringing them back is the court's task ("Taxes due"); catchers take people for the court before tribute day; the
landowners of the An dynasty deal with the pirates; pirate traders pay in charged cells, the Huáng in tongbao, the court in
kala; the Pink Pearl's Keeper allows no blood under her roof and can send word out to the Flotilla.

What is invented here (lean; each in docs/waikiki-decisions.md, "built 26 Nov, user may change"):
- **Walt Dempsey**, a court tax collector at the Royal Hawaiian's tribute yard (`P['collector']`).
- **Sam Ahuna**, who speaks for the Holdouts, and the Holdouts' tithe chest beside him (locked; his key).
- **Dale Rourke**, a court catcher the Huáng caught on their side of Makapuʻu Gate, and **Lin Hao**, the young Nongmin farmhand he
  took, in the court's cages at the Natatorium.
- **Qian Bo**, a noble house's factor just inside Makapuʻu Gate, buying the pirates' charged cells.
- **Nico Duarte**, a Flotilla gunner who lost one of Captain Io's boats and its cargo, hiding at the Pink Pearl.

1. **Taxes Due** (`QUESTS['taxes']`, the court, the Holdouts, the pirates): Walt wants the Holdouts' tithe.
   - Talk Sam round (Speech `TAX_TALK`), frighten him (Intimidate `TAX_THREAT`; Dread Name always), take it from his body
     (a fight), or pick the tithe chest (Lockpick, hard) and walk off with it: court fame and favour; or
   - tell Walt they've nothing this year (Speech `TAX_LIE`; Captain's Kin is believed): the Holdouts keep it, the court
     grows suspicious; or
   - broker pirate protection (Speech `TAX_PIRATE` with Sam, then the Kahala trader): the Holdouts pay the pirates
     instead: pirate fame and standing, court infamy.
2. **A Catcher Caught** (`QUESTS['catcher']`, the Huáng, the court): Zhao Lei holds Dale Rourke at the gate.
   - Free him by talk (Speech `CC_TALK`, `CC_TALK_ZH` with Two Tongues), a bribe (`CC_BRIBE` tongbao), cut him loose at night
     (Lockpick `CC_PICK`), or feign his death (Medicine `CC_MED`): the court's favour, the Huáng's disgrace (but the last);
   - trade him for Lin Hao: get him out of the cages (Lockpick `CC_CAGE`, or Walt releases him: the court's favour or
     Captain's Kin, else `CC_RANSOM` kala), and Zhao hands Rourke over: face with the Huáng, a little favour with the court;
   - let the Huáng judge him, or do it yourself (Dread Name, or the Huáng giving you face): the Huáng's face, the court's
     suspicion (and infamy, if it was your hand).
3. **Cells for Silk** (`QUESTS['cells']`, the pirates, the Huáng's government, its nobles, the court): the Koko Marina
   boatyard hand sends a crate of charged cells to Qian Bo.
   - Through the gate: Zhao stops anyone carrying it by day, or by night unless sneaking. In Mandarin (Two Tongues), a lie
     (Speech `CS_LIE`), `CS_BRIBE` tongbao, or surrender it.
   - Qian pays `CS_PAY` tongbao, `CS_HAGGLE_PAY` with Barter `CS_HAGGLE` or Dread Name; or a fight for what he carries.
   - Or tip Zhao off (Science `CS_SCI` reads the seals: Vault-made), or sell the crate and the route to Linda Moreno (court).
   - Back at the boatyard: cells for a run done; a lost crate, a tip-off or a sale costs you with the pirates.
4. **Sanctuary** (`QUESTS['refuge']`, the pirates, the court, the Captain's Guard): Nico Duarte wants the court's protection.
   - He talks to you (Speech `SA_TALK`; Raised on the Boats, at once).
   - Vouch for him to Marcus Bell of the Kahuna's Guard (the court's favour, Captain's Kin, or Speech `SA_COURT`), to
     Lieutenant Kowalski of the Captain's Guard (the Guard's trust or Speech `SA_GUARD`), sell him to Io through the
     Keeper (Barter `SA_SELL`, or Dread Name at twice the price), have the Keeper keep him on (Speech `SA_KEEP`, Soft Touch,
     or the Keeper's Scales done), or shed blood under her roof.

The world at rest (docs/waikiki-weak-spots-1126.md): nothing starts until you ask or act. Zhao stops you only because you
carry the crate; the people of these quests stand where they are until a way through moves them.

    plan(gd, pr)       {'rows', 'skipped', 'spots'}
    apply(pr, gd, P)   one Undo (VOICE: the quests' lines; ZH: Lin Hao's Mandarin)
    routes()           every way through, played on the lines' own conditions and end scripts and the quests' scripts
"""
import json
import math
import re

import recordio

LABEL = 'Quests between the sides: taxes due, a catcher caught, cells for silk, sanctuary'
QUESTS = {'taxes': 'FOLabXQTaxesDue', 'catcher': 'FOLabXQCatcherCaught', 'cells': 'FOLabXQCellsForSilk', 'refuge': 'FOLabXQSanctuary'}
NAMES = {'taxes': 'Taxes Due', 'catcher': 'A Catcher Caught', 'cells': 'Cells for Silk', 'refuge': 'Sanctuary'}
VOICE = list(QUESTS.values())
VOICE_ONLY = None
REUSE_FROM = r'D:\FOLab-xq\home2'     # (the rehearsal's FOLab home: its takes, by line words, onto these lines)
ZH = {}

# the people of these quests: key: (editor ID, name, sex, races, kind)
PEOPLE = {
    'walt': ('FOLabXQCollectorWalt', 'Walt Dempsey', 'M', ('Caucasian', 'Hispanic', 'AfricanAmerican'), 'court'),
    'sam': ('FOLabXQHoldoutSam', 'Sam Ahuna', 'M', ('Hispanic', 'Asian', 'AfricanAmerican', 'Caucasian'), 'holdout'),
    'rourke': ('FOLabXQCatcherRourke', 'Dale Rourke', 'M', ('Caucasian', 'Hispanic', 'AfricanAmerican', 'Asian'), 'bound'),
    'xiaoyu': ('FOLabXQNongminLinHao', 'Lin Hao', 'M', ('Asian',), 'huang'),
    'qian': ('FOLabXQFactorQian', 'Qian Bo', 'M', ('Asian',), 'huang'),
    'duarte': ('FOLabXQGunnerDuarte', 'Nico Duarte', 'M', ('Hispanic', 'Caucasian', 'AfricanAmerican', 'Asian'), 'refuge'),
}
# the game's people these quests talk to (records of the mod's own, already placed)
THEIRS = {'zhao': 'FOLabMakapuuGuard', 'marina': 'FOLabPearlBoatyardHand', 'kahala': 'FOLabPirateTraderKahala',
          'linda': 'FOLabWaikikiTrader', 'bell': 'FOLabKahunaGuard01', 'kowalski': 'FOLabMissouriKnightKowalski',
          'keeper': 'FOLabPearlKeeper'}
REF = {'walt': 'FOLabXQCollectorWaltREF', 'sam': 'FOLabXQHoldoutSamREF', 'chest': 'FOLabXQTitheChestREF',
       'rourke': 'FOLabXQCatcherRourkeREF', 'rourke_home': 'FOLabXQCatcherRourkeHomeREF',
       'xiaoyu': 'FOLabXQNongminLinHaoREF', 'xiaoyu_home': 'FOLabXQNongminLinHaoHomeREF', 'qian': 'FOLabXQFactorQianREF',
       'duarte': 'FOLabXQGunnerDuarteREF', 'duarte_court': 'FOLabXQGunnerDuarteCourtREF', 'duarte_guard': 'FOLabXQGunnerDuarteGuardREF',
       'zhao': 'FOLabMakapuuGuardREF'}
ITEMS = {'tithe': ('FOLabXQHoldoutsTithe', "The Holdouts' Tithe"), 'crate': ('FOLabXQCellCrate', 'Sealed Crate of Cells'),
         'chestkey': ('FOLabXQTitheChestKey', 'Tithe Chest Key')}
MISC_LIKE = ('VRRCMisfitsDrugs', 'Briefcase', 'LunchBox')
CHEST_LIKE = ('FootLockerMilitary01', 'FootLocker01', 'NVFootLocker', 'AmmoBox01')
KALA, TONGBAO, CELL, STIM, KOA = 'Caps001', 'FOLabTongbao', 'AmmoSmallEnergyCell', 'Stimpak', 'FOLabKoaArmor'
SCALES = 'FOLabPearlScales'
NAME_Q = 'FOLabNameOnWater'
TALK_G, THREAT_G = 'FOLabTraitTalk', 'FOLabTraitThreat'
TRAITS = {'dread': 'FOLabTraitDreadName', 'kin': 'FOLabTraitCaptainsKin', 'boats': 'FOLabTraitRaisedOnTheBoats',
          'soft': 'FOLabTraitSoftTouch', 'tongues': 'FOLabTraitTwoTongues'}
REPS = {'court': 'FOLabRepCourt', 'pirates': 'FOLabRepPirates', 'huang': 'FOLabRepHuang', 'guard': 'FOLabRepGuard'}
GLOBALS = {'holdouts': 'FOLabXQHoldoutsPayPirates', 'nobles': 'FOLabXQNoblesBoughtCells', 'duarte': 'FOLabXQDuarteWent'}

# checks
TAX_TALK, TAX_THREAT, TAX_LIE, TAX_PIRATE, CHEST_LOCK = 85, 70, 60, 50, 75
CC_TALK, CC_TALK_ZH, CC_BRIBE, CC_PICK, CC_MED, CC_CAGE, CC_RANSOM = 70, 50, 30, 60, 60, 50, 100
CS_LIE, CS_BRIBE, CS_PAY, CS_HAGGLE, CS_HAGGLE_PAY, CS_SCI, CS_RUN_PAY, CS_SOLD, CS_KEPT_DAYS = 55, 20, 15, 50, 30, 50, 40, 80, 3
SA_TALK, SA_COURT, SA_GUARD, SA_SELL, SA_KEEP, SA_PRICE = 40, 50, 50, 60, 50, 60
INSIDE = 800.0                          # (Qian and Lin Hao's home: this far inside Makapu'u Gate, toward the Border Post)
ROAD_CLEAR = 450.0                      # (the chest and the people of these quests this far from road pieces where there's room)
STOP_AT = 800.0                         # (Zhao stops anyone with the crate this near him)
NIGHT = (20, 5)
# rewards
TAX_REWARD = [(KOA, 1), (KALA, 50)]
HOLDOUT_THANKS = [(STIM, 3), (KALA, 20)]
PIRATE_CUT = 30
STASH = [(CELL, 30), ('Weap10mmPistol', 1), ('Ammo10mm', 24)]
ROURKE_PAY = 20

# What each way through does to your standings: ending: [(side, fame 1 / infamy 0 / None, step, score)]
STANDING = {
    'tax_talk': [('court', 1, 1, 10)], 'tax_threat': [('court', 1, 1, 8)], 'tax_force': [('court', 1, 1, 5)],
    'tax_stolen': [('court', 1, 1, 6)], 'tax_lied': [('court', None, 0, -10)], 'tax_lie_failed': [('court', None, 0, -5)],
    'tax_pirates': [('pirates', 1, 1, 10), ('court', 0, 1, -15)],
    'cc_talk': [('court', 1, 1, 10), ('huang', None, 0, -10)], 'cc_bribe': [('court', None, 0, 5), ('huang', None, 0, -5)],
    'cc_cut': [('court', 1, 1, 10), ('huang', None, 0, -5)], 'cc_feign': [('court', 1, 1, 10)],
    'cc_trade': [('huang', 1, 1, 10), ('court', None, 0, 5)], 'cc_judged': [('huang', 1, 1, 10), ('court', None, 0, -10)],
    'cc_yours': [('huang', 1, 1, 15), ('court', 0, 1, -15)],
    'cs_run': [('pirates', 1, 1, 10), ('huang', None, 0, -5)], 'cs_tipped': [('huang', 1, 1, 15), ('pirates', 0, 1, -15)],
    'cs_proof': [('huang', None, 0, 5)], 'cs_sold': [('court', 1, 1, 10), ('pirates', 0, 1, -15)],
    'cs_surrendered': [('huang', None, 0, 5), ('pirates', None, 0, -10)], 'cs_seized': [('huang', None, 0, -5), ('pirates', None, 0, -10)],
    'cs_factor_dead': [('huang', 0, 1, -20)], 'cs_kept': [('pirates', 0, 1, -10)],
    'sa_court': [('court', 1, 1, 10), ('pirates', 0, 1, -10)], 'sa_guard': [('guard', 1, 1, 10), ('pirates', 0, 1, -10), ('court', None, 0, -5)],
    'sa_io': [('pirates', 1, 1, 15)], 'sa_kept': [('pirates', 1, 1, 5)], 'sa_blood': [('pirates', 0, 1, -10)],
}

W = {
    # ----- Taxes Due: Walt Dempsey, the court's collector -----
    'w_hi': "Walt Dempsey, the Kahuna's collector. Everybody pays the Kahuna, friend. Most of them even smile about it.",
    'w_back': "Back again. Tribute doesn't collect itself.",
    'w_work': "Any work for the court?",
    'w_work_r': "The Holdouts, up Wai'alae Iki. Walls, trapped trails, and nobody's paid the Kahuna a thing in years. Go up and bring their tithe down. Ask for Sam Ahuna. The court pays well, and it remembers.",
    'w_tithe': "Here's the Holdouts' tithe.",
    'w_tithe_r': "Well, look at that. The Holdouts, paying. I'll see it reaches the Kahuna's share. Here: koa armour, and kala. The court won't forget.",
    'w_none': "The Holdouts have nothing to give this year.",
    'w_none_yes': "[SUCCEEDED] Nothing? ...Fine. A dry year's a dry year. I'll write them down for next time.",
    'w_none_kin': "Your family's word is good with the court. If you say they've nothing, they've nothing. Next year, then.",
    'w_none_no': "[FAILED] Nothing. Up there, behind their walls. You expect me to write that down? Bring it, or don't come back.",
    'w_pirates_r': "So the Holdouts pay the pirates now. Somebody brokered that. The court's going to want a name.",
    # Walt on the boy in the cages (A Catcher Caught)
    'w_girl': "The Huang boy in the cages. Release him to me.",
    'w_girl_yes': "For you? The court can spare one. Take him, and don't tell the pirates where he went.",
    'w_girl_pay': "He's tribute. Tribute has a price. A hundred kala, and he's yours to walk out.",
    'w_girl_paid': "Pay it, then.",
    'w_girl_paid_r': "Done. He's yours. I never saw him.",
    'w_rourke': "Dale Rourke's back from the Huang side.",
    'w_rourke_r': "So he is. The court looks after its own, and after those who bring its own home. Here.",
    # ----- Sam Ahuna, the Holdouts -----
    's_hi': "That's far enough. You're inside the Holdouts' walls, so you either came by the safe way or somebody wants you here. Which?",
    's_back': "You again.",
    's_tithe': "The court wants your tithe.",
    's_tithe_r': "The court wants. The court always wants. We stopped paying because the court sends nothing back but collectors and catchers.",
    's_talk': "Pay this once and they leave you be. Refuse and they send fighters.",
    's_talk_yes': "[SUCCEEDED] ...You're not wrong. Better a chest than our sons. Take it. Tell your collector it's the last he'll see for a while.",
    's_talk_no': "[FAILED] Leave us be? They never leave anybody be. No.",
    's_threat': "Hand it over, or I take it.",
    's_threat_yes': "[SUCCEEDED] All right. All right! Take the chest. Then get out of our valley.",
    's_threat_no': "[FAILED] You and whose army? Get off our hill.",
    's_fight': "Then I'll take it off your body.",
    's_fight_r': "Try it.",
    's_lie': "Keep it. I'll tell the collector you've nothing.",
    's_lie_r': "You'd do that? Then you're the first one from down there who's done us a kindness. Tell him, and come back.",
    's_told': "I told the collector you've nothing this year.",
    's_told_r': "And he believed you. Here. It's not much, but it's honest. And you're welcome inside these walls.",
    's_pirates': "The pirates would keep the court off you, for a share.",
    's_pirates_yes': "[SUCCEEDED] The pirates. ...They'd keep the collectors on the coast road, at least. Arrange it. I'll pay them what we'd have paid the court.",
    's_pirates_no': "[FAILED] Swap one master for a worse one? No.",
    's_gone': "You took our tithe down the hill. Don't come back up it.",
    # the Kahala trader on the Holdouts' protection
    'kh_holdouts': "The Holdouts up Wai'alae Iki want your protection. They'll pay what the court asked.",
    'kh_holdouts_r': "Inland people, paying us to keep the Kahuna's collectors off them. I like it. Here's your cut. We'll send word up the hill.",
    # ----- A Catcher Caught: Zhao Lei at the gate (broken English) -----
    'z_who': "Who's that, tied up by the gate?",
    'z_who_r': "Court catcher. He come over our side, take boy from field. Lin Hao. Now he in court cage, Natatorium. He stay here. We decide what happen.",
    'z_free': "Let him go. The court will come burning for this.",
    'z_free_yes': "[SUCCEEDED] ...Court come with fire, many die. One catcher not worth. Take him. Go.",
    'z_free_no': "[FAILED] Court take our boy. Court can come. We wait.",
    'z_free_zh': "Let him go. Speak to the elders for me.",
    'z_free_zh_yes': "[SUCCEEDED] You speak like us. ...Good. I tell elders. Take him, go.",
    'z_bribe': "Thirty tongbao says he slipped his ropes.",
    'z_bribe_r': "...Ropes old. Maybe he slip. I not see.",
    'z_trade': "Bring the boy back, and the catcher's mine to take home?",
    'z_trade_r': "Boy come home, catcher go. Fair. You bring him.",
    'z_his': "He's yours. Judge him.",
    'z_his_r': "Good. Shouwei take him behind gate. You not see again.",
    'z_mine': "Give him to me. I'll do it.",
    'z_mine_r': "You do it. Then everyone know. Court know too.",
    'z_back': "Lin Hao is home.",
    'z_back_r': "Boy home. Catcher yours. Take him, go back to court. We remember this.",
    # Rourke, tied up
    'r_hi': "Hey. You. You're not one of them. Get me loose before they decide.",
    'r_why': "Why did you take the boy?",
    'r_why_r': "Tribute's due and my band was one short. He was alone in the maize, and the gate's a long way off. Wrong side of the line. Bad luck, mine and hers.",
    'r_cut': "Hold still. I'll cut the ropes.",
    'r_cut_r': "Easy, easy. ...I'm gone. Tell the court Dale Rourke owes you.",
    'r_cut_day': "Not now. Every guard on the gate's watching. After dark.",
    'r_feign': "Drink this. You'll look dead for an hour.",
    'r_feign_r': "You're crazy. ...Give it here.",
    'r_home': "You got me home. I won't forget it.",
    # ----- Cells for Silk: the boatyard hand (pirate), Zhao at the gate, Qian Bo -----
    'm_run': "Got a run that needs doing?",
    'm_run_r': "A crate of charged cells, sealed, for a man called Qian Bo, just inside Makapu'u Gate. A noble house's factor. Their lords like our cells, and they pay in silk and coin. The gate guard mustn't see it. Bring me his payment and I'll pay you.",
    'm_done': "Qian Bo took the crate.",
    'm_done_r': "Then the run's done. Forty cells. You'd make a decent courier.",
    'm_lost': "I lost your crate.",
    'm_lost_r': "Lost it. At the gate, I bet. That's cells I'll be paying the Flotilla for. Don't come asking for another run.",
    'm_dead_r': "The factor's dead? Then the run's dead, and the lords will want to know who did it. Not my problem.",
    'm_heard_r': "I heard where my crate went. Into the court's hands, or the gate's. The crews will hear about you.",
    'z_stop': "Stop. What in crate?",
    'z_zh': "Seed and tools for the Baron's tenants. The Baron's man waits.",
    'z_zh_r': "Speak good. Baron's tenants. Go.",
    'z_lie': "Seed grain, for the market.",
    'z_lie_yes': "[SUCCEEDED] Seed. Heavy seed. ...Go.",
    'z_lie_no': "[FAILED] Seed not hum. Seed not have seal. I take it.",
    'z_coins': "Twenty tongbao and you never saw it.",
    'z_coins_r': "Never see. Go quick.",
    'z_give': "Take it, then.",
    'z_give_r': "Good. You honest, maybe. Next time no carry pirate thing.",
    'z_tell': "It's pirate cells, for a noble house's factor here. Qian Bo.",
    'z_tell_r': "Qian Bo. ...Palace want to know which lord buy from pirate. Thank you. Shouwei take him.",
    'z_tell_sci': "[Science] Look at the seals. These cells are Vault-made.",
    'z_tell_sci_r': "Vault. ...This go to palace too. You give us face today.",
    'q_hi': "You from boatyard? Quiet. Not here, everyone see.",
    'q_crate': "Here's the crate from the boatyard.",
    'q_crate_r': "Good. Fifteen tongbao. Lord pay little, take much.",
    'q_haggle': "Fifteen? Your lord pays more than that.",
    'q_haggle_yes': "[SUCCEEDED] ...Thirty. Not tell lord.",
    'q_haggle_no': "[FAILED] Fifteen. Or take back to pirate.",
    'q_scare': "Pay what it's worth, or the Shouwei hear your name.",
    'q_scare_r': "No, no Shouwei. Thirty. Take. Go.",
    'q_fight': "Pay what's owed, or bleed.",
    'q_fight_r': "Shouwei! ...No. Then fight.",
    # Linda Moreno, the court's trader
    'l_cells': "A crate of pirate cells, bound for a Huang lord. Want it, and the route?",
    'l_cells_r': "Pirates selling to the Huang nobles. The court will pay to know that. Eighty kala, for the crate and the name.",
    # ----- Sanctuary: Nico Duarte at the Pink Pearl -----
    'd_hi': "Not talking. Whoever sent you, tell them I'm not here.",
    'd_hi_boats': "You're boat-born. I can tell. ...Sit. Io. I lost one of her boats on the reef, and her cargo with it. She takes it out of the hide. I know her water. That buys a man a lot. I want the Kahuna's protection, if they'll have me.",
    'd_back': "Well? Any word?",
    'd_who': "Nobody sent me. What are you running from?",
    'd_who_yes': "[SUCCEEDED] Io. Captain Io. I lost one of her boats on the reef, and her cargo with it. She takes it out of the hide. I know her water: where she anchors, when the boats go out. That buys a man a lot, with the right people. I want the Kahuna's protection.",
    'd_who_no': "[FAILED] Running? I'm resting. Go away.",
    'd_safe': "Still breathing, thanks to you. Keep my name out of the crews' mouths.",
    # the Keeper
    'k_guest': "Who's the new lodger upstairs?",
    'k_guest_r': "A man under my roof. He's paid, he's kept the rule, and that's all anyone gets to know. Ask him yourself.",
    'k_sell': "Send word to Io. She can have Duarte.",
    'k_sell_no': "Not from under my roof. A man who comes in out of the rain is safe here. That's the whole of the Pearl.",
    'k_sell_cut': "The Pearl takes its cut, and he leaves by the back stair. Nobody sees it under your roof.",
    'k_sell_cut_yes': "[SUCCEEDED] ...Off my roof, he's the crews' business. My cut's half. Io's boat will be at the boatyard tonight. Sixty cells, and the Pearl never saw.",
    'k_sell_cut_no': "[FAILED] My roof, my rule. No.",
    'k_sell_dread': "I'd rather not argue with you. Io will pay double for him. Take it, and let's never speak of it.",
    'k_keep': "Keep him on as a hand. Io doesn't need to know.",
    'k_keep_yes': "[SUCCEEDED] A gunner who knows the boats. ...He can work the boatyard. Under my roof, he's safe.",
    'k_keep_soft': "You've a kind way of asking. All right. He stays, and he works.",
    'k_keep_scales': "You got my fish coming again. I owe you that much. He stays, and he works.",
    'k_keep_no': "[FAILED] And have Io's crews at my door? No.",
    'k_blood': "There was blood under my roof. His. The crews know whose hand it was. Don't ask me for anything.",
    # Marcus Bell, the Kahuna's Guard
    'b_gunner': "A Flotilla gunner wants the Kahuna's protection. He knows Io's water.",
    'b_gunner_yes': "[SUCCEEDED] Where she anchors and when the boats go out? The Kahuna would give a lot for that. Send him in. He'll sleep under our roof.",
    'b_gunner_kin': "Your family's word is good here. Send him in. He'll be under the Kahuna's protection.",
    'b_gunner_no': "[FAILED] A pirate who says he's sorry. We've had those. No.",
    # Lieutenant Kowalski, the Captain's Guard
    'kw_gunner': "A Flotilla gunner wants a berth. He knows Io's water.",
    'kw_gunner_yes': "[SUCCEEDED] The Captain could use a man who knows her anchorage. Send him aboard. He'll stand watches like the rest of us.",
    'kw_gunner_no': "[FAILED] The Missouri's crew is born to it, not bought off a pirate barge. No.",
}

# Lin Hao's lines in Mandarin: key: (English, toned pinyin) (shown as pinyin with the English in brackets: huangland.shown)
M = {
    'x_hi': ("You're not from the court. Please, get me out. I want to go home.",
             "Nǐ bú shì cháotíng de rén. Qiú qiú nǐ, dài wǒ chūqù. Wǒ xiǎng huí jiā."),
    'x_go': None,
    'x_go_r': ("Thank you. I'll run home. I won't forget you.", "Xièxie nǐ. Wǒ pǎo huí jiā. Wǒ bú huì wàngjì nǐ."),
    'x_locked': ("The cage is locked. The court has the key.", "Lóngzi suǒ zhe. Yàoshi zài cháotíng nàlǐ."),
    'x_home': ("I'm home. My family thanks you.", "Wǒ huí jiā le. Wǒ jiārén xièxie nǐ."),
}
W['x_go'] = "Come on. I'll get you out of here."
ZH_SAID = [k for k, v in M.items() if v]
# moods (the game's emotion numbers, the face shown and the voice's nudge: 1 anger, 2 disgust, 3 fear, 4 sad, 5 happy,
# 6 surprise; strength 50 unless given)
MOOD = {'w_none_no': (1, 50), 'w_pirates_r': (2, 40), 'w_tithe_r': (5, 40), 'w_rourke_r': (5, 30),
        's_hi': (1, 30), 's_tithe_r': (1, 40), 's_talk_no': (1, 40), 's_threat_yes': (3, 60), 's_threat_no': (1, 60),
        's_fight_r': (1, 80), 's_lie_r': (6, 50), 's_told_r': (5, 50), 's_pirates_no': (2, 50), 's_gone': (1, 60),
        'z_free_no': (1, 40), 'z_his_r': (1, 30), 'z_back_r': (5, 30), 'z_lie_no': (1, 40), 'z_tell_r': (6, 40), 'z_tell_sci_r': (6, 60),
        'r_hi': (3, 70), 'r_why_r': (4, 40), 'r_cut_r': (5, 50), 'r_cut_day': (3, 50), 'r_feign_r': (3, 50), 'r_home': (5, 50),
        'x_hi': (3, 70), 'x_go_r': (5, 60), 'x_locked': (4, 60), 'x_home': (5, 60),
        'm_lost_r': (1, 50), 'm_heard_r': (1, 60), 'm_dead_r': (2, 40),
        'q_hi': (3, 40), 'q_scare_r': (3, 70), 'q_fight_r': (1, 70), 'q_haggle_no': (2, 30),
        'd_hi': (3, 50), 'd_who_no': (1, 30), 'd_who_yes': (3, 40), 'd_hi_boats': (3, 30), 'd_safe': (5, 30),
        'k_sell_no': (1, 40), 'k_sell_cut_no': (1, 50), 'k_keep_no': (3, 30), 'k_blood': (1, 80), 'k_sell_dread': (3, 50),
        'b_gunner_no': (2, 40), 'kw_gunner_no': (2, 40), 'kw_gunner_yes': (5, 30)}


def shown(k):
    import huangland
    english, pinyin = M[k]
    return huangland.shown(english, pinyin)


def words(k):
    return shown(k) if M.get(k) else W[k]


def _zh():
    for k in ZH_SAID:
        ZH[shown(k)] = M[k][1]


try:
    _zh()
except Exception:                       # noqa: BLE001  (g2pzh unavailable at import: filled when the step runs)
    pass

# topic: quest it belongs to; topics asked of the game's people are top-level (offered in any talk once their lines' conditions hold)
TOPICS = {'w_work': 'taxes', 'w_tithe': 'taxes', 'w_none': 'taxes', 'w_girl': 'catcher', 'w_girl_paid': 'catcher', 'w_rourke': 'catcher',
          's_tithe': 'taxes', 's_talk': 'taxes', 's_threat': 'taxes', 's_fight': 'taxes', 's_lie': 'taxes', 's_told': 'taxes', 's_pirates': 'taxes',
          'kh_holdouts': 'taxes',
          'z_who': 'catcher', 'z_free': 'catcher', 'z_free_zh': 'catcher', 'z_bribe': 'catcher', 'z_trade': 'catcher', 'z_his': 'catcher',
          'z_mine': 'catcher', 'z_back': 'catcher', 'r_why': 'catcher', 'r_cut': 'catcher', 'r_feign': 'catcher', 'x_go': 'catcher',
          'm_run': 'cells', 'm_done': 'cells', 'm_lost': 'cells', 'z_stop': 'cells', 'z_zh': 'cells', 'z_lie': 'cells', 'z_coins': 'cells',
          'z_give': 'cells', 'z_tell': 'cells', 'z_tell_sci': 'cells', 'q_crate': 'cells', 'q_haggle': 'cells', 'q_scare': 'cells',
          'q_fight': 'cells', 'l_cells': 'cells',
          'd_who': 'refuge', 'k_guest': 'refuge', 'k_sell': 'refuge', 'k_sell_cut': 'refuge', 'k_keep': 'refuge',
          'b_gunner': 'refuge', 'kw_gunner': 'refuge'}
TOP = ('w_work', 'w_tithe', 'w_none', 'w_girl', 'w_rourke', 's_tithe', 's_told', 'kh_holdouts', 'z_who', 'z_back', 'm_run', 'm_done',
       'm_lost', 'l_cells', 'k_guest', 'k_sell', 'k_keep', 'b_gunner', 'kw_gunner', 'q_crate')
NOT_TOPIC = ('z_stop',)                 # (z_stop is a topic Zhao starts the talk with: StartConversation)


def topic_edid(t):
    return 'FOLabXQ' + ''.join(p.capitalize() for p in t.split('_'))


VARS = {
    'taxes': ('asked', 'met', 'hastithe', 'how', 'lied', 'liefail', 'pirates', 'brokered', 'paid', 'told', 'thanked', 'samdead', 'done'),
    'catcher': ('heard', 'freed', 'girlfree', 'trade', 'judged', 'handed', 'rdead', 'paidback', 'done', 'xhome', 'rgone'),
    'cells': ('asked', 'stopped', 'cleared', 'surrendered', 'seized', 'tipped', 'proof', 'sold', 'delivered', 'qdead', 'paid', 'lost', 'kept', 'done', 'due'),
    'refuge': ('met', 'told', 'placed', 'duartedead', 'went', 'stash', 'done'),
}


def lines_spec():
    """[(who, quest, topic, words, conds, end, skill, choices, goodbye)]. Conditions: ('q', quest, var, op, v), ('perk', t, 1|0),
    ('glob', g, op, v), ('skill', s, op, v), ('items', item, op, v), ('band', side, op, v), ('night',), ('day',)."""
    L = []

    def line(who, quest, topic, w, conds=(), end='', skill=None, choices=(), bye=False):
        L.append((who, quest, topic, w, list(conds), end, skill, list(choices), bye))
    Q = QUESTS
    qv = lambda w, var, op, v: ('q', w, var, op, v)
    S = lambda w: (lambda var, v=1: 'set %s.%s to %s' % (Q[w], var, v))
    st, sc, sl, sr = S('taxes'), S('catcher'), S('cells'), S('refuge')
    give = lambda it, n: 'player.AddItem %s %d' % (it, n)
    take = lambda it, n: 'player.RemoveItem %s %d' % (it, n)
    T = 'taxes'
    # ----- Taxes Due -----
    line('walt', T, 'G', 'w_pirates_r', [qv(T, 'brokered', '==', 1), qv(T, 'told', '==', 0)], st('told', 2), None, ['w_girl', 'w_rourke'])
    line('walt', T, 'G', 'w_back', [qv(T, 'asked', '==', 1)], '', None, ['w_tithe', 'w_none', 'w_girl', 'w_girl_paid', 'w_rourke'])
    line('walt', T, 'G', 'w_hi', [], '', None, ['w_work', 'w_girl', 'w_rourke'])
    line('walt', T, 'w_work', 'w_work_r', [qv(T, 'asked', '==', 0)], st('asked'), None, [])
    line('walt', T, 'w_tithe', 'w_tithe_r', [qv(T, 'asked', '==', 1), qv(T, 'paid', '==', 0), ('items', 'tithe', '>=', 1)],
         take('tithe', 1) + '\n' + st('paid') + '\n' + '\n'.join(give(i, n) for i, n in TAX_REWARD))
    open_tax = [qv(T, 'met', '==', 1), qv(T, 'paid', '==', 0), qv(T, 'lied', '==', 0), qv(T, 'liefail', '==', 0), qv(T, 'pirates', '==', 0)]
    line('walt', T, 'w_none', 'w_none_kin', open_tax + [('perk', 'kin', 1)], st('lied'))
    line('walt', T, 'w_none', 'w_none_yes', open_tax + [('glob', TALK_G, '>=', TAX_LIE)], st('lied'), 'Speech')
    line('walt', T, 'w_none', 'w_none_no', open_tax, st('liefail'), 'Speech')
    # Sam Ahuna
    line('sam', T, 'G', 's_gone', [qv(T, 'hastithe', '==', 1), qv(T, 'how', '<=', 2)], '', None, [], True)
    line('sam', T, 'G', 's_back', [qv(T, 'met', '==', 1)], '', None, ['s_tithe', 's_told', 's_pirates'])
    line('sam', T, 'G', 's_hi', [], st('met'), None, ['s_tithe'])
    sam_open = [qv(T, 'hastithe', '==', 0), qv(T, 'lied', '==', 0), qv(T, 'pirates', '==', 0)]
    line('sam', T, 's_tithe', 's_tithe_r', [qv(T, 'asked', '==', 1)] + sam_open, '', None, ['s_talk', 's_threat', 's_fight', 's_lie', 's_pirates'])
    hand = '\n'.join(['%s.RemoveItem %s 1' % (REF['chest'], ITEMS['tithe'][0]), give('tithe', 1), st('hastithe')])
    line('sam', T, 's_talk', 's_talk_yes', sam_open + [('glob', TALK_G, '>=', TAX_TALK)], hand + '\n' + st('how', 1), 'Speech')
    line('sam', T, 's_talk', 's_talk_no', [], '', 'Speech', ['s_threat', 's_fight', 's_lie', 's_pirates'])
    line('sam', T, 's_threat', 's_threat_yes', sam_open + [('perk', 'dread', 1)], hand + '\n' + st('how', 2), 'Speech')
    line('sam', T, 's_threat', 's_threat_yes', sam_open + [('glob', THREAT_G, '>=', TAX_THREAT)], hand + '\n' + st('how', 2), 'Speech')
    line('sam', T, 's_threat', 's_threat_no', [], '', 'Speech', ['s_fight', 's_lie', 's_pirates'])
    line('sam', T, 's_fight', 's_fight_r', sam_open, 'StartCombat player', None, [], True)
    line('sam', T, 's_lie', 's_lie_r', sam_open, '', None, [])
    line('sam', T, 's_told', 's_told_r', [qv(T, 'lied', '==', 1), qv(T, 'thanked', '==', 0)],
         st('thanked') + '\n' + '\n'.join(give(i, n) for i, n in HOLDOUT_THANKS))
    line('sam', T, 's_pirates', 's_pirates_yes', sam_open + [qv(T, 'asked', '==', 1), ('glob', TALK_G, '>=', TAX_PIRATE)], st('pirates'), 'Speech')
    line('sam', T, 's_pirates', 's_pirates_no', sam_open + [qv(T, 'asked', '==', 1)], '', 'Speech', ['s_talk', 's_threat', 's_lie'])
    line('kahala', T, 'kh_holdouts', 'kh_holdouts_r', [qv(T, 'pirates', '==', 1), qv(T, 'brokered', '==', 0)],
         st('brokered') + '\n' + give(CELL, PIRATE_CUT))
    # ----- A Catcher Caught -----
    C = 'catcher'
    loose = [qv(C, 'freed', '==', 0), qv(C, 'judged', '==', 0), qv(C, 'handed', '==', 0), qv(C, 'rdead', '==', 0)]
    zmenu = ['z_free', 'z_free_zh', 'z_bribe', 'z_trade', 'z_his', 'z_mine']
    line('zhao', C, 'z_who', 'z_who_r', loose, sc('heard'), None, zmenu)
    line('zhao', C, 'z_free', 'z_free_yes', loose + [qv(C, 'heard', '==', 1), ('perk', 'tongues', 0), ('glob', TALK_G, '>=', CC_TALK)], sc('freed', 1), 'Speech')
    line('zhao', C, 'z_free', 'z_free_no', loose + [qv(C, 'heard', '==', 1), ('perk', 'tongues', 0)], '', 'Speech', ['z_bribe', 'z_trade', 'z_his'])
    line('zhao', C, 'z_free_zh', 'z_free_zh_yes', loose + [qv(C, 'heard', '==', 1), ('perk', 'tongues', 1), ('glob', TALK_G, '>=', CC_TALK_ZH)], sc('freed', 1), 'Speech')
    line('zhao', C, 'z_free_zh', 'z_free_no', loose + [qv(C, 'heard', '==', 1), ('perk', 'tongues', 1)], '', 'Speech', ['z_bribe', 'z_trade', 'z_his'])
    line('zhao', C, 'z_bribe', 'z_bribe_r', loose + [qv(C, 'heard', '==', 1), ('items', TONGBAO, '>=', CC_BRIBE)], take(TONGBAO, CC_BRIBE) + '\n' + sc('freed', 2))
    line('zhao', C, 'z_trade', 'z_trade_r', loose + [qv(C, 'heard', '==', 1)], sc('trade'))
    line('zhao', C, 'z_his', 'z_his_r', loose + [qv(C, 'heard', '==', 1)], sc('judged', 1))
    line('zhao', C, 'z_mine', 'z_mine_r', loose + [qv(C, 'heard', '==', 1), ('perk', 'dread', 1)], sc('judged', 2) + '\n%s.KillActor player' % REF['rourke'])
    line('zhao', C, 'z_mine', 'z_mine_r', loose + [qv(C, 'heard', '==', 1), ('band', 'huang', '>=', 3)], sc('judged', 2) + '\n%s.KillActor player' % REF['rourke'])
    line('zhao', C, 'z_back', 'z_back_r', loose + [qv(C, 'xhome', '==', 1)], sc('handed'))
    line('rourke', C, 'G', 'r_hi', loose, '', None, ['r_why', 'r_cut', 'r_feign'])
    line('rourke', C, 'r_why', 'r_why_r', loose, sc('heard'), None, ['r_cut', 'r_feign'])
    line('rourke', C, 'r_cut', 'r_cut_r', loose + [('night',), ('skill', 'Lockpick', '>=', CC_PICK)], sc('freed', 3), 'Lockpick', [], True)
    line('rourke', C, 'r_cut', 'r_cut_day', loose, '', 'Lockpick')
    line('rourke', C, 'r_feign', 'r_feign_r', loose + [('skill', 'Medicine', '>=', CC_MED)], sc('freed', 4), 'Medicine', [], True)
    line('rourke_home', C, 'G', 'r_home', [])
    # the boy in the cages, and at home (Mandarin)
    caged = [qv(C, 'girlfree', '==', 0)]
    line('xiaoyu', C, 'G', 'x_hi', caged, '', None, ['x_go'])
    line('xiaoyu', C, 'x_go', 'x_go_r', caged + [('skill', 'Lockpick', '>=', CC_CAGE)], sc('girlfree', 1), 'Lockpick', [], True)
    line('xiaoyu', C, 'x_go', 'x_locked', caged, '', 'Lockpick')
    line('xiaoyu_home', C, 'G', 'x_home', [])
    # Walt and the boy, and Rourke home
    line('walt', C, 'w_girl', 'w_girl_yes', caged + [qv(C, 'heard', '==', 1), ('perk', 'kin', 1)], sc('girlfree', 3))
    line('walt', C, 'w_girl', 'w_girl_yes', caged + [qv(C, 'heard', '==', 1), ('band', 'court', '>=', 3)], sc('girlfree', 3))
    line('walt', C, 'w_girl', 'w_girl_pay', caged + [qv(C, 'heard', '==', 1)], '', None, ['w_girl_paid'])
    line('walt', C, 'w_girl_paid', 'w_girl_paid_r', caged + [qv(C, 'heard', '==', 1), ('items', KALA, '>=', CC_RANSOM)], take(KALA, CC_RANSOM) + '\n' + sc('girlfree', 2))
    line('walt', C, 'w_rourke', 'w_rourke_r', [qv(C, 'rgone', '==', 1), qv(C, 'paidback', '==', 0)], sc('paidback') + '\n' + give(KALA, ROURKE_PAY))
    # ----- Cells for Silk -----
    L3 = 'cells'
    line('marina', L3, 'm_run', 'm_run_r', [qv(L3, 'asked', '==', 0)], sl('asked') + '\n' + give('crate', 1))
    line('marina', L3, 'm_done', 'm_done_r', [qv(L3, 'delivered', '>=', 1), qv(L3, 'delivered', '<=', 2), qv(L3, 'paid', '==', 0)], sl('paid') + '\n' + give(CELL, CS_RUN_PAY))
    line('marina', L3, 'm_done', 'm_dead_r', [qv(L3, 'qdead', '==', 1), qv(L3, 'paid', '==', 0)], sl('paid', 2))
    line('marina', L3, 'm_lost', 'm_heard_r', [qv(L3, 'asked', '==', 1), qv(L3, 'lost', '==', 0), qv(L3, 'tipped', '==', 1)], sl('lost'))
    line('marina', L3, 'm_lost', 'm_heard_r', [qv(L3, 'asked', '==', 1), qv(L3, 'lost', '==', 0), qv(L3, 'sold', '==', 1)], sl('lost'))
    line('marina', L3, 'm_lost', 'm_lost_r', [qv(L3, 'asked', '==', 1), qv(L3, 'lost', '==', 0), qv(L3, 'delivered', '==', 0), ('items', 'crate', '==', 0)], sl('lost'))
    stop = [qv(L3, 'stopped', '==', 1), qv(L3, 'cleared', '==', 0), ('items', 'crate', '>=', 1)]
    line('zhao', L3, 'z_stop', 'z_stop', stop, '', None, ['z_zh', 'z_lie', 'z_coins', 'z_give', 'z_tell', 'z_tell_sci'])
    line('zhao', L3, 'z_zh', 'z_zh_r', stop + [('perk', 'tongues', 1)], sl('cleared'), 'Speech')
    line('zhao', L3, 'z_lie', 'z_lie_yes', stop + [('glob', TALK_G, '>=', CS_LIE)], sl('cleared'), 'Speech')
    line('zhao', L3, 'z_lie', 'z_lie_no', stop, take('crate', 1) + '\n' + sl('seized') + '\n' + sl('cleared'), 'Speech')
    line('zhao', L3, 'z_coins', 'z_coins_r', stop + [('items', TONGBAO, '>=', CS_BRIBE)], take(TONGBAO, CS_BRIBE) + '\n' + sl('cleared'))
    line('zhao', L3, 'z_give', 'z_give_r', stop, take('crate', 1) + '\n' + sl('surrendered') + '\n' + sl('cleared'))
    tell = [qv(L3, 'asked', '==', 1), qv(L3, 'tipped', '==', 0), qv(L3, 'delivered', '==', 0), qv(L3, 'sold', '==', 0), ('items', 'crate', '>=', 1)]
    line('zhao', L3, 'z_tell', 'z_tell_r', tell, take('crate', 1) + '\n' + sl('tipped') + '\n' + sl('cleared'))
    line('zhao', L3, 'z_tell_sci', 'z_tell_sci_r', tell + [('skill', 'Science', '>=', CS_SCI)], take('crate', 1) + '\n' + sl('tipped') + '\n' + sl('proof') + '\n' + sl('cleared'), 'Science')
    line('qian', L3, 'G', 'q_hi', [qv(L3, 'tipped', '==', 0)], '', None, ['q_crate'])
    deal = [qv(L3, 'delivered', '==', 0), ('items', 'crate', '>=', 1)]
    line('qian', L3, 'q_crate', 'q_crate_r', deal, '', None, ['q_haggle', 'q_scare', 'q_fight'])
    sell = lambda n, how: take('crate', 1) + '\n' + give(TONGBAO, n) + '\n' + sl('delivered', how)
    line('qian', L3, 'q_haggle', 'q_haggle_yes', deal + [('skill', 'Barter', '>=', CS_HAGGLE)], sell(CS_HAGGLE_PAY, 2), 'Barter')
    line('qian', L3, 'q_haggle', 'q_haggle_no', deal, sell(CS_PAY, 1), 'Barter')
    line('qian', L3, 'q_scare', 'q_scare_r', deal + [('perk', 'dread', 1)], sell(CS_HAGGLE_PAY, 2), 'Speech')
    line('qian', L3, 'q_scare', 'q_scare_r', deal + [('glob', THREAT_G, '>=', 60)], sell(CS_HAGGLE_PAY, 2), 'Speech')
    line('qian', L3, 'q_scare', 'q_haggle_no', deal, sell(CS_PAY, 1), 'Speech')
    line('qian', L3, 'q_fight', 'q_fight_r', deal, 'StartCombat player', None, [], True)
    line('linda', L3, 'l_cells', 'l_cells_r', tell, take('crate', 1) + '\n' + give(KALA, CS_SOLD) + '\n' + sl('sold'))
    # ----- Sanctuary -----
    R = 'refuge'
    here = [qv(R, 'placed', '==', 0), qv(R, 'duartedead', '==', 0)]
    line('duarte', R, 'G', 'd_safe', [qv(R, 'placed', '>=', 1), qv(R, 'placed', '<=', 4)], '', None, [])
    line('duarte', R, 'G', 'd_back', here + [qv(R, 'told', '==', 1)], '', None, [])
    line('duarte', R, 'G', 'd_hi_boats', here + [('perk', 'boats', 1)], sr('met') + '\n' + sr('told'), None, [])
    line('duarte', R, 'G', 'd_hi', here, sr('met'), None, ['d_who'])
    line('duarte', R, 'd_who', 'd_who_yes', here + [('glob', TALK_G, '>=', SA_TALK)], sr('told'), 'Speech')
    line('duarte', R, 'd_who', 'd_who_no', here, '', 'Speech')
    line('keeper', R, 'k_guest', 'k_guest_r', here + [qv(R, 'told', '==', 0)], '', None, [])
    told = here + [qv(R, 'told', '==', 1)]
    line('keeper', R, 'k_sell', 'k_sell_dread', told + [('perk', 'dread', 1)], sr('placed', 3) + '\n' + give(CELL, 2 * SA_PRICE))
    line('keeper', R, 'k_sell', 'k_sell_no', told, '', None, ['k_sell_cut'])
    line('keeper', R, 'k_sell_cut', 'k_sell_cut_yes', told + [('skill', 'Barter', '>=', SA_SELL)], sr('placed', 3) + '\n' + give(CELL, SA_PRICE), 'Barter')
    line('keeper', R, 'k_sell_cut', 'k_sell_cut_no', told, '', 'Barter')
    stash = '\n'.join(give(i, n) for i, n in STASH)
    line('keeper', R, 'k_keep', 'k_keep_soft', told + [('perk', 'soft', 1)], sr('placed', 4) + '\n' + stash)
    line('keeper', R, 'k_keep', 'k_keep_scales', told + [('q', 'scales', 'paid', '==', 1)], sr('placed', 4) + '\n' + stash)
    line('keeper', R, 'k_keep', 'k_keep_yes', told + [('glob', TALK_G, '>=', SA_KEEP)], sr('placed', 4) + '\n' + stash, 'Speech')
    line('keeper', R, 'k_keep', 'k_keep_no', told, '', 'Speech')
    line('keeper', R, 'G', 'k_blood', [qv(R, 'duartedead', '==', 1), qv(R, 'placed', '==', 5)], '', None, [], True)
    line('bell', R, 'b_gunner', 'b_gunner_kin', told + [('perk', 'kin', 1)], sr('placed', 1))
    line('bell', R, 'b_gunner', 'b_gunner_kin', told + [('band', 'court', '>=', 3)], sr('placed', 1))
    line('bell', R, 'b_gunner', 'b_gunner_yes', told + [('glob', TALK_G, '>=', SA_COURT)], sr('placed', 1), 'Speech')
    line('bell', R, 'b_gunner', 'b_gunner_no', told, '', 'Speech')
    line('kowalski', R, 'kw_gunner', 'kw_gunner_yes', told + [('band', 'guard', '>=', 2)], sr('placed', 2))
    line('kowalski', R, 'kw_gunner', 'kw_gunner_yes', told + [('glob', TALK_G, '>=', SA_GUARD)], sr('placed', 2), 'Speech')
    line('kowalski', R, 'kw_gunner', 'kw_gunner_no', told, '', 'Speech')
    return L


def quest_of_line(quest, topic):
    return quest


# ---------- the quests' scripts ----------

def _ifonce(cond, var, body):
    """if cond and not yet var: set var, body (one indented block)."""
    return ['\tif %s' % cond, '\t\tif %s == 0' % var, '\t\t\tset %s to 1' % var] + ['\t\t\t' + b for b in body] + ['\t\tendif', '\tendif']


def taxes_script():
    q, r = QUESTS['taxes'], REF
    L = ['scn FOLabXQTaxesDueScript'] + ['short %s' % v for v in VARS['taxes']] + ['short s10', 'short s20', 'short s30', 'short sdead', '', 'Begin GameMode']
    L += _ifonce('asked == 1', 's10', ['SetStage %s 10' % q])
    L += _ifonce('met == 1 && asked == 1', 's20', ['SetStage %s 20' % q])
    # the tithe in hand, any way: talked, frightened, off his body (the chest's key on him), or picked out of the chest
    L += ['\tif samdead == 0', '\t\tif %s.GetDead == 1' % r['sam'], '\t\t\tset samdead to 1', '\t\t\tif hastithe == 0', '\t\t\t\tset how to 3', '\t\t\tendif', '\t\tendif', '\tendif']
    L += ['\tif hastithe == 0', '\t\tif player.GetItemCount %s >= 1' % ITEMS['tithe'][0], '\t\t\tset hastithe to 1', '\t\t\tif how == 0', '\t\t\t\tset how to 4', '\t\t\tendif',
          '\t\t\tif s30 == 0', '\t\t\t\tset s30 to 1', '\t\t\t\tSetStage %s 30' % q, '\t\t\tendif', '\t\tendif', '\tendif']
    L += ['\tif paid == 1', '\t\tif done == 0', '\t\t\tset done to 1', '\t\t\tif how == 1', '\t\t\t\tSetStage %s 100' % q, '\t\t\telseif how == 2', '\t\t\t\tSetStage %s 102' % q,
          '\t\t\telseif how == 3', '\t\t\t\tSetStage %s 104' % q, '\t\t\telse', '\t\t\t\tSetStage %s 106' % q, '\t\t\tendif', '\t\tendif', '\tendif']
    L += _ifonce('liefail == 1', 'sdead', ['SetStage %s 25' % q])
    L += ['\tif thanked == 1', '\t\tif done == 0', '\t\t\tset done to 1', '\t\t\tSetStage %s 110' % q, '\t\tendif', '\tendif']
    L += ['\tif brokered == 1', '\t\tif done == 0', '\t\t\tset done to 1', '\t\t\tset %s to 1' % GLOBALS['holdouts'], '\t\t\tSetStage %s 120' % q, '\t\tendif', '\tendif']
    return '\n'.join(L + ['End', ''])


def catcher_script():
    q, r = QUESTS['catcher'], REF
    L = ['scn FOLabXQCatcherCaughtScript'] + ['short %s' % v for v in VARS['catcher']] + ['short s10', 'short s20', 'short sx', '', 'Begin GameMode']
    L += _ifonce('heard == 1', 's10', ['SetStage %s 10' % q])
    L += _ifonce('trade == 1', 's20', ['SetStage %s 20' % q])
    # the boy out of the cages, any way: he runs home
    L += _ifonce('girlfree > 0', 'xhome', ['%s.Disable' % r['xiaoyu'], '%s.Enable' % r['xiaoyu_home'], 'SetStage %s 30' % q])
    L += ['\tif rdead == 0', '\t\tif %s.GetDead == 1' % r['rourke'], '\t\t\tset rdead to 1', '\t\tendif', '\tendif']
    # Rourke goes: freed (1 talk, 2 bribe, 3 cut loose, 4 feigned), handed over (traded), judged (1 by the Huang, 2 by you)
    go = ['%s.Disable' % r['rourke'], '%s.Enable' % r['rourke_home']]
    L += ['\tif done == 0', '\t\tif freed > 0', '\t\t\tset done to 1', '\t\t\tset rgone to 1'] + ['\t\t\t' + g for g in go] + [
        '\t\t\tif freed == 1', '\t\t\t\tSetStage %s 100' % q, '\t\t\telseif freed == 2', '\t\t\t\tSetStage %s 102' % q,
        '\t\t\telseif freed == 3', '\t\t\t\tSetStage %s 104' % q, '\t\t\telse', '\t\t\t\tSetStage %s 106' % q, '\t\t\tendif',
        '\t\telseif handed == 1', '\t\t\tset done to 1', '\t\t\tset rgone to 1'] + ['\t\t\t' + g for g in go] + ['\t\t\tSetStage %s 110' % q,
        '\t\telseif judged == 1', '\t\t\tset done to 1', '\t\t\t%s.Disable' % r['rourke'], '\t\t\tSetStage %s 120' % q,
        '\t\telseif judged == 2', '\t\t\tset done to 1', '\t\t\tSetStage %s 122' % q,
        '\t\telseif rdead == 1', '\t\t\tset done to 1', '\t\t\tSetStage %s 122' % q, '\t\tendif', '\tendif']
    return '\n'.join(L + ['End', ''])


def cells_script():
    q, r = QUESTS['cells'], REF
    crate = ITEMS['crate'][0]
    L = ['scn FOLabXQCellsForSilkScript'] + ['short %s' % v for v in VARS['cells'] if v != 'due'] + ['float due', 'short s10', 'short s20', 'short hour', '', 'Begin GameMode']
    L += _ifonce('asked == 1', 's10', ['SetStage %s 10' % q, 'set due to GameDaysPassed + %d' % CS_KEPT_DAYS])
    # Zhao stops anyone carrying the crate near the gate: by day, and by night unless sneaking (the player's own act)
    L += ['\tif cleared == 0', '\t\tif stopped == 0', '\t\t\tif player.GetItemCount %s >= 1' % crate, '\t\t\t\tif player.GetDistance %s < %d' % (r['zhao'], STOP_AT),
          '\t\t\t\t\tset hour to GameHour', '\t\t\t\t\tif hour >= %d || hour < %d' % NIGHT, '\t\t\t\t\t\tif player.IsSneaking == 0', '\t\t\t\t\t\t\tset stopped to 1', '\t\t\t\t\t\tendif',
          '\t\t\t\t\telse', '\t\t\t\t\t\tset stopped to 1', '\t\t\t\t\tendif',
          '\t\t\t\t\tif stopped == 1', '\t\t\t\t\t\t%s.StartConversation player FOLabXQZStop' % r['zhao'], '\t\t\t\t\tendif',
          '\t\t\t\tendif', '\t\t\tendif', '\t\tendif', '\tendif']
    L += _ifonce('cleared == 1 && seized == 0 && surrendered == 0 && tipped == 0', 's20', ['SetStage %s 20' % q])
    L += ['\tif qdead == 0', '\t\tif %s.GetDead == 1' % r['qian'], '\t\t\tset qdead to 1', '\t\tendif', '\tendif']
    L += ['\tif done == 0',
          '\t\tif paid == 1', '\t\t\tset done to 1', '\t\t\tset %s to 1' % GLOBALS['nobles'], '\t\t\tSetStage %s 100' % q,
          '\t\telseif tipped == 1', '\t\t\tset done to 1', '\t\t\t%s.Disable' % r['qian'], '\t\t\tif proof == 1', '\t\t\t\tSetStage %s 112' % q, '\t\t\telse', '\t\t\t\tSetStage %s 110' % q, '\t\t\tendif',
          '\t\telseif sold == 1', '\t\t\tset done to 1', '\t\t\tSetStage %s 120' % q,
          '\t\telseif surrendered == 1', '\t\t\tset done to 1', '\t\t\tSetStage %s 130' % q,
          '\t\telseif seized == 1', '\t\t\tset done to 1', '\t\t\tSetStage %s 132' % q,
          '\t\telseif qdead == 1', '\t\t\tset done to 1', '\t\t\tSetStage %s 140' % q,
          '\t\telseif asked == 1 && delivered == 0', '\t\t\tif GameDaysPassed >= due', '\t\t\t\tif player.GetItemCount %s >= 1' % crate,
          '\t\t\t\t\tset done to 1', '\t\t\t\t\tset kept to 1', '\t\t\t\t\tSetStage %s 150' % q, '\t\t\t\tendif', '\t\t\tendif',
          '\t\tendif', '\tendif']
    return '\n'.join(L + ['End', ''])


def refuge_script():
    q, r = QUESTS['refuge'], REF
    L = ['scn FOLabXQSanctuaryScript'] + ['short %s' % v for v in VARS['refuge']] + ['short s10', 'short moved', '', 'Begin GameMode']
    L += _ifonce('told == 1', 's10', ['SetStage %s 10' % q])
    L += ['\tif duartedead == 0', '\t\tif placed == 0', '\t\t\tif %s.GetDead == 1' % r['duarte'], '\t\t\t\tset duartedead to 1', '\t\t\t\tset placed to 5', '\t\t\tendif', '\t\tendif', '\tendif']
    # where he goes: 1 the court (the Royal Hawaiian), 2 the Guard (the Missouri), 3 Io (gone), 4 the Pearl's boatyard (stays), 5 dead
    L += ['\tif placed > 0', '\t\tif moved == 0', '\t\t\tset moved to 1', '\t\t\tset %s to placed' % GLOBALS['duarte'],
          '\t\t\tif placed == 1', '\t\t\t\t%s.Disable' % r['duarte'], '\t\t\t\t%s.Enable' % r['duarte_court'], '\t\t\t\tSetStage %s 100' % q,
          '\t\t\telseif placed == 2', '\t\t\t\t%s.Disable' % r['duarte'], '\t\t\t\t%s.Enable' % r['duarte_guard'], '\t\t\t\tSetStage %s 110' % q,
          '\t\t\telseif placed == 3', '\t\t\t\t%s.Disable' % r['duarte'], '\t\t\t\tSetStage %s 120' % q,
          '\t\t\telseif placed == 4', '\t\t\t\tSetStage %s 130' % q,
          '\t\t\telse', '\t\t\t\tSetStage %s 140' % q, '\t\t\tendif', '\t\tendif', '\tendif']
    return '\n'.join(L + ['End', ''])


SCRIPTS = {'taxes': taxes_script, 'catcher': catcher_script, 'cells': cells_script, 'refuge': refuge_script}

# stage: (journal, ending in STANDING or None, completes)
STAGES = {
    'taxes': [(10, "Walt Dempsey, the Kahuna's collector at the Royal Hawaiian's tribute yard, wants the Holdouts' tithe brought down from "
                   "Wai'alae Iki. I'm to ask for Sam Ahuna.", None, False),
              (20, "Sam Ahuna speaks for the Holdouts. They stopped paying because the court sends nothing back but collectors and catchers.", None, False),
              (25, "Walt didn't believe the Holdouts had nothing. He wants the tithe, or me gone.", 'tax_lie_failed', False),
              (30, "I have the Holdouts' tithe.", None, False),
              (100, "I talked Sam Ahuna round, and brought the Holdouts' tithe to the court.", 'tax_talk', True),
              (102, "I frightened the Holdouts into paying, and brought their tithe to the court.", 'tax_threat', True),
              (104, "Sam Ahuna is dead. I took the Holdouts' tithe to the court.", 'tax_force', True),
              (106, "I took the Holdouts' tithe out of their chest, and brought it to the court.", 'tax_stolen', True),
              (110, "I told the collector the Holdouts had nothing this year. They kept their tithe, and Sam thanked me.", 'tax_lied', True),
              (120, "The Holdouts pay the pirates now, to keep the Kahuna's collectors off their hill. I brokered it.", 'tax_pirates', True)],
    'catcher': [(10, "The Huang at Makapu'u Gate hold Dale Rourke, a court catcher who took Lin Hao from their fields. He's in the court's "
                     "cages at the Natatorium. Zhao Lei says they will decide what happens to him.", None, False),
                (20, "Zhao Lei will hand Rourke over if Lin Hao comes home.", None, False),
                (30, "Lin Hao is out of the cages and on his way home to Waimanalo.", None, False),
                (100, "I talked Zhao Lei into letting Rourke go.", 'cc_talk', True),
                (102, "I paid Zhao Lei to look away while Rourke slipped his ropes.", 'cc_bribe', True),
                (104, "I cut Rourke loose after dark. The Huang will guess who did it.", 'cc_cut', True),
                (106, "I gave Rourke something to make him look dead, and the Huang let his 'body' go.", 'cc_feign', True),
                (110, "Lin Hao is home, and Zhao Lei handed Rourke over to me.", 'cc_trade', True),
                (120, "I left Rourke to the Huang's judgement.", 'cc_judged', True),
                (122, "Dale Rourke is dead, by my hand.", 'cc_yours', True)],
    'cells': [(10, "The boatyard hand at Koko Marina gave me a sealed crate of charged cells for Qian Bo, a noble house's factor just "
                   "inside Makapu'u Gate. The gate guard mustn't see it.", None, False),
              (20, "I got the crate through Makapu'u Gate.", None, False),
              (100, "Qian Bo has the cells, and the boatyard hand paid me. The Huang's lords buy from the pirates.", 'cs_run', True),
              (110, "I told Zhao Lei that Qian Bo buys pirate cells. The Shouwei took him.", 'cs_tipped', True),
              (112, "I told Zhao Lei that Qian Bo buys pirate cells, and showed him the seals: the cells are Vault-made. The Shouwei took Qian Bo.", 'cs_tipped+cs_proof', True),
              (120, "I sold the crate, and the route, to Linda Moreno for the court.", 'cs_sold', True),
              (130, "I gave the crate up at the gate.", 'cs_surrendered', True),
              (132, "Zhao Lei saw through me and took the crate.", 'cs_seized', True),
              (140, "Qian Bo is dead. The run died with him.", 'cs_factor_dead', True),
              (150, "I kept the boatyard's crate. The crews will call me a thief.", 'cs_kept', True)],
    'refuge': [(10, "Nico Duarte, a Flotilla gunner, lost one of Captain Io's boats on the reef and her cargo with it. He hides at the Pink "
                    "Pearl and wants the Kahuna's protection. He knows the Flotilla's water.", None, False),
               (100, "Marcus Bell of the Kahuna's Guard took Duarte in, under the court's protection.", 'sa_court', True),
               (110, "Lieutenant Kowalski took Duarte aboard the Missouri.", 'sa_guard', True),
               (120, "I sold Duarte to Io through the Keeper. Io's boat took him off the boatyard.", 'sa_io', True),
               (130, "The Keeper kept Duarte on at the boatyard, under her roof. He gave me his stash.", 'sa_kept', True),
               (140, "Duarte is dead, and there was blood under the Keeper's roof.", 'sa_blood', True)],
}
OBJECTIVES = {
    'taxes': [(10, "Bring the Holdouts' tithe to Walt Dempsey", 'sam'), (20, "Take the tithe to the tribute yard", 'walt')],
    'catcher': [(10, "Decide what happens to Dale Rourke", 'zhao'), (20, "Get Lin Hao out of the court's cages", 'xiaoyu')],
    'cells': [(10, "Take the crate to Qian Bo, inside Makapu'u Gate", 'qian'), (20, "Go back to the boatyard hand", 'marina')],
    'refuge': [(10, "Find Nico Duarte somewhere safe, or sell him", 'duarte')],
}


def _standing_lines(ending, have):
    out = []
    for e in (ending or '').split('+'):
        for side, kind, step, score in STANDING.get(e, ()):
            if kind is not None and have.get('rep_' + side):
                out.append('AddReputation %s %d %d' % (REPS[side], kind, step))
            if score and have.get('names'):
                import repstanding
                out.append(repstanding.bump(side, score))
    return '\n'.join(out)


def _stage(n, log, src=''):
    return {'index': n, 'entries': [{'flags': {}, 'conditions': [], 'next': '', 'log': log, 'script': {'source': src, 'parts': None}}]}


def quests_plain(keys, skeys, targets, have):
    out = {}
    for w in QUESTS:
        q = QUESTS[w]
        objs = OBJECTIVES[w]
        stages = []
        for n, log, ending, completes in STAGES[w]:
            src = ''
            if n == 10:
                src += 'SetObjectiveDisplayed %s 10 1\n' % q
            if n == 20 and w in ('catcher', 'taxes'):
                src += 'SetObjectiveDisplayed %s 20 1\n' % q if w == 'catcher' else ''
            if n == 30 and w == 'taxes':
                src += 'SetObjectiveCompleted %s 10 1\nSetObjectiveDisplayed %s 20 1\n' % (q, q)
            if n == 30 and w == 'catcher':
                src += 'SetObjectiveCompleted %s 20 1\n' % q
            if n == 20 and w == 'cells':
                src += ''
            if ending:
                s = _standing_lines(ending, have)
                src += (s + '\n') if s else ''
            if completes:
                src += ''.join('SetObjectiveCompleted %s %d 1\n' % (q, o[0]) for o in objs) + 'CompleteQuest %s\n' % q
            stages.append(_stage(n, log, src))
        if w == 'cells':        # (back to the boatyard once delivered: shown when Qian pays)
            pass
        tgt = lambda who: [{'target': targets[who], 'flags': 0, 'conditions': []}] if targets.get(who) else []
        out[w] = {'edid': q, 'name': NAMES[w], 'script': skeys[w], 'flags': {'start_enabled': True}, 'priority': 60, 'delay': 1.0,
                  'stages': stages, 'objectives': [{'index': n, 'text': t, 'targets': tgt(who)} for n, t, who in objs], 'conditions': []}
    return out


# ---------- where ----------

def _mod_key(pr, edid, tag=None):
    return next((k for k, r in pr.records.items() if (tag is None or r.get('type') == tag) and recordio.field(r, 'EDID') == edid), None)


def _ref_of(pr, edid):
    for ck, c in pr.cells.items():
        for rk, r in (c.get('refs') or {}).items():
            if r.get('edid') == edid and not r.get('removed'):
                return ck, rk, r
    return None, None, None


def _ref_by_base(pr, base_key):
    for ck, c in pr.cells.items():
        for rk, r in (c.get('refs') or {}).items():
            if r.get('base') == base_key and not r.get('removed') and r.get('p'):
                return ck, rk, r
    return None, None, None


def _inside_spot(gd, pr, cell, near, apart_actors=220.0, apart_doors=250.0, reach=(60.0, 700.0)):
    """Free floor of a place of the mod's own near a point: its navmesh, away from people and doors."""
    import robots
    tris = robots._tris(gd, pr, cell)
    doors, actors, _seats = robots._things(gd, pr, cell)
    ok = [p for p in tris if reach[0] < math.hypot(p[0] - near[0], p[1] - near[1]) < reach[1]
          and min((robots._d(p, a) for a in actors), default=1e9) > apart_actors and min((robots._d(p, d) for d in doors), default=1e9) > apart_doors]
    if not ok:
        return None
    p = min(ok, key=lambda p: math.hypot(p[0] - near[0], p[1] - near[1]))
    return (round(p[0], 1), round(p[1], 1), round(p[2] + 4, 1))


def plan(gd, pr):
    import activity
    rows, skipped, S = [], [], {}
    for q in QUESTS.values():
        if _mod_key(pr, q, 'QUST'):
            skipped.append('the mod has %s already' % q)
    for e in [TALK_G, THREAT_G, NAME_Q, TONGBAO, KOA, SCALES] + list(TRAITS.values()) + list(REPS.values()) + list(THEIRS.values()):
        if not _mod_key(pr, e):
            skipped.append('no %s in the mod' % e)
    if skipped:
        return {'rows': rows, 'skipped': skipped, 'spots': S}
    ctx = activity.Ctx(gd, pr)
    S['world'] = gd.key(ctx.world)
    # where the game's people of these quests stand
    at = {}
    for k, e in THEIRS.items():
        ck, rk, r = _ref_by_base(pr, _mod_key(pr, e, 'NPC_'))
        if not r:
            skipped.append('%s is not placed' % e)
            continue
        at[k] = (ck, rk, r)
    zc, zk, zr = _ref_of(pr, REF['zhao'])
    if not zr:
        skipped.append('no %s' % REF['zhao'])
    S['theirs'] = {k: [v[0], v[1], [round(x) for x in v[2]['p'][:3]]] for k, v in at.items()}
    mk = {}
    for ck, c in pr.cells.items():
        for rk, r in (c.get('refs') or {}).items():
            m = r.get('marker')
            name = m.get('name') if isinstance(m, dict) else m
            if name and not r.get('removed') and r.get('p'):
                mk.setdefault(str(name), r['p'])
    roads = [p for e, v in ctx.refs.items() if e.startswith(('FOLabRoad', 'NVRoad', 'Road')) for _c, p in v]

    def off_road(x, y, want, radii):
        """want spots round (x, y), those farthest from any road piece first (ROAD_CLEAR at least where there are enough)."""
        got = ctx.around(x, y, want + 10, radii=radii)
        far = lambda q: min((math.hypot(q[0] - r[0], q[1] - r[1]) for r in roads if abs(r[0] - q[0]) < 3000 and abs(r[1] - q[1]) < 3000), default=1e9)
        clear = [q for q in got if far(q) >= ROAD_CLEAR]
        rest = sorted((q for q in got if far(q) < ROAD_CLEAR), key=far, reverse=True)
        return (clear + rest)[:want]
    outside = lambda x, y, radii=(250, 350, 500, 700, 900): ctx.around(x, y, 1, radii=radii)
    # Walt by the tribute yard
    _c, _k, yard = _ref_of(pr, 'FOLabTributeYard01Ref')
    got = outside(yard['p'][0], yard['p'][1]) if yard else []
    if got:
        S['walt'] = {'world': tuple(got[0][:3])}
    else:
        skipped.append('no room for Walt by the tribute yard')
    # Sam and the tithe chest inside the Holdouts' walls, by their marker
    h = mk.get('The Holdouts')
    got = off_road(h[0], h[1], 2, (300, 450, 600, 800, 1000, 1200)) if h else []
    if len(got) == 2:
        S['sam'], S['chest'] = {'world': tuple(got[0][:3])}, {'world': tuple(got[1][:3])}
    else:
        skipped.append('no room for Sam and the chest at the Holdouts')
    # Rourke by the gate, Lin Hao at home by the gate (the Huang side: away from the coast road's start), Qian at the market
    if zr:
        zp = zr['p']
        got = off_road(zp[0], zp[1], 1, (300, 450, 600, 800))
        if got:
            S['rourke'] = {'world': tuple(got[0][:3])}          # (tied up by the gate guard, outside the wall)
        else:
            skipped.append('no room by the gate guard')
        # inside the gate, the Huang side (toward the Border Post): Qian's stall and Lin Hao's way home, so the crate must pass Zhao
        gate, bp = mk.get("Makapu'u Gate"), mk.get('Border Post')
        if gate and bp:
            d = math.hypot(bp[0] - gate[0], bp[1] - gate[1])
            ix, iy = gate[0] + INSIDE * (bp[0] - gate[0]) / d, gate[1] + INSIDE * (bp[1] - gate[1]) / d
            got = off_road(ix, iy, 2, (150, 250, 350, 500, 700))
            if len(got) == 2:
                S['qian'], S['xiaoyu_home'] = {'world': tuple(got[0][:3])}, {'world': tuple(got[1][:3])}
                S['gate_in'] = (round(ix), round(iy))
        if 'qian' not in S:
            skipped.append('no room inside the gate')
    # Lin Hao in the cages, Rourke home by the cages
    _c, _k, hold = _ref_of(pr, 'FOLabCatchersHoldRef')
    if hold:
        got = ctx.around(hold['p'][0], hold['p'][1], 2, radii=(150, 220, 300, 400, 600, 800))
        if len(got) == 2:
            S['xiaoyu'], S['rourke_home'] = {'world': tuple(got[0][:3])}, {'world': tuple(got[1][:3])}
        else:
            skipped.append('no room by the cages')
    else:
        skipped.append('no FOLabCatchersHoldRef')
    # Duarte in the Pearl's lodging floor; his places at the court and on the Missouri, by Bell and Kowalski
    lodge = _ref_of(pr, 'FOLabPearlLodger1Ref')
    if lodge[2]:
        p = _inside_spot(gd, pr, lodge[0], lodge[2]['p'], reach=(250, 900))
        if p:
            S['duarte'] = {'cell': lodge[0], 'p': p + (0.0,)}
    if 'duarte' not in S:
        skipped.append('no room for Duarte on the Pearl\'s lodging floor')
    for who, where in (('bell', 'duarte_court'), ('kowalski', 'duarte_guard')):
        if who not in at:
            continue
        ck, _rk, r = at[who]
        if ck.startswith('+'):
            p = _inside_spot(gd, pr, ck, r['p'], reach=(150, 700))
            if p:
                S[where] = {'cell': ck, 'p': p + (0.0,)}
        else:
            got = ctx.around(r['p'][0], r['p'][1], 1, radii=(250, 350, 500, 700))
            if got:
                S[where] = {'world': tuple(got[0][:3])}
        if where not in S:
            skipped.append('no room for Duarte by %s' % who)
    for k in ('walt', 'sam', 'chest', 'rourke', 'rourke_home', 'xiaoyu', 'xiaoyu_home', 'qian', 'duarte', 'duarte_court', 'duarte_guard'):
        if k in S:
            rows.append({k: [round(v) for v in (S[k].get('world') or S[k]['p'])[:3]], 'in': S[k].get('cell', 'outside')})
    return {'rows': rows, 'skipped': skipped, 'spots': S}


# ---------- the step ----------

def _facegen(gd, f):
    """A game NPC_'s face as its FaceGen numbers (FGGS, FGGA, FGTS), as the installer's face gate compares them."""
    import hashlib
    rec = recordio.load(gd, f)
    return hashlib.md5(json.dumps([[s['tag'], s.get('value'), s.get('fields')] for s in rec['subs'] if s['tag'] in ('FGGS', 'FGGA', 'FGTS')],
                                  sort_keys=True, default=str).encode()).hexdigest()


def _worn_faces(gd, pr):
    """The FaceGen numbers every person of the mod's own wears: its own, or those of the record its traits come from."""
    out = set()
    for r in pr.records.values():
        if r.get('type') != 'NPC_':
            continue
        for k in (recordio.field(r, 'TPLT'), r.get('copied_from')):
            if k and not k.startswith('+'):
                try:
                    f = gd.from_key(k)
                    if f in gd.forms and gd.forms[f][1].tag == 'NPC_':
                        out.add(_facegen(gd, f))
                except Exception:       # noqa: BLE001
                    pass
    return out


def _spare_faces(gd, pr, races, sex):
    """Game NPC_ of these races and sex with no template, not dead, no face any person of the mod already has (copied
    from, or the template of its look), in the races' order."""
    import factionfolk as ff
    rid = {gd.key(f): gd.edid(f) for f, (_i, r) in gd.forms.items() if r.tag == 'RACE'}
    used = set()
    for r in pr.records.values():
        if r.get('type') == 'NPC_':
            used.add(r.get('copied_from'))
            used.add(recordio.field(r, 'TPLT'))
    by = {}
    for f, (_i, r) in sorted(gd.forms.items()):
        if r.tag != 'NPC_' or gd.key(f) in used:
            continue
        e = (gd.edid(f) or '').lower()
        if (f & 0xFFFFFF) == 7 or any(w in e for w in ('dead', 'template', 'child', 'test', 'player', 'debug', 'copy', 'dummy')):
            continue
        rec = recordio.load(gd, f)
        if recordio.field(rec, 'TPLT') or not any(x['tag'] == 'FGGS' for x in rec['subs']):
            continue
        race = rid.get(recordio.field(rec, 'RNAM'))
        if race not in races or ('F' if ff._num(rec, 'ACBS', 'Flags') & 0x1 else 'M') != sex:
            continue
        by.setdefault(race, []).append(f)
    # (people of no story first: the game's background folk, called by a role or by nothing; named people last)
    plain = lambda f: 0 if (gd.edid(f) or '').startswith('V') or not recordio.field(recordio.load(gd, f), 'FULL') else 1
    return [f for race in races for f in sorted(by.get(race, ()), key=plain)]


def _cond(fn, op, value, p1=0, p2=0, run=0, orr=False):
    op = '=' if op == '==' else op
    return {'or': orr, 'use_target': False, 'op': op, 'fn': fn, 'p1': p1, 'p2': p2, 'run': run, 'ref': '', 'value': float(value)}


def _game_key(gd, edids, tag):
    for e in edids:
        f = next((f for f, (i, r) in gd.forms.items() if r.tag == tag and gd.edid(f) == e), None)
        if f is not None:
            return gd.key(f), e
    f = next(f for f, (i, r) in sorted(gd.forms.items()) if r.tag == tag and i == 0)
    return gd.key(f), gd.edid(f)


def apply(pr, gd, P=None):
    import activity
    import anquest
    import api_quests as aq
    import api_scripts
    import factionfolk as ff
    import heldwatch
    import pinkpearl as PP
    import piratedeal
    import questrec as qr
    import surffish
    import tes4
    from activity import _new_key
    P = P or plan(gd, pr)
    if P['skipped']:
        raise ValueError('; '.join(P['skipped']))
    S = P['spots']
    out, rep = [], {'made': []}
    world = gd.from_key(S['world'])
    grid = gd.grid(world)

    def record(rec, k=None):
        k = k or _new_key(pr)
        out.append({'op': 'record', 'key': k, 'record': rec})
        rep['made'].append(recordio.field(rec, 'EDID'))
        return k

    def place(base, spot, edid, props=None, turn=0.0):
        k = _new_key(pr)
        if 'world' in spot:
            x, y, z = spot['world']
            cell = gd.key(grid[(int(math.floor(x / 4096.0)), int(math.floor(y / 4096.0)))])
        else:
            cell, (x, y, z) = spot['cell'], spot['p'][:3]
        ref = {'base': base, 'p': [round(x, 1), round(y, 1), round(z, 1), 0.0, 0.0, turn], 's': 1.0, 'persistent': True, 'edid': edid}
        if props:
            ref['props'] = props
        out.append({'op': 'place', 'cell': cell, 'key': k, 'ref': ref})
        rep['made'].append(edid)
        return k
    # records: the items, the chest's key, the globals
    item_keys = {}
    misc_like = _game_key(gd, MISC_LIKE, 'MISC')[1]
    for k, (e, n) in ITEMS.items():
        if k == 'chestkey':
            rec = PP._key(gd, e, n)
        else:
            rec = surffish._copy(gd, 'MISC', misc_like, e, n)
            rec['subs'] = [s for s in rec['subs'] if s['tag'] != 'SCRI']
        item_keys[k] = record(rec)
    glob_keys = {}
    for k, e in GLOBALS.items():
        glob_keys[k] = record(PP._global(e))
    # people: faces nobody wears
    fac = {'court': _mod_key(pr, 'FOLabKahunaCourtFaction', 'FACT'), 'huang': _mod_key(pr, 'FOLabHuangFaction', 'FACT'),
           'refuge': '', 'holdout': '', 'bound': ''}
    ctx = activity.Ctx(gd, pr)
    hctx = anquest._faces(gd, pr)
    men, women = heldwatch.men_faces(gd, pr), None
    used = set()

    def face(sex, races, huang):
        nonlocal women
        if huang:
            f = hctx.free_face(races + ('AsianOld',), sex)
        else:
            f = ctx.free_face(races, sex)
        if f is None:
            if True:            # (the pools of people of no story: heldwatch's men, missouriguns' women)
                if sex == 'M':
                    pool = men
                else:
                    import missouriguns
                    women = women or missouriguns.women_faces(gd, pr)
                    pool = women
                f = next((x for race in races + (('AsianOld',) if huang else ()) for x in pool.get(race, ()) if gd.key(x) not in used), None)
        if f is None:                   # (last: any unused game person of the race, named or not: none of them stand in Waikiki)
            f = next((x for x in _spare_faces(gd, pr, races + (('AsianOld',) if huang else ()), sex) if gd.key(x) not in used), None)
        if f is not None and _facegen(gd, f) in worn:      # (the same FaceGen numbers as someone already: try the rest)
            f = next((x for x in _spare_faces(gd, pr, races + (('AsianOld',) if huang else ()), sex)
                      if gd.key(x) not in used and _facegen(gd, x) not in worn), None)
        if f is None:
            raise ValueError('no free face for a %s of %s' % (sex, races))
        used.add(gd.key(f))
        worn.add(_facegen(gd, f))
        return f
    wear = lambda names: [(it, 1) for it in (PP._item_key(gd, pr, n) for n in names) if it]
    worn = _worn_faces(gd, pr)
    people = {}
    for k, (e, n, sex, races, kind) in PEOPLE.items():
        huang = kind == 'huang'
        g = dict(ff.GROUPS['huang_folk' if huang else 'court_fighter'])
        g['package'] = 'DefaultStayAtEditorLocation' if kind in ('bound', 'huang', 'refuge') else 'DefaultSandboxEditorLocation256'
        clothes = {'court': ('OutfitPrewarCasualwear|OutfitMerc02', 'FOLabWeapNewa|Weap10mmPistol'),
                   'holdout': ('OutfitMerc05|OutfitMerc02', 'WeapNVHuntingShotgun|WeapHuntingRifle'),
                   'bound': ('OutfitMerc02',), 'huang': ('FOLabChangshan',) if sex == 'M' else ('FOLabSilkGown',),
                   'refuge': ('OutfitMerc03|OutfitMerc02', 'Weap10mmPistol')}[kind]
        items = wear(clothes)
        if k == 'sam':
            items.append((item_keys['chestkey'], 1))
        if k == 'qian':
            items.append((_mod_key(pr, TONGBAO), CS_HAGGLE_PAY))
        rec = ff.person(gd, pr, face(sex, races, huang), e, n, g, items, [], fac[kind] or '')
        if not fac[kind]:
            rec['subs'] = [x for x in rec['subs'] if not (x['tag'] == 'SNAM' and not next((y.get('value') for y in x.get('fields', ()) if y.get('name') == 'Faction'), None))]
        ff._set_num(rec, 'AIDT', 'Aggression', 0 if kind in ('bound', 'huang') else 1)
        ff._set_num(rec, 'AIDT', 'Confidence', 0 if kind in ('bound',) else 2)
        people[k] = record(rec)
    # placed: each where plan said; homes and the Duarte copies placed off
    refs = {}
    refs['walt'] = place(people['walt'], S['walt'], REF['walt'])
    refs['sam'] = place(people['sam'], S['sam'], REF['sam'])
    chest_base = _game_key(gd, CHEST_LIKE, 'CONT')[0]
    refs['chest'] = place(chest_base, S['chest'], REF['chest'], {'lock': {'level': CHEST_LOCK, 'key': item_keys['chestkey'], 'leveled': False}})
    refs['rourke'] = place(people['rourke'], S['rourke'], REF['rourke'])
    refs['rourke_home'] = place(people['rourke'], S['rourke_home'], REF['rourke_home'], {'enabled': False})
    refs['xiaoyu'] = place(people['xiaoyu'], S['xiaoyu'], REF['xiaoyu'])
    refs['xiaoyu_home'] = place(people['xiaoyu'], S['xiaoyu_home'], REF['xiaoyu_home'], {'enabled': False})
    refs['qian'] = place(people['qian'], S['qian'], REF['qian'])
    refs['duarte'] = place(people['duarte'], S['duarte'], REF['duarte'])
    refs['duarte_court'] = place(people['duarte'], S['duarte_court'], REF['duarte_court'], {'enabled': False})
    refs['duarte_guard'] = place(people['duarte'], S['duarte_guard'], REF['duarte_guard'], {'enabled': False})
    # the tithe in the chest (the container's own contents: a copy of the game container with the tithe added)
    chest_rec = recordio.load(gd, gd.from_key(chest_base))
    chest_rec['src'] = ''
    recordio.set_field(chest_rec, 'EDID', 'FOLabXQTitheChest', label='Editor ID')
    chest_rec['subs'] = [s for s in chest_rec['subs'] if s['tag'] not in ('CNTO', 'COED', 'SCRI')]
    import api_characters as ac
    s = ff._sub('CONT', 'CNTO', __import__('struct').pack('<Ii', 0, 1))
    ff._set_link(s, item_keys['tithe'])
    ac.insert(chest_rec, s)
    ck = record(chest_rec)
    for o in out:
        if o['op'] == 'place' and o['key'] == refs['chest']:
            o['ref']['base'] = ck
    # quests, scripts, topics
    sc = api_scripts.scripts()
    keys = {w: _new_key(pr) for w in QUESTS}
    skeys = {w: _new_key(pr) for w in QUESTS}
    targets = {k: refs[k] for k in ('walt', 'sam', 'xiaoyu', 'qian', 'duarte')}
    targets['zhao'] = _ref_of(pr, REF['zhao'])[1]
    targets['marina'] = P['spots']['theirs']['marina'][1]
    have = {'names': bool(_mod_key(pr, NAME_Q, 'QUST'))}
    have.update({'rep_' + s: bool(_mod_key(pr, e, 'REPU')) for s, e in REPS.items()})
    plains = quests_plain(keys, skeys, targets, have)
    stubs = {w: qr.quest_record(dict(plains[w], stages=[], objectives=[])) for w in QUESTS}
    ext = {}
    for n, k in refs.items():
        ext[k] = {'type': 'REFR' if n == 'chest' else 'ACHR', 'flags': tes4.PERSISTENT,
                  'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': REF[n]}]}
    ext[targets['zhao']] = {'type': 'ACHR', 'flags': tes4.PERSISTENT, 'subs': [{'tag': 'EDID', 'label': 'Editor ID', 'kind': 'z', 'value': REF['zhao']}]}
    known = dict(ext)
    known.update({keys[w]: stubs[w] for w in QUESTS})
    known.update({x['key']: x['record'] for x in out if x['op'] == 'record'})
    tkeys = {}
    for t, w in TOPICS.items():
        k = _new_key(pr)
        rec = qr.topic_record({'edid': topic_edid(t), 'name': W[t] if t in W else t, 'priority': 50.0, 'kind': 0,
                               'flags': {'top_level': t in TOP}, 'quests': [{'quest': keys[w], 'links': []}]})
        tkeys[t] = k
        known[k] = rec
        out.append({'op': 'record', 'key': k, 'record': rec})
    srecs = {}
    for w in QUESTS:
        src = SCRIPTS[w]()
        c = sc.compile(src, skeys[w], 'quest', known)
        if not hasattr(c, 'subrecords'):
            raise ValueError('%s: %s' % (src.split('\n')[0], c))
        srecs[w] = sc._record_of(c, src.split('\n')[0][4:])
        known[skeys[w]] = srecs[w]
    out += [{'op': 'record', 'key': skeys[w], 'record': srecs[w]} for w in QUESTS]
    out += [{'op': 'record', 'key': keys[w], 'record': stubs[w]} for w in QUESTS]
    rep['made'] += list(QUESTS.values())
    V = {w: PP._vars(srecs[w]) for w in QUESTS}
    nq = _mod_key(pr, NAME_Q, 'QUST')
    nv = PP._vars(pr.records[recordio.field(pr.records[nq], 'SCRI')]) if nq else {}
    sq = _mod_key(pr, SCALES, 'QUST')
    sv = PP._vars(pr.records[recordio.field(pr.records[sq], 'SCRI')])
    AVI = {'Barter': 32, 'Lockpick': 36, 'Medicine': 37, 'Science': 40, 'Speech': 43}
    named_items = {'tithe': item_keys['tithe'], 'crate': item_keys['crate']}
    item = lambda e: named_items.get(e) or _mod_key(pr, e) or gd.key(next(f for f, (i, r) in gd.forms.items() if (f >> 24) == 0 and gd.edid(f) == e and r.tag in ('AMMO', 'ALCH', 'MISC', 'WEAP')))

    def conds(cs):
        o = []
        for c in cs:
            k = c[0]
            if k == 'q':
                if c[1] == 'scales':
                    o.append(_cond(79, c[3], c[4], sq, sv[c[2]]))
                else:
                    o.append(_cond(79, c[3], c[4], keys[c[1]], V[c[1]][c[2]]))
            elif k == 'band':
                var = 'band' + c[1]
                if var in nv:
                    o.append(_cond(79, c[2], c[3], nq, nv[var]))
                else:
                    o.append(_cond(14, '>=', 101, AVI['Speech'], 0, 1))     # (no such band: never)
            elif k == 'perk':
                o.append(_cond(449, '==', c[2], _mod_key(pr, TRAITS[c[1]], 'PERK'), 0, 1))
            elif k == 'glob':
                o.append(_cond(74, c[2], c[3], _mod_key(pr, c[1], 'GLOB')))
            elif k == 'skill':
                o.append(_cond(14, c[2], c[3], AVI[c[1]], 0, 1))
            elif k == 'items':
                o.append(_cond(47, c[2], c[3], item(c[1]), 0, 1))
            elif k == 'night':
                o.append(_cond(18, '>=', NIGHT[0], orr=True))
                o.append(_cond(18, '<', NIGHT[1]))
            elif k == 'day':
                o.append(_cond(18, '>=', NIGHT[1]))
                o.append(_cond(18, '<', NIGHT[0]))
        return o
    who_key = dict(people)
    who_key.update({'rourke_home': people['rourke'], 'xiaoyu_home': people['xiaoyu']})
    who_key.update({k: _mod_key(pr, e, 'NPC_') for k, e in THEIRS.items()})
    lines = []
    for who, quest, topic, w, cs, end, skill, choices, bye in lines_spec():
        tp = qr.GREETING if topic == 'G' else tkeys[topic]
        text = words(w)
        # end scripts name items by key word: put the editor IDs in
        for nm, (e, _n) in ITEMS.items():
            end = re.sub(r'\b%s\b' % nm, e, end)
        l = aq.new_line_plain(gd, pr, tp, keys[quest], who_key[who], text, goodbye=bye, conditions=conds(cs))
        if who in ('rourke', 'rourke_home', 'xiaoyu', 'xiaoyu_home', 'duarte'):
            # (one record placed twice: the line speaks only from the ref where it belongs, GetIsReference)
            pass
        if w in MOOD:
            for resp in l['responses']:
                resp['emotion'], resp['strength'] = MOOD[w]
        if skill:
            l['skill'] = gd.key(next(f for f, (i, r) in gd.forms.items() if r.tag == 'AVIF' and gd.edid(f) == 'AV' + skill))
        if end:
            l['end'] = {'source': end, 'parts': None}
        l['choices'] = [tkeys[t] for t in choices]
        l.setdefault('begin', None)
        l.setdefault('end', None)
        lines.append(l)
    forms = PP._forms(gd, pr, ext, {x['key']: x['record'] for x in out if x['op'] == 'record'})
    compiled_q = {}
    for w in QUESTS:
        full = json.loads(json.dumps(plains[w]))
        errors = aq.compile_quest(full, forms)
        if errors:
            raise ValueError('%s: %s' % (QUESTS[w], errors))
        compiled_q[w] = full
    compiled = []
    for l in lines:
        errors = aq.compile_line(l, forms)
        if errors:
            raise ValueError('%s: %s (%s)' % (errors[0]['where'], errors[0]['message'], l['responses'][0]['text'][:40]))
        compiled.append(qr.info_record(l))
    before = {k for k, r in pr.records.items() if r.get('type') == 'INFO'}
    pr.apply(LABEL, out)
    pr.apply(LABEL, [{'op': 'record', 'key': keys[w], 'record': qr.quest_record(compiled_q[w])} for w in QUESTS] +
             [{'op': 'record_new', 'record': r} for r in compiled], merge=True)
    # the rehearsal's takes, by each line's words (worthtalk.reuse): only what had none is left to voice
    import os
    import worthtalk
    global VOICE_ONLY
    VOICE_ONLY = sorted(k for k, r in pr.records.items() if r.get('type') == 'INFO' and k not in before) or ['+NOTHING']
    here = os.path.normcase(os.path.abspath(os.path.dirname(os.path.dirname(worthtalk.library_dir(pr)))))
    if REUSE_FROM and os.path.isdir(REUSE_FROM) and os.path.normcase(os.path.abspath(REUSE_FROM)) != here:
        got = worthtalk.reuse(gd, pr, REUSE_FROM, VOICE, only=set(VOICE_ONLY))
        rep['reused'] = {k: v for k, v in got.items() if k != 'missing'}
        VOICE_ONLY = got['missing'] or ['+NOTHING']
        rep['voice_still'] = len(got['missing'])
    rep.update({'lines': len(compiled), 'people': {k: recordio.field(pr.records[v], 'EDID') for k, v in people.items()},
                'faces': sorted(used), 'at': {k: (S[k].get('world') or S[k]['p'])[:3] for k in refs if k in S}})
    del piratedeal
    return rep


# ---------- the run-through ----------

class Game:
    """The lines' conditions and end scripts and the quests' scripts, as the game runs them, over a model player."""

    def __init__(self, **kw):
        self.q = {w: {v: 0 for v in VARS[w]} for w in QUESTS}
        self.q['scales'] = {'paid': 0}
        self.perks, self.globs = set(), {TALK_G: 0, THREAT_G: 0}
        self.skills = {'Barter': 0, 'Lockpick': 0, 'Medicine': 0, 'Science': 0, 'Speech': 0}
        self.items = {KALA: 0, TONGBAO: 0, CELL: 0, STIM: 0, KOA: 0, 'tithe': 0, 'crate': 0, 'chestkey': 0, 'Weap10mmPistol': 0, 'Ammo10mm': 0}
        self.band = {'court': 2, 'pirates': 2, 'huang': 2, 'guard': 2}
        self.stage = {w: 0 for w in QUESTS}
        self.stages = {w: [] for w in QUESTS}
        self.fame = {s: 0 for s in REPS}
        self.infamy = {s: 0 for s in REPS}
        self.score = {s: 0 for s in REPS}
        self.hour, self.days, self.sneaking, self.near_zhao = 12, 0, False, False
        self.dead, self.enabled = set(), {'rourke', 'xiaoyu', 'qian', 'duarte', 'sam'}
        self.chest = 1                          # (the tithe in the chest)
        self.globals = {g: 0 for g in GLOBALS.values()}
        self.combat = []
        self.__dict__.update(kw)

    def holds(self, c):
        ops = {'==': lambda a, b: a == b, '>=': lambda a, b: a >= b, '<=': lambda a, b: a <= b, '<': lambda a, b: a < b, '>': lambda a, b: a > b}
        k = c[0]
        if k == 'q':
            return ops[c[3]](self.q[c[1]][c[2]], c[4])
        if k == 'perk':
            return (c[1] in self.perks) == bool(c[2])
        if k == 'glob':
            return ops[c[2]](self.globs[c[1]], c[3])
        if k == 'skill':
            return ops[c[2]](self.skills[c[1]], c[3])
        if k == 'items':
            return ops[c[2]](self.items.get(c[1], 0), c[3])
        if k == 'band':
            return ops[c[2]](self.band[c[1]], c[3])
        if k == 'night':
            return self.hour >= NIGHT[0] or self.hour < NIGHT[1]
        if k == 'day':
            return NIGHT[1] <= self.hour < NIGHT[0]
        raise KeyError(k)

    def _item(self, it):
        for nm, (e, _n) in ITEMS.items():
            if it == e:
                return nm
        return it

    def run(self, src):
        for s in src.split('\n'):
            s = s.strip()
            m = re.match(r'set (\w+)\.(\w+) to (-?\d+)$', s)
            if m:
                w = next(k for k, v in QUESTS.items() if v == m.group(1))
                self.q[w][m.group(2)] = int(m.group(3))
                continue
            m = re.match(r'player\.(AddItem|RemoveItem) (\w+) (\d+)$', s)
            if m:
                it = self._item(m.group(2))
                self.items[it] = self.items.get(it, 0) + (int(m.group(3)) if m.group(1) == 'AddItem' else -int(m.group(3)))
                if self.items[it] < 0:
                    raise ValueError('removed %s the player had not' % it)
                continue
            m = re.match(r'(\w+)\.RemoveItem (\w+) (\d+)$', s)
            if m and m.group(1) == REF['chest']:
                self.chest -= int(m.group(3))
                continue
            m = re.match(r'(\w+)\.KillActor player$', s)
            if m:
                self.dead.add(next(k for k, v in REF.items() if v == m.group(1)))
                continue
            if s == 'StartCombat player':
                self.combat.append(s)
                continue
            if s:
                raise ValueError('the run-through does not know: %r' % s)

    def setstage(self, w, n):
        self.stage[w] = n
        self.stages[w].append(n)
        for sn, _log, ending, _c in STAGES[w]:
            if sn == n and ending:
                for e in ending.split('+'):
                    for side, kind, step, score in STANDING[e]:
                        if kind == 1:
                            self.fame[side] += step
                        elif kind == 0:
                            self.infamy[side] += step
                        self.score[side] += score

    def script(self):
        """The quests' GameMode blocks, by the same rules as their scripts (checked against them by tests)."""
        T, C, L, R = (self.q[w] for w in ('taxes', 'catcher', 'cells', 'refuge'))
        # taxes
        if T['asked'] == 1 and 10 not in self.stages['taxes']:
            self.setstage('taxes', 10)
        if T['met'] == 1 and T['asked'] == 1 and 20 not in self.stages['taxes']:
            self.setstage('taxes', 20)
        if T['samdead'] == 0 and 'sam' in self.dead:
            T['samdead'] = 1
            if T['hastithe'] == 0:
                T['how'] = 3
        if T['hastithe'] == 0 and self.items['tithe'] >= 1:
            T['hastithe'] = 1
            if T['how'] == 0:
                T['how'] = 4
            self.setstage('taxes', 30)
        if T['paid'] == 1 and T['done'] == 0:
            T['done'] = 1
            self.setstage('taxes', {1: 100, 2: 102, 3: 104}.get(T['how'], 106))
        if T['liefail'] == 1 and 25 not in self.stages['taxes']:
            self.setstage('taxes', 25)
        if T['thanked'] == 1 and T['done'] == 0:
            T['done'] = 1
            self.setstage('taxes', 110)
        if T['brokered'] == 1 and T['done'] == 0:
            T['done'] = 1
            self.globals[GLOBALS['holdouts']] = 1
            self.setstage('taxes', 120)
        # catcher
        if C['heard'] == 1 and 10 not in self.stages['catcher']:
            self.setstage('catcher', 10)
        if C['trade'] == 1 and 20 not in self.stages['catcher']:
            self.setstage('catcher', 20)
        if C['girlfree'] > 0 and C['xhome'] == 0:
            C['xhome'] = 1
            self.enabled.discard('xiaoyu')
            self.enabled.add('xiaoyu_home')
            self.setstage('catcher', 30)
        if C['rdead'] == 0 and 'rourke' in self.dead:
            C['rdead'] = 1
        if C['done'] == 0:
            go = lambda: (self.enabled.discard('rourke'), self.enabled.add('rourke_home'))
            if C['freed'] > 0:
                C['done'], C['rgone'] = 1, 1
                go()
                self.setstage('catcher', {1: 100, 2: 102, 3: 104}.get(C['freed'], 106))
            elif C['handed'] == 1:
                C['done'], C['rgone'] = 1, 1
                go()
                self.setstage('catcher', 110)
            elif C['judged'] == 1:
                C['done'] = 1
                self.enabled.discard('rourke')
                self.setstage('catcher', 120)
            elif C['judged'] == 2 or C['rdead'] == 1:
                C['done'] = 1
                self.setstage('catcher', 122)
        # cells
        if L['asked'] == 1 and 10 not in self.stages['cells']:
            self.setstage('cells', 10)
            self.due = self.days + CS_KEPT_DAYS
        if L['cleared'] == 0 and L['stopped'] == 0 and self.items['crate'] >= 1 and self.near_zhao:
            night = self.hour >= NIGHT[0] or self.hour < NIGHT[1]
            if not night or not self.sneaking:
                L['stopped'] = 1
        if L['cleared'] == 1 and L['seized'] == 0 and L['surrendered'] == 0 and L['tipped'] == 0 and 20 not in self.stages['cells']:
            self.setstage('cells', 20)
        if L['qdead'] == 0 and 'qian' in self.dead:
            L['qdead'] = 1
        if L['done'] == 0:
            if L['paid'] == 1:
                L['done'] = 1
                self.globals[GLOBALS['nobles']] = 1
                self.setstage('cells', 100)
            elif L['tipped'] == 1:
                L['done'] = 1
                self.enabled.discard('qian')
                self.setstage('cells', 112 if L['proof'] == 1 else 110)
            elif L['sold'] == 1:
                L['done'] = 1
                self.setstage('cells', 120)
            elif L['surrendered'] == 1:
                L['done'] = 1
                self.setstage('cells', 130)
            elif L['seized'] == 1:
                L['done'] = 1
                self.setstage('cells', 132)
            elif L['qdead'] == 1:
                L['done'] = 1
                self.setstage('cells', 140)
            elif L['asked'] == 1 and L['delivered'] == 0 and self.days >= getattr(self, 'due', 1e9) and self.items['crate'] >= 1:
                L['done'], L['kept'] = 1, 1
                self.setstage('cells', 150)
        # refuge
        if R['told'] == 1 and 10 not in self.stages['refuge']:
            self.setstage('refuge', 10)
        if R['duartedead'] == 0 and R['placed'] == 0 and 'duarte' in self.dead:
            R['duartedead'], R['placed'] = 1, 5
        if R['placed'] > 0 and not getattr(self, 'moved', False):
            self.moved = True
            self.globals[GLOBALS['duarte']] = R['placed']
            p = R['placed']
            if p in (1, 2, 3):
                self.enabled.discard('duarte')
            if p == 1:
                self.enabled.add('duarte_court')
            if p == 2:
                self.enabled.add('duarte_guard')
            self.setstage('refuge', {1: 100, 2: 110, 3: 120, 4: 130}.get(p, 140))

    def say(self, who, topic):
        speaker = {'duarte_court': 'duarte', 'duarte_guard': 'duarte'}.get(who, who)
        if who not in self.enabled and who not in ('walt', 'zhao', 'marina', 'kahala', 'linda', 'bell', 'kowalski', 'keeper'):
            return None, []
        for w, _q, t, words_, cs, end, _sk, choices, bye in lines_spec():
            if w == speaker and t == topic and all(self.holds(c) for c in cs):
                if end:
                    self.run(end)
                self.script()
                return words_, choices
        return None, []


def play(g, steps):
    """Steps: ('talk', who) opens a talk (its greeting; the game's own people: their top-level topics), ('ask', who, topic) a
    top-level topic, a bare topic one offered; ('kill', who), ('hour', h), ('days', n), ('sneak', on), ('gate',) walks by Zhao
    with whatever you carry, ('loot', who) takes what the dead carry, ('pick',) picks the tithe chest."""
    log, offered, who = [], [], None
    for st in steps:
        if isinstance(st, tuple):
            k = st[0]
            if k == 'talk':
                who = st[1]
                w, offered = g.say(who, 'G')
                if w is None:
                    return log + ['%s has no greeting' % who], False
                log.append(w)
            elif k == 'ask':
                who = st[1]
                if st[2] not in TOP:
                    return log + ['%s is not a top-level topic' % st[2]], False
                w, offered = g.say(who, st[2])
                if w is None:
                    return log + ['%s silent on %s' % (who, st[2])], False
                log.append(w)
            elif k == 'kill':
                g.dead.add(st[1])
                g.script()
            elif k == 'loot':
                if st[1] == 'sam':
                    g.items['chestkey'] += 1
                if st[1] == 'qian':
                    g.items[TONGBAO] += CS_HAGGLE_PAY
            elif k == 'pick':                   # (the chest, by its key or Lockpick at its lock)
                if g.items['chestkey'] < 1 and g.skills['Lockpick'] < CHEST_LOCK:
                    return log + ['the chest stays locked'], False
                g.items['tithe'] += g.chest
                g.chest = 0
                g.script()
            elif k == 'hour':
                g.hour = st[1]
            elif k == 'days':
                g.days += st[1]
                g.script()
            elif k == 'sneak':
                g.sneaking = st[1]
            elif k == 'gate':
                g.near_zhao = True
                g.script()
                g.near_zhao = False
                if g.q['cells']['stopped'] == 1 and g.q['cells']['cleared'] == 0:
                    who = 'zhao'
                    w, offered = g.say('zhao', 'z_stop')
                    log.append(w)
            continue
        if st not in offered:
            return log + ['%s not offered (%s)' % (st, offered)], False
        w, offered = g.say(who, st)
        if w is None:
            return log + ['%s said nothing' % st], False
        log.append(w)
    return log, True


def _routes():
    F = lambda **kw: kw
    tax = [('ask', 'walt', 'w_work'), ('talk', 'sam'), ('ask', 'sam', 's_tithe')]
    back = [('ask', 'walt', 'w_tithe')]
    cc = [('ask', 'zhao', 'z_who')]
    cs = [('ask', 'marina', 'm_run')]
    sa = [('talk', 'duarte'), 'd_who']
    R = {
        # Taxes Due
        'taxes: talk Sam round': (F(globs={TALK_G: 90, THREAT_G: 0}), tax + ['s_talk'] + back,
                                  lambda g: g.stage['taxes'] == 100 and g.items[KOA] == 1 and g.fame['court'] == 1 and g.score['court'] == 10),
        'taxes: talk fails, frighten him': (F(globs={TALK_G: 40, THREAT_G: 75}), tax + ['s_talk', 's_threat'] + back,
                                            lambda g: g.stage['taxes'] == 102),
        'taxes: dread name': (F(perks={'dread'}), tax + ['s_threat'] + back, lambda g: g.stage['taxes'] == 102),
        'taxes: fight, the key off his body': (F(), tax + ['s_fight', ('kill', 'sam'), ('loot', 'sam'), ('pick',)] + back,
                                               lambda g: g.stage['taxes'] == 104 and g.combat),
        'taxes: pick the chest': (F(skills={'Barter': 0, 'Lockpick': 80, 'Medicine': 0, 'Science': 0, 'Speech': 0}), [('ask', 'walt', 'w_work'), ('pick',)] + back,
                                  lambda g: g.stage['taxes'] == 106),
        'taxes: the chest is too hard': (F(), [('ask', 'walt', 'w_work'), ('pick',)], None),
        'taxes: lie for them': (F(globs={TALK_G: 65, THREAT_G: 0}), tax + ['s_lie', ('ask', 'walt', 'w_none'), ('ask', 'sam', 's_told')],
                                lambda g: g.stage['taxes'] == 110 and g.score['court'] == -10 and g.items[STIM] == 3),
        "taxes: captain's kin is believed": (F(perks={'kin'}), tax + ['s_lie', ('ask', 'walt', 'w_none'), ('ask', 'sam', 's_told')],
                                             lambda g: g.stage['taxes'] == 110),
        'taxes: the lie fails': (F(), tax + ['s_lie', ('ask', 'walt', 'w_none')], lambda g: g.stage['taxes'] == 25 and g.score['court'] == -5),
        'taxes: broker pirate protection': (F(globs={TALK_G: 55, THREAT_G: 0}), tax + ['s_pirates', ('ask', 'kahala', 'kh_holdouts'), ('talk', 'walt')],
                                            lambda g: g.stage['taxes'] == 120 and g.fame['pirates'] == 1 and g.infamy['court'] == 1 and g.items[CELL] == PIRATE_CUT
                                            and g.globals[GLOBALS['holdouts']] == 1 and g.q['taxes']['told'] == 2),
        # A Catcher Caught
        'catcher: talk Zhao into it': (F(globs={TALK_G: 75, THREAT_G: 0}), cc + ['z_free'],
                                       lambda g: g.stage['catcher'] == 100 and g.score['huang'] == -10 and 'rourke_home' in g.enabled),
        'catcher: two tongues, easier': (F(perks={'tongues'}, globs={TALK_G: 55, THREAT_G: 0}), cc + ['z_free_zh'], lambda g: g.stage['catcher'] == 100),
        'catcher: talk fails, bribe': (F(globs={TALK_G: 40, THREAT_G: 0}, items={TONGBAO: 30, KALA: 0}), cc + ['z_free', 'z_bribe'],
                                       lambda g: g.stage['catcher'] == 102 and g.items[TONGBAO] == 0),
        'catcher: cut loose at night': (F(skills={'Barter': 0, 'Lockpick': 65, 'Medicine': 0, 'Science': 0, 'Speech': 0}), [('hour', 23), ('talk', 'rourke'), 'r_cut'],
                                        lambda g: g.stage['catcher'] == 104),
        'catcher: not by day': (F(skills={'Barter': 0, 'Lockpick': 65, 'Medicine': 0, 'Science': 0, 'Speech': 0}), [('hour', 12), ('talk', 'rourke'), 'r_cut'],
                                lambda g: g.stage['catcher'] == 0),
        'catcher: feign his death': (F(skills={'Barter': 0, 'Lockpick': 0, 'Medicine': 65, 'Science': 0, 'Speech': 0}), [('talk', 'rourke'), 'r_why', 'r_feign'],
                                     lambda g: g.stage['catcher'] == 106 and g.score['huang'] == 0),
        'catcher: trade, the cage picked': (F(skills={'Barter': 0, 'Lockpick': 55, 'Medicine': 0, 'Science': 0, 'Speech': 0}),
                                            cc + ['z_trade', ('talk', 'xiaoyu'), 'x_go', ('ask', 'zhao', 'z_back'), ('talk', 'rourke_home'), ('ask', 'walt', 'w_rourke')],
                                            lambda g: g.stage['catcher'] == 110 and g.fame['huang'] == 1 and g.items[KALA] == ROURKE_PAY),
        'catcher: trade, paid out of the cages': (F(items={KALA: 100, TONGBAO: 0}), cc + ['z_trade', ('ask', 'walt', 'w_girl'), 'w_girl_paid', ('ask', 'zhao', 'z_back')],
                                                  lambda g: g.stage['catcher'] == 110 and g.items[KALA] == 0),
        "catcher: trade, captain's kin": (F(perks={'kin'}), cc + ['z_trade', ('ask', 'walt', 'w_girl'), ('ask', 'zhao', 'z_back')], lambda g: g.stage['catcher'] == 110),
        "catcher: trade, the court's favour": (F(band={'court': 3, 'pirates': 2, 'huang': 2, 'guard': 2}), cc + ['z_trade', ('ask', 'walt', 'w_girl'), ('ask', 'zhao', 'z_back')],
                                               lambda g: g.stage['catcher'] == 110),
        'catcher: the cage stays locked': (F(), cc + ['z_trade', ('talk', 'xiaoyu'), 'x_go'], lambda g: g.stage['catcher'] == 20),
        'catcher: let the Huang judge': (F(), cc + ['z_his'], lambda g: g.stage['catcher'] == 120 and g.score['court'] == -10 and 'rourke' not in g.enabled),
        'catcher: your hand (dread name)': (F(perks={'dread'}), cc + ['z_mine'], lambda g: g.stage['catcher'] == 122 and g.infamy['court'] == 1),
        "catcher: your hand (the Huang's face)": (F(band={'court': 2, 'pirates': 2, 'huang': 3, 'guard': 2}), cc + ['z_mine'], lambda g: g.stage['catcher'] == 122),
        'catcher: no hand of yours without': (F(), cc + ['z_mine'], None),
        # Cells for Silk
        'cells: the run, a lie at the gate': (F(globs={TALK_G: 60, THREAT_G: 0}), cs + [('gate',), 'z_lie', ('talk', 'qian'), 'q_crate', 'q_haggle', ('ask', 'marina', 'm_done')],
                                              lambda g: g.stage['cells'] == 100 and g.items[TONGBAO] == CS_PAY and g.items[CELL] == CS_RUN_PAY and g.fame['pirates'] == 1),
        'cells: the run, haggled': (F(skills={'Barter': 55, 'Lockpick': 0, 'Medicine': 0, 'Science': 0, 'Speech': 0}, items={TONGBAO: 20, KALA: 0}),
                                    cs + [('gate',), 'z_coins', ('talk', 'qian'), 'q_crate', 'q_haggle', ('ask', 'marina', 'm_done')],
                                    lambda g: g.stage['cells'] == 100 and g.items[TONGBAO] == CS_HAGGLE_PAY),
        'cells: the run, in Mandarin': (F(perks={'tongues'}), cs + [('gate',), 'z_zh', ('talk', 'qian'), 'q_crate', 'q_scare', ('ask', 'marina', 'm_done')],
                                        lambda g: g.stage['cells'] == 100),
        'cells: sneak past at night': (F(), cs + [('hour', 22), ('sneak', True), ('gate',), ('talk', 'qian'), 'q_crate', 'q_haggle', ('ask', 'marina', 'm_done')],
                                       lambda g: g.stage['cells'] == 100 and g.q['cells']['stopped'] == 0),
        'cells: walking by at night still stopped': (F(), cs + [('hour', 22), ('sneak', False), ('gate',), 'z_give'], lambda g: g.stage['cells'] == 130),
        'cells: the lie fails, seized': (F(), cs + [('gate',), 'z_lie', ('ask', 'marina', 'm_lost')], lambda g: g.stage['cells'] == 132 and g.score['pirates'] == -10),
        'cells: tip Zhao off': (F(), cs + [('gate',), 'z_tell', ('ask', 'marina', 'm_lost')],
                                lambda g: g.stage['cells'] == 110 and g.fame['huang'] == 1 and g.infamy['pirates'] == 1 and 'qian' not in g.enabled),
        'cells: tip-off with the seals read': (F(skills={'Barter': 0, 'Lockpick': 0, 'Medicine': 0, 'Science': 55, 'Speech': 0}), cs + [('gate',), 'z_tell_sci'],
                                               lambda g: g.stage['cells'] == 112 and g.score['huang'] == 20),
        'cells: sold to the court': (F(), cs + [('ask', 'linda', 'l_cells'), ('ask', 'marina', 'm_lost')],
                                     lambda g: g.stage['cells'] == 120 and g.items[KALA] == CS_SOLD and g.fame['court'] == 1),
        'cells: the factor killed': (F(), cs + [('hour', 22), ('sneak', True), ('gate',), ('talk', 'qian'), 'q_crate', 'q_fight', ('kill', 'qian'), ('loot', 'qian'), ('ask', 'marina', 'm_done')],
                                     lambda g: g.stage['cells'] == 140 and g.infamy['huang'] == 1),
        'cells: kept the crate': (F(), cs + [('days', CS_KEPT_DAYS)], lambda g: g.stage['cells'] == 150 and g.infamy['pirates'] == 1),
        # Sanctuary
        'refuge: to the court': (F(globs={TALK_G: 55, THREAT_G: 0}), sa + [('ask', 'bell', 'b_gunner'), ('talk', 'duarte_court')],
                                 lambda g: g.stage['refuge'] == 100 and g.fame['court'] == 1 and g.infamy['pirates'] == 1),
        'refuge: raised on the boats, captain\'s kin': (F(perks={'boats', 'kin'}), [('talk', 'duarte'), ('ask', 'bell', 'b_gunner')],
                                                        lambda g: g.stage['refuge'] == 100),
        'refuge: to the Guard': (F(band={'court': 2, 'pirates': 2, 'huang': 2, 'guard': 2}, globs={TALK_G: 55, THREAT_G: 0}), sa + [('ask', 'kowalski', 'kw_gunner')],
                                 lambda g: g.stage['refuge'] == 110 and g.fame['guard'] == 1 and 'duarte_guard' in g.enabled),
        'refuge: sold to Io, the Keeper\'s cut': (F(globs={TALK_G: 45, THREAT_G: 0}, skills={'Barter': 65, 'Lockpick': 0, 'Medicine': 0, 'Science': 0, 'Speech': 0}),
                                                 sa + [('ask', 'keeper', 'k_sell'), 'k_sell_cut'],
                                                 lambda g: g.stage['refuge'] == 120 and g.items[CELL] == SA_PRICE and g.fame['pirates'] == 1),
        'refuge: dread name, Io pays double': (F(perks={'dread'}, globs={TALK_G: 45, THREAT_G: 100}), sa + [('ask', 'keeper', 'k_sell')],
                                               lambda g: g.stage['refuge'] == 120 and g.items[CELL] == 2 * SA_PRICE),
        'refuge: the Keeper refuses to sell': (F(globs={TALK_G: 45, THREAT_G: 0}), sa + [('ask', 'keeper', 'k_sell'), 'k_sell_cut'], lambda g: g.stage['refuge'] == 10),
        'refuge: kept on at the Pearl': (F(globs={TALK_G: 55, THREAT_G: 0}), sa + [('ask', 'keeper', 'k_keep')],
                                         lambda g: g.stage['refuge'] == 130 and g.items[CELL] == 30 and g.fame['pirates'] == 1),
        'refuge: soft touch keeps him': (F(perks={'soft'}, globs={TALK_G: 45, THREAT_G: 0}), sa + [('ask', 'keeper', 'k_keep')], lambda g: g.stage['refuge'] == 130),
        "refuge: the Keeper's scales done": (F(globs={TALK_G: 45, THREAT_G: 0}, q_scales=1), sa + [('ask', 'keeper', 'k_keep')], lambda g: g.stage['refuge'] == 130),
        'refuge: blood under her roof': (F(globs={TALK_G: 45, THREAT_G: 0}), sa + [('kill', 'duarte'), ('talk', 'keeper')],
                                         lambda g: g.stage['refuge'] == 140 and g.infamy['pirates'] == 1),
        'refuge: he will not talk': (F(), [('talk', 'duarte'), 'd_who'], lambda g: g.stage['refuge'] == 0),
    }
    return R


class ScriptGame(Game):
    """The same player, with the quests' own script text run each frame on stormsched's interpreter in place of
    Game.script's mirror of it: what the game itself runs."""

    def __init__(self, **kw):
        import stormsched
        for k, v in {'getdead': 0, 'getitemcount': 1, 'getdistance': 1, 'setstage': 2, 'setobjectivedisplayed': 3,
                     'setobjectivecompleted': 3, 'startconversation': 2, 'completequest': 1, 'enable': 0, 'disable': 0,
                     'issneaking': 0, 'gamehour': 0, 'gamedayspassed': 0}.items():
            stormsched._ARGS.setdefault(k, v)
        super().__init__(**kw)
        self.S = {w: stormsched.Script(SCRIPTS[w]()) for w in QUESTS}
        self.talks, self.objectives, self.completed = [], set(), set()
        self.byref = {v.lower(): k for k, v in REF.items()}

    def call(self, name, args, ref):
        n = name.lower()
        who = self.byref.get((ref or '').lower())
        if n == 'getdead':
            return 1 if who in self.dead else 0
        if n == 'getitemcount':
            return self.items.get(self._item(args[0]), 0)
        if n == 'getdistance':
            return 100.0 if self.near_zhao and args[0].lower() == REF['zhao'].lower() else 5000.0
        if n == 'gamehour':
            return float(self.hour)
        if n == 'gamedayspassed':
            return float(self.days)
        if n == 'issneaking':
            return 1 if self.sneaking else 0
        if n in ('enable', 'disable'):
            (self.enabled.add if n == 'enable' else self.enabled.discard)(who)
            return 0
        if n == 'startconversation':
            self.talks.append((who, args[1]))
            return 0
        if n == 'setstage':
            w = next(k for k, v in QUESTS.items() if v.lower() == args[0].lower())
            self.setstage(w, int(float(args[1])))
            return 0
        if n in ('setobjectivedisplayed', 'setobjectivecompleted'):
            (self.objectives if n.endswith('displayed') else self.completed).add((args[0], int(float(args[1]))))
            return 0
        if n == 'completequest':
            return 0
        raise ValueError('the script run-through does not know %s' % name)

    def script(self):
        for w in QUESTS:
            s = self.S[w]
            for v in VARS[w]:
                if v in s.vars:
                    s.vars[v] = self.q[w][v]
            s.frame(self)
            for v in VARS[w]:
                if v in s.vars:
                    self.q[w][v] = int(s.vars[v])
            for g in GLOBALS.values():
                if g.lower() in s.vars:
                    self.globals[g] = int(s.vars[g.lower()])
            if w == 'cells' and 'due' in s.vars:
                self.due = s.vars['due']


def routes(real=False):
    """{name: (log, ok)}. A route whose check is None is one that must NOT get through (it fails as it should). real: the
    quests' own script text run on stormsched's interpreter (ScriptGame), not Game's mirror of it."""
    out = {}
    for name, (kw, steps, after) in _routes().items():
        g = ScriptGame() if real else Game()
        for k, v in kw.items():
            if k == 'perks':
                g.perks = set(v)
            elif k == 'q_scales':
                g.q['scales']['paid'] = v
            elif isinstance(v, dict):
                getattr(g, k).update(v)
            else:
                setattr(g, k, v)
        try:
            log, ok = play(g, steps)
            if after is None:
                ok = not ok
            else:
                ok = ok and bool(after(g))
        except Exception as e:                  # noqa: BLE001
            log, ok = [repr(e)], False
        out[name] = (log, ok)
    return out


if __name__ == '__main__':
    for real in (False, True):
        R = routes(real)
        bad = [n for n, (_l, ok) in R.items() if not ok]
        for n in bad:
            print('FAIL', 'script' if real else 'mirror', n, R[n][0])
        print(len(R) - len(bad), 'of', len(R), 'ways through', "(the quests' own scripts)" if real else '(the mirror)')
