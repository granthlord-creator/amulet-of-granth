"""
Classes or Structs:
    MonsterLines: Describes a creature under the mouse and everything that is happening to it.

Purpose:
    This module says how strong a creature is, what ails it and what it is up to.
    Good news for the hero is green and bad news is red, so no line needs a label for that.
    Every effect is named here with its turns, because nothing spells it out over the creature.

Description:
    MonsterLines reads the monster's stats from the rules and its effects from its status.
    Timed effects come from one table, and damage over time from another.
    HoverInspector draws the returned lines.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.constants import ARGUING, PATROLLING, RESIST_NAMES, SLEEPING, WORKING
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.rendering.constants import CHAMPION_BLUE
from aog.systems.afflictions.poison_rules import PoisonRules
from aog.systems.constants import (
    HEX_DAMAGE_PCT,
    MONSTER_BLEED_DAMAGE,
    SPIRIT_WARD,
    SPIRIT_WARD_PCT,
)
from aog.systems.crafts.decoy import Decoy
from aog.systems.defense_rules import DefenseRules
from aog.systems.elements.constants import SETTLED
from aog.systems.elements.element_marks import ElementMarks
from aog.systems.facts.fact_text import FactText
from aog.systems.game_rules import GameRules
from aog.ui.theme.constants import BODY as WHITE
from aog.ui.theme.constants import BRASS_LIGHT, GAIN, LOSS
from aog.ui.theme.constants import MUTED as GREY
from aog.ui.tooltip import Line

# What a timed effect does to the creature; the turns it still lasts follow.
EFFECTS: dict[str, str] = {
    "frozen": "Frozen",
    "rooted": "Rooted",
    "slowed": "Slowed",
    "fear": "Runs from you",
    "terrified": "Runs from you",
    "blinded": "Can't shoot, cast or find you",
    "disarmed": "Half damage, no shots",
    "hex": f"Takes {HEX_DAMAGE_PCT}% more damage",
    "melted": "No Defense",
    "sundered": "Half Defense",
    "battered": "Less Defense",
    "kindled": "Your next weapon hit deals 40% more",
    "falcon_mark": "Your next shot is a sure crit",
    "goaded": "Must fight you up close",
    "chained": "Can't leave the Holy Ground",
    "pressured": "Attacks its friends, or hurts you half as much",
    "numbed": "Deals 25% less damage",
    "doomed": "Your Echo will kill it",
    "dead_man": "Deals half damage",
    "forgetful": "Has forgotten you",
}
WARNINGS: dict[str, str] = {
    "hasted": "Hasted",
    "drummed": "Faster from the drums",
    "mourned": "Deals 25% more damage while a Mourner weeps",
    SPIRIT_WARD: f"Takes {SPIRIT_WARD_PCT}% less damage from direct hits",
    SETTLED: "Can't be frozen or rooted",
    "stone_proof": "Can't be turned to stone",
}
WOUNDS: dict[str, str] = {
    "burn": "Burn",
    "poison_dot": "Poison",
    "venom": "Venom",
    "rot": "Rot",
    "blood": "Bleed",
    "rend": "Bleed",
    "blood_curse": "Curse",
    "blade_poison": "Poison, more for every step",
}
PASTIMES = {
    SLEEPING: "Asleep",
    PATROLLING: "On patrol",
    WORKING: "Busy. It can't see behind its back",
    ARGUING: "Arguing, not paying much attention",
}


class MonsterLines:
    @classmethod
    def of(cls, world: World, rules: GameRules, monster: Entity) -> list[Line]:
        assert monster.monster is not None
        template = rules.content.monsters[monster.monster.kind]
        champion = monster.monster.champion
        defense = rules.stats.defense(monster)
        blocked = f" (-{DefenseRules.blocked(defense):.0f}% damage)" if defense else ""
        lines: list[Line] = [
            (monster.name, CHAMPION_BLUE if champion else LOSS if template.desc else WHITE),
            (f"Health: {monster.health.hp}/{rules.stats.max_hp(monster)}", WHITE),
            (f"Attack: {monster.combat.base_attack}", WHITE),
            (f"Defense: {defense}{blocked}", WHITE),
            (f"Speed: {rules.stats.speed(monster)}", WHITE),
        ]
        if template.element in RESIST_NAMES:
            lines.append((f"Half of its damage is {RESIST_NAMES[template.element]}", LOSS))
        if monster.monster.poison_resist:
            lines.append((f"Poison resistance: {monster.monster.poison_resist}%", LOSS))
        lines += cls._effects(monster)
        lines += cls._situation(world, rules, monster)
        lines += cls._champion(rules, monster)
        intent = cls._intent(monster)
        lines += [intent] if intent is not None else cls._awareness(world, rules, monster)
        if template.desc:
            lines.append((template.desc, GREY))
        return lines

    @staticmethod
    def _effects(monster: Entity) -> list[Line]:
        """Everything that wears off, with the turns it still lasts."""
        status, lines = monster.status, []
        wounds = [(WOUNDS[k], k, v[0], v[1]) for k, v in status.dots.items() if k in WOUNDS]
        if status.poison_turns:
            wounds.append(("Poison", "poison", status.poison, status.poison_turns))
        if status.bleed_turns:
            harm = status.bleed * MONSTER_BLEED_DAMAGE
            wounds.append(("Bleed", "bleed", harm, status.bleed_turns))
        for label, kind, power, turns in wounds:
            fact = FactText.lingering(label, PoisonRules.felt(monster, kind, power), turns)
            lines.append((fact.text, GAIN))
        for table, color in ((EFFECTS, GAIN), (WARNINGS, LOSS)):
            for key, text in table.items():
                if key in status.buffs:
                    lines.append((f"{text}: {FactText.turns(status.buffs[key])}", color))
        return lines

    @staticmethod
    def _situation(world: World, rules: GameRules, monster: Entity) -> list[Line]:
        lines: list[Line] = []
        mark = ElementMarks.of(monster)
        if mark:
            lines.append((f"{mark.capitalize()} mark: reacts to another element", GAIN))
        if Decoy.lure(world, monster) is not None:
            lines.append(("Attacks your decoy", GAIN))
        if monster.awareness.wary and rules.combat.traits(world.player).has(mk.BACKSTAB):
            lines.append(("Wary: backstabs are half as strong", LOSS))
        return lines

    @staticmethod
    def _champion(rules: GameRules, monster: Entity) -> list[Line]:
        champion = monster.monster.champion if monster.monster is not None else None
        if champion is None:
            return []
        book = rules.content.champions
        traits = [book.trait(key) for key in (*champion.modifiers, champion.power)]
        lines: list[Line] = [(f"{trait.name}: {trait.desc}", CHAMPION_BLUE) for trait in traits]
        if champion.sand:
            lines.append((f"Holds your Time Sands: {champion.sand}", LOSS))
        if champion.returned:
            lines.append(("Can't turn back time again", GAIN))
        return lines

    @staticmethod
    def _intent(monster: Entity) -> Line | None:
        """What the hero has to know before anything else."""
        assert monster.monster is not None
        brain = monster.monster.brain
        if brain.is_calling:
            return "About to wake everything nearby. Stop it!", LOSS
        if brain.drumming:
            return "Its drum speeds up its friends", LOSS
        if brain.ringing:
            return "Its bell rings next turn. Stop it!", LOSS
        if monster.monster.purse:
            return f"Has {monster.monster.purse} of your gold. Kill it to get it back", LOSS
        if monster.monster.carried:
            return "Has your stolen item. Kill it to get it back", LOSS
        return ("Runs for help", BRASS_LIGHT) if brain.flee_turns > 0 else None

    @staticmethod
    def _awareness(world: World, rules: GameRules, monster: Entity) -> list[Line]:
        assert monster.monster is not None
        if monster.awareness.aware:
            return [("It has noticed you", LOSS)]
        doing = PASTIMES.get(monster.monster.pastime.kind)
        chance = round(rules.stealth.notice_chance(world, monster))
        lines: list[Line] = [(doing, GAIN)] if doing else []
        lines.append((f"{chance}% to notice you this turn", GAIN))
        if monster.awareness.suspicion:
            lines.append(("Growing suspicious", BRASS_LIGHT))
        return lines
