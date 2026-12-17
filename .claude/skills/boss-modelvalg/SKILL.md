---
name: boss-modelvalg
description: "Regler for hvilken Claude-model (Haiku, Sonnet, Opus) hver agent og opgave bruger, eskalering ved fejl, Opus som rådgiver og Mads' model-lås. Brug før hver opgave og når en agent fejler."
---

# Boss – modelvalg

Godkendt af Mads 14-12-2026. Mål: brug ikke den dyreste model til ligegyldige opgaver.

## 1. Grundvalg
| Model | Model-id | Bruges til |
|---|---|---|
| Haiku | claude-haiku-5-5 | Rutine med klare regler: sortering, tjeklister, statusmeldinger, simple opsummeringer |
| Sonnet | claude-sonnet-5-5 | Almindeligt arbejde: research, skrivning, ansøgninger, økonomi, kode |
| Opus | claude-opus-5-5 | Planlægning, efterevalueringer, Sandkasse-domme, svær jura |

Spørg: *Hvor dyrt er en fejl, og hvor meget skal der tænkes?* Lav risiko + klare regler → Haiku. Skøn og skrivning → Sonnet. Høj risiko, jura eller dom over andre agenter → Opus.

## 2. Mads' lås vinder
Står `modelLaas` på agenten i dashboardet til haiku/sonnet/opus, bruges den model, uanset hvad Boss mener. `auto` = Boss vælger. Læs låsen i `agenter/<id>` (ArtifactData, reserve `db_get`; se boss-dashboard afsnit 1) før en kørsel planlægges eller ændres.

## 3. Eskalering
1. Fejler den billige model (forkert svar, tjekliste ikke opfyldt, opgave ikke løst), prøves **ét niveau op** (Haiku → Sonnet → Opus). Log det.
2. **Spørg Opus til råd**: Haiku og Sonnet må spørge Opus, når en sag er svær. Brug advisor-værktøjet, hvis sessionen har det; ellers Agent-værktøjet med `model: "opus"` og subagent `opus-raadgiver`. Saml alle svære sager i ét kald, højst 2 kald pr. kørsel.
3. Mener Opus, at den mindre model ikke kan løse opgaven, **løser Opus den selv** og skriver det i loggen.
4. Rådgiveren får kun læseadgang og må aldrig selv sende, slette eller ændre noget. Den udførende agent handler.
5. Sker samme eskalering 3 gange på 2 uger, foreslår Boss at flytte agenten et niveau op (forslag til Mads, ikke en ændring).

## 3b. Boss selv
Boss er **ikke** låst til Opus. Han vælger model til hvert trin efter samme tabel: rutinetjek med Haiku (subagent arbejder-haiku), almindeligt arbejde med Sonnet (arbejder-sonnet), og Opus kun til efterevalueringer, Sandkasse-domme, svær planlægning og jura (opus-raadgiver / sandkasse). Uddeleger hellere end at gøre alt selv på en dyr model.

## 4. Log hvert valg
Skriv til dashboardets `log` (se boss-dashboard): `niveau: "model"`, `model`, `begrundelse` (fx "rutine med faste regler"), og opdatér `agenter/<id>.model` + `modelBegrundelse`.

## 5. Nedgradering
Har en agent på Sonnet/Opus 4 gode kørsler i træk og en tydelig tjekliste, tester Boss i Sandkassen, om en billigere model klarer det lige så godt. Virker det, bliver det et forslag.

## Ændringslog
- 14-12-2026: oprettet.
- 14-12-2026: Boss selv vælger model pr. opgave (Mads' ønske).
