"""
Classes or Structs:
    PlayerFactory: Builds the player entity for a chosen race and class.

Purpose:
    This module creates the hero with the class's attributes and gear, adjusted by race.
    Every race and class combination differs only in the data of their templates.
    The world factory sets the player's health once derived stats are known.

Description:
    PlayerFactory is a Factory that adds race stats to class stats in fresh components.
    Starting gear the combination may not wear, such as a minotaur's helmet, is left out.
    Starting bag items and spells come from the class, with a full mana pool.
"""

from __future__ import annotations

from aog.components.craft_component import CraftComponent
from aog.components.equipment_component import EquipmentComponent
from aog.components.health_component import HealthComponent
from aog.components.inventory_component import InventoryComponent
from aog.components.mana_component import ManaComponent
from aog.components.position_component import PositionComponent
from aog.components.progression_component import DEFAULT_RACE, ProgressionComponent
from aog.components.spellbook_component import SpellbookComponent
from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity

PLAYER_EID = 0


class PlayerFactory:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def create(self, class_key: str, race_key: str = DEFAULT_RACE) -> Entity:
        template = self._content.classes[class_key]
        race = self._content.races[race_key]
        stats = dict(template.stats)
        for stat, value in race.stats.items():
            stats[stat] = stats.get(stat, 0) + value
        cells: list[str | None] = [None] * self._content.progression.inventory_size
        for i, key in enumerate(template.bag[: len(cells)]):
            cells[i] = key
        return Entity(
            eid=PLAYER_EID,
            name="You",
            position=PositionComponent(0, 0),
            health=HealthComponent(1, 0),
            progression=ProgressionComponent(class_key, stats=stats, race_key=race_key),
            equipment=EquipmentComponent(
                self._starting_gear(class_key, race_key), dict(template.spare)
            ),
            inventory=InventoryComponent(cells),
            spellbook=self._starting_spells(class_key),
            mana=ManaComponent(),
            craft=CraftComponent(),
        )

    def _starting_spells(self, class_key: str) -> SpellbookComponent:
        book = SpellbookComponent()
        for key in self._content.classes[class_key].spells:
            if key in self._content.spells:
                book.learn(key)
        return book

    def _starting_gear(self, class_key: str, race_key: str) -> dict[str, str]:
        mods = dict(self._content.classes[class_key].mods)
        for key, value in self._content.races[race_key].mods.items():
            mods[key] = mods.get(key, 0) + value
        gear: dict[str, str] = {}
        for slot, key in self._content.classes[class_key].gear.items():
            item = self._content.item(key)
            if item.kind == "helmet" and mods.get(mk.NO_HELMET, 0) > 0:
                continue
            if item.shield and mods.get(mk.NO_SHIELD, 0) > 0:
                continue
            gear[slot] = key
        return gear
