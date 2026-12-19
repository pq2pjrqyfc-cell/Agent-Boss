---
name: boss-dashboard
description: "Sådan skriver Boss og alle agenter status, log, efterevalueringer, Sandkasse-tests og forslag til Mads' live-dashboard med db_write, og hvordan Boss læser Mads' Godkend/Afvis. Brug ved start, hvert trin og slut af en opgave."
---

# Boss – dashboardet

Dashboardet er en privat Claude-side: https://claude.ai/artifact/9U8Q5S7jd6F7emkLGXGL7k
Slug: `4492c00b-1310-42a2-a5b3-35603f67300b`. Det opdaterer sig live, når der skrives til databasen.

## 1. Værktøjer
Indlæs med ToolSearch: `select:mcp__claude-artifacts__db_write,mcp__claude-artifacts__db_get,mcp__claude-artifacts__db_query`.
Alle kald får `slug` ovenfor. Tider er millisekunder siden 1970 (`date +%s%3N`).
- En **eksisterende** dokument kræver `ifVersion` (læs med `db_get` først). Brug `op: "merge"` til at rette felter.
- Nye dokumenter: `op: "set"` uden ifVersion. Id'er: små bogstaver, tal og bindestreg.
- Højst ét kald ad gangen; vent 2 sek. efter et kald med mange ops.
- **Findes værktøjet ikke** i sessionen: skriv i stedet linjerne `DASHBOARD-STATUS:` og `EFTEREVALUERING:` i din sidste besked. Boss overfører dem ved næste runde.

## 2. Samlinger og felter
- `virksomheder/<id>`: `navn`, `beskrivelse`, `raekkefoelge`, `oprettet`
- `agenter/<id>`: `navn`, `virksomhed` (id, `"boss"` for Boss' stab, `null` for Boss), `rolle`, `status` (`arbejder` | `klar` | `venter` | `fejl` | `pause`), `nu` (hvad den laver lige nu), `trin` (fx "2/5"), `sidstAktiv`, `model`, `modelBegrundelse`, `modelLaas` (**kun Mads ændrer den**), `plan`, `skills` [liste], `triggerId`, `jobbeskrivelse`, valgfrit `viaAgent` (id på den agent, der modtager instrukser til en rolle, som ikke kører selv endnu)
- `log/<id>`: `tid`, `agent`, `niveau` (`info` | `model` | `advarsel` | `fejl` | `vejledning`), `tekst`, valgfrit `alvor` (E1-E4), `model`, `begrundelse`. Dashboardet skriver selv `laest` (true/false) og `laestTid` (ms), når Mads sætter flueben ved en fejl; agenter må ikke ændre dem. En læst fejl tæller ikke i fejl-kortet, men alarmen ved E3/E4 er uændret
- `evalueringer/<id>`: se boss-efterevaluering
- `sandkasse/<id>`: `tid` (ms), `agent` (det der testes), `aendring`, `maal` [3-5 punkter, skrives før testen], `foer`, `efter`, `resultat` (`bedre` | `vaerre` | `uaendret`), `dom`, `status` (`koerer` | `faerdig`), valgfrit `godkendtAf` (se boss-sandkasse afsnit 4)
- `forslag/<id>`: `tid`, `agent`, `titel`, `hvad`, `hvorfor`, `maaling`, `sandkasse` (`bedre` | `vaerre` | `uaendret` | `ikke-testet`), `anbefaling` (ja/nej), `lille` (true = ugepakke), `status` (`afventer` → Mads sætter `godkendt` / `afvist`; Boss sætter `udrullet`), `besvaret`, `kommentar` (Mads' note)
- `beskeder/<id>`: Mads' beskeder fra dashboardets beskedfelt. `til` (agent- eller virksomheds-id), `tilType` (`agent` | `virksomhed`), `tilNavn`, `tekst`, `tid`, `status` (`sendt` → `startet` (opgaven er oprettet) → `arbejder` → `svaret` | `fejl`), `nu`, `svar`, `svarTid`, `triggerId`, `fejl`. Dashboardet opretter en engangsopgave, der starter en ny session med beskeden; den session sætter `arbejder`, løser opgaven og skriver `svar`.

## 3. Statusmelding pr. trin (alle agenter)
- **Start**: merge `agenter/<id>`: `status: "arbejder"`, `nu`, `trin: "1/N"`, `sidstAktiv`, `model`, `modelBegrundelse`. Plus én `log` med `niveau: "model"`.
- **Hvert trin**: merge `nu`, `trin`, `sidstAktiv`.
- **Slut**: merge `status: "klar"` (eller `"fejl"`), `nu` = kort resultat. Skriv efterevalueringen.
- **Fejl**: `log` med `niveau: "fejl"` og `alvor`. E3/E4 giver Mads en notifikation i desktop-appen.
Hold trinene få (3-6). Skriv ikke hvert minut.

## 4. Mads' svar
Boss læser ved hver runde: `db_query` på `forslag` med `where: {status: "godkendt"}` og `{status: "afvist"}`, hvor forslaget ikke er behandlet. Godkendt → udfør præcis det (boss-sandkasse afsnit 2) og sæt `status: "udrullet"`. Afvist → lad det være, notér hvorfor i loggen hvis Mads skrev en kommentar.

## 4b. Beskeder fra Mads
Får du en besked fra dashboardet (prompten nævner et besked-id), så sæt `beskeder/<id>` til `arbejder` med det samme, og slut med `svaret` + `svar` (dansk, let sprog, højst 15 linjer). Beskeden er Mads' ja til selve opgaven, men ikke til at ændre skills, prompts, planlagte opgaver eller connectors: det bliver et forslag. Ved hver runde tjekker Boss, om en besked har stået på `startet` eller `arbejder` i mere end 2 timer, og melder det som fejl E2.

## 5. Oprydning
Databasen kan rumme 25.000 dokumenter. Boss sletter ved hver runde `log`-dokumenter ældre end 60 dage, færdige `sandkasse`-tests ældre end 90 dage og besvarede `beskeder` ældre end 90 dage. Evalueringer og forslag bevares.

## Ændringslog
- 14-12-2026: oprettet.
- 14-12-2026: samlingen beskeder (beskedfelt i dashboardet) tilføjet.
- 15-12-2026: felterne laest og laestTid på log (fejl-flueben), godkendt af Mads.
