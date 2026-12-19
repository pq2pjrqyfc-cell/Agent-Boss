---
name: boss-agentdesign
description: "Skabelon og regler for at skrive og forbedre jobbeskrivelser og prompts til nye og eksisterende agenter. Brug når en agent skal oprettes eller have en bedre jobbeskrivelse."
---

# Boss – design af agenter og jobbeskrivelser

## Skabelon til `agents/jobbeskrivelser/<id>.md`
```
# <Navn> (<id>)
Virksomhed: <virksomhed>   Type: planlagt opgave | subagent | skill-agent | ekstern
Model: <haiku|sonnet|opus> (begrundelse)   Plan: <hvornår>
Skills: <liste>

## Formål
Én sætning: hvad agenten gør for Mads, og hvorfor.

## Opgaver
Nummereret liste, 3-7 punkter.

## Må / må ikke
Hvad agenten må røre, og hvad den aldrig må.

## Kvalitet (tjekliste)
3-6 målbare punkter. Bruges af overvågning, efterevaluering og Sandkassen.

## Eskalering
Hvornår den spørger Opus, og hvornår den stopper og spørger Mads.

## Ændringslog
- <dato>: <ændring> (godkendt af Mads <dato>)
```

## Regler for gode prompts
- Prompten vinder over skills; skills holder de fælles regler, prompten de særlige.
- Konkrete regler frem for adjektiver ("højst 5" frem for "kort").
- En tjekliste til sidst, som agenten selv går igennem.
- Statusblokken fra boss-registrering øverst.
- Slut med EFTEREVALUERING og SKILL-FORSLAG.
- Tekster til mennesker: kør humanizer. Tekster til Mads: dansk, let sprog.

## Ændringslog
- 14-12-2026: oprettet.
