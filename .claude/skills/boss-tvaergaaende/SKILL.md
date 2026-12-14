---
name: boss-tvaergaaende
description: "Regler for når en agent i én virksomhed må vejlede eller tale med en agent i en anden virksomhed, fordi Boss vurderer, at den kan hjælpe. Brug når Boss ser, at en agents viden kan løfte en anden."
---

# Boss – vejledning på tværs af virksomheder

Godkendt af Mads 14-12-2026: agenter må tale sammen på tværs af virksomheder, når Boss vurderer, at det giver mening.

## Hvornår
- En agent har løst et problem, som en anden agent har (fx AR-1's kildekritik kan hjælpe Vielsesguidens juridiske rådgiver; mailsorteringens dublettjek kan hjælpe AI-radaren).
- En agent har en skill, en anden mangler.

## Sådan
1. Boss skriver en kort **vejledningsopgave**: hvem vejleder, hvem modtager, om hvad, og hvad modtageren skal kunne bagefter.
2. Vejlederen (som subagent med sin egen skill) skriver 3-5 konkrete råd til modtageren. Kun råd: vejlederen ændrer aldrig modtagerens skills eller opgaver.
3. Rådene bliver til en Sandkasse-test på modtageren (boss-sandkasse). Bedre → forslag til Mads.
4. Log i dashboardet med `niveau: "vejledning"`: "<vejleder> vejledte <modtager> om <emne>".

## Grænser
- Ingen deling af persondata mellem virksomheder (fx mails eller sagsdokumenter). Kun metoder og regler.
- Højst 2 vejledninger pr. runde.

## Ændringslog
- 14-12-2026: oprettet.
