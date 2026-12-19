# Design-brief: "Livligt og virtuelt" dashboard – TESTVERSION (sb-livlig)

Dato: 2026-12-15 · Ejer: Agent Boss · Status: plan, intet bygget

## Fordeling og modelvalg

| Hvem | Gør hvad | Model | Hvorfor |
|---|---|---|---|
| Agent Boss | Skrev denne plan og testplanen; dømmer resultatet til sidst | Opus | Planlægning og Sandkasse-dom er Opus-arbejde (boss-modelvalg) |
| Byggeagent (arbejder-sonnet) | Kopierer `dashboard/index.html` til `/tmp/sandkasse/sb-livlig/foer.html` og bygger `/tmp/sandkasse/sb-livlig/efter.html` efter denne brief | Sonnet | Almindeligt kodearbejde i én fil efter en klar plan; Opus er ikke nødvendig |
| Sandkasse | Kører testplanen (`testplan.md`) på foer/efter og tager skærmbilleder | Haiku kører scripts; Sonnet hvis et script skal rettes | Rutine: køre faste scripts og samle tal |
| Agent Boss | Læser tal og billeder, dømmer bedre/værre/uændret, laver forslag til Mads | Opus | Sandkasse-dom |

Byggeagenten må kun skrive i `/tmp/sandkasse/sb-livlig/`. Intet i repoet, intet i dashboardets db, ingen publicering. Byggeagenten bruger skillen **ponytail** (mindst mulig ændring) og skriver hvert valg ind i en kort `/tmp/sandkasse/sb-livlig/byggenoter.md`.

## (a) Koncept

Dashboardet skal føles som et **levende kontrolrum**: man kan se, at agenterne er "på arbejde".
Når en agent arbejder, eller en opgave er på vej fra Boss til en agent, løber der et lille lys ned gennem pyramidens linjer, og agentens kort gløder svagt.
En **live-strøm** viser de seneste hændelser som en rolig ticker, og hver agent får en **avatar med personlighed** (egen farve og eget ikon).
Bevægelse bruges kun dér, hvor noget faktisk sker. Alt hviler stille, når intet sker, og alt slås fra ved "reducér bevægelse".
Ingen biblioteker, ingen build, ingen nye db-felter: kun CSS og lidt vanilla JS i den samme fil.

## (b) Ændringer (10)

Generelle regler for alle ændringer: animér kun `transform` og `opacity` (den eksisterende `beat` på box-shadow må blive). Højst 1-2 bevægelser pr. agentkort. Alle farver fra de eksisterende CSS-variabler (`--run`, `--ok`, `--warn`, `--bad`, `--accent`), så lys og mørk tilstand virker. Hver ny animation får en linje i én samlet `@media (prefers-reduced-motion:reduce)`-blok nederst i `<style>`.

1. **TESTVERSION-bånd og skriveværn** (se afsnit d). Hvor: øverst i `<main>` (før `<section id="overblik">`) + nyt `const TEST=true` i toppen af `<script>`. Hvorfor: reglen om, at testen intet må starte eller skrive.

2. **Flow-linjer i pyramiden.** Hvad: når en agent arbejder (`stOf(a)==='arbejder'`) eller har en besked med status `startet`/`arbejder` (fra `S.msgs`, felt `til`), får linjerne fra Boss ned til agenten klassen `hot`: `.vline` under Boss, den vandrette `.cos::before`-del, `.col::before`, `.ags`-venstrekanten og `.ag::before` farves `--run`, og en lille lysprik glider nedad (et `::after`-element med `transform:translateY()`, 1,6 s, linear, uendelig). Hvor: `renderOrg()` sætter `hot` på `.col` og `.ag`; CSS ved `.vline`, `.cos::before`, `.col::before`, `.ags`, `.ag::before` (ca. linje 99-129). Hvorfor: Mads kan se, hvor arbejdet foregår, og at Boss sender opgaver ned. Vigtigt: `renderOrg()` genskaber HTML ved hver opdatering, så animationen ellers starter forfra og "hakker". Sæt `style="animation-delay:-${(Date.now()%1600)/1000}s"` på de animerede elementer, så fasen fortsætter glidende.

3. **Arbejdende agentkort gløder og viser fremskridt.** Hvad: `.ag.arbejder` (ny klasse fra `agHTML`) får en svag ring i `--run` (statisk, ikke animeret) og en 3 px "arbejder"-stribe i bunden (indeterminate: en gradient der flyttes med `transform:translateX`, 1,8 s). Teksten `a.nu · a.trin` står som i dag. Hvor: `agHTML()` (ca. linje 439) og ny CSS efter `.ag .sub`. Hvorfor: tydeligt "der sker noget lige nu" uden at læse tekst.

4. **Avatarer med personlighed.** Hvad: hver agent får en fast farve ud fra en simpel hash af `a.id` (hue 0-359, samme metode i lys/mørk, med tekstfarve der giver mindst 4,5:1) og et lille SVG-ikon efter rolle, fundet med nøgleord i `id`/`navn`/`rolle`: mail → kuvert, radar/nyhed → radar, jur → vægt, buzz/økonomi → mønt, job → mappe, sandkasse → kolbe, overvåg → øje, Boss → stjerne/krone. Ukendt → initialer som i dag. Status-prikken (`.ava::after`) bevares uændret. Hvor: ny hjælpefunktion `avaHTML(a,s)` ved `initials` (ca. linje 404), brugt i `bossHTML`, `staffHTML`, `agHTML` og i panelerne, der i dag skriver `initials(...)`. Ikonerne lægges i det eksisterende `IC`-objekt (inline SVG, samme stil: stroke 1.8, ingen emojis). Hvorfor: agenterne bliver "nogen", ikke bare bogstaver, og er lette at kende på mobil.

5. **Live-strøm (ticker).** Hvad: en smal stribe mellem `#att` og `.org`-kortet: rød/grøn "Live"-prik + de 5 nyeste hændelser fra `S.log` og `S.msgs` (status-skift), fx "08:15 · Mailsortering · Sorterede 42 mails". Nye linjer glider ind ovenfra (`translateY(-6px)→0` + `opacity`, 250 ms, kun én gang pr. ny hændelse; hold styr på sete id'er i et `Set`). På pc vises 1 linje ad gangen der skifter hvert 5. sekund, og hele listen ved hover/fokus; på mobil en vandret, rulbar række. Klik åbner fanen Log (`data-go="log"`). Tilgængelighed: én `role="status" aria-atomic="true"`-boks, der kun annoncerer den nyeste hændelse som hel sætning; selve rullelisten er ikke live-region. Pausér skiftet ved hover/fokus og når fanen ikke er synlig (`document.hidden`). Hvor: ny `<div class="card stream" id="stream">` i markup (ca. linje 315) og ny `renderStream()`, kaldt fra `renderAll()` og fra det eksisterende minut-interval. Hvorfor: "følge agenterne i realtid" uden at åbne Log.

6. **Kort blinker én gang ved ændring.** Hvad: når et agentkort skifter `status`, `nu` eller `trin`, eller et tal i `#att` ændres, får elementet klassen `ping` i 700 ms (baggrund via et `::before` med `opacity` 0→0,25→0 i `--accent`). Hvor: et `Map` med forrige værdier i `renderOrg()`/`renderTop()`. Hvorfor: øjet fanger, hvad der lige er sket, uden lyd og uden at flytte noget.

7. **Kontrolrums-hoved.** Hvad: under hilsenen i `.top` på Overblik vises en lille statuslinje: et digitalt ur (tt:mm, opdateres i det eksisterende `setInterval`), "N agenter i arbejde", og "Boss: næste runde …" (fra `boss.nu`/`boss.plan`). Live-prikken i sidepanelet (`#ldot`) får en kort ring-puls hver gang en snapshot kommer ind (i `sub()`), i stedet for at lyse konstant. Hvor: `renderTop()` (ca. linje 413) og `live()`/`sub()` (ca. linje 759-760). Hvorfor: følelsen af et kontrolrum, der er tændt og opdateres.

8. **Virtuelt kontor-baggrund i pyramiden.** Hvad: `.org`-kortet får et statisk, meget svagt prikgitter (`radial-gradient` i `--sep`, 18 px), og den eksisterende trekant (`.pyr::before`) beholdes. Ingen animation. Hvor: CSS for `.org` (ca. linje 89). Hvorfor: rummet føles som et "gulv", agenterne står på, uden at koste ydelse.

9. **Beskedens rejse.** Hvad: status-pillen (`.mst`) i "Dine beskeder" og i samtalen (`bubbles()`) erstattes visuelt af en lille 4-trins-bane: Sendt → Starter → Arbejder → Svaret, hvor nuværende trin er fremhævet og "Arbejder" har den samme glidende stribe som pkt. 3. Teksten fra `MST` står stadig som tekst (skærmlæser og ingen farve-alene-information). Fejl vises som i dag. Hvor: `msgHTML()` (ca. linje 499) og `bubbles()` (ca. linje 480). Hvorfor: Mads kan se, hvor langt hans opgave er kommet.

10. **Bløde overgange.** Hvad: fanerne fader ind (`opacity` 0→1 + `translateY(4px)→0`, 180 ms, `cubic-bezier(0.32,0.72,0,1)` fra apple-design) i `show()`; nye kort i lister (forslag, log) får samme indgang, men kun første gang de vises (ikke ved hver snapshot). Hvor: `show()` (ca. linje 723) og CSS. Hvorfor: siden føles levende og glidende i stedet for at "klikke".

Rækkefølge for byggeagenten: 1 → 2 → 3 → 4 → 5 → resten. Stop og meld til Boss, hvis en ændring kræver at røre noget fra listen nedenfor.

## (c) Må IKKE ændres

- **Db:** samlingerne `virksomheder`, `agenter`, `log`, `forslag`, `evalueringer`, `sandkasse`, `beskeder` og alle deres feltnavne. Ingen nye samlinger eller felter. Alle forespørgsler (`orderBy`/`limit`) som i dag.
- **Funktioner og adfærd:** beskedfeltet (`#msg`, `#send`, `sendTo`, `send`, `buildPrompt`, `autosize`), samtalen (`#conv`, `#convbtn`, `renderConv`), virksomhedssiden i sidepanelet (`openCompany`, `renderCompany`, `#cmsg`, `coSend`), agentdetaljer (`openAgent`, `#insp`, `#iclose`), Godkend/Afvis + Fortryd (`answer`, `data-act`), model-låsen (`setLock`, `data-lock`), diktering (`micClick`, `claude.use('dictation')`), desktop-notifikationer og dock-badge (`notify`, `claude.use('desktop')`), træk-og-slip af virksomheder, tastaturgenveje 1-5 og Escape, hash-routing og `localStorage`-fane.
- **Hooks som testen bruger:** `#org .bossn`, `.con`, `.ag`, `.staff`, `#msg`, `#conv`, `#convbtn`, `.bub`, `#insp.on`, `.coag`, `#cmsg`, `#iclose`, `[data-pick]`, `[data-co-open]`, `[data-info]`. Klasser må tilføjes, ikke fjernes eller omdøbes.
- **Tekster og sprog:** dansk, samme ordlyd på knapper og etiketter. Ingen emojis som ikoner.
- **Ingen eksterne filer:** ingen CDN, ingen Google Fonts (Inter-forslaget fra søgningen er fravalgt), ingen GSAP. Filen må højst vokse ca. 25 KB.

## (d) TESTVERSION-regel

1. `const TEST=true` øverst i scriptet. Alt nedenfor styres af det ene flag, så det rigtige dashboard senere kun skal have flaget fjernet + båndet slettet.
2. **Bånd:** en tydelig, fast stribe øverst (sticky, `z-index` over indhold, under sidepanelet på mobil): "Testversion – her kan du se det nye udseende. Intet bliver sendt eller gemt." Farve `--warn-soft` baggrund, `--warn` tekst (tjek 4,5:1 i begge temaer). Den skal kunne ses på pc og mobil og må ikke kunne lukkes. `document.title` får "Testversion – " foran.
3. **Ingen agenter startes:** i TEST kaldes `claude.use('mcp')` aldrig, og `create_trigger` kan ikke nås.
4. **Ingen skrivning i db:** lige efter `db=await claude.use('db')` pakkes `db.doc` ind, så `set`/`update`/`delete` aldrig kaldes videre, men viser `toast('Testversion: intet er sendt eller gemt')` og returnerer et opfyldt promise. Læsning (`collection(...).onSnapshot`) virker som normalt. Det dækker send-knappen, virksomhedssidens send, Godkend/Afvis, Fortryd, model-lås og træk-og-slip på én gang. Send-knappen tømmer ikke feltet i TEST, så Mads kan se, at intet forsvandt.
5. **Ingen desktop-notifikationer fra testen** (ellers får Mads dobbelt): i TEST springes `desk.notification.show` og `setBadge` over. Selve `notify()` bevares uændret ud over denne ene vagt.
6. **Demodata, når der ingen data er:** hvis `claude.use('db')` fejler, eller `agenter` er tom efter 3 s, vises indlejret demodata (samme form som `scripts/sandkasse/stub.js`, kun opdigtede data, ingen personoplysninger) med mærket "Demodata" i båndet, og en lille simulator, der hvert 6.-8. sekund skifter en agents status/`nu` og tilføjer en loglinje, så Mads kan se bevægelsen. Simulatoren kører kun i demotilstand, aldrig når der er rigtige data (så Sandkassens test er deterministisk).

## (e) ui-ux-pro-max- og apple-design-søgninger

| Søgning | Fund | Valgt |
|---|---|---|
| `"real-time monitoring control room dashboard" --domain style` | Stil "Real-Time Monitoring": pulserende statusprikker, forbindelsesindikator, auto-opdatering vist, kritiske alarmer fremhævet; kræver kontrast 4.5, tastatur, synligt fokus, reduced motion | Ja: puls kun på arbejdende agenter (2, 3), live-prik der "slår" ved opdatering (7). Fravalgt: blink og røde glød-alarmer (for uroligt for Mads) |
| `"live activity feed status indicator" --domain ux` | Badges/tællere skal annoncere en hel sætning via én `role=status aria-atomic`, ikke konkurrerende live-regioner | Ja: én status-boks i live-strømmen (5) |
| `"reduced motion animation performance" --domain ux` | Respektér `prefers-reduced-motion`; højst 1-2 animerede nøgleelementer pr. visning; animér kun transform/opacity | Ja: generelle regler + samlet reduced-motion-blok |
| `"animation duration easing loading skeleton" --domain ux` | Fælles motion-tokens; decelerate ind, accelerate ud, linear til konstant fremdrift | Ja: linear til flow og striber, Apple-kurve til overgange (10) |
| `"dark control room operations dashboard" --domain color` | Mørk baggrund + grøn statusfarve (Financial/IoT-paletter) | Fravalgt: dashboardet har allerede en gennemtestet palet i lys/mørk; vi genbruger `--run`/`--ok` |
| `"AI agent operations control room live monitoring" --design-system --motion 4 --density 6` | Mønster: sidebar + statusstribe + detaljepanel; Swiss/minimalistisk; stagger-indgang 300-450 ms; undgå overdreven dekoration; Inter-font | Ja: statusstribe (7), stagger kun første gang (10), motion 4/10. Fravalgt: Inter (ekstern font) og GSAP (bibliotek) |
| apple-design `references/tokens.md` | Motion 0,3-0,4 s, `cubic-bezier(0.32,0.72,0,1)`; reduce motion skal virke | Ja: kurven, men kortere (180-250 ms), fordi det er et arbejdsværktøj |
