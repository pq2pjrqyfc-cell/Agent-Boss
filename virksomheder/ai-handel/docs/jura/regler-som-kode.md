# Jura som kode – hvad systemet stopper automatisk

Bygget 15-12-2026 på Mads' ønske ("skrevet ind som kode, så vi er sikre på, at AI følger det").
Reglerne ligger i `src/moneymaker/compliance.py` og håndhæves i `gateway.py`. Ingen AI-rolle kan slå dem fra eller ændre dem (`change_policy` er forbudt). Ændringer kræver en PR og Mads' ja. Tests: `tests/security/test_compliance.py`.

## Hvor tjekket sker

| Handling | Hvem | Tjek | Ved brud |
|---|---|---|---|
| `propose_product` (vores eget AI-motiv) | Product Research | Varemærker/figurer, "i stil med …", kopi, fan art, logo, virkelige personer i titel og billedprompt | Afvist (`compliance`) |
| `propose_product` med `personal: true` | Product Research | Varemærker i titlen | Afvist |
| `publish_listing` | Sales Management | Sælgeroplysninger (navn, CVR, postadresse, e-mail) skal være sat; varer med fortrydelsesret kræver godkendt evidens `withdrawal_function` for kanalen (FAL § 20 a); hele teksten tjekkes (se nedenfor); førpris = laveste pris de seneste 30 dage; prisen gemmes i `price_history` | Afvist (`trader_info` / `compliance`) |
| `publish_marketing` (ny) | Marketing, Content Creation | Hele teksten tjekkes | Afvist |
| `record_customer_design` (ny) | Kun upload-systemet (`system`), aldrig en AI-rolle | Kundens afkrydsning af rettigheder, varemærker i tekst og filnavn, automatisk indholdstjek (flagget, logoer, personer) | `rejected` (kan aldrig frigives) eller `held` (et menneske skal se det) |
| `release_held_design` (ny) | Kun ejeren med passkey | Kun tilbageholdte designs | – |
| `place_supplier_order` | Order Management | Personlige varer kræver et `approved` kundedesign | Afvist (`customer_design`) |

## Teksttjekket (markedsføring og produkttekster)

| Regel | Eksempler, der stoppes | Grundlag |
|---|---|---|
| Varemærker og figurer | Nike, LEGO, Disney, Pokémon, FCK … (ca. 120 navne) | Varemærke- og ophavsret; Printfuls indholdsregler |
| Generelle miljøudsagn | miljøvenlig, bæredygtig, klimaneutral, CO2-neutral, grønnere, øko | Dir. 2024/825, gælder fra 27-09-2026 |
| Falsk hast og knaphed | kun i dag, sidste chance, få tilbage, begrænset antal | Markedsføringsloven bilag 1 (vi har intet lager, så knaphed er aldrig sand) |
| Prisnedsættelse uden gyldig førpris | tilbud, spar, -30 %, udsalg, black friday | Førpris = laveste pris de seneste 30 dage |
| Udokumenterede påstande | bedst, billigst, nr. 1, garanti, 100 %, håndlavet, dansk produceret, økologisk | Markedsføringsloven §§ 5 og 13 (påstande skal kunne dokumenteres) |
| Anmeldelser og stjerner | anmeldelser, ★★★★★, 4,8/5, Trustpilot | Bilag 1 nr. 23 b–c og § 6 b; kun tilladt med godkendt evidens `review_verification` for kanalen. Falske anmeldelser er altid forbudt (`fake_review`) |
| "Gratis" | gratis krus | Kun "gratis/fri fragt" er tilladt (fragten er i prisen) |
| Fratagelse af rettigheder | ingen fortrydelsesret, ingen retur, ingen reklamation | Forbrugeraftaleloven; gælder kun for almindelige varer |
| Personlig vare uden oplysning | Teksten nævner ikke fortrydelsesret | FAL § 18, stk. 2, nr. 3 + oplysningspligt før købet |

## Hvad koden IKKE kan garantere (ærligt)
- Listerne fanger kendte navne og mønstre. Et billede af et ukendt fotografs værk eller en kendt person, som ikke står på listen, kan kun fanges af det automatiske indholdstjek (som udviklingsagenten kobler på) og af kundens erklæring.
- Derfor gælder "fail closed": mangler indholdstjekket, eller er det usikkert, holdes ordren tilbage, til et menneske har set den, eller den refunderes.
- Teksttjekket kan give falske stop (fx "Danmarks" i en neutral sætning). Det er bevidst: et stop koster en omformulering, et lovbrud kan koste en bøde.
- Listerne skal holdes ajour. Jura-rollen foreslår tilføjelser ved hver fast kørsel. Mads godkender via PR.

## Mangler (udviklingsagenten)
1. Upload-flowet: forhåndsvisning, afkrydsning, indholdstjek-adapter, kald til `record_customer_design`, sletning efter 30 dage.
2. Ordrebekræftelse med betingelser, formular og oplysning om personlige varer.
3. Fortrydelsesfunktionen »Fortryd aftale« → »Bekræft fortrydelse« med kvittering straks (FAL § 20 a) og derefter evidens `withdrawal_function` for kanalen.
4. Samtykkeløsning, hvis der nogensinde kommer ikke-nødvendige cookies.
