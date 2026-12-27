"""
Classes or Structs:
    SkillLines: Builds the numbered lines under the description of a skill.

Purpose:
    This module gives every spell and ability the same list of numbers.
    Damage and effects come first, then the cost, the cooldown, the range and the area.
    A requirement is only named while the hero does not meet it.

Description:
    SkillLines asks the rules for facts and prices and colours them by their meaning.
    A skill that is still recharging shows the turns that are left in red.
    Lines without a value are left out, so a simple skill keeps a short tooltip.
"""

from __future__ import annotations

from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, HELP, PLAIN, Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.game_rules import GameRules
from aog.ui.facts.spell_facts import SpellFacts
from aog.ui.theme.constants import BODY, GAIN, LOSS, MANA_TEXT, MUTED, SAND
from aog.ui.tooltip import Line

TONES = {HARM: SAND, HELP: GAIN, PLAIN: BODY}
AREA = "Area"


class SkillLines:
    @classmethod
    def spell(cls, world: World, rules: GameRules, key: str) -> list[Line]:
        template, player = rules.content.spells[key], world.player
        facts = SpellFacts(DamageForecast(rules.stats), world, player, template)
        cost = rules.spells.cost_label(player, key)
        lines = [*cls._facts(facts.lines()), cls._cost(cost)]
        lines += cls._cooldown(template.cooldown, world.cooldowns.get(key, 0))
        if not template.is_self_cast:
            lines.append((f"Range: {FactText.tiles(template.range)}", MUTED))
        area = facts.area()
        if area:
            lines.append((f"{AREA}: {area}", MUTED))
        if rules.spells.failure.chance(player, template):
            lines.append((rules.spells.failure.label(player, template), LOSS))
        return lines

    @classmethod
    def ability(cls, world: World, rules: GameRules, ability: BaseAbility) -> list[Line]:
        abilities, player = rules.abilities, world.player
        facts = abilities.facts(world, player, ability)
        lines = cls._facts(tuple(fact for fact in facts if fact.label != AREA))
        if ability.hp_cost_pct:
            lines.append(cls._cost(f"{abilities.blood_cost(player, ability)} HP"))
        if ability.once_per_floor:
            lines.append(("Once per floor", MUTED))
        wait = world.cooldowns.get(ability.key, 0)
        lines += cls._cooldown(abilities.pace(player, ability), wait)
        reach = ability.reach_text(player)
        if reach:
            lines.append((f"Range: {reach}", MUTED))
        return lines + [(fact.text, MUTED) for fact in facts if fact.label == AREA]

    @staticmethod
    def _facts(facts: tuple[Fact, ...]) -> list[Line]:
        return [(fact.text, TONES[fact.tone]) for fact in facts]

    @staticmethod
    def _cost(label: str) -> Line:
        return f"Cost: {label}", LOSS if label.endswith("HP") else MANA_TEXT

    @staticmethod
    def _cooldown(turns: int, wait: int) -> list[Line]:
        """Nothing for a skill that can be used every turn."""
        if wait:
            return [(f"Cooldown: {FactText.turns(max(turns, wait))} ({wait} left)", LOSS)]
        return [(f"Cooldown: {FactText.turns(turns)}", MUTED)] if turns > 1 else []
