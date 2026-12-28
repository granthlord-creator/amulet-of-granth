"""
Classes or Structs:
    BloodBurst: The Blood Warlock's Echo, which bursts at its end and heals the Warlock.

Purpose:
    This module makes the end of the Echo the moment everybody waits for.
    It hurts all enemies around it, whether it faded or was cut down.
    Its blood really heals, which is the one exception to blood only paying back debt.

Description:
    BloodBurst is a class Echo Strategy that acts in the end hook and repeats turns before.
    The blast belongs to the hero, so it hits at its own strength and curses share it.
    Blood Twin calls the Blood Harvest ability without spending it or the curses.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.echo_state import EchoState
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.echo_burst_event import EchoBurstEvent
from aog.systems.abilities.blood_harvest_ability import BloodHarvestAbility
from aog.systems.crafts.constants import CURSE_BLEED, CURSE_LIMIT, REFUND_PCT
from aog.systems.crafts.curse_rules import CurseRules
from aog.systems.echo.constants import (
    BLOOD_COLOR,
    BURST_HEAL_PCT,
    BURST_POWER,
    BURST_RADIUS,
    WIDE_BURST_RADIUS,
)
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho
from aog.world.blast_area import BlastArea


class BloodBurst(BaseClassEcho):
    key = "blood_warlock"
    farewell = "Your Echo swells and bursts!"

    def end(self, world: World, echo: EchoState, events: list[BaseEvent], fell: bool) -> None:
        hero, mods = world.hero, self.mods(world)
        radius = WIDE_BURST_RADIUS if mods.has(mk.RED_RAIN) else BURST_RADIUS
        center = echo.body.position.point
        area = BlastArea.square(world.game_map, center, radius)
        events.append(EchoBurstEvent(*center, radius, BLOOD_COLOR, self.key))
        power, dealt = self.kit.stats.ability_damage(hero, BURST_POWER), 0
        caught = [m for m in world.monsters() if m.position.point in area]
        for monster in sorted(caught, key=lambda m: m.eid):
            if monster.alive:
                dealt += self.kit.combat.spell_hit(world, hero, monster, power, events)
        share = 100 if mods.has(mk.FEAST) else BURST_HEAL_PCT
        healed = self.kit.combat.heal(hero, dealt * share // 100, events)
        if healed:
            world.log(f"The blood flows back to you and heals {healed}.", heard=True)
        if mods.has(mk.OPEN_VEINS):
            self._curse(world, [m for m in caught if m.alive], events)
        if mods.has(mk.BLOOD_TWIN):
            harvest = self.kit.abilities.get(BloodHarvestAbility.key)
            assert isinstance(harvest, BloodHarvestAbility)
            harvest.reap(world, hero, events)

    def _curse(self, world: World, foes: list[Entity], events: list[BaseEvent]) -> None:
        hero = world.hero
        power = self.kit.stats.ability_damage(hero, CURSE_BLEED)
        repays = max(1, self.kit.stats.max_hp(hero) * REFUND_PCT // 100)
        for foe in sorted(foes, key=lambda m: (not CurseRules.is_cursed(m), m.eid)):
            full = len(CurseRules.cursed(world)) >= CURSE_LIMIT
            if full and not CurseRules.is_cursed(foe):
                return
            CurseRules.lay(foe, power, repays, events)
