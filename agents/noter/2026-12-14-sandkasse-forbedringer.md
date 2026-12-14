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

## Status 14-12-2026 kl. 22:20 – alle 6 indført (Mads' ja kl. 22:13)
1. ✓ Afsnit "Kode og dashboard" i boss-sandkasse + fast værktøj `scripts/sandkasse/` (stub.js, dashboard-test.js).
2. ✓ sandkasse.md: må skrive i /tmp/sandkasse, dashboardets sandkasse/ og log/ – intet andet.
3. ✓ Faste felter (maal før testen, tid i ms, agent, godkendtAf) i boss-sandkasse og boss-dashboard. Sandkasse-fanen viser nu "Måler" og "Godkendt".
4. ✓ Regel: når Mads allerede har sagt ja, intet nyt forslag; log + godkendtAf.
5. ✓ Faste testtilfælde: agent med samtale, virksomhed, agent uden samtale; pc lys + mobil mørk.
6. ✓ Testet med det nye værktøj: `[hidden]{display:none!important}` gav 12/12 mod 0/12 og fandt en ny fejl (mikrofon-knappen sås, også hvor diktering ikke virker). Rullet ud.

Nye værktøjer til Sandkassen: `webapp-testing` (anthropics/skills, Apache-2.0) kopieret ind; konto-skillen `skill-creator` (evals + blind A/B) tilknyttet; tdd, diagnosing-bugs og ponytail-review peget ud.
