"""
Classes or Structs:
    None

Purpose:
    This module writes a tiny library that lets tcod load inside a web page.
    The tcod wheel for browsers expects SDL3, while Pyodide only has the SDL2 that pygame uses.
    The game never uses the SDL half of tcod, so empty stand-ins are enough.

Description:
    The build_stub function writes a WebAssembly side module by hand, so no compiler is needed.
    SDL functions that tcod only stores the address of trap if they are ever called.
    The three functions tcod calls while it is imported answer harmlessly.
"""

from __future__ import annotations

SDL_VERSION = 3_002_000
ADDRESS_ONLY = (
    "SDL_IOprintf",
    "SDL_Log",
    "SDL_LogCritical",
    "SDL_LogDebug",
    "SDL_LogError",
    "SDL_LogInfo",
    "SDL_LogMessage",
    "SDL_LogTrace",
    "SDL_LogVerbose",
    "SDL_LogWarn",
    "SDL_RenderDebugTextFormat",
    "SDL_SetError",
    "SDL_asprintf",
    "SDL_snprintf",
    "SDL_sscanf",
    "SDL_swprintf",
)


def _unsigned(value: int) -> bytes:
    """LEB128, the way WebAssembly writes sizes and indexes."""
    out = bytearray()
    while value > 0x7F:
        out.append(value & 0x7F | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def _signed(value: int) -> bytes:
    """Signed LEB128 of a non-negative constant."""
    out = bytearray()
    while value > 0x3F:
        out.append(value & 0x7F | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def _sized(data: bytes) -> bytes:
    return _unsigned(len(data)) + data


def _section(number: int, data: bytes) -> bytes:
    return bytes([number]) + _sized(data)


def _vector(items: list[bytes]) -> bytes:
    return _unsigned(len(items)) + b"".join(items)


def build_stub() -> bytes:
    """The bytes of the stand-in library."""
    nothing, trap, end = b"\x00", b"\x00", b"\x0b"
    types = [
        b"\x60\x00\x00",  # () -> nothing
        b"\x60\x00\x01\x7f",  # () -> int
        b"\x60\x01\x7f\x00",  # (int) -> nothing
        b"\x60\x02\x7f\x7f\x00",  # (int, int) -> nothing
    ]
    functions = [(name, 0, nothing + trap + end) for name in ADDRESS_ONLY] + [
        ("SDL_GetVersion", 1, nothing + b"\x41" + _signed(SDL_VERSION) + end),
        ("SDL_SetLogPriorities", 2, nothing + end),
        ("SDL_SetLogOutputFunction", 3, nothing + end),
    ]
    exports = [
        _sized(name.encode()) + b"\x00" + _unsigned(index)
        for index, (name, _, _) in enumerate(functions)
    ]
    # The dylink section marks a side module; this one needs no memory or table space.
    dylink = _sized(b"dylink.0") + b"\x01" + _sized(b"\x00\x00\x00\x00")
    return b"\x00asm\x01\x00\x00\x00" + b"".join(
        (
            _section(0, dylink),
            _section(1, _vector(types)),
            _section(3, _vector([_unsigned(kind) for _, kind, _ in functions])),
            _section(7, _vector(exports)),
            _section(10, _vector([_sized(body) for _, _, body in functions])),
        )
    )
