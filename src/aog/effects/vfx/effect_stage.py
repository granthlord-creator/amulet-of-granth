"""
Classes or Structs:
    EffectStage: Everything that is being played at the moment.

Purpose:
    Observers tell the stage which effect to play, and renderers read what is on it.
    Splitting an effect over real creatures, distances and delays happens here once.
    The stage never touches the world, so it can be cleared at any time without harm.

Description:
    EffectStage is a Facade over tracks, links, flights, stains and fallen figures.
    Play shows the parts on the caster and the target, and strike the parts on one victim.
    Later runs a callback when a missile has landed, and update moves everything along.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from aog.core.types import Color, Point
from aog.effects.vfx.afterimage import Afterimage
from aog.effects.vfx.anchor import Anchor
from aog.effects.vfx.constants import (
    CASTER,
    FLIGHT,
    LINE,
    STAIN_LIMIT,
    TARGET,
    VICTIM,
)
from aog.effects.vfx.effect_book import EffectBook
from aog.effects.vfx.effect_sheet import EffectSheet
from aog.effects.vfx.effect_track import EffectTrack
from aog.effects.vfx.fallen_figure import FallenFigure
from aog.effects.vfx.flight import Flight, Spot
from aog.effects.vfx.hit_notes import HitNotes
from aog.effects.vfx.playing_link import PlayingLink
from aog.effects.vfx.playing_track import PlayingTrack
from aog.effects.vfx.stain import Stain
from aog.rendering.visual_tracker import VisualTracker


class EffectStage:
    def __init__(self, book: EffectBook, visuals: VisualTracker) -> None:
        self.book = book
        self.notes = HitNotes()
        self.turn = 0
        self.tracks: list[PlayingTrack] = []
        self.links: list[PlayingLink] = []
        self.flights: dict[int, Flight] = {}
        self.stains: list[Stain] = []
        self.fallen: list[FallenFigure] = []
        self.afterimages: list[Afterimage] = []
        self._visuals = visuals
        self._waiting: list[tuple[float, int, Callable[[], None]]] = []

    def stop(self) -> None:
        """End the show but leave the blood on the floor."""
        self.tracks.clear()
        self.links.clear()
        self.flights.clear()
        self.fallen.clear()
        self.afterimages.clear()
        self._waiting.clear()
        self.notes = HitNotes()

    def clear(self) -> None:
        self.stop()
        self.stains.clear()

    def later(self, delay: float, action: Callable[[], None]) -> None:
        if delay <= 0:
            action()
        else:
            self._waiting.append((delay, self.turn, action))

    def play(
        self,
        key: str,
        caster: Anchor | None = None,
        target: Anchor | None = None,
        delay: float = 0.0,
        angle: float = 0.0,
        bloodless: bool = False,
    ) -> bool:
        """Show the parts of an effect on its caster and its target."""
        sheet = self.book.get(key)
        if sheet is None:
            return False
        for name, anchor in ((CASTER, caster), (TARGET, target)):
            if anchor is not None:
                self._start(sheet, name, anchor, delay, angle, bloodless)
        if caster is not None and target is not None:
            self._join(sheet, "once", {CASTER: caster, TARGET: target}, delay)
        return True

    def strike(
        self,
        key: str,
        victim: Anchor,
        points: dict[str, Anchor],
        order: int = 0,
        delay: float = 0.0,
        angle: float = 0.0,
    ) -> None:
        """Show the parts of an effect on one victim, the order-th one it reached."""
        sheet = self.book.get(key)
        if sheet is None:
            return
        points = points | {VICTIM: victim}
        self._start(sheet, VICTIM, victim, delay + order * sheet.stagger, angle)
        self._join(sheet, "each", points, delay)
        hop = delay + max(0, order - 1) * sheet.stagger
        self._join(sheet, "next" if order else "first", points, hop)

    def fly(
        self,
        pid: int,
        key: str,
        start: Spot,
        end: Spot,
        span: float,
        lift: float = 0.0,
        delay: float = 0.0,
    ) -> None:
        """Send a missile on its way; a piercing one that is already flying goes further."""
        sheet = self.book.get(key)
        tracks = sheet.of(FLIGHT) if sheet is not None else ()
        if pid in self.flights:
            start = self.flights[pid].start
        if tracks and span > 0:
            self.flights[pid] = Flight(tracks, start, end, span, lift, -delay)

    @property
    def airborne(self) -> set[Point]:
        """Where things will lie that are still flying."""
        return {flight.spot for flight in self.flights.values() if flight.spot is not None}

    def beam(self, key: str, start: Anchor, end: Spot) -> None:
        """Show a line spell from its caster to the point where it stopped."""
        sheet = self.book.get(key)
        if sheet is None:
            return
        dx, dy = end[0] - start.x, end[1] - start.y
        for track in sheet.of(LINE):
            playing = self._playing(track, start, 0.0, math.atan2(dy, dx), sheet.rate)
            playing.reach = math.hypot(dx, dy)
            self.tracks.append(playing)

    def bleed(self, key: str, spot: Anchor, tint: Color, owner: int, mirrored: bool) -> None:
        sheet = self.book.get(key)
        if sheet is not None:
            for track in sheet.tracks:
                self.tracks.append(
                    PlayingTrack(
                        track,
                        spot,
                        -track.start,
                        tint=tint,
                        owner=owner,
                        mirrored=mirrored,
                        turn=self.turn,
                    )
                )

    def wash(self) -> None:
        """Take back all blood that was spilled after the turn time has returned to."""
        self.stains = [stain for stain in self.stains if stain.turn <= self.turn]

    def showing(self, key: str, near: Spot, reach: float) -> bool:
        """Whether an effect still plays its opening around this point."""
        return any(
            t.track.key == key
            and t.track.anchor in (CASTER, TARGET)
            and math.hypot(t.anchor.x - near[0], t.anchor.y - near[1]) <= reach
            for t in self.tracks
        )

    def update(self, dt: float) -> None:
        self.notes = HitNotes()
        self._run_due(dt)
        for playing in self.tracks:
            playing.clock += dt * playing.rate
            playing.anchor.follow(self._visuals)
            if playing.done and playing.track.stain:
                self._stain(playing)
        self.tracks = [playing for playing in self.tracks if not playing.done]
        for link in self.links:
            link.age += dt
            link.source.follow(self._visuals)
            link.goal.follow(self._visuals)
        self.links = [link for link in self.links if not link.done]
        for flight in self.flights.values():
            flight.age += dt
        self.flights = {pid: f for pid, f in self.flights.items() if not f.done}
        for figure in self.fallen:
            figure.age += dt
            figure.topple()
        self.fallen = [figure for figure in self.fallen if not figure.done]
        for image in self.afterimages:
            image.age += dt
        self.afterimages = [image for image in self.afterimages if not image.done]

    def _run_due(self, dt: float) -> None:
        """Run what has waited long enough, as part of the turn that asked for it."""
        due = [(turn, action) for delay, turn, action in self._waiting if delay <= dt]
        self._waiting = [(d - dt, turn, act) for d, turn, act in self._waiting if d > dt]
        now = self.turn
        for self.turn, action in due:
            action()
        self.turn = now

    def _start(
        self,
        sheet: EffectSheet,
        name: str,
        anchor: Anchor,
        delay: float,
        angle: float,
        bloodless: bool = False,
    ) -> None:
        for track in sheet.of(name):
            playing = self._playing(track, anchor, delay, angle, 1.0)
            playing.bloodless = bloodless
            self.tracks.append(playing)

    @staticmethod
    def _playing(
        track: EffectTrack, anchor: Anchor, delay: float, angle: float, rate: float
    ) -> PlayingTrack:
        """Pictures are drawn facing right, so a turn to the left mirrors them first."""
        mirrored = abs(angle) > math.pi / 2 + 0.01
        if mirrored:
            angle -= math.copysign(math.pi, angle)
        return PlayingTrack(track, anchor, -track.start - delay * rate, rate, angle, mirrored)

    def _join(
        self, sheet: EffectSheet, who: str, points: dict[str, Anchor], delay: float
    ) -> None:
        for link in sheet.links:
            source, goal = points.get(link.source), points.get(link.goal)
            if link.who == who and source is not None and goal is not None:
                self.links.append(PlayingLink(link, source, goal, -link.start - delay))

    def _stain(self, playing: PlayingTrack) -> None:
        spot = playing.anchor
        self.stains.append(
            Stain(
                playing.track,
                spot.x,
                spot.y,
                playing.tint,
                playing.mirrored,
                playing.owner,
                playing.turn,
            )
        )
        del self.stains[:-STAIN_LIMIT]
