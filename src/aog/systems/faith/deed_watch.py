"""
Classes or Structs:
    DeedWatch: Reads the events of an action and tells the hero's god what happened.

Purpose:
    This module finds the deeds that only show in the events of an action.
    It covers blows, potions, scrolls, tomes, new gear and enchanting.
    One reader for all gods keeps the commands and effects free of questions about Favour.

Description:
    DeedWatch is called by FaithSystem after every action, and writes deeds into the
    FaithComponent.
    The ledger later ignores every deed that the hero's god doesn't care about.
    It also keeps the last blow, which Walk It Off gives back.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.gear_enchanted_event import GearEnchantedEvent
from aog.events.item_equipped_event import ItemEquippedEvent
from aog.events.item_used_event import ItemUsedEvent
from aog.systems.faith import constants as c
from aog.systems.faith.fresh_gear import FreshGear
from aog.systems.faith.power_memory import PowerMemory
from aog.systems.noise_system import NoiseSystem
from aog.systems.stats_system import StatsSystem


class DeedWatch:
    def __init__(self, content: ContentRegistry, stats: StatsSystem) -> None:
        self._content = content
        self._stats = stats

    def read(self, world: World, events: list[BaseEvent]) -> None:
        hero, faith, used = world.hero, world.hero.faith, ""
        assert faith is not None
        for event in list(events):
            if isinstance(event, AttackHitEvent) and event.defender == hero.eid:
                self._struck(hero, event.damage)
            elif isinstance(event, ItemUsedEvent) and event.eid == hero.eid:
                used = event.item_key
                self._used(world, used)
            elif isinstance(event, EntityHealedEvent) and event.eid == hero.eid:
                if used.startswith("potion") and event.amount > 0:
                    faith.tell(c.SELF_HEALED)
                    self._leftovers(hero, used, event.amount)
                    used = ""
            elif isinstance(event, GearEnchantedEvent) and used != c.TRANSFER_SCROLL:
                faith.tell(c.GEAR_ENCHANTED)
            elif isinstance(event, ItemEquippedEvent) and event.eid == hero.eid:
                longer = self._stats.modifiers.of(hero).get(mk.MEASURING_RING)
                if FreshGear.put_on(hero, event.item_key, self._content, longer):
                    faith.tell(c.BETTER_MATERIAL)
        belled = c.BELLED in hero.status.buffs
        if belled and any(isinstance(e, EntityMovedEvent) and e.eid == hero.eid for e in events):
            NoiseSystem.ring(world, hero.position.point, events)

    def _leftovers(self, hero: Entity, potion: str, amount: int) -> None:
        """A Kitchen Apron keeps half of a healing potion for later."""
        if potion == c.HEALING_POTION and self._stats.modifiers.of(hero).has(mk.KITCHEN_APRON):
            assert hero.faith is not None
            hero.faith.apron = max(1, amount // 2)
            hero.status.buffs[c.APRON] = c.APRON_TURNS

    def _struck(self, hero: Entity, amount: int) -> None:
        assert hero.faith is not None
        if amount <= 0:
            return
        hero.faith.last_blow = amount
        if amount * c.HEAVY_BLOW_PART > self._stats.max_hp(hero):
            hero.faith.tell(c.HEAVY_BLOW)

    def _used(self, world: World, key: str) -> None:
        assert world.hero.faith is not None
        if self._content.item(key).kind == "tome":
            world.hero.faith.tell(c.POWER_LEARNED)
        else:
            PowerMemory.note(world, key)
