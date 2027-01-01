"""
Classes or Structs:
    None

Purpose:
    This script builds the web version of the game into build/web.
    The result is a plain folder that any web server can host, and it needs no internet.
    The game in it is the same Python code as on the desktop, not a translation.

Description:
    The script bakes the audio, packs src/aog into game.zip and adds Pyodide with its wheels.
    Downloads and baked audio are kept in build/web-cache for the next build.
    With --zip it also packs the folder for sharing.
"""

from __future__ import annotations

import argparse
import logging
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from audio_baker import AudioBaker  # noqa: E402
from runtime_fetcher import RuntimeFetcher  # noqa: E402
from sdl_stub import build_stub  # noqa: E402

logger = logging.getLogger(__name__)

PACKAGE = ROOT / "src" / "aog"
PAGE = ROOT / "web" / "page"
OUTPUT = ROOT / "build" / "web"
CACHE = ROOT / "build" / "web-cache"
SHARE_NAME = "AmuletOfGranth-Web"


def pack_game(target: Path, audio: Path) -> None:
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(PACKAGE.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                archive.write(path, Path("aog") / path.relative_to(PACKAGE))
        for path in sorted(audio.rglob("*.ogg")):
            archive.write(path, Path("aog") / "data" / path.relative_to(audio))


def build() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    logger.info("rendering music and sounds (a minute or two the first time)")
    audio = AudioBaker(PACKAGE, CACHE).bake()
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    shutil.copytree(PAGE, OUTPUT)
    RuntimeFetcher(CACHE).install(OUTPUT / "pyodide")
    (OUTPUT / "sdl_stub.wasm").write_bytes(build_stub())
    pack_game(OUTPUT / "game.zip", audio)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description="Build the web version of the game")
    parser.add_argument("--zip", action="store_true", help="also pack it into one zip to share")
    args = parser.parse_args()
    build()
    logger.info("built %s - start it with: python %s", OUTPUT, OUTPUT / "play.py")
    if args.zip:
        logger.info(
            "packed %s", shutil.make_archive(str(ROOT / "build" / SHARE_NAME), "zip", OUTPUT)
        )


if __name__ == "__main__":
    main()
