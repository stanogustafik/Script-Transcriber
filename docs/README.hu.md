# Script Transcriber

[English](../README.md) · [Deutsch](README.de.md) · [Slovenčina](README.sk.md) · [Čeština](README.cs.md) · **Magyar** · [Italiano](README.it.md)

Asztali alkalmazás **Windowsra** és **macOS-re**. Egy idegen nyelvű
epizódból (videó + eredeti felirat) **.docx forgatókönyvet** készít az Ön
nyelvén, egy mintasablon szerint: címlap, jelenetlista, rövid tartalom és
jelenetek cselekménnyel és párbeszédekkel (Jelenet, Szereplők, Info,
Cselekmény, SZEREPLŐ, Párbeszéd, VÉGE stílusok). A szereplők nevét egy lista
alapján módosítja (pl. John → János).

Az alkalmazás és a forgatókönyv lehet **angol, német, szlovák, cseh, magyar
vagy olasz** nyelvű. Minden presetnek van **eredeti nyelve** és
**forgatókönyv-nyelve**: ha eltérnek (pl. angol → magyar), az alkalmazás átírja
és lefordítja az epizódot; ha azonosak (pl. magyar → magyar), csak átírja –
a párbeszéd szó szerint marad.

## Felhasználóknak

### Windows
1. Töltse le a [`downloads/ScriptTranscriber.exe`](../downloads/) fájlt, és indítsa el dupla kattintással.
2. Ha a Windows azt írja, hogy „A Windows megvédte a számítógépet”, kattintson a
   **További információ → Futtatás mindenképp** lehetőségre. Az alkalmazás nincs
   digitálisan aláírva, ezért jelenik meg a figyelmeztetés.

### Mac (Apple Silicon – M1 és újabb)
1. Töltse le a [`downloads/ScriptTranscriber-mac.zip`](../downloads/) fájlt,
   csomagolja ki, és helyezze a **Script Transcriber** alkalmazást az Alkalmazások mappába.
2. Első indításkor: **jobb kattintás az alkalmazáson → Megnyitás → Megnyitás**.
   Ha így sem nyílik meg: Rendszerbeállítások → Adatvédelem és biztonság →
   **Megnyitás mindenképp**.

### Első indítás
- Válassza ki az **alkalmazás nyelvét** (jobb felül). **Az eredeti nyelve** és
  **a forgatókönyv nyelve** presetenként állítható be – létrehozáskor vagy
  később Az epizód adatai részen. Az alkalmazás jelzi, hogy csak átirat vagy
  fordítás is készül.
- A **Beállítások → Közös** részen adja meg az **API-kulcsot**. Csak ezen
  a számítógépen tárolódik.
  - **Claude** (Anthropic): console.anthropic.com → API Keys.
  - **Gemini** (Google): aistudio.google.com → Get API key (a projekten
    engedélyezni kell a számlázást).
- Az ablak tetején található a **preset**: egy sorozat beállításai. A **⋯**
  gombbal új presetet hozhat létre, másolatot készíthet (pl. a következő
  évadhoz), átnevezheti, törölheti, fájlba exportálhatja vagy importálhatja.
- Töltse ki a preset füleit:
  - **A sorozat utasításai**: általános szabályok csak erre a sorozatra, pl.
    hogyan alakítsuk a családneveket, mikor fordítsuk le a helyneveket,
    tegezés és magázás.
  - **Szereplők nevei**: konkrét névváltoztatások (John → János). Elsőbbséget
    élveznek a sorozat utasításaival szemben.
  - **Szereplők**: hogyan néznek ki a szereplők („Tamás – magas fiú szürke
    sapkában”). Ez javít a legtöbbet azon, hogy ki melyik mondatot kapja.
- A **Beállítások → MI a presethez** részen válassza ki az MI-t, a modellt és
  az alaposságot. Minden sorozat más modellt használhat.
- Az **általános utasítások** („forgatókönyvíró vagy…”, jelenetekre bontás,
  cselekmény és párbeszéd írása) minden sorozatra közösek, nyelvenként egy
  változatban: Beállítások → Közös → Szerkesztés.
- Minden automatikusan mentődik.

### Presetek PC-n és Macen
A Beállítások → Közös → **A presetek mappája** részen válasszon egy mappát
a OneDrive-ban, iCloud Drive-ban, Google Drive-ban vagy Dropboxban –
mindkét gépen ugyanazt. Az alkalmazás felajánlja a meglévő presetek másolását.

- Minden preset egy mappa egyszerű fájlokkal (`series_prompt.md`,
  `names.txt`, `context.md`, `preset.json`, `template.docx`, `history.json`),
  így az utasításokat, neveket és szereplőket telefonon is szerkesztheti.
- Ha egy preset egy másik eszközön megváltozik, az alkalmazás az ablakba
  visszatérve újratölti. Ha közben Ön is módosította, választhat: betölti
  a mappában lévő változatot, vagy megtartja a saját módosításait.
- Az API-kulcsok nem kerülnek megosztásra; minden gépen külön adja meg őket.

### Egy epizód átírása
1. Válassza ki a videót és az eredeti feliratot (.srt vagy .txt).
2. Adja meg a sorozatot, az évadot és a részt. A lefordított címet üresen
   hagyhatja – a modell javasol egyet.
3. Kattintson az **Átirat indítása** gombra. Egy 45 perces rész körülbelül
   15–30 percig tart.
4. A végén az alkalmazás megmutatja a **tényleges költséget** (az API által
   visszaadott tokenek alapján) a becslés mellett. A költség a preset
   **Előzmények** fülére is bekerül. Megszakításkor látja, mennyit költött eddig.
5. Kattintson a **Forgatókönyv megnyitása** gombra, és Wordben frissítse
   a tartalomjegyzéket (Hivatkozás → Tábla frissítése).

Az ffmpeg az alkalmazás része, mást nem kell telepíteni. Az átirat alatt
a számítógépnek csatlakoznia kell az internethez.

## MI-választás és költség

| MI és modell | Mit kap | Becslés egy 45 perces részre |
|---|---|---|
| **Gemini 4 Carbon** (ajánlott) | a teljes videó hanggal + felirat | 7–10 USD |
| Gemini 3.8 Flash | a teljes videó hanggal + felirat | 1–2 USD (2027. 1. 1-től: 2–4 USD) |
| Gemini 4 Neon | a teljes videó hanggal + felirat | 5–7 USD |
| Claude Opus 5.5 | 2 másodpercenként egy képkocka + felirat | 5–8 USD |
| Claude Sonnet 5.5 | 2 másodpercenként egy képkocka + felirat | 3–4 USD |
| Claude Haiku 5.5 | 2 másodpercenként egy képkocka + felirat | 0,1–0,2 USD |
| Claude Fable 5.2 | 2 másodpercenként egy képkocka + felirat | 10–16 USD |

A pénznemet a Beállítások → Közös részen választhatja: **USD** vagy **EUR**.
Az Anthropic és a Google USD-ben számláz; EUR esetén az EKB referencia-
árfolyama (naponta egyszer töltődik le) vagy egy saját árfolyam kerül
alkalmazásra. Az előzmények a költséget USD-ben és az aznapi árfolyammal tárolják.

A becslések tájékoztató jellegűek: a párbeszédek mennyiségétől és attól
függnek, mennyit gondolkodik a modell. A Claude árai az Anthropic árlistája
szerintiek. A Gemini árai a Google nyilvános árlistái szerintiek, 2026.
decemberi állapot – a Google módosítja őket, ellenőrizze:
ai.google.dev/gemini-api/docs/pricing.

**A legjobb eredményt a Gemini 4 Carbon adja**: a teljes videót hanggal együtt
nézi, nem csak 2 másodpercenként egy képkockát, így jobban követi a
cselekményt, és hallja, ki beszél. **A Claude** csak képkockákat lát, és a
képből következtet a beszélőre.

## Hogyan működik

1. **Claude:** 2 másodpercenként kivesz egy képkockát, és az epizódot
   2,5 perces szakaszokra bontja, amelyeket Claude képkockák és feliratok
   idővonalaként kap meg.
   **Gemini:** a videó feltöltődik a Google-hoz (utána törlődik), és a modell
   5 perces szakaszokban, hanggal és felirattal együtt kapja meg.
2. A modell jelenetekre bontja a szakaszt, a választott nyelven leírja
   a cselekményt, és lefordítja a párbeszédet. Minden következő szakasz
   megkapja a történet összefoglalóját, a szereplők listáját és az előző
   jelenet végét.
3. Végül a modell megírja a rövid tartalmat és az Info sorokat, és egységesíti a neveket.
4. A szöveg a sablon egy másolatába kerül; a stílusok, élőfejek és élőlábak megmaradnak.

**Korlátok:** a napok számát („day 29”) és a FLASH/FB jelöléseket nem tölti ki.
Ha a listából egy eredeti név a szövegben marad, az alkalmazás figyelmeztet.
A feliratokban szereplő, de a listában nem szereplő és változatlanul maradt
neveket is megmutatja.

## Fejlesztőknek

Lásd az [angol README-t](../README.md#for-developers): parancsok, build,
a projekt felépítése és a beállítások helye.

A fordítások MI segítségével készültek – anyanyelvi javításokat szívesen fogadunk.

## Licenc

[MIT](../LICENSE)
