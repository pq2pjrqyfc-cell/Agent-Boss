# Betaling, leverandører og passkey – anbefaling

Udarbejdet 15-12-2026 af udviklingsagenten. Kilderne er officielle sider, læst samme dag. Det, jeg ikke kunne bekræfte, er markeret **UKENDT**.
Intet er oprettet, købt eller accepteret. Alt herunder kræver først **CVR** (blokering B1), og det er derfor dit første skridt.

## 1. Betalingsløsning

| | Flatpay Online | Stripe |
|---|---|---|
| Månedsgebyr | 0 kr. | 0 kr. |
| Pris pr. betaling, EU-kort | 0,99 % | 1,5 % + 1,80 kr. |
| På en ordre til 199 kr. | ca. 1,97 kr. | ca. 4,79 kr. |
| Kort uden for EU | 2,79 % | højere (se Stripes prisside) |
| MobilePay | ja, men 49 kr./md. + 0,99 kr. pr. betaling | — |
| Apple Pay / Vipps | ja | Apple Pay ja |
| Kobling til vores system | Betalingsvindue og betalingslinks; webshop-plugins (WooCommerce m.fl.) via Frisbii. Signerede webhooks/API: **UKENDT** | Veldokumenteret API, signerede webhooks og gratis testtilstand |
| Kræver | CVR + aftale (KYC) | CVR/virksomhed + KYC |

**Anbefaling:** Flatpay Online uden MobilePay i starten. Det er billigst og er det, specifikationen foretrækker. Betingelsen er, at deres gateway (Frisbii) kan sende signerede betalingsbeskeder til vores system. Det spørger jeg ind til, før du skriver under. Kan den ikke det, bruger vi Stripe, som helt sikkert kan. MobilePay venter, til omsætningen kan bære 49 kr. om måneden.

Kilder: [Flatpay online FAQ](https://help.flatpay.com/en/support/solutions/articles/201000042459-online-faq), [Flatpay online](https://flatpay.com/products/online-payments), [Flatpay + WooCommerce (Frisbii)](https://help.flatpay.com/en/support/solutions/articles/201000107385-setting-up-frisbii-pay-plugin-in-woocommerce), [Stripe DK-aftale](https://stripe.com/en-ca/legal/ssa/dk), [Stripe dokumenter DK](https://docs.stripe.com/acceptable-verification-documents?country=DK). Stripe-prisen er fra fase 2-evidensen.

## 2. Leverandører (print-on-demand, ingen eget lager, ingen pakning)

Udviklingsagenten står for at finde, sammenligne og forberede aftalerne. **Du trykker selv "accepter vilkår"**, fordi en aftale er bindende og kun ejeren må indgå den (beslutning D06/P09).

| | Printful | Printify | Gelato |
|---|---|---|---|
| Månedsgebyr på gratis konto | 0 kr. | 0 kr. | 0 kr. (betalt Gelato+ findes) |
| Produktion i EU | Riga (Letland) og Barcelona (Spanien) | via produktionspartnere, også i EU (konkret land pr. produkt) | produktion i mange lande; Danmark: **UKENDT** |
| API | ja, officiel dokumentation | ja | ja |
| GPSR (produktsikkerhed) | EU-sælgere skriver **sig selv** som producent på produktsiden | egen GPSR-vejledning | **UKENDT** (siden kunne ikke læses) |

**Anbefaling:** Printful som første leverandør, fordi den producerer i EU og har en klar API og klar GPSR-vejledning. Som leverandør nummer to (specifikationen kræver to til vigtige varer) vælger vi Printify eller Gelato, når produkterne er valgt.

**Vigtigt om GPSR:** Når du sælger fra Danmark, står **din virksomhed** som producent på produktet. Det betyder, at du har ansvaret for produktsikkerheden over for kunden. Printful leverer de oplysninger, vi skal bruge. Jeg samler dem pr. produkt som evidens, før noget kan godkendes.

**Etsy:** Almindelig dropshipping er forbudt. Print-on-demand med **egne designs** er tilladt.

Kilder: [Printful EU-centre](https://help.printful.com/hc/en-us/articles/360014067239-Where-are-the-European-fulfillment-centers-located), [Printful GPSR](https://support.printful.com/hc/en-us/articles/41396606797073), [Printify GPSR](https://help.printify.com/hc/en-us/articles/30680459082385), [EU GPSR Q&A](https://webgate.ec.europa.eu/safety/consumers/consumers_safety_gate/obligationsForBusinesses/documents/Q&A.pdf).

### Det gør jeg nu, uden at oprette noget
1. Gennemgår vilkår, returregler (fejltryk og fortrydelsesret) og fragtpriser til DK/EU hos Printful og Printify.
2. Regner 10 produktkandidater igennem marginmotoren (mindst 40 kr. og 35 %), med de rigtige priser.
3. Laver en aftale-tjekliste til dig: hvad du accepterer, hvad det koster (0 kr./md.) og hvad du hæfter for.

## 3. Din passkey (Face ID) – uden at købe et domæne

En passkey skal høre til en fast webadresse med HTTPS. Den billigste løsning er gratis:

- Ejerportalen lægges på **Cloudflare Pages** med en adresse som `moneymaker-ejer.pages.dev`. Googles WebAuthn-vejledning bekræfter, at sådan en adresse må bruges til passkeys, fordi `pages.dev` står på listen over offentlige domæner.
- Serverdelen kører på Cloudflare Workers med D1-databasen. Gratis grænser: 100.000 kald og 100.000 skrevne rækker om dagen, 5 GB. Det rækker langt.
- Ulempe: passkeyen er bundet til adressen. Skifter vi senere til eget domæne (ca. 100 kr. om året), skal du lave en ny passkey. Det tager 1 minut.
- Om gratisplanen må bruges kommercielt: **UKENDT**. Prissiden siger intet om det, så jeg læser Cloudflares vilkår før brug.

**Dine skridt, når portalen er bygget:**
1. Opret en gratis Cloudflare-konto. Det er en ejerhandling: din e-mail og din konto.
2. Jeg giver dig én kommando, der lægger portalen op, og en engangskode.
3. Du åbner adressen på din telefon, indtaster koden og godkender med Face ID. Så er passkeyen lavet. Koden virker kun én gang og bliver slettet efter 5 forkerte forsøg.

Kilder: [web.dev RP ID](https://web.dev/articles/webauthn-rp-id), [Cloudflare D1-priser](https://developers.cloudflare.com/d1/platform/pricing/).

## Rækkefølge for dig
1. **CVR** på virk.dk med MitID. Gratis. Alt andet venter på det.
2. Erhvervskonto i banken.
3. Flatpay-aftale (eller Stripe), når jeg har bekræftet webhooks.
4. Printful-konto og accept af vilkår, efter min tjekliste.
5. Cloudflare-konto, så du kan lave din passkey, når portalen er klar.
