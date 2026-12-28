"""
Classes or Structs:
    ClassPathLoader: Turns the records of class_paths json into ClassPath objects.

Purpose:
    This module loads what every class learns on its way up.
    Mistakes in the file stop the game at once instead of hiding until level 20.
    The content registry only ever sees finished, checked paths.

Description:
    ClassPathLoader is stateless and is called by the ContentLoader.
    Every mods table is checked against MOD_KEYS, like those of races and classes.
    Steps are sorted by level, so their order in the file doesn't matter.
"""

from __future__ import annotations

from typing import Any

from aog.content.class_path import ClassPath, PathStep
from aog.content.modifier_keys import MOD_KEYS
from aog.content.talent_template import TalentTemplate


class ClassPathLoader:
    @classmethod
    def paths(cls, records: dict[str, list[dict[str, Any]]]) -> dict[str, ClassPath]:
        return {key: cls._path(steps) for key, steps in records.items()}

    @classmethod
    def _path(cls, records: list[dict[str, Any]]) -> ClassPath:
        steps = [cls._step(record, records[0]) for record in records]
        return ClassPath(tuple(sorted(steps, key=lambda step: step.level)))

    @classmethod
    def _step(cls, record: dict[str, Any], first: dict[str, Any]) -> PathStep:
        """One step; a step without options of its own offers those of the first step again."""
        source = record if "options" in record else first
        return PathStep(
            level=int(record["level"]),
            options=tuple(cls._talent(option) for option in source["options"]),
            title=record.get("title", ""),
            picks=int(record.get("picks", 1)),
            needs=record.get("needs", ""),
            echo=bool(record.get("echo", False)),
        )

    @staticmethod
    def _talent(record: dict[str, Any]) -> TalentTemplate:
        mods = dict(record.get("mods", {}))
        unknown = set(mods) - MOD_KEYS
        if unknown:
            raise ValueError(f"unknown modifiers on {record['key']}: {sorted(unknown)}")
        return TalentTemplate(
            key=record["key"],
            name=record["name"],
            desc=record["desc"],
            ability=bool(record.get("ability", False)),
            upgrades=tuple(record.get("upgrades", ())),
            mods=mods,
        )
