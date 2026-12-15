# Brief: Livlig testversion, runde 2 (sb-livlig2)

Dato: 2026-12-15 · Ejer: Agent Boss · Status: plan, intet bygget

Udgangspunkt: `dashboard/testversion/livlig.html` (runde 1). Det rigtige dashboard `dashboard/index.html` røres IKKE.
Byggeagenten kopierer livlig.html til `/tmp/sandkasse/sb-livlig2/foer.html` og bygger `/tmp/sandkasse/sb-livlig2/efter.html`. Alt arbejde sker i `/tmp/sandkasse/sb-livlig2/`.
Allerede lavet i runde 1 (gentag ikke): TEST-bånd og skriveværn, flow-linjer, glød + ubestemt stribe på arbejdende kort, avatarer med ikon/farve, live-strøm, ping ved ændring, kontrolrums-hoved med ur, prikgitter, beskedbane, bløde faneskift, demo-simulator.

## 1. Uddeling og modelvalg

| Hvem | Virksomhed | Bidrager med | Model | Hvorfor |
|---|---|---|---|---|
| Agent Boss | Boss | Denne brief; dom til sidst | Opus | Planlægning og Sandkasse-dom (boss-modelvalg) |
| AR-1 (AI-radar), rådgiver | AI-radar | 3-5 råd: hvad gode live-/agent-dashboards gør (presence, aktivitetsstrøm, "agent arbejder"-mønstre). Mærk hvert råd BEKRÆFTET/UDLEDT (news-researcher-v2). Fil: `raad-ar1.md` | Sonnet | Almindelig research; AR-1's kildekritik er netop det, vi mangler |
| Jobkontrol (Jobsøgning), rådgiver | Jobsøgning | Gennemlæser alle nye danske tekster (Boss' taleboble, fejl-panelet, knapper) med sin humanizer-skill: kort, menneskeligt, ingen AI-floskler. Fil: `raad-tekst.md` | Sonnet | Har humanizer i sine skills; tekst er almindeligt arbejde |
| Overvågning (Boss' stab) | Boss | 3 råd til fejl-boksen: hvordan E1-E4 sorteres og vises, og at E3/E4-notifikation ikke må afhænge af "læst" | Sonnet | Ejer agentboss-overvaagning og alvorsgraderne |
| arbejder-sonnet (bygger) | – | Bygger efter.html efter denne brief + rådene. Bruger ponytail. Skriver `byggenoter.md` | Sonnet | Kode i én fil efter klar plan |
| sandkasse (tester) | Boss' stab | Kører testplanen (afsnit 5); scripts køres af arbejder-haiku, rettelser i scripts af arbejder-sonnet | Haiku / Sonnet | Rutine: køre faste scripts og samle tal |
| opus-raadgiver | – | Kun hvis byggeren sidder fast mere end 2 forsøg | Opus | Eskalering (boss-modelvalg) |
| arbejder-haiku | – | Logger hvert modelvalg + begrundelse i dashboardet (boss-dashboard) | Haiku | Rutine |

Ærligt: rådgiverne skriver kun råd (boss-tvaergaaende). De bygger og tester intet. Grænsen er højst 2 vejledninger på tværs pr. runde, så kun AR-1 og Jobkontrol bruges fra andre virksomheder. Juridisk, Buzz og EA-1 bruges ikke (intet relevant at bidrage med; EA-1 er desuden slået fra).
"ah-udvikling" fra AI-handel findes ikke i `agents/registry.json` eller noget sted i repoet. Den bruges derfor ikke; arbejder-sonnet + ponytail dækker kodemønstrene. Findes den hos Mads et andet sted, skal den først registreres (boss-registrering).
Ingen persondata deles; rådgiverne ser kun demodata og stub-data.

## 2. Ti forbedringer: mere virtuel og livlig

Fælles regler: kun `transform`/`opacity` animeres. Hver ny animation får en linje i den samlede `@media (prefers-reduced-motion:reduce)`-blok (bevægelse væk, status bevares som farve/tekst). Farver kun fra CSS-variablerne. Ingen eksterne filer, ingen emojis. Mobil 390 px: intet vandret scroll. TEST-reglerne gælder uændret (ingen db-skrivning, ingen mcp, ingen notifikationer/badge). Filen må vokse højst ca. 30 KB.

1. **Dagens manuskript (demo-simulator 2.0)**
   Ser: i demotilstand spiller en sammenhængende "arbejdsdag": Boss uddeler en opgave → agenten går trin 1/3, 2/3, 3/3 → færdig → efterevaluering → nyt forslag; ind imellem en vejledning på tværs og en advarsel/fejl (E1-E3). En lille knap "1x / 4x" i båndet skruer tempoet op.
   Hvorfor: i dag skifter simulatoren tilfældigt én status, så det føles som støj, ikke arbejde. Fejl-boksen kan ikke vises uden fejl i demo.
   Accept: inden for 60 s ved 4x ses mindst 1 uddeling, 3 trin-skift, 1 "færdig", 1 vejledning og 1 advarsel/fejl i loggen. Kører aldrig, når der er rigtige data.

2. **Opgave-kurer**
   Ser: når Boss uddeler (besked/manuskript med status `startet`), glider en lille kuvert-ikon fra Boss-kortet ned langs linjerne til agentens kort (ca. 900 ms, én gang); kortet "griber" den med et kort ping.
   Hvorfor: runde 1's flow-linjer viser konstant strøm; kureren viser det konkrete øjeblik, hvor Boss sender en opgave.
   Accept: ét `.kurer`-element pr. uddeling, fjernet fra DOM efter animationen (0 tilbage efter 2 s). Ved reduce: ingen kurer, kun ping.

3. **Samarbejdsbue på tværs**
   Ser: når en logline har `niveau: "vejledning"`, tegnes en stiplet bue (SVG oven på pyramiden) mellem de to agenter i hver sin virksomhed, med etiket "AR-1 vejleder Jobkontrol". Den står i 8 s og fader ud.
   Hvorfor: Mads har bedt om, at agenter bruger hinanden på tværs; det skal kunne ses.
   Accept: buen forbinder de rigtige to kort (endepunkter inden for 12 px af kortenes kant) på pc; på mobil (lodret liste) vises i stedet et lille mærke "Vejleder X" på begge kort. Bue-SVG har `aria-hidden`, etiketten står også i live-strømmen.

4. **Rigtig fremskridtsring**
   Ser: når `trin` er "N af M", får avataren en ring, der fyldes N/M (SVG `stroke-dashoffset` sat statisk, overgang via `transform`-rotation af en maske eller kun ved skift). Uden trin: runde 1's ubestemte stribe som i dag.
   Hvorfor: "arbejder" fortæller ikke, hvor langt agenten er.
   Accept: ring-andel = N/M ±2 %. Teksten "trin 2 af 5" står stadig (ikke kun farve).

5. **Boss' taleboble**
   Ser: på Boss-kortet en lille boble i jeg-form ud fra seneste hændelse: "Jeg har sendt AR-1 i gang med nyhederne", "Jobkontrol er færdig. Jeg læser evalueringen." Skifter højst hvert 10. s; tekster gennemlæst af Jobkontrol/humanizer.
   Hvorfor: Boss bliver en person, der leder, ikke bare et kort.
   Accept: boblen ændrer tekst ved ny hændelse; ≥ 6 skabeloner; ingen tekst over 80 tegn; kontrast ≥ 4,5:1 i lys og mørk; ikke en live-region (strømmen er allerede `role=status`).

6. **Hvile og opvågning**
   Ser: agenter uden aktivitet i over 2 timer står dæmpet (opacity .72) med teksten "Hviler · næste gang <plan>". Når en hvilende agent går i gang, "vågner" kortet med en kort strækning (scale .97→1, 300 ms).
   Hvorfor: kontoret føles som et sted med rytme; tydelig forskel på klar, hviler og arbejder.
   Accept: korrekt antal hvilende kort ud fra `sidstAktiv`; teksten står på kortet (ikke kun dæmpning); dæmpet tekst holder stadig ≥ 4,5:1.

7. **Færdig-fejring**
   Ser: når en agent går fra arbejder til klar (eller et forslag godkendes i TEST-toasten), et lille flueben-stempel "Færdig" og 6 små prikker, der spreder sig og fader (600 ms, én gang).
   Hvorfor: afsluttet arbejde skal mærkes, ikke bare forsvinde.
   Accept: præcis én fejring pr. overgang; elementerne fjernes bagefter; ved reduce kun stemplet uden prikker.

8. **Rullende tal**
   Ser: tallene i de fire overbliks-kort ruller som et kilometertæller-hjul op/ned (translateY af cifre, 350 ms), når de ændres, i stedet for at hoppe.
   Hvorfor: tal, der bevæger sig, viser at noget lige skete og i hvilken retning.
   Accept: rul kun ved ændret værdi; slutværdi korrekt; `aria-label` på kortet har det rigtige tal; ved reduce skift uden rul.

9. **Dagens puls (24-timers tidslinje)**
   Ser: en tynd tidslinje under live-strømmen med en prik for hver hændelse i dag (farve efter niveau), en "nu"-nål, der flytter sig, og hule markører for dagens planlagte kørsler (fra `plan`-teksten, hvor klokkeslæt kan læses). Tryk/hover på en prik viser hændelsen.
   Hvorfor: Mads ser dagens rytme på ét blik: hvad er sket, hvad kommer.
   Accept: antal prikker = antal logliner i dag; nålens position = klokkeslæt ±1 %; prikker er knapper ≥ 44 px trykflade på mobil (usynlig udvidet flade); intet vandret scroll ved 390 px.

10. **Kontrolrums-skærm**
    Ser: knappen "Kontrolrum" (og tasten K, ikke når man skriver i et felt) skjuler sidepanel og lister og viser pyramide, live-strøm og dagens puls i fuld skærm som en vægskærm. Escape går tilbage.
    Hvorfor: den "virtuelle" følelse: Mads kan lade agenterne arbejde på skærmen og bare kigge med.
    Accept: K og knap åbner, Escape lukker; tilstand gemmes ikke i db; fokus vender tilbage til knappen; 1-5 og eksisterende genveje virker stadig; på mobil bliver det en lodret fuldskærmsvisning uden vandret scroll.

## 3. Fejl-boksen (særskilt opgave, ikke en af de ti)

Problem i dag: kortet "fejl og advarsler i 7 dage" tæller `recentWarn()` (alle fejl/advarsler de sidste 7 dage) og fører bare til fanen Log. Tallet står derfor stille i en uge, uanset hvad Mads gør.

Ny adfærd i TEST:
- **Klik på fejl-kortet** (nu en `button` med `data-errs`, ikke `data-go="log"`) åbner inspektør-panelet `#insp` med klassen `errs` og en liste `#errlist`.
- **Hver række** (`.errrow`): avatar + agentnavn, tid ("for 2 t siden", fuld dato i `title`), tekst, alvorsgrad som mærke (E1-E4; uden `alvor` vises "Fejl"/"Advarsel"). Sortering: alvor højest først, derefter nyeste.
- **Knap pr. række:** flueben-knap "Markér som læst" (`button[data-laest="<id>"]`, ≥ 44×44 px, `aria-label="Markér som læst: <agent>, <tid>"`).
- **"Markér alle som læst"** (`#errall`) øverst; kun synlig, når der er ulæste.
- **Fortryd:** efter hver markering vises den eksisterende `toast(tekst, undo)` med Fortryd (6 s). Desuden kan hver række under "Læste" markeres som ulæst igen (`button[data-ulaest="<id>"]`).
- **Læste:** samles under en sammenfoldet `<details id="errread"><summary>Læste (n)</summary>`. Rækkerne der er nedtonede (stadig ≥ 4,5:1).
- **Kortet:** tæller kun ulæste: "N ulæste fejl og advarsler". Ved 0: grønt ikon (flueben, `--ok`) og "0 ulæste · alt er læst". Sidepanelets `#cntL` tæller også kun ulæste fejl. Runde 1's rullende tal (pkt. 8) og ping bruges ved ændring.
- **Tom liste:** "Ingen fejl eller advarsler de sidste 7 dage." med flueben.
- **Lagring i TEST:** `localStorage` nøgle `agentboss-test-laest` = JSON `{ "<logId>": <laestTid ms> }`. Ingen db-kald. Ukendte/gamle id'er (ældre end 7 dage) ryddes ved indlæsning.
- **Live:** nye fejl, der kommer ind, mens panelet er åbent, dukker op øverst (samme mønster som `if(selAgent) openAgent(...)` ved snapshot). Escape og `#iclose` lukker som i dag. Linket "Se hele loggen" fører til fanen Log.
- **Sikkerhed (Overvågningens råd):** "læst" ændrer intet ved E3/E4-alarmen eller loggen; det skjuler kun fra tælleren.

Plan til det rigtige dashboard senere (beskrevet, IKKE bygget):
- Felter på `log/<id>`: `laest: true` og `laestTid: <ms>`. Fortryd: `laest: false`, `laestTid: null`. Skrives med `db.doc('log/'+id).update({...})`.
- "Alle": én `update` pr. ulæst id (få linjer; ingen batch nødvendig).
- Tælleren bruger `!l.laest`. Agenter skriver aldrig `laest` (tilføjes til boss-dashboard-skillen).
- Kræver Mads' ja + PR, og en linje i boss-dashboard om de nye felter.

## 4. Sandkasse-mål (fastlagt FØR test)

1. **Fejl-flow virker** på pc-lys 1280 og mobil-mørk 390: klik kort → panel åbner med alle ulæste; markér én → tæller falder med 1; Fortryd → tæller tilbage; "Markér alle" → kort viser "0 ulæste" og grønt; genindlæs → stadig 0 (localStorage); "Markér som ulæst" → 1 igen. 0 db-skrivninger.
2. **Intet går i stykker:** `dashboard-test.js` giver samme tal i FØR og EFTER for alle tre testtilfælde, `skjultMenSynlig` tom, og 0 nye konsolfejl/pageerror.
3. **Alle 10 forbedringer synlige:** hver har sit selector-/hændelsestjek (afsnit 5) og ses på skærmbilleder eller gif i demo ved 4x.
4. **Rolig bevægelse:** flow/striber/kurer hopper højst 100 ms ved nye snapshots (`currentTime` før/efter), 0 lange opgaver > 50 ms, layout-shift < 0,05.
5. **Reduceret bevægelse:** med `reducedMotion:'reduce'` 0 kørende uendelige animationer og 0 kurer/prik-fejringer; status står stadig som tekst/farve. Kontrast ≥ 4,5:1 på alle nye tekster i begge temaer.

Dom: bedre = alle 5 bestået. Værre = mål 1 eller 2 fejler. Uændret = alt består, men forbedringerne kan ikke ses på billederne.

## 5. Testplan (sandkassen)

Filer i `/tmp/sandkasse/sb-livlig2/`: `foer.html` (= livlig.html), `efter.html`, `stub2.js`, `dashboard-test2.js`, `maal2.js`, `resultat.json`, skærmbilleder og gif. Intet skrives i repoet.

- **stub2.js:** `require('/home/claude/Agent-Boss/scripts/sandkasse/stub.js')`, kopiér `data` og tilføj i `log`: én `fejl` E3 (1 t siden), én `advarsel` E2 (5 t), én `fejl` uden alvor (2 dage), én `fejl` E4 ældre end 7 dage (må IKKE tælle), én `vejledning` (ar-1 → vg-juridisk), og ret `ar-1` til `trin: 'trin 2 af 5'`. Byg `stub`-strengen på samme måde, men med en hjælper `window.__push(c, doc)`, der kalder onSnapshot-callbacken igen (til snapshot-test).
- **dashboard-test2.js:** kopi af `scripts/sandkasse/dashboard-test.js`, der læser `./stub2` i stedet for `./stub`. Kør `node dashboard-test2.js foer.html efter.html` → mål 2.
- **maal2.js** (Playwright, pc-lys 1280 og mobil-mørk 390, spion på `doc().set/update/delete`, `use('mcp')`, `callTool`, `notification.show` som i runde 1):
  1. Fejl-flow: læs kort-tal (forvent 3) → klik `[data-errs]` → `#insp.on.errs` og 3 `.errrow` → klik første `[data-laest]` → kort 2 → klik toastens Fortryd → 3 → `#errall` → kort indeholder "0 ulæste" og har ok-klasse → `#errread summary` viser "Læste (3)" → genindlæs → stadig 0 → åbn, fold Læste ud, `[data-ulaest]` → 1. Tjek `localStorage['agentboss-test-laest']`, Escape lukker, `#cntL` følger med. Spion = 0.
  2. Forbedringer: (1) start uden stub, tryk 4x, vent 60 s, tæl hændelsestyper i loggen; (2) `__push` en besked `startet` → `.kurer` findes, 0 tilbage efter 2 s; (3) `.bue` eller vejleder-mærke findes; (4) ringens andel for ar-1 = 0,4 ±0,02; (5) Boss-boblens tekst skifter efter en ny hændelse; (6) sæt `sidstAktiv` 3 t tilbage via `__push` → "Hviler" på kortet; (7) `__push` ar-1 → klar → én fejring; (8) `__push` et nyt forslag → tallet ruller og slutter på rette værdi; (9) antal pulsprikker = logliner i dag, nålens left ±1 %; (10) tast K → fuldskærm, Escape → tilbage, tast 1 virker.
  3. Ro: `PerformanceObserver` longtask + layout-shift; 5× `__push`; `currentTime`-hop på flow/striber ≤ 100 ms.
  4. Reduce: åbn med `reducedMotion:'reduce'`, gentag 2.2 og 2.7: 0 uendelige animationer, ingen `.kurer`, ingen fejringsprikker; "Arbejder" og "trin 2 af 5" står som tekst.
  5. Kontrast: nye tekster (boble, fejl-rækker, "0 ulæste", "Hviler", puls-tooltip) ≥ 4,5:1 i lys og mørk. Intet vandret scroll ved 390 (`scrollWidth <= innerWidth`).
  6. Netværk: ingen forespørgsler ud over `file://`. Filstørrelse: efter ≤ foer + 30 KB.
- **Leverance:** `resultat.json` (bestået/fejlet pr. mål + tal), skærmbilleder FØR/EFTER i begge størrelser, ét billede af fejl-panelet på mobil, ét med "0 ulæste", og en gif af demo ved 4x. Boss (Opus) dømmer og skriver resultat + forslag i dashboardet (boss-dashboard). Først efter Mads' ja kopieres efter.html til `dashboard/testversion/livlig.html` via PR.
