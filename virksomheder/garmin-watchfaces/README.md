# Garmin Watch Faces (virksomhed under Agent Boss)

AI bygger Garmin watch faces fra idé til færdig fil. Mads bestemmer designet; agenterne gør resten.

## Sådan laves et watch face (altid i denne rækkefølge)
1. **Grill-me** (Designchef, `gw-designer`): skillen `grill-me` udspørger Mads ét spørgsmål ad gangen, til designet er låst. Uden grill-me starter intet byggeri.
2. **Designspec + forhåndsvisning**: svarene skrives i `watchfaces/<navn>/designspec.md` (skabelon i `skabeloner/designspec.md`), og der tegnes en forhåndsvisning (`preview.svg` → billede). Mads siger ja eller retter.
3. **Kode** (Monkey C-udvikler, `gw-udvikler`): projektet kopieres fra `skabeloner/watchface/` og bygges efter specen.
4. **Byg og test** (Tester, `gw-tester`): GitHub-workflowet `garmin-byg` oversætter til hvert ur i manifestet; testeren gennemgår tjeklisten i skillen `gw-test`.
5. **Mads prøver på uret**: .prg-filen lægges på uret via USB (`GARMIN/APPS`).
6. **Butik** (`gw-butik`): kun efter Mads' udtrykkelige ja (Connect IQ Store, gratis eller betalt).
Efterevaluering efter hvert watch face (boss-efterevaluering).

## Hvad kan køre i skyen, og hvad kræver Mads
| Del | Hvor | Status |
|---|---|---|
| Grill-me, designspec, forhåndsvisning, Monkey C-kode | Claude-tråde i skyen | Klar |
| Oversætte koden (Connect IQ SDK) | GitHub Actions (gratis minutter) | Venter på Mads' Garmin-login som GitHub-hemmeligheder (B1–B3) |
| Simulator med skærmbilleder | GitHub Actions senere, eller Mads' pc | Ikke bygget endnu (v2) |
| Prøve på et rigtigt ur | Mads' ur via USB | Mads |
| Udgive i Connect IQ Store | Garmin-udviklerkonto | Kun med Mads' ja |

Claude-trådenes egen container må ikke nå developer.garmin.com (netværksregel), derfor bygger vi i GitHub Actions.

## Blokeringer (Mads' handlinger)
Se `blokeringer.md`.

## Mapper
- `skabeloner/designspec.md` – skabelon til designspec
- `skabeloner/watchface/` – Monkey C-projekt, der bruges som startpunkt
- `watchfaces/<navn>/` – ét watch face pr. mappe (designspec, preview, kode)
