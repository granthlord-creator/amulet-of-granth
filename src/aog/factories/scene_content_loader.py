"""
Classes or Structs:
    SceneContentLoader: Builds scenes and furnishings from their JSON records.

Purpose:
    This module keeps the format of the hand-made rooms in one place.
    A row of the wrong length or a second door is a typo that should fail at startup.
    Writers can add a room or a line without touching any code.

Description:
    SceneContentLoader is a Factory that turns records into frozen templates.
    The lines of a scene become staged argument scripts that are appended to the shared list.
    It only reads data passed in, so it is safe to run inside the background content job.
"""

from __future__ import annotations

from typing import Any

from aog.content.argument_script import ArgumentScript
from aog.content.furnishing_template import FurnishingGroup, FurnishingTemplate
from aog.content.scene_template import DOOR, SceneRole, SceneTemplate


class SceneContentLoader:
    @staticmethod
    def scripts(records: list[dict[str, Any]]) -> tuple[ArgumentScript, ...]:
        """The conversations of all scenes, in the order of their records."""
        return tuple(
            ArgumentScript(tuple(r["lines"]), staged=True) for r in records if "lines" in r
        )

    @staticmethod
    def scenes(records: list[dict[str, Any]], first_script: int) -> dict[str, SceneTemplate]:
        out: dict[str, SceneTemplate] = {}
        script = first_script
        for record in records:
            r = dict(record)
            r["rows"], r["floors"] = tuple(r["rows"]), tuple(r["floors"])
            r["cast"] = {mark: SceneRole(**role) for mark, role in r.get("cast", {}).items()}
            if r.pop("lines", None):
                r["script"] = script
                script += 1
            scene = SceneTemplate(**r)
            uneven = any(len(row) != scene.width for row in scene.rows)
            if uneven or "".join(scene.rows).count(DOOR) != 1 or scene.key in out:
                raise ValueError(f"scene {scene.key!r}: uneven rows, doors or a double key")
            out[scene.key] = scene
        return out

    @staticmethod
    def furnishings(records: dict[str, dict[str, Any]]) -> dict[str, FurnishingTemplate]:
        return {
            biome: FurnishingTemplate(
                tuple(
                    FurnishingGroup(tuple(g["rows"]), g.get("min_floor", 1)) for g in r["groups"]
                ),
                r["loose"],
                tuple(r["group_count"]),
                tuple(r["loose_count"]),
            )
            for biome, r in records.items()
        }
