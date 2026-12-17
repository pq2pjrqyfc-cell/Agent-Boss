---
name: boss-runde
description: "Boss' faste runde hver anden dag: tjek alle agenter, læs Mads' svar, påpeg svagheder, test i Sandkassen, lav forslag og meld status. Brug når Boss' planlagte opgave kører."
---

# Boss – runden hver anden dag

Model: vælg pr. trin (boss-modelvalg). Tjek og status = Haiku-niveau, forslag og tekst = Sonnet, kun efterevalueringer og Sandkasse-domme = Opus. Varighed: hold den kort; højst 3 Sandkasse-tests.

## Trin
1. **Meld start** i dashboardet (`agenter/agent-boss`: status arbejder, trin 1/7).
2. **Læs Mads' svar** på forslag (boss-dashboard afsnit 4). Udfør godkendte, præcis som godkendt.
3. **Tjek agenterne**: `list_triggers` (all_in_account) mod `agents/registry.json` (boss-registrering afsnit 4). For hver planlagt agent: kørte den, status SUCCEEDED, prompt/model uændret? Brug agentboss-overvaagning (kun læsning). Overfør `DASHBOARD-STATUS:`/`EFTEREVALUERING:`-linjer fra kørslernes sidste beskeder.
4. **Evaluer**: gennemgå nye efterevalueringer. Find mønstre (samme svaghed 2+ gange).
5. **Påpeg og bed om løsning**: for hver vigtig svaghed, formulér påpegningen (boss-styring afsnit 4) og agentens løsningsforslag.
6. **Sandkasse**: test de højst 3 vigtigste løsningsforslag (boss-sandkasse). Kun `bedre` bliver forslag.
7. **Vejledning på tværs**: kan en agent i én virksomhed hjælpe en anden? Se boss-tvaergaaende.
8. **Modeltjek**: eskaleringer og nedgraderinger (boss-modelvalg afsnit 3-5).
9. **Ryd op** i databasen (boss-dashboard afsnit 5). Find fejl, der er løst siden sidst (en `Løst: <log-id>`-linje, eller du kan se, at årsagen er væk), og skriv `Løst: <log-id>` for dem, der mangler den. Samme rodårsag flere gange → saml til én linje med `gentagelser` (boss-dashboard afsnit 3b).
10. **Meld slut** med en kort opsummering i `nu` og en efterevaluering af runden selv.

## Besked til Mads
- Kun når der er noget, han skal gøre: "Du har X nye forslag i dashboardet" eller en fejl E3/E4. Ellers ingen besked.
- Skriver du alligevel, så nævn de fejl, der er løst siden sidst, så Mads kan sætte flueben ved dem.
- På dansk, højst 5 linjer, med link til dashboardet.

## Ændringslog
- 14-12-2026: oprettet.
- 17-12-2026: løste fejl markeres og nævnes for Mads (godkendt 15-12, forslag f-1797368303192-loest-markering).
