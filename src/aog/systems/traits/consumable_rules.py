"""
Classes or Structs:
    ConsumableRules: Race and class rules about reading scrolls and drinking potions.

Purpose:
    This module holds the quirks that change what a scroll or potion does for a character.
    Raging berserkers cannot read, orcs misread, and dwarves resist being teleported.
    A paladin who drinks poison breaks their oath and loses Holy Ground for the floor.

Description:
    ConsumableRules is a Strategy that ItemUseSystem consults before and after an item's effect.
    Every roll uses the world's seeded random stream, and only when the modifier is present.
    That keeps replays exact and leaves characters without these quirks untouched.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.constants import POISON_POTION_KEY
from aog.systems.traits.modifier_system import ModifierSystem
from aog.systems.traits.oath_rules import OathRules

MISREAD_POOL: tuple[str, ...] = ("scroll_noise", "scroll_fog", "scroll_teleport")
NEVER_MISREAD = frozenset({"scroll_acquirement"})
TELEPORT_SCROLLS = frozenset({"scroll_teleport", "scroll_blink"})


class ConsumableRules:
    def __init__(self, content: ContentRegistry, modifiers: ModifierSystem) -> None:
        self._content = content
        self._modifiers = modifiers
        self.oath = OathRules(content, modifiers)

    def refusal(self, player: Entity, key: str) -> str | None:
        if self._content.item(key).kind == "scroll" and "rampage" in player.status.buffs:
            return "You are far too angry to read."
        return None

    def keeps_ink(self, world: World, player: Entity) -> bool:
        """An Inky Ring saves the first scroll that is read on each floor."""
        unread = not world.floor_counters.get(mk.INKY_RING)
        if not unread or not self._modifiers.of(player).has(mk.INKY_RING):
            return False
        world.floor_counters[mk.INKY_RING] = 1
        world.log("The ink stays on the page. You can read it again.")
        return True

    def effect_key(self, world: World, player: Entity, key: str) -> str:
        """The scroll that actually takes effect, which a misreading character may get wrong."""
        if self._content.item(key).kind != "scroll" or key in NEVER_MISREAD:
            return key
        chance = self._modifiers.of(player).get(mk.SCROLL_MISREAD)
        if chance <= 0 or world.rng.random() * 100 >= chance:
            return key
        world.log("The letters swim before your eyes. You misread it!")
        return MISREAD_POOL[world.rng.randrange(len(MISREAD_POOL))]

    def is_blocked(self, world: World, player: Entity, effect_key: str) -> bool:
        if effect_key not in TELEPORT_SCROLLS:
            return False
        chance = self._modifiers.of(player).get(mk.TELEPORT_FAIL)
        if chance <= 0 or world.rng.random() * 100 >= chance:
            return False
        world.log("The earth holds you fast. The magic fizzles.")
        return True

    def after_use(self, world: World, player: Entity, key: str) -> None:
        if key == POISON_POTION_KEY:
            self.oath.break_it(world, player)
