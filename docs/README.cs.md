# Script Transcriber – přepis scénáře

[English](../README.md) · [Deutsch](README.de.md) · [Slovenčina](README.sk.md) · **Čeština** · [Magyar](README.hu.md) · [Italiano](README.it.md)

Desktopová aplikace pro **Windows** a **macOS**. Z cizojazyčné epizody
(video + původní titulky) vytvoří **scénář ve formátu .docx** ve vašem jazyce
podle vzorové šablony: titulní strana, seznam obrazů, krátký obsah a obrazy
s akcí a dialogy (styly Scéna, Seznam postav, Info, Akce, POSTAVA, Dialog,
KONEC). Jména postav mění podle seznamu (např. John → Jan).

Aplikace i scénář mohou být v **angličtině, němčině, slovenštině, češtině,
maďarštině nebo italštině**. Každý preset má **jazyk originálu** a **jazyk
scénáře**: pokud se liší (např. angličtina → čeština), aplikace přepisuje
a překládá; pokud jsou stejné (např. čeština → čeština), jen přepisuje –
repliky zůstanou doslova.

## Pro uživatele

### Windows
1. Stáhněte [`downloads/ScriptTranscriber.exe`](../downloads/) a spusťte ho dvojklikem.
2. Pokud Windows zobrazí „Systém Windows ochránil váš počítač“, klikněte na
   **Další informace → Přesto spustit**. Aplikace není digitálně podepsaná,
   proto toto upozornění.

### Mac (Apple Silicon – M1 a novější)
1. Stáhněte [`downloads/ScriptTranscriber-mac.zip`](../downloads/), rozbalte
   ho a přesuňte **Script Transcriber** do složky Aplikace.
2. Při prvním spuštění klikněte na aplikaci **pravým tlačítkem → Otevřít →
   Otevřít**. Pokud se ani tak neotevře: Nastavení systému → Soukromí
   a zabezpečení → **Přesto otevřít**.

### První spuštění
- Vyberte **jazyk aplikace** (vpravo nahoře). **Jazyk originálu** a **jazyk
  scénáře** se nastavují pro každý preset – při jeho vytvoření nebo později
  v Údajích o dílu. Aplikace ukáže, zda půjde jen o přepis, nebo i o překlad.
- V **Nastavení → Společné** zadejte **API klíč**. Uloží se jen v tomto počítači.
  - **Claude** (Anthropic): console.anthropic.com → API Keys.
  - **Gemini** (Google): aistudio.google.com → Get API key (projekt musí mít
    zapnutou platbu).
- Nahoře v okně je **preset**: nastavení jednoho seriálu. Tlačítkem **⋯**
  vytvoříte nový preset, duplikujete ho (např. na další řadu), přejmenujete,
  smažete, exportujete do souboru nebo importujete.
- V presetu vyplňte záložky:
  - **Pokyny pro seriál**: obecná pravidla jen pro tento seriál, např. jak
    upravit příjmení rodin, kdy překládat názvy míst, tykání a vykání.
  - **Jména postav**: konkrétní změny jmen (John → Jan). Mají přednost před
    pokyny pro seriál.
  - **Postavy**: jak postavy vypadají („Tomáš – vysoký kluk v šedé čepici“).
    To nejvíc zlepší, komu model přiřadí repliky.
- V **Nastavení → AI pro preset** vyberte AI, model a důkladnost. Každý seriál
  může mít jiný model.
- **Obecné pokyny** („jsi scenárista…“, dělení na obrazy, zápis akce
  a dialogů) jsou společné pro všechny seriály, pro každý jazyk jedna verze:
  Nastavení → Společné → Upravit.
- Vše se ukládá automaticky.

### Presety na PC i na Macu
V Nastavení → Společné → **Složka s presety** vyberte složku v OneDrive,
iCloud Drive, Google Drive nebo Dropboxu, na obou počítačích tutéž. Aplikace
nabídne zkopírování dosavadních presetů.

- Každý preset je složka s běžnými soubory (`series_prompt.md`, `names.txt`,
  `context.md`, `preset.json`, `template.docx`, `history.json`). Pokyny,
  jména i postavy tak upravíte i v telefonu v aplikaci cloudu.
- Když se preset změní na jiném zařízení, aplikace ho po návratu do okna
  načte. Pokud jste ho mezitím upravovali i vy, nabídne výběr: načíst verzi
  ze složky, nebo ponechat vaše úpravy.
- API klíče se nesdílejí, na každém počítači je zadáte zvlášť.

### Přepis dílu
1. Vyberte video a původní titulky (.srt nebo .txt).
2. Vyplňte seriál, řadu a díl. Přeložený název můžete nechat prázdný,
   navrhne ho model.
3. Klikněte na **Spustit přepis**. 45minutový díl trvá zhruba 15–30 minut.
4. Po dokončení aplikace ukáže **skutečnou cenu** (z počtu tokenů, které
   vrátilo API) a srovnání s odhadem. Cena se zapíše do záložky **Historie**
   v presetu. U zrušeného přepisu ukáže, kolik se už utratilo.
5. Klikněte na **Otevřít scénář** a ve Wordu aktualizujte obsah
   (Reference → Aktualizovat obsah).

Ffmpeg je součástí aplikace, nic dalšího není třeba instalovat. Během přepisu
musí být počítač připojený k internetu.

## Výběr AI a cena

| AI a model | Co dostane | Odhad za 45minutový díl |
|---|---|---|
| **Gemini 4 Carbon** (doporučeno) | celé video se zvukem + titulky | 7–10 USD |
| Gemini 3.8 Flash | celé video se zvukem + titulky | 1–2 USD (od 1. 1. 2027: 2–4 USD) |
| Gemini 4 Neon | celé video se zvukem + titulky | 5–7 USD |
| Claude Opus 5.5 | snímek každé 2 s + titulky | 5–8 USD |
| Claude Sonnet 5.5 | snímek každé 2 s + titulky | 3–4 USD |
| Claude Haiku 5.5 | snímek každé 2 s + titulky | 0,1–0,2 USD |
| Claude Fable 5.2 | snímek každé 2 s + titulky | 10–16 USD |

Měna se volí v Nastavení → Společné: **USD** nebo **EUR**. Anthropic i Google
účtují v USD, do EUR se přepočítává referenčním kurzem ECB (stahuje se jednou
denně) nebo kurzem, který zadáte sami. V historii se ukládá cena v USD i kurz
z daného dne.

Odhady jsou orientační: závisí na počtu dialogů a na tom, kolik model
přemýšlí. Ceny Claude jsou podle ceníku Anthropic. Ceny Gemini jsou podle
veřejných ceníků k prosinci 2026 a Google je mění, ověřte je na
ai.google.dev/gemini-api/docs/pricing.

**Nejlepší výsledky dává Gemini 4 Carbon**: sleduje celé video se zvukem, ne jen
snímek každé 2 sekundy, takže lépe zachytí akci a slyší, kdo mluví.
**Claude** vidí jen snímky a mluvčího odhaduje z obrazu.

## Jak to funguje

1. **Claude:** z videa se vytáhne snímek každé 2 sekundy a epizoda se rozdělí
   na úseky po 2,5 minuty, které Claude dostane jako časovou osu snímků a titulků.
   **Gemini:** video se nahraje do Googlu (po skončení se smaže) a model ho
   dostává po 5minutových úsecích i se zvukem, spolu s titulky.
2. Model rozdělí úsek na obrazy, ve zvoleném jazyce popíše akci a přeloží
   repliky. Každý další úsek dostane shrnutí děje, seznam postav a konec
   předchozího obrazu, aby navazoval.
3. Nakonec model napíše krátký obsah, řádky Info a sjednotí jména.
4. Text se zapíše do kopie šablony, styly, záhlaví a zápatí zůstanou zachované.

**Omezení:** čísla dnů („day 29“) a označení FLASH/FB nedoplňuje. Pokud v textu
zůstane původní jméno ze seznamu, aplikace na to upozorní. Ukáže i jména
z titulků, která nejsou v seznamu a zůstala beze změny.

## Pro vývojáře

Viz [anglické README](../README.md#for-developers): příkazy, sestavení,
struktura projektu a umístění nastavení.

Překlady vznikly s pomocí AI – opravy od rodilých mluvčích jsou vítány.

## Licence

[MIT](../LICENSE)
