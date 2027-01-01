"""
Classes or Structs:
    FaithChips: Shows what a god remembers about the running fight.

Purpose:
    This module puts the numbers that a god keeps in sight of the player.
    Tamsin compares health after a rewind, and nobody should have to guess the mark.
    Scars, kept pain and tempered blows would be invisible otherwise.

Description:
    FaithChips is stateless and reads the FaithComponent of the hero.
    Each fact becomes one StatusChip in the list above the health bar.
    Facts that don't matter at the moment are left out.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.constants import TICK
from aog.ecs.world import World
from aog.systems.faith import constants as c
from aog.ui.hud_state import HudState
from aog.ui.status_chip import StatusChip
from aog.ui.theme.constants import LOSS, TIME


class FaithChips:
    @classmethod
    def of(cls, hud: HudState) -> list[StatusChip]:
        world, chips = hud.world, []
        faith, mods = world.hero.faith, hud.rules.modifiers.of(world.hero)
        if faith is None:
            return []
        if faith.god == c.TAMSIN and faith.vow is not None:
            chips.append(cls._vow(world, faith.vow))
        if faith.stuck_floor:
            about = "Tamsin holds it until you reach a new floor."
            chips.append(StatusChip("clock", "One Time Sand is stuck", 0, LOSS, about))
        powers = hud.rules.modifiers.divine(world.hero)
        if c.GIVE_IT_BACK in powers and faith.kept:
            about = "Give It Back deals this much damage."
            chips.append(StatusChip("clock", f"Kept pain: {faith.kept}", 0, TIME, about))
        if c.TEMPER in world.hero.status.buffs and faith.tempered:
            bonus = faith.tempered * c.TEMPER_DEFENSE
            about = "From the blows you took while Tempered."
            chips.append(StatusChip("shield", f"Tempered: +{bonus} Defense", 0, TIME, about))
        if faith.scars and mods.has(mk.THICK_SKIN):
            label = f"Thick Skin: -{faith.scars * c.SCAR_PCT}% damage"
            about = "For the rest of this fight."
            chips.append(StatusChip("shield", label, 0, TIME, about))
        if mods.has(mk.BOOKMARK) and faith.bookmark[1]:
            key = faith.bookmark[1]
            about = "It recharges twice as fast on this floor."
            chips.append(StatusChip("star", f"Bookmark: {cls._name(hud, key)}", 0, TIME, about))
        return chips

    @staticmethod
    def _name(hud: HudState, key: str) -> str:
        ability, spell = hud.rules.abilities.get(key), hud.rules.spells.get(key)
        if ability is not None:
            return ability.display_name
        return spell.template.name if spell is not None else key

    @staticmethod
    def _vow(world: World, vow: tuple[int, int]) -> StatusChip:
        health, when = vow
        turns = max(1, -(-(when - world.time) // TICK))
        behind = world.hero.health.hp < health
        about = "Tamsin hates it if you have less health than this when the turns run out."
        return StatusChip(
            "clock", f"Better than {health} health", turns, LOSS if behind else TIME, about
        )
