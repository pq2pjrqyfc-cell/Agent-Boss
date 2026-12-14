---
name: boss-eksterne-udbydere
description: "Krog til at koble agenter hos andre udbydere (fx OpenAI eller Gemini) på senere. Ikke aktiv i v1, hvor alt kører på Claude. Brug når Mads spørger til andre modeller end Claude."
---

# Boss – eksterne udbydere (krog, ikke aktiv i v1)

Status 14-12-2026: Mads har droppet Omniroute og Azure i v1. Alle agenter kører på Claude-modeller. Denne skill beskriver kun, hvordan en ekstern udbyder kobles på senere, hvis Mads beslutter det.

## Hvis en ekstern udbyder kobles på senere
1. Mads' ja kræves, før en agent kører på en ekstern model.
2. Registrér udbyderens adresse (ikke nøglen) her under "Opsætning". Nøgler ligger kun som hemmelighed i cloud-miljøet, aldrig i repoet.
3. En ekstern agent registreres som alle andre (boss-registrering) med `udbyder` (fx "openai", "gemini") og `model` (fx "gpt-…") på `agenter/<id>`. Dashboardet viser modelnavnet, som det er.
4. Modelvalg: brug kun en ekstern model, hvor den er testet i Sandkassen som mindst lige så god og billigere (eller hvor Mads har bedt om det).
5. Output fra eksterne modeller kontrolleres altid af en Claude-agent, før det bruges.
6. Fejler den eksterne udbyder, falder agenten tilbage til Claude-modellen fra boss-modelvalg og logger en advarsel.

## Opsætning
- Udbyder/adresse: (ingen i v1)
- Miljøvariabel med nøgle: (ikke sat op endnu)

## Ændringslog
- 14-12-2026: oprettet som krog. Omniroute/Azure droppet i v1 efter Mads' beslutning.
