# Fortrydelsesret, CVR og dagpenge, Flatpay-test, leverandørvilkår

Dato: 15-12-2026. Udarbejdet af udviklingsagenten. Ikke juridisk eller a-kasse-rådgivning: det er en gennemgang af offentlige kilder. Ingen konti oprettet, 0 kr. brugt.

## 1. Fortrydelsesret på trykte varer

**Lovteksten:** Forbrugeraftaleloven § 18, stk. 2, nr. 3 undtager "levering af varer, som er fremstillet efter forbrugerens specifikationer eller har fået et tydeligt personligt præg" (danskelove.dk/forbrugeraftaleloven/18; retsinformation.dk, LBK 2025/1184).

**Hvad det betyder for os** (Dansk Erhverv, okt. 2025, med henvisning til Forbrugerombudsmandens praksis):
- Undtagelsen gælder kun, når varen har "et så tydeligt personligt præg, at den ikke uden videre kan sælges til en anden".
- Vores egne motiver fra et katalog, der først trykkes efter bestilling, er **ikke** undtaget. Varen kunne sælges til hvem som helst. Krus og t-shirts med standardnavne nævnes udtrykkeligt som ikke-personlige.
- At kunden vælger farve eller størrelse gør heller ikke varen personlig.
- Skriver kunden selv sin egen tekst eller uploader et eget foto, kan undtagelsen gælde (det er vores tolkning, ikke en udtrykkelig regel i kilden). Det kræver, at undtagelsen står tydeligt i shoppen **før** købet og i ordrebekræftelsen. Ellers har kunden stadig fortrydelsesret.

**Konklusion:** Med vores plan (egne motiver) har kunden 14 dages fortrydelsesret. Koden beholder derfor reglen om at holde beløbet tilbage. Hvis vi senere sælger varer med kundens eget navn eller foto, kan de undtages, hvis det oplyses korrekt. Vil du have et sikkert svar, er Dansk Erhvervs juridiske rådgivning en mulighed (jura@danskerhverv.dk, 3374 6400).

## 2. CVR, hobby og dagpenge

**Hobby passer ikke.** HK's a-kasse skriver, at det er en hobby, hvis du hverken tjener eller vil tjene penge. Money Maker skal tjene penge, så det er selvstændig virksomhed. CVR betyder, at a-kassen ser det som virksomhed (HK, pjece 2026).

**Hvis ejeren får dagpenge og starter virksomhed** (Ase, A-kasser.dk, HK):
1. **Fortæl a-kassen det, FØR du starter.** Du får en blanket. Det er det vigtigste.
2. Virksomheden bliver **bibeskæftigelse**, uanset hvor lidt du arbejder i den.
3. Du kan få **supplerende dagpenge i højst 30 uger inden for 104 uger**.
4. **Ugerne tæller, også når du ikke arbejder**, medmindre du melder dig fra betaling den uge. Hele den måned, virksomheden starter, tæller med.
5. **Alle dine egne timer i virksomheden trækkes fra dagpengene.** Overskuddet trækkes ikke fra; det er timerne, der tæller.
6. Du skal stadig være på Jobnet, søge fuldtidsjob og kunne starte i et job dagen efter.
7. Efter 30 uger: luk virksomheden, eller fortsæt uden dagpenge. Du må kun lukke én virksomhed pr. dagpengeperiode.

**Hvad det betyder for os:**
- **Start ikke CVR, før det hele er klar.** Uret på de 30 uger begynder med den måned, virksomheden starter. Vi bruger ventetiden på at gøre alt andet klar (kode, ejerportal, produkter, handelsbetingelser).
- Agenterne gør arbejdet, men **dine egne timer** (godkendelser, mails, regnskab) skal registreres og trækkes fra. Systemet kan føre en timeliste for dig.
- Moms: under 50.000 kr. i omsætning på 12 måneder er momsregistrering ikke krav (HK). Om det er bedst at være momsregistreret, bør du spørge en revisor om. Vores beregninger går ud fra, at du er momsregistreret.

**Næste skridt (hvis det er relevant):** Ring til a-kassen og spørg (gerne få svaret på skrift):
- "Jeg vil starte en lille netbutik som bibeskæftigelse. Hvad skal jeg udfylde?"
- "Fra hvilken dato tæller de 30 uger?"
- "Hvordan registrerer jeg mine timer, når AI-programmer gør det meste af arbejdet?"

## 3. Flatpay: kan de sende sikre betalingsbeskeder?

**Hvad Flatpay bruger:** Flatpay Online kører gennem Frisbii (tidligere Reepay/Billwerk+) med en API-nøgle fra forhandleren (apis.io/providers/flatpay; Flatpays hjælpeside nævner "Connect to Frisbii via API key"). Flatpay har ingen egen offentlig udviklerdokumentation.

**Hvad Frisbii dokumenterer** (docs.frisbii.com/reference/intro_webhooks):
- Hver besked har en signatur: HMAC-SHA256 af tidspunkt + id med en hemmelig nøgle.
- Signaturen dækker **kun id og tidspunkt**, ikke beløbet. Derfor stoler systemet ikke på beløbet i beskeden. Det slår betalingen op hos Frisbii (GET /v1/charge/{handle}) og bruger kun opslagets tilstand, beløb og valuta.
- Beskeder sendes igen i op til 3 dage, og samme besked kan komme flere gange.

**Hvad jeg har bygget og testet** (src/moneymaker/psp_frisbii.py, tests/security/test_psp_frisbii.py, 13 tests, alle grønne; hele pakken nu 107 tests):

| Test | Resultat |
|---|---|
| Ægte besked med betalt status markerer ordren betalt, gebyr 0,99 % | OK |
| Forkert nøgle, ændret id eller manglende signatur afvises, og ordren røres ikke | OK |
| Gammel nøgle virker i skifteperioden | OK |
| Besked ældre end 4 dage afvises | OK |
| Samme besked to gange: kun ét opslag og én betaling | OK |
| Forfalsket beløb i beskeden ignoreres; beløbet kommer fra opslaget | OK |
| Betaling ikke gennemført, forkert valuta eller for lille beløb afvises | OK |

**Hvad der IKKE er testet:** Ingen af testene har talt med den rigtige Frisbii. Alt er testet mod en efterligning, der følger deres dokumentation. Det rigtige svarformat og testmiljøet kan først prøves med en Flatpay-konto og en testnøgle. Det må jeg ikke oprette selv.

**For at teste det rigtigt skal du, når du opretter Flatpay, spørge:**
1. "Får jeg adgang til Frisbiis API med en privat nøgle og webhooks?"
2. "Har I et testmiljø eller testnøgler, så vi kan prøve uden rigtige penge?"
3. "Kan jeg bruge det med en selvudviklet shop, ikke Shopify/WooCommerce?"

Siger de nej til 1 eller 3, skifter vi til Stripe, som har både testmiljø og signerede webhooks.

## 4. Når en vare er i stykker ved modtagelsen

| | Printful | Printify | Gelato |
|---|---|---|---|
| Frist | 30 dage fra levering | 30 dage fra levering | 30 dage fra kundens modtagelse |
| Bevis | Tydeligt foto | Tydeligt foto | Beskrivelse + fotos af vare og emballage |
| Løsning | Gratis genprint eller refusion | Gratis genprint eller refusion | Ny vare sendes (refusion: kontakt support) |
| Skal varen sendes retur? | Nej | Nej | Ikke oplyst |
| Bortkommet pakke | Anmeld inden 30 dage efter forventet levering | Gratis genprint efter undersøgelse | Ikke oplyst |

Kilder: support.printful.com/hc/en-us/articles/41396595299729, Printful Terms of Service afsnit 6 og 11, help.printify.com/hc/en-us/articles/4483630299025, support.gelato.com/en/articles/8996611.

Vores proces: kunden sender foto → vi melder det til leverandøren inden for 30 dage → kunden får ny vare eller pengene retur. Systemet skal huske 30-dagesfristen for hver ordre.

## 5. Printfuls vilkår, som du skal acceptere

Link: https://www.printful.com/policies/download/terms-of-service (senest opdateret 15-09-2026).
Læs også: returpolitik (help.printful.com, "Terms / Policies / Returns") og databehandleraftale (printful.com/policies/download/data-processing-terms).

Det vigtigste, du siger ja til:
- **Du er sælgeren.** Kundens krav går mod dig, ikke mod Printful (afsnit 5.1). Du holder Printful skadesløs (16e).
- **Printfuls ansvar er højst det, du har betalt** for varen eller ydelsen (5.5 og 6.4).
- **Amerikansk ret og voldgift i North Carolina** for forhandlere (afsnit 17–18). Det er en ulempe, hvis der opstår en tvist.
- **Kortet trækkes, så snart du bekræfter en ordre** (afsnit 9). Ordrer i bero i 30 dage annulleres.
- **Op til 15 USD i gebyr pr. chargeback** (afsnit 9).
- **Du betaler moms og afgifter** (afsnit 10). Printful kan kræve dit momsnummer.
- **Du giver Printful en evig, gratis licens** til dine motiver for at kunne trykke dem (3.3). Du skal have rettighederne til motiverne.
- Gratis plan, intet abonnement. Printful kan ændre gebyrer; afviser du nye vilkår, skal du lukke kontoen inden 30 dage.

Min vurdering: vilkårene er almindelige for print-on-demand og kan accepteres. Den største ulempe er, at tvister afgøres i USA. Accepter dem først, når du har CVR, og efter samtalen med a-kassen.
