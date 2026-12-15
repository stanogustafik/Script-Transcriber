"""Storage of settings and presets.

Two levels:
  * **Local settings** (this computer only, `settings.json` in the app folder):
    API keys, the presets folder, the last opened preset, UI language, currency and rate.
  * **The presets folder** (can be in OneDrive / iCloud Drive / Google Drive / Dropbox,
    so that it syncs between computers):

        <folder>/
          general_prompt.<lang>.md     – general instructions for the model (shared, one per language)
          <preset>/
            preset.json                – name, series, season, version, AI, model…
            series_prompt.md           – instructions for this series (family names, places…)
            names.txt                  – names list: Original = New name  # note
            context.md                 – description of the characters
            template.docx              – own template (optional)
            history.json               – transcribed episodes and their cost

The text files can be read and edited on a phone in the cloud provider's app.
Settings and presets of the earlier Slovak-only versions are migrated automatically.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
import unicodedata
import zipfile
from pathlib import Path

from . import i18n
from . import names as names_mod
from .pipeline import DEFAULT_TEMPLATE, default_general_prompt, default_series_prompt  # noqa: F401

APP_NAME = "ScriptTranscriber"
LEGACY_APP_NAME = "ScenarPrepis"

PRESET_KEYS = ("name", "series", "season", "version", "provider", "model_claude", "model_gemini",
               "effort", "frame_every", "source_lang", "target_lang")
PRESET_DEFAULTS = {
    "series": "", "season": "1", "version": "1.0", "provider": "gemini",
    "model_claude": "claude-opus-5-5", "model_gemini": "gemini-4-carbon", "source_lang": "en",
    "effort": "high", "frame_every": 2.0,
}
LOCAL_DEFAULTS = {
    "anthropic_key": "", "google_key": "", "presets_dir": "", "last_preset": "", "ui_lang": "",
    "currency": "USD", "rate_mode": "auto", "rate_manual": 1.08, "rate_cache": None,
}
FILES = {"series_prompt": "series_prompt.md", "names": "names.txt", "context": "context.md",
         "template": "template.docx", "history": "history.json"}
# file names of the earlier versions → current names
LEGACY_FILES = {"pokyny_serial.md": "series_prompt.md", "mena.txt": "names.txt", "kontext.md": "context.md",
                "sablona.docx": "template.docx", "historia.json": "history.json"}
LEGACY_GENERAL = "vseobecne_pokyny.md"
# fingerprints of the earlier built-in texts – an unchanged copy is replaced by the new default
_OLD_DEFAULT_GENERAL = "9ba6518bef0d30f094f228c7a5d6fbba7d78f1c564dfa9d1c9e22acd34a02055"
_OLD_DEFAULT_SERIES = "700baadef31462b11b6b2c61e44048b72d91f804216991fdc4d7084c3788aba7"


def _fingerprint(text: str) -> str:
    return hashlib.sha256(text.strip().encode()).hexdigest()


def _base_dir() -> Path:
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA", Path.home()))
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support"
    return Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))


def user_dir() -> Path:
    d = _base_dir() / APP_NAME
    if not d.exists():
        legacy = _base_dir() / LEGACY_APP_NAME
        if legacy.is_dir():
            shutil.copytree(legacy, d)  # the old folder stays as a backup
        d.mkdir(parents=True, exist_ok=True)
    return d


def slugify(name: str) -> str:
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")
    return s[:60] or "preset"


def rows_from_text(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        if line.strip().startswith("#"):
            continue
        body, _, note = line.partition("#")
        for orig, new in names_mod.parse(body).items():
            rows.append({"orig": orig, "new": new, "note": note.strip()})
    return rows


def rows_to_text(rows: list[dict]) -> str:
    out = ["# Original = New name   # note (inflection, nicknames…)"]
    for r in rows:
        new = r.get("new", r.get("sk", ""))
        if (r.get("orig") or "").strip() and (new or "").strip():
            line = f"{r['orig'].strip()} = {new.strip()}"
            if (r.get("note") or "").strip():
                line += f"    # {r['note'].strip()}"
            out.append(line)
    return "\n".join(out) + "\n"


def _read(p: Path, default: str = "") -> str:
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return default


def _write(p: Path, text: str) -> None:
    """Write through a temporary file so cloud sync never sees a half-written file."""
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, p)


class Store:
    def __init__(self) -> None:
        d = user_dir()
        self.local_file = d / "settings.json"
        legacy = d / "nastavenia.json"
        if not self.local_file.exists() and legacy.exists():
            legacy.rename(self.local_file)
        if not (d / "presets").exists() and (d / "presety").is_dir():
            (d / "presety").rename(d / "presets")
        self.local = self._load_local()
        self._migrate_folder(self.presets_dir)
        self._migrate_v1()

    # ---------------- local settings ----------------
    def _load_local(self) -> dict:
        data = {}
        if self.local_file.exists():
            try:
                data = json.loads(self.local_file.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                data = {}
        self._v1 = dict(data) if "names" in data or "prompt" in data else None
        out = dict(LOCAL_DEFAULTS)
        if data and "ui_lang" not in data:  # an earlier Slovak-only version: keep Slovak and EUR
            out.update(ui_lang="sk", currency="EUR")
        out.update({k: v for k, v in data.items() if k in LOCAL_DEFAULTS})
        if not out["anthropic_key"] and data.get("api_key"):
            out["anthropic_key"] = data["api_key"]
        if (out["presets_dir"] or "").rstrip("/\\").endswith(os.sep + LEGACY_APP_NAME + os.sep + "presety"):
            out["presets_dir"] = ""  # the old default folder → the new default folder
        return out

    def save_local(self, **changes) -> dict:
        self.local.update({k: v for k, v in changes.items() if k in LOCAL_DEFAULTS})
        _write(self.local_file, json.dumps(self.local, ensure_ascii=False, indent=1))
        return self.local

    @property
    def lang(self) -> str:
        return i18n.norm(self.local.get("ui_lang"))

    # ---------------- presets folder ----------------
    @property
    def presets_dir(self) -> Path:
        d = Path(self.local["presets_dir"]) if self.local.get("presets_dir") else user_dir() / "presets"
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _migrate_folder(self, folder: Path) -> None:
        """Rename the files of the earlier versions to the current names."""
        old = folder / LEGACY_GENERAL
        new = folder / "general_prompt.sk.md"
        if old.exists() and not new.exists():
            if _fingerprint(_read(old)) != _OLD_DEFAULT_GENERAL:
                old.rename(new)
            else:
                old.unlink()
        for p in folder.iterdir():
            if not (p / "preset.json").exists():
                continue
            meta = json.loads(_read(p / "preset.json", "{}") or "{}")
            if "target_lang" not in meta:  # before 4.0: original in English, screenplay in the app language
                meta.setdefault("source_lang", "en")
                meta["target_lang"] = self.lang
                _write(p / "preset.json", json.dumps(meta, ensure_ascii=False, indent=1))
            for a, b in LEGACY_FILES.items():
                if (p / a).exists() and not (p / b).exists():
                    (p / a).rename(p / b)
            sp = p / FILES["series_prompt"]
            if sp.exists() and _fingerprint(_read(sp)) == _OLD_DEFAULT_SERIES:
                _write(sp, _read(default_series_prompt("sk")))

    def set_presets_dir(self, new_dir: str, copy_existing: bool = True) -> dict:
        new = Path(new_dir)
        new.mkdir(parents=True, exist_ok=True)
        old = self.presets_dir
        moved = 0
        if copy_existing and old.resolve() != new.resolve():
            for f in old.glob("general_prompt.*.md"):
                if not (new / f.name).exists():
                    shutil.copy2(f, new / f.name)
            for p in old.iterdir():
                if (p / "preset.json").exists() and not (new / p.name).exists():
                    shutil.copytree(p, new / p.name)
                    moved += 1
        self.save_local(presets_dir=str(new))
        self._migrate_folder(new)
        return {"copied": moved}

    def general_prompt(self, lang: str | None = None) -> str:
        lang = i18n.norm(lang or self.lang)
        return _read(self.presets_dir / f"general_prompt.{lang}.md") or _read(default_general_prompt(lang))

    def save_general_prompt(self, text: str, lang: str | None = None) -> None:
        lang = i18n.norm(lang or self.lang)
        _write(self.presets_dir / f"general_prompt.{lang}.md", text)

    def default_general_prompt(self, lang: str | None = None) -> str:
        return _read(default_general_prompt(lang or self.lang))

    def default_series_prompt(self, lang: str | None = None) -> str:
        return _read(default_series_prompt(lang or self.lang))

    # ---------------- presets ----------------
    def list_presets(self) -> list[dict]:
        out = []
        for p in sorted(self.presets_dir.iterdir()):
            f = p / "preset.json"
            if f.exists():
                try:
                    meta = json.loads(f.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                out.append({"id": p.name, "name": meta.get("name") or p.name})
        out.sort(key=lambda x: x["name"].lower())
        return out

    def _dir(self, pid: str) -> Path:
        d = (self.presets_dir / pid).resolve()
        if d.parent != self.presets_dir.resolve():
            raise i18n.AppError("invalid_preset")
        return d

    def stamp(self, pid: str) -> float:
        """Time of the latest change of a preset (newest file) – to notice changes made on another computer."""
        d = self._dir(pid)
        times = [f.stat().st_mtime for f in d.iterdir() if f.is_file() and not f.name.endswith(".tmp")
                 and f.name != FILES["history"]] if d.exists() else []
        return max(times) if times else 0.0

    def load_preset(self, pid: str) -> dict:
        d = self._dir(pid)
        meta = json.loads(_read(d / "preset.json", "{}") or "{}")
        data = dict(PRESET_DEFAULTS)
        data.update({k: meta[k] for k in PRESET_KEYS if k in meta})
        data["source_lang"] = i18n.norm_source(data.get("source_lang"))
        data["target_lang"] = i18n.norm(data.get("target_lang") or self.lang)
        data["id"] = pid
        data["name"] = meta.get("name") or pid
        data["series_prompt"] = _read(d / FILES["series_prompt"])
        data["names"] = rows_from_text(_read(d / FILES["names"]))
        data["context"] = _read(d / FILES["context"])
        tpl = d / FILES["template"]
        data["template"] = str(tpl) if tpl.exists() else ""
        data["history"] = self.history(pid)
        data["stamp"] = self.stamp(pid)
        return data

    def save_preset(self, pid: str, data: dict) -> float:
        d = self._dir(pid)
        d.mkdir(parents=True, exist_ok=True)
        meta = json.loads(_read(d / "preset.json", "{}") or "{}")
        meta.update({k: data[k] for k in PRESET_KEYS if k in data})
        new_files = {
            "preset.json": json.dumps(meta, ensure_ascii=False, indent=1),
            FILES["series_prompt"]: data.get("series_prompt", ""),
            FILES["names"]: rows_to_text(data.get("names", [])),
            FILES["context"]: data.get("context", ""),
        }
        for fname, text in new_files.items():
            if _read(d / fname, None) != text:  # write only changed files (less syncing)
                _write(d / fname, text)
        return self.stamp(pid)

    def create_preset(self, name: str, copy_from: str | None = None,
                      source_lang: str = "", target_lang: str = "") -> str:
        pid = slugify(name)
        base, n = pid, 2
        while (self.presets_dir / pid).exists():
            pid, n = f"{base}_{n}", n + 1
        d = self.presets_dir / pid
        if copy_from:
            shutil.copytree(self._dir(copy_from), d, ignore=shutil.ignore_patterns(FILES["history"], "*.tmp"))
            meta = json.loads(_read(d / "preset.json", "{}") or "{}")
            meta["name"] = name
            _write(d / "preset.json", json.dumps(meta, ensure_ascii=False, indent=1))
        else:
            d.mkdir(parents=True)
            target = i18n.norm(target_lang or self.lang)
            self.save_preset(pid, {**PRESET_DEFAULTS, "name": name, "series": name,
                                   "source_lang": i18n.norm_source(source_lang or "en"), "target_lang": target,
                                   "series_prompt": self.default_series_prompt(target), "names": [], "context": ""})
        return pid

    def rename_preset(self, pid: str, name: str) -> None:
        d = self._dir(pid)
        meta = json.loads(_read(d / "preset.json", "{}") or "{}")
        meta["name"] = name
        _write(d / "preset.json", json.dumps(meta, ensure_ascii=False, indent=1))

    def delete_preset(self, pid: str) -> None:
        shutil.rmtree(self._dir(pid))
        if self.local.get("last_preset") == pid:
            self.save_local(last_preset="")

    def set_template(self, pid: str, path: str | None) -> str:
        dst = self._dir(pid) / FILES["template"]
        if path:
            shutil.copy2(path, dst)
            return str(dst)
        if dst.exists():
            dst.unlink()
        return ""

    def ensure_preset(self) -> str:
        """Return the open preset; create the first one if there is none."""
        items = self.list_presets()
        ids = [i["id"] for i in items]
        if self.local.get("last_preset") in ids:
            return self.local["last_preset"]
        pid = ids[0] if ids else self.create_preset(i18n.t(self.lang, "default_preset"))
        self.save_local(last_preset=pid)
        return pid

    # ---------------- history ----------------
    def history(self, pid: str) -> list[dict]:
        try:
            return json.loads(_read(self._dir(pid) / FILES["history"], "[]") or "[]")
        except ValueError:
            return []

    def add_history(self, pid: str, entry: dict) -> None:
        h = self.history(pid)
        h.append(entry)
        _write(self._dir(pid) / FILES["history"], json.dumps(h, ensure_ascii=False, indent=1))

    # ---------------- export / import ----------------
    def export_preset(self, pid: str, target: str) -> str:
        d = self._dir(pid)
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for f in d.iterdir():
                if f.is_file() and not f.name.endswith(".tmp"):
                    z.write(f, f.name)
        return target

    def import_preset(self, source: str) -> str:
        with zipfile.ZipFile(source) as z:
            members = [m for m in z.namelist() if "/" not in m and "\\" not in m and m and not m.startswith(".")]
            if "preset.json" not in members:
                raise i18n.AppError("not_preset")
            meta = json.loads(z.read("preset.json").decode("utf-8"))
            name = meta.get("name") or Path(source).stem
            if any(p["name"] == name for p in self.list_presets()):
                name += " (import)"
            pid = self.create_preset(name)
            d = self._dir(pid)
            for m in members:
                (d / LEGACY_FILES.get(m, m)).write_bytes(z.read(m))
        self.rename_preset(pid, name)
        return pid

    # ---------------- migration from version 1 ----------------
    def _migrate_v1(self) -> None:
        old = self._v1
        if not old or self.list_presets():
            return
        name = (old.get("series") or "").strip() or i18n.t("sk", "default_preset")
        self.local["ui_lang"] = self.local.get("ui_lang") or "sk"
        pid = self.create_preset(name)
        data = self.load_preset(pid)
        names = [{"orig": r.get("orig", ""), "new": r.get("new", r.get("sk", "")), "note": r.get("note", "")}
                 for r in old.get("names") or []]
        data.update({
            "series": old.get("series", ""), "season": old.get("season", "1"), "version": old.get("version", "1.0"),
            "names": names, "context": old.get("context", ""),
            "provider": old.get("provider", "claude"),
            "model_claude": old.get("model_claude") or old.get("model") or "claude-opus-5-5",
            "model_gemini": old.get("model_gemini") or "gemini-3.8-flash",
            "effort": old.get("effort", "high"), "frame_every": old.get("frame_every", 2.0),
        })
        self.save_preset(pid, data)
        if old.get("template") and Path(old["template"]).exists():
            self.set_template(pid, old["template"])
        prompt = old.get("prompt") or ""
        if prompt.strip() and _fingerprint(prompt) != _OLD_DEFAULT_GENERAL:
            self.save_general_prompt(prompt, "sk")
        self.local["last_preset"] = pid
        self.local["google_key"] = old.get("google_key", self.local["google_key"])
        _write(self.local_file, json.dumps(self.local, ensure_ascii=False, indent=1))
        self._v1 = None
