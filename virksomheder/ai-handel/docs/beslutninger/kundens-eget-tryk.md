# Varer med kundens eget billede, tekst eller logo

Dato: 15-12-2026. Udarbejdet af udviklingsagenten på Mads' ønske. 0 kr. brugt, ingen konti oprettet.
Ingen lager, ingen pakning: kunden uploader i vores shop, og leverandøren trykker og sender direkte til kunden.

## 1. Kan det lade sig gøre teknisk? Ja

- **Printful:** I en ordre via API kan hver vare få sin egen trykfil som et offentligt link (`files: [{"url": ...}]`) med valgfri placering. Kundens billede kan altså sendes med pr. ordre, uden at der først skal oprettes et produkt (developers.printful.com/docs/v2-api).
- **Gelato:** Ordre-API'et (`POST order.gelatoapis.com/v4/orders`) tager også en `files`-liste med links (JPEG, PNG, SVG, PDF). Gelato nævner plakater, lærreder, krus, fotobøger, kort, kalendere og tøj (developers.gelato.com/docs/get-started). Gelato skriver selv "Lokal produktion i Danmark og 32 lande" (gelato.com/da/print-on-demand). Det er ikke tjekket, hvilke varer der trykkes i Danmark, fordi Gelatos sider blokerer automatisk læsning.
- **Vores kode:** Det passer ind i den nuværende ordreflow. Der skal bygges: upload i shoppen, tjek af billedets opløsning, en forhåndsvisning, som kunden godkender, og automatisk sletning af billedet bagefter.

## 2. Den store fordel: fortrydelsesretten kan falde væk

Forbrugeraftaleloven § 18, stk. 2, nr. 3 undtager varer "fremstillet efter forbrugerens specifikationer eller [med] et tydeligt personligt præg". En t-shirt med kundens eget foto, navn eller logo kan ikke sælges til andre. Derfor er det **sandsynligt** (UDLEDT, ikke bekræftet), at den er undtaget. Det gælder kun, hvis det står tydeligt i shoppen **før** købet og i ordrebekræftelsen (Dansk Erhverv, okt. 2025).

Hvis det holder, skal vi kun holde penge tilbage til fejl og skader. Dem dækker leverandøren for det meste: 30 dage og et foto. Så kan pengene arbejde hurtigere, og der kan køre flere ordrer ad gangen end de ca. 8 i dag. Det kræver dit ja at lempe reglen om at holde beløbet tilbage, og jura-rollen skal bekræfte undtagelsen først.

## 3. Hvad skal prisen mindst være? (margin-reglerne)

Kør: `python ops/minimumspris.py` (resultat i docs/evidence/minimumspris_2026-12-15.txt). Printful-priser (gratis plan) og fragt som i leverandoer-kandidater.md. Fri fragt, 25 % moms, Flatpay 0,99 %.

| Vare | Indkøb | Laveste pris med fortrydelsesret (5 % reserve) | Laveste pris for personlig vare (2 % reserve) |
|---|---|---|---|
| T-shirt med eget tryk | 93,81 kr. | 280 kr. | **263 kr.** |
| Krus med eget foto | 41,34 kr. | 172 kr. | **161 kr.** |
| Plakat med eget foto | 38,21 kr. | 171 kr. | **161 kr.** |
| Mobilcover med eget foto | 76,09 kr. | 241 kr. | **226 kr.** |
| Hættetrøje med eget tryk | 152,87 kr. | 443 kr. | 416 kr. (afvises: indkøb over 100 kr.) |

**Fund:** En personlig t-shirt kan klare reglerne ved ca. 269–299 kr. En t-shirt med vores egne motiver gav kun mening fra 280 kr. Det er UKENDT, hvad konkurrenterne i Danmark tager for én t-shirt med eget tryk. Produktresearch-rollen undersøger det.

## 4. Andre varer med samme koncept (kunden leverer motivet)

Prioriteret efter margin, gaveværdi og lav risiko for fejl i størrelsen:

1. **Krus med foto eller navn**: billig at købe, høj gaveværdi, ingen størrelser.
2. **Plakat eller lærred med eget foto** (familie, kæledyr, bryllup): ingen størrelsesfejl, god margin.
3. **Mobilcover med foto**: god margin, men der er mange modeller, og kunden kan vælge forkert.
4. **T-shirt med billede, tekst eller logo** (polterabend, fødselsdag, firma, foreninger): stor efterspørgsel, men kunden kan vælge forkert størrelse.
5. **Mulepose med logo eller tekst**: billig, god til foreninger og små firmaer. Printful-prisen er UKENDT.
6. **Lykønskningskort og kalendere med egne fotos** (Gelato): sæsonvarer, især jul. Prisen er UKENDT.
7. **Fotobog** (Gelato): høj pris pr. ordre, men kunden skal lave meget layout. Det er svært at automatisere.
8. **Puslespil med eget foto**: populær gave. Det er UKENDT, om Printful/Gelato tilbyder det, og hvad det koster.

Ikke anbefalet nu: hættetrøje (indkøb over 100 kr.) og broderi (dyrere og kræver opsætning pr. motiv).

## 5. Risici, som systemet skal håndtere

- **Ophavsret og varemærker:** Uploader en kunde fx Nikes logo eller et billede fra nettet, er det os som sælger og Printful, der trykker. Printfuls vilkår (afsnit 3.3) kræver, at vi har rettighederne. Kunden skal skrive under på, at de har rettighederne. Kendte logoer og mærkevarer skal stoppes (automatisk tjek + afvisning), og der skal være en proces for klager.
- **Ulovligt eller krænkende indhold** (had, nøgenhed, andre personer uden samtykke): automatisk tjek før ordren går videre. Er tjekket usikkert, holdes ordren tilbage til et menneske (dig) eller refunderes.
- **Persondata:** Kundens fotos er personoplysninger. Det kræver privatlivspolitik, databehandleraftale med leverandøren (Printful har en) og sletning efter levering + returperiode. Billederne må ikke ligge i repoet.
- **Dårlig billedkvalitet:** En lav opløsning giver et grimt tryk og utilfredse kunder. Shoppen skal advare og kræve, at kunden godkender en forhåndsvisning.

## 6. Næste skridt (jeg gør det, i sandkasse, uden konti)

1. Jura-rollen bekræfter fortrydelsesretsundtagelsen og ophavsretsansvaret med kilder (næste faste kørsel tirsdag 22-12).
2. Produktresearch-rollen finder konkurrentpriser i Danmark for de 8 varer (første kørsel torsdag 17-12).
3. Jeg bygger i koden: produkttypen "personlig" med upload-tjek, indholdstjek, forhåndsvisning med kundens godkendelse og automatisk sletning, plus tests. Lempelse af reglen om at holde beløbet tilbage laves først efter dit ja.
