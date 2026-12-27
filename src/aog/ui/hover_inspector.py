"""
Classes or Structs:
    HoverInspector: Describes the monster, item or stairs under the mouse.

Purpose:
    This module lets the player learn about the world by pointing at it.
    Monsters show their health, attack, defence, speed and any special danger.
    Items show their description and how they compare with worn gear, and stairs explain themselves.

Description:
    HoverInspector converts the mouse position to a tile with the Camera.
    It outlines the hovered tile and draws a Tooltip or a short label.
    It is skipped over the hotbar and while the inventory is open.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.content import modifier_keys as mk
from aog.content.constants import ARGUING, PATROLLING, RESIST_NAMES, SLEEPING, WORKING
from aog.core.types import Point
from aog.ecs.world import World
from aog.rendering.camera import Camera
from aog.rendering.constants import CHAMPION_BLUE, TILE
from aog.systems.constants import SPIRIT_WARD, SPIRIT_WARD_PCT
from aog.systems.crafts.decoy import Decoy
from aog.systems.defense_rules import DefenseRules
from aog.systems.elements.constants import SETTLED
from aog.systems.elements.element_marks import ElementMarks
from aog.systems.game_rules import GameRules
from aog.ui.inventory.gear_comparison import GearComparison
from aog.ui.item_describer import ItemDescriber
from aog.ui.theme.constants import BODY as WHITE
from aog.ui.theme.constants import BRASS_LIGHT, GAIN, LOSS
from aog.ui.theme.constants import MUTED as GREY
from aog.ui.tooltip import Line, Tooltip
from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

STAIR_LABELS = {
    TileType.STAIRS_DOWN: "Stairs down (stand on them and press Enter)",
    TileType.STAIRS_UP: "Stairs up (stand on them and press Enter)",
}

BODY_HINT = ("A bell could wake it. Walk into it to break it", GREY)

CRAFT_LINES = {
    "blood_curse": "Cursed: bleeds, and shares pain with the other cursed",
    "blade_poison": "Poisoned: every step hurts it",
    "rend": "Torn open: it bleeds every turn",
    "goaded": "Goaded: it must fight you up close",
    "chained": "Chained: it can't leave the Holy Ground",
    "pressured": "Turned: it attacks its friends, or hurts you half as much",
    "numbed": "Its arms are numb: 25% less damage",
    "melted": "Its armour has melted",
    "sundered": "Its armour is broken: half Defense",
    "blinded": "Blinded: can't shoot, cast or find you",
    "falcon_mark": "Marked: your next shot at it is a sure crit",
    "terrified": "Terrified: it runs, or cowers in a corner",
    "stone_proof": "Can't be turned to stone again for now",
    "battered": "Its Defense is battered. It recovers after 2 turns without a hit",
    "kindled": "Kindled: your next weapon hit on it deals 40% more",
    "disarmed": "Disarmed: half damage, and it can't shoot",
}

PASTIME_LINES = {
    SLEEPING: "Asleep. Loud fights nearby will wake it",
    PATROLLING: "On patrol",
    WORKING: "Busy. It can't see behind its back",
    ARGUING: "Arguing, and not paying much attention",
}


class HoverInspector:
    def __init__(self, tooltip: Tooltip, describer: ItemDescriber) -> None:
        self._tooltip = tooltip
        self._describer = describer

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        rules: GameRules,
        explored: np.ndarray,
        camera: Camera,
        offset: tuple[int, int],
        mouse: tuple[int, int],
    ) -> None:
        tx, ty = camera.screen_to_tile(*mouse)
        if not world.game_map.in_bounds(tx, ty) or not explored[tx, ty]:
            return
        ox, oy = offset
        pygame.draw.rect(
            screen, BRASS_LIGHT, pygame.Rect(tx * TILE + ox, ty * TILE + oy, TILE, TILE), 2
        )
        anchor = (mouse[0] + 16, mouse[1] + 12)
        monster = world.blocker_at(tx, ty)
        body = world.remains_at((tx, ty)) if world.visible[tx, ty] else None
        if monster is not None and not monster.is_player and world.spotted(monster):
            self._tooltip.draw(screen, self._monster_lines(world, rules, monster.eid), anchor)
        elif (tx, ty) in world.floor_items:
            key = world.floor_items[(tx, ty)]
            lines = self._describer.lines(world, key)
            lines += GearComparison.floor_lines(world, rules, key)
            self._tooltip.draw(screen, lines, anchor)
        elif body is not None:
            self._tooltip.draw(screen, [(f"Body of a {body.name}", WHITE), BODY_HINT], anchor)
        else:
            lurker = monster is not None and world.lurking(monster)
            label = STAIR_LABELS.get(world.game_map.tile_at(tx, ty))
            label = label or self._prop_label(world, (tx, ty), lurker)
            if label:
                self._tooltip.draw(screen, [(label, WHITE)], anchor)

    @staticmethod
    def _prop_label(world: World, tile: Point, ajar: bool) -> str | None:
        game_map = world.game_map
        if game_map.walkable[tile] or game_map.prop[tile] != PropType.COFFIN:
            return None
        if ajar:
            return "A coffin. Its lid is crooked"
        return "A closed coffin" if tile in world.coffins else "An open coffin"

    @staticmethod
    def _monster_lines(world: World, rules: GameRules, eid: int) -> list[Line]:
        monster = world.entity(eid)
        template = rules.content.monsters[monster.monster.kind]
        champion = monster.monster.champion
        defense = rules.stats.defense(monster)
        blocked = f" ({DefenseRules.blocked(defense):.0f}%)" if defense else ""
        lines: list[Line] = [
            (monster.name, CHAMPION_BLUE if champion else LOSS if template.desc else WHITE),
            (f"Health {monster.health.hp}/{rules.stats.max_hp(monster)}", WHITE),
            (
                f"Attack {monster.combat.base_attack}   "
                f"Defense {defense}{blocked}   Speed {rules.stats.speed(monster)}",
                WHITE,
            ),
        ]
        if template.element in RESIST_NAMES:
            lines.append((f"Half of each blow is {RESIST_NAMES[template.element]}", LOSS))
        if monster.monster.poison_resist:
            lines.append((f"Poison hurts it {monster.monster.poison_resist}% less", LOSS))
        if SPIRIT_WARD in monster.status.buffs:
            lines.append((f"Shielded: takes {SPIRIT_WARD_PCT}% less from direct hits", LOSS))
        lines += [
            (text, GAIN)
            for key, text in CRAFT_LINES.items()
            if key in monster.status.buffs or key in monster.status.dots
        ]
        mark = ElementMarks.of(monster)
        if mark:
            lines.append((f"{mark.capitalize()} mark: another element makes it react", GAIN))
        if SETTLED in monster.status.buffs:
            lines.append(("Can't be frozen or rooted again for now", LOSS))
        if Decoy.lure(world, monster) is not None:
            lines.append(("Fooled: it attacks your decoy", GAIN))
        if monster.awareness.wary and rules.combat.traits(world.player).has(mk.BACKSTAB):
            lines.append(("Wary: backstabs are half as strong", LOSS))
        if champion is not None:
            book = rules.content.champions
            traits = [book.trait(key) for key in (*champion.modifiers, champion.power)]
            lines += [(f"{trait.name}: {trait.desc}", CHAMPION_BLUE) for trait in traits]
            if champion.sand:
                lines.append((f"Holding Sands of Time: {champion.sand}", LOSS))
            if champion.returned:
                lines.append(("It can't turn back time again", GAIN))
        if monster.monster.brain.is_calling:
            lines.append(("About to wake everything nearby. Stop it!", LOSS))
        elif monster.monster.brain.drumming:
            lines.append(("Its drum drives its friends on. Silence it!", LOSS))
        elif monster.monster.brain.ringing:
            lines.append(("Its bell rings next. Stop it!", LOSS))
        elif monster.monster.carried:
            lines.append(("Carrying your stolen item. Kill it to get it back", LOSS))
        elif monster.monster.brain.flee_turns > 0:
            lines.append(("Running for help", GAIN))
        elif monster.awareness.aware:
            lines.append(("It has noticed you", LOSS))
        else:
            doing = PASTIME_LINES.get(monster.monster.pastime.kind)
            if doing:
                lines.append((doing, GAIN))
            chance = round(rules.stealth.notice_chance(world, monster))
            lines.append((f"Unaware of you: {chance}% to notice this turn", GAIN))
            if monster.awareness.suspicion:
                lines.append(("Growing suspicious", BRASS_LIGHT))
        if template.desc:
            lines.append((template.desc, GREY))
        return lines
