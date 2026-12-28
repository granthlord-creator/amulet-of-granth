"""
Classes or Structs:
    SpellHarm: Routes spell damage and healing for player and monster casters alike.

Purpose:
    This module hides the difference between a player casting at monsters and a monster casting.
    Player spells go through CombatSystem so traits, experience and kill effects all apply.
    Resistances lower monster spells, Defense and shields stop arrows, and either side can heal.

Description:
    SpellHarm is a small Facade over CombatSystem, AfflictionSystem, StatsSystem and FovSystem.
    Enemies are always listed in entity id order, which keeps every spell deterministic.
    The scale method turns Intelligence and level, or monster depth, into a power percentage.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.spell_template import SpellTemplate
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.champions.constants import WARDED_PCT
from aog.systems.combat_system import CombatSystem
from aog.systems.constants import MONSTER_BUFFS
from aog.systems.crafts.blood_price import BloodPrice
from aog.systems.defense_rules import DefenseRules
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.fov_system import FovSystem
from aog.systems.habits.constants import KINDLED
from aog.systems.habits.spell_habits import SpellHabits
from aog.systems.mana.mana_system import ManaSystem
from aog.systems.noise_system import NoiseSystem
from aog.systems.spells.constants import (
    ARROW_STYLE,
    SCALE_BASE,
    SCHOOL_ELEMENTS,
)
from aog.systems.spells.spell_context import SpellContext
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.systems.trinkets.guard_traits import GuardTraits
from aog.systems.wound_rules import PHYSICAL, WoundRules


class SpellHarm:
    def __init__(
        self,
        combat: CombatSystem,
        afflictions: AfflictionSystem,
        stats: StatsSystem,
        fov: FovSystem,
    ) -> None:
        self.combat = combat
        self.afflictions = afflictions
        self.stats = stats
        self.fov = fov
        self.mana = ManaSystem(stats)

    def scale(self, caster: Entity) -> int:
        if caster.is_player and caster.progression is not None:
            return self.stats.ability_pct(caster)
        return SCALE_BASE

    def taste(self, caster: Entity, template: SpellTemplate) -> int:
        """Percent of its strength that a Fussy item leaves this spell."""
        if not caster.is_player:
            return SCALE_BASE
        return SpellHabits.school_pct(self.stats.modifiers.of(caster), template.schools)

    @staticmethod
    def enemies(world: World, caster: Entity) -> list[Entity]:
        if caster.is_player:
            return sorted(world.monsters(), key=lambda m: m.eid)
        return world.party()

    @staticmethod
    def is_enemy(caster: Entity, target: Entity) -> bool:
        return target.alive and target.is_player != caster.is_player

    def damage(self, ctx: SpellContext, victim: Entity, amount: int) -> int:
        world, caster = ctx.world, ctx.caster
        if not victim.alive or amount <= 0:
            return 0
        loud = ctx.template.style != ARROW_STYLE
        if caster.is_player and not victim.is_player:
            amount = BloodPrice.raised(caster, self.stats, amount)
            dealt = self.combat.spell_hit(world, caster, victim, amount, ctx.events, loud)
            spell = f"{EchoRules.owner(caster)} {ctx.template.name}"
            world.log(f"{spell} hits the {victim.name} for {dealt}.", heard=True)
            self._harvest(ctx, victim)
        else:
            amount += ChampionRules.spell_might(caster)
            if not loud and self._arrow_stopped(ctx, victim, amount):
                return 0
            amount, who = self._resisted(ctx, victim, amount), EchoRules.victim(victim)
            spell = f"The {caster.name}'s {ctx.template.name}"
            if amount <= 0:
                world.log(f"{spell} does not hurt {who}.", heard=True)
                return 0
            name, kind = ctx.template.name, self._damage_kind(ctx.template)
            dealt = self.afflictions.harm(
                world, caster, victim, amount, ctx.events, name, kind
            )
            world.log(f"{spell} hits {who} for {dealt}.", heard=True)
            self.combat.champion_hits.on_hurt(world, caster, victim, dealt, ctx.events)
            if loud:
                NoiseSystem.ring(world, victim.position.point, ctx.events)
        ctx.dealt += dealt
        return dealt

    @staticmethod
    def _damage_kind(template: SpellTemplate) -> str:
        """The damage type of a monster's spell; arrows of the wind school are plain arrows."""
        plain = not template.schools or template.schools[0] == "wind"
        return PHYSICAL if plain and template.style == ARROW_STYLE else template.schools[0]

    def _harvest(self, ctx: SpellContext, victim: Entity) -> None:
        """What an orb and the traits of magic gear make of a spell that hit."""
        mods = self.stats.modifiers.of(ctx.caster)
        if victim.alive:
            if mods.has(mk.KINDLED):
                victim.status.buffs[KINDLED] = MONSTER_BUFFS[KINDLED].turns
            return
        SpellHabits.killed(
            ctx.world,
            ctx.caster,
            mods,
            self.mana,
            ctx.template.key,
            self.stats.max_hp(ctx.caster),
            ctx.events,
        )

    def _resisted(self, ctx: SpellContext, victim: Entity, amount: int) -> int:
        """Defense stops arrows, and resistances the element of a spell's first school."""
        if not victim.is_player:
            return amount
        if ctx.template.style == ARROW_STYLE:
            return DefenseRules.hit(amount, self.stats.derive(victim).defense)
        element = SCHOOL_ELEMENTS.get(ctx.template.schools[0], "")
        return IncomingHitRules.resist_element(amount, element, self.stats.derive(victim))

    def _arrow_stopped(self, ctx: SpellContext, victim: Entity, amount: int) -> bool:
        """A Monk sends the arrow back, and a shield may catch it."""
        if not victim.is_player:
            return False
        flow = self.combat.flow
        if flow.turn_arrow(ctx.world, ctx.caster, victim, amount, ctx.events):
            return True
        return self._shield_stops(ctx, victim, amount) or self._wind_takes(ctx, victim)

    def _wind_takes(self, ctx: SpellContext, victim: Entity) -> bool:
        if not GuardTraits.wind_takes(ctx.world, self.stats.derive(victim)):
            return False
        ctx.events.append(AttackMissedEvent(ctx.caster.eid, victim.eid))
        ctx.world.log(f"Your cape stirs, and the {ctx.caster.name}'s shot flies wide.")
        return True

    def _shield_stops(self, ctx: SpellContext, victim: Entity, amount: int) -> bool:
        """Whether the hero's shield catches a monster's arrow."""
        world = ctx.world
        if not victim.is_player or not IncomingHitRules.blocks(
            world.rng, self.stats.derive(victim)
        ):
            return False
        ctx.events.append(AttackMissedEvent(ctx.caster.eid, victim.eid))
        owner = "Your Echo's" if victim.is_echo else "Your"
        world.log(f"{owner} shield stops the {ctx.caster.name}'s {ctx.template.name}.", heard=True)
        self.combat.shield.block_arrow(world, ctx.caster, victim, amount, ctx.events)
        return True

    def lingering(self, victim: Entity, kind: str, power: int) -> int:
        """Power of damage over time after the player's resistances; monsters have none."""
        if not victim.is_player:
            warded = ChampionRules.has(victim, "warded")
            return max(1, power * (100 - WARDED_PCT) // 100) if warded and power > 0 else power
        return IncomingHitRules.lingering(power, kind, victim, self.stats.derive(victim))

    def heal(self, world: World, entity: Entity, amount: int, events: list[BaseEvent]) -> int:
        if not entity.alive or amount <= 0:
            return 0
        if entity.is_player:
            return self.combat.heal(entity, amount, events)
        healed = max(0, min(amount, entity.health.base_max_hp - entity.health.hp))
        if healed:
            entity.health.hp += healed
            events.append(EntityHealedEvent(entity.eid, healed))
        return healed

    def moved(self, world: World, entity: Entity) -> None:
        """Refresh sight after the player was moved by a spell."""
        if entity.is_player:
            self.fov.update(world)
