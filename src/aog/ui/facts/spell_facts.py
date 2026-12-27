"""
Classes or Structs:
    SpellFacts: Lists what a spell does in numbers.

Purpose:
    This module reads the effects of a spell from its data and puts them into facts.
    Nobody has to write a number into a description, so none of them can be wrong.
    A new spell in the data file explains itself without any code.

Description:
    SpellFacts keeps one small method for each effect type and calls them in the order of the data.
    Damage comes from the DamageForecast, so gear, wounds and buffs of the hero count.
    Effects of a zone repeat every turn, and effects on every victim are named only once.
"""

from __future__ import annotations

from collections.abc import Callable

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.content.spell_template import SpellTemplate
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.constants import HEX_DAMAGE_PCT
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, HELP, Fact
from aog.systems.facts.fact_text import FactText
from aog.ui.keywords.buff_text import BuffText

DOT_LABELS = {"burn": "Burn", "venom": "Poison", "rot": "Poison", "blood": "Bleed"}
CONDITION_LABELS = {"slowed": "Slow", "rooted": "Root", "frozen": "Stun"}


class SpellFacts:
    def __init__(
        self, forecast: DamageForecast, world: World, player: Entity, template: SpellTemplate
    ) -> None:
        self._forecast = forecast
        self._world = world
        self._player = player
        self._template = template
        self._dealt = 0
        self._methods: dict[str, Callable[[SpellEffectSpec, bool], list[Fact]]] = {
            "damage": self._damage,
            "dot": self._dot,
            "chill": self._chill,
            "condition": self._condition,
            "chain": self._chain,
            "drain": self._drain,
            "heal_caster": self._heal,
            "detonate": self._detonate,
            "push": self._shift,
            "pull": self._shift,
            "buff": self._buff,
            "ward": self._ward,
            "restore_mana": self._mana,
            "zone": self._zone,
        }

    def lines(self) -> tuple[Fact, ...]:
        """Every fact of the spell; the time of a zone or a buff comes last."""
        template = self._template
        facts: list[Fact] = []
        for step in (*template.effects, *template.ground, *template.self_effects):
            facts += self._of(step)
        lasting = [fact for fact in facts if fact.label == "Duration"]
        plain = [fact for fact in facts if fact.label != "Duration"]
        return tuple(dict.fromkeys(plain + lasting))

    def area(self) -> str:
        """The tiles that the spell covers, or nothing when it is for a single creature."""
        template = self._template
        if template.shape == "self_area":
            return f"{FactText.square(template.radius)} around you"
        radius = template.radius if template.shape == "area" else template.burst
        return FactText.square(radius) if radius else ""

    def _of(self, step: SpellEffectSpec, lasting: bool = False) -> list[Fact]:
        method = self._methods.get(step.type)
        return method(step, lasting) if method is not None else []

    def _hit(self, power: int, bonus: int = 0) -> int:
        return self._forecast.spell(self._world, self._player, self._template, power, bonus)

    def _scaled(self, power: int) -> int:
        return self._forecast.scaled(self._player, self._template, power)

    @property
    def _each(self) -> str:
        """Words for spells whose thanks grow with the number of victims."""
        many = self._template.shape in ("area", "self_area", "line") or self._template.burst
        return " for each enemy" if many else ""

    def _damage(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        self._dealt = self._hit(step.num("power"))
        value, bonus = str(self._dealt), step.num("chilled_bonus")
        if lasting:
            value += " a turn"
        if bonus:
            value += f", or {self._hit(step.num('power'), bonus)} if slowed or frozen"
        return [Fact("Damage", value, HARM)]

    def _dot(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        label = DOT_LABELS[step.text("kind", "burn")]
        fact = FactText.lingering(label, self._scaled(step.num("power")), step.num("turns", 3))
        return [Fact(label, fact.value + ", stacks", HARM) if step.num("stack") else fact]

    def _chill(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        facts, chance = [Fact("Slow", FactText.turns(step.num("turns", 3)))], step.num("freeze")
        if chance:
            turns = FactText.turns(step.num("freeze_turns", 2))
            facts.append(Fact("Freeze", f"{chance}% chance, {turns}"))
        return facts

    def _condition(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        turns, chance = FactText.turns(step.num("turns", 3)), step.num("chance", 100)
        if step.text("key") == "hex":
            return [Fact("Damage taken", f"+{HEX_DAMAGE_PCT}% for {turns}", HARM)]
        odds = f"{chance}% chance, " if chance < 100 else ""
        return [Fact(CONDITION_LABELS[step.text("key")], odds + turns)]

    def _chain(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        power, hits = step.num("power"), []
        for _ in range(step.num("jumps", 1)):
            hits.append(str(self._hit(power)))
            power = max(1, power * step.num("falloff", 80) // 100)
        reach = FactText.tiles(step.num("radius", 3))
        return [Fact("Chain", f"{', then '.join(hits)} (up to {reach} apart)", HARM)]

    def _drain(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        pct = step.num("pct", 50)
        return [Fact("Heal", f"{self._dealt * pct // 100}{self._each} ({pct}%)", HELP)]

    def _heal(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        chained = any(effect.type == "chain" for effect in self._template.effects)
        each = " for each enemy" if chained else self._each
        return [Fact("Heal", f"{self._scaled(step.num('amount'))}{each}", HELP)]

    def _detonate(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        return [Fact("Damage", f"{step.num('pct', 100)}% of the harm still to come", HARM)]

    def _shift(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        return [Fact(step.type.capitalize(), FactText.tiles(step.num("distance", 1)))]

    def _buff(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        gain = BuffText.of(step.text("key")).removesuffix(".")
        return [Fact("Gain", gain, HELP), FactText.duration(step.num("turns", 10))]

    def _ward(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        shield = FactText.shield(self._scaled(step.num("power")))
        return [shield, FactText.duration(step.num("turns", 10))]

    def _mana(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        return [Fact("Mana", f"+{step.num('amount')}", HELP)]

    def _zone(self, step: SpellEffectSpec, lasting: bool) -> list[Fact]:
        facts = [fact for inner in step.effects for fact in self._of(inner, lasting=True)]
        return [*facts, FactText.duration(step.num("turns", 4))]
