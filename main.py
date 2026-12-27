"""
Classes or Structs:
    None

Purpose:
    This script launches The Amulet of Granth from the repository root.
    It reads the command line, such as a fixed seed or a smoke test screenshot path.
    Everything else lives in the aog package under src.

Description:
    The script puts src on the import path when it runs from a source checkout.
    It turns the command line into LaunchOptions and calls GameApp.run.
    A smoke test renders ninety frames with a short script, saves a screenshot and exits.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parent / "src"
if SOURCE_DIR.is_dir() and str(SOURCE_DIR) not in sys.path:
    sys.path.insert(0, str(SOURCE_DIR))

from aog.app.app_config import LaunchOptions, ScriptStep  # noqa: E402
from aog.app.game_app import GameApp  # noqa: E402

SMOKE_FRAMES = 90
SMOKE_SEED = 1


def parse_options(argv: list[str] | None = None) -> LaunchOptions:
    parser = argparse.ArgumentParser(description="The Amulet of Granth")
    parser.add_argument("--seed", type=int, default=None, help="start a new run with this map seed")
    parser.add_argument(
        "--smoke-test",
        metavar="PNG",
        default=None,
        help="render 90 frames, save a screenshot and exit (used by CI)",
    )
    parser.add_argument("--race", default=None, help="race key for a smoke test, e.g. orc")
    parser.add_argument("--class", dest="cls", default=None, help="class key for a smoke test")
    args = parser.parse_args(argv)
    if not args.smoke_test:
        return LaunchOptions(seed=args.seed)
    screenshot = Path(args.smoke_test).resolve()
    os.environ.setdefault("GRANTH_SAVE_DIR", str(screenshot.parent / "smoke-save"))
    script = (ScriptStep("action", ("wait",)), ScriptStep("peek", True))
    return LaunchOptions(
        seed=SMOKE_SEED,
        class_key=args.cls,
        race_key=args.race,
        max_frames=SMOKE_FRAMES,
        screenshot=str(screenshot),
        script=script,
    )


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    options = parse_options()
    GameApp(options).run()
    if options.testing:
        print("smoke test OK")


if __name__ == "__main__":
    main()
