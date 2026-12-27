"""
Classes or Structs:
    ManaEffect: Item effect that gives back half of the hero's mana.

Purpose:
    This module gives casters a way to keep going when their mana runs dry.
    A Blood Warlock has no mana, so the potion heals that hero instead.
    A known potion is refused while there is nothing to give back.

Description:
    ManaEffect is a Strategy registered with the ItemEffectRegistry.
    Better brews and belts raise the amount like they do for a healing potion.
    The status event only feeds the picture and the sound.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.mana.mana_system import ManaSystem
from aog.systems.stats_system import StatsSystem

MANA_SHARE, BLOOD_SHARE = 2, 4
REFRESHED = "refreshed"


class ManaEffect(BaseItemEffect):
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats
        self._mana = ManaSystem(stats)

    def waste(self, player: Entity) -> str | None:
        if self._stats.modifiers.of(player).has(mk.BLOOD_MAGIC):
            full = player.health.hp >= self._stats.max_hp(player)
            return "You are already at full health." if full else None
        full = self._mana.current(player) >= self._mana.max_mana(player)
        return "Your mana is already full." if full else None

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        mods = self._stats.modifiers.of(player)
        power = max(0, 100 + mods.get(mk.POTION_POWER))
        if mods.has(mk.BLOOD_MAGIC):
            top = self._stats.max_hp(player)
            power = power * (100 - mods.get(mk.PROUD)) // 100
            healed = min(top - player.health.hp, max(1, top * power // (100 * BLOOD_SHARE)))
            player.health.hp += healed
            events.append(EntityHealedEvent(player.eid, healed))
            world.log("The magic turns to blood in your veins.")
            return
        amount = max(1, self._mana.max_mana(player) * power // (100 * MANA_SHARE))
        restored = self._mana.restore(player, amount)
        events.append(StatusAppliedEvent(player.eid, REFRESHED, restored))
        world.log(f"You gain {restored} mana.")
