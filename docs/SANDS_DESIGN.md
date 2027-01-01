# The Sands rework

Designed with Kemal on 28 December 2026. Everything here is **built**: the rewind, the four rules, the class Echoes and their rewards at levels 8 and 18. Only the third reward at level 37 waits. All numbers are first guesses to playtest.

## Two kinds of Sands (built 29 December 2026)

Kemal kept saving his Sands for rests and forgot the rewind. A sure full heal always beat a rewind at the same price, so the two no longer share one.

| | Time Sands | Dream Sands |
|---|---|---|
| Pay for | Rewinding | Resting |
| At the start | 3 | 1 |
| Each new floor | +2 | +1 |
| Maximum | 3, more with gear | 2 |
| Color | Gold | Violet |

- Rewinding past a rest gives its Dream Sand back. The Sandthief only steals Time Sands.
- **The reminder:** when others take a quarter of your full health in one turn and you can rewind, the Rewind button pulses and a notice names the key. It lasts until your next turn. Health spent on blood magic doesn't count. The settings can switch it off.

Everywhere below, "Sand" means a Time Sand.

## Rewinding (built)

- One Sand takes back up to 3 turns, one per press of R. Sand swirls around the screen, and three grains above the hero show what is left.
- The next action that takes time ends the rewind and releases the Echo. Unused turns are lost.
- Holding R uses up the open Sand, but never breaks another one.

## The four rules (built)

1. Each new floor gives 2 Sands, up to the maximum of 3, and only once. Rewinding the stairs doesn't earn them again.
2. A boss fight allows one Sand, and never goes back to before the fight. Afterwards, the fight can't be taken back. Death in a boss fight stays final, also for Merciful heroes.
3. Peek shows 3 turns, however many Sands you hold. It is still hidden in boss fights.
4. The Blood Warlock's burst really heals, although blood otherwise only pays back debt.

A Merciful hero goes back 3 turns per Sand.

## Class Echoes (built)

| Class | Echo |
|---|---|
| **Warrior: Already Dead** | The toughest enemy you killed in the erased turns is doomed. The Echo hunts it and kills it for certain, on the same turn as before, even if it moved. In its other turns it repeats your moves at half strength. If the Echo dies first, the kill is lost |
| **Rogue: Fall Guy** | You click where the Echo goes. Every enemy that saw you follows it, and it fights whatever reaches it for 5 turns. You are hidden for 3 turns, or until you attack, so the first stab is a backstab |
| **Berserker** | Your health comes back, but for 5 turns Fury still counts the wounds you erased |
| **Paladin: Pilgrimage** | The Echo walks from where you land to where you pressed R, one step a turn, and 3x3 Holy Ground walks with it. Then it kneels and the ground stays. It lasts 5 turns, or longer if the way is longer. Enemies ignore it and can't hurt it. See below |
| **Monk: Thousand Fists** | One copy for each turn rewound, up to 3. Each jumps to a different enemy, lands a flurry worth one full punch and kicks it to the same spot. They crash, take damage again and lose a turn. Against a lone boss, all copies hit it, without the kick |
| **Ranger: Arrows from Tomorrow** | The Echo fires four homing arrows at four different enemies on its first turn and fades. Each is a full shot with your own bow and the full +50% distance bonus. They never miss. They also find enemies you saw in the erased turns, even around corners. Your falcon's target comes first, then the nearest. A lone enemy gets one arrow |
| **Alchemist: Living Flask** | The Echo is a bottle, and the erased turns are the recipe. See below |
| **Blood Warlock** | The Echo bursts when it fades or dies, hurting enemies within 2 tiles and healing you for half the damage |
| **Elementalist: Fusion** | On its last turn, or on the spot when it dies, the Echo casts the fusion spell of your two elements at half strength. Shields and speed go to you. If you take the stairs, the spell is lost |

**Pilgrimage.** It is a second Holy Ground, so your own still works. Where the two overlap, enemies burn twice, but you still take only 25% less damage. Your talents work on it:

| Talent | On the pilgrimage |
|---|---|
| Wide Blessing | The ground is 5x5 |
| Faithful Shield | Raising Aegis on it starts its turns again |
| Lay on Hands | Heals 40% on it, as usual |
| Chains of Light | Chained enemies are dragged along |
| Shield of Faith | Arrows and spells can't enter it |
| Crusade | After the arrival, the Echo follows you. The ground burns at full strength |
| Sanctuary | After the arrival, the ground stays until you leave it. It stops burning after its normal time |

Its first version, a beam between you and the Echo, was useless: in melee there was hardly any beam, and archers never stood in it. The Ranger's first version only repeated your shots, so it did nothing when you hadn't fired.

**Living Flask.** Each erased turn adds an ingredient. The flask walks to the nearest enemies and bursts over 5x5 tiles for one full bomb's damage plus the mix. It never hurts you. It bursts when it is broken, when its time runs out, or when you throw a bomb at it. A potion poured into that bomb joins the mix.

| You did | Ingredient | Effect of each |
|---|---|---|
| Hit something | Acid | No Defense for 2 turns |
| Moved | Tar | Slowed for 2 turns |
| Threw a bomb or cast a spell | Fire | +50% damage |
| Anything else | Stone | Can't act for 1 turn, at most 1 for bosses |

## How they look (built)

Kemal's idea: every Echo is golden sand mixed with the theme of its class. The Echo itself, its steps, its great moment and its end all use the same two halves.

| Class | Mixed into the gold | Great moment |
|---|---|---|
| Warrior | Bright steel | A cross of one steel cut and one golden cut |
| Rogue | Violet shadow | Smoke closes around you, and gold dust trickles out |
| Berserker | Red embers | A red wave with a golden one behind it |
| Paladin | White light | The blessed ground glides along, and light rises where the Echo kneels |
| Monk | Jade spirit light | Every copy flashes, then the crash sends out a wave |
| Ranger | Green leaves | Four trails of leaves and sand fly off in different directions |
| Alchemist | The color of the mixture | The flask bursts in the color of its last ingredient |
| Blood Warlock | Blood | A burst of gold-specked blood |
| Elementalist | Your two elements | Both elements circle a heart of gold |

## Small decisions made while building

- A turn of the Echo is a normal turn of 100 time. A fast hero therefore gets a few more actions out of "5 turns".
- The Rogue is asked for a tile right after the rewind. Esc lets the Echo choose, and then it runs as far away as it can. R still rewinds further.
- When the Fall Guy ends and you are still hidden, your hunters lose your trail. Bosses don't.
- The Ranger's Echo draws a bow from the second set or the pack when you hold something else. Without arrows it uses plain ones. The volley is always free.
- A homing arrow passes everyone but its target.
- A broken oath takes the light from the pilgrimage too.
- The Elementalist's fusion uses the first two elements you picked, and Primer leaves the first one as the mark.
- Enemies too heavy to throw are hit by the Monk's copies, but not kicked.
- Killing a boss ends its fight and seals the time before it, so the Warrior can't doom a boss.

## Level-up rewards (built)

Two new choices, each 1 of 2, between the ones that exist: **level 8** and **level 18**. The level 8 choice makes the Echo easier to use, and the level 18 choice changes what it can do. A third one, at level 37, can wait until the levels from 25 on are built.

| Class | Level 8, A | Level 8, B |
|---|---|---|
| Warrior | **Dead Man Walking:** the doomed enemy deals half damage until the Echo reaches it | **Swift Fate:** the kill comes on the Echo's first turn |
| Rogue | **Loud Mouth:** enemies that never saw you follow the Echo too | **Loaded Sleeves:** the Echo throws a Kunai at a chaser each turn |
| Berserker | **Still Bleeding:** 8 turns instead of 5 | **Shared Rage:** the Echo hits at full strength |
| Paladin | **Long Road:** the pilgrimage lasts 8 turns | **Alms:** you heal 3% of your health for each turn you end on its ground |
| Monk | **Fourth Shadow:** one more copy, up to 4 | **Open Palm:** you choose where the enemies are kicked to |
| Ranger | **Full Quiver:** six arrows instead of four | **Barbed Arrows:** each arrow pins its target for 1 turn |
| Alchemist | **Double Dose:** the last ingredient counts twice | **Dripping Flask:** it leaves a trail of its first ingredient |
| Blood Warlock | **Blood Rain:** the burst reaches 3 tiles | **Open Veins:** enemies that survive the burst are cursed |
| Elementalist | **Primer:** the fusion marks everyone it hits | **Quick Fusion:** it is cast on the Echo's first turn |

| Class | Level 18, A | Level 18, B |
|---|---|---|
| Warrior | **Two Graves:** the two toughest enemies are doomed | **Stand-In:** after its kill, the Echo fights on for 3 turns |
| Rogue | **Long Con:** you stay hidden as long as the Echo lives, or until you attack | **Last Laugh:** when the Echo falls, everyone who hit it is poisoned |
| Berserker | **Every Scar:** all damage from the erased turns adds up, instead of your health at the end | **Roar Through Time:** as the rewind ends, everyone next to you is thrown back 2 tiles and loses a turn |
| Paladin | **Make Way:** enemies in front of the walking Echo are thrown aside and lose a turn. Bosses, Trolls and Ogres only lose the turn | **Journey's End:** on arrival, light bursts over the whole ground for three turns of burn |
| Monk | **Collapse:** the crash also hurts everyone next to it | **Last Shadow:** one copy stays for 3 turns and fights beside you |
| Ranger | **Second Volley:** the Echo fires again on its next turn | **One Mark:** all arrows hit one enemy, your falcon's target or else the toughest. The first deals full damage, each one after it half |
| Alchemist | **Grand Recipe:** three different ingredients double the damage | **Pure Batch:** three equal ingredients make it burst twice |
| Blood Warlock | **Feast:** the burst heals you for all of its damage | **Blood Twin:** the burst also sets off Blood Harvest, without ending your curses |
| Elementalist | **Twice Fused:** the fusion is cast a second time a turn later | **True Fusion:** the fusion hits at full strength |
