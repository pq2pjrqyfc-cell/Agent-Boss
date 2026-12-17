---
name: boss-registrering
description: "Opret en ny virksomhed eller agent, så den kommer ind i registry.json, får en jobbeskrivelse og dukker op i dashboardets pyramide af sig selv. Brug altid, når en ny agent eller virksomhed laves."
---

# Boss – registrering af virksomheder og agenter

Alt nyt skal ind i ét samlet billede. Ingen agent må køre uden at være registreret.

## 1. Ny virksomhed
1. Vælg id (små bogstaver, bindestreg), navn og én linjes beskrivelse.
2. Tilføj til `agents/registry.json` under `virksomheder`.
3. Skriv (ArtifactData, reserve `db_write`; se boss-dashboard afsnit 1) `set` på `virksomheder/<id>` med `navn`, `beskrivelse`, `raekkefoelge`, `oprettet`.
4. Log: `niveau: "info"`, "Ny virksomhed: <navn>".

## 2. Ny agent
1. Skriv jobbeskrivelsen i `agents/jobbeskrivelser/<id>.md` efter skabelonen i boss-agentdesign.
2. Vælg model efter boss-modelvalg.
3. Tilføj til `agents/registry.json` under `agenter`.
4. Skriv (ArtifactData, reserve `db_write`) `set` på `agenter/<id>` med alle felter fra boss-dashboard (status `klar`, `modelLaas: "auto"`).
5. Hvis agenten er en planlagt opgave: dens prompt skal indeholde STATUS-BLOKKEN nedenfor. At oprette eller ændre en planlagt opgave kræver Mads' ja.
6. Log: "Ny agent: <navn> i <virksomhed>".

## 3. STATUS-BLOKKEN (sættes i toppen af hver agents prompt)
```
DASHBOARD (Agent Boss): Indlæs skillen "boss-dashboard", hvis den findes. Meld status til dashboardet
(slug 4492c00b-1310-42a2-a5b3-35603f67300b, dokument agenter/<ID>) ved start, efter hvert hovedtrin og ved slut,
og skriv en efterevaluering i evalueringer/ til sidst. Kan du ikke skrive til dashboardet, så slut din sidste
besked med linjerne "DASHBOARD-STATUS: ..." og "EFTEREVALUERING:" (se boss-efterevaluering). Dashboardet må
aldrig forsinke eller ændre selve opgaven: fejler et dashboard-kald, så fortsæt.
```

## 4. Opdag uregistrerede agenter
Ved hver runde kører Boss `list_triggers` (all_in_account) og sammenligner med registry.json. En aktiv planlagt opgave, der ikke er registreret, registreres med status `venter` og en log-advarsel, så Mads kan se den. Registreringen ændrer intet ved selve opgaven.

## Ændringslog
- 14-12-2026: oprettet.
