"""Desktop app: a window with the user interface (pywebview). Run: python desktop.py"""
import sys
from pathlib import Path

import webview

from scenar.api import Api

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))


def selftest() -> None:
    """Check of the packaged app (used when building)."""
    import anthropic  # noqa: F401
    import certifi  # noqa: F401 – ECB rate over https
    from google import genai  # noqa: F401
    import docx

    from scenar import costs, i18n, store, video  # noqa: F401
    from scenar.pipeline import DEFAULT_TEMPLATE, default_general_prompt, default_series_prompt

    files = [ROOT / "ui" / "index.html", ROOT / "ui" / "i18n.js", DEFAULT_TEMPLATE]
    files += [default_general_prompt(l) for l in i18n.LANGS] + [default_series_prompt(l) for l in i18n.LANGS]
    for f in files:
        assert f.exists(), f"missing {f}"
    docx.Document(str(DEFAULT_TEMPLATE))
    exe = video.ffmpeg_exe()
    print("selftest ok:", exe)


def main() -> None:
    if "--selftest" in sys.argv:
        selftest()
        return
    api = Api()
    window = webview.create_window(
        "Script Transcriber",
        url=str(ROOT / "ui" / "index.html"),
        js_api=api,
        width=1280, height=860, min_size=(960, 680),
        background_color="#f4f1ea", text_select=True,
    )
    api.window = window
    webview.start()


if __name__ == "__main__":
    main()
