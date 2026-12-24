"""
Classes or Structs:
    HotbarHints: Builds the tooltip of a hotbar button.

Purpose:
    This module explains what a button does, what it costs and whether it is ready.
    A greyed button without a reason leaves the player guessing.
    Abilities, spells, shooting and the time tools all answer in the same form.

Description:
    HotbarHints reads costs and refusals from the rules and returns tooltip lines.
    The first line is the name, then the effect, the price and any reason to wait.
    It is pure logic without drawing, so it can be tested without a window.
"""

from __future__ import annotations

from aog.systems.bosses.boss_rules import BossRules
from aog.systems.constants import REGEN_LIMIT_PCT
from aog.systems.ranged.ranged_system import FIRE_SLOT
from aog.ui.constants import HOTBAR_HINTS
from aog.ui.hud_state import HudState
from aog.ui.theme.constants import BODY, BRASS_LIGHT, LOSS, MANA_TEXT, MUTED
from aog.ui.tooltip import Line


class HotbarHints:
    @classmethod
    def lines(cls, hud: HudState, slot_id: str) -> list[Line]:
        if hud.rules.content.spells.get(slot_id) is not None:
            return cls._spell(hud, slot_id)
        if hud.rules.abilities.get(slot_id) is not None:
            return cls._ability(hud, slot_id)
        if slot_id == FIRE_SLOT:
            label = hud.rules.ranged.fire_label(hud.world.player) or "Shoot"
            return [(label, BRASS_LIGHT), ("Aim with the mouse, or press Space.", BODY)]
        title, description = HOTBAR_HINTS[slot_id]
        lines: list[Line] = [(title, BRASS_LIGHT), (description, BODY)]
        if slot_id == "rewind" and not hud.can_rewind:
            lines.append((cls._no_rewind(hud), LOSS))
        if slot_id == "rest":
            lines.append((f"Without it you only heal to {REGEN_LIMIT_PCT}% health.", MUTED))
            reason = hud.rules.rests.refusal(hud.world, hud.sand)
            if reason is not None:
                lines.append((reason, LOSS))
        return lines

    @staticmethod
    def _no_rewind(hud: HudState) -> str:
        if BossRules.fighting(hud.world):
            return "Not in a boss fight"
        return "No Sand left" if hud.sand <= 0 else "Nothing to take back yet"

    @classmethod
    def _spell(cls, hud: HudState, key: str) -> list[Line]:
        template, player = hud.rules.content.spells[key], hud.world.player
        cost = hud.rules.spells.cost_label(player, key)
        lines: list[Line] = [
            (template.name, BRASS_LIGHT),
            (template.desc, BODY),
            (f"Costs {cost}", LOSS if template.hp_cost else MANA_TEXT),
        ]
        failure = hud.rules.spells.failure
        risky = failure.chance(player, template) > 0
        lines.append((failure.label(player, template), LOSS if risky else MUTED))
        reason = hud.rules.spells.unavailable(hud.world, player, key)
        return lines + cls._readiness(hud, key, template.cooldown, reason)

    @classmethod
    def _ability(cls, hud: HudState, key: str) -> list[Line]:
        abilities, player = hud.rules.abilities, hud.world.player
        ability = abilities.get(key)
        _, _, effect = ability.description.rpartition(f"{ability.display_name}: ")
        lines: list[Line] = [
            (ability.display_name, BRASS_LIGHT),
            (effect[:1].upper() + effect[1:] + ".", BODY),
        ]
        if ability.hp_cost_pct:
            lines.append((f"Costs {abilities.blood_cost(player, ability)} HP", LOSS))
        if ability.per_floor:
            left = abilities.uses_left(hud.world, ability)
            lines.append((f"{left} of {ability.per_floor} left on this floor", MUTED))
        reason = abilities.unavailable(hud.world, player, key)
        return lines + cls._readiness(hud, key, ability.cooldown, reason)

    @staticmethod
    def _readiness(hud: HudState, key: str, cooldown: int, reason: str | None) -> list[Line]:
        wait = hud.world.cooldowns.get(key, 0)
        if wait:
            return [(f"Ready in {wait} turn{'s' if wait > 1 else ''}", LOSS)]
        if reason is not None:
            return [(reason, LOSS)]
        if cooldown > 1:
            return [(f"Ready. Needs {cooldown} turns between uses.", MUTED)]
        return [("Ready", MUTED)]
