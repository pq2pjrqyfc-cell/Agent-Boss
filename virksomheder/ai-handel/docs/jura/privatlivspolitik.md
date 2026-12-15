# Privatlivspolitik og cookies – UDKAST

> Udkast 15-12-2026 af jura-rollen til Money Maker. Ikke juridisk rådgivning, og ikke publiceret. Felter i [KANTEDE PARENTESER] udfyldes af ejeren.
> Listen over modtagere skal passe med de leverandører, der faktisk bliver valgt. Der skal være databehandleraftaler med dem, før der går live.

## 1. Dataansvarlig
[VIRKSOMHEDSNAVN], CVR [CVR-NR.], [POSTADRESSE], [E-MAIL].

## 2. Hvad vi indsamler, hvorfor og hvor længe

| Oplysninger | Formål | Retsgrundlag (GDPR) | Opbevaring |
|---|---|---|---|
| Navn, leveringsadresse, e-mail, evt. telefon | At levere din ordre og sende ordrebekræftelse og sporing | Art. 6, stk. 1, litra b (aftale) | Som bogføringsbilag i 5 år efter regnskabsårets udløb (bogføringsloven); ellers slettet efter reklamationsperioden (2 år) |
| Ordre- og betalingsoplysninger (ikke kortnummer) | Bogføring og regnskab | Art. 6, stk. 1, litra c (retlig forpligtelse) | 5 år efter regnskabsårets udløb |
| **Dit uploadede billede, din tekst eller dit logo** | At trykke din personlige vare | Art. 6, stk. 1, litra b (aftale) | **Slettes automatisk 30 dage efter levering.** Ved en reklamation gemmes det, til sagen er afsluttet |
| Personer på dit billede | Samme som ovenfor; du bekræfter, at de har givet samtykke | Art. 6, stk. 1, litra b og f | Som ovenfor |
| Henvendelser til kundeservice | At hjælpe dig | Art. 6, stk. 1, litra b og f (legitim interesse) | 2 år |
| Nyhedsbrev (kun hvis du siger ja) | Markedsføring | Art. 6, stk. 1, litra a (samtykke). Du kan til enhver tid afmelde dig | Indtil du afmelder dig |

Vi bruger ikke dine oplysninger til automatiske afgørelser eller profilering. Vi sælger aldrig dine oplysninger.
Et automatisk tjek af uploadede billeder (varemærker og ulovligt indhold) ser kun på billedet, ikke på dig. Er tjekket usikkert, kigger et menneske på billedet.

## 3. Hvem vi deler med
- **Produktionspartner** [PRINTFUL/GELATO] (EU): navn, adresse og motiv, så varen kan trykkes og sendes.
- **Betalingsudbyder** [BETALINGSUDBYDER]: dine betalingsoplysninger. Den er selv dataansvarlig for kortdata.
- **Fragtfirma** (via produktionspartneren): navn, adresse, evt. telefon.
- **Hosting** [CLOUDFLARE] og **regnskab** [REGNSKABSPROGRAM]: som databehandlere.
- Myndigheder, hvis loven kræver det.

Overføres data til et land uden for EU, sker det kun på grundlag af EU's standardkontraktbestemmelser eller en afgørelse om tilstrækkelig beskyttelse. [UDFYLDES pr. leverandør]

## 4. Dine rettigheder
Du har ret til indsigt, berigtigelse, sletning, begrænsning, dataportabilitet og indsigelse. Har du givet samtykke, kan du trække det tilbage. Skriv til [E-MAIL].
Du kan klage til Datatilsynet (datatilsynet.dk).

## 5. Cookies
- Vi bruger kun **teknisk nødvendige cookies**, fx til indkøbskurven og betalingen. Dem må vi sætte uden samtykke.
- Vi bruger **ingen** statistik-, marketing- eller sporingscookies. Indfører vi dem senere, spørger vi dig først. Det skal være lige så let at sige nej som ja, og der er ingen forhåndsafkrydsede felter.

| Cookie | Formål | Udløb | Fra |
|---|---|---|---|
| [kurv] | Husker din indkøbskurv | [sessions] | Os |
| [betaling] | Sikker betaling | [x] | [BETALINGSUDBYDER] |

## Regler for os selv (håndhæves i koden eller drift)
- Uploadede billeder ligger aldrig i repoet eller i logs. Databasen gemmer kun en reference (`customer_designs.file_ref`).
- Sletning efter 30 dage skal bygges i upload-flowet (udviklingsagenten). Indtil det findes, går ingen personlige varer live.
- Ingen sporingsscripts på shoppen uden en samtykkeløsning, som jura-rollen har godkendt.
