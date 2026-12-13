"""Subtitle loading: SRT (timed) or TXT (with or without timing)."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Cue:
    start: float  # seconds
    end: float
    text: str


_TS = r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})"
_SRT_TIME = re.compile(_TS + r"\s*-->\s*" + _TS)
_TAG = re.compile(r"<[^>]+>|\{\\[^}]*\}")


def _secs(h, m, s, ms) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000


def read_text(path: str | Path) -> str:
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "cp1250", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def parse(path: str | Path) -> tuple[list[Cue], str]:
    """Return (list of timed cues, full text).

    If the file has no timestamps (plain TXT), the list is empty: the model
    gets the whole text and matches the lines to the picture itself.
    """
    text = read_text(path).replace("\r\n", "\n").replace("\r", "\n")
    cues: list[Cue] = []
    for block in re.split(r"\n\s*\n", text):
        lines = [l for l in block.strip().split("\n") if l.strip()]
        for i, line in enumerate(lines):
            m = _SRT_TIME.search(line)
            if m:
                g = m.groups()
                body = " ".join(_TAG.sub("", l).strip() for l in lines[i + 1:])
                body = re.sub(r"\s+", " ", body).strip()
                if body:
                    cues.append(Cue(_secs(*g[:4]), _secs(*g[4:]), body))
                break
    return cues, text


def fmt(t: float) -> str:
    t = int(t)
    return f"{t // 3600:d}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60:02d}:{t % 60:02d}"


def plain_text(cues: list[Cue]) -> str:
    return "\n".join(f"[{fmt(c.start)}] {c.text}" for c in cues)
