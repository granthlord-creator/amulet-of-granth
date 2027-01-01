# God design

The seventh draft, written on 2027-01-01. Eight of the nine gods are built. The research behind it is in [GOD_RESEARCH.md](GOD_RESEARCH.md).

**Decided by Kemal**

- There are nine gods, and destroyed idols foreshadow them.
- Gods have *character*. One simple "never do this" is not enough.
- Every god has **likes and dislikes**: do this and be rewarded, do that and be punished.
- Every god gives passives *and* active abilities.
- Gods stand on their own. They have nothing to do with your class or race.
- No minigame for each god, because nine of them are too hard to balance.
- Every god has their own **equipment that only the devout can wear**.
- No god punishes you for changing to better gear. This is a game about finding it.
- DCSS is the inspiration, but not something to copy.
- All nine gods share a hall, the **Polytheistic Sanctuary**. See [SANCTUARY_DESIGN.md](SANCTUARY_DESIGN.md).
- **The hate costs 25 Favour**, and Favour can go below 0. Too much of it brings the wrath.
- **No god cares about things you leave behind.** You can go back for everything, so that was only busywork.
- **Pim waits** until later. His part of this draft stays here as an idea.

> **Built:** eight gods with altars, likes and dislikes, passives, both actives, relics, last gifts, scolding and wrath, and the [temple](SANCTUARY_DESIGN.md). The [game guide](GAME_GUIDE.md) has the exact rules. **Not built:** Pim, the offers of rivals and the destroyed idols.

### What changed when it was built

Where this list and the draft below disagree, this list is right.

| Draft | In the game |
|---|---|
| The hate costs 10 | It costs 25. At -25 or less the wrath falls, and Favour goes back to 0. The lowest is -50 |
| Gorrum dislikes good gear left on a floor | He dislikes going down with a known, unused enchanting scroll |
| Ozmund hates a tome left on a floor | He hates the same ability or spell four times in one fight. Bosses don't count, and the game warns first |
| Hush likes leaving a sleeper | She likes going down without disturbing a sleeper you saw |
| Tamsin hates leaving your Echo | She hates having less health after a rewind than without it. She compares once, as many turns later as you went back |
| Altars of all gods on Dungeon 4 to 14 | Four or five gods on Dungeon 4 to 9. All of them in the temple |
| Paladins: an open question | They start at 20 Favour |
| Champion's Belt counts the whole run | It counts Champions beaten while you follow Hroth |
| Finished raises the material and gives a name | It also makes a plain or Magic piece Legendary |
| Dawn burns the undead | Only those in sight |
| The Loud Shirt calls everyone who sees you | Sleepers stay asleep |

## 1. How it works

**One number, Favour, from 0 to 100.** It works the same for all nine gods, so there is one thing to balance. The character lies in *what* they like, *what* they give and *how* they punish.

| Deed | Favour | Limit |
|---|---|---|
| A **like** | +1 | 4 per floor, all likes together |
| The **love** | +3 | once per floor |
| A **dislike** | -2, and a remark | twice per floor |
| The **hate** | -10, and a **scolding** | none |

| Favour | You are | You get |
|---|---|---|
| 10, when you join | A **follower** | The **passive** |
| 25 | | The **first active** |
| 45 | | The **second active** |
| 60 | **Devout** | A **relic**, equipment that only the devout can wear |
| 80 | **Chosen** | The **last gift** |

- **Pace:** about 4 Favour per floor in the Dungeon and 5 to 7 in the Crypts. Joining gives the first active about 4 floors later, the second about 9 floors later and the relic after about 13. Altars stand on random floors from Dungeon 4 on, so an early altar is a lucky find. Section 6 shows where these numbers come from.
- **Falling:** below a mark you lose that power until you are back.
- **Actives cost no Favour.** They only recharge, like class abilities, so using them never feels like a waste.
- **At 0, the god's wrath falls on you, once.** Then you are back at 10 and may try again.
- **Leaving:** the wrath falls once, on the next floor. After that you are free.
- **A fight** starts when an enemy that is after you comes in sight. It ends after 3 turns without one.

**Altars:** you can only join a god at its altar during the run, never when you create a hero. Each altar stands on a random floor from Dungeon 4 to Dungeon 14, on a random tile.

Everything is written on the altar before you join, and in the character sheet afterwards. The game asks before you do what your god hates, when it can know in advance.

### Relics

Each god has three relics. When you become devout, your god offers all three and **you keep one**, just like a boss reward. That is the only relic of the run.

- **Only the devout can wear it.** Below 60 Favour it slips off into your bag, or onto the floor when the bag is full. Back at 60 you can wear it again.
- **If you leave your god,** the relic goes back to them.
- **They follow the rules for uniques:** one effect in one sentence, and no resistances. They can't be destroyed, enchanted or transferred.
- **No weapons, shields or helmets,** so every class and race can wear every relic.
- **They never drop** from monsters. You can read what they do on the altar before you join.

### What makes it ours and not DCSS

| DCSS | Ours |
|---|---|
| Most gods like kills | Likes are about *how* you play. No god is pleased by just any kill |
| Piety can be farmed or fades | A limit for each floor. No farming, no fading |
| Many powers cost piety | Powers only recharge |
| An angry god hunts you for a long time | One wrath, fitting the god, and then it is over |
| Gods mostly ignore each other | The gods know each other, and rivals argue over you |
| What's done is done | You can **rewind** a mistake, if it is worth a Time Sand to you |

## 2. The nine

### Everything they like and dislike

Every god has the same shape: **two likes, one love, one dislike, one hate.**

| God | Likes (+1 each time) | Loves (+3) | Dislikes (-2) | Hates (-10) |
|---|---|---|---|---|
| **Gorrum** | Putting on a weapon or armour piece of a better material than you have worn in that place before. Giving him a Magic, Awakened or Legendary piece from your bag | Enchanting a weapon or armour | Leaving a floor while a Magic, Awakened or Legendary piece you saw still lies there | Using a Scroll of Transfer, because it destroys a good piece |
| **Hush** | Killing someone who never noticed you. Leaving a floor while a sleeper you saw still sleeps | Leaving a floor where fewer than a third of the enemies noticed you | **Fleeing** by the stairs | Making loud noises, such as bombs and Scrolls of Noise |
| **Veshka** | An enemy dying of poison or bleeding. Healing yourself with a potion or a rest | Taking the stairs down in full health | Killing someone who is running away | Killing with fire |
| **Aldren** | Destroying an undead, at most 2 per floor. Winning a fight against two or more who saw you coming | Beating a Champion who saw you coming | Killing someone who is awake but never noticed you | Killing someone in their sleep |
| **Ozmund** | Using an ability, spell, scroll or potion for the first time in this run. Winning a fight with three different ones | Learning a new spell or ability | Taking the stairs down while you carry an **unknown scroll** | Leaving a floor while a tome you saw still lies there |
| **Hroth** | A kill while at least two others are fighting you. Beating a Champion | Winning a fight against four or more | Killing someone who never noticed you | **Fleeing** by the stairs |
| **Ulla** | Winning a fight in which you fell below half of your health. Surviving a blow that takes more than a quarter of your health | Beating a Champion while you are below half of your health | Drinking a healing potion during a fight | Resting while you still have more than half of your health |
| **Tamsin** | Rewinding. Going back to an earlier floor, once for each floor | Rewinding when you were below a quarter of your health | Taking the stairs down with all your Time Sands unused | Taking the stairs while your Echo is still there, because you leave it behind |
| **Pim** | Two of the likes in his list, new on every floor | Doing both of them on the same floor | One of the dislikes in his list, new on every floor | Leaving a floor on which you did neither of his likes |

**What the words mean**

- **An enemy is after you** when it has noticed you and hasn't lost track of you.
- **Fleeing** means one thing only: you take the stairs, up or down, while you can see an enemy that is after you. Running around on the floor, blinking away or hiding first is not fleeing. Sleeping and frightened enemies don't count.
- **An unknown scroll** is one that the game hasn't identified for you yet. Ozmund looks once, when you take the stairs down. No turns are counted, and you may save as many known scrolls as you like.
- **Leaving a floor** counts the first time you take its stairs down.
- **A better material** is one step up in the material table, such as from iron to steel. Each step counts once for each place, so changing back and forth earns nothing.

### Pim's list

On every new floor Pim picks two likes and one dislike and tells you when you arrive. They stay in the character sheet. He never picks two that contradict each other, and the floor keeps its picks when you come back.

| He may like | He may dislike |
|---|---|
| Killing someone with an ability, spell, bomb or scroll | Drinking a potion |
| Killing two enemies within 3 turns | Reading a scroll |
| Winning a fight without any ability or spell | Using the same ability twice in one fight |
| Winning a fight without losing health | Waiting a turn |
| Winning a fight within 5 turns | Resting |
| Killing an enemy that stands next to a wall | Killing someone who never noticed you |
| Drinking a potion or reading a scroll | |
| Waiting a turn right beside an enemy | |

### Gorrum, the Patient Anvil

A craftsman who has never finished anything. *"Hm. No. Give it here."*

- **Passive, Fresh Off the Anvil:** a weapon or armour piece that you put on for the first time is 20% stronger on this floor and the next.
- **Active, Set the Anvil:** an anvil drops on a free tile for 8 turns. It blocks the way and all shots, and an enemy between you and the anvil takes 50% more from your hits.
- **Active, Temper:** for 8 turns, every blow you take gives you 3 Defense.
- **Last gift, Finished:** once, one thing you wear rises one material and gets a name.
- **Relics, pick one:**
  - **Second Pair of Hands** (gloves): enchanting a piece of armour improves a second worn piece too.
  - **Sooty Belt** (belt): the Defense from Temper stays until the fight is over.
  - **Measuring Ring** (ring): Fresh Off the Anvil lasts three floors longer.
- **Scolding:** your weapon sulks. 15% less damage for 20 turns.
- **Wrath:** he takes something you wear and "looks at it" for a whole floor.

### Sister Hush

The goddess of closed doors. She never speaks. The log only says what she does: *"Sister Hush looks at the archer, then at you."*

- **Passive, Discretion:** +5 Stealth, and busy monsters don't notice when somebody dies near them.
- **Active, Silence:** for 5 turns nothing in a 5x5 area makes a sound. No spells, drums, bells, barking or calls for help. That includes you, if you stand in it.
- **Active, Forget:** one enemy forgets that you exist and goes back to what it did before. Bosses only lose a turn.
- **Last gift, Unwitnessed:** once per floor, when everyone who saw you is dead, you are hidden until you attack.
- **Relics, pick one:**
  - **Felt Slippers** (boots): your steps never wake a sleeper.
  - **Soft Hands** (gloves): an enemy you hit before it noticed you can't cast or call for 3 turns.
  - **Blank Face** (ring): enemies that lose sight of you stop searching after 2 turns.
- **Scolding:** your steps ring like bells for 20 turns.
- **Wrath:** she closes a door, somewhere, very loudly. The whole floor wakes up.

### Veshka, the Green Mother

She loves everything, far too much. She is just as proud of the thing eating you. *"You're thin. Is that a sword wound? Sit down. Eat something."*

- **Passive, Redcaps:** every fifth kill leaves a mushroom. Step on it to heal 6%.
- **Active, Supper:** heal 25% of your health over 5 turns. You are slowed meanwhile, because you don't run after a meal.
- **Active, Thicket:** a hedge 5 tiles wide for 6 turns. Whoever pushes through is hurt and bleeds.
- **Last gift, Second Helping:** once per floor, Supper comes by itself when you fall below a quarter of your health, and doesn't slow you.
- **Relics, pick one:**
  - **Green Thumb** (gloves): every enemy that dies poisoned or bleeding leaves a mushroom.
  - **Kitchen Apron** (belt): a healing potion heals again five turns later, half as much.
  - **Thorn Ring** (ring): every third melee hit or shot makes the enemy bleed.
- **Scolding:** she feeds you anyway. Slowed for 8 turns, no healing.
- **Wrath:** you are rooted for 3 turns, and every enemy in sight is healed. They are her children too.

### Aldren, the Last Candle

He guards the light because he is afraid of the dark, and he is very tired. *"Hm? No, no. I was awake."*

- **Passive, Candlelight:** in every fight, the first blow that would take more than a third of your health takes only a third.
- **Active, Flare:** everyone within 4 tiles is blinded for 2 turns, and everything that hides is shown.
- **Active, Leave a Light:** a candle on the ground for 10 turns. Enemies that aren't fighting you walk to it, like moths.
- **Last gift, Dawn:** once per floor, for 10 turns, the whole floor is as bright as day. You see everything, and the undead burn. Everything sees you too.
- **Relics, pick one:**
  - **Night Lamp** (amulet): Candlelight works twice in every fight.
  - **Long Watch** (cape): nothing within 5 tiles of you can hide.
  - **Sleepless Ring** (ring): Flare also burns the undead and holds everyone else in place for a turn.
- **Scolding:** he looks away. You see 3 tiles less far for 20 turns.
- **Wrath:** he falls asleep, and the next floor is dark.

### Ozmund, the Unfinished Sentence

He forgot how the first spell ends. *"And then the light... no. The light then... wait."*

- **Passive, New Idea:** the first time you use an ability or spell in a fight, it recharges 25% faster.
- **Active, Never Mind:** every enemy in sight forgets what it was about to do. Arrows, spells, charges and slams that were announced don't come. Bosses only once per fight.
- **Active, Footnote:** your last ability or spell happens once more at half strength.
- **Last gift, the First Spell:** once per floor, for 3 turns, your abilities and spells don't start to recharge.
- **Relics, pick one:**
  - **Bookmark** (amulet): on every floor one of your buttons is marked and recharges twice as fast.
  - **Inky Ring** (ring): the first scroll you read on each floor isn't used up.
  - **Dog-Eared Cape** (cape): when an enemy spell misses you, your longest waiting time gets 2 turns shorter.
- **Scolding:** he mixes something up. Two of your buttons trade places for 20 turns.
- **Wrath:** he forgets one of your abilities. It is gone for a floor.

### Hroth, the Loud

A showman who can't bear an empty room. *"ONLY FOUR? WAIT THERE. I'LL FETCH MORE."*

- **Passive, Showman:** 3% more damage for each enemy that is fighting you, up to 15%.
- **Active, Duel:** point at one enemy. For 5 turns the others stand in a ring and watch. Nobody else attacks you, and you can't hit anybody else.
- **Active, Encore:** an enemy that died in the last 3 turns gets up again with half its health. No experience and no Favour, but beating it again makes your class abilities ready.
- **Last gift, Standing Ovation:** once per floor, when three or more are fighting you, nothing can stun, root, slow or push you for 5 turns, and the crowd throws you a potion.
- **Relics, pick one:**
  - **The Loud Shirt** (cape): everyone who sees you comes for you, and their first blow always misses.
  - **Champion's Belt** (belt): 3% more damage for each Champion you have beaten in this run, up to 30%.
  - **Spotlight** (amulet): only the enemy you hit last hurts you fully. All others deal 25% less.
- **Scolding:** the crowd boos, and half the floor hears it.
- **Wrath:** he sends a guest. A Champion comes looking for you.

### Ulla, Who Counts Scars

An old soldier who is proud of every wound, yours too. She has never understood that they hurt. *"Oh, that's a lovely one. Who gave you that?"*

- **Passive, Thick Skin:** each time a blow takes more than a fifth of your health, you take 10% less damage for the rest of that fight, up to 30%.
- **Active, Walk It Off:** ends poison, bleeding, burning, slows and stuns, and gives back half of what the last blow took.
- **Active, Tell the Story:** you show your scars. Everyone within 3 tiles is afraid of you for 3 turns. It only works while you are below half of your health, and bosses ignore it.
- **Last gift, One More Scar:** once per floor, a blow that would kill you leaves you at 1 health. Not in boss fights.
- **Relics, pick one:**
  - **Dented Medal** (amulet): the first time you fall below half of your health in a fight, your longest waiting ability is ready again.
  - **Old Bandages** (gloves): poison, bleeding and burning can't take you below a quarter of your health.
  - **Marching Boots** (boots): you are 15% faster while you are below half of your health.
- **Scolding:** "Let it heal by itself." All healing is halved for 20 turns.
- **Wrath:** all your old wounds open at once. You lose half of the health you have, but you can't die from it.

### Tamsin, Keeper of Yesterdays

She keeps what others throw away, and can't let go. *"You dropped this, love. It was a Tuesday."*

- **Passive, Kept Moments:** your Echo has all of your health instead of half.
- **Active, Give It Back:** the damage you took in your last rewound turns happens after all, to one enemy you choose.
- **Active, Lend Me Tomorrow:** take 2 turns at once. You lose 1 turn, 5 turns later. She will remind you.
- **Last gift, the Day That Was:** once per floor, your health and your place are what they were 10 turns ago. Everyone else stays as they are. Not in boss fights.
- **Relics, pick one:**
  - **Old Locket** (amulet): Give It Back hits every enemy in sight, at half strength.
  - **Mended Shawl** (cape): when your Echo fades, what is left of its health heals you, up to 20%.
  - **Ring of Second Thoughts** (ring): the first ability or spell after a rewind is ready again at once.
- **Scolding:** one Time Sand is stuck until the next floor.
- **Wrath:** she returns something you lost. The toughest enemy you killed on the last floor is back.

### Pim, the Bored

He has seen everything twice. *"Do something. No, not that. I've seen that. Today I like walls, and I can't stand potions."*

- **Passive, Hats:** one monster per floor wears a hat. It drops something better than usual. It also drops the hat.
- **Active, Do Something:** one of six strange effects. The button always shows which one is next.
- **Active, Swap:** pick two creatures, and you can be one of them. They trade places, health or ailments. The button shows which is next.
- **Last gift, Paying Attention:** you pick his two likes of the floor from four.
- **Relics, pick one:**
  - **A Very Small Hat** (amulet): has a different trait on every floor. It hangs on a string.
  - **Odd Socks** (boots): in each fight you are either 15% faster or hit 15% harder. You are told which.
  - **Somebody Else's Ring** (ring): has the same trait as one of your other worn pieces, a new one on every floor.
- **Scolding:** a prank, such as every item in your bag having a silly name for a while.
- **Wrath:** something you wear is now a hat. It turns back after a floor.

### Numbers and limits for the powers

New in this draft, after comparing every power with the game as it is now. Recharge times are for a hero without bonuses.

| God | Power | Reach | Recharge | Limits |
|---|---|---|---|---|
| **Gorrum** | Fresh Off the Anvil | – | – | Counts once for each *kind* of item, so a second plain Iron Sword is not new. What you wore when you joined isn't new either |
| | Set the Anvil | 5 tiles | 25 turns | Never on stairs or on somebody. Arrows and spells stop at it |
| | Temper | You | 25 turns | At most +15 Defense |
| **Hush** | Forget | 6 tiles | 25 turns | A thief forgets you but keeps what it took |
| **Veshka** | Supper | You | 30 turns | Poison and bleeding don't stop it |
| | Thicket | 6 tiles | 25 turns | You are hurt too if you walk through it. It doesn't block arrows |
| **Aldren** | Flare | 4 tiles around you | 25 turns | Bosses are blinded for 1 turn |
| | Leave a Light | 5 tiles | 25 turns | Sleepers stay asleep, and bosses ignore it |
| **Ozmund** | Never Mind | Everyone in sight | 30 turns | Arrows that already fly still hit |
| | Footnote | The same target, or the nearest enemy | 30 turns | Never repeats itself or another god's power |
| **Hroth** | Encore | 8 tiles | 30 turns | Never a boss |
| **Ulla** | Walk It Off | You | 25 turns | – |
| | Tell the Story | 3 tiles around you | 25 turns | Champions are afraid for 1 turn |
| **Tamsin** | Give It Back | 8 tiles | 20 turns | Each rewind can be given back once, at most as much as your full health |
| | Lend Me Tomorrow | You | 30 turns | Not while you still owe a turn |
| **Pim** | Do Something | You | 20 turns | See the list below |
| | Swap | 6 tiles | 25 turns | Never a boss. Health moves by at most 30% of yours, or it would be the best heal in the game |

**Pim's six effects,** in a random order that repeats once all six have come: everyone nearby changes places. Every enemy in sight dances for 2 turns. A potion appears in your bag. You shrink, and the next three attacks miss you. The nearest enemy gets a hat and forgets why it was angry. All doors on the floor open at once.

**Who did it?** For Veshka, the last damage decides. A burning enemy that bleeds to death counts as bleeding.

**Rewinding with Tamsin:** her Favour doesn't go back when you rewind, neither what you earned nor what you lost. She is the only god who remembers.

**How often there is something to like,** counted in 40 generated Dungeons:

| Share of floors with | Dungeon 1 to 5 | Dungeon 6 to 9 | Dungeon 10 to 14 |
|---|---|---|---|
| Magic or better gear on the floor (Gorrum) | 78% | 84% | 86% |
| A tome (Ozmund) | 46% | 48% | 52% |
| A Champion (Aldren, Hroth, Ulla) | 70% | 100% | 100% |
| An undead (Aldren) | 12% | 70% | 85% |
| Someone asleep (Hush) | 93% | 92% | 93% |

Only Aldren is slow at first, when his altar stands on Dungeon 4 or 5.

## 3. Rivals

| Pair | Why |
|---|---|
| **Hush and Hroth** | She put out the lights in the middle of his best show |
| **Aldren and Hush** | He can't stand what happens in the dark |
| **Tamsin and Pim** | She keeps everything that ever happened, he has seen it all twice |
| **Gorrum and Ozmund** | Ozmund keeps bringing him plans without an ending |
| **Veshka and Ulla** | "Sit down and eat." "It's only a scratch." |
| **Veshka and Aldren** | "A candle, dear? Near my *trees*?" |
| **Pim and everybody** | He sits on their pedestals |

Some of this is already in the likes and dislikes. Hush likes kills on enemies that never noticed you, and both Hroth and Aldren dislike them. In play, passing a rival's altar starts a short quarrel between the two, and now and then the rival makes you an offer: come over and start at 20 instead of 10. Your old god's wrath still falls.

One thing everyone knows and nobody says: **Tamsin knows how Ozmund's sentence ends.** If she told him, he would stop visiting.

## 4. The destroyed idols

*Story idea:* Granth smashed them, because they want to be the only god down here. An altar is an idol that Granth missed.

| God | What is left |
|---|---|
| Gorrum | A cracked anvil with one perfect nail on it |
| Hush | A veiled head with a finger where the lips would be |
| Veshka | A headless mother, moss growing out of the neck |
| Aldren | A stone hand holding a candle that still burns |
| Ozmund | A tablet that breaks off in the middle of a word |
| Hroth | A huge open mouth, everything else is gone |
| Ulla | An old soldier covered in carved tally marks. One mark is fresh |
| Tamsin | A woman holding half an hourglass, the sand frozen in the air |
| Pim | Undamaged. He is leaning on somebody else's pedestal |

## 5. Why this can be balanced

- **One table** (section 1) sets the pace for all nine. If gods come too early, one number changes.
- **The limits per floor** make Favour predictable. Nobody earns more than 7 per floor, however many enemies there are.
- **Every slot has the same worth** for each god: a passive is worth about half a boss perk, an active recharges in 20 to 30 turns, a last gift works about once per floor, and a relic is as strong as a boss unique.
- **No god is for one class only.** Each has at least one like that every class can do. Some pairs are uncomfortable, such as Veshka with a fire Elementalist, and that is allowed.

**Rules for new ideas:** a like must be something that the game can see for certain, happens a few times per floor, and is a choice. A dislike must be something that you sometimes *want* to do, or it is no temptation. It should rarely happen by accident.

## 6. How the numbers were checked

These are not the project's tests, and no god was in the game. A small throwaway program played the normal game by itself, exploring and hitting whatever it saw, and counted how often things happen on a floor. It played 141 floors as a Warrior and as a Rogue. It used no abilities and got its health back when nearly dead, so the numbers are only a rough guide.

| Per floor | Dungeon 1 to 5 | Crypts |
|---|---|---|
| Enemies killed | 12 to 13 | 28 to 31 |
| Kills while two or more others fight you | 1 to 2 | 8 to 9 |
| Champions beaten | 0.5 to 0.7 | 1 |

**What it was good for:** the Crypts have more than twice as many enemies, so without a limit most gods would pay far too much there. That is why all likes together stop at +4 per floor.

| Favour earned per floor | Dungeon | Crypts |
|---|---|---|
| Hroth | 2.9 to 3.6 | 6.8 to 6.9 |
| Aldren | 4.1 to 5.1 | 6.9 |

The other seven gods are still guesses, because this program doesn't sneak, rewind, use potions or change its gear.

## 7. What needs care

- **Tamsin's Favour** can't live in the world like the others, because rewinding would undo it. It belongs next to the Sands.
- **Encore** may not be used to farm anything: no experience, loot or Favour, and its reward only once per fight.
- **Close to a class:** Leave a Light is a cousin of the Rogue's Decoy, and Thicket of Caltrops. They should feel different in play, or change.
- **Heroes without a god** must still be able to win. A devout hero has about as much extra as two boss rewards, so later floors may not be tuned to need it.

**Suggested order**

1. The **second actives of Hroth and Hush**, then **Gorrum, Aldren and Veshka** with likes, passives and both actives.
2. **Ozmund, Ulla and Pim,** the same way.
3. **Tamsin**, because of time.
4. For all nine together: **last gifts, relics, scolding and wrath.**
5. The [Sanctuary](SANCTUARY_DESIGN.md) with the first portal, then rivals and idols.

## 8. Answered questions

One relic per run, it slips off below 60 Favour, a rewind undoes a mistake except with Tamsin, and Paladins start at 20.

**Put aside:** Bram, the Lost Traveller, who was replaced by Ulla. The minigames of the second draft and the Quarrel, a scene in which your answer changes an ability. All of them are in the history of this file.
