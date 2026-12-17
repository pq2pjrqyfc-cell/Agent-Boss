# STATUS – AI-handel (Money Maker)

Opdateret 14-12-2026 af udviklingsagenten (AI Business Development Agent) til Agent Boss.
**Kort:** Sikkerhedskernen er bygget og testet lokalt (94 tests grønne, 3 uafhængige QA-runder). Ingen fase er erklæret bestået, fordi gates kræver ejerens handlinger (CVR, bank, aftaler, passkey) og rigtige integrationer. Ingen penge brugt, ingen konti oprettet, intet publiceret.

## Fasegates (PASS / FAIL / BLOCKED / I GANG)

| Fase | Indhold | Status | Begrundelse / evidens |
|---|---|---|---|
| 1 | Specifikation og kravregister | **I GANG – klar til gennemsyn** | `docs/requirements.md` (D01–D25, P01–P12 med test-ID'er). PASS kræver Agent Boss' gennemsyn og ejerens passkey-godkendelse (der findes endnu ingen ejerportal). |
| 2 | Officielle kilder, aftaler, gebyrer, bank, moms, GDPR, GPSR, EPR … | **BLOCKED** | `docs/evidence/fase2-evidens-2026-12-14.md`: mange punkter BEKRÆFTET, men GPSR-operatør, EPR, OSS-tærskel (kun sekundær kilde) m.fl. er UKENDT, og CVR/bank/aftaler er ejerhandlinger (`docs/blokeringer.md` B1–B6, B10). |
| 3 | Database, policy gateway, ejerauth, backup, budget, revisionslog | **Sandkasse færdig – BLOCKED for PASS** | `src/moneymaker/{db,gateway,auth,audit,money}.py`, 55 sikkerhedstests. Mangler: ejerens rigtige passkey på rigtigt domæne (B7/B8), produktionshosting, ekstern beskyttelse af audit, daglig backup-scheduler. |
| 4 | Boss med kø, delegation, retries, QA, rapporter | **Sandkasse delvist** | `orchestration.py` + 9 tests. Mangler: scheduler (dagsrapport 08:00), rigtig AI-kørsel af roller, eskaleringskanal. |
| 5 | 15 roller med kontrakter og test | **Sandkasse delvist** | `roles.py`, 24 skills i `skills/` (genereres fra koden), kontrakttests. Rollerne er ikke kørt med rigtige AI-modeller endnu. |
| 6 | Verificerede liveadaptere | **BLOCKED** | Kræver aftaler og konti (B3–B6). Kun mocks; gatewayen nægter live med mocks (testet). |
| 7 | ≥100 simulerede ordrer, sikkerhed, dubletter, refundering, afstemning, backup/restore, nødstop | **Simulering kørt – kan ikke bestå før fase 6** | 120 ordrer, seed 20261214, simuleret tid: 0 overtræk (laveste bank 430 kr.), 0 dobbeltbestillinger, 0 ubalancerede posteringer, hash-kæde intakt; 25 leveret, 87 refunderet (71 pga. manglende midler) (`docs/evidence/simulation_seed20261214.json`). Specifikationen kræver også test af rigtig leverandørintegration. |
| 8 | Kontrolleret livepilot | **BLOCKED** | Forudsætter fase 1–7 PASS. |

## Implementeret (sandkasse)
- Policy gateway med P01–P12 håndhævet i kode og database (CHECK, triggere, BEGIN IMMEDIATE).
- Ejerverificering med WebAuthn/passkeys (py_webauthn 3.0.1): bundet til handlingens hash, origin, RP ID, udløb, engangsbrug og Face ID/PIN. Chatbeskeder og prompts kan ikke give rettigheder.
- Likviditet: kun afstemte bankmidler fra bankfeed tæller; reservationer, sikkerhedsreserve, skyldig moms og returreserve trækkes fra; negativ saldo ⇒ automatisk nødstop.
- Ordre-saga med outbox, idempotens, tilstandsmaskine og afstemning før retry.
- Nødstop: stopper nye risikohandlinger og leverandørkald; refundering og kundeservice virker; kun ejer genstarter.
- Append-only revisionslog med hash-kæde og redaction.
- Opgavekø med budget, allowlist, retries, eskalering og uafhængig QA (rolle slås op i DB).
- 15 roller + Boss med mindst mulige rettigheder; skill-filer genereres fra den håndhævede kode.

## Tests (faktiske kørsler 14-12-2026)
- `python -m unittest discover -s tests -t .` → **94 tests, OK** (unit 19, security 60, integration 5, simulation 10). Log: `docs/evidence/testkoersel_2026-12-14.txt`.
- Original prototype: 8/8 OK (`prototype/testresultat_2026-12-14.txt`).
- Fejlede undervejs og rettet: 2 kritiske, 7 høje og 13 mellem/lave fund fra tre uafhængige QA-runder (`docs/qa/qa-rapport-2026-12-14.md`), plus egne fund (refundering sendte stadig ordren til leverandør; moms blev ikke holdt tilbage).

## Økonomi
- Brugt: **0 kr.** Ingen konti, abonnementer, domæner eller API-nøgler oprettet.
- Ressourceforbrug: Claude-sessioner (udvikling + 1 research- og 3 QA-specialister) inden for Mads' eksisterende abonnement.

## Afvigelser fra projektgrundlaget
- `AI_Virksomhed_Udviklingspakke.zip` blev ikke uploadet. Prototype, tests og research er hentet fra bilagene i handoff-dokumentet og genkørt.
- Valuta: kun DKK-øre indtil der findes en verificeret valutakilde (D12 internationalt salg er derfor begrænset i sandkassen).
- Claude-sessioner er ikke en 24/7-runtime. 24/7, 99,9 % oppetid og 98 % automation er mål, ikke opnået.

## Resterende risici
- **Nye lovkrav (15-12):** L01 digital "Fortryd køb"-knap med kvittering (FAL § 20 a) og L02 forbud mod udokumenterede grønne udsagn – se docs/requirements.md. Skal være på plads før salg.
- Runde 3-rettelserne er dækket af regressionstests, men ikke genreviewet uafhængigt.
- **Langsom start:** for at undgå overtræk holdes hele kundebeløbet tilbage i 30-dages returvinduet. Med 1.000 kr. kan der kun finansieres ca. 8 ordrer ad gangen i starten. Kan lempes med dokumenterede returrater (ejerbeslutning).
- Ingen rigtig ejerportal endnu (passkey kræver domæne).
- Juridiske UKENDT-punkter (GPSR, EPR, OSS-tærskel) kan ændre produktvalg.

## Næste opgaver (uden ejer)
1. QA runde 4 på runde 3-rettelserne.
2. Fase 4: scheduler-uafhængig dagsrapport-generator og eskaleringslog til Agent Boss-dashboardet.
3. Fase 5: kør hver rolle med en rigtig (billig) model mod en sandkasseopgave og mål output mod kontrakten.
4. Fase 2: genlæs UKENDT-punkter på officielle sider (GPSR-tekst, OSS 10.000 EUR, EPR for fjernsælgere).
5. Ejerportal (statisk side + WebAuthn) klar til den dag, B7 er løst.

## Kritiske blokeringer
Se `docs/blokeringer.md` (B1–B12). Ingen kritiske sikkerhedshændelser.
