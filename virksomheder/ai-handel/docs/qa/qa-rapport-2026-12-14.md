# Uafhængig QA – 14-12-2026

QA blev udført af separate reviewer-agenter, der ikke skrev koden, og som kun måtte læse og probe (ingen ændringer i repoet).

## Runde 1 (11 fund) – alle rettet
| Alvor | Fund | Rettelse | Regressionstest |
|---|---|---|---|
| Kritisk | Finance kunne skrive opdigtede, afstemte bankposter (ubegrænset "kapital") | Kun bankfeed (`system`) skriver bankposter; fortegn pr. type; payout skal matche betalt ordre; ejerkapital afstemmes via `reconcile_owner_capital` | test_bank_entries_only_from_bank_feed_with_correct_sign |
| Kritisk | Refundering frigav reservation efter afsendelse → overtræk uden nødstop; ingen outbox-tilstandsmaskine | `OUTBOX_NEXT`; bekræftelse kræver aktiv reservation; alle bankskrivninger går via `_bank()` med auto-nødstop | test_refund_after_send_keeps_reservation, test_outbox_state_machine |
| Høj | Uventede fejl sprang revisionslog over | Catch-all → logget afvisning | test_type_confusion_rejected_and_audited |
| Høj | Marginkontrol brugte agentens moms/gebyr/returreserve | Server beregner moms, returreserve; gebyr fra PSP-webhook | test_agent_supplied_vat_and_fees_ignored |
| Høj | Refundering efter udbetaling efterlod pengene som disponible | Negativ bankpost ved refundering | test_refund_after_payout_reduces_funds |
| Høj | Outbox-worker ignorerede nødstop og live-gate | Tjek i `run_outbox`, mode gemt i outbox | test_outbox_worker_respects_stop_and_live |
| Mellem | Privat udbetaling trak ikke penge; webshop-forbud kun eksakt match; typeforvirring (bool/float/str); tom handler; redaction-huller | Rettet | test_private_payout_debits, test_subscription_allowlist, test_audit_append_only_and_redacted |

## Runde 2 (verifikation): 9 af 11 bestået, 6 nye fund – alle rettet
| Alvor | Fund | Rettelse | Test |
|---|---|---|---|
| Høj | QA kunne selv vælge momssats | Momssats læses fra godkendt `vat`-evidens (Legal opretter, QA godkender) | test_vat_rate_comes_from_evidence_not_qa |
| Høj | Valuta ikke kontrolleret | Kun DKK-øre (DB CHECK + gateway) indtil verificeret FX-adapter | test_only_dkk |
| Høj | Mock kunne udføre live-ordre | Live-gate tjekkes mod den adapter, der faktisk bruges | test_mock_never_runs_live_order |
| Mellem | 1-øre-refundering frigav moms/returreserve | `refunded_ore`; status først `refunded` ved fuld refundering | test_partial_refund_keeps_reserves |
| Mellem | AI-rolle kunne selv melde leverandørsvar | Kun `system` (adapter-worker) | test_ai_roles_cannot_report_supplier_results |
| Mellem | Opgave-QA stolede på påstået rolle | Rolle slås op i DB | test_claimed_role_is_ignored |
| Lav | Fragt op til 1.000 kr., evidens uden øvre gyldighed, worker stoppede ved én afvisning | Fragt ≤200 kr., evidens ≤400 dage, worker fortsætter | dækket af suite |

**Ikke gjort endnu:** en tredje uafhængig runde på runde 2-rettelserne. De er dækket af nye regressionstests skrevet af udviklingsagenten (ikke uafhængigt). Anbefales før fase 3 erklæres bestået.
