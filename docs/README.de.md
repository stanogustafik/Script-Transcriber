# Script Transcriber

[English](../README.md) · **Deutsch** · [Slovenčina](README.sk.md) · [Čeština](README.cs.md) · [Magyar](README.hu.md) · [Italiano](README.it.md)

Eine Desktop-App für **Windows** und **macOS**. Aus einer fremdsprachigen
Folge (Video + Originaluntertitel) erstellt sie ein **Drehbuch als .docx** in
Ihrer Sprache nach einer Mustervorlage: Titelseite, Szenenverzeichnis,
Kurzinhalt und Szenen mit Handlung und Dialogen (Formatvorlagen Szene,
Figuren, Info, Handlung, FIGUR, Dialog, ENDE). Namen von Figuren werden nach
einer Liste geändert (z. B. John → Jan).

App und Drehbuch können auf **Englisch, Deutsch, Slowakisch, Tschechisch,
Ungarisch oder Italienisch** sein. Jedes Preset hat eine **Sprache des
Originals** und eine **Sprache des Drehbuchs**: Unterscheiden sie sich (z. B.
Englisch → Deutsch), transkribiert und übersetzt die App; sind sie gleich
(z. B. Deutsch → Deutsch), transkribiert sie nur – die Dialoge bleiben Wort für Wort.

## Für Anwender

### Windows
1. Laden Sie [`downloads/ScriptTranscriber.exe`](../downloads/) herunter und starten Sie die Datei per Doppelklick.
2. Zeigt Windows „Der Computer wurde durch Windows geschützt“, klicken Sie auf
   **Weitere Informationen → Trotzdem ausführen**. Die App ist nicht digital
   signiert, daher dieser Hinweis.

### Mac (Apple Silicon – M1 und neuer)
1. Laden Sie [`downloads/ScriptTranscriber-mac.zip`](../downloads/) herunter,
   entpacken Sie es und verschieben Sie **Script Transcriber** in „Programme“.
2. Beim ersten Start: **Rechtsklick auf die App → Öffnen → Öffnen**. Öffnet sie
   sich trotzdem nicht: Systemeinstellungen → Datenschutz & Sicherheit →
   **Dennoch öffnen**.

### Erster Start
- Wählen Sie die **Sprache der App** (oben rechts). **Sprache des Originals**
  und **Sprache des Drehbuchs** werden je Preset festgelegt – beim Erstellen
  oder später unter „Angaben zur Folge“. Die App zeigt, ob nur transkribiert
  oder auch übersetzt wird.
- Geben Sie unter **Einstellungen → Gemeinsam** einen **API-Schlüssel** ein.
  Er wird nur auf diesem Computer gespeichert.
  - **Claude** (Anthropic): console.anthropic.com → API Keys.
  - **Gemini** (Google): aistudio.google.com → Get API key (das Projekt
    braucht eine aktivierte Abrechnung).
- Oben im Fenster ist das **Preset**: die Einstellungen einer Serie. Mit **⋯**
  erstellen, duplizieren (z. B. für die nächste Staffel), umbenennen, löschen,
  exportieren oder importieren Sie Presets.
- Füllen Sie die Reiter des Presets aus:
  - **Serienanweisungen**: allgemeine Regeln nur für diese Serie, z. B. wie
    Familiennamen angepasst werden, wann Ortsnamen übersetzt werden, Duzen und Siezen.
  - **Namen der Figuren**: konkrete Namensänderungen (John → Jan). Sie haben
    Vorrang vor den Serienanweisungen.
  - **Figuren**: wie die Figuren aussehen („Tom – großer Junge mit grauer
    Mütze“). Das verbessert am meisten, wem welche Zeile zugeordnet wird.
- Unter **Einstellungen → KI für das Preset** wählen Sie KI, Modell und
  Gründlichkeit. Jede Serie kann ein anderes Modell verwenden.
- Die **allgemeinen Anweisungen** („du bist Drehbuchautor…“, Aufteilung in
  Szenen, Handlung und Dialoge) gelten für alle Serien, je Sprache eine
  Fassung: Einstellungen → Gemeinsam → Bearbeiten.
- Alles wird automatisch gespeichert.

### Presets auf PC und Mac
Wählen Sie unter Einstellungen → Gemeinsam → **Ordner mit Presets** einen
Ordner in OneDrive, iCloud Drive, Google Drive oder Dropbox – auf beiden
Computern denselben. Die App bietet an, die bisherigen Presets zu kopieren.

- Jedes Preset ist ein Ordner mit normalen Dateien (`series_prompt.md`,
  `names.txt`, `context.md`, `preset.json`, `template.docx`, `history.json`).
  Anweisungen, Namen und Figuren können Sie also auch auf dem Handy bearbeiten.
- Ändert sich ein Preset auf einem anderen Gerät, lädt die App es neu, wenn Sie
  ins Fenster zurückkehren. Haben Sie es inzwischen auch bearbeitet, können
  Sie wählen: die Version aus dem Ordner laden oder Ihre Änderungen behalten.
- API-Schlüssel werden nicht geteilt; geben Sie sie auf jedem Computer ein.

### Eine Folge transkribieren
1. Wählen Sie das Video und die Originaluntertitel (.srt oder .txt).
2. Geben Sie Serie, Staffel und Folge an. Den übersetzten Titel können Sie
   leer lassen – das Modell schlägt einen vor.
3. Klicken Sie auf **Transkription starten**. Eine 45-minütige Folge dauert
   etwa 15–30 Minuten.
4. Danach zeigt die App die **tatsächlichen Kosten** (aus den von der API
   gemeldeten Tokens) neben der Schätzung. Die Kosten werden auch im Reiter
   **Verlauf** des Presets gespeichert. Bei einem Abbruch sehen Sie, was
   bisher ausgegeben wurde.
5. Klicken Sie auf **Drehbuch öffnen** und aktualisieren Sie in Word das
   Verzeichnis (Referenzen → Tabelle aktualisieren).

Ffmpeg ist in der App enthalten, sonst muss nichts installiert werden. Während
der Transkription muss der Computer online sein.

## KI-Auswahl und Kosten

| KI und Modell | Was es bekommt | Schätzung für eine 45-minütige Folge |
|---|---|---|
| **Gemini 4 Carbon** (empfohlen) | ganzes Video mit Ton + Untertitel | 7–10 USD |
| Gemini 3.8 Flash | ganzes Video mit Ton + Untertitel | 1–2 USD (ab 1.1.2027: 2–4 USD) |
| Gemini 4 Neon | ganzes Video mit Ton + Untertitel | 5–7 USD |
| Claude Opus 5.5 | ein Bild alle 2 s + Untertitel | 5–8 USD |
| Claude Sonnet 5.5 | ein Bild alle 2 s + Untertitel | 3–4 USD |
| Claude Haiku 5.5 | ein Bild alle 2 s + Untertitel | 0,1–0,2 USD |
| Claude Fable 5.2 | ein Bild alle 2 s + Untertitel | 10–16 USD |

Die Währung wählen Sie unter Einstellungen → Gemeinsam: **USD** oder **EUR**.
Anthropic und Google rechnen in USD ab; für EUR wird der EZB-Referenzkurs
(einmal täglich geladen) oder ein eigener Kurs verwendet. Der Verlauf
speichert die Kosten in USD und den Kurs des Tages.

Die Schätzungen sind Richtwerte: Sie hängen von der Menge der Dialoge ab und
davon, wie viel das Modell nachdenkt. Claude-Preise laut Preisliste von
Anthropic. Gemini-Preise laut öffentlichen Preislisten von Google, Stand
Dezember 2026 – Google ändert sie, prüfen Sie ai.google.dev/gemini-api/docs/pricing.

**Die besten Ergebnisse liefert Gemini 4 Carbon**: Es sieht das ganze Video mit
Ton, nicht nur ein Bild alle 2 Sekunden, erfasst daher die Handlung besser und
hört, wer spricht. **Claude** sieht nur Einzelbilder und schließt aus dem Bild
auf den Sprecher.

## So funktioniert es

1. **Claude:** alle 2 Sekunden wird ein Bild entnommen und die Folge in
   Abschnitte von 2,5 Minuten geteilt, die Claude als Zeitleiste aus Bildern
   und Untertiteln erhält.
   **Gemini:** das Video wird zu Google hochgeladen (danach gelöscht) und das
   Modell erhält es in 5-Minuten-Abschnitten mit Ton, zusammen mit den Untertiteln.
2. Das Modell teilt den Abschnitt in Szenen, beschreibt die Handlung in der
   gewählten Sprache und übersetzt die Dialoge. Jeder weitere Abschnitt erhält
   eine Zusammenfassung, die Figurenliste und das Ende der vorigen Szene.
3. Zum Schluss schreibt das Modell den Kurzinhalt und die Info-Zeilen und
   vereinheitlicht die Namen.
4. Der Text wird in eine Kopie der Vorlage geschrieben; Formatvorlagen, Kopf-
   und Fußzeilen bleiben erhalten.

**Einschränkungen:** Tagesnummern („day 29“) und FLASH/FB-Markierungen werden
nicht ergänzt. Bleibt ein Originalname aus der Liste im Text, warnt die App.
Sie zeigt auch Namen aus den Untertiteln, die nicht in der Liste stehen und
unverändert blieben.

## Für Entwickler

Siehe das [englische README](../README.md#for-developers): Befehle, Build,
Projektstruktur und Speicherort der Einstellungen.

Die Übersetzungen entstanden mit Hilfe von KI – Korrekturen von
Muttersprachlern sind willkommen.

## Lizenz

[MIT](../LICENSE)
