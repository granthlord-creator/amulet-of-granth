"""
Classes or Structs:
    AbilityFeedback: Observer that shows the class abilities.

Purpose:
    This observer plays the drawn effect of each ability on the hero and on the victims.
    Abilities have no hit events of their own, so it follows the blows that come after the ability.
    Lasting blessings and poisons are recognised by the status they leave.

Description:
    AbilityFeedback listens to used abilities, swings, hits, statuses and ticking damage.
    Effects that depend on a direction wait for the first blow and turn towards its victim.
    Bombs and kunai only get a pose and a flight here, because their impact is shown elsewhere.
"""

from __future__ import annotations

import math

from aog.core.event_bus import EventBus
from aog.effects.ability_motions import ABILITY_MOTIONS
from aog.effects.color_math import dimmed
from aog.effects.constants import ABILITY_GLOWS, FLASH_SHARE
from aog.effects.divine_art import DIVINE_ON_TILE, DIVINE_ON_VICTIM, DIVINE_POWERS
from aog.effects.feedback_context import FeedbackContext
from aog.effects.vfx import Anchor
from aog.effects.vfx.constants import BOMB_LIFT, BOMB_PACE, CASTER, PREVIOUS
from aog.events.ability_used_event import AbilityUsedEvent
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.rendering.constants import TILE
from aog.rendering.hero_pose import HeroPose
from aog.systems.abilities.blood_call_ability import GOADED
from aog.systems.crafts.constants import (
    BLADE_POISON,
    BLOOD_CURSE,
    CHAINED,
    DISARMED,
    PRESSURED,
    RETRIBUTION,
    TERRIFIED,
)
from aog.systems.elements.constants import ABSORB, ABSORBED, BOLT, BURST, CONDUIT, WALL
from aog.systems.ranged.constants import BLINDED

PRIME = "prime"
# Drawn on the tile that was aimed at instead of on the hero.
ON_TILE = frozenset({PRIME, "leap", "volley", *DIVINE_ON_TILE})
BOMB, KUNAI, BACKSTAB = "bomb", "kunai", "backstab"
WEAPON_THROW = "weapon_throw"
POSES = {
    BOMB: HeroPose.THROW,
    "throw": HeroPose.THROW,
    WEAPON_THROW: HeroPose.THROW,
    "holy_ground": HeroPose.CAST,
    "aegis": HeroPose.CAST,
    "blood_call": HeroPose.CAST,
    "blood_curse": HeroPose.CAST,
    "blood_harvest": HeroPose.CAST,
    "distill": HeroPose.CAST,
    "shrug_off": HeroPose.CAST,
    "judgement": HeroPose.CAST,
    "lay_on_hands": HeroPose.CAST,
    "chains_of_light": HeroPose.CAST,
    "shield_of_faith": HeroPose.CAST,
    **dict.fromkeys((BOLT, BURST, WALL, ABSORB, PRIME, CONDUIT), HeroPose.CAST),
    "smoke_bomb": HeroPose.THROW,
    "caltrops": HeroPose.THROW,
    "tar_flask": HeroPose.THROW,
    "acid_flask": HeroPose.THROW,
    "field_brew": HeroPose.CAST,
    "mutagen": HeroPose.CAST,
    "falcon": HeroPose.CAST,
    **dict.fromkeys(DIVINE_POWERS, HeroPose.CAST),
    **dict.fromkeys(
        ("crimson_veil", "vein_rip", "blood_terror", "share_wounds"), HeroPose.CAST
    ),
}
# What flies in an arc, and how high compared with a bomb.
LOBBED = {BOMB: 1.0, WEAPON_THROW: 0.25}
GLOWING_HANDS = {"poisoned_blade": "cast_poison", "blood_harvest": "cast_blood"}
SMOKE_BOMB, SHADOWSTEP = "smoke_bomb", "shadowstep"
SHOWN_ELSEWHERE = frozenset({BOMB, KUNAI, WEAPON_THROW, SMOKE_BOMB, SHADOWSTEP})
STATUS_ART = {
    BLADE_POISON: "poisoned_blade",
    BLOOD_CURSE: BLOOD_CURSE,
    DISARMED: "disarm",
    GOADED: "blood_call",
    CHAINED: CHAINED,
    PRESSURED: PRESSURED,
    TERRIFIED: "blood_terror",
    BLINDED: "falcon",
    **{status: status for status in DIVINE_ON_VICTIM},
}
TICK_ART = {"holy": "holy_ground"}


class AbilityFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(AbilityUsedEvent, self.on_used),
            bus.subscribe(AttackHitEvent, self.on_hit),
            bus.subscribe(StatusAppliedEvent, self.on_status),
            bus.subscribe(DamageTickedEvent, self.on_tick),
        ]

    def on_used(self, event: AbilityUsedEvent) -> None:
        c, stage, key = self._c, self._c.stage, event.ability
        hero, sheet = c.anchor(event.eid), stage.book.get(key)
        stage.notes.begin(key, event.eid, hero)
        visual = c.visuals.get(event.eid)
        if visual is not None and key in POSES:
            here, goal = c.entity(event.eid).position, event.tile
            visual.strike_pose(POSES[key], goal[0] - here.x if goal is not None else 0.0)
        if visual is not None and key in ABILITY_MOTIONS:
            here = c.entity(event.eid).position
            visual.act.start(
                ABILITY_MOTIONS[key], event.tile[0] - here.x if event.tile is not None else 0.0
            )
        if key in LOBBED and event.tile is not None:
            self._lob(key, hero, Anchor.on_tile(*event.tile), event.eid)
        if sheet is None or key in SHOWN_ELSEWHERE:
            return
        stage.notes.travels[key] = sheet.hit
        if not sheet.turns:
            aimed = key in ON_TILE and event.tile is not None
            stage.play(key, hero, Anchor.on_tile(*event.tile) if aimed else hero)
            stage.play(GLOWING_HANDS.get(key, ""), hero)
        if key in ABILITY_GLOWS:
            c.effects.flash(hero.x, hero.y, dimmed(ABILITY_GLOWS[key], FLASH_SHARE), 5.0, 0.9)

    def _lob(self, key: str, hero: Anchor, goal: Anchor, eid: int) -> None:
        span = math.hypot(goal.x - hero.x, goal.y - hero.y) / TILE * BOMB_PACE
        self._c.stage.notes.travels[key] = span
        self._c.stage.fly(
            -eid - 1, key, (hero.x, hero.y), (goal.x, goal.y), span, LOBBED[key] * BOMB_LIFT
        )
        owner, flight = self._c.source.world.hero, self._c.stage.flights.get(-eid - 1)
        if key == WEAPON_THROW and flight is not None and eid == owner.eid and owner.craft.thrown:
            # The very weapon flies, and it only lies on the floor once it has landed.
            _, flight.spot, flight.item, _ = owner.craft.thrown[-1]

    def on_hit(self, event: AttackHitEvent) -> None:
        c, notes = self._c, self._c.stage.notes
        if event.backstab:
            self._strike(BACKSTAB, event.defender, event.attacker)
        sheet = c.stage.book.get(notes.act)
        if sheet is None or event.attacker != notes.actor or notes.act in SHOWN_ELSEWHERE:
            return
        if notes.act in c.source.world.content.spells:
            return
        if sheet.turns and not notes.order:
            hero = c.anchor(event.attacker)
            c.stage.play(notes.act, hero, angle=self._angle(event.attacker, event.defender))
        self._strike(notes.act, event.defender, event.attacker)
        notes.order += 1

    def on_status(self, event: StatusAppliedEvent) -> None:
        if event.status == RETRIBUTION:
            self._c.stage.play(RETRIBUTION, self._c.anchor(event.eid))
        elif event.status == ABSORBED:
            self._c.stage.play(ABSORBED, self._c.anchor(event.eid))
        elif event.status in STATUS_ART:
            self._strike(STATUS_ART[event.status], event.eid, self._c.stage.notes.actor)

    def on_tick(self, event: DamageTickedEvent) -> None:
        if event.source in TICK_ART:
            self._strike(TICK_ART[event.source], event.eid, -1)

    def _angle(self, attacker: int, defender: int) -> float:
        ax, ay = self._c.center(attacker)
        dx, dy = self._c.center(defender)
        return math.atan2(dy - ay, dx - ax)

    def _strike(self, key: str, victim: int, striker: int) -> None:
        """Show a part on one victim, but only once per action."""
        c, stage = self._c, self._c.stage
        sheet, spot = stage.book.get(key), c.anchor(victim)
        if sheet is None or (key, victim) in stage.notes.shown or not c.seen(spot.tile):
            return
        stage.notes.shown.add((key, victim))
        points = {}
        if striker >= 0:
            points = {CASTER: c.anchor(striker), PREVIOUS: spot}
        angle = self._angle(striker, victim) if sheet.turns and striker >= 0 else 0.0
        stage.strike(key, spot, points, angle=angle)
