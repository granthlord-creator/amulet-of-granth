"""
Classes or Structs:
    BrowserCheck: Opens the built page in a real browser and fails when the game does not run.

Purpose:
    This script stops a broken web version from being published.
    The Python tests can't see problems that only happen inside a browser.
    It checks the same files that are about to go online.

Description:
    BrowserCheck serves build/web on this computer and drives an installed browser with Playwright.
    One visit opens the title screen as a player would, and one plays the run in smoke_main.py.
    The server runs on a background thread, and both visits happen on the main thread.
"""

from __future__ import annotations

import argparse
import functools
import logging
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import Browser, Error, Page, sync_playwright

WEB = Path(__file__).resolve().parent
sys.path.insert(0, str(WEB / "page"))

from play import GameRequestHandler  # noqa: E402

logger = logging.getLogger(__name__)

OUTPUT = WEB.parent / "build" / "web"
SMOKE_MAIN = WEB / "smoke_main.py"
FAILED = "Something went wrong"
FINISHED = "The sands have settled."
TIMEOUT_MS = 120_000
TITLE_MS = 5_000
# An empty canvas has one colour, and the title screen has far more than this.
MIN_COLOURS = 16
COUNT_COLOURS = """() => {
    const canvas = document.getElementById("canvas");
    const { data } = canvas.getContext("2d").getImageData(0, 0, canvas.width, canvas.height);
    return new Set(new Uint32Array(data.buffer)).size;
}"""


class BrowserCheck:
    def __init__(self, browser: Browser, address: str) -> None:
        self._browser = browser
        self._address = address

    def check_title(self) -> None:
        """Open the game like a player and make sure that it keeps drawing."""
        page, errors = self._open()
        page.wait_for_function("document.body.classList.contains('playing')")
        page.wait_for_timeout(TITLE_MS)
        self._assert_healthy(page, errors)
        if not page.evaluate("document.body.classList.contains('playing')"):
            raise RuntimeError("the game stopped at the title screen")
        colours = page.evaluate(COUNT_COLOURS)
        if colours < MIN_COLOURS:
            raise RuntimeError(f"the title screen is empty, it has {colours} colours")
        page.context.close()
        logger.info("title screen OK")

    def check_run(self) -> None:
        """Play a short scripted run to its end."""
        page, errors = self._open(SMOKE_MAIN)
        self._wait_for_note(page, FINISHED)
        self._assert_healthy(page, errors)
        page.context.close()
        logger.info("scripted run OK")

    def _open(self, main: Path | None = None) -> tuple[Page, list[str]]:
        # A new context has no saves, so every check starts as a new player.
        page = self._browser.new_context().new_page()
        page.set_default_timeout(TIMEOUT_MS)
        errors: list[str] = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: logger.info("browser: %s", message.text))
        if main is not None:
            page.route("**/web_main.py", lambda route: route.fulfill(path=main))
        page.goto(self._address)
        page.wait_for_function(
            "failed => !document.getElementById('go').hidden"
            " || document.getElementById('note').textContent.includes(failed)",
            arg=FAILED,
        )
        self._assert_healthy(page, errors)
        page.click("#go")
        return page, errors

    def _wait_for_note(self, page: Page, text: str) -> None:
        page.wait_for_function(
            "texts => texts.some("
            "text => document.getElementById('note').textContent.includes(text))",
            arg=[text, FAILED],
        )

    @staticmethod
    def _assert_healthy(page: Page, errors: list[str]) -> None:
        note = page.text_content("#note") or ""
        if FAILED in note:
            raise RuntimeError(note)
        if errors:
            raise RuntimeError(f"the page reported errors: {errors}")


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description="Check the built web version in a real browser")
    parser.add_argument("--folder", type=Path, default=OUTPUT, help="the built page")
    parser.add_argument("--channel", default="chrome", help="installed browser, e.g. msedge")
    args = parser.parse_args()
    handler = functools.partial(GameRequestHandler, directory=str(args.folder))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(channel=args.channel)
                check = BrowserCheck(browser, f"http://127.0.0.1:{server.server_port}/")
                check.check_title()
                check.check_run()
                browser.close()
        except (Error, RuntimeError) as error:
            logger.error("browser check FAILED: %s", error)
            return 1
        finally:
            server.shutdown()
    logger.info("browser check OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
