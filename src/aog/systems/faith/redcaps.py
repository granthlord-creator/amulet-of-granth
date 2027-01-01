"""
Classes or Structs:
    Redcaps: Grows Veshka's mushrooms and lets the hero eat them.

Purpose:
    This module carries Veshka's passive gift.
    Every fifth kill leaves a mushroom that heals whoever follows her.
    Healing has to be walked to, so it never replaces a potion in the middle of a fight.

Description:
    Redcaps is stateless and keeps the mushrooms of all floors in the FaithComponent.
    BaseCommand lets the hero eat after every action, as it does with gold.
    Another god's followers lose them, because the component is replaced.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.faith.constants import REDCAP, REDCAP_HEAL_PCT, REDCAP_KILLS
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.stats_system import StatsSystem


class Redcaps:
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def grow(self, world: World, victim: Entity) -> None:
        """Count a kill and plant a mushroom after every fifth."""
        faith, spot = world.hero.faith, victim.position.point
        if faith is None or not self._stats.modifiers.of(world.hero).has(mk.REDCAPS):
            return
        faith.kills += 1
        thumb = self._stats.modifiers.of(world.hero).has(mk.GREEN_THUMB)
        ripe = faith.kills % REDCAP_KILLS == 0 or (thumb and SetupTraits.is_festering(victim))
        if ripe and world.game_map.walkable[spot]:
            faith.redcaps.add((world.floor, *spot))
            world.log("A redcap pushes up through the floor.", heard=True)

    def eat(self, world: World, events: list[BaseEvent]) -> None:
        """Eat the mushroom underfoot, unless the hero isn't hungry."""
        hero, faith = world.hero, world.hero.faith
        here = (world.floor, *hero.position.point)
        if faith is None or here not in faith.redcaps:
            return
        most = self._stats.max_hp(hero)
        healed = min(most - hero.health.hp, max(1, most * REDCAP_HEAL_PCT // 100))
        if healed <= 0:
            return
        faith.redcaps.discard(here)
        hero.health.hp += healed
        world.log(f"You eat the redcap. It tastes of {healed} health.")
        events += [StatusAppliedEvent(hero.eid, REDCAP, 0), EntityHealedEvent(hero.eid, healed)]
