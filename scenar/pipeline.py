"""Main flow: video + subtitles -> scenes in the screenplay language -> .docx."""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import backends, costs, docx_writer, i18n, names, subtitles, video

# in the packaged app (PyInstaller) the bundled files live in sys._MEIPASS
ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
DEFAULT_TEMPLATE = ROOT / "template" / "template.docx"
PROMPTS = ROOT / "config" / "prompts"


def default_general_prompt(lang: str) -> Path:
    return PROMPTS / f"general.{i18n.norm(lang)}.md"


def default_series_prompt(lang: str) -> Path:
    return PROMPTS / f"series.{i18n.norm(lang)}.md"


@dataclass
class Settings:
    video: Path
    subtitles: Path
    out: Path
    lang: str = "en"           # language of the app (log, errors, warnings)
    target_lang: str = ""      # language of the screenplay and the instructions (empty = `lang`)
    source_lang: str = "en"    # language of the original (same as target = transcription only)
    template: Path = DEFAULT_TEMPLATE
    general_prompt: str = ""   # general instructions (empty = built-in ones for `target_lang`)
    series_prompt: str = ""    # instructions for this series (from the preset)
    names_text: str = ""       # names list: "Original = New name  # note"
    context: str = ""          # free text about the series and its characters
    preset: str = ""           # preset name (for the log and the .docx properties)
    series: str = ""
    season: str = ""
    episode: str = ""
    title: str = ""            # original episode title – the model translates it
    title_local: str = ""      # if filled in, used instead of the model's suggestion
    version: str = "1.0"
    provider: str = "gemini"   # gemini | claude
    model: str = "gemini-4-carbon"
    effort: str = "high"       # low | medium | high | xhigh | max
    frame_every: float = 2.0   # seconds between frames (Claude)
    frame_width: int = 640
    chunk_seconds: float = 0.0  # 0 = default (Claude 150 s, Gemini 300 s)
    work_dir: Path | None = None
    api_key: str = ""          # empty = ANTHROPIC_API_KEY / GOOGLE_API_KEY from the environment
    should_cancel: Callable[[], bool] = lambda: False
    log: Callable[[str], None] = print
    progress: Callable[[float, str], None] = lambda f, msg: None
    debug_json: bool = True
    warnings: list[str] = field(default_factory=list)
    usage: costs.Usage = field(default_factory=costs.Usage)  # actual token use and cost

    def __post_init__(self):
        self.lang = i18n.norm(self.lang)
        self.target_lang = i18n.norm(self.target_lang or self.lang)
        self.source_lang = i18n.norm_source(self.source_lang)

    def t(self, key: str, **kw) -> str:
        return i18n.t(self.lang, key, **kw)

    @property
    def language_name(self) -> str:
        """Screenplay language, in English (for the model)."""
        return i18n.LANG_NAMES_EN[self.target_lang]

    @property
    def source_name(self) -> str:
        return i18n.SOURCE_NAMES_EN[self.source_lang]

    @property
    def same_language(self) -> bool:
        """The original is already in the screenplay language: transcribe, do not translate."""
        return self.source_lang == self.target_lang


BLOCK = {
    "type": "object",
    "properties": {
        "type": {"type": "string", "enum": ["action", "dialogue", "transition"]},
        "character": {"type": "string", "description": "Character name (dialogue only), otherwise empty."},
        "extension": {"type": "string", "description": "Voice-over / off-screen abbreviation as in the instructions, or empty."},
        "text": {"type": "string"},
    },
    "required": ["type", "character", "extension", "text"],
    "additionalProperties": False,
}

CHUNK_SCHEMA = {
    "type": "object",
    "properties": {
        "scenes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "continues_previous": {"type": "boolean"},
                    "start": {"type": "string", "description": "Start time of the scene, mm:ss"},
                    "int_ext": {"type": "string", "enum": ["INT", "EXT", "INT/EXT"]},
                    "location": {"type": "string"},
                    "time_of_day": {"type": "string", "description": "Time of day as in the instructions, e.g. DAY, NIGHT."},
                    "characters": {"type": "array", "items": {"type": "string"}},
                    "info": {"type": "string", "description": "One-line description of the scene."},
                    "blocks": {"type": "array", "items": BLOCK},
                },
                "required": ["continues_previous", "start", "int_ext", "location", "time_of_day",
                             "characters", "info", "blocks"],
                "additionalProperties": False,
            },
        },
        "roster": {
            "type": "array",
            "description": "Characters seen so far: name (as written in the screenplay) and a short visual description.",
            "items": {
                "type": "object",
                "properties": {"name": {"type": "string"}, "look": {"type": "string"}},
                "required": ["name", "look"],
                "additionalProperties": False,
            },
        },
        "story_so_far": {"type": "string", "description": "Short summary of the story so far (max. 10 sentences)."},
    },
    "required": ["scenes", "roster", "story_so_far"],
    "additionalProperties": False,
}

FINAL_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string", "description": "Episode title in the screenplay language, without quotes."},
        "summary": {"type": "array", "items": {"type": "string"}, "description": "Summary: 2–3 paragraphs."},
        "scene_info": {"type": "array", "items": {"type": "string"}, "description": "One info line per scene, in order."},
        "renames": {
            "type": "array",
            "description": "Unify names of characters/places that are written differently in different scenes.",
            "items": {
                "type": "object",
                "properties": {"from": {"type": "string"}, "to": {"type": "string"}},
                "required": ["from", "to"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["title", "summary", "scene_info", "renames"],
    "additionalProperties": False,
}


def mode_instructions(language: str, source: str) -> str:
    """The language section: transcription only, or transcription and translation."""
    if language == source:
        return (f"## Language and task: transcription only\n"
                f"The original is already in {language} and the screenplay is in {language}. Do NOT translate "
                "or rephrase the dialogue: write every line as it is spoken, word for word, following the "
                "subtitles (fix only obvious subtitle errors, and split lines correctly between speakers). "
                "This takes priority over any instruction about translating, adapting or making lines sound "
                f"natural. Write the action and everything else in {language}. Change names only if the "
                "names list says so.")
    return (f"## Language and task: transcription and translation\n"
            f"The original is in {source}. Write the whole screenplay in {language}: describe the action in "
            f"{language} and translate the dialogue from {source} into natural, spoken {language}.")


def build_system(general: str, series: str = "", names_text: str = "", context: str = "",
                 language: str = "English", source: str = "English") -> str:
    """System instructions: general → language and task → series → names list → characters."""
    parts = [general.strip(), mode_instructions(language, source)]
    if series.strip():
        parts.append("## Instructions for this series\n" + series.strip())
    names_clean = "\n".join(l for l in names_text.splitlines() if l.strip() and not l.lstrip().startswith("#"))
    if names_clean.strip():
        parts.append("## Names list (original = name in the screenplay)\n"
                     "This list takes priority over the general rules. Text after # is a note (e.g. inflection).\n"
                     + names_clean)
    if context.strip():
        parts.append("## Series and characters\n" + context.strip())
    return "\n\n".join(parts)


class Transcriber:
    def __init__(self, s: Settings):
        self.s = s
        if not s.chunk_seconds:
            s.chunk_seconds = 300.0 if s.provider == "gemini" else 150.0
        self.backend = backends.make(s)
        self.mapping = names.parse(s.names_text)
        general = s.general_prompt or default_general_prompt(s.target_lang).read_text(encoding="utf-8")
        self.system = build_system(general, s.series_prompt, s.names_text, s.context, s.language_name,
                                   s.source_name)
        self.sub_text = ""

    # ------------------------------------------------------------------
    def run(self) -> Path:
        s = self.s
        own_work = s.work_dir is None
        work = Path(s.work_dir or tempfile.mkdtemp(prefix="transcriber_"))
        work.mkdir(parents=True, exist_ok=True)
        try:
            return self._run(work)
        finally:
            self.backend.cleanup()
            if own_work:
                shutil.rmtree(work, ignore_errors=True)

    def _check_cancel(self) -> None:
        if self.s.should_cancel():
            raise InterruptedError(self.s.t("cancelled"))

    def _run(self, work: Path) -> Path:
        s = self.s
        if s.preset:
            s.log(s.t("log_preset", name=s.preset))
        s.log(s.t("log_ai", provider=s.provider, model=s.model))
        s.log(s.t("log_lang", src=s.source_lang.upper(), dst=s.target_lang.upper(),
                  mode=s.t("mode_same" if s.same_language else "mode_translate")))
        s.log(s.t("log_subs"))
        cues, full_sub_text = subtitles.parse(s.subtitles)
        self.sub_text = " ".join(c.text for c in cues) if cues else full_sub_text
        timed = bool(cues)
        s.log(s.t("log_cues", n=len(cues)) if timed else s.t("log_untimed"))
        if not timed:
            self.backend.full_transcript = full_sub_text

        total = video.duration(s.video)
        s.log(s.t("log_duration", d=subtitles.fmt(total)))
        self.backend.prepare(work, total)
        self._check_cancel()

        n_chunks = max(1, int(-(-total // s.chunk_seconds)))
        scenes: list[dict] = []
        roster: list[dict] = []
        story = ""
        s.log(s.t("log_chunks", n=n_chunks, s=int(s.chunk_seconds)))
        for ci in range(n_chunks):
            self._check_cancel()
            a, b = ci * s.chunk_seconds, min(total, (ci + 1) * s.chunk_seconds)
            s.progress(0.15 + 0.75 * ci / n_chunks, s.t("st_chunk", i=ci + 1, n=n_chunks))
            s.log(s.t("log_chunk", i=ci + 1, n=n_chunks, a=subtitles.fmt(a), b=subtitles.fmt(b)))
            intro = self._intro(ci, n_chunks, a, b, timed, scenes, roster, story)
            data = self.backend.call_chunk(self.system, intro, a, b, cues, timed, CHUNK_SCHEMA)
            if s.debug_json:
                (work / f"chunk_{ci + 1:02d}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            for sc in data["scenes"]:
                if sc["continues_previous"] and scenes:
                    prev = scenes[-1]
                    prev["blocks"] += sc["blocks"]
                    for c in sc["characters"]:
                        if c not in prev["characters"]:
                            prev["characters"].append(c)
                else:
                    scenes.append(sc)
            roster = data["roster"] or roster
            story = data["story_so_far"] or story

        self._check_cancel()
        s.log(s.t("log_final"))
        s.progress(0.92, s.t("st_summary"))
        final = self._finalize(scenes, story)
        if s.debug_json:
            (work / "final.json").write_text(json.dumps({"final": final, "scenes": scenes}, ensure_ascii=False, indent=1), encoding="utf-8")

        episode = self._build_episode(scenes, final)
        if s.preset:
            episode["comment"] = f"Preset: {s.preset}"
        out = docx_writer.write(episode, s.template, s.out, s.target_lang)
        self._check_names(episode)
        s.progress(1.0, s.t("st_done"))
        s.log(s.t("log_done", path=out))
        return out

    # ------------------------------------------------------------------
    def _intro(self, ci, n, a, b, timed, scenes, roster, story) -> str:
        fmt = subtitles.fmt
        intro = [f"Part {ci + 1} of {n}, time {fmt(a)} – {fmt(b)}."]
        if story:
            intro.append("Story so far: " + story)
        if roster:
            intro.append("Known characters (use these names): " +
                         "; ".join(f"{r['name']} – {r['look']}" for r in roster))
        if scenes:
            last = scenes[-1]
            tail = last["blocks"][-4:]
            intro.append(
                "Last scene of the previous part: "
                f"{last['int_ext']}. {last['location']} – {last['time_of_day']}; characters: {', '.join(last['characters'])}. "
                "It ends with: " + " | ".join(
                    (f"{x['character']}: " if x["type"] == "dialogue" else "") + x["text"] for x in tail))
            intro.append("If this part starts in the same scene, mark the first scene continues_previous=true.")
        else:
            intro.append("This is the beginning of the episode.")
        if not timed:
            intro.append("The subtitles have no timing – take the lines that belong to this part "
                         "from the full subtitles in the system instructions.")
        return "\n".join(intro)

    def _finalize(self, scenes: list[dict], story: str) -> dict:
        lang = self.s.language_name
        lines = []
        for i, sc in enumerate(scenes, 1):
            body = " ".join((f"{x['character']}: " if x["type"] == "dialogue" else "") + x["text"] for x in sc["blocks"])
            lines.append(f"SCENE {i}: {sc['int_ext']}. {sc['location']} – {sc['time_of_day']} | "
                         f"characters: {', '.join(sc['characters'])} | info: {sc['info']}\n{body[:1500]}")
        prompt = (
            "Here is the whole screenplay of the episode, scene by scene.\n\n" + "\n\n".join(lines) +
            f"\n\nStory summary: {story}\n\n"
            f"Original episode title: {self.s.title or '(not given)'}\n\n"
            f"Write everything in {lang}.\n" +
            ("1) Suggest the episode title (if the original title is given, use it as it is).\n" if self.s.same_language
             else "1) Suggest the episode title (if the original title is given, translate it).\n") +
            "2) Write a SUMMARY of the episode (2–3 paragraphs, present tense, style of a synopsis for the crew).\n"
            f"3) For each of the {len(scenes)} scenes write, in order, one concise Info line "
            "(e.g. 'The father admits the truth about the company to his son').\n"
            "4) If the same character or place is written differently in different scenes, list the unifications (renames)."
        )
        return self.backend.call_text(self.system, prompt, FINAL_SCHEMA)

    def _build_episode(self, scenes: list[dict], final: dict) -> dict:
        ren = {r["from"]: r["to"] for r in final.get("renames", []) if r["from"] and r["to"]}
        ren_low = {k.lower(): v for k, v in ren.items()}
        ep_no = self.s.episode or "1"
        infos = final.get("scene_info", [])
        out_scenes = []
        for i, sc in enumerate(scenes):
            loc = ren.get(sc["location"], sc["location"])
            chars = []
            for c in sc["characters"]:
                c = names.apply_exact(ren_low.get(c.lower(), c), self.mapping)
                if c and c not in chars:
                    chars.append(c)
            blocks = []
            for bl in sc["blocks"]:
                bl = dict(bl)
                if bl["type"] == "dialogue":
                    name = names.apply_exact(ren_low.get(bl["character"].lower(), bl["character"]), self.mapping)
                    bl["character"] = name
                    ext = (bl.get("extension") or "").strip().upper()
                    bl["extension"] = ext
                    label = f"{name} {ext}" if ext else name
                    if name and label not in chars and (ext or name not in chars):
                        chars.append(label)
                blocks.append(bl)
            heading = f"{ep_no}/{i + 1}. {sc['int_ext'].lower()}. {loc} – {sc['time_of_day'].lower()}"
            out_scenes.append({
                "heading": heading,
                "characters_line": ", ".join(chars),
                "info": infos[i] if i < len(infos) and infos[i] else sc["info"],
                "blocks": blocks,
            })
        return {
            "series": self.s.series, "season": self.s.season, "episode": self.s.episode,
            "title": self.s.title_local or final.get("title") or self.s.title,
            "version": self.s.version,
            "summary": final.get("summary", []),
            "scenes": out_scenes,
        }

    def _check_names(self, episode: dict) -> None:
        s = self.s
        text = json.dumps(episode, ensure_ascii=False)
        if self.mapping:
            for orig in names.leftovers(text, self.mapping):
                msg = s.t("warn_leftover", name=orig)
                s.warnings.append(msg)
                s.log(msg)
        # names from the subtitles that are not in the list and stayed unchanged in the screenplay
        known = {w.lower() for k, v in self.mapping.items() for w in (k + " " + v).split()}
        kept = [w for w in names.subtitle_names(self.sub_text)
                if w.lower() not in known and re.search(rf"\b{re.escape(w)}\b", text)]
        if kept:
            msg = s.t("warn_kept", names=", ".join(kept[:15]))
            s.warnings.append(msg)
            s.log(msg)


def transcribe(settings: Settings) -> Path:
    return Transcriber(settings).run()
