#!/usr/bin/env python3
"""Command line:  python transcribe.py VIDEO SUBTITLES -o script.docx --preset "My series" --episode 8"""
import argparse
from pathlib import Path

from scenar import backends, costs, i18n, store
from scenar.pipeline import DEFAULT_TEMPLATE, Settings, transcribe


def main() -> None:
    ap = argparse.ArgumentParser(description="Transcribe a foreign-language episode into a screenplay (.docx).")
    ap.add_argument("video")
    ap.add_argument("subtitles", help=".srt or .txt in the original language")
    ap.add_argument("-o", "--out", default=None, help="output .docx")
    ap.add_argument("--lang", default=None, choices=i18n.LANGS,
                    help="language of the screenplay (default: from the preset, else the app's language)")
    ap.add_argument("--source-lang", default=None, choices=i18n.SOURCE_LANGS,
                    help="language of the original (default: from the preset, else en); "
                         "the same as --lang means transcription only, without translation")
    ap.add_argument("--preset", default=None,
                    help="preset name from the app (instructions, names, context, template and AI are taken from it)")
    ap.add_argument("--template", default=None)
    ap.add_argument("--instructions", default=None, help="file with general instructions for the model")
    ap.add_argument("--series-instructions", default=None, help="file with instructions for the series")
    ap.add_argument("--names", default=None, help="file with name changes (Original = New name)")
    ap.add_argument("--context", default=None, help="optional .txt/.md describing the series and characters")
    ap.add_argument("--series", default=None)
    ap.add_argument("--season", default=None)
    ap.add_argument("--episode", default="")
    ap.add_argument("--title", default="", help="original episode title")
    ap.add_argument("--title-local", default="", help="episode title in the screenplay language (else the model suggests one)")
    ap.add_argument("--version", default=None)
    ap.add_argument("--ai", default=None, choices=["claude", "gemini"], help="AI provider (default gemini)")
    ap.add_argument("--model", default=None, help="e.g. gemini-4-carbon or claude-opus-5-5")
    ap.add_argument("--effort", default=None, choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--frame-every", type=float, default=None, help="seconds between frames (default 2)")
    ap.add_argument("--chunk", type=float, default=0.0, help="chunk length in seconds (default Claude 150, Gemini 300)")
    ap.add_argument("--work-dir", default=None, help="where to keep frames and intermediate results (JSON)")
    a = ap.parse_args()

    st = store.Store()
    lang = i18n.norm(a.lang or st.lang)
    pr: dict = {}
    if a.preset:
        match = [p for p in st.list_presets() if a.preset in (p["id"], p["name"])]
        if not match:
            names = ", ".join(p["name"] for p in st.list_presets()) or "none"
            ap.error(f"preset “{a.preset}” does not exist (available: {names})")
        pr = st.load_preset(match[0]["id"])

    def pick(cli, key, default):
        return cli if cli is not None else pr.get(key) or default

    def read(path):
        return Path(path).read_text(encoding="utf-8")

    target = i18n.norm(a.lang or pr.get("target_lang") or st.lang)
    source = i18n.norm_source(pick(a.source_lang, "source_lang", "en"))
    provider = pick(a.ai, "provider", "gemini")
    model = a.model or pr.get("model_" + provider) or backends.MODELS[provider][0]["id"]
    s = Settings(
        video=Path(a.video), subtitles=Path(a.subtitles), out=Path(a.out or Path(a.video).with_suffix(".docx")),
        lang=lang, target_lang=target, source_lang=source, template=Path(a.template or pr.get("template") or DEFAULT_TEMPLATE),
        general_prompt=read(a.instructions) if a.instructions else st.general_prompt(target),
        series_prompt=read(a.series_instructions) if a.series_instructions else pr.get("series_prompt", ""),
        names_text=read(a.names) if a.names else store.rows_to_text(pr.get("names", [])),
        context=read(a.context) if a.context else pr.get("context", ""),
        preset=pr.get("name", ""),
        series=pick(a.series, "series", ""), season=pick(a.season, "season", ""), episode=a.episode,
        title=a.title, title_local=a.title_local, version=pick(a.version, "version", "1.0"),
        provider=provider, model=model, effort=pick(a.effort, "effort", "high"),
        frame_every=float(pick(a.frame_every, "frame_every", 2.0)),
        chunk_seconds=a.chunk, work_dir=Path(a.work_dir) if a.work_dir else None,
    )
    try:
        transcribe(s)
    finally:
        if s.usage.requests:
            print(s.t("log_cost", amount=costs.fmt_money(s.usage.usd, "USD", lang), n=s.usage.requests))


if __name__ == "__main__":
    main()
