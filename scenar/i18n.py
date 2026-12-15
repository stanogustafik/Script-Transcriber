"""Translations of messages produced by the Python side (log, errors, warnings).

The user interface has its own translations in ui/i18n.js.
"""
from __future__ import annotations

LANGS = ("en", "de", "sk", "cs", "hu", "it")
DEFAULT = "en"

# Name of each language, written in English (used in instructions for the model).
LANG_NAMES_EN = {"en": "English", "de": "German", "sk": "Slovak", "cs": "Czech", "hu": "Hungarian", "it": "Italian"}
# Languages an original can be in (the screenplay is always in one of LANGS).
SOURCE_NAMES_EN = {
    **LANG_NAMES_EN, "es": "Spanish", "fr": "French", "pt": "Portuguese", "pl": "Polish", "nl": "Dutch",
    "sv": "Swedish", "da": "Danish", "no": "Norwegian", "fi": "Finnish", "ru": "Russian", "uk": "Ukrainian",
    "tr": "Turkish", "ko": "Korean", "ja": "Japanese", "zh": "Chinese",
}
SOURCE_LANGS = tuple(SOURCE_NAMES_EN)
LANG_NAMES_NATIVE = {"en": "English", "de": "Deutsch", "sk": "slovenčina", "cs": "čeština", "hu": "magyar", "it": "italiano"}

MESSAGES: dict[str, dict[str, str]] = {
    # ---- errors ----
    "ffmpeg_missing": {
        "en": "ffmpeg is missing. Install it (https://ffmpeg.org) or the imageio-ffmpeg package.",
        "de": "ffmpeg fehlt. Installieren Sie es (https://ffmpeg.org) oder das Paket imageio-ffmpeg.",
        "sk": "Chýba ffmpeg. Nainštalujte ho (https://ffmpeg.org) alebo balík imageio-ffmpeg.",
        "cs": "Chybí ffmpeg. Nainstalujte ho (https://ffmpeg.org) nebo balíček imageio-ffmpeg.",
        "hu": "Hiányzik az ffmpeg. Telepítse (https://ffmpeg.org) vagy az imageio-ffmpeg csomagot.",
        "it": "Manca ffmpeg. Installalo (https://ffmpeg.org) oppure il pacchetto imageio-ffmpeg.",
    },
    "video_unreadable": {
        "en": "The video can't be read – is it really a video file?",
        "de": "Das Video kann nicht gelesen werden – ist es wirklich eine Videodatei?",
        "sk": "Video sa nedá prečítať – je to naozaj videosúbor?",
        "cs": "Video nelze přečíst – je to opravdu videosoubor?",
        "hu": "A videó nem olvasható – biztosan videofájl?",
        "it": "Impossibile leggere il video: è davvero un file video?",
    },
    "ffmpeg_failed": {
        "en": "ffmpeg could not process the video.",
        "de": "ffmpeg konnte das Video nicht verarbeiten.",
        "sk": "ffmpeg nedokázal spracovať video.",
        "cs": "ffmpeg nedokázal zpracovat video.",
        "hu": "Az ffmpeg nem tudta feldolgozni a videót.",
        "it": "ffmpeg non è riuscito a elaborare il video.",
    },
    "remux_failed": {
        "en": "The video could not be converted to MP4.",
        "de": "Das Video konnte nicht in MP4 umgewandelt werden.",
        "sk": "Video sa nepodarilo previesť do MP4.",
        "cs": "Video se nepodařilo převést do MP4.",
        "hu": "A videót nem sikerült MP4 formátumba alakítani.",
        "it": "Non è stato possibile convertire il video in MP4.",
    },
    "cancelled": {
        "en": "Transcription cancelled.", "de": "Transkription abgebrochen.", "sk": "Prepis bol zrušený.",
        "cs": "Přepis byl zrušen.", "hu": "Az átirat megszakítva.", "it": "Trascrizione annullata.",
    },
    "refusal": {
        "en": "The model refused to process this part. {detail}",
        "de": "Das Modell hat die Verarbeitung dieses Abschnitts abgelehnt. {detail}",
        "sk": "Model odmietol úsek spracovať. {detail}",
        "cs": "Model odmítl úsek zpracovat. {detail}",
        "hu": "A modell megtagadta a szakasz feldolgozását. {detail}",
        "it": "Il modello si è rifiutato di elaborare questa parte. {detail}",
    },
    "too_long": {
        "en": "The model's answer was too long – try a shorter chunk.",
        "de": "Die Antwort des Modells war zu lang – versuchen Sie einen kürzeren Abschnitt.",
        "sk": "Odpoveď modelu bola príliš dlhá – skúste kratší úsek.",
        "cs": "Odpověď modelu byla příliš dlouhá – zkuste kratší úsek.",
        "hu": "A modell válasza túl hosszú volt – próbáljon rövidebb szakaszt.",
        "it": "La risposta del modello era troppo lunga: prova con una parte più breve.",
    },
    "gemini_failed": {
        "en": "Gemini could not process the video ({state}).",
        "de": "Gemini konnte das Video nicht verarbeiten ({state}).",
        "sk": "Gemini nedokázal spracovať video ({state}).",
        "cs": "Gemini nedokázal zpracovat video ({state}).",
        "hu": "A Gemini nem tudta feldolgozni a videót ({state}).",
        "it": "Gemini non è riuscito a elaborare il video ({state}).",
    },
    "gemini_empty": {
        "en": "Gemini returned no answer ({reason}).", "de": "Gemini hat keine Antwort geliefert ({reason}).",
        "sk": "Gemini nevrátil odpoveď ({reason}).", "cs": "Gemini nevrátil odpověď ({reason}).",
        "hu": "A Gemini nem adott választ ({reason}).", "it": "Gemini non ha restituito una risposta ({reason}).",
    },
    "bad_key": {
        "en": "Invalid or missing API key. Check it in Settings.",
        "de": "Ungültiger oder fehlender API-Schlüssel. Prüfen Sie ihn in den Einstellungen.",
        "sk": "Neplatný alebo chýbajúci API kľúč. Skontrolujte ho v Nastaveniach.",
        "cs": "Neplatný nebo chybějící API klíč. Zkontrolujte ho v Nastavení.",
        "hu": "Érvénytelen vagy hiányzó API-kulcs. Ellenőrizze a Beállításokban.",
        "it": "Chiave API non valida o mancante. Controllala nelle Impostazioni.",
    },
    "template_no_toc": {
        "en": "The template has no table of contents (TOC field).",
        "de": "Die Vorlage enthält kein Inhaltsverzeichnis (TOC-Feld).",
        "sk": "V šablóne chýba obsah (pole TOC).",
        "cs": "V šabloně chybí obsah (pole TOC).",
        "hu": "A sablonból hiányzik a tartalomjegyzék (TOC mező).",
        "it": "Nel modello manca il sommario (campo TOC).",
    },
    "template_toc_open": {
        "en": "The table of contents field in the template is not closed.",
        "de": "Das Inhaltsverzeichnisfeld in der Vorlage ist nicht abgeschlossen.",
        "sk": "Pole obsahu v šablóne nie je ukončené.",
        "cs": "Pole obsahu v šabloně není ukončené.",
        "hu": "A sablon tartalomjegyzék-mezője nincs lezárva.",
        "it": "Il campo del sommario nel modello non è chiuso.",
    },
    "template_no_summary": {
        "en": "The template is missing the summary heading or the END paragraph.",
        "de": "In der Vorlage fehlt die Überschrift für den Kurzinhalt oder der Absatz ENDE.",
        "sk": "V šablóne chýba nadpis krátkeho obsahu alebo odsek KONIEC.",
        "cs": "V šabloně chybí nadpis krátkého obsahu nebo odstavec KONEC.",
        "hu": "A sablonból hiányzik a rövid tartalom címsora vagy a VÉGE bekezdés.",
        "it": "Nel modello manca il titolo della sinossi o il paragrafo FINE.",
    },
    "busy": {
        "en": "A transcription is already running.", "de": "Es läuft bereits eine Transkription.",
        "sk": "Prepis už beží.", "cs": "Přepis už běží.", "hu": "Már fut egy átirat.",
        "it": "È già in corso una trascrizione.",
    },
    "missing_video": {"en": "The video is missing.", "de": "Das Video fehlt.", "sk": "Chýba video.",
                      "cs": "Chybí video.", "hu": "Hiányzik a videó.", "it": "Manca il video."},
    "missing_subs": {"en": "The subtitles are missing.", "de": "Die Untertitel fehlen.", "sk": "Chýbajú titulky.",
                     "cs": "Chybí titulky.", "hu": "Hiányzik a felirat.", "it": "Mancano i sottotitoli."},
    "missing_out": {"en": "The output file is missing.", "de": "Die Ausgabedatei fehlt.",
                    "sk": "Chýba výstupný súbor.", "cs": "Chybí výstupní soubor.", "hu": "Hiányzik a kimeneti fájl.",
                    "it": "Manca il file di destinazione."},
    "name_required": {"en": "Enter a name.", "de": "Geben Sie einen Namen ein.", "sk": "Zadajte názov.",
                      "cs": "Zadejte název.", "hu": "Adjon meg egy nevet.", "it": "Inserisci un nome."},
    "no_preset": {"en": "No preset is open.", "de": "Kein Preset geöffnet.", "sk": "Nie je otvorený žiadny preset.",
                  "cs": "Není otevřen žádný preset.", "hu": "Nincs megnyitott preset.", "it": "Nessun preset aperto."},
    "invalid_preset": {"en": "Invalid preset.", "de": "Ungültiges Preset.", "sk": "Neplatný preset.",
                       "cs": "Neplatný preset.", "hu": "Érvénytelen preset.", "it": "Preset non valido."},
    "not_preset": {
        "en": "The file is not a preset (preset.json is missing).",
        "de": "Die Datei ist kein Preset (preset.json fehlt).",
        "sk": "Súbor nie je preset (chýba preset.json).",
        "cs": "Soubor není preset (chybí preset.json).",
        "hu": "A fájl nem preset (hiányzik a preset.json).",
        "it": "Il file non è un preset (manca preset.json).",
    },
    "import_failed": {
        "en": "The preset can't be loaded: {error}", "de": "Das Preset kann nicht geladen werden: {error}",
        "sk": "Preset sa nedá načítať: {error}", "cs": "Preset nelze načíst: {error}",
        "hu": "A preset nem tölthető be: {error}", "it": "Impossibile caricare il preset: {error}",
    },
    "dir_not_writable": {
        "en": "Can't write to the folder: {error}", "de": "In den Ordner kann nicht geschrieben werden: {error}",
        "sk": "Do priečinka sa nedá zapisovať: {error}", "cs": "Do složky nelze zapisovat: {error}",
        "hu": "A mappába nem lehet írni: {error}", "it": "Impossibile scrivere nella cartella: {error}",
    },
    "default_preset": {"en": "My series", "de": "Meine Serie", "sk": "Môj seriál", "cs": "Můj seriál",
                       "hu": "Saját sorozat", "it": "La mia serie"},
    # ---- log ----
    "log_preset": {k: "Preset: {name}" for k in LANGS},
    "log_ai": {k: "AI: {provider} / {model}" for k in LANGS},
    "log_lang": {
        "en": "Language: {src} → {dst} ({mode})", "de": "Sprache: {src} → {dst} ({mode})",
        "sk": "Jazyk: {src} → {dst} ({mode})", "cs": "Jazyk: {src} → {dst} ({mode})",
        "hu": "Nyelv: {src} → {dst} ({mode})", "it": "Lingua: {src} → {dst} ({mode})",
    },
    "mode_same": {"en": "transcription only", "de": "nur Transkription", "sk": "len prepis",
                  "cs": "jen přepis", "hu": "csak átirat", "it": "solo trascrizione"},
    "mode_translate": {"en": "transcription and translation", "de": "Transkription und Übersetzung",
                       "sk": "prepis a preklad", "cs": "přepis a překlad", "hu": "átirat és fordítás",
                       "it": "trascrizione e traduzione"},
    "log_subs": {"en": "1/4 Reading subtitles…", "de": "1/4 Untertitel werden gelesen…",
                 "sk": "1/4 Načítavam titulky…", "cs": "1/4 Načítám titulky…", "hu": "1/4 Feliratok beolvasása…",
                 "it": "1/4 Lettura dei sottotitoli…"},
    "log_cues": {"en": "    {n} timed lines", "de": "    {n} Zeilen mit Zeitangabe", "sk": "    {n} časovaných replík",
                 "cs": "    {n} časovaných replik", "hu": "    {n} időzített sor", "it": "    {n} battute con tempi"},
    "log_untimed": {
        "en": "    subtitles without timing – the model will match them to the picture",
        "de": "    Untertitel ohne Zeitangaben – das Modell ordnet sie dem Bild zu",
        "sk": "    titulky bez časov – model ich priradí podľa obrazu",
        "cs": "    titulky bez časů – model je přiřadí podle obrazu",
        "hu": "    időzítés nélküli feliratok – a modell a kép alapján rendeli hozzá őket",
        "it": "    sottotitoli senza tempi: il modello li abbinerà alle immagini",
    },
    "log_duration": {"en": "    video length {d}", "de": "    Videolänge {d}", "sk": "    dĺžka videa {d}",
                     "cs": "    délka videa {d}", "hu": "    videó hossza {d}", "it": "    durata del video {d}"},
    "log_frames": {
        "en": "2/4 Extracting frames from the video (ffmpeg)…", "de": "2/4 Einzelbilder werden extrahiert (ffmpeg)…",
        "sk": "2/4 Vyťahujem snímky z videa (ffmpeg)…", "cs": "2/4 Vytahuji snímky z videa (ffmpeg)…",
        "hu": "2/4 Képkockák kinyerése a videóból (ffmpeg)…", "it": "2/4 Estrazione dei fotogrammi (ffmpeg)…",
    },
    "log_frames_n": {"en": "    {n} frames", "de": "    {n} Bilder", "sk": "    {n} snímok", "cs": "    {n} snímků",
                     "hu": "    {n} képkocka", "it": "    {n} fotogrammi"},
    "log_remux": {
        "en": "2/4 Repacking the video to MP4 (lossless)…", "de": "2/4 Video wird in MP4 umgepackt (verlustfrei)…",
        "sk": "2/4 Prebaľujem video do MP4 (bez straty kvality)…", "cs": "2/4 Přebaluji video do MP4 (bez ztráty kvality)…",
        "hu": "2/4 A videó átcsomagolása MP4-be (veszteség nélkül)…", "it": "2/4 Conversione del video in MP4 (senza perdita)…",
    },
    "log_upload": {"en": "2/4 Uploading the video to Gemini…", "de": "2/4 Video wird zu Gemini hochgeladen…",
                   "sk": "2/4 Nahrávam video do Gemini…", "cs": "2/4 Nahrávám video do Gemini…",
                   "hu": "2/4 A videó feltöltése a Geminibe…", "it": "2/4 Caricamento del video su Gemini…"},
    "log_video_ready": {"en": "    the video is ready", "de": "    das Video ist bereit", "sk": "    video je pripravené",
                        "cs": "    video je připravené", "hu": "    a videó készen áll", "it": "    il video è pronto"},
    "log_chunks": {
        "en": "3/4 Transcribing {n} chunks of {s} s…", "de": "3/4 {n} Abschnitte à {s} s werden transkribiert…",
        "sk": "3/4 Prepisujem {n} úsekov po {s} s…", "cs": "3/4 Přepisuji {n} úseků po {s} s…",
        "hu": "3/4 {n} szakasz átírása, egyenként {s} mp…", "it": "3/4 Trascrizione di {n} parti da {s} s…",
    },
    "log_chunk": {"en": "  chunk {i}/{n}  {a}–{b}", "de": "  Abschnitt {i}/{n}  {a}–{b}", "sk": "  úsek {i}/{n}  {a}–{b}",
                  "cs": "  úsek {i}/{n}  {a}–{b}", "hu": "  szakasz {i}/{n}  {a}–{b}", "it": "  parte {i}/{n}  {a}–{b}"},
    "log_tokens": {
        "en": "    tokens: input {inp} (+cache {cache}), output {out} (+thinking {th}) · {cost} USD",
        "de": "    Tokens: Eingabe {inp} (+Cache {cache}), Ausgabe {out} (+Denken {th}) · {cost} USD",
        "sk": "    tokeny: vstup {inp} (+cache {cache}), výstup {out} (+premýšľanie {th}) · {cost} USD",
        "cs": "    tokeny: vstup {inp} (+cache {cache}), výstup {out} (+přemýšlení {th}) · {cost} USD",
        "hu": "    tokenek: bemenet {inp} (+gyorsítótár {cache}), kimenet {out} (+gondolkodás {th}) · {cost} USD",
        "it": "    token: input {inp} (+cache {cache}), output {out} (+ragionamento {th}) · {cost} USD",
    },
    "log_final": {
        "en": "4/4 Summary, scene descriptions and consistent names…",
        "de": "4/4 Kurzinhalt, Szenenbeschreibungen und einheitliche Namen…",
        "sk": "4/4 Krátky obsah, popisy obrazov a zjednotenie mien…",
        "cs": "4/4 Krátký obsah, popisy obrazů a sjednocení jmen…",
        "hu": "4/4 Rövid tartalom, jelenetleírások és egységes nevek…",
        "it": "4/4 Sinossi, descrizioni delle scene e nomi uniformi…",
    },
    "log_done": {"en": "Done: {path}", "de": "Fertig: {path}", "sk": "Hotovo: {path}", "cs": "Hotovo: {path}",
                 "hu": "Kész: {path}", "it": "Fatto: {path}"},
    "log_cost": {
        "en": "Actual cost: {amount} · AI requests: {n}", "de": "Tatsächliche Kosten: {amount} · KI-Anfragen: {n}",
        "sk": "Skutočná cena: {amount} · požiadavky na AI: {n}", "cs": "Skutečná cena: {amount} · požadavky na AI: {n}",
        "hu": "Tényleges költség: {amount} · AI-kérések: {n}", "it": "Costo effettivo: {amount} · richieste all'IA: {n}",
    },
    "log_history_fail": {
        "en": "Could not save the history: {error}", "de": "Der Verlauf konnte nicht gespeichert werden: {error}",
        "sk": "Históriu sa nepodarilo uložiť: {error}", "cs": "Historii se nepodařilo uložit: {error}",
        "hu": "Az előzményeket nem sikerült menteni: {error}", "it": "Impossibile salvare la cronologia: {error}",
    },
    "warn_leftover": {
        "en": "WARNING: the original name “{name}” is still in the script – please check (Ctrl+F).",
        "de": "ACHTUNG: Der Originalname „{name}“ steht noch im Drehbuch – bitte prüfen (Strg+F).",
        "sk": "POZOR: v prepise ostalo pôvodné meno „{name}“ – skontrolujte (Ctrl+F).",
        "cs": "POZOR: v přepisu zůstalo původní jméno „{name}“ – zkontrolujte (Ctrl+F).",
        "hu": "FIGYELEM: az eredeti név („{name}”) benne maradt a forgatókönyvben – ellenőrizze (Ctrl+F).",
        "it": "ATTENZIONE: nel copione è rimasto il nome originale «{name}»: controlla (Ctrl+F).",
    },
    "warn_kept": {
        "en": "To check: these names from the subtitles were left unchanged – if the series instructions "
              "should have changed them, add them to the names list: {names}",
        "de": "Zur Prüfung: Diese Namen aus den Untertiteln sind unverändert geblieben – falls die Serienanweisungen "
              "sie ändern sollten, ergänzen Sie sie in der Namensliste: {names}",
        "sk": "Na kontrolu: tieto mená z titulkov ostali bez zmeny – ak ich pokyny pre seriál mali zmeniť, "
              "doplňte ich do zoznamu mien: {names}",
        "cs": "Ke kontrole: tato jména z titulků zůstala beze změny – pokud je pokyny pro seriál měly změnit, "
              "doplňte je do seznamu jmen: {names}",
        "hu": "Ellenőrzésre: ezek a nevek a feliratokból változatlanok maradtak – ha a sorozat utasításai szerint "
              "módosítani kellett volna őket, vegye fel őket a névlistába: {names}",
        "it": "Da controllare: questi nomi dei sottotitoli sono rimasti invariati; se le istruzioni della serie "
              "avrebbero dovuto cambiarli, aggiungili all'elenco dei nomi: {names}",
    },
    # ---- progress stages ----
    "st_preparing": {"en": "Preparing…", "de": "Vorbereitung…", "sk": "Pripravujem…", "cs": "Připravuji…",
                     "hu": "Előkészítés…", "it": "Preparazione…"},
    "st_frames": {"en": "Video frames", "de": "Einzelbilder", "sk": "Snímky z videa", "cs": "Snímky z videa",
                  "hu": "Képkockák", "it": "Fotogrammi"},
    "st_upload": {"en": "Uploading the video", "de": "Video wird hochgeladen", "sk": "Nahrávam video",
                  "cs": "Nahrávám video", "hu": "Videó feltöltése", "it": "Caricamento del video"},
    "st_processing": {"en": "Gemini is processing the video", "de": "Gemini verarbeitet das Video",
                      "sk": "Gemini spracúva video", "cs": "Gemini zpracovává video", "hu": "A Gemini feldolgozza a videót",
                      "it": "Gemini sta elaborando il video"},
    "st_ready": {"en": "Video ready", "de": "Video bereit", "sk": "Video pripravené", "cs": "Video připravené",
                 "hu": "A videó kész", "it": "Video pronto"},
    "st_chunk": {"en": "Chunk {i}/{n}", "de": "Abschnitt {i}/{n}", "sk": "Úsek {i}/{n}", "cs": "Úsek {i}/{n}",
                 "hu": "Szakasz {i}/{n}", "it": "Parte {i}/{n}"},
    "st_summary": {"en": "Summary", "de": "Kurzinhalt", "sk": "Krátky obsah", "cs": "Krátký obsah",
                   "hu": "Rövid tartalom", "it": "Sinossi"},
    "st_done": {"en": "Done", "de": "Fertig", "sk": "Hotovo", "cs": "Hotovo", "hu": "Kész", "it": "Fatto"},
}

# Labels of the built-in template (written in Slovak) and their translations for the screenplay.
# Keys are the exact texts in template/template.docx.
TEMPLATE_LABELS: dict[str, dict[str, str]] = {
    "scenár": {"en": "screenplay", "de": "Drehbuch", "cs": "scénář", "hu": "forgatókönyv", "it": "sceneggiatura"},
    "Dialógy:": {"en": "Dialogue:", "de": "Dialoge:", "cs": "Dialogy:", "hu": "Párbeszédek:", "it": "Dialoghi:"},
    "Kreatívny producent:": {"en": "Creative producer:", "de": "Kreativproduzent:", "cs": "Kreativní producent:",
                             "hu": "Kreatív producer:", "it": "Produttore creativo:"},
    "Meno Priezvisko": {"en": "First Last", "de": "Vorname Nachname", "cs": "Jméno Příjmení",
                        "hu": "Vezetéknév Keresztnév", "it": "Nome Cognome"},
    "Zoznam obrazov:": {"en": "List of scenes:", "de": "Szenenliste:", "cs": "Seznam obrazů:",
                        "hu": "Jelenetek listája:", "it": "Elenco delle scene:"},
    "(do obsahu nič nepíš, len AKTUALIZUJ: menu/Referencie/Aktualizuj obsah):": {
        "en": "(do not type into the list, only UPDATE it: References/Update Table):",
        "de": "(nichts ins Verzeichnis schreiben, nur AKTUALISIEREN: Referenzen/Tabelle aktualisieren):",
        "cs": "(do obsahu nic nepiš, jen AKTUALIZUJ: Reference/Aktualizovat tabulku):",
        "hu": "(a tartalomjegyzékbe ne írj, csak FRISSÍTSD: Hivatkozás/Tábla frissítése):",
        "it": "(non scrivere nel sommario, AGGIORNALO soltanto: Riferimenti/Aggiorna sommario):",
    },
    "„názov dielu“": {"en": "“episode title”", "de": "„Titel der Folge“", "cs": "„název dílu“",
                     "hu": "„a rész címe”", "it": "«titolo dell'episodio»"},
    "kRáTKY OBSAH:": {"en": "SUMMARY:", "de": "KURZINHALT:", "cs": "KRÁTKÝ OBSAH:", "hu": "RÖVID TARTALOM:",
                      "it": "SINOSSI:"},
    "KONIEC": {"en": "THE END", "de": "ENDE", "cs": "KONEC", "hu": "VÉGE", "it": "FINE"},
}
# Title page: season / episode with number, title in quotes.
SEASON = {"sk": "{n}. séria", "en": "Season {n}", "de": "{n}. Staffel", "cs": "{n}. řada", "hu": "{n}. évad",
          "it": "Stagione {n}"}
EPISODE = {"sk": "{n}. diel", "en": "Episode {n}", "de": "Folge {n}", "cs": "{n}. díl", "hu": "{n}. rész",
           "it": "Episodio {n}"}
QUOTES = {"sk": "„{t}“", "cs": "„{t}“", "de": "„{t}“", "hu": "„{t}”", "en": "“{t}”", "it": "«{t}»"}
# words that mark the summary heading and the end of the script (in any supported language)
SUMMARY_WORDS = ("OBSAH", "SUMMARY", "SYNOPSIS", "KURZINHALT", "TARTALOM", "SINOSSI")
END_WORDS = ("KONIEC", "KONEC", "THE END", "END", "ENDE", "VÉGE", "FINE")


def norm(lang: str | None) -> str:
    lang = (lang or "").lower()[:2]
    return lang if lang in LANGS else DEFAULT


def norm_source(lang: str | None) -> str:
    lang = (lang or "").lower()[:2]
    return lang if lang in SOURCE_LANGS else "en"


def t(lang: str, key: str, **kw) -> str:
    m = MESSAGES.get(key)
    if not m:
        return key
    text = m.get(norm(lang)) or m[DEFAULT]
    return (text.format(**kw) if kw else text).rstrip()


class AppError(RuntimeError):
    """Error with a translatable message: AppError("video_unreadable")."""

    def __init__(self, key: str, **kw):
        self.key, self.kw = key, kw
        super().__init__(t(DEFAULT, key, **kw))

    def message(self, lang: str) -> str:
        return t(lang, self.key, **self.kw)
