"""
Classes or Structs:
    PlayerFactory: Builds the player entity for a chosen class.

Purpose:
    This module creates the hero with the class's attributes and starting gear.
    Warriors and Rogues differ only in the data of their class template.
    The world factory sets the player's health once derived stats are known.

Description:
    PlayerFactory is a Factory that copies the class template's stats and gear into fresh
    components.
    The player always has entity id zero and an empty bag of the configured size.
    Copies are made so a run never changes the shared template.
"""

from __future__ import annotations

from aog.components.equipment_component import EquipmentComponent
from aog.components.health_component import HealthComponent
from aog.components.inventory_component import InventoryComponent
from aog.components.position_component import PositionComponent
from aog.components.progression_component import ProgressionComponent
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity

PLAYER_EID = 0


class PlayerFactory:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def create(self, class_key: str) -> Entity:
        template = self._content.classes[class_key]
        return Entity(
            eid=PLAYER_EID,
            name="You",
            position=PositionComponent(0, 0),
            health=HealthComponent(1, 0),
            progression=ProgressionComponent(class_key, stats=dict(template.stats)),
            equipment=EquipmentComponent(dict(template.gear)),
            inventory=InventoryComponent([None] * self._content.progression.inventory_size),
        )
