"""Frame extraction with ffmpeg (bundled via imageio-ffmpeg, otherwise the system one)."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from .i18n import AppError

# On Windows, do not let ffmpeg open a black console window
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0


@dataclass
class Frame:
    time: float
    path: Path


def ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:  # noqa: BLE001 – package missing or no binary for this platform
        pass
    exe = shutil.which("ffmpeg")
    if not exe:
        raise AppError("ffmpeg_missing")
    return exe


def duration(video: str | Path) -> float:
    """Video length in seconds (parsed from `ffmpeg -i`, so ffprobe is not needed)."""
    proc = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", str(video)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          creationflags=_NO_WINDOW)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
    if not m:
        raise AppError("video_unreadable")
    h, mnt, s = m.groups()
    return int(h) * 3600 + int(mnt) * 60 + float(s)


def extract_frames(video: str | Path, out_dir: str | Path, every: float = 2.0, width: int = 640,
                   progress=None, should_cancel=None) -> list[Frame]:
    """Save one frame every `every` seconds (JPEG, `width` px wide)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("f_*.jpg"):
        old.unlink()
    total = duration(video)
    cmd = [
        ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-nostdin", "-progress", "pipe:1",
        "-i", str(video),
        "-vf", f"fps=1/{every},scale={width}:-2",
        "-q:v", "6", str(out / "f_%05d.jpg"),
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                            creationflags=_NO_WINDOW)
    for line in proc.stdout:  # type: ignore[union-attr]
        if should_cancel and should_cancel():
            proc.kill()
            raise InterruptedError()
        if progress and line.startswith("out_time_ms="):
            try:
                progress(min(1.0, int(line.split("=")[1]) / 1e6 / total))
            except ValueError:
                pass
    if proc.wait() != 0:
        raise AppError("ffmpeg_failed")
    files = sorted(out.glob("f_*.jpg"))
    # the fps filter takes the frame from the middle of each interval
    return [Frame(time=i * every + every / 2, path=p) for i, p in enumerate(files)]
