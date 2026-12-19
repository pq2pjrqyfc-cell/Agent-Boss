# Byggenoter sb-spil (efter.html, TEST=true)
Spil-koden ligger i ét blok sidst i hovedscriptet (inde i `{ }`), plus CSS "sb-spil" sidst i `<style>`. Test-hook: `window.__spil`.
Wrappere (ingen ændring i skrive-kald): agHTML, openAgent, propHTML, answer, renderAll.

| # | Punkt | Selectors / funktioner |
|---|---|---|
| 1 | XP + niveau | `xpFor(id,d)`, `lvlOf`, `lvlPct`; `.ag [data-xp] .xb i` (bredde = % mod næste niveau) |
| 2 | Badges | `BADGES` (6 rene funktioner), `badgesOf`; agentpanelet `#gp .bdg li.on/.off[data-badge]` |
| 3 | Ugens kvest | `#quest`, `questFor(d,now)` (QS[isoWeek % 6]); max 120px |
| 4 | Kontor | `#kontor` (details), `#rooms .room`, `.fig[data-ag][data-state]` (arbejder/klar/fejl/venter/pause); klik/Enter åbner agentpanel |
| 5 | Streak | `streakFor(id,d,now)`; vises i `.xp .sk2` og panelet |
| 6 | Leaderboard | `#lb`, `#lbbody li[data-lb]`, `boardFor`; pausede nederst "på pause" |
| 7 | Fnug | `#fnug[data-fnug-state]` = jubel / blaa / vinker / rolig (jubel 3 s, så blaa ved ulæst E3/E4, så vinker ved ventende forslag). `window.fnugDo(navn,force)` i Fnug-modulet; ingen hop ved reduced-motion; blaa = ingen tilfældige tricks |
| 8 | Lyd | `#lyd` i `.ctl` (kun Overblik), LS `agentboss-test-lyd`; AudioContext oprettes først ved lyd() når valgt til |
| 9 | Fejring | `#konf` (canvas, 40 partikler, 1,4 s), toast; LS `agentboss-test-niveau` = højeste fejrede niveau pr. agent |
| 10 | Boss-kamp | `.prop.boss .bk` på ventende forslag; `.xpop` "+100 XP"; TEST: `okTest` giver lokal XP uden skrivning |

## Regler/valg
- "Ok-log" = `niveau==='info'` (eller `status` færdig/ok); fejl/advarsel/model/vejledning giver ikke XP.
- Sandkasse-XP kun ved `resultat==='bedre'`. Forslag: `godkendt` eller `udrullet`.
- Streak = dage siden sidste fejl (fejl i dag = 0); uden fejl = dage siden første log; ingen log = 0.
- Ugens leaderboard bruger poster fra mandag 00:00 (forslag på `besvaret`).
- Niveau-fejring bliver først aktiv, når ags, log, ev, fs og sb alle er hentet; første kørsel gemmer niveauer uden fejring.

## Begrænsninger
- XP-række kun på agentkort (.ag) og agentpanel, ikke på Boss-/stabsnoder.
- Kontoret er en flad rombe pr. rum (SVG), ikke ægte 3D; op til 9 figurer pr. rum pænt. På mobil er det lukket som standard (details).
- fps ikke målt i headless; kun få CSS-animationer (ingen JS-løkke).
- "Dommer: Fnug" er en tekstlinje; Fnug er ikke fysisk i kortet.
- Lyd huskes som til efter genindlæsning; context oprettes ved første lyd (ikke ved indlæsning).
- Ugens kvest "prøv ny AI-funktion" (AR-1) er ikke med, den kan ikke måles ud fra data.
- Tests: `spil-test.js`, `stub3.js` (kendte tal), `kontrast.js`.
