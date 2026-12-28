# Class progression

How every class grows from level 1 to 40. Designed with Kemal on 2026-12-26, one class at a time. All nine classes are **approved**. **The hotbar, the icons and all nine classes up to level 20 are built. Everything from level 25 on is not.**

What each class can do at level 1 is in [CLASS_DESIGN.md](CLASS_DESIGN.md). This file adds what comes after, plus two new classes: the Elementalist and the Ranger.

All numbers are first guesses and need testing in fights.

**Luck is part of the game.** A run with bad loot may end, and that is fine. Classes don't get safe gear to make up for it. They get choices and tricks that help a clever player through a bad run.

## The problem

A class gives 2-3 abilities at the start and then nothing for 45 floors. After a while, the items make the hero and the class hardly matters. A class should be worth picking for what you *become*.

## The levels

| Level | Roughly where | You get |
|---|---|---|
| 1 | Dungeon 1 | The starting kit |
| 5 | Early Dungeon | **New ability**, pick 1 of 2 |
| 8 | Middle of the Dungeon | Upgrade for your Echo, pick 1 of 2. See [SANDS_DESIGN.md](SANDS_DESIGN.md) |
| 10 | Late Dungeon | Upgrade for a starting ability, pick 1 of 2 |
| 15 | Around Grumhold | **New ability**, pick 1 of 2 |
| 18 | Middle of the Crypts | Second upgrade for your Echo, pick 1 of 2 |
| 20 | Late Crypts | A change to the core rule of the class, pick 1 of 2 |
| **25** | **Sewer 4** | **Ultimate**, the same for everyone in the class |
| 28 | Late Sewer | ★ **Master ability**, pick 1 of 2 |
| 31 | Middle of the Depths | ★ **Limit Break:** removes a limit the class has had since level 1 |
| 34 | Early Granth's Lair | ★ **Final form** of the ultimate, pick 1 of 2 |
| 40 | Side branches only | ★ **Legend:** take one option you passed up, except the level 20 one |

- After the ultimate, rewards come every 3 levels instead of 5, so the end of the game speeds up.
- The level 20 options are left out of Legend because they can contradict each other.
- Legend rewards clearing side branches. Nobody needs it to beat Granth.

### Experience

**Approved and built.** This is the plan for someone who clears the main floors:

| After | Dungeon (15) | Crypts (25) | Sewer (35) | Depths (40) | Granth's Lair (45) |
|---|---|---|---|---|---|
| Level | 15 | 22 | 29 | 33 | 36 |

The cap is 40, and only side branches bring you there. The curve is one formula all the way up: 9 x Level^1.6 for the next level. In a test, clearing the first 25 floors gave level 21 to 22. The floors after that don't exist yet, so their monsters have to give enough experience to match the table.

## Rules for every class

These came up while designing, and new ideas should follow them too.

1. **New buttons are fine, juggling is not.** The best way to play should never need several presses in one turn.
2. **Nothing that adds up all your gear.** Effects that stack several weapons or every potion can't be balanced, because every new item could break them.
3. **An ultimate is one idea.** Not two effects glued together.
4. **Every ability has an obvious purpose.** If it needs an explanation of why you would press it, it goes.
5. **No pets.** A companion is a whole second character to balance.
6. **Classes don't share tricks.** Striking back belongs to the Warrior, turning attacks away to the Monk, healing from blood to the Vampire.

## Numbers for every class

1. **Damage is a percentage of your normal hit,** so it grows with your weapon. Spells, bombs and other Intelligence powers keep their own formula.
2. **Recharge depends on what the ability is for:**

| Kind | Recharge | Examples |
|---|---|---|
| Used all the time | 4-6 turns | Switch 4, Cleave 5, Throw 6 |
| A strong move | 8-12 | Bomb 10 |
| Decides a fight | 20-30 | Brace 20, Aegis 25, Rampage 30 |
| Ultimate | 60 | About once per big fight |

The numbers of all nine classes are **approved**. They are first guesses and still need testing in fights. An ability without a row in its class's number table already has its numbers in the text.

## Warrior: the Weapon Master

**Protect this:** everyone else picks one way to fight. The Warrior brings two and changes between them. Only the weapons in your hands ever count.

| Level | A | B |
|---|---|---|
| 1 | Cleave / Shield Bash, Brace, Switch | |
| 5 | **Weapon Throw:** hurl your weapon up to 5 tiles and draw your other set at once. Walk over it to get it back | **Lunge:** cross up to 3 tiles and strike |
| 10 | **Rhythm:** Cleave or Shield Bash readies Switch | **Sunder:** Cleave and Shield Bash break armour for a few turns |
| 15 | **Execute:** a huge hit on an enemy below a third of its health. A kill readies your other abilities | **Disarm:** for a few turns the enemy hits weakly and can't shoot |
| 20 | **Zwerchhau** (Kemal's idea): part of Brace. For the first 4 of its 5 turns, you hit back every enemy that hits you in melee | **Follow-Up:** after a switch, your first *two* hits deal 50% more, instead of one |
| 25 | **Meisterhau:** for 6 turns, every normal attack hits everyone next to you and deals 50% more | |
| 28 | **Blade Storm:** move 4 tiles and hit everything you pass | **Duel:** you and one enemy can only hurt each other for a few turns |
| 31 | **Limit Break:** Shield Bash moves anything, and Cleave reaches 2 tiles | |
| 34 | **Unending:** each kill adds a turn to Meisterhau, up to 10 in total | **Final Cut:** the last attack of Meisterhau deals 300% damage |

| Ability | Recharge | Numbers |
|---|---|---|
| Weapon Throw | 8 | 150% damage, 5 tiles. Picking the weapon up is free |
| Lunge | 8 | 125% damage, up to 3 tiles |
| Sunder | - | Halves Defense for 4 turns |
| Execute | 10 | 250% damage below a third of health |
| Disarm | 12 | Half damage and no shooting for 5 turns, 2 on bosses |
| Zwerchhau | with Brace | 100% damage back, once per enemy per turn |
| Meisterhau | 60 | 6 turns, 150% to everyone next to you |
| Blade Storm | 20 | 150% to everything you pass, 4 tiles |
| Duel | 30 | 5 turns |
| Final Cut | - | The last attack of Meisterhau deals 300% instead of 150% |

- **Weapon Throw** doesn't give the 50% bonus of Switch, or it would do Switch's job and deal damage on top.
- **Sunder** is for armoured enemies: about 27% more damage to a Crypt Guardian, almost nothing to a goblin. Rhythm is the choice for everything else.
- **Execute** doesn't ready itself, so it can't chain through a weak crowd.
- **Zwerchhau:** blocked hits count too. Each enemy is hit back once per turn, with a normal hit. Arrows and spells don't trigger it. A Minotaur doesn't also headbutt for the same hit.
- **A hurled weapon is never lost.** Taking the stairs brings it along. If its place in the set was filled meanwhile, it goes into the bag.
- **One Cleave counts as one hit** of Follow-Up, however many enemies it strikes.
- **Disarm** deals no damage itself. It stops arrows and the orcs' chains, but not spells.
- **Meisterhau** doesn't stack with the bonus from switching, so you never have to switch during it.
- **Duel** is short, and other enemies can still surround you.

**Rejected:** a third weapon set, bonuses from the set on your back, fighting with both sets at once, and an ultimate that makes Switch free (three presses a turn).

## Rogue: stab and run

**Protect this:** the Rogue wins by *leaving*. Strike once, get away and let the enemy die behind you.

| Level | A | B |
|---|---|---|
| 1 | Kunai, Poisoned Blade | |
| 5 | **Smoke Bomb:** a cloud that makes enemies lose track of you | **Caltrops:** spikes in a 3x3 area. Steps there hurt, and trigger Poisoned Blade's poison twice |
| 10 | **Coated Kunai:** Poisoned Blade also works on your next Kunai | **Cruel Venom:** when a poisoned enemy dies, Poisoned Blade is ready again |
| 15 | **Shadowstep:** appear behind an enemy up to 5 tiles away | **Decoy:** leave a dummy that enemies attack for a few turns |
| 20 | **Unseen:** killing an unaware enemy hides you for 3 turns | **Spreading Venom:** when a poisoned enemy dies, its poison jumps to one enemy nearby |
| 25 | **Death Mark:** mark an enemy for 5 turns. When it ends, half of all the damage you dealt to it lands again | |
| 28 | **Vanish:** disappear for 3 turns, even in plain sight | **Tripwire:** a wire across a corridor. The first enemies to cross it fall and lose 2 turns |
| 31 | **Limit Break:** one press throws all your Kunai, spread over the nearest enemies | |
| 34 | **Next Victim:** if the marked enemy dies early, the mark jumps to another | **Clean Exit:** when the mark ends, enemies lose track of you |

| Ability | Recharge | Numbers |
|---|---|---|
| Smoke Bomb | 20 | 3x3 cloud, up to 5 tiles away, 4 turns |
| Caltrops | 12 | 3x3, up to 5 tiles away, 8 turns. Each step deals 50% damage |
| Shadowstep | 10 | 5 tiles |
| Decoy | 20 | 4 turns, 2 against bosses |
| Spreading Venom | - | Jumps up to 3 tiles |
| Death Mark | 60 | 5 turns, then half of the damage lands again |
| Vanish | 30 | 3 turns. Attacking ends it |
| Tripwire | 20 | Trips the first 2 enemies. Only one wire at a time |
| Next Victim | - | Jumps once, up to 5 tiles, with a fresh 5 turns. Stored damage stays behind |

- **Undead:** Coated Kunai and Cruel Venom also make Poisoned Blade ignore half of an enemy's poison resistance. A Skeleton (75%) then takes about 63% of the poison instead of 25%. Without this, the Rogue would get weaker in the Crypts right after picking one.
- **Decoy** doesn't allow backstabs. Enemies attacking it still know you are there.
- **Wary enemies:** the first backstab on an enemy deals triple damage, later ones on the same enemy deal double. This covers bosses and every way of hiding.
- **Shadowstep** moves you but doesn't hide you. It is no longer saved for the mixed schools.
- **Unseen** was first written as "alerts nobody", but silent kills never alerted anyone. So it hides the Rogue instead. A Silent dagger adds its own 3 turns.
- **Smoke** blinds both sides: the Rogue can't see into the cloud either. While you or an enemy stand in any fog, that enemy can't notice you. This counts for the Scroll of Fog too.
- **Shadowstep** needs a free tile next to the enemy, and works while you are rooted.
- **Spreading Venom** jumps once, keeps only its remaining turns, and never readies Poisoned Blade.

## Elementalist: the Combiner

**Protect this:** anyone can cast Fireball. Only the Elementalist makes elements *react*. It is the class built around mana and tomes.

**At the start you pick two elements** of fire, frost, lightning, earth and wind. That makes 10 different beginnings, and tomes add the rest.

**Reactions:** your elemental hits leave a mark. Hitting a marked enemy with a *different* element uses up the mark. The second element decides what happens:

| Second element | Reaction |
|---|---|
| Fire | Explodes and hurts enemies next to it |
| Frost | Freezes for 1 turn |
| Lightning | Jumps to another enemy |
| Earth | Roots for 2 turns |
| Wind | Marks everyone next to it with the first element |

| Level | A | B |
|---|---|---|
| 1 | **Elemental Bolt:** free, and switches to your other element each time it leaves a mark. **Elemental Burst:** hits everyone next to you with the Bolt's next element: burns, slows, shocks, roots or pushes | |
| 5 | **Elemental Wall:** a short wall of your next element | **Absorb:** swallow the next enemy spell or arrow and gain mana |
| 10 | **Forked Bolt:** also hits a second enemy for half | **Quick Change:** a reaction readies Elemental Burst |
| 15 | **Prime:** mark a 3x3 group | **Conduit:** place a crystal that your next spells come from |
| 20 | **Third Element:** your Bolt gains one more | **Devotion:** spells of your two elements cost a quarter less mana |
| 25 | **Convergence:** every marked enemy in sight reacts at once | |
| 28 | **Elemental Storm:** both elements rage over a 5x5 area | **Avatar:** become your element. Melee attackers get marked |
| 31 | **Limit Break:** the same element can react too | |
| 34 | **Aftershock:** Convergence leaves new marks | **Wellspring:** Convergence gives mana for each reaction |

Damage is in power, like spells (Spark has 5, Firebolt 10). No class ability costs mana.

| Ability | Recharge | Numbers |
|---|---|---|
| Elemental Bolt | none | 2 power and 4 tiles at first. 5 tiles from level 5, 3 power and 6 tiles from level 10, 7 tiles from level 15 |
| Elemental Burst | 6 | 5 power to everyone next to you |
| Elemental Wall | 15 | 3 tiles wide, 5 turns. Each step into it: 4 power and a mark |
| Absorb | 15 | Waits up to 5 turns. Gives a quarter of your max mana |
| Prime | 10 | 3x3 group, up to 7 tiles away, no damage |
| Conduit | 20 | Up to 5 tiles away, 8 turns |
| Convergence | 60 | Uses your Bolt's next element |
| Elemental Storm | 30 | 5x5, 6 power a turn for 4 turns, the elements take turns |
| Avatar | 30 | 8 turns. Melee attackers take 4 power and a mark |
| Wellspring | - | 5 mana per reaction, 30 at most |
| Fire reaction | - | 4 power to the target and everyone next to it |
| Lightning reaction | - | Jumps up to 3 tiles for 5 power |

- **The Bolt switches after it marks, not after it reacts:** Fire (mark), Frost (freeze), Frost (mark), Fire (explosion). If it switched after every shot, the same element would always react and the other reaction would never happen.
- **Absorb** takes arrows too, because no normal monster in the Crypts casts a spell at you.
- **The Bolt grows with your level.** Kemal found 3 power and 7 tiles too safe and too strong early on.
- **Weaknesses:** Frail, no blood or poison spells, and weak against enemies that resist its elements.
- A reaction can't cause another reaction, and each enemy reacts at most once per turn.
- After a freeze or root, an enemy is immune to both for 4 turns. Bosses are only slowed. An immune enemy is slowed for 2 turns instead.
- **Decided while building:** marks last 10 turns. Burst, Wall and Prime switch the element under the same rule as the Bolt. Prime replaces old marks and never causes a reaction. Burst: 2 power burn for 3 turns, slow for 3 turns, half a turn lost, root for 2 turns, or a push of 2 tiles. The Wall reaches 5 tiles and never stands at a slant, because enemies could slip through.
- **Start:** 4 Strength, 6 Vitality, 6 Dexterity, 10 Intelligence, 10 Speed. Rusty Dagger, Ragged Robe, normal Stealth.
- The Bolt makes reactions by itself, so the class works without finding a single tome.
- The Bolt's button shows its next element, and aiming shows the reaction before you fire.

## Berserker: never stop

**Protect this:** being hurt makes you dangerous, and killing keeps you moving. The problems to solve are one big enemy, and healing that feels like a punishment because it lowers Fury.

| Level | A | B |
|---|---|---|
| 1 | Rampage, Blood Call | |
| 5 | **Leap:** jump up to 4 tiles, even over enemies, and hurt everyone where you land | **Skullsplitter:** one heavy hit that ignores Defense |
| 10 | **Red Mist:** kills make Rampage last longer, up to 15 turns | **Come and Die:** enemies answering Blood Call arrive with broken armour |
| 15 | **Rend:** a deep bleed that grows with your Fury | **Shrug Off:** throw off stuns, slows, roots and poison, and ignore new ones for 3 turns |
| 20 | **Old Wounds:** Fury counts your *lowest* health from the last 10 turns, so healing doesn't calm you at once | **Grudge:** Fury is 50% stronger while only one enemy is next to you |
| 25 | **Bloodbath:** for 6 turns, Fury is +65%, whatever your health is | |
| 28 | **Carnage:** hit everyone next to you. If anyone dies, hit again, up to 3 times | **Hunt:** choose an enemy in sight. Until it dies, or for 8 turns, you run faster towards it and nothing can slow you |
| 31 | **Limit Break:** nothing ignores Blood Call. Bosses answer it for 2 turns | |
| 34 | **Drenched:** kills during Bloodbath give a free move, as in Rampage | **Last Breath:** when Bloodbath ends, you recover a quarter of your missing health |

| Ability | Recharge | Numbers |
|---|---|---|
| Leap | 10 | 4 tiles, 60% damage to everyone next to where you land |
| Skullsplitter | 10 | 175% damage, ignores Defense |
| Red Mist | - | Each kill adds 1 turn to Rampage, up to 15 in total |
| Come and Die | - | Half Defense for 4 turns, as long as Blood Call lasts |
| Rend | 12 | 50% damage at once, then 25% a turn for 6 turns. Uses the Fury you had when you struck |
| Shrug Off | 20 | 3 turns |
| Bloodbath | 60 | 6 turns at +65% Fury |
| Carnage | 15 | 100% damage to everyone next to you, up to 3 times |
| Hunt | 20 | Steps towards your prey take half the time |

- Fury multiplies all of these, so they are lower than the Warrior's.
- **Bloodbath** first acted as if you were at 10% health. That added almost nothing for a Berserker who was already badly hurt, so it is a fixed +130% now. With Rampage it still stops at the cap.
- **Test first:** Skullsplitter against Queen Ossaria. At +90% Fury it deals about 330% of a normal hit.
- **Fury has one hard cap: +90% damage.** Rampage already gives that at 10% health. It was +180% until play tests showed that it was too much.
- A kill gives one free action, even if Carnage kills five enemies at once.
- Rampage only starts to recharge when it ends.
- **Decided while building:** Leap needs a free tile and can't pass walls, but it works without a target. Rend's bleeding ignores Defense, and a kill by it counts for Rampage. Shrug Off doesn't stop fire, bleeding or pushes. Come and Die doesn't reach bosses, because they ignore Blood Call. Grudge doesn't count bone piles.

## Paladin: this ground is mine

**Protect this:** the Paladin chooses *where* the fight happens. The problem to solve is archers and casters who stay outside Holy Ground.

| Level | A | B |
|---|---|---|
| 1 | Holy Ground, Aegis | |
| 5 | **Judgement:** a chain of light drags an enemy up to 6 tiles to you | **Lay on Hands:** heal a fifth of your health, twice as much on Holy Ground. Once per floor |
| 10 | **Wide Blessing:** Holy Ground covers 5x5 tiles | **Faithful Shield:** raising Aegis on Holy Ground renews the ground |
| 15 | **Chains of Light:** enemies on Holy Ground can't leave it for 3 turns | **Shield of Faith:** for 4 turns, arrows and spells can't enter Holy Ground |
| 20 | **Crusade:** Holy Ground moves with you | **Sanctuary:** Holy Ground lasts until you leave it |
| 25 | **Cathedral:** everything within 6 tiles that you can see becomes Holy Ground for 8 turns | |
| 28 | **Vigil:** kneel on your Holy Ground. Every turn you hold still, the ground grows stronger | **Hammer of Dawn:** throw a holy hammer in a line, leaving Holy Ground behind it for 3 turns |
| 31 | **Limit Break: Unbroken Aegis.** No time limit, and it absorbs 60% of your health instead of 30% | |
| 34 | **Evensong:** when Cathedral ends, heal 5% for each enemy that died in it, up to 25% | **Judgement Day:** Cathedral ends with a Holy Retribution that hits everyone in it |

**Vigil** counts the turns you hold still. You can still attack. Moving, being pushed or dragged, or the end of the Holy Ground ends it.

| Turns held | Damage you take | Burning |
|---|---|---|
| 0 | 25% less | normal |
| 1 | 30% less | 25% stronger |
| 2 | 35% less | 50% stronger |
| 3 | 40% less | 75% stronger |
| 4 | 45% less | doubled |

| Ability | Recharge | Numbers |
|---|---|---|
| Judgement | 10 | Pulls up to 6 tiles for 50% damage. Trolls, Ogres and bosses move only 2 tiles |
| Lay on Hands | once per floor | 20% of max health, 40% on Holy Ground |
| Faithful Shield | - | Renews Holy Ground to its full 8 turns |
| Chains of Light | 15 | 3 turns, 1 for bosses |
| Shield of Faith | 20 | 4 turns |
| Cathedral | 60 | 6 tiles, 8 turns |
| Vigil | 10 | See the table above |
| Hammer of Dawn | 15 | 150% damage to everything in a 6-tile line, leaves Holy Ground for 3 turns |
| Judgement Day | - | Deals the damage you took during Cathedral, up to your max health |

- **Undead and cultists burn twice as hard on every Holy Ground, not three times.** At three times, Chains of Light would kill nearly everything in the Crypts without a single swing.
- **Tested:** Wide Blessing and Faithful Shield are about equal. In 12 Crypts runs each, a simple bot ended with 40% and 36% of its health (with Judgement, Chains of Light and Crusade), and 47% and 46% (with Judgement, Shield of Faith and Sanctuary).
- **Lay on Hands** comes back only on a *new* floor, so walking up and down the stairs doesn't refill it.
- **Crusade:** the moving ground burns for half.
- **Sanctuary:** the burning stops after 8 turns, and only the protection stays. The recharge starts when you leave. This also counts for Vigil.
- **Cathedral** burns bosses normally, undead or not.
- **Unbroken Aegis** only ends by breaking, so Holy Retribution always reaches 2 tiles. The recharge starts when it breaks.
- **Holy Retribution** can never deal more than your maximum health, Judgement Day included.
- **The oath** still applies: poison breaks every kind of Holy Ground for that floor, Cathedral too.
- **Decided while building:** breaking the oath also ends a ground that is already there. Judgement needs a free line and an enemy at least 2 tiles away. Lay on Hands is halved by whatever halves other healing. Chained enemies may still fight and walk about on the ground; if the ground ends or moves away, they are free. Shield of Faith needs a Holy Ground, doesn't stop an enemy who stands on it, and also stops the Queen's Grave Hands and Lifted Veil. Leaving a Sanctuary ends it, even in its first 8 turns. Faithful Shield makes a Sanctuary burn again. The cap on Holy Retribution counts before the bonus against undead and cultists.

**Rejected:** two Holy Grounds at once, and setting off Aegis early (the whole point is to let it fill up).

## Ranger: keep your distance (new)

**Protect this:** distance is the Ranger's armour *and* weapon.

- **Long shot:** shots deal 10% more for each tile past 3, up to 50% more at 8 tiles.
- **Too close:** shots at an enemy next to you deal 40% less.
- **Fletcher:** if you are low on arrows, you make up to 10 plain ones on each new floor.
- **Weakness:** melee weapons deal 25% less.

| Level | A | B |
|---|---|---|
| 1 | **Falcon:** blinds an enemy in sight for 3 turns, so it can't shoot, cast or find you. **Disengage:** shoot an enemy next to you at half strength, then leap back up to 3 tiles | |
| 5 | **Volley:** arrows hit a 3x3 group | **Pinning Shot:** nails an enemy in place for 3 turns |
| 10 | **Keen Falcon:** your next shot at the falcon's target is a sure crit | **Light Feet:** Disengage also makes you faster for 3 turns |
| 15 | **Ricochet:** a shot that bounces to 2 more enemies for half damage | **Driving Shot:** throws the enemy back 3 tiles. If it hits a wall or another enemy, it loses its next turn |
| 20 | **Eagle Eye:** see and shoot 3 tiles farther | **Skirmisher:** after moving, your next shot takes half the time |
| 25 | **Heartseeker:** one perfect shot for triple damage. It flies through every enemy in a line and always gets the full distance bonus | |
| 28 | **Arrow Storm:** arrows rain on a 5x5 area for 3 turns | **Barrage:** five fast shots at one enemy, each for 40% damage |
| 31 | **Limit Break:** no more "too close". Shots next to you get the full distance bonus | |
| 34 | **Second Heart:** if Heartseeker kills, you can fire it once more | **Nailed Down:** enemies that survive it are stunned for 2 turns |

100% is one normal shot. The distance bonus comes on top.

| Ability | Recharge | Numbers |
|---|---|---|
| Falcon | 15 | Blinds for 3 turns, 2 for bosses |
| Disengage | 8 | 50% damage, then leap back up to 3 tiles |
| Volley | 10 | 75% damage to a 3x3 group |
| Pinning Shot | 12 | 100% damage, pinned for 3 turns, 1 for bosses |
| Light Feet | - | +5 Speed for 3 turns |
| Ricochet | 8 | 100% damage, then 50% to 2 more enemies within 3 tiles |
| Driving Shot | 10 | 100% damage |
| Heartseeker | 60 | 300% damage, 450% with the full distance bonus |
| Arrow Storm | 25 | 5x5, 50% damage a turn for 3 turns |
| Barrage | 25 | 5 shots at 40% damage each |

- **Every ability uses one arrow,** however many shots it fires. Otherwise one Barrage would empty the quiver.
- **Barrage** was five shots at half damage, which came too close to Heartseeker while recharging much faster.
- A Shortbow reaches 6 tiles, so it stops at a 30% distance bonus. It shoots 1.6 times as fast as a Longbow, so that is a fair choice.
- **The falcon is not a pet.** It has no health, can't be attacked and deals no damage. Bosses are blinded for 2 turns.
- **Disengage** doesn't also take the "too close" penalty, so it is exactly half.
- **Driving Shot:** Trolls, Ogres and bosses are too heavy, so they are slowed for 2 turns instead.
- **Skirmisher** works at most once every 3 turns.
- **Heartseeker** can't crit, and nothing else multiplies it. Nailed Down slows bosses instead of stunning them.
- With abilities that hit many times, the special effect of an arrow counts once per enemy.
- **Decided while building:** Fletcher works below 20 arrows (special ones count) and never fills up past 20; with a crossbow it makes bolts. The falcon needs only sight, no bow and no clear line. A blinded enemy walks to where it last saw you and can still hit you if you stand next to it. A Keen Falcon's mark waits up to 10 turns for the next shot. Disengage chooses the landing by itself, far from the enemy and not beside another one, and the preview shows it. It isn't possible while rooted or without room. Volley comes from above, so nobody stands in the way. Pinning Shot, Ricochet and Driving Shot do nothing extra if the arrow misses. A bounce keeps the distance bonus of the first hit. Enemies don't notice an Eagle Eye from the extra 3 tiles. A Skirmisher's abilities get the quick shot too, and it is lost if you do something else after moving.
- **Starts with a Shortbow, not a Hunting Bow.** On the early floors a bot with a Hunting Bow lost only 0.3 health per kill, against 1.3 to 2.4 for other classes. With a Shortbow it was 1.0.
- **Tested:** a simple bot fought on the first Crypts floor for 350 actions at level 20, 12 runs for each set of choices, with a Yew Hunting Bow +1. All four sets survived every run, with 66% to 78% of their health left. Without any choices it ended with 57% and died once. The sets with Volley and Eagle Eye did best. That is a little more than the other classes, so watch the Ranger in the playtest.

**Rejected:** Overwatch (you already shoot everything you see).

## Monk: your enemies are your weapons

**Protect this:** the Monk doesn't overpower a crowd, but uses it against itself. The problem to solve is a single heavy enemy.

| Level | A | B |
|---|---|---|
| 1 | Throw, Flowing Water | |
| 5 | **Empty Step:** swap places with an enemy up to 3 tiles away. The next attack aimed at you this turn hits *it* | **Hundred Palms:** four fast hits on one enemy, each for 60% |
| 10 | **Rolling Stone:** thrown enemies knock down everyone in their path | **Still Water:** Flowing Water turns back two attacks each turn, instead of one |
| 15 | **Pressure Point:** for 3 turns, an enemy attacks its nearest ally instead of you | **Stone Breaker:** ruins an enemy's armour and leaves it hitting weaker for 5 turns |
| 20 | **Crane Style:** once per turn, dodging an attack gives you a free step or hit | **Tiger Style:** each hit in a row on the same enemy deals 10% more, up to 50% |
| 25 | **Perfect Flow:** for 5 turns, *every* attack against you turns back, arrows and spells included | |
| 28 | **Whirlpool:** pull everyone within 3 tiles together. Each one that slams into another gets hurt | **One Inch Punch:** sends an enemy flying 5 tiles. Whatever it hits takes the same damage |
| 31 | **Limit Break:** nothing is too heavy. Throw Trolls, Ogres, even Granth | |
| 34 | **Ripples:** attacks you turn back also hurt enemies next to the one they hit | **Inner Calm:** each attack you turn back heals you a little, up to a fifth of your health in total |

| Ability | Recharge | Numbers |
|---|---|---|
| Empty Step | 10 | Up to 3 tiles |
| Hundred Palms | 12 | 4 hits at 60% damage: 240% in total |
| Rolling Stone | - | Everyone in the path takes 50% damage and loses 1 turn |
| Pressure Point | 15 | 3 turns |
| Stone Breaker | 12 | 100% damage. Half Defense and 25% less damage for 5 turns |
| Tiger Style | - | Resets when you hit someone else, or go 2 turns without a hit |
| Perfect Flow | 60 | 5 turns |
| Whirlpool | 20 | 3 tiles, 75% damage to each one that slams into another |
| One Inch Punch | 15 | 200% damage, and the same to whatever it hits. Trolls, Ogres and bosses take the damage but don't fly |
| Ripples | - | 50% of the turned attack's damage |
| Inner Calm | - | 4% of max health per attack, up to 20% |

- **Hundred Palms** is strong for level 5 on purpose, because one big enemy is the Monk's problem.
- **One Inch Punch** also sends heavy enemies flying after the Limit Break.
- **Perfect Flow against bosses:** the first attack each turn misses, the others deal half damage. The missed one hits the boss back for half of its damage. Flowing Water still only makes a boss miss. Without this, the ultimate would be 2 more turns of Flowing Water.
- A thrown boss can't be thrown again for 5 turns.
- **Pressure Point:** an enemy with no ally nearby hits you for half damage instead. Bosses do too.
- **Hundred Palms:** extra effects such as fire or venom count once, not four times.
- **Decided while building:** Empty Step works on heavy enemies and bosses too. Whoever takes the Monk's place is hit by the next blow *or* arrow, once, even if it is the attacker itself; a boss that would hit itself only misses. Spells still hit the Monk. The first of the Hundred Palms is a normal hit, the other three carry no element, venom or lightning, and Defense counts against each of them. Rolling Stone hits everyone between the enemy's old place and its new one, but not when you vault over a heavy enemy. A pressured enemy looks for allies within 5 tiles and in sight. Its kills count as the Monk's. Pressure Point itself deals no damage. Pressure Point and Stone Breaker weaken arrows and spells too. Crane Style's free move waits until you use it, but there is never more than one, and a blow stopped by a shield doesn't count. Abilities neither use it up nor become free.
- **Tested:** a simple bot fought on the first Crypts floor for 350 actions at level 20, 12 runs for each set of choices, with good wraps (Runewoven +2). Hundred Palms with Stone Breaker ended with 26% to 38% of its health and died in 3 of 48 runs. Empty Step with Pressure Point and Crane Style ended with 33% to 36% and never died. The same with Tiger Style ended with 8% to 18% and died in 10 of 24 runs: throwing enemies about and hitting one in a row don't fit together. Crane Style ended with more health than Tiger Style in all four pairs, so watch it. Without fist damage on the wraps, a Monk at level 20 died in nearly every run.
- **Loot:** the Monk uses no weapon or body armour, so it finds far less useful loot than anyone else. Kemal decided to keep that risk: a Monk without good wraps may lose the run.

## Alchemist: drink it, throw it, or distill it

**Protect this:** every potion is a choice, and the class can grow into a bomber *or* a melee brute. The problems to solve are the long wait between bombs, and running out of potions.

| Level | A | B |
|---|---|---|
| 1 | Bomb, Distill | |
| 5 | **Tar Flask:** sticky tar on a 3x3 area for 5 turns. Enemies in it only move every other turn, and your next bomb sets it on fire | **Mutagen:** for 8 turns your melee damage grows with Intelligence, and you get extra temporary health |
| 10 | **Strong Mixture:** a poured potion lasts for 5 bombs instead of 3 | **Fine Distilling:** Distill can make any potion you have already drunk, not only Healing |
| 15 | **Acid Flask:** a 3x3 pool that burns and melts armour for 4 turns | **Field Brew:** once per floor, brew 1 of 3 random potions |
| 20 | **Toxic Clouds:** bombs with a potion in them leave a cloud of it for 3 turns | **Long Brew:** potions you drink last three times as long, but only one at a time |
| 25 | **Magnum Opus:** one enormous 7x7 bomb for three times a normal bomb's damage. It never hurts you, and a poured potion affects everyone in it | |
| 28 | **Carpet of Flasks:** throw three bombs in a line | **Midas Touch:** turn a badly hurt enemy into a gold statue. It is dead, and leaves a potion behind |
| 31 | **Limit Break:** mix *two* potions into one bomb | |
| 34 | **Fallout:** the area of Magnum Opus keeps burning for 4 turns | **Breathe It In:** if Magnum Opus carries Might, Haste or Stoneskin, you get that effect as well |

Bombs and flasks are in power, like spells. A normal Bomb has 8 and recharges in 10 turns.

| Ability | Recharge | Numbers |
|---|---|---|
| Tar Flask | 12 | 3x3, up to 7 tiles away, 5 turns. On fire: 3 power a turn for 3 turns |
| Mutagen | 25 | 8 turns. +5% melee damage per Intelligence, and extra health worth 20% of your max |
| Acid Flask | 15 | 3x3, up to 7 tiles away, 4 turns. 3 power a turn and half Defense |
| Field Brew | once per floor | Pick 1 of 3 |
| Toxic Clouds | - | 3 turns |
| Magnum Opus | 60 | 7x7, 24 power |
| Carpet of Flasks | 25 | Three 3x3 blasts side by side, 8 power. Each enemy is hit once |
| Midas Touch | 20 | An enemy next to you below 25% health |
| Fallout | - | 4 power a turn for 4 turns |

- **No brewed Fortitude:** Distill and Field Brew can never make a Potion of Fortitude, because its +1 Vitality is permanent.
- **Toxic Clouds** only renews a potion's effect on enemies inside. It never adds a second dose, because poison on enemies adds up without a limit.
- **Carpet of Flasks** counts as one bomb for a poured potion.
- **Field Brew** comes back only on a new floor. **Midas Touch** leaves a potion once per floor, and doesn't work on bosses or Champions.
- **Long Brew:** Haste lasts twice as long instead of three times.
- After being turned to stone, an enemy is immune to it for 4 turns. Bosses are only slowed.

- **Decided while building:** enemies in tar can still fight and shoot; each step simply takes twice as long, for bosses too. Burning tar stays sticky. Every bomb that touches the tar with its edge sets the whole pool on fire. Your own pools and clouds never hurt you. Might and Haste change the bomb itself, so they leave no cloud. Fine Distilling opens a list, and never uses up a Potion of Healing. The three potions of Field Brew are fixed for each floor, so rewinding doesn't change them. Long Brew counts for Might, Stoneskin and Haste, and drinking one of them ends the last one. Mutagen helps melee hits only, not arrows.
- **Tested:** a simple bot with bombs, Fireball and Frost Bolt fought on the first Crypts floor for 350 actions at level 20, 12 runs for each set of choices. It survived every run, with 59% to 67% of its health left, even without any choices. So this test doesn't show which choices are better. (An earlier version of the bot forgot to drink stacked potions, and its results were wrong.)

**Rejected:** a bomb with every potion in it, a homunculus (a pet), Sticky Bomb (a slower Bomb), and an ultimate with free bombs and exploding fists.

## Blood Warlock: borrowed blood

**Protect this:** you power everything with your own health, then make your victims pay it back. The problem to solve is one big enemy, because nothing repays you until it dies.

| Level | A | B |
|---|---|---|
| 1 | Blood Curse, Blood Harvest | |
| 5 | **Crimson Veil:** pay 10% health for a shield that absorbs 25% | **Vein Rip:** a heavy hit on a cursed enemy that pays back some of your debt at once, without a kill |
| 10 | **Shared Curse:** Blood Curse also curses one enemy next to the target | **Heavy Curse:** if only one enemy is cursed, it bleeds three times as much |
| 15 | **Blood Terror:** all your cursed enemies flee from you for 3 turns, still bleeding and still sharing pain | **Share Wounds:** for 4 turns, cursed enemies take half the damage meant for you |
| 20 | **Inheritance:** when a cursed enemy dies, its curse moves to another | **Blood Price:** the more you owe, the stronger your spells, up to 50% |
| 25 | **Red Eclipse:** every enemy in sight is cursed at once, ignoring the limit of 3 | |
| 28 | **Blood Rain:** a 5x5 storm for 4 turns that hits cursed enemies harder | **Heartstopper:** heavy damage to a cursed enemy, which can't act for 2 turns |
| 31 | **Limit Break:** your debt never expires | |
| 34 | **Reaping:** when Red Eclipse ends, Blood Harvest happens by itself, for free | **Paid in Full:** when Red Eclipse ends, it gives back all the blood you owe |

Damage is in power, like spells. Costs are a share of max health.

| Ability | Recharge | Cost | Numbers |
|---|---|---|---|
| Crimson Veil | 15 | 10% | Absorbs 25% of max health for 8 turns |
| Vein Rip | 8 | free | 12 power, up to 7 tiles away. Pays back up to 5% |
| Blood Terror | 20 | 5% | 3 turns |
| Share Wounds | 20 | 5% | 4 turns |
| Inheritance | - | - | Moves to the nearest enemy within 5 tiles |
| Blood Price | - | - | +2% spell damage for each 1% of max health you owe, up to 50% |
| Red Eclipse | 60 | 15% | 8 turns |
| Blood Rain | 25 | 15% | 5x5, 4 turns, 5 power a turn, or 8 to cursed enemies |
| Heartstopper | 20 | 10% | 18 power, up to 7 tiles away |

- **Limit Break:** once debt never expires, each Blood Harvest uses up half of what you owe. Otherwise the same debt would add to every Harvest forever.
- **Reaping and Paid in Full together** (possible with Legend): the Harvest comes first, the healing after it.
- **Shared pain:** all other cursed enemies *together* never take more than the original hit.
- An inherited curse keeps only its remaining turns.
- The debt part of Blood Harvest is capped at half your maximum health.
- Debt only ever returns blood you *spent*. Wounds from enemies still don't heal.
- **Blood Terror:** bosses ignore it, Champions flee for 1 turn, and the same enemy can't be terrified again for 6 turns. An enemy with nowhere to run cowers and doesn't attack. A fleeing enemy can wake others.
- **Bosses:** Heartstopper slows them, and Share Wounds passes on only a quarter of the damage.

- **Decided while building:** Share Wounds splits blows, arrows and spells, but not poison or bleeding. The enemy who hits you takes its part too if it is cursed. Curses that Blood Harvest ends are never inherited. Blood Price helps spells, not abilities, and the price of a spell already counts for that spell. Vein Rip ignores Defense like a spell. Blood that is paid back never heals above full health.
- **Tested:** the same kind of bot as for the Alchemist, 12 runs for each set of choices. All sets with Vein Rip survived every run with 57% to 67% health left. Both sets with Crimson Veil died in 9 of 12 runs, and without any choices it died in 10. A bigger or cheaper shield (up to 50%, or a cost of 5%) hardly changed that, and neither did a shield that hurts the attacker. The Warlock lacks a strong hit against one enemy, and only Vein Rip gives it one. The bot plays badly: it never rests or runs away. **Crimson Veil waits for the playtest.** One idea, not tested: spells cost no blood while the shield holds.

**Rejected:** a blood golem (a pet), a blood teleport (Shadowstep again), unlimited curses, and Red Strings, which dragged cursed enemies together for no benefit.

## The hotbar

**Approved and built.** The old bar numbered its buttons in order, so learning an ability would move every spell to another key. It also had only 10 keys, while a Warrior can reach 8 abilities next to 8 spells.

| Row | Holds | Keys |
|---|---|---|
| Bottom | Class abilities | 1 to 8 |
| Above it | Spells, only once you know one | Shift+1 to 8 |

- A new spell never moves an ability, and a new ability never moves a spell.
- Every ability has a fixed place, and slots that are still locked show their level.
- An upgraded ability gets a small gold mark instead of a new slot.
- *Comes with the ultimates:* they have a gold frame.
- Rewind, Peek and Rest move next to the clock, Bag and Spellbook under the minimap. Shooting leaves the bar, because Space already does it.
- A setting (Plain number keys) swaps the rows, so an Elementalist can have spells on the plain numbers.
- The key caps show Shift as an arrow.

## The icons

The style is approved: 11x11 dots, a few flat colours and a dark outline, each dot 4 pixels wide. Every ability and spell gets its own picture, and no two may look alike by shape. They are drawn from scratch, so they need no licence or credit. All of them, also those of abilities that don't exist yet, are in `src/aog/data/power_icons.json`.

## Decided before building

1. **Picking:** a window with both options opens right at the level-up, like choosing a stat. Nobody fights on with an open pick.
2. **Old saves:** a hero gets every missed pick at once, one after the other.
3. **The experience curve** and the cap of 40, as described at the top.
4. **The Ranger** uses Dexterity. Its starting gear, Stealth and look are designed when it is built.

The Warrior comes first. The other classes follow once its numbers feel right in play.
