# Script Transcriber

**English** · [Deutsch](docs/README.de.md) · [Slovenčina](docs/README.sk.md) · [Čeština](docs/README.cs.md) · [Magyar](docs/README.hu.md) · [Italiano](docs/README.it.md)

A desktop app for **Windows** and **macOS** that turns a foreign-language TV
episode (video + original subtitles) into a **screenplay in .docx** in your
language, following a sample template: title page, list of scenes, short
summary, and scenes with action and dialogue (styles Scene, Characters, Info,
Action, CHARACTER, Dialogue, END). Character names can be changed from a
list (e.g. John → Jan).

The app and the screenplay can be in **English, German, Slovak, Czech,
Hungarian or Italian**. Each preset has an **original language** and a
**screenplay language**: if they differ (e.g. English → Slovak), the app
transcribes and translates; if they are the same (e.g. English → English), it
only transcribes – the dialogue stays word for word.

## For users

### Windows
1. Download [`downloads/ScriptTranscriber.exe`](downloads/) and double-click it.
2. If Windows shows “Windows protected your PC”, click **More info → Run
   anyway**. The app is not digitally signed, hence the warning.

### Mac (Apple Silicon – M1 and newer)
1. Download [`downloads/ScriptTranscriber-mac.zip`](downloads/), unzip it and
   move **Script Transcriber** to Applications.
2. On first launch, **right-click the app → Open → Open**. If it still
   doesn’t open: System Settings → Privacy & Security → **Open Anyway**.

### First run
- Choose the **app language** (top right). The **original language** and
  the **screenplay language** are set for each preset – when creating it, or
  later in Episode details. The app shows whether it will transcribe only or
  also translate.
- In **Settings → Shared**, enter an **API key**. It is stored on this
  computer only.
  - **Claude** (Anthropic): console.anthropic.com → API Keys.
  - **Gemini** (Google): aistudio.google.com → Get API key (the project needs
    billing enabled).
- At the top of the window is the **preset**: the settings of one series. The
  **⋯** button creates a new preset, duplicates it (e.g. for the next season),
  renames, deletes, exports it to a file or imports one.
- Fill in the preset tabs:
  - **Series instructions**: general rules for this series only, e.g. how to
    adapt family names, when to translate place names, formal and informal address.
  - **Character names**: specific name changes (John → Jan). They take
    precedence over the series instructions.
  - **Characters**: what the characters look like (“Tom – tall boy in a grey
    cap”). This improves the most who gets which line.
- In **Settings → AI for the preset**, choose the AI, the model and the
  thoroughness. Each series can use a different model.
- The **general instructions** (“you are a screenwriter…”, splitting into
  scenes, writing action and dialogue) are shared by all series, one version
  per language: Settings → Shared → Edit.
- Everything is saved automatically.

### Presets on a PC and a Mac
In Settings → Shared → **Presets folder**, choose a folder in OneDrive,
iCloud Drive, Google Drive or Dropbox – the same one on both computers. The
app offers to copy the existing presets.

- Each preset is a folder of plain files (`series_prompt.md`, `names.txt`,
  `context.md`, `preset.json`, `template.docx`, `history.json`), so you can
  edit instructions, names and characters on your phone in the cloud app.
- When a preset changes on another device, the app reloads it when you return
  to the window. If you edited it meanwhile too, it lets you choose: load the
  version from the folder, or keep your changes.
- API keys are not shared; enter them on each computer.

### Transcribing an episode
1. Choose the video and the original subtitles (.srt or .txt).
2. Fill in the series, season and episode. You can leave the translated title
   empty – the model suggests one.
3. Click **Start transcription**. A 45-minute episode takes about 15–30 minutes.
4. When it finishes, the app shows the **actual cost** (from the token counts
   returned by the API) next to the estimate. The cost is also written to the
   preset’s **History** tab. A cancelled run shows what has been spent so far.
5. Click **Open script** and update the table of contents in Word
   (References → Update Table).

Ffmpeg is bundled with the app; nothing else needs installing. The computer
must be online during the transcription.

## AI choice and cost

| AI and model | What it gets | Estimate for a 45-minute episode |
|---|---|---|
| **Gemini 4 Carbon** (recommended) | the whole video with sound + subtitles | 7–10 USD |
| Gemini 3.8 Flash | the whole video with sound + subtitles | 1–2 USD (from 1 Jan 2027: 2–4 USD) |
| Gemini 4 Neon | the whole video with sound + subtitles | 5–7 USD |
| Claude Opus 5.5 | a frame every 2 s + subtitles | 5–8 USD |
| Claude Sonnet 5.5 | a frame every 2 s + subtitles | 3–4 USD |
| Claude Haiku 5.5 | a frame every 2 s + subtitles | 0.1–0.2 USD |
| Claude Fable 5.2 | a frame every 2 s + subtitles | 10–16 USD |

The currency is set in Settings → Shared: **USD** or **EUR**. Anthropic and
Google bill in USD; EUR uses the ECB reference rate (downloaded once a day) or
a rate you enter. The history stores the cost in USD and the rate of the day.

The estimates are indicative: they depend on the amount of dialogue and on how
much the model thinks. Claude prices follow the Anthropic price list. Gemini
prices follow Google’s public price lists as of December 2026 and Google
changes them – check ai.google.dev/gemini-api/docs/pricing. The model list is
in `scenar/backends.py` (`MODELS`), the price list in `scenar/costs.py` (`PRICES`).

**Gemini 4 Carbon gives the best results**: it watches the whole video with
sound, not just a frame every 2 seconds, so it catches the action better and
hears who is speaking. **Claude** sees only frames and infers the speaker from
the picture.

The app shows an exact estimate for a specific video once you choose it.

## How it works

1. **Claude:** a frame is taken every 2 seconds (45 minutes ≈ 1,350 frames)
   and the episode is split into 2.5-minute chunks. Claude gets each chunk as
   a timeline of interleaved frames and subtitles.
   **Gemini:** the video is uploaded to Google (deleted afterwards) and the
   model gets it in 5-minute chunks with sound, together with the subtitles.
2. The model splits the chunk into scenes, describes the action in the chosen
   language and translates the lines. Each next chunk also gets a story
   summary, the list of characters and the end of the previous scene, to
   carry on smoothly.
3. Finally, the model writes the short summary and the Info lines and unifies
   the names.
4. The text is written into a copy of the template; styles, headers and
   footers are kept. You can choose your own sample screenplay in the app.

**Limitations:** day numbers (“day 29”) and FLASH/FB marks are not filled in.
If an original name from the list stays in the text, the app warns you. It also
lists names from the subtitles that are not on the list and stayed unchanged,
so you can check that the series instructions were applied.

## For developers

```bash
pip install -r requirements.txt
```

| Command | What it does |
|---|---|
| `python desktop.py` | runs the app in a window |
| `python devserver.py` | the UI in a browser at http://127.0.0.1:8765/index.html?dev=1 |
| `python transcribe.py video.mp4 subs.srt -o script.docx --source-lang en --lang de --preset "Preset name" --episode 8` | command line (the preset is optional) |
| `python build.py` | builds the app for the current system (needs `pip install pyinstaller`) |

### Building the .exe and the .app

The Windows app must be built on Windows and the Mac app on a Mac:

- **Windows:** double-click `build_windows.bat` → `dist\ScriptTranscriber.exe`.
- **Mac:** double-click `build_mac.command` → `dist/Script Transcriber.app`
  and `dist/ScriptTranscriber-mac.zip`.
- **On GitHub:** the workflow `.github/workflows/build.yml` builds both
  (Actions → Build the app → Run workflow). With “save to main” ticked, the
  apps are committed to `downloads/`. A `v*` tag also adds them to Releases.

### Structure

| File | Purpose |
|---|---|
| `ui/` | user interface (HTML, CSS, JS); `ui/i18n.js` holds the UI translations |
| `scenar/api.py` | bridge between the UI and the transcription |
| `scenar/i18n.py` | messages, log lines and template labels in all languages |
| `scenar/store.py` | presets, general instructions, local settings, history |
| `scenar/costs.py` | price list, actual cost, ECB rate |
| `scenar/pipeline.py` | splitting into chunks, assembling scenes |
| `scenar/backends.py` | Claude and Gemini, list of models |
| `scenar/docx_writer.py` | writing into the .docx template |
| `scenar/video.py`, `subtitles.py`, `names.py` | frames, subtitles, names |
| `config/prompts/general.<lang>.md` | default general instructions per language |
| `config/prompts/series.<lang>.md` | sample series instructions for a new preset |
| `template/template.docx` | built-in template |

Local settings (API keys, language, currency, presets folder) are in
`%APPDATA%\ScriptTranscriber\settings.json` (Windows) or
`~/Library/Application Support/ScriptTranscriber` (Mac). Presets are in the
`presets` subfolder by default, or in the folder chosen in Settings. Settings
of earlier versions are migrated on first launch.

### Translations

The UI strings are in `ui/i18n.js`, the app messages in `scenar/i18n.py`,
the instructions for the model in `config/prompts/`. The translations were
made with the help of AI – corrections by native speakers are welcome.

## License

[MIT](LICENSE)
