---
name: boss-sandkasse
description: "Sandkasse Mode: test en foreslået ændring af en agent (skill, prompt, model) på en kopi, mål om den bliver bedre, værre eller uændret, og lav et forslag til Mads. Brug før enhver forbedring foreslås."
---

# Boss – Sandkasse Mode

Sandkassen er stedet, hvor nye tilføjelser testes uden at røre den rigtige agent.

## 1. Fremgangsmåde
1. **Vælg kandidat** fra efterevalueringer, overvågningsfund eller en agents eget løsningsforslag.
2. **Skriv testen ned FØR den kører** i dashboardet (`sandkasse/<id>`, `status: "koerer"`) med de faste felter (afsnit 4): især `maal` med 3-5 målepunkter. Målene må ikke ændres, efter du har set resultatet.
3. **Byg to versioner**: FØR = den nuværende udgave, EFTER = med ændringen. Ændringen skrives KUN i sandkassen, aldrig i den rigtige agent:
   - Prompts, skills og jobbeskrivelser: kopier i testens tekst eller i `/tmp/sandkasse/<id>/`.
   - Kode og dashboard: kopier i `/tmp/sandkasse/<id>/foer.*` og `efter.*` (aldrig i repoet). Se afsnit 3.
4. **Kør begge på samme input**: genbrug rigtige tidligere opgaver (fx sidste uges mails som læsning, sidste nyhedsbrevs kilder). Brug subagenten `sandkasse` (Opus) til at køre dem. Sandkassen må KUN læse: ingen mails sendes, intet flyttes, intet slettes. Skriv kladder i stedet for at sende.
5. **Mål** på de 3-5 punkter fra `maal` (fx fejlsortering, antal links der virker, tid, tokens). Mål det, brugeren faktisk ser eller får, ikke kun hvad koden eller prompten siger. Notér tal for FØR og EFTER.
6. **Dom** (Opus): `bedre`, `vaerre` eller `uaendret`, med én sætning om hvorfor.
7. Opdatér `sandkasse/<id>` med `foer`, `efter`, `resultat`, `dom`, `status: "faerdig"`.
8. **Kun ved `bedre`**: opret et forslag i `forslag/` (se boss-dashboard) med `sandkasse: "bedre"`, `maaling`, og `lille: true`, hvis det er en lille rettelse til ugepakken.
   **Undtagelse:** har Mads allerede sagt ja til netop denne ændring (i tråden eller som besked fra dashboardet), laves intet nyt forslag. Skriv i stedet `godkendtAf` (hvor og hvornår han sagde ja) på testen, læg en linje i `log/`, og rul ændringen ud.

## 3. Kode og dashboard
- Brug skillen **webapp-testing** (Playwright) og repoets faste værktøj i `scripts/sandkasse/` (se README dér).
- Dashboardet testes altid med: `node scripts/sandkasse/dashboard-test.js /tmp/sandkasse/<id>/foer.html /tmp/sandkasse/<id>/efter.html`. Det bruger det faste, opdigtede input i `scripts/sandkasse/stub.js` og de faste testtilfælde (agent med samtale, virksomhed, agent uden samtale) på pc (lys) og mobil (mørk).
- Faste målepunkter for dashboardet: (1) knapper og tekst passer med det, man ser, (2) intet skjult element ses, (3) konsolfejl, (4) regression: pyramide og beskedfelt ens. Tilføj 1-2 punkter for den konkrete ændring.
- Andet kode: brug **tdd** og **diagnosing-bugs** til at skrive en test, der fejler på FØR og består på EFTER, og **ponytail-review** til at tjekke, at ændringen er den mindste, der virker.
- Kopier og testfiler ligger i `/tmp/sandkasse/<id>/`. Kun selve værktøjet ligger i repoet.

## 4. Faste felter i `sandkasse/<id>`
`tid` (ms), `agent` (id på det, der testes, fx `ar-1` eller `dashboard`), `aendring`, `maal` [3-5 punkter], `foer` og `efter` (tal for hvert mål i samme rækkefølge), `resultat` (`bedre` | `vaerre` | `uaendret`), `dom` (én sætning), `status` (`koerer` | `faerdig`), valgfrit `godkendtAf`.

## 5. Skills og prompts
Test af en skill eller prompt: brug konto-skillen **skill-creator** (`anthropic-skills:skill-creator`) til evals og blind A/B-sammenligning (en dommer, der ikke ved, hvilken udgave er FØR og EFTER). Genbrug rigtige tidligere opgaver som evals.

## 6. Regler
- Højst 3 tests pr. runde, så det ikke bliver dyrt.
- En test med `vaerre` eller `uaendret` lukkes og nævnes kort i loggen. Den bliver ikke et forslag.
- Ændringer af Boss selv testes også her.
- Godkender Mads, ruller Boss ændringen ud til den rigtige agent (og andre agenter, hvor den også passer, hvis Mads sagde ja til det), og sætter forslaget til `udrullet`.

## Ændringslog
- 14-12-2026: oprettet.
- 14-12-2026: afsnit om kode og dashboard, faste felter, skill-creator, regel når Mads allerede har sagt ja (efter første Sandkasse-test; Mads' ja).
