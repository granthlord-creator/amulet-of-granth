# Gods in other roguelikes, and what they could be in ours

Written on 2026-12-28. Nothing here is built.

**Decided by Kemal earlier:** the game gets a God system, and Paladins get boosted effects from their god (see [TO_ADD.md](TO_ADD.md)). Everything in sections 3 to 7 is a *proposal*, and every number is a first guess.

**How sure this is:** the facts about DCSS, POWDER, SLASH'EM and Omega come from reading their source code. SLASH'EM is built on NetHack 3.4.3 and stands in for it here. The facts about ADOM, ToME 2, Desktop Dungeons and Caves of Qud come from search summaries of wikis and forums, because the pages themselves could not be opened. Treat those as less certain.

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

- Piety comes mostly from **sacrifices** on altars, including live monsters lured onto them.
- Enough piety earns a **pre-crowning** gift. Later comes **crowning**, with an artifact.
- **Weak side:** players stand next to an altar and sacrifice whatever walks in, because waiting pays.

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
- **Monsters don't come back**, and floors stay as you left them. So piety from kills can't be farmed, as long as the dead that a Bone Priest raises and the guests at the Queen's funeral count only once.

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
3. **Deeds earn Favour.** Each god likes two things, and both run out: monsters don't come back, items are used up.
4. **Favour fills three ranks**, and a rank is never lost by using a gift. (From POWDER: standing and spending are two numbers.)

| Rank | Reached about | You get |
|---|---|---|
| **Follower** | Dungeon 5 | A **Blessing**: always on |
| **Chosen** | Dungeon 11 | A **Miracle**: one button, paid with Favour |
| **Crowned** | Crypts 5 | A **Crown**: a change to the rules, and a title |

5. **The vow is absolute.** The game warns you before you break it, so it never happens by accident.
6. **Breaking the vow** costs one rank, and the god is silent for the rest of the floor.
7. **Leaving** a god starts a **Grudge**. On each of the next 3 new floors, that god sends one trial that fits them. It is announced when you arrive. Survive all three and you are even.

**How strong?** All three gifts together should be worth about one boss perk and a half. A hero without a god must still be able to win.

**No decay.** Favour never falls by itself, so there are no chores.

## 4. Draft: six gods

Each one should be a good reason to play a class differently.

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

### Pim, the Bored

God of nothing in particular. *"Do something. No, not that. I've seen that."*

- **Likes:** his **whim**. Each new floor he asks for something odd, in plain words: "Kill three with thrown things." "No potions on this floor." "Fight something with nothing on your head."
- **Vow:** none. He wouldn't remember it.
- **Instead of ranks:** a fulfilled whim gives one random good thing. An ignored whim gives a harmless prank, and three ignored in a row give a mean one.
- **Leaving:** he doesn't notice.
- **Why:** he is our Xom, but fair, because you always know what he wants. He is also the joker for people who don't want a vow.

### Later: a god of time

The most fitting god for this game: she gives great power, and her vow is **never to rewind**. It has to wait, because you want to rebuild the time mechanic first.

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
| Pim | does one random useful thing each time, and says which |

**Other classes** get nothing extra, but some pairs fit especially well or badly:

| Class | Natural | Surprising, but possible |
|---|---|---|
| Warrior | Gorrum, but Switch and its second weapon would break the vow | Aldren |
| Rogue | Hush, Veshka | Gorrum with one dagger |
| Berserker | Gorrum | Pim |
| Monk | Aldren | Hush. Gorrum needs an answer: can you swear on wraps? |
| Ranger | Hush | Gorrum with one bow |
| Alchemist | Veshka | Aldren |
| Blood Warlock, Elementalist | Ozmund | Hush |

## 6. How it would be built

- **Data:** `data/gods.json` and a frozen `GodTemplate` in `content/`. A new god is mostly data.
- **State:** a `FaithComponent` on the hero with god, Favour, rank and Grudge. It lives in the world, so rewind, peek and saves work without extra code.
- **Rules:** a new package `systems/faith/`, with one small class per kind of deed, vow and gift (Strategy). Blessings go through the `ModifierSystem`, like perks do.
- **Actions:** commands to join, offer, leave and use a Miracle.
- **Altars:** a new vault for the Hall, placed with its own random stream so that existing floors don't change.
- **Screen:** an altar window, a small Favour bar, and a "God" column on the character sheet.
- **Background threads:** none. Everything is tiny and belongs to a turn.

**Rewinding:** Favour, vows and joining are all undone by a rewind, as everything else is. Your Echo's kills count for your god, as they do for experience.

**Suggested order**

1. The base system with **Gorrum, Hush and Pim**. They are the most different from each other, so they test the system best.
2. The Paladin's Holy Ground.
3. Aldren, Veshka and Ozmund.
4. The Grudge trials, once joining and vows feel right.

## 7. What we should not copy

- **Hidden numbers.** NetHack's prayer counter is a wiki question, not a decision.
- **Standing at an altar for piety**, as in ADOM.
- **Piety that fades.** It turns faith into a chore.
- **Punishments that ruin the run**, as in Omega.
- **26 gods.** Six that play differently are worth more.

## 8. Questions for Kemal

1. **Role:** should a god be a *second identity with a vow*, as drafted? Or something lighter, such as a shrine with a one-time blessing?
2. **Vows:** absolute with a warning, as drafted? Or softer, where each breach only costs Favour?
3. **The six gods:** which stay, which go, and do the names fit?
4. **Paladin:** start without a god like everyone else (drafted), or start the run with one already chosen?
5. **Gorrum and the Warrior:** may a Warrior swear on both weapons of the Switch? *Suggestion: yes, otherwise the best pair on paper doesn't work.*

## Sources

- DCSS 0.34.1, source: `religion.cc`, `god-conduct.cc`, `god-wrath.cc`, `dat/descript/gods.txt`, `docs/develop/god_creation.txt` ([project](https://github.com/crawl/crawl))
- SLASH'EM 0.0.7E7F3, source: `pray.c`, `u_init.c`. On NetHack: [Pray](https://www.nethackwiki.com/wiki/Pray), [Altar](https://nethackwiki.com/wiki/Altar)
- POWDER 118, source: `piety.cpp`, `source.txt`
- Omega 0.90, source: `priest.c`
- ADOM, by search summary: [Altars](https://ancardia.fandom.com/wiki/Altars), [Piety](https://ancardia.fandom.com/wiki/Piety), [Improved Guidebook](https://lukems.github.io/Single-file-Improved-Adom-Guidebook/)
- ToME 2, by search summary: [god spoiler](https://forums.te4.org/viewtopic.php?f=10&t=42507)
- Desktop Dungeons, by search summary: [Gods](https://qcfdesign.com/wiki/DesktopDungeons/index.php?title=Gods)
- Caves of Qud, by search summary: [Sultan shrine](https://wiki.cavesofqud.com/wiki/Sultan_shrine)
