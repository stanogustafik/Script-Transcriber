"""Bridge between the user interface (ui/) and the transcription.

The same class is used by the desktop window (pywebview, `desktop.py`) and by
the browser development server (`devserver.py`). All methods return plain
data (dict/list/str) that can be sent as JSON.
"""
from __future__ import annotations

import datetime as dt
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

from . import backends, costs, i18n, store as store_mod
from . import subtitles, video
from .i18n import AppError
from .pipeline import DEFAULT_TEMPLATE, Settings, transcribe

VERSION = "4.0"

VIDEO_TYPES = ("Video (*.mp4;*.mkv;*.mov;*.avi;*.m4v;*.webm)", "All files (*.*)")
SUB_TYPES = ("Subtitles (*.srt;*.txt;*.vtt)", "All files (*.*)")
DOCX_TYPES = ("Word (*.docx)",)
TXT_TYPES = ("Text (*.txt)", "All files (*.*)")
ZIP_TYPES = ("Preset (*.zip)",)


class Api:
    def __init__(self) -> None:
        self.window = None  # set by desktop.py
        self.store = store_mod.Store()
        self._lock = threading.Lock()
        self._job: dict = self._empty_job()
        self._cancel = False
        self._rate_busy = False
        threading.Thread(target=self._refresh_rate, daemon=True).start()

    @property
    def lang(self) -> str:
        return self.store.lang

    def _t(self, key: str, **kw) -> str:
        return i18n.t(self.lang, key, **kw)

    def _err(self, e: Exception) -> str:
        return e.message(self.lang) if isinstance(e, AppError) else str(e)

    @staticmethod
    def _empty_job() -> dict:
        return {"running": False, "state": "", "progress": 0.0, "stage": "", "log": [], "done": False,
                "error": "", "output": "", "warnings": [], "started": 0.0, "cost": None}

    # ---------------- app state ----------------
    def get_state(self) -> dict:
        st = self.store
        pid = st.ensure_preset()
        loc = st.local
        return {
            "version": VERSION,
            "ui_lang": loc.get("ui_lang", ""),   # "" = not chosen yet (the UI picks the system language)
            "langs": list(i18n.LANGS),
            "source_langs": list(i18n.SOURCE_LANGS),
            "keys": {"claude": loc.get("anthropic_key", ""), "gemini": loc.get("google_key", "")},
            "env_keys": {"claude": bool(os.environ.get("ANTHROPIC_API_KEY")),
                         "gemini": bool(os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY"))},
            "presets": st.list_presets(),
            "preset": st.load_preset(pid),
            "presets_dir": str(st.presets_dir),
            "presets_dir_default": not loc.get("presets_dir"),
            "general_prompt": st.general_prompt(),
            "currency": self._currency(),
            "models": self.models(),
            "desktop": self.window is not None,
            "platform": sys.platform,
        }

    def set_ui_lang(self, lang: str) -> dict:
        """Language of the app, the instructions for the model and the screenplay."""
        st = self.store
        old = st.lang
        st.save_local(ui_lang=i18n.norm(lang))
        # the untouched starter preset follows the language
        defaults = {i18n.t(l, "default_preset") for l in i18n.LANGS}
        presets = st.list_presets()
        if len(presets) == 1 and presets[0]["name"] in defaults and old != self.lang:
            pid = presets[0]["id"]
            data = st.load_preset(pid)
            if not data["history"] and not data["names"] and not data["context"].strip():
                st.rename_preset(pid, i18n.t(self.lang, "default_preset"))
                if data["series"] == data["name"]:
                    data["series"] = i18n.t(self.lang, "default_preset")
                data["name"] = i18n.t(self.lang, "default_preset")
                if data["target_lang"] == old:
                    data["target_lang"] = self.lang
                if data["series_prompt"].strip() == st.default_series_prompt(old).strip():
                    data["series_prompt"] = st.default_series_prompt(self.lang)
                st.save_preset(pid, data)
        return {"ui_lang": self.lang, "general_prompt": st.general_prompt(),
                "presets": st.list_presets(), "preset": st.load_preset(st.ensure_preset())}

    def save_local(self, changes: dict) -> dict:
        allowed = {"anthropic_key", "google_key", "currency", "rate_mode", "rate_manual"}
        ch = {k: v for k, v in changes.items() if k in allowed}
        if "currency" in ch and ch["currency"] not in ("EUR", "USD"):
            ch.pop("currency")
        if "rate_mode" in ch and ch["rate_mode"] not in ("auto", "manual"):
            ch.pop("rate_mode")
        if "rate_manual" in ch:
            try:
                ch["rate_manual"] = max(0.1, float(str(ch["rate_manual"]).replace(",", ".")))
            except ValueError:
                ch.pop("rate_manual")
        self.store.save_local(**ch)
        if ch.get("rate_mode") == "auto" or ch.get("currency") == "EUR":
            threading.Thread(target=self._refresh_rate, daemon=True).start()
        return self._currency()

    # ---------------- presets ----------------
    def select_preset(self, pid: str) -> dict:
        self.store.save_local(last_preset=pid)
        return self.store.load_preset(pid)

    def load_preset(self, pid: str) -> dict:
        return self.store.load_preset(pid)

    def save_preset(self, data: dict, base_stamp: float = 0.0, force: bool = False) -> dict:
        """Save a preset. If another computer changed it in the meantime (via the cloud), report a conflict."""
        pid = data.get("id") or ""
        if not pid:
            return {"ok": False, "error": self._t("no_preset")}
        cur = self.store.stamp(pid)
        if not force and base_stamp and cur and abs(cur - base_stamp) > 0.001:
            return {"ok": False, "conflict": True, "stamp": cur}
        return {"ok": True, "stamp": self.store.save_preset(pid, data)}

    def check_preset(self, pid: str, stamp: float) -> dict:
        """Has the preset changed on disk (e.g. synced from another computer)?"""
        try:
            cur = self.store.stamp(pid)
        except AppError:
            cur = 0.0
        return {"changed": bool(cur) and abs(cur - stamp) > 0.001, "missing": not cur, "stamp": cur,
                "presets": self.store.list_presets()}

    def new_preset(self, name: str, copy_from: str = "", source_lang: str = "", target_lang: str = "") -> dict:
        name = (name or "").strip()
        if not name:
            return {"ok": False, "error": self._t("name_required")}
        pid = self.store.create_preset(name, copy_from or None, source_lang, target_lang)
        return {"ok": True, "preset": self.select_preset(pid), "presets": self.store.list_presets()}

    def rename_preset(self, pid: str, name: str) -> dict:
        name = (name or "").strip()
        if not name:
            return {"ok": False, "error": self._t("name_required")}
        self.store.rename_preset(pid, name)
        return {"ok": True, "presets": self.store.list_presets(), "stamp": self.store.stamp(pid)}

    def delete_preset(self, pid: str) -> dict:
        self.store.delete_preset(pid)
        new = self.store.ensure_preset()
        return {"ok": True, "preset": self.store.load_preset(new), "presets": self.store.list_presets()}

    def export_preset(self, pid: str, target: str = "") -> dict:
        if not target:
            import webview

            name = store_mod.slugify(self.store.load_preset(pid)["name"]) + "_preset.zip"
            target = self._dialog(webview.FileDialog.SAVE, ZIP_TYPES, save_filename=name)
            if not target:
                return {"ok": False}
        if not target.lower().endswith(".zip"):
            target += ".zip"
        self.store.export_preset(pid, target)
        return {"ok": True, "path": target}

    def import_preset(self, source: str = "") -> dict:
        if not source:
            import webview

            source = self._dialog(webview.FileDialog.OPEN, ZIP_TYPES)
            if not source:
                return {"ok": False}
        try:
            pid = self.store.import_preset(source)
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": self._t("import_failed", error=self._err(e))}
        return {"ok": True, "preset": self.select_preset(pid), "presets": self.store.list_presets()}

    def set_template(self, pid: str, path: str = "") -> dict:
        """Copy a template into the preset (empty path = built-in template)."""
        tpl = self.store.set_template(pid, path or None)
        return {"template": tpl, "info": self.file_info(tpl, "template") if tpl else None,
                "stamp": self.store.stamp(pid)}

    # ---------------- general instructions and folder ----------------
    def general_prompt(self, lang: str = "") -> str:
        return self.store.general_prompt(lang or None)

    def save_general_prompt(self, text: str, lang: str = "") -> bool:
        self.store.save_general_prompt(text, lang or None)
        return True

    def default_general_prompt(self, lang: str = "") -> str:
        return self.store.default_general_prompt(lang or None)

    def default_series_prompt(self, lang: str = "") -> str:
        return self.store.default_series_prompt(lang or None)

    def pick_presets_dir(self) -> str | None:
        if self.window is None:
            return None
        import webview

        res = self.window.create_file_dialog(webview.FileDialog.FOLDER)
        if not res:
            return None
        return res if isinstance(res, str) else res[0]

    def set_presets_dir(self, path: str, copy_existing: bool = True) -> dict:
        path = (path or "").strip()
        try:
            if path:
                res = self.store.set_presets_dir(path, copy_existing)
            else:  # back to the default folder on this computer
                res = self.store.set_presets_dir(str(store_mod.user_dir() / "presets"), copy_existing)
                self.store.save_local(presets_dir="")
        except OSError as e:
            return {"ok": False, "error": self._t("dir_not_writable", error=e)}
        st = self.get_state()
        st.update(ok=True, copied=res.get("copied", 0))
        return st

    # ---------------- currency and rate ----------------
    def _currency(self) -> dict:
        """rate = USD per 1 EUR; rate_source: ECB | manual | fallback (ECB not downloaded yet)."""
        loc = self.store.local
        cache = loc.get("rate_cache") or {}
        manual = float(loc.get("rate_manual") or 1.08)
        if loc.get("rate_mode") == "auto" and cache.get("rate"):
            rate, src, day = cache["rate"], "ECB", cache.get("date", "")
        else:
            rate, src, day = manual, "manual" if loc.get("rate_mode") == "manual" else "fallback", ""
        return {"currency": loc.get("currency", "USD"), "rate": rate, "rate_source": src, "rate_date": day,
                "rate_mode": loc.get("rate_mode", "auto"), "rate_manual": manual, "busy": self._rate_busy}

    def _refresh_rate(self, force: bool = False) -> None:
        loc = self.store.local
        if loc.get("rate_mode") != "auto" or loc.get("currency") != "EUR":
            return
        cache = loc.get("rate_cache") or {}
        today = dt.date.today().isoformat()
        if not force and cache.get("fetched") == today:
            return
        self._rate_busy = True
        try:
            r = costs.fetch_ecb_rate()
            r["fetched"] = today
            self.store.save_local(rate_cache=r)
        except Exception:  # noqa: BLE001 – offline: keep the last known or the manual rate
            pass
        finally:
            self._rate_busy = False

    def refresh_rate(self) -> dict:
        self._refresh_rate(force=True)
        return self._currency()

    def currency(self) -> dict:
        return self._currency()

    # ---------------- models and estimate ----------------
    def models(self) -> dict:
        """Models with an estimated cost (USD) for a 45-minute episode."""
        out = {}
        for prov, items in backends.MODELS.items():
            out[prov] = [{**m, "estimate45": backends.estimate_usd(prov, m["id"], 45)} for m in items]
        return out

    def estimate(self, provider: str, model: str, minutes: float, frame_every: float = 2.0):
        return backends.estimate_usd(provider, model, minutes, frame_every)

    # ---------------- files ----------------
    def _dialog(self, kind, file_types=(), save_filename=""):
        if self.window is None:
            return None
        res = self.window.create_file_dialog(kind, file_types=file_types, save_filename=save_filename)
        if not res:
            return None
        return res if isinstance(res, str) else res[0]

    def pick_file(self, what: str):
        import webview

        types = {"video": VIDEO_TYPES, "subs": SUB_TYPES, "template": DOCX_TYPES, "names": TXT_TYPES}[what]
        path = self._dialog(webview.FileDialog.OPEN, types)
        return self.file_info(path, what) if path else None

    def pick_save(self, suggested: str):
        import webview

        return self._dialog(webview.FileDialog.SAVE, DOCX_TYPES, save_filename=suggested)

    def file_info(self, path: str, what: str) -> dict:
        """Info about a chosen file. Numbers only – the UI words them in its language."""
        p = Path(path)
        if not p.is_file():
            return {"path": path, "name": p.name, "error": "missing"}
        info = {"path": str(p), "name": p.name, "size": p.stat().st_size, "error": ""}
        try:
            if what == "video":
                info["duration"] = video.duration(p)
            elif what == "subs":
                cues, text = subtitles.parse(p)
                info["cues"] = len(cues)
                info["lines"] = len(text.splitlines())
            elif what == "names":
                info["rows"] = store_mod.rows_from_text(p.read_text(encoding="utf-8", errors="replace"))
        except Exception as e:  # noqa: BLE001
            info["error"] = self._err(e)
        return info

    def default_template(self) -> str:
        return str(DEFAULT_TEMPLATE)

    # ---------------- transcription ----------------
    def start(self, p: dict) -> dict:
        with self._lock:
            if self._job["running"]:
                return {"ok": False, "error": self._t("busy")}
            for key, msg in (("video", "missing_video"), ("subs", "missing_subs"), ("out", "missing_out")):
                if not p.get(key):
                    return {"ok": False, "error": self._t(msg)}
            self._job = self._empty_job()
            self._job.update(running=True, state="running", started=time.time(), stage=self._t("st_preparing"))
            self._cancel = False
        threading.Thread(target=self._worker, args=(p,), daemon=True).start()
        return {"ok": True}

    def _log(self, msg: str) -> None:
        with self._lock:
            self._job["log"].append(msg)

    def _progress(self, f: float, stage: str) -> None:
        with self._lock:
            self._job["progress"] = f
            self._job["stage"] = stage

    def _cost_summary(self, usage: costs.Usage, estimate: dict | None) -> dict:
        cur = self._currency()
        eur = cur["currency"] == "EUR"

        def conv(x: float) -> float:
            return x / cur["rate"] if eur else x

        d = usage.as_dict()
        d.update(currency=cur["currency"], rate=cur["rate"], rate_source=cur["rate_source"],
                 rate_date=cur["rate_date"], amount=round(conv(usage.usd), 4))
        if estimate:
            d["estimate"] = {"low": conv(estimate["low"]), "high": conv(estimate["high"])}
        return d

    def _worker(self, p: dict) -> None:
        st = self.store
        lang = self.lang
        provider = p.get("provider") if p.get("provider") in backends.MODELS else "gemini"
        target = i18n.norm(p.get("target_lang") or lang)
        source = i18n.norm_source(p.get("source_lang"))
        model = p.get("model_" + provider) or backends.MODELS[provider][0]["id"]
        pid = p.get("id") or ""
        tpl = p.get("template") or ""
        key = (st.local.get("anthropic_key" if provider == "claude" else "google_key") or "").strip()
        s = Settings(
            video=Path(p["video"]), subtitles=Path(p["subs"]), out=Path(p["out"]), lang=lang,
            target_lang=target, source_lang=source,
            template=Path(tpl) if tpl and Path(tpl).exists() else DEFAULT_TEMPLATE,
            general_prompt=st.general_prompt(target), series_prompt=p.get("series_prompt", ""),
            names_text=store_mod.rows_to_text(p.get("names", [])), context=p.get("context", ""),
            preset=p.get("name") or "",
            series=p.get("series", ""), season=str(p.get("season", "")), episode=str(p.get("episode", "")),
            title=p.get("title", ""), title_local=p.get("title_local", ""), version=str(p.get("version", "1.0")),
            provider=provider, model=model, effort=p.get("effort") or "high",
            frame_every=float(p.get("frame_every") or 2.0), chunk_seconds=0.0,
            api_key=key, log=self._log, progress=self._progress, should_cancel=lambda: self._cancel,
        )
        estimate, minutes = None, 0.0
        try:
            minutes = video.duration(s.video) / 60
            estimate = backends.estimate_usd(provider, model, minutes, s.frame_every)
        except Exception:  # noqa: BLE001
            pass
        status, out = "error", ""
        try:
            out = str(transcribe(s))
            status = "done"
            with self._lock:
                self._job.update(done=True, state="done", output=out, warnings=s.warnings, progress=1.0,
                                 stage=s.t("st_done"))
        except InterruptedError:
            status = "cancelled"
            with self._lock:
                self._job.update(state="cancelled", error=s.t("cancelled"))
        except Exception as e:  # noqa: BLE001 – shown in the window
            msg = self._err(e)
            low = msg.lower()
            if not isinstance(e, AppError) and (
                    "authentication" in low or "api_key" in low or "api key" in low or "401" in msg
                    or "permission_denied" in low or "unauthenticated" in low):
                msg = s.t("bad_key")
            with self._lock:
                self._job.update(state="error", error=msg)
        finally:
            cost = self._cost_summary(s.usage, estimate)
            if s.usage.requests:
                amount = costs.fmt_money(cost["amount"], cost["currency"], lang)
                if cost["currency"] != "USD":
                    amount += f" ({costs.fmt_money(cost['usd'], 'USD', lang)})"
                self._log(s.t("log_cost", amount=amount, n=s.usage.requests))
            if pid and s.usage.requests:
                try:
                    st.add_history(pid, {
                        "date": dt.datetime.now().isoformat(timespec="minutes"),
                        "season": s.season, "episode": s.episode,
                        "title": s.title_local or s.title, "file": Path(out).name if out else "",
                        "provider": provider, "model": model, "minutes": round(minutes, 1),
                        "source_lang": source, "target_lang": target,
                        "status": status, "usd": round(s.usage.usd, 4),
                        "currency": cost["currency"], "rate": cost["rate"], "amount": cost["amount"],
                        "tokens_in": s.usage.input + s.usage.cache_read + s.usage.cache_write,
                        "tokens_out": s.usage.output + s.usage.thinking,
                    })
                except Exception as e:  # noqa: BLE001
                    self._log(s.t("log_history_fail", error=e))
            with self._lock:
                self._job["cost"] = cost
                self._job["running"] = False

    def status(self, since: int = 0) -> dict:
        with self._lock:
            j = dict(self._job)
            j["log"] = j["log"][since:]
            j["log_total"] = len(self._job["log"])
            j["elapsed"] = time.time() - j["started"] if j["started"] else 0
            return j

    def cancel(self) -> bool:
        self._cancel = True
        return True

    def history(self, pid: str) -> list:
        return self.store.history(pid)

    # ---------------- opening the result ----------------
    def open_path(self, path: str, reveal: bool = False) -> bool:
        p = Path(path)
        target = p.parent if reveal else p
        if sys.platform == "win32":
            if reveal:
                subprocess.Popen(["explorer", "/select,", str(p)])
            else:
                os.startfile(str(target))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", str(p)] if reveal else ["open", str(p)])
        else:
            subprocess.Popen(["xdg-open", str(target)])
        return True
