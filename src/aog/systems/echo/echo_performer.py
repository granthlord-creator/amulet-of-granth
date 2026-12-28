"""
Classes or Structs:
    EchoPerformer: Replays one recorded turn with the Echo in the player's place.

Purpose:
    This module repeats exactly what the player did, in exactly the same place.
    A blow lands on the same tile, so it misses when the enemy is no longer there.
    Items, looting and waiting are not repeated, so an Echo can never duplicate anything.

Description:
    EchoPerformer keeps a table from EchoMove to a small handler, a Strategy per kind of turn.
    Each handler calls the same systems the player's commands use.
    It must run inside an EchoScope, and a turn that is no longer possible simply does nothing.
"""

from __future__ import annotations

from collections.abc import Callable

from aog.core.base_event import BaseEvent
from aog.ecs.echo_turn import EchoMove, EchoTurn
from aog.ecs.world import World
from aog.events.ability_used_event import AbilityUsedEvent
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_registry import AbilityRegistry
from aog.systems.combat_system import CombatSystem
from aog.systems.echo.constants import TOMORROW
from aog.systems.ranged.ranged_system import RangedSystem
from aog.systems.spells.spell_registry import SpellRegistry

TurnHandler = Callable[[World, EchoTurn, list[BaseEvent]], None]


class EchoPerformer:
    def __init__(
        self,
        combat: CombatSystem,
        abilities: AbilityRegistry,
        spells: SpellRegistry,
        ranged: RangedSystem,
    ) -> None:
        self._combat = combat
        self._abilities = abilities
        self._spells = spells
        self._ranged = ranged
        self._handlers: dict[EchoMove, TurnHandler] = {
            EchoMove.STEP: self._step,
            EchoMove.STRIKE: self._strike,
            EchoMove.ABILITY: self._ability,
            EchoMove.SPELL: self._spell,
            EchoMove.SHOT: self._shot,
        }

    def perform(self, world: World, turn: EchoTurn, events: list[BaseEvent]) -> None:
        handler = self._handlers.get(turn.move)
        if handler is not None:
            handler(world, turn, events)

    @staticmethod
    def _step(world: World, turn: EchoTurn, events: list[BaseEvent]) -> None:
        position = world.player.position
        events.append(EntityMovedEvent(world.player.eid, position.x, position.y))
        position.move_to(*turn.tile)

    def _strike(self, world: World, turn: EchoTurn, events: list[BaseEvent]) -> None:
        target = world.blocker_at(*turn.tile)
        if target is None or target.is_player:
            world.log("Your Echo strikes at empty air.", heard=True)
            return
        self._combat.player_attack(world, world.player, target, events)

    def _ability(self, world: World, turn: EchoTurn, events: list[BaseEvent]) -> None:
        echo, ability = world.player, self._abilities.get(turn.key)
        refused = self._abilities.unavailable(
            world, echo, turn.key, turn.tile, turn.source
        )
        if ability is None or refused is not None:
            return
        world.log(f"Your Echo uses {ability.display_name}.", heard=True)
        events.append(AbilityUsedEvent(echo.eid, ability.key, turn.tile))
        blood = self._abilities.spend(world, echo, ability)
        if blood:
            events.append(DamageTickedEvent(echo.eid, blood, "blood"))
        self._abilities.activate(world, echo, ability, events, turn.tile, turn.source)

    def _spell(self, world: World, turn: EchoTurn, events: list[BaseEvent]) -> None:
        self._spells.cast(world, world.player, turn.key, turn.tile, events)

    def _shot(self, world: World, turn: EchoTurn, events: list[BaseEvent]) -> None:
        follows = TOMORROW in world.player.status.buffs
        self._ranged.fire(world, world.player, turn.tile, events, follows=follows)
