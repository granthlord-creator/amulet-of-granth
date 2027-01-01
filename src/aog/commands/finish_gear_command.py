"""
Classes or Structs:
    FinishGearCommand: Lets Gorrum finish one worn piece of gear.

Purpose:
    This module turns the last gift of Gorrum into an action of the hero.
    The hero chooses the piece, because it happens only once in a run.
    It is offered in the menu of a worn item and nowhere else.

Description:
    FinishGearCommand is a concrete Command that takes one turn.
    Finishing decides what may be finished and what becomes of it.
    The command is recorded with the slot, so a replay finishes the same piece.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.faith.constants import FINISHED
from aog.systems.game_rules import GameRules


class FinishGearCommand(BaseCommand):
    def __init__(self, slot: str) -> None:
        super().__init__()
        self.slot = str(slot)

    def to_record(self) -> Record:
        return ["finish", self.slot]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        hero = world.hero
        assert hero.equipment is not None and hero.faith is not None
        key = hero.equipment.slots.get(self.slot)
        finishing = rules.faith.finishing
        if key is None or not finishing.wanted(hero, rules.modifiers.of(hero), key):
            return None
        before = rules.naming.name(world, key)
        made = finishing.finish(key, world.rng)
        hero.equipment.slots[self.slot], hero.faith.finished = made, True
        world.log(f"Gorrum takes your {before} and hits it exactly once.")
        world.log(f'Gorrum: "...Done. Huh." You now have: {rules.naming.name(world, made)}!')
        events += [InventoryChangedEvent(), StatusAppliedEvent(hero.eid, FINISHED, 0)]
        return rules.stats.move_time(hero)
