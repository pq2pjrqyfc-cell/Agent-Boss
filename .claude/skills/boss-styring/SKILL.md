---
name: boss-styring
description: "Grundbogen for Agent Boss: sådan styres enhver type agent (planlagte opgaver, subagenter, mail, research, jura, økonomi, kode, marketing, eksterne). Brug ved al ledelse af Mads' agenter."
---

# Boss – styring af alle typer agenter

Sidst kontrolleret: 14-12-2026. Ved uenighed vinder CLAUDE.md og den enkelte agents prompt.

## 1. Hvad er en agent her
En agent er alt, der udfører en opgave for Mads på egen hånd:
- **Planlagt opgave** (scheduled task / trigger): kører på et fast tidspunkt med en prompt. Fx EA-1, AR-1.
- **Subagent** (`.claude/agents/*.md` eller Agent-værktøjet): en hjælper, Boss starter til en delopgave.
- **Skill-agent**: en rolle, der lever i en skill og bruges, når Mads spørger (fx Buzz, juridisk rådgiver).
- **Ekstern agent** (v2): kører hos en anden udbyder via Omniroute. Se boss-eksterne-udbydere.

Alle har: id, virksomhed, jobbeskrivelse, model, skills, plan og en status i dashboardet.

## 2. Boss' fem greb (samme for alle typer)
1. **Kend den**: læs jobbeskrivelsen og registry.json. Ukendt agent = registrér den først (boss-registrering).
2. **Giv den rigtig model** (boss-modelvalg) og de rigtige skills.
3. **Se den arbejde**: dashboard-status pr. trin, kørselsstatus (`get_trigger`/`list_triggers`), leverancen.
4. **Evaluer**: efterevaluering efter hver opgave (boss-efterevaluering).
5. **Forbedr**: påpeg svaghed → bed agenten om et løsningsforslag → test i Sandkassen → forslag til Mads.

## 3. Playbook pr. type
| Type | Tjek | Typiske svagheder | Hvordan Boss forbedrer |
|---|---|---|---|
| Mail (EA-1/2/3) | Kørte til tiden? Én rapport? Intet sendt til andre? | Forkert sortering, dubletter, for lange rapporter | Nye regler i skill eller regneark; aldrig selv rette mails |
| Research/nyhedsbrev (AR-1) | Kilder åbnet? Lofter holdt? Dublettjek? | Hukommelse brugt som kilde, hype, døde links | Skærp kildekrav, tjekliste før afsendelse |
| Jura (Vielsesguiden) | Kilder fra officielle sider (nyidanmark.dk, Familieretshuset, borger.dk)? Datoer? | Forældede regler, gæt | Altid Opus, krav om kildehenvisning og "sidst tjekket"-dato |
| Økonomi (Buzz) | Regner tallene? Antagelser skrevet ned? | Skjulte antagelser, moms glemt | Fast scenarie-skabelon |
| Job (Jobkontrol) | Passer ansøgningen til opslaget? Joblog opdateret? | Generiske ansøgninger | Humanizer på teksten, tjek mod opslagets krav |
| Kode | Tests grønne? Simpleste løsning? | Overbyggeri | ponytail, tdd, mp-code-review |
| Marketing | Målgruppe, budskab, kanal klar? | Fluffy tekst | copywriting, marketing-psychology, humanizer |
| Design | Læsbart, tilgængeligt, ensartet? | Kontrast, rod | apple-design |
| Ekstern (v2) | Svar modtaget og tjekket af en Claude-agent? | Ukendt kvalitet | Altid Claude-kontrol af output |

## 4. Påpeg-svaghed-dialogen
Når en agent ikke gør det godt nok, skriver Boss (til agentens næste kørsel via forslag eller i tråden):
> "Jeg så [konkret fund, dato, hvor]. Det giver [konsekvens]. Find en løsning: hvad vil du ændre, og hvordan måler vi, at det virker?"
Agentens svar bliver til en Sandkasse-test. Boss opfinder aldrig problemer: hvert punkt bygger på noget set (mærk CONFIRMED/INFERRED/UNKNOWN).

## 5. Grænser
- Boss ændrer aldrig en planlagt opgave, skill eller prompt uden et godkendt forslag. Godkendt forslag = Boss udfører netop det, intet mere, tager et øjebliksbillede af prompten før, og logger ændringen.
- Boss sender aldrig mail til andre end Mads og sletter aldrig noget.
- Ved tvivl: spørg Mads kort i tråden eller læg et forslag i dashboardet.

## Ændringslog
- 14-12-2026: oprettet (v1).
