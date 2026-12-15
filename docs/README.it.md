# Script Transcriber

[English](../README.md) · [Deutsch](README.de.md) · [Slovenčina](README.sk.md) · [Čeština](README.cs.md) · [Magyar](README.hu.md) · **Italiano**

Un'app desktop per **Windows** e **macOS**. Da un episodio in lingua
straniera (video + sottotitoli originali) crea una **sceneggiatura in .docx**
nella tua lingua secondo un modello: frontespizio, elenco delle scene,
sinossi e scene con azione e dialoghi (stili Scena, Personaggi, Info, Azione,
PERSONAGGIO, Dialogo, FINE). I nomi dei personaggi vengono cambiati secondo
un elenco (ad es. John → Giovanni).

L'app e la sceneggiatura possono essere in **inglese, tedesco, slovacco,
ceco, ungherese o italiano**. Ogni preset ha una **lingua dell'originale** e
una **lingua della sceneggiatura**: se sono diverse (ad es. inglese →
italiano), l'app trascrive e traduce; se sono uguali (ad es. italiano →
italiano), trascrive soltanto – i dialoghi restano parola per parola.

## Per gli utenti

### Windows
1. Scarica [`downloads/ScriptTranscriber.exe`](../downloads/) e avvialo con un doppio clic.
2. Se Windows mostra «Windows ha protetto il PC», fai clic su **Ulteriori
   informazioni → Esegui comunque**. L'app non ha una firma digitale, da qui l'avviso.

### Mac (Apple Silicon – M1 e successivi)
1. Scarica [`downloads/ScriptTranscriber-mac.zip`](../downloads/),
   decomprimilo e sposta **Script Transcriber** in Applicazioni.
2. Al primo avvio: **clic destro sull'app → Apri → Apri**. Se ancora non si
   apre: Impostazioni di Sistema → Privacy e sicurezza → **Apri comunque**.

### Primo avvio
- Scegli la **lingua dell'app** (in alto a destra). **Lingua dell'originale** e
  **lingua della sceneggiatura** si impostano per ogni preset – alla creazione
  o più tardi in Dati dell'episodio. L'app mostra se farà solo la
  trascrizione o anche la traduzione.
- In **Impostazioni → Comuni** inserisci una **chiave API**. Viene salvata
  solo su questo computer.
  - **Claude** (Anthropic): console.anthropic.com → API Keys.
  - **Gemini** (Google): aistudio.google.com → Get API key (il progetto deve
    avere la fatturazione attiva).
- In alto nella finestra c'è il **preset**: le impostazioni di una serie. Con
  **⋯** crei un nuovo preset, lo duplichi (ad es. per la stagione successiva),
  lo rinomini, lo elimini, lo esporti in un file o ne importi uno.
- Compila le schede del preset:
  - **Istruzioni della serie**: regole generali solo per questa serie, ad es.
    come adattare i cognomi delle famiglie, quando tradurre i nomi dei luoghi,
    il tu e il lei.
  - **Nomi dei personaggi**: cambi di nome specifici (John → Giovanni). Hanno
    la precedenza sulle istruzioni della serie.
  - **Personaggi**: l'aspetto dei personaggi («Tommaso – ragazzo alto con un
    berretto grigio»). È ciò che migliora di più l'attribuzione delle battute.
- In **Impostazioni → IA del preset** scegli l'IA, il modello e
  l'accuratezza. Ogni serie può usare un modello diverso.
- Le **istruzioni generali** («sei uno sceneggiatore…», divisione in scene,
  scrittura di azione e dialoghi) sono comuni a tutte le serie, una versione
  per lingua: Impostazioni → Comuni → Modifica.
- Tutto viene salvato automaticamente.

### Preset su PC e Mac
In Impostazioni → Comuni → **Cartella dei preset** scegli una cartella in
OneDrive, iCloud Drive, Google Drive o Dropbox, la stessa su entrambi i
computer. L'app propone di copiare i preset esistenti.

- Ogni preset è una cartella di normali file (`series_prompt.md`,
  `names.txt`, `context.md`, `preset.json`, `template.docx`, `history.json`),
  quindi puoi modificare istruzioni, nomi e personaggi anche dal telefono.
- Quando un preset cambia su un altro dispositivo, l'app lo ricarica al
  ritorno nella finestra. Se nel frattempo l'hai modificato anche tu, puoi
  scegliere: caricare la versione della cartella o mantenere le tue modifiche.
- Le chiavi API non vengono condivise: inseriscile su ogni computer.

### Trascrivere un episodio
1. Scegli il video e i sottotitoli originali (.srt o .txt).
2. Compila serie, stagione ed episodio. Puoi lasciare vuoto il titolo
   tradotto: lo suggerirà il modello.
3. Fai clic su **Avvia trascrizione**. Un episodio di 45 minuti richiede
   circa 15–30 minuti.
4. Alla fine l'app mostra il **costo effettivo** (dai token restituiti
   dall'API) accanto alla stima. Il costo viene registrato anche nella scheda
   **Cronologia** del preset. Se annulli, vedi quanto è stato speso finora.
5. Fai clic su **Apri sceneggiatura** e in Word aggiorna il sommario
   (Riferimenti → Aggiorna sommario).

Ffmpeg è incluso nell'app, non serve installare altro. Durante la
trascrizione il computer deve essere connesso a Internet.

## Scelta dell'IA e costo

| IA e modello | Cosa riceve | Stima per un episodio di 45 minuti |
|---|---|---|
| **Gemini 4 Carbon** (consigliato) | l'intero video con audio + sottotitoli | 7–10 USD |
| Gemini 3.8 Flash | l'intero video con audio + sottotitoli | 1–2 USD (dal 1/1/2027: 2–4 USD) |
| Gemini 4 Neon | l'intero video con audio + sottotitoli | 5–7 USD |
| Claude Opus 5.5 | un fotogramma ogni 2 s + sottotitoli | 5–8 USD |
| Claude Sonnet 5.5 | un fotogramma ogni 2 s + sottotitoli | 3–4 USD |
| Claude Haiku 5.5 | un fotogramma ogni 2 s + sottotitoli | 0,1–0,2 USD |
| Claude Fable 5.2 | un fotogramma ogni 2 s + sottotitoli | 10–16 USD |

La valuta si sceglie in Impostazioni → Comuni: **USD** o **EUR**. Anthropic e
Google fatturano in USD; per gli EUR si usa il cambio di riferimento della BCE
(scaricato una volta al giorno) o un cambio inserito da te. La cronologia
salva il costo in USD e il cambio del giorno.

Le stime sono indicative: dipendono dalla quantità di dialoghi e da quanto
ragiona il modello. I prezzi di Claude seguono il listino Anthropic. I prezzi
di Gemini seguono i listini pubblici di Google a dicembre 2026 e Google li
modifica: verifica su ai.google.dev/gemini-api/docs/pricing.

**I risultati migliori li dà Gemini 4 Carbon**: guarda l'intero video con
l'audio, non solo un fotogramma ogni 2 secondi, quindi coglie meglio l'azione e
sente chi parla. **Claude** vede solo i fotogrammi e deduce chi parla
dall'immagine.

## Come funziona

1. **Claude:** viene estratto un fotogramma ogni 2 secondi e l'episodio viene
   diviso in parti di 2,5 minuti, che Claude riceve come una sequenza
   temporale di fotogrammi e sottotitoli.
   **Gemini:** il video viene caricato su Google (poi eliminato) e il modello
   lo riceve in parti di 5 minuti con l'audio, insieme ai sottotitoli.
2. Il modello divide la parte in scene, descrive l'azione nella lingua scelta
   e traduce le battute. Ogni parte successiva riceve un riassunto della
   storia, l'elenco dei personaggi e la fine della scena precedente.
3. Alla fine il modello scrive la sinossi e le righe Info e uniforma i nomi.
4. Il testo viene scritto in una copia del modello; stili, intestazioni e piè
   di pagina restano invariati.

**Limiti:** i numeri dei giorni («day 29») e i segni FLASH/FB non vengono
inseriti. Se nel testo resta un nome originale dell'elenco, l'app avvisa.
Mostra anche i nomi dei sottotitoli che non sono nell'elenco e sono rimasti invariati.

## Per gli sviluppatori

Vedi il [README in inglese](../README.md#for-developers): comandi, build,
struttura del progetto e posizione delle impostazioni.

Le traduzioni sono state realizzate con l'aiuto dell'IA: le correzioni di
madrelingua sono benvenute.

## Licenza

[MIT](../LICENSE)
