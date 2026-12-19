---
name: boss-efterevaluering
description: "Skabelon og regler for efterevalueringen, som skrives efter hver opgave: hvad gik godt, hvad kunne gøres bedre, hvordan og af hvem. Brug når en agent eller Boss afslutter en opgave."
---

# Boss – efterevaluering

Hver opgave slutter med en efterevaluering. Den skrives af agenten selv (kort) og vurderes af Boss (Opus) ved næste runde.

## 1. Skabelonen (felter i dashboardets `evalueringer`)
- `opgave`: hvad blev gjort (én linje)
- `agent`: agentens id
- `model`: den model, der blev brugt
- `gikGodt`: 1-2 ting, konkret
- `kunneBedre`: 1-2 ting, konkret, med hvor det blev set
- `hvordan`: forslag til løsning
- `hvem`: hvem skal gøre det (agenten selv, en anden agent, Boss, eller Mads)
- `karakter`: 1-10 for hvor godt opgaven blev løst
- `tid`: tidspunkt i millisekunder

## 2. Regler
- Kun ting, der faktisk blev set. Intet opfundet. Mærk usikre ting INFERRED.
- Højst 2 punkter i hvert felt. Kort og konkret.
- `kunneBedre` med et klart `hvordan` bliver til en kandidat til Sandkassen. Boss vælger de vigtigste.
- Gentages samme svaghed 2 gange, skal Boss påpege den over for agenten (boss-styring afsnit 4).
- Agenter, der ikke kan skrive til dashboardet, slutter deres sidste besked med en blok:
```
EFTEREVALUERING:
opgave: ...
gik godt: ...
kunne gøres bedre: ...
hvordan: ...
hvem: ...
karakter: 7
```
  Boss kopierer den ind i dashboardet ved næste runde.
- Linjen "SKILL-FORSLAG:" (agentboss-skillvedligehold) gælder fortsat og kan stå lige under.

## Ændringslog
- 14-12-2026: oprettet.
