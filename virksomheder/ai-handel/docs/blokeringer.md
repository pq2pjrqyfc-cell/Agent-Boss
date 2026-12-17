# Ejer-blokeringer (samlet liste til Agent Boss)

Opdateret 15-12-2026. Det her er ting, **kun ejeren (Mads)** kan gøre, eller som kræver en bindende aftale.
Udviklingsagenten har ikke gjort nogen af dem og må ikke. Intet haster, før fase 3-5 skal i luften.
Kilder: `docs/evidence/fase2-evidens-2026-12-14.md`.

| # | Hvad | Hvorfor det blokerer | Hvem | Koster |
|---|---|---|---|---|
| B0 | **Hvis ejeren får dagpenge: tal med a-kassen FØR CVR** ( bibeskæftigelse, højst 30 uger, egne timer trækkes fra). Start først CVR, når alt andet er klar – se docs/beslutninger/jura-dagpenge-flatpay-vilkaar.md | De 30 uger tæller fra den måned, virksomheden starter | Mads (opkald til a-kasse) | 0 kr. |
| B1 | Vælg virksomhedsform og opret CVR (enkeltmandsvirksomhed) på virk.dk med MitID | Ingen salg, betaling eller aftaler uden CVR | Mads (MitID) | 0 kr. (virk.dk) |
| B2 | Momsregistrering (pligt over 50.000 kr./år) og senere OSS/IOSS ved EU-salg | Fase 2-gate; EU-salg | Mads (MitID) | 0 kr. |
| B3 | Erhvervskonto i bank (Zento/Wise/anden) med KYC | Afstemt bankfeed er grundlaget for alle penge-regler | Mads | Ukendt; skal være 0 kr./md. |
| B4 | Betalingsudbyder: anbefalet Flatpay Online (spørg om Frisbii-API, webhooks, testnøgler og selvudviklet shop; nej = Stripe) (0 kr./md., 0,99 % EU-kort), Stripe som reserve – se docs/beslutninger/betaling-leverandoer-passkey.md | Checkout, PSP-webhooks | Mads (aftale + KYC) | Kun transaktionsgebyr |
| B5 | Leverandøraftale: anbefalet Printful (EU-produktion). Udviklingsagenten forbereder; ejeren accepterer vilkår. GPSR: ejerens virksomhed står som producent | Ingen livebestilling uden aftale og GPSR-svar | Mads (accept af vilkår) | 0 kr./md. ifølge deres sider |
| B6 | Salgskanal(er): egen shop uden fast abonnement og/eller markedsplads (Etsy kun egne designs/POD; dropshipping forbudt) | D04 | Mads (vilkår) | Etsy 0,20 USD pr. opslag + 6,5 % |
| B7 | Gratis Cloudflare-konto til ejerportal (adresse *.pages.dev – intet domænekøb nødvendigt) | D10/D21: ejerens rigtige passkey kan først laves her | Mads (opret konto) | 0 kr. |
| B8 | Opret ejerens passkey (Face ID) via `ops/init_owner.py` på eget udstyr, når B7 findes | Alle beskyttede handlinger | Mads | 0 kr. |
| B9 | Overfør startkapital (maks. 1.000 kr.) til erhvervskontoen | Ingen indkøb før afstemt kapital | Mads | 1.000 kr. |
| B10 | Producentansvar for emballage (Dansk Producentansvar) – spørg om fjernsælger/mikrovirksomhed er omfattet | Kan blokere fysisk salg i DK | Mads (henvendelse) | Ukendt |
| B11 | 24/7-drift: en rigtig scheduler/server (Claude-sessioner kører ikke døgnet rundt) | 24/7-mål, dagsrapport 08:00 | Beslutning om hosting (gratis tier) | Gratis tier mulig, ingen oppetidsgaranti |
| B12 | AI/API-nøgle til driftsroller, hvis de skal køre uden for Claude-abonnementet | Fase 5 i drift | Mads (aftale/betaling) | Pr. forbrug; budget 50 kr. i specifikationen |
| B13 | Indholdstjek af kundens billeder (logoer, personer, ulovligt indhold): **besluttet** Google Cloud Vision som første led (`moderation_google.py`, se `docs/beslutninger/indholdstjek.md`); rollen ah-design-kontrol giver anbefaling på tilbageholdte designs; frigivelse kræver stadig din passkey. **Dit skridt:** opret Google Cloud-konto med fakturering, lav en API-nøgle begrænset til Vision API, og sæt et budgetloft. Indtil da holdes ALLE personlige designs tilbage | Personlige varer kan ikke køre automatisk | Mads (konto, API-nøgle, budgetloft) | 0 kr. op til 1.000 billeder/md., derefter ca. 3 øre pr. billede |
| B14 | Lager til kundens uploads med automatisk sletning (fx Cloudflare R2 på den gratis Cloudflare-konto fra B7) | Upload-flowet har ingen rigtig filopbevaring endnu | Mads (samme konto som B7) | Gratis tier (ukendt grænse) |

**Anbefalet rækkefølge når Mads er klar:** B1 → B3 → B4 → B5 → B7/B8 → B9. Resten følger.
