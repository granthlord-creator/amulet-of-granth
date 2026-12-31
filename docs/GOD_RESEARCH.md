# Gods in other roguelikes, and what they could be in ours

Written on 2026-12-28. Nothing here is built. Our own gods are in [GOD_DESIGN.md](GOD_DESIGN.md). It replaces the first draft that used to stand here, with vows and three ranks.

**Decided by Kemal earlier:** the game gets **nine gods**, and destroyed idols foreshadow them (see [TO_ADD.md](TO_ADD.md)).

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

## 3. What we should not copy

- **Hidden numbers.** NetHack's prayer counter is a wiki question, not a decision.
- **Hoarding offerings for an altar**, as in ADOM.
- **Piety that fades**, as in DCSS and ADOM. It turns faith into a chore.
- **A Paladin whose powers fail without a happy god**, as in ADOM. Ours should gain from a god, not depend on one.
- **Punishments that ruin the run**, as in Omega.
- **26 gods.** Nine that play differently are worth more.

## Sources

- DCSS 0.34.1, source: `religion.cc`, `god-conduct.cc`, `god-wrath.cc`, `dat/descript/gods.txt`, `docs/develop/god_creation.txt` ([project](https://github.com/crawl/crawl))
- SLASH'EM 0.0.7E7F3, source: `pray.c`, `u_init.c`. On NetHack: [Pray](https://www.nethackwiki.com/wiki/Pray), [Altar](https://nethackwiki.com/wiki/Altar)
- POWDER 118, source: `piety.cpp`, `source.txt`
- Omega 0.90, source: `priest.c`
- ADOM: [Improved Guidebook](https://lukems.github.io/Single-file-Improved-Adom-Guidebook/), sections 0.2.2 to 0.2.5
- ToME 2, by search summary: [god spoiler](https://forums.te4.org/viewtopic.php?f=10&t=42507)
- Desktop Dungeons, by search summary: [Gods](https://qcfdesign.com/wiki/DesktopDungeons/index.php?title=Gods)
- Caves of Qud, by search summary: [Sultan shrine](https://wiki.cavesofqud.com/wiki/Sultan_shrine)
