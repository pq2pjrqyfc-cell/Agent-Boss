---
name: gw-proces
description: "Arbejdsgangen for virksomheden Garmin Watch Faces: fra grill-me til færdig .prg-fil. Brug altid, når et nyt watch face skal laves eller et eksisterende ændres."
---

# Garmin Watch Faces – arbejdsgang

Mappe: `virksomheder/garmin-watchfaces/`. Meld status til dashboardet pr. trin (boss-dashboard).

## Trin 1 – Grill-me (altid først, ingen undtagelser)
Indlæs konto-skillen **grill-me** (`anthropic-skills:grill-me`) og udspørg Mads ét spørgsmål ad gangen.
Findes den ikke i sessionen, så følg samme metode: ét spørgsmål ad gangen, giv dit anbefalede svar, stop når alt i designspec-skabelonen er besvaret.
Spørg mindst om (i denne rækkefølge, spring over det, der allerede er svaret):
1. Hvilket ur har Mads selv (model)? Andre ure?
2. Hvem/hvornår: hverdag, træning, pænt?
3. Stil i tre ord + evt. et eksempel/billede han kan lide.
4. Digital, analog eller begge? Sekunder?
5. Hvilke data (højst 4-5): puls, skridt, batteri, dato, vejr, kalorier, Body Battery, notifikationer …
6. Farver (baggrund, hoved, accent) og skrift.
7. Hvad vises i lav-strøm/always-on?
8. Indstillinger brugeren selv må ændre?
9. Hvad er bevidst ude?
Skriv svarene i `watchfaces/<navn>/designspec.md` (skabelon: `skabeloner/designspec.md`). Byg intet før grill-me er afsluttet.

## Trin 2 – Forhåndsvisning
Tegn `watchfaces/<navn>/preview.svg` i urets opløsning (skillen **gw-design**), lav et PNG med Playwright, og vis Mads billedet. Ret, til han siger ja. Sæt "Godkendt af Mads: ja" i specen.

## Trin 3 – Kode
Kopiér `skabeloner/watchface/` til `watchfaces/<navn>/`. Ny UUID i manifest (`python3 -c "import uuid;print(uuid.uuid4().hex)"`), navn i strings.xml, ure i `<iq:products>`. Byg designet efter skillen **gw-monkeyc**. Ponytail: den simpleste kode, der virker.

## Trin 4 – Byg og test
Push til grenen; workflowet `garmin-byg` oversætter til hvert ur. Læs resultatet med `gh api repos/<ejer>/<repo>/actions/runs?branch=<gren>` og jobbets log. Gennemgå tjeklisten i **gw-test**. Fejl → ret og byg igen (højst 5 forsøg, derefter spørg Opus-rådgiveren).

## Trin 5 – Levering
Fortæl Mads, hvor .prg-filen hentes (workflowets artifact "garmin-watchfaces"), og hvordan den lægges på uret: tilslut uret med USB, kopiér filen til `GARMIN/APPS`, frakobl. Vis forhåndsvisningen igen.

## Trin 6 – Butik (kun med Mads' ja)
Udgivelse i Connect IQ Store, pris, tekster og billeder kræver Mads' udtrykkelige ja pr. watch face. Brug fast udviklernøgle (B5). Ingen konti oprettes, og intet betales af en agent.

## Afslut
Efterevaluering (boss-efterevaluering). Notér nye fund i gw-monkeyc eller gw-design som forslag (ikke direkte ændring).

## Ændringslog
- 15-12-2026: oprettet.
