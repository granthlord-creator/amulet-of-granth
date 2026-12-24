"""
Classes or Structs:
    AmmoEffects: Applies the special effect of an arrow or bolt to what it hits or where it lands.

Purpose:
    This module gives each kind of ammunition its own identity beyond raw damage.
    Broadheads bleed, fire arrows burn, frost arrows slow or freeze, and poison keeps hurting.
    Rare ammunition can explode where it lands or drink the blood it spills.

Description:
    AmmoEffects is a Strategy table that maps an ammo_effect name to a small handler method.
    Damage over time and conditions use the AfflictionSystem, and blasts use CombatSystem.
    Random rolls use the world's seeded generator, so replays and rewinds repeat them exactly.
"""

from __future__ import annotations

from collections.abc import Callable

from aog.content.item_template import ItemTemplate
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.combat_system import CombatSystem
from aog.systems.constants import BLEED_MAX_STACKS, BLEED_TURNS
from aog.systems.echo.echo_rules import EchoRules

DEFAULT_TURNS = 3
FREEZE_TURNS = 2

HitHandler = Callable[[World, Entity, Entity, ItemTemplate, int, list[BaseEvent]], None]


class AmmoEffects:
    def __init__(self, combat: CombatSystem, afflictions: AfflictionSystem) -> None:
        self._combat = combat
        self._afflictions = afflictions
        self._on_hit: dict[str, HitHandler] = {
            "bleed": self._bleed,
            "burn": self._burn,
            "poison": self._poison,
            "frost": self._frost,
            "drain": self._drain,
        }

    def on_hit(
        self,
        world: World,
        player: Entity,
        target: Entity,
        ammo: ItemTemplate,
        dealt: int,
        events: list[BaseEvent],
    ) -> None:
        handler = self._on_hit.get(ammo.ammo_effect)
        if handler is not None:
            handler(world, player, target, ammo, dealt, events)

    def on_land(
        self,
        world: World,
        player: Entity,
        ammo: ItemTemplate,
        point: Point,
        events: list[BaseEvent],
    ) -> None:
        """Effects that happen where the missile stops, such as an exploding arrowhead."""
        if ammo.ammo_effect != "blast" or not world.hero.alive:
            return
        px, py = point
        caught = sorted(
            (
                m
                for m in world.monsters()
                if max(abs(m.position.x - px), abs(m.position.y - py)) <= 1
            ),
            key=lambda m: m.eid,
        )
        world.log(f"The {ammo.name.lower()} explode!")
        for monster in caught:
            if monster.alive:
                events.append(ElementProcTriggeredEvent(monster.eid, "storm"))
                self._combat.spell_hit(world, player, monster, ammo.effect_power, events)

    @staticmethod
    def _bleed(
        world: World,
        player: Entity,
        target: Entity,
        ammo: ItemTemplate,
        dealt: int,
        events: list[BaseEvent],
    ) -> None:
        if not target.alive:
            return
        status = target.status
        status.bleed = min(BLEED_MAX_STACKS, status.bleed + max(1, ammo.effect_power))
        status.bleed_turns = BLEED_TURNS
        events.append(StatusAppliedEvent(target.eid, "bleed", status.bleed))

    def _burn(
        self,
        world: World,
        player: Entity,
        target: Entity,
        ammo: ItemTemplate,
        dealt: int,
        events: list[BaseEvent],
    ) -> None:
        turns = ammo.effect_turns or DEFAULT_TURNS
        power = EchoRules.dealt(player, ammo.effect_power)
        self._afflictions.apply_dot(target, "burn", power, turns, events)

    def _poison(
        self,
        world: World,
        player: Entity,
        target: Entity,
        ammo: ItemTemplate,
        dealt: int,
        events: list[BaseEvent],
    ) -> None:
        turns = ammo.effect_turns or DEFAULT_TURNS
        power = EchoRules.dealt(player, ammo.effect_power)
        self._afflictions.apply_dot(target, "poison_dot", power, turns, events, True)

    def _frost(
        self,
        world: World,
        player: Entity,
        target: Entity,
        ammo: ItemTemplate,
        dealt: int,
        events: list[BaseEvent],
    ) -> None:
        if not target.alive:
            return
        self._afflictions.apply_condition(
            target, "slowed", ammo.effect_turns or DEFAULT_TURNS, events
        )
        if world.rng.random() * 100 < ammo.effect_power:
            self._afflictions.apply_condition(target, "frozen", FREEZE_TURNS, events)
            world.log(f"The {target.name} is frozen solid!")

    def _drain(
        self,
        world: World,
        player: Entity,
        target: Entity,
        ammo: ItemTemplate,
        dealt: int,
        events: list[BaseEvent],
    ) -> None:
        if dealt > 0:
            self._combat.heal(player, max(1, dealt * ammo.effect_power // 100), events)
