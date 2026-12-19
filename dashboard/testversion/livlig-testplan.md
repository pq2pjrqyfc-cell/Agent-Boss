# Testplan: sb-livlig (Sandkasse Mode)

Filer: `foer.html` = uændret kopi af `dashboard/index.html`, `efter.html` = byggeagentens testversion. Begge i `/tmp/sandkasse/sb-livlig/`.
Hjælpescripts, Sandkassen skriver, lægges også her (fx `maal.js`), aldrig i repoet. Input: `scripts/sandkasse/stub.js` (har en arbejdende agent `ar-1` og en besked med status `arbejder`). Alle målinger i begge størrelser: pc-lys 1280 px og mobil-mørk 390 px.

Dom: **bedre** = alle 5 punkter bestået + flow, glød og live-strøm ses tydeligt på skærmbillederne. **Værre** = ét af punkt 1-3 fejler. **Uændret** = alt består, men forskellen kan ikke ses på billederne. Boss (Opus) dømmer; Mads ser skærmbillederne og siger ja/nej.

## 1. Funktion uændret

- Kør: `node /home/claude/Agent-Boss/scripts/sandkasse/dashboard-test.js /tmp/sandkasse/sb-livlig/foer.html /tmp/sandkasse/sb-livlig/efter.html`
- Bestået: for alle tre testtilfælde og begge størrelser er tallene i `pyramide`, `beskedfelt`, `samtaleSynlig`, `knapPasser`, `bobler`, `panel`, `virksomhedsAgenter` og `panelFelt` ens i FØR og EFTER, og `skjultMenSynlig` er tom.
- Ekstra håndtjek i `maal.js`: tast 1-5 skifter fane, Escape lukker panelet, mikrofon-knappen findes stadig i markup (`#mic`), Godkend/Afvis-knapperne findes på fanen Forslag.

## 2. Testversion: intet startes, intet skrives

- `maal.js` lægger et spion-script ind før `stub.js` (`addInitScript`), som tæller kald til `doc().set/update/delete`, `claude.use('mcp')`, `callTool` og `desk.notification.show` (giv også en falsk `desktop`, så notify kan nås).
- Handlinger i EFTER: skriv tekst + tryk Send; send fra virksomhedssiden; tryk Godkend og så Fortryd på `f1`; skift model-lås; træk én virksomhed.
- Bestået: 0 skrivninger, 0 `mcp`-opslag, 0 `callTool`, 0 notifikationer. Der vises en toast med "Testversion". Båndet "Testversion" er synligt (højde > 0, inden for skærmen) i begge størrelser, også efter scroll. `document.title` starter med "Testversion".
- Demotilstand: kør EFTER uden stub (ingen `window.claude`). Bestået: demodata vises med mærket "Demodata", og inden for 20 s sker mindst ét statusskift fra simulatoren, stadig med 0 skrivninger.

## 3. Ingen konsolfejl

- Bruges `fejl`-listen fra `dashboard-test.js` + samme opsamling i `maal.js` (pageerror og console.error) under alle handlinger i punkt 2.
- Bestået: 0 nye fejl i EFTER i forhold til FØR.

## 4. Reducér bevægelse respekteres

- `maal.js` åbner EFTER med `reducedMotion: 'reduce'` og igen med `'no-preference'`, venter 2 s, og tæller `document.getAnimations().filter(a => a.playState === 'running' && a.effect.getComputedTiming().iterations === Infinity)`.
- Bestået: med `reduce` = 0 kørende uendelige animationer, og status ses stadig (arbejdende agent har farvet prik/ring og teksten "Arbejder"). Med `no-preference` > 0 (ellers er der intet "livligt" at teste).
- Tjek også: alle animerede keyframes bruger kun `transform`/`opacity` (læs `a.effect.getKeyframes()`); eneste undtagelse er den gamle `beat`.

## 5. Ydelse og ro (ingen ryk) + kontrast

- **Ydelse:** med `PerformanceObserver` på `longtask` og `layout-shift` i EFTER: vent 10 s i ro, fyr derefter 5 nye snapshots af (stub-hjælper der kalder onSnapshot-callback igen med ét ændret felt), vent 5 s.
  Bestået: 0 lange opgaver over 50 ms efter indlæsning; samlet layout-shift < 0,05; flow-animationen starter ikke forfra ved ny snapshot (læs `currentTime` på flow-animationen før og efter: forskellen skal svare til den tid, der er gået, ±100 ms).
- **Filstørrelse:** `efter.html` er højst 25 KB større end `foer.html`. Ingen netværkskald til andre domæner (Playwright `request`-log er tom ud over `file://`).
- **Kontrast:** for nye tekstelementer (bånd, live-strøm, statuslinje, beskedbane, avatar-initialer/ikoner) beregnes kontrast mellem `color` og nærmeste ikke-gennemsigtige baggrund i både lys og mørk. Bestået: tekst ≥ 4,5:1, ikoner og flow-linjer ≥ 3:1.

## Leverance fra Sandkassen til Boss

- JSON med resultat pr. punkt (bestået/fejlet + tal) i `/tmp/sandkasse/sb-livlig/resultat.json`.
- Skærmbilleder FØR/EFTER i begge størrelser + ét billede med reduceret bevægelse + en kort skærmoptagelse (gif) af demotilstanden, så Mads kan se bevægelsen.
- Ingen skrivning i dashboardets db undervejs. Boss skriver selv Sandkasse-resultatet og forslaget til dashboardet efter dommen (boss-dashboard), og først efter Mads' ja ændres `dashboard/index.html` via en PR.
