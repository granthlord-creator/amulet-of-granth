"""
Classes or Structs:
    RelicGuard: Protects the hero with the relics that make blows miss or hurt less.

Purpose:
    This module carries the relics that change what reaches the hero.
    Spotlight weakens everybody but one, the Loud Shirt spoils first blows and Old Bandages
    hold.
    Keeping them together leaves the combat code with one short question each.

Description:
    RelicGuard is stateless and reads the modifiers of the hero.
    Whom the hero hit last and who has missed once is remembered in the FaithComponent.
    Combat, spells and the ticking of wounds all ask it before health is lost.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.faith.constants import BANDAGE_PART
from aog.systems.traits.modifiers import Modifiers


class RelicGuard:
    @staticmethod
    def spotlight(player: Entity, attacker: Entity, damage: int, mods: Modifiers) -> int:
        """Everybody outside the spotlight hits weaker."""
        share, faith = mods.get(mk.SPOTLIGHT), player.faith
        if damage <= 0 or not share or faith is None or faith.last_hit == attacker.eid:
            return damage
        return max(1, round(damage * (100 - share) / 100))

    @staticmethod
    def spoils(player: Entity, attacker: Entity, mods: Modifiers) -> str | None:
        """The first blow of everyone who comes for a Loud Shirt misses."""
        faith = player.faith
        if faith is None or not mods.has(mk.LOUD_SHIRT) or attacker.eid in faith.greeted:
            return None
        faith.greeted.add(attacker.eid)
        return f"The {attacker.name} stares at your shirt and misses."

    @staticmethod
    def bandaged(player: Entity, power: int, mods: Modifiers, most: int) -> int:
        """What a wound may still take from a hero in Old Bandages."""
        if not mods.has(mk.OLD_BANDAGES):
            return power
        return max(0, min(power, player.health.hp - most // BANDAGE_PART))
