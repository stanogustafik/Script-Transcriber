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

## Later

- Keep intermediate results in the cloud folder so a run started on one
  computer can be finished on another.
- Phone: a simple web page for editing presets (today via files in the cloud app).
- Refine the estimate before a run from the costs measured in the history.
- Native-speaker review of the translations.
