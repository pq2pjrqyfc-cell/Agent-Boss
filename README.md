# Agent Boss

Agent Boss styrer alle Mads' AI-agenter: han vælger den rigtige model, evaluerer efter hver opgave, tester forbedringer i Sandkasse Mode og foreslår dem til Mads, som godkender eller afviser.

**Dashboard:** https://claude.ai/artifact/9U8Q5S7jd6F7emkLGXGL7k (privat, opdaterer sig live). Kan installeres som Windows-app med knappen "Installér som app" i Claude-desktop-appen.

## Hvad ligger hvor
| Mappe/fil | Indhold |
|---|---|
| `CLAUDE.md` | Boss' grundregler (læses i hver session) |
| `agents/registry.json` | Alle virksomheder og agenter |
| `agents/jobbeskrivelser/` | Én jobbeskrivelse pr. agent |
| `agents/prompts/` | Prompts til planlagte opgaver (oprettes først efter Mads' ja) |
| `.claude/agents/` | Boss, Sandkasse Mode, Opus-rådgiver og to hjælpere (Haiku, Sonnet) |
| `.claude/skills/boss-*` | Boss' egne 11 skills |
| `.claude/skills/` (øvrige) | Ponytail, Matt Pocock engineering, Corey Haines marketing, Apple Design, Humanizer |
| `dashboard/index.html` | Kildekoden til dashboardet |
| `third_party/` | Kilder, versioner og licenser for de eksterne skills |
| `scripts/vendor-skills.sh` | Henter de eksterne skills i en låst version |

## Sådan arbejder Boss
1. Agenterne kører på deres faste tider og melder status pr. trin i dashboardet.
2. Efter hver opgave skrives en efterevaluering.
3. Hver anden dag kører Boss en runde: tjekker, påpeger svagheder, tester løsninger i Sandkassen.
4. Kun det, der gør en agent bedre, bliver et forslag med Godkend/Afvis.
5. Om søndagen samles små rettelser i en ugepakke.
6. Intet ændres uden Mads' ja.
