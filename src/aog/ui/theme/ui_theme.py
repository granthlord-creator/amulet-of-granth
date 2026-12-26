"""
Classes or Structs:
    UiTheme: Frozen bundle of the text renderer and every theme painter.

Purpose:
    This module gives panels one object with everything they need to look right.
    Without it each panel would need five separate painters in its constructor.
    It also makes sure painters, and the art they remember, are shared.

Description:
    UiTheme is a frozen dataclass passed to panels by constructor injection.
    The build method creates the painters around one shared FontBook.
    Tests can build it without a window because painters only need surfaces.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.rendering.font_book import FontBook
from aog.rendering.reading_text import ReadingText
from aog.rendering.text_renderer import TextRenderer
from aog.ui.theme.clock_painter import ClockPainter
from aog.ui.theme.frame_painter import FramePainter
from aog.ui.theme.heading_painter import HeadingPainter
from aog.ui.theme.hourglass_painter import HourglassPainter
from aog.ui.theme.icon_painter import IconPainter
from aog.ui.theme.key_cap_painter import KeyCapPainter
from aog.ui.theme.power_icon_painter import PowerIconPainter
from aog.ui.theme.sand_backdrop import SandBackdrop


@dataclass(frozen=True, slots=True)
class UiTheme:
    text: TextRenderer
    frames: FramePainter
    hourglass: HourglassPainter
    clock: ClockPainter
    icons: IconPainter
    powers: PowerIconPainter
    headings: HeadingPainter
    keys: KeyCapPainter
    backdrop: SandBackdrop
    reading: ReadingText

    @classmethod
    def build(cls, fonts: FontBook) -> UiTheme:
        text = TextRenderer(fonts)
        return cls(
            text=text,
            frames=FramePainter(),
            hourglass=HourglassPainter(),
            clock=ClockPainter(),
            icons=IconPainter(),
            powers=PowerIconPainter(),
            headings=HeadingPainter(fonts),
            keys=KeyCapPainter(text),
            backdrop=SandBackdrop(),
            reading=ReadingText(),
        )
