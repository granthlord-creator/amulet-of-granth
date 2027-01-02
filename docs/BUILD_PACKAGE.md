# The build package

First draft, written on 2027-01-02. **Built:** the gear of Champions (section 4). Everything else waits for Kemal. It covers Grumhold's perk, the first Uniques and a small push towards gear that fits together.

- **Decided** means Kemal decided it earlier, and this draft only uses it.
- Everything else is a *proposal*, and all numbers are first guesses.

## 1. The problem

Kemal, on 2027-01-02: the gameplay loop is great and fluid, but loot diversity and build options don't convince yet.

Counted in 177 generated Dungeons, floors 1 to 14, human heroes of all nine classes, with the newest code:

| Per run, without shops | By floor 5 | By floor 10 | By floor 14 |
|---|---|---|---|
| Awakened pieces that suit your class | 1.8 | 4.5 | 6.7 |
| Runs in which two of them belong together | 2% | 8% | **16%** |

With everything the shops hold, it is 37% by floor 14, but nobody can afford everything.

"Belong together" means one of 13 pairs in different slots, such as Venomous and Festering, or Answering and Ringing. Claude picked the pairs. Abilities and weapon habits set things up too, so the true numbers are higher. What matters is how they change in section 4.

**In short:** there are enough traits. They don't meet often enough, and nothing big arrives to build around.

**What gods already do:** a god gives a passive, two powers, a relic and a last gift. That is a strong layer, but it follows how you *play*, not what you *wear*, and the relic comes at 60 Favour, usually in the Crypts. This package fills the other half and copies none of it.

## 2. Grumhold's perk

**Decided:** main bosses offer 3 perks and you keep one. Only perks with real impact. Humans see 4.

Only Grumhold gets one now. Beating Ossaria ends the run today, so her perk waits for the Sewer.

### What he offers

*Proposal:* not three random perks, but one of each kind, so the offer always speaks to the hero you have become.

| Card | Comes from |
|---|---|
| **Who you are** | Your class, your race, or the secret pair of both |
| **What you wear** | Perks that need something you wear right now |
| **Something else** | The open list |

A Human's fourth card is a second one from the open list. If nothing fits a card, it also comes from the open list.

### What you wear

| Perk | You need | Effect |
|---|---|---|
| **Old Habits** | A weapon with a habit | The habit of every weapon you hold works as if it were +3 |
| **Soothing Voice** | A difficult item | The difficult item you put on last has no price |
| **Open Wounds** | A weapon | Your weapon crits make the enemy bleed |
| **Shield Master** | A shield | Block 15% more often, and your shield can block enemy spells |
| **Elemental Attunement** | An elemental weapon, staff, wand or orb | Spells, abilities and elemental gear deal 25% more (was 15%) |

- **Old Habits** frees you to change weapons, because a new one needs no scrolls first.
- **Soothing Voice** turns a Jealous sword or Heavy-hearted plate into a reason to build. 1 in 4 Awakened items is difficult, so many heroes carry one by then.
- **Open Wounds** feeds Festering, and Veshka likes it.

### Something else

| Perk | Effect |
|---|---|
| **Giant Slayer** | 50% more damage to anything with more health than you |
| **Glass Soul** | 40% more damage, but 25% less health |
| **Patient Hunter** | After you wait a turn, your next weapon hit is a sure crit |
| **Killing Pace** | After a kill, your next attack takes no time |
| **Last Drop** | Your spells deal 40% more while you have less than half of your mana. For a Blood Warlock: less than half of your health |
| **Toughness** | 25% more health (was 15%) |

### Who you are

| Class | Perk |
|---|---|
| Warrior | *New:* **Long Brace:** Brace lasts 8 turns instead of 5 |
| Rogue | **Assassin:** backstabs deal 4x instead of 3x |
| Berserker | **Unstoppable:** Fury grows 50% faster |
| Paladin | **Zealot:** 25% more damage to undead and cultists |
| Ranger | **Sharpshooter:** long shots deal another 3% for each tile past 3 |
| Monk | **Iron Fist:** fists hit 5 harder (was 3) |
| Alchemist | **Potent Brews:** potions 40% stronger, bombs hit 5 harder (was 25% and 3) |
| Blood Warlock | **Crimson Pact:** spells cost 30% less blood, and 2% lifesteal |
| Elementalist | *New:* **Lasting Mark:** the first reaction on each enemy doesn't use up the mark |

Races keep Mountain Heart, Infernal Core, Blood Frenzy, Night Hunger, Bull Rush and Lucky Charm. The secret race and class pairs stay too, and always take this card.

### Changed from the list in BRANCH_DESIGN.md

| Perk | Why |
|---|---|
| **Second Wind** is out | Ulla's last gift and the Orc's Relentless already do it |
| **Echoing Magic** is out | Ozmund's Footnote repeats spells, and Resonant counts every third one. Last Drop takes its place |
| **Momentum** is now Killing Pace | Minotaurs already have a power called Momentum |
| **Glass Soul** is smaller | It was 60% and 30%. The Reckless ring gives 20% and can be worn on top |

## 3. The first Uniques

**Decided:** one effect that breaks a rule, in one sentence. No resistances. Heartseeker, Horned Helm, Ashbringer and Windrunner return with stronger effects, each in a hard, optional treasure room on the main line.

Those four only serve heroes with bows, heavy helmets or a Greataxe. *Proposal:* three more, so that **every class can use at least one**.

| Unique | Base | Effect | For |
|---|---|---|---|
| **Heartseeker** | Longbow | Its arrows find any enemy in reach that you have already hit, even around a corner | Ranger |
| **Windrunner** | Shortbow | Every step also shoots at the nearest enemy, for half damage | Ranger, Rogue |
| **Warden's Horned Helm** | Helm | Enemies next to you can't step away. Bosses can | Warrior, Paladin, Berserker |
| **Ashbringer** | Greataxe, Fiery | Hitting a burning enemy sets everyone next to it on fire | Warrior, Berserker |
| *New:* **Borrowed Face** | Dagger | After you kill someone who never noticed you, you look like them for 5 turns. Nobody minds you until you attack | Rogue, Alchemist |
| *New:* **The Blind Man's Staff** | Staff | You can aim spells at any explored tile in reach, even through walls | Elementalist, Blood Warlock, Alchemist |
| *New:* **Pilgrim's Rope** | Wraps | An enemy you throw drags everyone next to it along | Monk |

### Where you find them

- **One Unique room in every run,** on a random floor from Dungeon 8 to 13. You can see what lies there before you fight for it.
- **Hard and optional:** a Champion with an escort, in a dead end. Walking past costs you nothing.
- **The Unique suits your class** in 2 of 3 runs. In the others it is any of the seven, as a temptation to change your plans.
- It uses the best material that is normal for that floor, and it can't be enchanted past +3 or transferred.

### Zany finds

**Decided:** seven goofy items, together 0.1% of random gear. A Dungeon holds about 74 pieces, so about 1 run in 14 sees one. *Proposal:* they come after this package, because each needs rules of its own.

## 4. Gear that fits together

**Approved and built on 2027-01-02,** with rules 1 and 2. The pairs are in `src/aog/data/trait_pairs.json` and in the game guide.

**Measured with the finished rules:** a simple hero walked 59 Dungeons twice, with the old and the new rules, and put on Awakened gear it found.

| Heroes *wearing* a matching pair | By floor 5 | By floor 10 | By floor 14 |
|---|---|---|---|
| Old rules | 0% | 7% | 14% |
| New rules | 24% | 59% | 76% |

They found 9.0 suitable Awakened pieces instead of 6.8 by floor 14. That is a little more than the estimate below, which was made before building.

**The limit:** all floors of a branch are made when you enter it. Gear on the ground can't know what you will wear, but what a **Champion** drops is rolled when it dies. A Dungeon has about 12 Champions, so that is where the push belongs.

*Proposal:* two rules for the gear of Champions.

1. **3 in 4 Champions drop something that suits your class.**
2. **If it is Awakened, half of the time its trait is a partner** of something you have.

No menu, no extra click, and nothing to read.

| Runs with a matching pair | By floor 5 | By floor 10 | By floor 14 | Suitable Awakened pieces by floor 14 |
|---|---|---|---|---|
| Today | 2% | 8% | 16% | 6.7 |
| Rule 1 only | 4% | 15% | 27% | 8.5 |
| **Rules 1 and 2** | **17%** | **47%** | **69%** | **8.1** |
| Both, and more Awakened Champions' gear | 31% | 71% | 84% | 11.3 |

**Recommended: rules 1 and 2.** You find about one more good piece per run, so heroes hardly get stronger, but four times as many runs get a pair. The last row gives much more loot, which is power and not variety.

In the test, "something you have" was every suitable Awakened piece found so far. In the game it would be what you wear, so expect a little less.

**Monks:** Kemal decided that a Monk without good wraps may lose the run. In the test, rules 1 and 2 raised their wraps that are more than plain from 0.9 to 1.1 per run, so that risk stays.

## 5. What needs care

- **Power:** a perk, a Unique and a god together are a lot. Ossaria should be tested against a hero who has all three.
- **Giant Slayer** mostly counts against big enemies and bosses, because few ordinary Dungeon monsters have more than 46 health. Against bosses it may be too good.
- **Minotaurs** can't wear the Horned Helm, like any other helmet.
- **Killing Pace** grows with crowds, and the Crypts have more than twice as many kills per floor.
- **The Blind Man's Staff** can kill sleepers through a wall. If that is too safe, the spell should wake everyone near its target.
- **Windrunner** uses up arrows with every step, so it must be easy to hold back.
- **Crypts heroes** in the title menu start after Grumhold, so they need a perk too.
- **Old saves** can't be continued after this.

## 6. Building order

Each step can be played by itself.

1. **Champion gear** (section 4). **Done.**
2. **Grumhold's perk.** The window to choose a perk exists. The offer and the new perks don't.
3. **The Unique room** with the four returning Uniques.
4. **The three new Uniques.**
5. Fight tests, the game guide and the changelog.

## 7. Questions for Kemal

1. **Perk offer:** one card of each kind, or three random ones?
2. ~~Champion gear: rules 1 and 2 as recommended?~~ **Yes, built.**
3. **Unique room:** one in every run, or rarer?
4. **Which perks or Uniques don't you like?** Strike them, and they go.
