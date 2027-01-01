"""
Classes or Structs:
    CraftChips: Turns the state of class powers into status plates.

Purpose:
    This module shows what a class power is doing right now.
    Fury, a blessed floor, the pain in an Aegis and the potion in the next bombs are listed here.
    Without it a player would have to remember these numbers.

Description:
    CraftChips reads the CraftComponent and the ground zones without changing them.
    It returns StatusChip values that StatusChips draws with all the others.
    Heroes without such a power simply get an empty list.
"""

from __future__ import annotations

from aog.systems.constants import HOLY_GROUND_GUARD_PCT
from aog.systems.crafts.blood_price import BloodPrice
from aog.systems.crafts.constants import FURY_CAP, HOLY_COLOR, MUTAGEN
from aog.systems.crafts.fury import FuryRules
from aog.systems.crafts.holy_ground_rules import LASTING, HolyGroundRules
from aog.systems.crafts.holy_retribution import HolyRetribution
from aog.systems.crafts.mutagen_rules import MutagenRules
from aog.systems.crafts.pilgrim_ground import PilgrimGround
from aog.systems.crafts.tiger_style import TigerStyle
from aog.systems.traits.guard_rules import GuardRules
from aog.ui.hud_state import HudState
from aog.ui.status_chip import StatusChip
from aog.ui.theme.constants import BRASS_LIGHT, TIME

FURY_COLOR = (255, 120, 80)


class CraftChips:
    @staticmethod
    def of(hud: HudState) -> list[StatusChip]:
        player, chips = hud.world.player, []
        craft = player.craft
        if craft is None:
            return chips
        fury = FuryRules.pct(hud.world, player, hud.rules.stats.derive(player))
        if fury:
            about = f"The less health, the more damage, up to +{FURY_CAP}%."
            chips.append(StatusChip("flame", f"Fury: +{fury}% damage", 0, FURY_COLOR, about))
        for _, _, key, _ in craft.thrown:
            label = f"Hurled: {hud.rules.content.item(key).name}"
            about = "Walk over it to take it back."
            chips.append(StatusChip("sword", label, 0, BRASS_LIGHT, about))
        chips += CraftChips._holy_ground(hud)
        tiger = TigerStyle.pct(hud.world, player, hud.rules.modifiers.of(player))
        if tiger:
            about = "For your next hit on the same enemy."
            label = f"Tiger Style: +{tiger}% damage"
            chips.append(StatusChip("sword", label, 0, FURY_COLOR, about))
        mutated = MutagenRules.pct(player, hud.rules.stats.derive(player))
        if mutated:
            about = "Comes from your Intelligence."
            label = f"Mutagen: +{mutated}% melee"
            chips.append(StatusChip("sword", label, player.status.buffs[MUTAGEN], TIME, about))
        price = BloodPrice.pct(player, hud.rules.stats)
        if price:
            about = "Comes from the health you owe."
            label = f"Blood Price: +{price}% spells"
            chips.append(StatusChip("drop", label, 0, FURY_COLOR, about))
        if craft.aegis_up:
            power = HolyRetribution.power(craft.aegis_taken, hud.rules.stats.max_hp(player))
            label = f"Holy Retribution: {power}"
            about = "The damage it strikes back with at its end."
            chips.append(StatusChip("star", label, 0, HOLY_COLOR, about))
        brew = hud.rules.brews.loaded(player)
        if brew:
            name = hud.rules.content.item(brew).name.removeprefix("Potion of ")
            label = f"{name} in {craft.brew_bombs} bomb{'s' if craft.brew_bombs > 1 else ''}"
            about = f"{hud.rules.brews.describe(player, brew).capitalize()}."
            chips.append(StatusChip("flask", label, 0, BRASS_LIGHT, about))
        return chips

    @staticmethod
    def _holy_ground(hud: HudState) -> list[StatusChip]:
        """The blessed floor under the hero, with the turns that it still lasts."""
        world, player = hud.world, hud.world.player
        if not GuardRules.on_holy_ground(world, player):
            return []
        about = f"You take {HOLY_GROUND_GUARD_PCT}% less damage here."
        zone = HolyGroundRules.of(world, player)
        if zone is None or not zone.covers(player.position.point):
            zone = PilgrimGround.of(world)
        turns = 0 if zone is None or zone.data.get(LASTING) else zone.turns_left
        return [StatusChip("star", "On Holy Ground", turns, HOLY_COLOR, about)]
