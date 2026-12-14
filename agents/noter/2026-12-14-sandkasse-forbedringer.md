# Noter: forbedringer af Sandkasse Mode (14-12-2026)

Første rigtige test af Sandkasse Mode: dashboardets "Vis samtale"-knap kunne ikke folde sammen igen.
Rettelse: `.conv[hidden]{display:none}`. Sandkassens dom: **bedre** (sammenfoldning 4/4 tilstande mod 2/4, 0 konsolfejl, ingen regression).
Agent Boss kontrollerede testen og fik samme tal. Dom holder. Sandkasse Mode virker **delvist** efter hensigten.

Dashboard: `sandkasse/sb-20261214-samtaleknap`, `evalueringer/ev-20261214-sandkasse-test`.

## Forbedringer (vigtigste først) – afventer Mads' ja
1. Nyt afsnit "Kode og dashboard" i boss-sandkasse: kopier i /tmp, fast stub + testscript i `scripts/sandkasse/`, mål det brugeren ser (beregnet stil, højde, konsolfejl, regression). Hvem: Boss skriver, Mads godkender.
2. Ret "kun læse" i `.claude/agents/sandkasse.md`: må skrive i dashboardets `sandkasse/` og `log/` og i /tmp, intet andet. Hvem: Boss foreslår.
3. Faste felter i `sandkasse/`: `maal` (3-5 punkter, skrives før testen), `foer`, `efter`, `tid` i ms, `agent` = det der testes. Hvem: Boss retter boss-sandkasse + boss-dashboard.
4. Regel: har Mads allerede sagt ja, laves intet nyt forslag; testen logges med henvisning til hans ja. Hvem: Boss foreslår.
5. Faste testtilfælde for dashboardet (agent, virksomhed, tom samtale; pc og mobil). Hvem: Sandkasse-agenten, efter punkt 1.
6. Kandidat: én fælles regel `[hidden]{display:none!important}`, så samme fejl ikke opstår andre steder. Testes i Sandkassen først. Hvem: Boss i næste runde.
