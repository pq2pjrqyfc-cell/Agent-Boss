# Fase 2 - evidens fra officielle kilder (juridik, compliance, integrationer)

Dato kontrolleret: 2026-12-14. Kun research af offentlige sider; intet er købt, oprettet eller tilmeldt.
Statusmærker: BEKRÆFTET = set på officiel side (myndighed/EU/udbyderens egen side) · UDLEDT = sluttet ud fra officiel tekst · UKENDT = ikke fundet/ikke læst.
Forbehold: sideindhold er læst via et fetch-værktøj, der opsummerer siden (nogle svar er "stored copy"). Tal, der skal bruges til beslutning, bør genlæses direkte på siden før handling. Sekundære kilder (PwC, BDO, Dinero-tips, Tænk) er markeret og tæller ikke som BEKRÆFTET alene.

## Kort resumé

- Enkeltmandsvirksomhed kan registreres gratis på virk.dk (MitID); moms-registreringspligt ved over 50.000 kr. momspligtigt salg pr. kalenderår. Digital bogføring er pligtigt for personligt ejede virksomheder først ved omsætning over 300.000 kr. i to på hinanden følgende år (fra 1.1.2026).
- Etsy tillader IKKE dropshipping (undtagen håndværks- og festartikler); print-on-demand via produktionspartner er tilladt kun for egne designs/kundetilpasning. Generisk dropshipping på Etsy er blokeret.
- Stripe DK: 1,5 % + 1,80 kr. (EØS-kort), ingen oprettelses- eller månedsgebyr på Payments. Flatpay Online findes: 0 kr./md., 0,99 % EU-kort / 2,79 % ikke-EU.
- Cloudflare Workers gratis: 100.000 requests/dag, 10 ms CPU; D1 gratis: 5 mio. rækker læst/dag, 100.000 skrevet/dag, 5 GB. Supabase gratis pauser ved lav aktivitet over 7 dage. GitHub Pages må IKKE bruges til kommercielle sider/e-handel.
- Shopify har fast månedsgebyr (laveste 29 USD/md. ved årlig betaling) = udelukket af reglen.
- Største uafklarede: GPSR-ansvarlig operatør for dropshipping-varer (UKENDT på officiel side her), EPR-emballage for fjernsælger (UKENDT), Dinero API-adgang pr. plan (UKENDT), eBay Danmark-gebyrer (UKENDT).

## 1. Tidligere citerede punkter

| # | Påstand | Officiel URL | Jurisdiktion | Relevans | Status | Blokerer / ejerhandling |
|---|---|---|---|---|---|---|
| 1.1 | Etsy tillader ikke dropshipping, undtagen håndværks- og festartikler; videresalg forbudt med undtagelser (vintage >20 år, gavekurve). Produktionspartner (inkl. POD) tilladt for sælgerens egne designs eller købers tilpasning. | https://help.etsy.com/hc/en-us/articles/23948763872151 | Etsy global | Høj hvis Etsy bruges | BEKRÆFTET | Blokerer generisk dropshipping på Etsy. Krav om oplysning om produktionspartner: UKENDT (side nævner artiklen "Working with Production Partners", ikke læst). |
| 1.2 | Digitale varer på Etsy skal være lavet/designet af sælger; maks. 5 filer á 20 MB. | https://help.etsy.com/hc/en-us/articles/115015628347 | Etsy | Digitale produkter | BEKRÆFTET | Begrænser videresalg af andres digitale filer. |
| 1.3 | GPSR (Forordning 2023/988): varer solgt online skal have en EU-baseret økonomisk operatør (producent/importør/bemyndiget repræsentant). Den tilsvarende regel i forordning 2019/1020 art. 4 (gældende fra 16.7.2021) kræver, at operatørens navn og postadresse står på produkt/emballage/pakke/medfølgende dokument. | Kommissionens vejledning til art. 4 (2019/1020): https://webgate.ec.europa.eu/circabc-ewpp/rest/download/b4413616-24f7-42d4-96bc-addef49335ce ; GPSR-tekst: https://eur-lex.europa.eu/eli/reg/2023/988 | EU | Høj: POD/dropshipping fra tredjelandsproducenter | UDLEDT for GPSR (den læste officielle side handlede om 2019/1020 art. 4, ikke GPSR; GPSR-sidens indhold kunne ikke hentes). GPSR gældende fra 13.12.2024 er UKENDT på officiel side her (kendt fra almen viden, ikke verificeret her). | Blokerer: salg af fysiske varer uden identificeret EU-operatør. Ejer skal afklare med leverandør (fx Printful/Gelato) hvem der er operatør og om mærkning/produktside-oplysninger leveres. |
| 1.4 | 14 dages fortrydelsesret ved onlinekøb uden begrundelse; fra levering (varer). Undtagelser: skræddersyede/personliggjorte varer, digitalt indhold hvor download er påbegyndt efter udtrykkeligt afkald, åbnede forseglede medier m.fl. Forbrugeren betaler returfragt, hvis sælger ikke har oplyst om omkostning. | https://europa.eu/youreurope/citizens/consumers/shopping/returns/index_da.htm | EU/DK | Høj | BEKRÆFTET (refusionsfrist ikke på siden: UKENDT her) | Krav: webshop skal have fortrydelsesvilkår/-formular og korrekt afkaldstekst for digitale varer. POD-varer med kundens eget tryk kan være undtaget, men almindeligt tryk på standardvarer er sandsynligvis ikke (UDLEDT). Kræver juridisk gennemlæsning af handelsbetingelser. |
| 1.5 | Cloudflare Workers Free: 100.000 requests/dag (nulstilles 00:00 UTC), 10 ms CPU pr. request, 50 subrequests, 100 Workers pr. konto. D1 Free: 5 mio. rækker læst/dag, 100.000 rækker skrevet/dag, 5 GB, 10 databaser. | https://developers.cloudflare.com/workers/platform/limits/ og https://developers.cloudflare.com/workers/platform/pricing/ | Global | Teknisk hosting | BEKRÆFTET | Over grænsen: fejl 1027. Ikke en juridisk blokering. |
| 1.6 | Supabase Free: projekter pauses ved lav aktivitet over 7 dage; advarsel ca. 1 uge før; kan gendannes op til 1 år (siden er selvmodsigende: anker siger 90 dage, tekst siger 1 år). Betalte projekter pauses ikke. | https://supabase.com/docs/guides/platform/free-project-pausing | Global | Backend/database | BEKRÆFTET (restore-vindue uklart) | Gratis Supabase er uegnet til produktion uden aktivitet; ikke kommerciel-forbud fundet (vilkår ikke læst: UKENDT). |

## 2. Dansk virksomhedsregistrering og moms

| # | Påstand | URL | Jurisd. | Relevans | Status | Blokerer / ejerhandling |
|---|---|---|---|---|---|---|
| 2.1 | Registrering af personligt ejet virksomhed (enkeltmandsvirksomhed) på virk.dk er gratis; gebyr kun for kapitalselskaber (A/S, ApS). | https://virk.dk/startvirksomhed | DK | Høj | BEKRÆFTET | Ejer: oprette CVR. |
| 2.2 | Ved registrering på virk.dk ("Start virksomhed" -> "Start selvbetjening") logges ind med MitID. | https://skat.dk/erhverv/moms/moms-saadan-goer-du/saadan-registrerer-du-din-virksomhed-for-moms | DK | Høj | BEKRÆFTET (på skat.dk-siden; virk.dk-siden nævnte ikke MitID) | Ejerhandling: kun ejer kan logge ind med eget MitID. |
| 2.3 | Momsregistreringspligt når momspligtigt salg overstiger 50.000 kr. inden for et kalenderår; under er registrering frivillig. Efter registrering skal der indberettes i TastSelv Erhverv, også nulindberetning. Skat.dk nævner ingen gebyr. | samme som 2.2 | DK | Høj | BEKRÆFTET | Ejer: momsregistrering via virk.dk (MitID). Salg ud af EU/eksport og OSS kan ændre billedet (se 3). |
| 2.4 | Bogføringsloven: digital bogføring (registreret system) pligtig fra 1.1.2026 for personligt ejede virksomheder og foreninger kun hvis omsætning >300.000 kr. i to på hinanden følgende år. Eksisterende bogførings- og momsregler gælder uanset. | https://www.danskerhverv.dk/presse-og-nyheder/nyheder/2025/april/digital-bogforing-bliver-ogsa-obligatorisk-for-personligt-ejede-virksomheder-og-for-eninger-fra-1.-januar-2026 (brancheorg.); https://dinero.dk/ny-bogfoeringslov/virksomhedstyper/ (udbyder) | DK | Middel | BEKRÆFTET af sekundære kilder; officiel Erhvervsstyrelsen/retsinformation-tekst IKKE læst = UDLEDT officielt | Ikke blokerende ved opstart (<300.000 kr.), men bogføring/5 års opbevaring gælder fra start (5 år: UKENDT her). |

## 3. EU OSS / IOSS

| # | Påstand | URL | Status | Note |
|---|---|---|---|---|
| 3.1 | EU-ordningen (OSS) kan bruges af EU-virksomheder til fjernsalg af varer til forbrugere i andre EU-lande; registrering via skat.dk; rapportering til Skattestyrelsen. | https://skat.dk/erhverv/moms/moms-ved-handel-med-udlandet/moms-ved-salg-til-private/salg-til-private-i-eu/moms-one-stop-shop/saerordninger/om-eu-ordningen | BEKRÆFTET | Skat.dk-siden nævner IKKE 10.000 EUR. |
| 3.2 | 10.000 EUR (ekskl. moms) EU-samlet tærskel for fjernsalg til private; over den opkræves moms efter køberlandets sats. | PwC (sekundær): https://www.pwc.dk/da/momsvejledningen/moms-og-handel-med-udlandet/salg-af-varer-og-ydelser-til-private-i-andre-eu-lande.html | UDLEDT (kun sekundær kilde; officiel EU/skat.dk-side ikke hentet) | Genlæs på info.skat.dk / Kommissionens OSS-side før brug. |
| 3.3 | IOSS (Importordningen): forsendelser med reel værdi højst 150 EUR sendt direkte fra tredjeland; IOSS-nummer angives på toldangivelsen. Varer på lager i EU er ikke omfattet. | https://skat.dk/erhverv/moms/moms-ved-handel-med-udlandet/moms-ved-salg-til-private/salg-til-private-i-eu/moms-one-stop-shop/saerordninger/om-importordningen | BEKRÆFTET | Siden nævner også ny told på 3 EUR på varer fra tredjelands-webshops fra 1.7.2026 (som stået på siden; detaljer ikke verificeret). Relevant for POD fra fx USA til EU-kunder. |

Ejerhandling: OSS/IOSS-registrering er på skat.dk (MitID); ikke nødvendig før momsregistrering og salg til andre EU-lande.

## 4. Danske forbruger- og markedsføringsregler

| # | Påstand | URL | Status | Note |
|---|---|---|---|---|
| 4.1 | Fortrydelsesret i forbrugeraftaleloven (14 dage fjernsalg) | EU-side i 1.4; lov: https://www.retsinformation.dk (Forbrugeraftaleloven, ikke åbnet) | BEKRÆFTET for EU-reglen; dansk lovtekst UKENDT (ikke læst) | |
| 4.2 | Markedsføringsloven § 10: direkte markedsføring via e-mail/SMS kræver forudgående samtykke (frivilligt, informeret, utvetydigt, specifikt, dokumenterbart; ingen forhåndsafkrydsning). Undtagelse for eksisterende kunder (§ 10, stk. 2) kun for egne lignende varer, hvis tydeligt oplyst ved salget og med nem framelding. | https://forbrugerombudsmanden.dk/media/bjajzdv1/vejledning-om-spamforbuddet-2021-a.pdf | BEKRÆFTET | Blokerer nyhedsbrev/e-mail-marketing uden samtykkeløsning. |
| 4.3 | Falske anmeldelser/brugeranmeldelser: Forbrugerombudsmandens retningslinjer findes (2016); indhold ikke læst. | https://forbrugerombudsmanden.dk/media/46465/2016-retningslinjer-om-offentliggoerelse-af-brugeranmeldelser.pdf | UKENDT (kun fundet, ikke læst) | Regel: ingen opdigtede/købte anmeldelser (UDLEDT, bør verificeres). |
| 4.4 | E-mærket er ikke lovpligtigt | - | UKENDT (ikke fundet på officiel side) | Ingen officiel kilde hentet; antagelse. |

## 5. EPR emballage (Danmark)

| # | Påstand | URL | Status | Note |
|---|---|---|---|---|
| 5.1 | Producent = den, der først gør emballage/engangsplast/fyldt emballage tilgængelig på det danske marked; "som udgangspunkt ingen fritagelser eller bagatelgrænser". Mikrovirksomheder (<10 ansatte, omsætning <=15 mio. kr.) kan under visse betingelser være fritaget for emballage, ikke ved egen import/produktion; ingen fritagelse for engangsplast. Forpligtelser: registrering hos Dansk Producentansvar (DPA), gebyrer, kollektiv ordning, indberetning. | https://www.bdo.dk/da-dk/faglig-info/brancher/energi-og-forsyning/producentansvar-pa-emballage-og-engangsplast (sekundær, BDO) | UDLEDT (sekundær) | Siden nævner ikke fjernsælgere. |
| 5.2 | Bekendtgørelsen om engangsplast (retsinformation 2025/882): udenlandsk fjernsælger, der professionelt sælger engangsplastprodukter i Danmark, er "producent". Gælder engangsplast, ikke generel emballage. | https://www.retsinformation.dk/eli/lta/2025/882/pdf | BEKRÆFTET for engangsplast; UKENDT for generel emballage | |
| 5.3 | Fra 12.8.2026 nye emballagekrav (PFAS, tungmetaller, mærkning, overensstemmelseserklæring); importører uden slutbruger-status overtager emballagemængder. | https://mst.dk/media/r3nmavcz/slides-fra-webinar-12-juni-2026-emballagekrav-som-virksomheder-skal-efterleve-fra-den-12-august-2026.pdf | BEKRÆFTET (webinar-slides) | Fjernsælger/tærskler ikke nævnt. |

Samlet: om en dansk dropshipper, hvor leverandøren pakker i udlandet, er "producent" af emballage: UKENDT. Ejer bør spørge Miljøstyrelsen/Dansk Producentansvar, før der sendes pakker til Danmark under eget navn.

## 6. Betaling

| # | Påstand | URL | Status | Note |
|---|---|---|---|---|
| 6.1 | Stripe Danmark, Payments: EØS-kort 1,5 % + 1,80 kr.; UK-kort 2,5 % + 1,80 kr.; internationale kort online: sats ikke fundet på siden (2,9 % + 0,75 kr. gælder kun Terminal). Ingen månedsgebyr for Payments, ingen oprettelsesgebyr. Tillægsprodukter: Radar fra 70 kr./md., Tax fra 620 kr./md. | https://stripe.com/dk/pricing | BEKRÆFTET (international online sats UKENDT) | Ejerhandling: Stripe-konto kræver KYC/identitet og bankkonto (ejer). |
| 6.2 | Flatpay Online findes: 0 kr./md.; 0,99 % for danske/EU-kort, 2,79 % for ikke-EU-kort; MobilePay 49 kr./md. + 0,99 kr./transaktion (Dansk side). Plugins (WooCommerce m.fl.) og API-nøgle til andre webshops; understøtter MobilePay, Vipps, Apple Pay. | https://flatpay.com/products/online-payments og https://help.flatpay.com/en/support/solutions/articles/201000042459-online-payment-information | BEKRÆFTET | Krav til godkendelse/afslag (underwriting): UKENDT. Bank-KYC/kontrakt = ejer. Er et sammenligningstal fra Flatpay selv (feb. 2024) markedsføring, ikke bevis. |
| 6.3 | Vipps/MobilePay online som betalingsmetode via ovenstående PSP'er | - | UDLEDT | Egen aftale ikke undersøgt. |

## 7. Bogføring

| # | Påstand | URL | Status | Note |
|---|---|---|---|---|
| 7.1 | Dinero: Starter 0 kr./md. gratis op til 100.000 kr. omsætning pr. 12 mdr.; Starter+ 245 kr./md. (årlig; 297 månedlig); Pro 345 (397); Total 545 kr./md. (årlig). 30 dages Pro-prøve for nye. | https://dinero.dk/priser | BEKRÆFTET | Gratisplan stopper ved 100.000 kr. omsætning, så ikke permanent gratis. |
| 7.2 | Dinero API-adgang pr. plan | - | UKENDT (prisside nævner kun link til udviklersite og MCP-adgang) | Skal verificeres på dinero.dk/developer. |
| 7.3 | Bogføringslovens tærskler | se 2.4 | se 2.4 | |

## 8. Gratis hosting og kommerciel brug

| # | Påstand | URL | Status | Note |
|---|---|---|---|---|
| 8.1 | GitHub Pages må ikke bruges til kommercielle sider, herunder online forretning, e-handel eller SaaS; ikke til følsomme transaktioner (kodeord/kortnumre). Grænser: 1 GB site, 100 GB/md. soft bandwidth, 10 builds/time soft. | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | BEKRÆFTET | BLOKERER GitHub Pages som webshop-hosting. |
| 8.2 | Cloudflare Workers/D1 gratisgrænser | se 1.5 | BEKRÆFTET | Cloudflares vilkår om kommerciel brug af Free-planen ikke læst: UKENDT. |
| 8.3 | Supabase Free kommerciel brug | - | UKENDT | Vilkår ikke læst. |

## 9. POD/dropshipping-leverandører (faktuelt, ingen konto oprettet)

| Leverandør | Prismodel | EU-produktion | API | Status |
|---|---|---|---|---|
| Printful | Gratis plan, intet månedsgebyr, betaler pr. ordre; Growth 24,99 USD/md. (gratis ved 12.000 USD/år salg). https://www.printful.com/pricing | Siden nævner ingen EU-lokationer: UKENDT | Officiel API-dok: https://developers.printful.com/docs/ ; Private Token (egen butik), 120 kald/min.; om API er gratis: UKENDT på siden | BEKRÆFTET (pris), EU UKENDT |
| Gelato | Gratis tilmelding, ingen provision, betal pr. ordre; abonnementer giver rabat. https://www.gelato.com/pricing | "Producerer nærmest kunden" via partnere; konkrete EU-lande ikke på siden: UDLEDT | https://developers.gelato.com/docs/get-started (opret ordre POST order.gelatoapis.com/v4/orders, X-API-KEY); gratis API-nøgle: UKENDT | BEKRÆFTET (pris/API-eksistens) |
| Printify | Gratis plan 0 USD; Premium 39 USD/md. (24,99 ved årlig). https://printify.com/pricing/ | Siden nævner 70+ print providers, ingen EU-liste: UKENDT | Custom API kun Enterprise ifølge prissiden; offentlig API-side findes (ikke læst) | BEKRÆFTET (pris), API-vilkår UKENDT |

Bemærk GPSR: ansvarlig EU-operatør pr. leverandør er UKENDT (se 1.3).

## 10. Markedspladser

| # | Påstand | URL | Status | Note |
|---|---|---|---|---|
| 10.1 | Shopify har fast månedsgebyr: Basic 29 USD/md. (årlig) eller 39 (månedlig); Grow 79/105; Advanced 299/399; Plus fra 2.300. Ingen gratisplan (Agentic 0 USD/md. men 2,9 % + 30 cent pr. salg i AI-kanaler). Prøve: 3 dage gratis, derefter 1 USD/md. i 3 mdr. | https://www.shopify.com/pricing | BEKRÆFTET | Udelukket af reglen om ingen faste webshop-abonnementer. |
| 10.2 | Etsy: listingsgebyr 0,20 USD pr. listing (4 mdr.); transaktionsgebyr 6,5 % (af pris + fragt + gaveindpakning); betalingsgebyr afhænger af bankland; regulatorisk gebyr varierer pr. land (dansk sats ikke på siden); oprettelsesgebyr "kan" kræves (beløb ikke angivet). | https://www.etsy.com/legal/fees | BEKRÆFTET (DK betalings- og regulatorisk gebyr UKENDT) | Siden var "stored copy" fra 27.10.2026. |
| 10.3 | eBay private vs. erhvervssælger, gebyrer i Danmark | Søgningen gav kun UK/IE/DE-sider | UKENDT for Danmark | Ikke verificeret. |

## Ejerhandlinger der kræves

1. Oprette CVR (enkeltmandsvirksomhed) på virk.dk med MitID (gratis) og evt. momsregistrering (pligt ved >50.000 kr. momspligtigt salg/år; ellers frivillig). Kun ejer.
2. Evt. OSS-tilmelding (skat.dk, MitID), hvis salg til andre EU-lande over 10.000 EUR-tærsklen eller frivilligt; IOSS ved forsendelser <=150 EUR fra tredjeland.
3. Betalingsudbyder: Stripe- eller Flatpay-konto kræver identitets-/virksomheds-KYC og bankkonto (ejer; kontrakt/vilkår accepteres af ejer).
4. Erhvervsbankkonto/forretningskonto, hvis udbyder kræver det (UKENDT).
5. Acceptere vilkår hos POD-leverandør, Etsy (hvis relevant), Cloudflare/Supabase (kontrakter/vilkår).
6. Afklare GPSR-operatør, EPR-emballage og dansk fortrydelsesret/handelsbetingelser med fagperson/myndighed (Miljøstyrelsen/Dansk Producentansvar, Forbrugerombudsmanden).
7. Opsætte samtykkeløsning til nyhedsbreve før e-mailmarkedsføring.

## Blokerer følgende livefunktioner

| Livefunktion | Blokeret af |
|---|---|
| Åben webshop med betaling | CVR (evt. moms), betalingsudbyder-KYC, handelsbetingelser/fortrydelsesret, privatlivspolitik |
| Salg af fysiske POD/dropshipping-varer | GPSR-operatør (UKENDT), EPR-afklaring (UKENDT), leverandørkonto |
| Salg på Etsy | Etsys forbud mod dropshipping; kun egne designs; kontoetablering (ejer) |
| Hosting af shop på GitHub Pages | Forbyder kommerciel brug (BEKRÆFTET) |
| Hosting på Cloudflare Workers/D1 | Ikke blokeret; dagsgrænser 100.000 requests; kommerciel-vilkår UKENDT |
| Supabase gratis som produktions-DB | Pausering efter 7 dages lav aktivitet |
| Shopify | Fast abonnement = udelukket |
| E-mailnyhedsbreve | Samtykke efter markedsføringsloven § 10 |
| Salg til andre EU-lande | OSS/10.000 EUR-tærskel (sekundær kilde), IOSS ved import |
| Bogføring i gratis Dinero | Gratisplan stopper ved 100.000 kr. omsætning; API UKENDT |
