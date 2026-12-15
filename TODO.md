# Roadmap

## Done in 3.0

- **Languages:** the app, the instructions for the model and the screenplay in
  English, German, Slovak, Czech, Hungarian or Italian (top right corner, or
  Settings → Shared). General instructions are kept per language; template
  labels (Season, Episode, Dialogue, END…) are translated in the output.
- **Neutral examples** in the default instructions, the sample series
  instructions and the UI.
- **English file names** for presets and settings; data of earlier versions
  are migrated automatically on first launch.
- Command line renamed to `transcribe.py`, apps to `ScriptTranscriber`,
  ready-made apps in `downloads/`. MIT license.

## Done in 2.0

- Presets per series (new, duplicate, rename, delete, export, import), split
  general and series instructions, presets folder in the cloud with conflict
  detection, actual cost from token counts, USD/EUR with the ECB rate, history,
  check of names left unchanged.

## Next version

- **Source and target language per preset.** When creating a preset, choose
  the language of the original and the language of the screenplay,
  independently of the UI language:
  - same language (EN → EN, SK → SK): **transcription only** – dialogue is
    taken from the subtitles as spoken, without translating or rewording;
    the model only splits it into scenes, assigns speakers and describes the action;
  - different languages (EN → SK): **transcription and translation**, as today.
  - The mode follows from the two languages; the UI shows which one will run.
  - The instructions for the model, the template labels (Season, Episode, END…)
    and the screenplay conventions (INT./EXT., DAY/NIGHT, V.O.) follow the
    target language, not the UI language.
  - Existing presets get source = English and target = their current language.

## Later

- Keep intermediate results in the cloud folder so a run started on one
  computer can be finished on another.
- Phone: a simple web page for editing presets (today via files in the cloud app).
- Refine the estimate before a run from the costs measured in the history.
- Native-speaker review of the translations.
