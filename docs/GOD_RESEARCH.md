# Gods in other roguelikes, and what they could be in ours

Written on 2026-12-28. Nothing here is built.

**Decided by Kemal earlier:** the game gets **nine gods**, destroyed idols foreshadow them, and Paladins get boosted effects from their god (see [TO_ADD.md](TO_ADD.md)). Everything in sections 3 to 7, including every god and name, is a *proposal*, and every number is a first guess.

**How sure this is:** the facts about DCSS, POWDER, SLASH'EM and Omega come from reading their source code. SLASH'EM is built on NetHack 3.4.3 and stands in for it here. The facts about ADOM come from a detailed fan guidebook. The facts about ToME 2, Desktop Dungeons and Caves of Qud come from search summaries of wikis and forums, because the pages themselves could not be opened. Treat those as less certain.

## 1. How the others do it

### Dungeon Crawl Stone Soup: a god is a second class

26 gods. You find an altar, read what the god offers and join. One god at a time, and you may play without any.

- **Piety** goes from 0 to 200, with stars at 30, 50, 75, 100, 120 and 160. Each star can unlock a power.
- **Every god is one idea.** Trog: rage, and no spells ever. Cheibriados: you move slower and slower, but your stats grow. Gozag: no piety at all, you pay in gold.
- **What a god likes is a playstyle.** Trog wants dead wizards, Cheibriados wants dead *fast* things, Elyvilon wants you to explore.
- **Few rules, but hard ones.** Only 7 of the 26 have a list of deeds they punish.
- **Leaving hurts.** Most gods stay angry for a long time, and each has its own revenge. Trog sends berserkers. Cheibriados slows you or puts you to sleep.
- **The boldest gods break the piety system:**
  - *Ru* asks you to give something up forever, and pays in power.
  - *Ashenzari* curses your gear, and each curse makes you wiser.
  - *Ignis* gives everything at once, but it never comes back.
  - *Uskayaw* only cares about the current fight.
  - *Xom* can't be pleased. He is just bored.

### NetHack: a god is an emergency button

Your god is fixed by your class and alignment. You mostly notice them when you are about to die.

- **Prayer** fixes your worst trouble, such as health below 1/7. It only works if you haven't prayed lately: a hidden counter starts at 300 and falls by about 1 a turn. In real danger it may still be at 200, for small troubles at 100.
- **Praying too early** makes the god angry.
- **Sacrificing** fresh corpses on an altar lowers the counter, and has a 1 in 10 chance to give an artifact. Every gift makes the next one rarer.
- **Weak side:** the counter is hidden. Good players know the numbers from a wiki, new players die guessing.

### ADOM: a god is a long project

- Piety comes mostly from **sacrifices** on altars: gold, items and live monsters lured onto them.
- **Prayer** needs no altar and fixes your most urgent problem first, from low health down to missing mana.
- **Each repeat costs more.** The second prayer of the same kind costs 3 times as much, the third 6 times. So prayer never becomes a routine.
- **Crowning** needs 30,000 piety and an extreme alignment. You get an immunity, a permanent blessing and an artifact chosen for your race and class. Other artifact gifts can come before and after it.
- **Gods are rivals.** What one gains or loses, the other two feel the opposite way, at a thirtieth.
- **Paladins depend on their god.** Their class powers only work while the god is "very pleased" with them.
- **Weak side:** piety shrinks by 1% every 220 actions, so players collect a huge hoard and sacrifice it all at once. And an angry god can turn everything you wear to dust.

### POWDER: all gods watch you

The most unusual one, and small enough for us to learn from. Choosing a god is choosing your class.

- **Every god judges every deed**, not only your own. A melee kill pleases the barbarian god, a spell annoys him.
- **Your god protects you** from the others. If another god is angrier than yours is pleased, yours can't help.
- **Two numbers:** *standing* (what the god thinks of you) and *points* (what the god may spend on you). A gift costs points, but not standing.
- **Help fits the need.** If you are badly hurt or poisoned, the god fixes that first. Gifts come only when you are safe.
- **Xom's whim:** he secretly copies another god's taste for a while, and drops a hint about which one.

### The rest

| Game | Best idea | Weak side |
|---|---|---|
| **Omega** | Gods have friends. Pray at Athena's altar as a follower of Odin, and she speaks up for you | Betrayal ruins the hero: it can cost half your Strength or all your spells |
| **ToME 2** | Yavanna hates it when you kill animals, which changes how you walk through a level | Some gods lose piety by themselves, so you do chores |
| **Desktop Dungeons** (a puzzle roguelike) | Piety is money: you pick and buy the boon you want. Switching needs 50 piety and costs half of it | Made for runs of 10 minutes |
| **Caves of Qud** | Shrines tell the history of the world, and that history is different in every game | Praying itself does almost nothing |

### What they agree on

1. **A god is a playstyle, not a bonus.** The good ones change what you do each turn.
2. **The vow is the interesting half.** Trog is loved *because* he forbids magic.
3. **One god at a time.** Choosing one means losing the others.
4. **Whatever gives piety, players will farm.** So it must come from things that run out.
5. **Anger needs an end.** Punishments that ruin the hero only make people restart.

## 2. What our game already has

- **Altars exist, but only as decoration:** the prop stands in cathedral floors, and there are set-pieces called `ash_shrine`, `altar_of_cinders` and `overgrown_altar`.
- **A vow exists:** the Paladin's oath. Poison breaks it, and Holy Ground fails for the rest of the floor.
- **Offerings are nearly free to build:** you can already destroy an item from the bag, and over 40% of the gear in a run is plain weapons and armour.
- **Monsters don't come back**, and floors stay as you left them. So piety from kills can't be farmed, as long as the dead that a Bone Priest raises, fallen Grave Twins and the guests at the Queen's funeral count only once.

**Rules of ours that a god must respect**

| Rule | What it means for gods |
|---|---|
| No pets | No angels, no orc followers, no undead army. A third of DCSS's gods fall away |
| Classes don't share tricks | No healing from blood, no striking back |
| Nothing that adds up all your gear | No Ashenzari |
| New buttons are fine, juggling is not | One button per god at most |
| Pact Halls and Vexil own **contracts** | A god asks for a way of life, not for a signature |
| Turns can be rewound and must replay exactly | Gods roll no hidden dice when you look at them. All luck comes from the seed |

## 3. Draft: how a god works

**One god, one vow, three gifts.**

1. **You find altars.** The *Hall of Faded Altars* lies on Dungeon 2, 3 or 4 and holds three altars, picked by the seed. After that, one single altar about every 5 floors. Nobody is forced to join.
2. **You read everything first.** The altar shows what the god likes, the vow and all three gifts. Nothing is hidden, unlike in NetHack.
3. **Deeds earn Favour.** Each god likes two things, and both run out: monsters don't come back, items are used up, and a floor is new only once.
4. **Favour fills three ranks**, and a rank is never lost by using a gift. (From POWDER: standing and spending are two numbers.) Using the Miracle again on the same floor costs twice as much each time. (From ADOM: repeats get dearer.)

| Rank | Reached about | You get |
|---|---|---|
| **Follower** | Dungeon 5 | A **Blessing**: always on |
| **Chosen** | Dungeon 11 | A **Miracle**: one button, paid with Favour |
| **Crowned** | Crypts 5 | A **Crown**: a change to the rules, and a line behind your title: "Grumbold the Warchief, Hand of Gorrum" |

5. **The vow is absolute.** The game warns you before you break it, so it never happens by accident.
6. **Breaking the vow** costs one rank, and the god is silent for the rest of the floor.
7. **Leaving** a god starts a **Grudge**. On each of the next 3 new floors, that god sends one trial that fits them. It is announced when you arrive. Survive all three and you are even.

**How strong?** All three gifts together should be worth about one boss perk and a half. A hero without a god must still be able to win.

**No decay.** Favour never falls by itself, so there are no chores.

## 4. Draft: nine gods

Each one should be a good reason to play a class differently. They are not one per class: every god should suit several.

| God | In one line | Vow |
|---|---|---|
| **Gorrum**, the Patient Anvil | Marry one weapon | Fight with no other |
| **Sister Hush** | Never be seen | No heavy armour or shields |
| **Veshka**, the Green Mother | Let them rot | Never cure yourself |
| **Aldren**, the Last Candle | Fight fair in the dark | Never strike the unaware |
| **Ozmund**, the Unfinished Sentence | Only magic | Never swing a weapon |
| **Hroth**, the Loud | The more, the better | Never leave a fight by the stairs |
| **Bram**, the Lost Traveller | See everything | Never go back up |
| **Tamsin**, Keeper of Yesterdays | Live with it | Never rewind |
| **Pim**, the Bored | Amuse him | None |

### Gorrum, the Patient Anvil

God of things made well. *"Bring me junk. I will show you what it wanted to be."*

- **Likes:** gear offered at his altars, more for better materials. Kills with your sworn weapon.
- **Vow:** you swear on one weapon. Fighting with any other breaks the vow.
- **Blessing:** the sworn weapon counts as enchanted one step higher.
- **Miracle, Hammerfall:** your next hit ignores Defense.
- **Crown:** the sworn weapon rises to the next material, once.
- **Grudge:** your weapon deals 20% less on that floor.
- **Why:** he gives the plain gear in every run a purpose, and turns "which weapon do I find?" into "which weapon do I marry?"

### Sister Hush

Goddess of closed doors. *She has never said anything. You are fairly sure she approves.*

- **Likes:** kills on enemies that never noticed you. Reaching the stairs of a new floor while no living enemy there is hunting you.
- **Vow:** no plate, no chainmail, no shields.
- **Blessing:** +10 Stealth.
- **Miracle, Hush:** for 5 turns nothing you do makes noise.
- **Crown:** enemies that lose sight of you forget you twice as fast.
- **Grudge:** your steps echo. Every enemy on that floor starts half awake.

### Veshka, the Green Mother

Goddess of everything that grows on something dead. *"Nothing is wasted, dear. Least of all you."*

- **Likes:** enemies that die of poison or bleeding. Bad potions offered or drunk.
- **Vow:** never cure yourself. No Potion of Purity, and poison and bleeding have to run out.
- **Blessing:** poison and bleeding that you cause last 2 turns longer.
- **Miracle, Bloom:** every poisoned enemy in sight is rooted for 2 turns.
- **Crown:** your own poison can't take your last health point.
- **Grudge:** the ground of that floor has patches of spores.
- **Refuses Paladins**, because their oath forbids poison.

### Aldren, the Last Candle

God of small lights in large dark places. *"It is enough. It was always enough."*

- **Likes:** destroyed undead. Beaten champions.
- **Vow:** never strike an enemy that hasn't noticed you.
- **Blessing:** healing from potions and rest is 25% stronger.
- **Miracle, Kindle:** ends poison, bleeding and fire on you, and enemies next to you are blinded for 2 turns.
- **Crown:** when you fall below a quarter of your health, Kindle happens by itself, once per floor.
- **Grudge:** you see 2 tiles less far on that floor.
- **Why:** very strong in the Crypts, and the opposite of Sister Hush.

### Ozmund, the Unfinished Sentence

God of magic who forgot the end of the first spell. *"And then the light... no. The light then... wait."*

- **Likes:** kills with spells. The first cast of every spell you learn.
- **Vow:** never swing a melee weapon. Staves, wands and orbs are fine.
- **Blessing:** a spell that kills gives back a third of its price, in mana or in health.
- **Miracle, Mumble:** your next spell costs nothing and can't fizzle.
- **Crown:** once per floor, a spell that kills can be cast again right away for free.
- **Grudge:** every spell on that floor has a 10% higher chance to fizzle.

### Hroth, the Loud

God of standing in the middle. *"ONLY FOUR? WAIT. I WILL CALL MORE."*

- **Likes:** kills while two or more enemies are next to you. Beating an enemy with more health than you have.
- **Vow:** never take the stairs while an enemy is hunting you. That costs you the stair dance.
- **Blessing:** +5% damage for each enemy next to you, up to 20%.
- **Miracle, Stand:** for 5 turns nothing can push, pull, root or stun you.
- **Crown:** every new floor holds one more Champion, and you know where it is. Champions always leave better gear.
- **Grudge:** he announces you. Every enemy near the stairs is awake when you arrive.

### Bram, the Lost Traveller

God of the way there. *"I know a shortcut. It takes a little longer."*

- **Likes:** floors explored to the last corner. Themed floors, themed areas and story rooms you walk into.
- **Vow:** never go back up to a floor you have left. Leaving a side branch is allowed.
- **Blessing:** you move 10% faster while no enemy sees you.
- **Miracle, Shortcut:** you step to any staircase you have already seen on this floor. Not in boss fights.
- **Crown:** each new floor shows you its themed area and its story rooms from the start.
- **Grudge:** the map of that floor forgets what you can't see.
- **Why:** the gentlest vow, so a good first god for new players.

### Tamsin, Keeper of Yesterdays

Goddess of everything that has already happened. *"You could take it back, love. But then it wouldn't be yours."*

- **Likes:** new floors reached with at least one Sand unspent. Beaten bosses.
- **Vow:** never rewind. That also means no Echo, so you give up the strongest tool in the game. Resting with a Sand is allowed.
- **Blessing:** Foresee shows 5 turns instead of 3.
- **Miracle, Borrowed Hour:** break one Sand and act twice as fast for 3 turns.
- **Crown:** a deadly blow breaks all your Sands instead of killing you. You need at least 2, and it doesn't work in boss fights, because death there stays final.
- **Grudge:** no Sands from that floor.
- **Why:** no other roguelike can have this god. She needs the strongest gifts of all nine, because her vow costs the most.

### Pim, the Bored

God of nothing in particular. *"Do something. No, not that. I've seen that."*

- **Likes:** his **whim**. Each new floor he asks for something odd, in plain words: "Kill three with thrown things." "No potions on this floor." "Fight something with nothing on your head."
- **Vow:** none. He wouldn't remember it.
- **Instead of ranks:** a fulfilled whim gives one random good thing. An ignored whim gives a harmless prank, and three ignored in a row give a mean one.
- **Leaving:** he doesn't notice.
- **Why:** he is our Xom, but fair, because you always know what he wants. He is also the joker for people who don't want a vow.

### The destroyed idols

You want idols that foreshadow the nine. If each god has one unmistakable sign, players recognise the altar later. A simple story could connect both: **Granth smashed the idols**, because they want to be the only god down here. An altar is an idol that Granth missed.

| God | What is left of the idol |
|---|---|
| Gorrum | A cracked anvil with one perfect nail on it |
| Hush | A veiled head with a finger where the lips would be |
| Veshka | A headless mother, moss growing out of the neck |
| Aldren | A stone hand holding a candle that still burns |
| Ozmund | A tablet that breaks off in the middle of a word |
| Hroth | A huge open mouth, everything else is gone |
| Bram | Only two boots, pointing in different directions |
| Tamsin | A woman holding half an hourglass, the sand frozen in the air |
| Pim | Undamaged. He is leaning on somebody else's pedestal |

### Story idea for the end

The altars in Granth's Lair are all dedicated to Granth. They built them themselves. Praying there does nothing, except that Granth thanks you.

## 5. Draft: gods and classes

**Paladin.** Their Holy Ground takes on the nature of their god. Without a god it works as it does today.

| God | Holy Ground also |
|---|---|
| Gorrum | gives you 15% more Defense |
| Hush | swallows all noise made on it |
| Aldren | heals you by 1 each turn |
| Ozmund | makes spells cast from it 15% cheaper |
| Hroth | gives 5% more damage for each enemy standing on it, up to 20% |
| Bram | can be placed anywhere in sight, not only around you |
| Tamsin | lasts 4 turns longer |
| Pim | does one random useful thing each time, and says which |

Veshka is missing because she refuses Paladins.

**Other classes** get nothing extra, but some pairs fit especially well or badly:

| Class | Natural | Surprising, but possible |
|---|---|---|
| Warrior | Gorrum, but Switch and its second weapon would break the vow | Aldren |
| Rogue | Hush, Veshka | Gorrum with one dagger |
| Berserker | Hroth | Tamsin |
| Monk | Hroth, Aldren | Hush. Gorrum needs an answer: can you swear on wraps? |
| Ranger | Hush, Bram | Gorrum with one bow |
| Alchemist | Veshka | Aldren |
| Blood Warlock, Elementalist | Ozmund | Hush |

## 6. How it would be built

- **Data:** `data/gods.json` and a frozen `GodTemplate` in `content/`. A new god is mostly data.
- **State:** a `FaithComponent` on the hero with god, Favour, rank and Grudge. It lives in the world, so Rewind and Foresee cover it like everything else.
- **Rules:** a new package `systems/faith/`, with one small class per kind of deed, vow and gift (Strategy). Blessings go through the `ModifierSystem`, like perks do.
- **Actions:** commands to join, offer, leave and use a Miracle.
- **Altars:** a new vault for the Hall, placed with its own random stream so that existing floors don't change.
- **Screen:** an altar window, a small Favour bar, and a "God" column on the character sheet.
- **Background threads:** none. Everything is tiny and belongs to a turn.

**Saves:** quick loading stores the whole state now, so the new component has to be added there too.

**Rewinding:** Favour, vows and joining are all undone by a rewind, as everything else is. Your Echo's kills count for your god, as they do for experience.

**Suggested order**

1. **The nine idols**, as soon as the names are settled.
2. The base system with **Gorrum, Hush and Tamsin**. They are very different from each other, so they test the system best.
3. The other six, two or three at a time, each with its Paladin effect.
4. The Grudge trials, once joining and vows feel right.

## 7. What we should not copy

- **Hidden numbers.** NetHack's prayer counter is a wiki question, not a decision.
- **Hoarding offerings for an altar**, as in ADOM. Gorrum takes gear, so his Favour needs a limit for each altar.
- **Piety that fades**, as in DCSS and ADOM. It turns faith into a chore.
- **A Paladin whose powers fail without a happy god**, as in ADOM. Ours should gain from a god, not depend on one.
- **Punishments that ruin the run**, as in Omega.
- **26 gods.** Nine that play differently are worth more.

## 8. Questions for Kemal

1. **Role:** should a god be a *second identity with a vow*, as drafted? Or something lighter, such as a shrine with a one-time blessing?
2. **Vows:** absolute with a warning, as drafted? Or softer, where each breach only costs Favour?
3. **The nine gods:** which stay, which go, and do the names fit? Or did you want one god for each of the nine classes? *Suggestion: not tied to classes, because "which god?" is only a real choice if several fit.*
4. **Paladin:** start without a god like everyone else (drafted), or start the run with one already chosen?
5. **Gorrum and the Warrior:** may a Warrior swear on both weapons of the Switch? *Suggestion: yes, otherwise the best pair on paper doesn't work.*
6. **Granth and the idols:** did Granth smash them?

## Sources

- DCSS 0.34.1, source: `religion.cc`, `god-conduct.cc`, `god-wrath.cc`, `dat/descript/gods.txt`, `docs/develop/god_creation.txt` ([project](https://github.com/crawl/crawl))
- SLASH'EM 0.0.7E7F3, source: `pray.c`, `u_init.c`. On NetHack: [Pray](https://www.nethackwiki.com/wiki/Pray), [Altar](https://nethackwiki.com/wiki/Altar)
- POWDER 118, source: `piety.cpp`, `source.txt`
- Omega 0.90, source: `priest.c`
- ADOM: [Improved Guidebook](https://lukems.github.io/Single-file-Improved-Adom-Guidebook/), sections 0.2.2 to 0.2.5
- ToME 2, by search summary: [god spoiler](https://forums.te4.org/viewtopic.php?f=10&t=42507)
- Desktop Dungeons, by search summary: [Gods](https://qcfdesign.com/wiki/DesktopDungeons/index.php?title=Gods)
- Caves of Qud, by search summary: [Sultan shrine](https://wiki.cavesofqud.com/wiki/Sultan_shrine)
