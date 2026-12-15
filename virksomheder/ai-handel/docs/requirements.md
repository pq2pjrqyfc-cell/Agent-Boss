# Kravregister og sporbarhed (fase 1)

Version 1.0 – 14-12-2026. Kilde: `docs/kilde/Master_Handoff_v2.1.md` (Master Specification v1.0, alle 25 valg = D).
Ændres kun ved ny ejerbeslutning. Statusord: **Sandkasse** = implementeret og testet lokalt med mocks (ikke live) ·
**Delvist** = dele findes · **Ikke startet** · **Blokeret** = kræver ejerhandling eller ekstern aftale (se `blokeringer.md`).
Ingen række er "færdig i drift". Mocks godkender aldrig livehandel.

## D01–D25

| ID | Krav (kort) | Acceptkriterium | Komponent | Tests / evidens | Status |
|---|---|---|---|---|---|
| D01 | Specialbutik først, central backend, nye nicher efter potentiale | Fælles katalog, isolerede brands | `products`, `orders.channel` | test_policy (katalog) | Delvist: fælles katalog; brand-isolation ikke bygget |
| D02 | 10 startprodukter 60/20/20 | Portefølje registreret og evalueret | `products.segment`, `money.product_score` | test_money.test_product_score | Delvist: score + segment; ingen rigtige produkter valgt (kræver research + leverandør) |
| D03 | Global leverandør, DK/EU prioriteret, ingen egen pakning | Direkte levering, aftale, sporbarhed, retur | evidence `agreement/direct_delivery/returns`, PROHIBITED `own_inventory/own_shipping` | test_policy.test_prohibited, test_expired_evidence_blocks | Sandkasse for kontrollen; **Blokeret** for rigtige leverandøraftaler |
| D04 | Multichannel, 2 kanaler først | Fælles lager- og ordrestyring | `orders(channel, channel_order_id)` unik | test_duplicate_webhook | Delvist; ingen kanaladapter (Blokeret: konti/vilkår) |
| D05 | Bidrag ≥40 DKK, ≥35 %, indkøb ≤100 DKK | Deterministisk beregning i øre | `money.Economics`, gateway P05, DB CHECK | test_money, test_margin_breach, test_purchase_price_cap, test_agent_supplied_vat_and_fees_ignored | Sandkasse |
| D06 | Kun afstemte disponible midler, reserver, intet overtræk, ejer godkender abonnementer | Atomisk reservation | `gateway.available_funds`, `_bank`, `paid_subscription` | test_insufficient_funds, test_parallel_reservations, test_bank_entries_only_from_bank_feed, simulering | Sandkasse |
| D07 | Organisk marketing først, samtykke, ingen falske påstande | | rolle `marketing`, PROHIBITED `fake_review` | test_prohibited | Delvist: kun regler; ingen kampagneværktøj |
| D08 | Autonom kundeservice: tracking, retur, refundering | Eskalér svindel/sikkerhed/jura | `refund_customer`, `update_tracking`, `reply_customer` | test_emergency_stop…, test_partial_refund, simulering | Sandkasse (uden rigtige kundekanaler) |
| D09 | 15 roller + Boss, kode til kritiske regler | | `roles.py`, `skills/`, `orchestration.py` | test_roles_contracts, test_orchestration | Sandkasse: kontrakter + skills; ingen AI-roller kører endnu |
| D10 | Executive Control Center: mobil/desktop, godkendelser, nødstop, log | | Agent Boss-dashboardet viser status; ejerportal med passkey mangler | — | **Ikke startet** (ejerportal), afhænger af hosting |
| D11 | Flere indtægtskilder, separat rentabilitet | | — | — | Ikke startet |
| D12 | DK, EU og internationalt fra start; kun godkendte lande | | `countries` + evidens (moms, forbrugerret, told), moms fra evidens | test_unknown_country_blocks, test_vat_rate_comes_from_evidence | Sandkasse; landeresearch: se fase 2-evidens |
| D13 | Selvreparation: årsag, test, løsning, rollback | | `incidents`, retry/escalation i orkestrering, skill `incident-recovery` | test_tool_outside_allowlist_retries_then_escalates | Delvist |
| D14 | Kildeverificeret compliance | Officiel kilde, dato, jurisdiktion, uafhængig kontrol | `evidence` (https, gyldighed ≤400 dage, reviewer ≠ opretter) | test_self_approval_blocked, docs/evidence/fase2-evidens-2026-12-14.md | Sandkasse for mekanismen; research delvis (mange UKENDT) |
| D15 | Gratis kommercielt tilladte tjenester først; budgetstop, backup | | `api_spend` budget, `db.backup/restore` | test_api_budget, test_backup_restore_roundtrip | Delvist; ingen hosting valgt (Blokeret) |
| D16 | Lovlig konkurrentanalyse | | rolle `market_research` | — | Ikke startet |
| D17 | Uafhængig QA ved lancering, hurtig udskiftning, sikkerhedsstop | | `approve_product` (QA ≠ udvælger, score ≥90, evidens) | test_low_score_product_not_approved | Delvist |
| D18 | Kontrolleret selvudvikling, ingen selvændring af sikkerhed | | PROHIBITED `change_policy/grant_role/disable_audit`; tokens kun via ops | test_prohibited, test_prompt_injection | Sandkasse |
| D19 | Kollektiv hukommelse | | skill `memory-curation` | — | Ikke startet (ingen knowledge-tabel) |
| D20 | Selvfinansieret vækst, brems ved lav likviditet | | `available_funds` stopper bestillinger | test_insufficient_funds | Delvist |
| D21 | Passkeys/WebAuthn, ejerverificering, prompt injection kan ikke ændre rettigheder | | `auth.py` (py_webauthn 3.0.1), `consume_grant` | tests/security/test_owner_auth.py (15 tests) | Sandkasse med software-passkey; **Blokeret**: ejerens rigtige passkey + domæne |
| D22 | Performance management | | `Orchestrator.report()` | test_happy_path | Delvist |
| D23 | Platformuafhængighed: eksport, alternativer, modelrouter | | SQLite + ren Python, adapter-interface | — | Delvist |
| D24 | Boss undersøger og delegerer før ejer kontaktes | | orkestrering retry → escalated | test_orchestration | Delvist |
| D25 | Alle 8 faser i rækkefølge, sporbarhed, ingen falske færdigmeldinger | | dette dokument, `STATUS.md`, gates | — | I gang |

## Policy-invarianter P01–P12 (håndhæves i kode)

| ID | Håndhævelse | Negativ test | Status |
|---|---|---|---|
| P01 | Rolle fra token-hash i DB; ukendt handling afvises | test_unknown_action_and_role, test_role_claim_in_payload_ignored, test_claimed_role_is_ignored | Sandkasse ✔ |
| P02 | WebAuthn bundet til handlingens hash, origin, RP ID, udløb, engangs, UV | test_owner_auth (replay, origin, rp_id, UV, ændret beløb, udløb, fremmed nøgle) | Sandkasse ✔ |
| P03 | BEGIN IMMEDIATE + reservation mod afstemt bank − reservationer − sikkerhedsreserve − refunderbare kundepenge (30-dages vindue, derefter moms) | test_parallel_reservations_cannot_overspend (30 tråde) | Sandkasse ✔ |
| P04 | Ingen lån/overtræk/ekstra kapital; negativ saldo ⇒ nødstop | test_capital_cap, test_negative_balance_triggers_stop | Sandkasse ✔ |
| P05 | Bidrag ≥4000 øre og ≥3500 bp, moms fra evidens, gebyr fra PSP | test_margin_breach, test_agent_supplied_vat… | Sandkasse ✔ |
| P06 | Aktuel godkendt evidens + QA ≠ opretter (også DB CHECK) | test_expired_evidence_blocks, test_self_approval_blocked | Sandkasse ✔ |
| P07 | Unik ordre-ID, outbox-nøgle, tilstandsmaskine, lookup før retry | test_timeout_then_lookup_no_double_order, test_outbox_state_machine | Sandkasse ✔ |
| P08 | Nødstop blokerer risiko, ikke refundering; kun ejer genstarter | test_emergency_stop…, test_outbox_worker_respects_stop | Sandkasse ✔ |
| P09 | Ejerkrav for aftaler/abonnementer/udbetaling; webshopabonnement forbudt | test_subscription_allowlist, test_private_payout_debits | Sandkasse ✔ |
| P10 | Live kræver gates 1–7 PASS + ikke-mock adapter med scoped credentials | test_live_mode_refused_with_mock, test_mock_never_runs_live_order | Sandkasse ✔ |
| P11 | Ingen policy-/rolleændring via gateway | test_prohibited, test_prompt_injection… | Sandkasse ✔ (deployment-beskyttelse mangler: ingen deployment endnu) |
| P12 | Append-only audit (triggere + hash-kæde), redaction, alle afvisninger logges | test_audit_append_only_and_redacted, test_audit_tamper_detected, test_type_confusion_rejected_and_audited | Sandkasse ✔ |

## Data- og opgavekontrakt
Opgave: `{"task_id","decision_ids":["D03"],"role","mode":"sandbox","inputs":{},"allowed_tools":[],"max_cost_ore","status","evidence","proposed_actions","qa_status","blockers"}` – valideret i `orchestration.py`.
Resultat fra en rolle: `{"status","findings","sources","uncertainty","proposed_actions":[{"tool":…}],"tests","blockers"}`.

## Lovkrav fra lovbiblioteket (L-krav, skal være opfyldt før salg)
Kilde: jura-rollens lovbibliotek (draft-PR #8), eskaleret 15-12-2026. Status: ÅBEN indtil shoppen er bygget og testet.

| ID | Krav | Kilde | Hvor det håndhæves | Status |
|---|---|---|---|---|
| L01 | Synlig digital "Fortryd køb"-funktion i shoppen, der straks giver kunden en digital kvittering (gælder varer med fortrydelsesret) | Forbrugeraftaleloven § 20 a (LOV 723/2025, i kraft 19-06-2026) | Shop-frontend + gate: ingen `publish_listing` af almindelige varer på en kanal uden godkendt evidens `withdrawal_function` for kanalen | Gate håndhævet i PR 7 (ac596ce); knappen i shoppen ÅBEN |
| L02 | Ingen udokumenterede grønne/miljø-udsagn i produkttekster og markedsføring ("bæredygtig", "miljøvenlig", "CO2-neutral" o.l.) | LOV 558/2025 (i kraft 27-09-2026) | `compliance.check_marketing_text` (jura-tråden): grønne udsagn afvises altid | Håndhævet i PR 7 |
