---
name: boss-sandkasse
description: "Sandkasse Mode: test en foreslået ændring af en agent (skill, prompt, model) på en kopi, mål om den bliver bedre, værre eller uændret, og lav et forslag til Mads. Brug før enhver forbedring foreslås."
---

# Boss – Sandkasse Mode

Sandkassen er stedet, hvor nye tilføjelser testes uden at røre den rigtige agent.

## 1. Fremgangsmåde
1. **Vælg kandidat** fra efterevalueringer, overvågningsfund eller en agents eget løsningsforslag.
2. **Skriv testen ned** i dashboardet (`sandkasse/<id>`, `status: "koerer"`): agent, ændring, hvad der måles.
3. **Byg to versioner**: FØR = agentens nuværende prompt/skill, EFTER = med ændringen. Ændringen skrives KUN i sandkassen (en kopi i `sandkasse/` i repoet eller i testens tekst), aldrig i den rigtige agent.
4. **Kør begge på samme input**: genbrug rigtige tidligere opgaver (fx sidste uges mails som læsning, sidste nyhedsbrevs kilder). Brug subagenten `sandkasse` (Opus) til at køre dem. Sandkassen må KUN læse: ingen mails sendes, intet flyttes, intet slettes. Skriv kladder i stedet for at sende.
5. **Mål** på 3-5 konkrete punkter fra agentens tjekliste (fx fejlsortering, antal links der virker, tid, tokens). Notér tal for FØR og EFTER.
6. **Dom** (Opus): `bedre`, `vaerre` eller `uaendret`, med én sætning om hvorfor.
7. Opdatér `sandkasse/<id>` med `foer`, `efter`, `resultat`, `dom`, `status: "faerdig"`.
8. **Kun ved `bedre`**: opret et forslag i `forslag/` (se boss-dashboard) med `sandkasse: "bedre"`, `maaling`, og `lille: true`, hvis det er en lille rettelse til ugepakken.

## 2. Regler
- Højst 3 tests pr. runde, så det ikke bliver dyrt.
- En test med `vaerre` eller `uaendret` lukkes og nævnes kort i loggen. Den bliver ikke et forslag.
- Ændringer af Boss selv testes også her.
- Godkender Mads, ruller Boss ændringen ud til den rigtige agent (og andre agenter, hvor den også passer, hvis Mads sagde ja til det), og sætter forslaget til `udrullet`.

## Ændringslog
- 14-12-2026: oprettet.
