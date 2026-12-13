"""Name changes: lines `Original = New name`, optionally followed by a note after #."""
from __future__ import annotations

import re
from pathlib import Path


def load(path: str | Path | None) -> tuple[dict[str, str], str]:
    """Return (mapping original -> new name, the whole file text for the prompt)."""
    if not path or not Path(path).exists():
        return {}, ""
    text = Path(path).read_text(encoding="utf-8")
    return parse(text), text


def parse(text: str) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        m = re.match(r"(.+?)\s*(?:=|->|→|:)\s*(.+)", line)
        if m:
            mapping[m.group(1).strip()] = m.group(2).strip()
    return mapping


def apply_exact(name: str, mapping: dict[str, str]) -> str:
    """For character names (speaker headings, character lists): exact, case-insensitive replacement."""
    low = {k.lower(): v for k, v in mapping.items()}
    if name.lower() in low:
        return low[name.lower()]
    parts = name.split()
    if parts and parts[0].lower() in low and len(parts) <= 2:  # "John VO" -> "Jan VO"
        return " ".join([low[parts[0].lower()], *parts[1:]])
    return low.get(name.lower(), name)


def leftovers(text: str, mapping: dict[str, str]) -> list[str]:
    """Original names that are still in the translated text (also inflected forms such as "Johnny")."""
    found = []
    for orig, new in mapping.items():
        if orig.lower() in new.lower():
            continue  # e.g. Alex = Alexander – the original is part of the new name
        if orig.strip() and re.search(r"\b" + re.escape(orig), text, re.IGNORECASE):
            found.append(orig)
    return found


# common capitalised English words that are not names
_NOT_NAMES = set("""I Im Ill Ive Id The A An And But Or So Oh Ok Okay Yes No Hey Hi Hello Please Thanks Thank Sorry Well
Mr Mrs Ms Miss Dr Sir Madam Mom Dad Mommy Daddy God Jesus Christ Lord Christmas Monday Tuesday Wednesday Thursday
Friday Saturday Sunday January February March April May June July August September October November December
What Why How Who Where When Which This That These Those There Here It Its We You He She They Me My Your His Her
Our Their Let Lets Just Now Then If Is Are Was Were Do Does Did Dont Not All One Two Come Look Wait Stop Go Get
Good Right Sure Maybe Because Like Really Uh Um Ah Huh Wow Whoa Yeah Yep Nope Guys Man Okay English American""".split())


def subtitle_names(text: str, min_count: int = 2) -> list[str]:
    """Capitalised words in the middle of a sentence (probably names) that repeat in the subtitles."""
    counts: dict[str, int] = {}
    for m in re.finditer(r"(?<![.!?♪\-–—:\"]\s)(?<=\s)([A-Z][a-z]{2,})\b", text):
        w = m.group(1)
        if w not in _NOT_NAMES:
            counts[w] = counts.get(w, 0) + 1
    return [w for w, n in sorted(counts.items(), key=lambda x: -x[1]) if n >= min_count]
