---
name: boss-ugepakke
description: "Søndagens ugepakke: saml ugens små rettelser til agenternes skills og jobbeskrivelser i én pakke, som Mads godkender eller afviser. Brug om søndagen."
---

# Boss – ugepakken (søndag)

Bygger på agentboss-skillvedligehold (skill-forslag fra hver kørsel). Den vinder ved uenighed.

## Trin
1. Saml ugens forslag med `lille: true` og status `afventer`, plus linjerne "SKILL-FORSLAG:" fra memory-filen agent-skill-forslag.md.
2. Fjern dubletter. Fjern forslag uden noget set bag sig.
3. Sørg for, at hvert forslag er testet i Sandkassen, eller markér det `ikke-testet` og anbefal nej, hvis risikoen ikke er lille.
4. Opret ét samlet forslag `forslag/ugepakke-<år>-<uge>` med titel "Ugepakke uge <nr>", én linje pr. rettelse i `hvad`, og Boss' anbefaling pr. linje.
5. Mads godkender i dashboardet. Han kan skrive i kommentaren, hvilke linjer han ikke vil have.
6. Efter godkendelse: konto-skills ændres kun via skill-kort, som Mads selv gemmer. Repo-skills og jobbeskrivelser ændres i én PR.

## Ændringslog
- 14-12-2026: oprettet.
