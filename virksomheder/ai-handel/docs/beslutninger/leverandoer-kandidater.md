# Leverandører: vilkår, 10 produkter gennem margin-reglerne og aftaletjekliste

Dato: 15-12-2026. Udarbejdet af udviklingsagenten. Ingen konti oprettet, ingen vilkår accepteret, 0 kr. brugt.

## 1. Vilkår (fra leverandørernes egne hjælpesider)

| | Printful | Printify |
|---|---|---|
| Fejl og skader | Gratis genprint eller refusion. Varen skal ikke sendes retur. | Gratis genprint eller refusion. Varen skal ikke sendes retur. |
| Frist for at melde fejl | 30 dage efter levering, med foto | 30 dage efter levering, med foto |
| Fortrudt køb, forkert størrelse | Dækkes **ikke** | Dækkes **ikke** |
| Fragt til Europa (Printful) | T-shirt $4,99 (+$1,45), hættetrøje $7,29 (+$2,40), krus $5,39 (+$2,05), plakat $5,79 (+$0,30) | Afhænger af den valgte trykker |
| Leveringstid til DK | 2–6 hverdage (Printfuls DK-side) | Afhænger af trykker |

**Konsekvens:** Dansk 14 dages fortrydelsesret betales af os, ikke af leverandøren. Det er grunden til, at koden holder hele beløbet tilbage i returvinduet. Det skal stå i vores handelsbetingelser.

Kilder: support.printful.com/hc/en-us/articles/41396595299729, help.printify.com/hc/en-us/articles/4483630299025, printful.com/shipping, printful.com/print-on-demand-denmark.

## 2. 10 produkter gennem margin-reglerne (D05)

Regler: mindst 40 kr. dækningsbidrag, mindst 35 % dækningsgrad, indkøb højst 100 kr.
Antagelser: fri fragt til kunden, 25 % moms, Flatpay 0,99 %, 5 % reserve til reklamationer, 1 USD = 6,9489 DKK (14-12-2026).
Varepriser: Printfuls gratis plan, fra ecommerceceo.com/printful-pricing (opdateret 30-10-2026). **Det er en tredjepartskilde.** Printfuls katalog-API er blokeret fra dette miljø, så priserne skal genbekræftes i kataloget, når kontoen findes.

Kør: `python ops/margin_kandidater.py` (resultat i docs/evidence/margin_kandidater_2026-12-15.txt).

| Produkt | Pris inkl. moms | Indkøb | Fragt | DB | DG | Dom |
|---|---|---|---|---|---|---|
| T-shirt | 199 | 93,81 | 34,67 | 18,79 | 11,8 % | Afvist |
| T-shirt | 249 | 93,81 | 34,67 | 55,80 | 28,0 % | Afvist |
| Krus 11 oz | 149 | 41,34 | 37,45 | 31,48 | 26,4 % | Afvist |
| **Krus 11 oz** | **179** | 41,34 | 37,45 | 53,68 | 37,5 % | **OK** |
| Plakat lille | 169 | 38,21 | 40,23 | 46,63 | 34,5 % | Afvist |
| **Plakat lille** | **199** | 38,21 | 40,23 | 68,83 | 43,2 % | **OK** |
| Mobilcover | 199 | 76,09 | 34,67 | 36,51 | 22,9 % | Afvist |
| Mobilcover | 229 | 76,09 | 34,67 | 58,72 | 32,0 % | Afvist |
| Hættetrøje | 349 | 152,87 | 50,65 | 54,77 | 19,6 % | Afvist (indkøb > 100 kr.) |
| Hættetrøje | 449 | 152,87 | 50,65 | 128,78 | 35,9 % | Afvist (indkøb > 100 kr.) |

**Fund:** T-shirts klarer ikke reglerne hos Printful, heller ikke til 249 kr. Kun **plakater fra 199 kr.** og **krus fra 179 kr.** består. Fragten er den store post. Næste skridt er at sammenligne de samme varer hos Printify/Gelato, når vi kan se deres priser, og at teste efterspørgsel på plakater og krus (fase 3).

UKENDT: Om Printful lægger moms på fakturaen til en dansk momsregistreret virksomhed, og om den kan trækkes fra. Kan den ikke trækkes fra, falder margin yderligere. Skal afklares, før første ordre.

## 3. Betaling: Flatpay/Frisbii webhooks

Frisbii (systemet bag Flatpay Online) signerer webhooks med HMAC-SHA256, men **kun over id og tidspunkt**, ikke selve indholdet (docs.frisbii.com/reference/intro_webhooks). Det er nok for os, fordi koden altid slår betalingen op via API, før den tæller som betalt (verify_payment). Flatpay er derfor stadig anbefalet. UKENDT: om en Flatpay Online-kunde får adgang til Frisbiis API. Det spørger du om, når du opretter aftalen.

## 4. Tjekliste til aftalerne (dine skridt, i rækkefølge)

1. CVR-nummer via MitID (virk.dk). Gratis.
2. Erhvervskonto i banken.
3. **Flatpay Online:** vælg uden MobilePay. Spørg: "Får jeg API-adgang og webhooks via Frisbii?" Skriv svaret til mig.
4. **Printful:** opret konto på gratis plan (ingen abonnement). Læs og accepter vilkårene selv. Tilføj ikke betalingskort, før vi er klar til første ordre.
5. Skriv virksomhedens navn og adresse som "producent" (GPSR) i Printful.
6. Spørg Printful: "Lægger I dansk moms på fakturaen til et dansk CVR-nummer?"
7. Opret API-nøgle i Printful med mindst mulige rettigheder. Send den IKKE i chatten; vi lægger den ind i ejerportalen.
8. Gratis Cloudflare-konto til ejerportalen og passkey.

Jeg forbereder handelsbetingelser (med 14 dages fortrydelsesret) og produkttekster til plakater og krus, mens du gør dette.
