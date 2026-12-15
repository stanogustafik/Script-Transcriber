# Roadmap

## Done in 4.0

- **Original and screenplay language per preset**, chosen when creating a
  preset or in Episode details, independently of the app language:
  - same language (EN → EN, SK → SK): **transcription only** – the dialogue
    stays word for word, the model splits it into scenes, assigns speakers and
    describes the action;
  - different languages (EN → SK): **transcription and translation**.
  - The app shows which mode will run (under the languages, in the estimate
    and in the log). Originals can also be in Spanish, French, Polish, Korean
    and other languages.
  - Instructions for the model, template labels and screenplay conventions
    follow the screenplay language; the general instructions editor has a
    version for each screenplay language.
  - Existing presets get original = English and screenplay = the app language.
- **Gemini 4 Carbon is the default and recommended AI** (it watches the whole
  video with sound); Gemini is listed first.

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
