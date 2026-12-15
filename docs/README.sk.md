# Script Transcriber – prepis scenára

[English](../README.md) · [Deutsch](README.de.md) · **Slovenčina** · [Čeština](README.cs.md) · [Magyar](README.hu.md) · [Italiano](README.it.md)

Desktopová aplikácia pre **Windows** a **macOS**. Z cudzojazyčnej epizódy
(video + pôvodné titulky) vytvorí **scenár vo formáte .docx** vo vašom jazyku
podľa vzorovej šablóny: titulná strana, zoznam obrazov, krátky obsah a obrazy
s akciou a dialógmi (štýly Scéna, Zoznam postáv, Info, Akcia, POSTAVA, Dialóg,
KONIEC). Mená postáv mení podľa zoznamu (napr. John → Ján).

Aplikácia aj scenár môžu byť v **angličtine, nemčine, slovenčine, češtine,
maďarčine alebo taliančine**. Každý preset má **jazyk originálu** a **jazyk
scenára**: ak sa líšia (napr. angličtina → slovenčina), aplikácia prepisuje
a prekladá; ak sú rovnaké (napr. slovenčina → slovenčina), len prepisuje –
repliky ostanú doslovne.

## Pre používateľov

### Windows
1. Stiahnite [`downloads/ScriptTranscriber.exe`](../downloads/) a spustite ho dvojklikom.
2. Ak Windows zobrazí „Systém Windows ochránil váš počítač“, kliknite na
   **Ďalšie informácie → Spustiť aj tak**. Aplikácia nie je digitálne
   podpísaná, preto toto upozornenie.

### Mac (Apple Silicon – M1 a novšie)
1. Stiahnite [`downloads/ScriptTranscriber-mac.zip`](../downloads/), rozbaľte
   ho a presuňte **Script Transcriber** do priečinka Aplikácie.
2. Pri prvom spustení kliknite na aplikáciu **pravým tlačidlom → Otvoriť →
   Otvoriť**. Ak sa ani tak neotvorí: Systémové nastavenia → Súkromie
   a bezpečnosť → **Napriek tomu otvoriť**.

### Prvé spustenie
- Vyberte **jazyk aplikácie** (vpravo hore). **Jazyk originálu** a **jazyk
  scenára** sa nastavujú pre každý preset – pri jeho vytvorení alebo neskôr
  v Údajoch o diele. Aplikácia ukáže, či pôjde len o prepis, alebo aj preklad.
- V **Nastaveniach → Spoločné** zadajte **API kľúč**. Uloží sa iba v tomto počítači.
  - **Claude** (Anthropic): console.anthropic.com → API Keys.
  - **Gemini** (Google): aistudio.google.com → Get API key (projekt musí mať
    zapnutú platbu).
- Hore v okne je **preset**: nastavenia jedného seriálu. Tlačidlom **⋯**
  vytvoríte nový preset, duplikujete ho (napr. na ďalšiu sériu), premenujete,
  zmažete, exportujete do súboru alebo importujete.
- V presete vyplňte záložky:
  - **Pokyny pre seriál**: všeobecné pravidlá len pre tento seriál, napr. ako
    upraviť priezviská rodín, kedy prekladať názvy miest, tykanie a vykanie.
  - **Mená postáv**: konkrétne zmeny mien (John → Ján). Majú prednosť pred
    pokynmi pre seriál.
  - **Postavy**: ako postavy vyzerajú („Tomáš – vysoký chalan v sivej
    čiapke“). To najviac zlepší, komu model priradí repliky.
- V **Nastaveniach → AI pre preset** vyberte AI, model a dôkladnosť. Každý
  seriál môže mať iný model.
- **Všeobecné pokyny** („si scenárista…“, delenie na obrazy, zápis akcie
  a dialógov) sú spoločné pre všetky seriály, pre každý jazyk jedna verzia:
  Nastavenia → Spoločné → Upraviť.
- Všetko sa ukladá automaticky.

### Presety na PC aj na Macu
V Nastaveniach → Spoločné → **Priečinok s presetmi** vyberte priečinok
v OneDrive, iCloud Drive, Google Drive alebo Dropboxe, na oboch počítačoch
ten istý. Aplikácia ponúkne skopírovanie doterajších presetov.

- Každý preset je priečinok s bežnými súbormi (`series_prompt.md`,
  `names.txt`, `context.md`, `preset.json`, `template.docx`, `history.json`).
  Pokyny, mená aj postavy tak upravíte aj v telefóne cez aplikáciu cloudu.
- Keď sa preset zmení na inom zariadení, aplikácia ho po návrate do okna
  načíta. Ak ste ho medzitým upravovali aj vy, ukáže výber: načítať verziu
  z priečinka, alebo ponechať vaše úpravy.
- API kľúče sa nezdieľajú, na každom počítači ich zadáte zvlášť.

### Prepis dielu
1. Vyberte video a pôvodné titulky (.srt alebo .txt).
2. Vyplňte seriál, sériu a diel. Preložený názov môžete nechať prázdny,
   navrhne ho model.
3. Kliknite na **Spustiť prepis**. 45-minútový diel trvá zhruba 15 – 30 minút.
4. Po dokončení aplikácia ukáže **skutočnú cenu** (z počtu tokenov, ktoré
   vrátilo API) a porovnanie s odhadom. Cena sa zapíše do záložky **História**
   v presete. Pri zrušenom prepise ukáže, koľko sa už minulo.
5. Kliknite na **Otvoriť scenár** a vo Worde aktualizujte obsah
   (Referencie → Aktualizovať obsah).

Ffmpeg je súčasťou aplikácie, nič ďalšie netreba inštalovať. Počas prepisu
musí byť počítač pripojený na internet.

## Výber AI a cena

| AI a model | Čo dostane | Odhad za 45-minútový diel |
|---|---|---|
| **Gemini 4 Carbon** (odporúčané) | celé video so zvukom + titulky | 7 – 10 USD |
| Gemini 3.8 Flash | celé video so zvukom + titulky | 1 – 2 USD (od 1. 1. 2027: 2 – 4 USD) |
| Gemini 4 Neon | celé video so zvukom + titulky | 5 – 7 USD |
| Claude Opus 5.5 | snímka každé 2 s + titulky | 5 – 8 USD |
| Claude Sonnet 5.5 | snímka každé 2 s + titulky | 3 – 4 USD |
| Claude Haiku 5.5 | snímka každé 2 s + titulky | 0,1 – 0,2 USD |
| Claude Fable 5.2 | snímka každé 2 s + titulky | 10 – 16 USD |

Mena sa volí v Nastaveniach → Spoločné: **USD** alebo **EUR**. Anthropic aj
Google účtujú v USD, do EUR sa prepočítava referenčným kurzom ECB (sťahuje sa
raz denne) alebo kurzom, ktorý zadáte sami. V histórii sa ukladá cena v USD
aj kurz z daného dňa.

Odhady sú orientačné: záležia od počtu dialógov a od toho, koľko model
premýšľa. Ceny Claude sú podľa cenníka Anthropic. Ceny Gemini sú podľa
verejných cenníkov k decembru 2026 a Google ich mení, overte ich na
ai.google.dev/gemini-api/docs/pricing.

**Najlepšie výsledky dáva Gemini 4 Carbon**: pozerá celé video so zvukom, nielen
snímku každé 2 sekundy, takže lepšie zachytí akciu a počuje, kto hovorí.
**Claude** vidí len snímky a hovoriaceho odhaduje z obrazu.

## Ako to funguje

1. **Claude:** z videa sa vytiahne snímka každé 2 sekundy a epizóda sa rozdelí
   na úseky po 2,5 minúty, ktoré Claude dostane ako časovú os snímok a titulkov.
   **Gemini:** video sa nahrá do Google (po skončení sa zmaže) a model ho
   dostáva po 5-minútových úsekoch aj so zvukom, spolu s titulkami.
2. Model rozdelí úsek na obrazy, vo zvolenom jazyku opíše akciu a preloží
   repliky. Každý ďalší úsek dostane zhrnutie deja, zoznam postáv a koniec
   predchádzajúceho obrazu, aby nadväzoval.
3. Na záver model napíše krátky obsah, riadky Info a zjednotí mená.
4. Text sa zapíše do kópie šablóny, štýly, hlavičky a päty ostanú zachované.

**Obmedzenia:** čísla dní („day 29“) a označenia FLASH/FB nedopĺňa. Ak v texte
ostane pôvodné meno zo zoznamu, aplikácia na to upozorní. Ukáže aj mená
z titulkov, ktoré nie sú v zozname a ostali bez zmeny.

## Pre vývojárov

Pozrite [anglické README](../README.md#for-developers): príkazy, zostavenie,
štruktúra projektu a umiestnenie nastavení.

Preklady vznikli s pomocou AI – opravy od rodených hovoriacich sú vítané.

## Licencia

[MIT](../LICENSE)
