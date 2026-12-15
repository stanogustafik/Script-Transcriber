"""AI providers: Claude (Anthropic) and Gemini (Google).

Each provider can:
  * prepare()     – prepare the video (Claude: frames via ffmpeg, Gemini: upload the video),
  * call_chunk()  – transcribe one chunk of the episode (returns JSON matching the schema),
  * call_text()   – a text-only request (the summary at the end),
  * cleanup()     – tidy up (Gemini: delete the uploaded video).
"""
from __future__ import annotations

import base64
import json
import subprocess
import time
from pathlib import Path
from typing import Callable

from . import costs, subtitles, video
from .i18n import AppError


def final_instruction(language: str, same_language: bool = False) -> str:
    lines = ("as spoken, word for word, not translated" if same_language
             else f"translated into {language}")
    return (f"Write this part as a screenplay in {language}, following the instructions. Include every line "
            f"from the subtitles ({lines}, with names changed according to the names list) "
            "and everything important the characters do. Also update the roster and the story so far.")


# Models offered in the app (prices are in costs.PRICES, descriptions in ui/i18n.js).
MODELS = {
    "gemini": [
        {"id": "gemini-4-carbon", "label": "Gemini 4 Carbon"},
        {"id": "gemini-3.8-flash", "label": "Gemini 3.8 Flash"},
        {"id": "gemini-4-neon", "label": "Gemini 4 Neon"},
    ],
    "claude": [
        {"id": "claude-opus-5-5", "label": "Claude Opus 5.5"},
        {"id": "claude-sonnet-5-5", "label": "Claude Sonnet 5.5"},
        {"id": "claude-haiku-5-5", "label": "Claude Haiku 5.5"},
        {"id": "claude-fable-5-2", "label": "Claude Fable 5.2"},
    ],
}


class Backend:
    name = ""
    default_chunk = 150.0

    def __init__(self, s, log: Callable[[str], None]):
        self.s = s
        self.log = log
        self.full_transcript = ""

    def prepare(self, work: Path, total: float) -> None: ...
    def call_chunk(self, system: str, intro: str, a: float, b: float, cues, timed: bool, schema: dict) -> dict: ...
    def call_text(self, system: str, prompt: str, schema: dict) -> dict: ...
    def cleanup(self) -> None: ...

    def _subs_text(self, cues, a, b) -> str:
        lines = [f"[{subtitles.fmt(c.start)}] {c.text}" for c in cues if a <= c.start < b]
        return "Original subtitles of this part:\n" + ("\n".join(lines) if lines else "(none)")

    def _log_usage(self, cost: float, inp: int, cache: int, out: int, thinking: int) -> None:
        self.log(self.s.t("log_tokens", inp=inp, cache=cache, out=out, th=thinking, cost=f"{cost:.3f}"))


# --------------------------------------------------------------------------------------
class ClaudeBackend(Backend):
    """Claude does not take video directly – it gets frames (every `frame_every` s) interleaved with subtitles."""
    name = "claude"
    default_chunk = 150.0

    def __init__(self, s, log):
        super().__init__(s, log)
        import anthropic

        key = s.api_key or None
        self.client = anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic()
        self.frames: list = []

    def prepare(self, work: Path, total: float) -> None:
        s = self.s
        s.log(s.t("log_frames"))
        self.frames = video.extract_frames(s.video, work / "frames", s.frame_every, s.frame_width,
                                           progress=lambda f: s.progress(0.15 * f, s.t("st_frames")),
                                           should_cancel=s.should_cancel)
        s.log(s.t("log_frames_n", n=len(self.frames)))
        # the API accepts at most 100 images per request
        s.chunk_seconds = min(s.chunk_seconds, 95 * s.frame_every)

    def _system(self, system: str) -> list:
        blocks = [{"type": "text", "text": system}]
        if self.full_transcript:
            blocks.append({"type": "text", "text": "## Full original subtitles (without timing)\n" + self.full_transcript})
        blocks[-1]["cache_control"] = {"type": "ephemeral"}
        return blocks

    def _call(self, system_blocks: list, content: list, schema: dict, max_tokens: int = 32000) -> dict:
        with self.client.beta.messages.stream(
            model=self.s.model,
            max_tokens=max_tokens,
            system=system_blocks,
            messages=[{"role": "user", "content": content}],
            thinking={"type": "adaptive"},
            output_config={"effort": self.s.effort, "format": {"type": "json_schema", "schema": schema}},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        ) as stream:
            msg = stream.get_final_message()
        u = msg.usage
        # after a fallback, the answer is billed for the model that produced it (msg.model)
        cost = self.s.usage.add(msg.model or self.s.model, input=u.input_tokens or 0,
                                cache_read=u.cache_read_input_tokens or 0,
                                cache_write=u.cache_creation_input_tokens or 0, output=u.output_tokens or 0)
        self._log_usage(cost, u.input_tokens or 0, u.cache_read_input_tokens or 0, u.output_tokens or 0, 0)
        if msg.stop_reason == "refusal":
            raise AppError("refusal", detail=(msg.stop_details.explanation if msg.stop_details else "") or "")
        if msg.stop_reason == "max_tokens":
            raise AppError("too_long")
        text = next(b.text for b in msg.content if b.type == "text")
        return json.loads(text)

    def call_chunk(self, system, intro, a, b, cues, timed, schema):
        fmt = subtitles.fmt
        content: list = [{"type": "text", "text": intro}]
        events = [(f.time, 0, f) for f in self.frames if a <= f.time < b]
        if timed:
            events += [(c.start, 1, c) for c in cues if a <= c.start < b]
        events.sort(key=lambda e: (e[0], e[1]))
        pending: list[str] = []
        for t, kind, obj in events:
            if kind == 1:
                pending.append(f"[{fmt(t)}] SUBTITLE: {obj.text}")
            else:
                pending.append(f"[{fmt(t)}] frame:")
                content.append({"type": "text", "text": "\n".join(pending)})
                pending = []
                data = base64.standard_b64encode(obj.path.read_bytes()).decode()
                content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": data}})
        if pending:
            content.append({"type": "text", "text": "\n".join(pending)})
        content.append({"type": "text", "text": final_instruction(self.s.language_name, self.s.same_language)})
        return self._call(self._system(system), content, schema)

    def call_text(self, system, prompt, schema):
        return self._call([{"type": "text", "text": system}], [{"type": "text", "text": prompt}], schema, 16000)


# --------------------------------------------------------------------------------------
class GeminiBackend(Backend):
    """Gemini gets the whole video (with sound) – uploaded once, chunks are selected by time."""
    name = "gemini"
    default_chunk = 300.0
    SUPPORTED = {".mp4": "video/mp4", ".mov": "video/quicktime", ".avi": "video/x-msvideo",
                 ".webm": "video/webm", ".mpeg": "video/mpeg", ".mpg": "video/mpg", ".wmv": "video/wmv",
                 ".flv": "video/x-flv", ".3gp": "video/3gpp"}
    EFFORT = {"low": "LOW", "medium": "MEDIUM", "high": "HIGH", "xhigh": "HIGH", "max": "HIGH"}

    def __init__(self, s, log):
        super().__init__(s, log)
        from google import genai

        self.genai = genai
        key = s.api_key or None
        self.client = genai.Client(api_key=key) if key else genai.Client()
        self.file = None
        self.use_thinking = True

    def prepare(self, work: Path, total: float) -> None:
        from google.genai import types

        s = self.s
        path = Path(s.video)
        if path.suffix.lower() not in self.SUPPORTED:
            s.log(s.t("log_remux"))
            mp4 = work / "video.mp4"
            proc = subprocess.run([video.ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(path),
                                   "-map", "0:v:0", "-map", "0:a:0?", "-c", "copy", str(mp4)],
                                  capture_output=True, creationflags=video._NO_WINDOW)
            if proc.returncode != 0:
                raise AppError("remux_failed")
            path = mp4
        s.log(s.t("log_upload"))
        s.progress(0.03, s.t("st_upload"))
        f = self.client.files.upload(file=str(path),
                                     config=types.UploadFileConfig(mime_type=self.SUPPORTED[path.suffix.lower()]))
        s.progress(0.10, s.t("st_processing"))
        while str(getattr(f.state, "name", f.state)).endswith("PROCESSING"):
            if s.should_cancel():
                raise InterruptedError()
            time.sleep(5)
            f = self.client.files.get(name=f.name)
        if not str(getattr(f.state, "name", f.state)).endswith("ACTIVE"):
            raise AppError("gemini_failed", state=str(f.state))
        self.file = f
        s.log(s.t("log_video_ready"))
        s.progress(0.15, s.t("st_ready"))

    def _call(self, system: str, parts: list, schema: dict, max_tokens: int = 65536) -> dict:
        from google.genai import types

        def config():
            kw = dict(system_instruction=system, response_mime_type="application/json",
                      response_json_schema=schema, max_output_tokens=max_tokens)
            if self.use_thinking:
                kw["thinking_config"] = types.ThinkingConfig(thinking_level=self.EFFORT.get(self.s.effort, "HIGH"))
            return types.GenerateContentConfig(**kw)

        for attempt in range(4):
            try:
                resp = self.client.models.generate_content(model=self.s.model, contents=parts, config=config())
                break
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                if self.use_thinking and "thinking" in msg.lower():
                    self.use_thinking = False  # the model does not support the thinking setting
                    continue
                if attempt < 3 and any(x in msg for x in ("429", "500", "503", "UNAVAILABLE", "RESOURCE_EXHAUSTED")):
                    time.sleep(15 * (attempt + 1))
                    continue
                raise
        u = resp.usage_metadata
        if u:
            cached = u.cached_content_token_count or 0
            prompt = u.prompt_token_count or 0
            cost = self.s.usage.add(self.s.model, input=prompt - cached, cache_read=cached,
                                    output=u.candidates_token_count or 0, thinking=u.thoughts_token_count or 0)
            self._log_usage(cost, prompt - cached, cached, u.candidates_token_count or 0, u.thoughts_token_count or 0)
        cand = resp.candidates[0] if resp.candidates else None
        reason = str(getattr(cand.finish_reason, "name", cand.finish_reason)) if cand else "NO_CANDIDATE"
        if reason.endswith("MAX_TOKENS"):
            raise AppError("too_long")
        if not resp.text:
            raise AppError("gemini_empty", reason=reason)
        return json.loads(resp.text)

    def call_chunk(self, system, intro, a, b, cues, timed, schema):
        from google.genai import types

        if self.full_transcript:
            system = system + "\n\n## Full original subtitles (without timing)\n" + self.full_transcript
        vid = types.Part(
            file_data=types.FileData(file_uri=self.file.uri, mime_type=self.file.mime_type),
            video_metadata=types.VideoMetadata(start_offset=f"{int(a)}s", end_offset=f"{int(b + 0.999)}s"),
        )
        text = intro + "\n\nThe video has picture and sound – identify who is speaking by voice and picture.\n"
        if timed:
            text += "\n" + self._subs_text(cues, a, b) + "\n"
        return self._call(system, [vid, types.Part(text=text + "\n" + final_instruction(self.s.language_name, self.s.same_language))], schema)

    def call_text(self, system, prompt, schema):
        from google.genai import types

        return self._call(system, [types.Part(text=prompt)], schema, 32768)

    def cleanup(self) -> None:
        if self.file is not None:
            try:
                self.client.files.delete(name=self.file.name)
            except Exception:  # noqa: BLE001
                pass


def make(s) -> Backend:
    return GeminiBackend(s, s.log) if s.provider == "gemini" else ClaudeBackend(s, s.log)


def estimate_usd(provider: str, model_id: str, minutes: float = 45, frame_every: float = 2.0,
                 day=None) -> dict | None:
    """Cost estimate for an episode in USD: {'low', 'high'}, plus {'later_low', 'later_high', 'later_from'}
    when the price list changes later."""
    import datetime as dt

    secs = minutes * 60
    if provider == "claude":
        # a 640x360 frame ≈ 310 tokens; + subtitles, context and instructions in every chunk
        inp = secs / frame_every * 310 + secs / 150 * 3000 + 40_000
    else:
        # video with sound ≈ 300 tokens per second; + subtitles, context and instructions in every chunk
        inp = secs * 300 + secs / 300 * 6000 + 40_000
    out_lo, out_hi = secs / 2700 * 150_000, secs / 2700 * 300_000  # screenplay text + thinking

    def cost(p):
        return inp * p["in"] / 1e6 + out_lo * p["out"] / 1e6, inp * p["in"] / 1e6 + out_hi * p["out"] / 1e6

    day = day or dt.date.today()
    p = costs.price_for(model_id, day)
    if not p:
        return None
    lo, hi = cost(p)
    res = {"low": lo, "high": hi}
    for since in sorted(costs.PRICES.get(model_id, {}).get("from", {})):
        d = dt.date.fromisoformat(since)
        if d > day:
            res["later_low"], res["later_high"] = cost(costs.price_for(model_id, d))
            res["later_from"] = since
            break
    return res
