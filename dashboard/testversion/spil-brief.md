# Brief: sb-spil – "endnu mere livlig og lidt mere spilagtig" (TESTVERSION)

Udgangspunkt: kopi af `dashboard/index.html` (runde 2 + Fnug) -> `/tmp/sandkasse/sb-spil/index.html` med `const TEST=true` (banneret findes).
Regler: ingen nye db-felter; alt beregnes i browseren ud fra `agenter`, `log`, `evalueringer`, `forslag`, `sandkasse`. Lyd altid slukket som standard (valg gemmes kun i localStorage). `prefers-reduced-motion` = ingen partikler/hop, kun farveskift. Mobil 390px uden vandret scroll. Kontrast WCAG AA (4,5:1 tekst). Ingen nye CDN'er ud over three.js, som Fnug allerede bruger. Simpleste løsning, der virker (ponytail).

## Skills til opgaven (ingen nye installeres)
ui-ux-pro-max + apple-design (udseende, kontrast, mobil), prototype (hurtig skitse af kontoret først), webapp-testing (Playwright), ponytail (kode), humanizer (tekster på badges/kvest).

## Spil-formel (fælles, så alt kan efterprøves)
- XP pr. agent = 10 pr. `log`-post med status færdig/ok + 25 pr. `evalueringer`-post + 50 pr. `sandkasse`-dom "bedre" + 100 pr. `forslag` godkendt. Minus 0 for fejl (ingen straf).
- Niveau = floor(sqrt(XP/50)) + 1. Formlen står i én funktion `xpFor(agentId, data)`.

## Forbedringer (8-10)
1. **XP og niveau pr. agent** – Mads ser en lille XP-bjælke og "Niv. 3" på hvert agentkort. Accept: for stub-data giver `xpFor` præcis de forventede tal i en tabeltest (5 agenter), og bjælken viser samme procent (±1 %).
2. **Præstationer/badges** – 6 badges (fx "Første opgave", "10 i træk uden fejl", "Bestod Sandkassen", "Godkendt af Mads", "Morgenfugl" (kørte før 7), "Comeback" (ok efter fejl)). Mads ser ikoner på agentens side; låste er grå. Accept: hvert badge har en ren funktion; stub med kendte data låser præcis de forventede op (6/6 korrekte).
3. **Ugens kvest fra Boss** – kort øverst: "Ugens kvest: 0 E3/E4-fejl og 3 færdige evalueringer" med fremdrift 2/3. Kvesten vælges ud fra ugenummer fra en fast liste (ingen db). Accept: samme uge giver samme kvest; fremdrift matcher stub-tal; kortet fylder højst 120px på 390px.
4. **Isometrisk kontor** – lille "kontor"-visning: hver virksomhed er et rum, hver agent en figur (CSS/SVG, ingen ny lib). Arbejder = figuren går ved skrivebordet; fejl = rød boble; slået fra = sover (Zzz). Accept: antal figurer = antal agenter i `agenter`; tilstand matcher status 100 %; klik på figur åbner agenten; under 16 ms pr. frame (≥55 fps) på pc.
5. **Streaks** – "7 dage i træk uden fejl" pr. agent, ud fra `log`. Accept: streak beregnes korrekt for 4 stub-scenarier (ingen log, afbrudt, ubrudt, i dag fejl).
6. **Leaderboard** – "Ugens mest flittige": top 5 efter XP denne uge, med Fnug som "dommer". Accept: sortering korrekt; slåede-fra agenter vises nederst med "på pause", ikke som tabere.
7. **Fnug reagerer på hændelser** – Fnug hopper ved nyt niveau/badge, bliver blå og stille ved E3/E4, vinker når et forslag venter på Mads. Accept: 3 hændelser udløser 3 forskellige tilstande (målbart via `data-fnug-state`); ingen hop ved reduced-motion.
8. **Lyde, der kan slås til** – små lyde lavet med WebAudio (ingen lydfiler): "pling" ved badge, "dun-dun" ved fejl. Knap "Lyd: fra" i topbjælken. Accept: ingen `AudioContext` oprettes før Mads klikker "Lyd: til"; valget huskes efter genindlæsning.
9. **Fejring ved niveau-op** – kort konfetti (egen canvas, ca. 40 linjer, ingen lib) + toast "EA-1 nåede niveau 4". Accept: konfetti stopper efter ≤1,5 s; vises én gang pr. niveau (husket i localStorage); slås fra ved reduced-motion.
10. **Godkend-knappen som "boss-kamp"** – forslag vises som et kort med "Godkend" / "Afvis" og en lille XP-belønning til agenten bag forslaget, når Mads godkender. Accept: samme db_write som i dag (diff viser ingen ændring i skrive-kaldet); kun visningen er ny.

## 5 Sandkasse-mål (skrives før testen)
1. 0 konsolfejl på pc (1280px) og mobil (390px), og ingen vandret scroll på 390px.
2. Spil-tal (XP, niveau, badges, streak, kvest) 100 % korrekte mod stub-data (tabeltest).
3. Reduced-motion: 0 kørende animationer/partikler (tjek `getAnimations().length` + canvas skjult).
4. Lyd: 0 `AudioContext` før klik; tekstkontrast ≥4,5:1 på alle nye elementer.
5. Ingen regression: alle eksisterende tests fra sb-livlig2 består; første tegning højst 10 % langsommere end runde 2.

## Testplan (kort)
1. Kopiér `dashboard/index.html` -> `/tmp/sandkasse/sb-spil/index.html`, sæt `TEST=true`.
2. Genbrug stubben `/tmp/sandkasse/sb-livlig2/stub2.js`; tilføj `stub3.js` med kendte XP-scenarier (ny fil, ingen ændring af stub2).
3. Playwright (webapp-testing) via scripts i `scripts/sandkasse/`; three.js serveres lokalt: `page.route('**/cdn.jsdelivr.net/**three**', ...)` -> `/tmp/three/package`.
4. Kør på 1280px og 390px, med og uden `reducedMotion: 'reduce'`; skærmbilleder af kontor, badges, kvest.
5. Opus (sandkasse) fælder dom: bedre / værre / uændret pr. mål. Kun "bedre" bliver forslag til Mads.

## Uddeling og modelvalg
| Rolle | Hvem | Model | Hvorfor |
|---|---|---|---|
| Skitse af kontor + spil-formel | arbejder-sonnet (prototype, ui-ux-pro-max) | Sonnet | Almindeligt design/kode |
| Kode (punkt 1-10) | arbejder-sonnet (ponytail) | Sonnet | Almindelig kode |
| Badge- og kvesttekster | arbejder-haiku + humanizer | Haiku | Korte tekster, rutine |
| Tests og skærmbilleder | arbejder-haiku (webapp-testing) | Haiku | Fast script, rutine |
| Dom + efterevaluering | sandkasse / opus-raadgiver | Opus | Regel 2 og 3 |

På tværs (boss-tvaergaaende, 2):
- **AI-radar (AR-1) -> Boss**: AR-1 kan levere ugens kvest-idé ("prøv én ny AI-funktion") som tekst i sin rapport; Boss bruger den kun som forslag. Kun læsning.
- **Vielsesguiden -> dashboardet**: Vielsesguidens designvalg (farver/kontrast) bruges som reference, så det samme apple-design-tjek genbruges. Ingen skrivning i det andet repo.
