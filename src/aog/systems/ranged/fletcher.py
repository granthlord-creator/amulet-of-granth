"""
Classes or Structs:
    Fletcher: Lets a Ranger make a few plain arrows on every new floor.

Purpose:
    This module keeps a bow useful when the dungeon gives no arrows for a while.
    It only helps a hero who is low on them, so good shots and careful collecting still pay off.
    A Ranger with a crossbow makes bolts instead.

Description:
    FloorSystem calls work the first time the hero reaches a floor.
    New arrows go into the ammo slot when they fit there, and into the bag otherwise.
    Arrows that fit nowhere are never made.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.item_stacks import ItemStacks
from aog.systems.ranged.constants import FLETCHER_LOW
from aog.systems.ranged.ranged_loadout import AMMO_SLOT, RangedLoadout
from aog.systems.traits.modifier_system import ModifierSystem

PLAIN = {"bow": "arrows", "crossbow": "bolts"}


class Fletcher:
    def __init__(self, content: ContentRegistry, modifiers: ModifierSystem) -> None:
        self._content = content
        self._modifiers = modifiers
        self._stacks = ItemStacks(content)

    def work(self, world: World) -> None:
        player = world.player
        most = self._modifiers.of(player).get(mk.FLETCHER)
        if not most or player.equipment is None or player.inventory is None:
            return
        launcher = RangedLoadout.of(player, self._content).launcher
        kind = launcher.launcher if launcher is not None else "bow"
        made = min(most, FLETCHER_LOW - self._held(player, kind))
        fresh = self._stacks.with_count(PLAIN[kind], made)
        if fresh is None:
            return
        worn = player.equipment.slots
        if AMMO_SLOT not in worn:
            worn[AMMO_SLOT] = fresh
        elif self._stacks.same_kind(worn[AMMO_SLOT], fresh):
            worn[AMMO_SLOT] = self._stacks.merge(worn[AMMO_SLOT], fresh)[0]
        elif self._stacks.stow(player.inventory.cells, fresh) is not None:
            return
        world.log(f"You make {made} new {PLAIN[kind]}.")

    def _held(self, player: Entity, kind: str) -> int:
        """All ammunition of this kind that the hero carries, special ones too."""
        keys = [player.equipment.slots.get(AMMO_SLOT), *player.inventory.cells]
        return sum(
            self._stacks.count(key)
            for key in keys
            if self._stacks.is_ammo(key) and self._content.item(key).launcher == kind
        )
