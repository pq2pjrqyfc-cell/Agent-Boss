---
name: gw-test
description: "Byg og test et Garmin watch face: GitHub-workflowet garmin-byg, hvordan resultatet læses, og kvalitetstjeklisten før levering til Mads. Brug i trin 4 af gw-proces."
---

# Byg og test

## Byg (standard: Mads' Windows-pc via Remote Control)
- Start Remote Control i mappen `C:\Users\Mads\OneDrive\AI-projekter\Agent virksomhed`; repoet ligger i `Agent-Boss\` dér (`git pull` først).
- SDK: nyeste i `%APPDATA%\Garmin\ConnectIQ\Sdks` (9.3.1 pr. 17-12-2026). Nøgle: `%USERPROFILE%\.connectiq\developer_key.der` (del den aldrig).
- Byg: `monkeyc.bat -d fenix8solar51mm -f monkey.jungle -o bin\<navn>.prg -y <nøgle> -w`.
- Simulator: start `simulator.exe`, kør `monkeydo bin\<navn>.prg fenix8solar51mm`, vent ~15 s, tag skærmbillede af vinduet (PowerShell + System.Drawing) til `bin\<navn>-sim.png`. Upload billedet til tråden, så Mads kan se det.

## Byg i GitHub Actions (virker ikke pt.)
- Workflow: `.github/workflows/garmin-byg.yml`. Kører ved push til `virksomheder/garmin-watchfaces/**` eller manuelt.
- Det oversætter skabelonen og alle `watchfaces/*/` til hvert ur i manifestet og gemmer .prg + logs som artifact "garmin-watchfaces" (30 dage). Oversigt i jobbets Summary.
- Mangler hemmelighederne, springes byggeriet over med en advarsel → status `venter`, henvis til `blokeringer.md`.
- Læs resultat: `gh api "repos/<ejer>/<repo>/actions/runs?branch=<gren>&per_page=5"`, derefter `.../actions/runs/<id>/jobs` og jobbets log (`.../actions/jobs/<id>/logs`).
- Den midlertidige nøgle er kun til test/USB. Butik kræver `CIQ_DEVELOPER_KEY` (B5).
- Containeren i Claude-tråde kan ikke nå developer.garmin.com; byg derfor ikke lokalt i tråden.

## Tjekliste før levering
- [ ] Bygger uden fejl og uden advarsler, der handler om typer/null, til alle ure.
- [ ] Alle data har null-tjek og viser "--".
- [ ] 12/24 timer følger urets indstilling.
- [ ] AMOLED lav-strøm: kun få elementer, grå, flyttes ≤ 4 px hvert minut, ≈ < 10 % pixels (tjek forhåndsvisningens lav-strøm-udgave: tæl lyse pixels i PNG'en med Python/PIL).
- [ ] Tekst går ikke ud over den runde kant (tjek preview på mindste og største ur).
- [ ] Ingen sekunder hele tiden, medmindre specen siger det.
- [ ] Designspecens accepttest er krydset af.
- [ ] Mads har fået forhåndsvisning + vejledning til USB.

## Senere (v2)
Simulator med skærmbilleder i CI (kræver Ubuntu 22.04 med libwebkit2gtk-4.0, Xvfb og UTF-8-locale; se github.com/wistrand/garmin-dev for faldgruber – ingen licens, så kun som læsning).

## Ændringslog
- 15-12-2026: oprettet.
