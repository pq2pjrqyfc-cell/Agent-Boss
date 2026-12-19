# Designspec v2: Måneskin – 20 forbedringer + juletema
Dato: 19-12-2026   Grundlag: designspec.md (v1), forslagslisten (artifact TwUpAdup2NTacgoXQD3d88), Mads' ja 19-12-2026 kl. 08:52
Godkendt af Mads: alle 20 forslag ja (besked b-mxu6i83st8y9). Forhåndsvisning v2: afventer ja.
Ur: fēnix 8 Solar 51 mm (`fenix8solar51mm`), 280×280 MIP, 64 farver. Plads: 29,3 af 123,9 kB brugt.

## A. Juletema (nyt, Mads' ønske)
- Ny indstilling **Juletema**: `Automatisk i december` (standard) / `Fra` / `Altid til`.
  - Automatisk: til fra 1. til 31. december (lokal dato), ellers almindelig baggrund.
- Julebaggrund `baggrund_jul.png` (280×280, samme 64-farvepalet): sne på grenene, julelys på træerne,
  stjerne i toppen af venstre træ, julemandens slæde som silhuet foran månen, ekstra snefnug.
  Udkast: `kilde/baggrund_jul_280.png` (lavet af nattebaggrunden). Mads kan sende sit eget billede;
  det konverteres på samme måde (Floyd-Steinberg til 64 farver, 280×280).
- Om dagen i december: dagsbilledet bruges som nu, men med julelys tændt efter solnedgang = julebaggrunden.
- Klokkens accentfarve skifter til rød/grøn kun hvis Tema = "Jul" (nyt tema 4); ellers uændret.
- Animation (kun vågen): julelysene blinker i 2 takter, slæden flyver én gang hen over månen ved armløft.
- Kun én baggrund ligger i hukommelsen ad gangen (som i dag).

## B. Læsbarhed (1-5)
1. Ikoner i stedet for BAT/BB/SKR/PULS: 12×12 pixel-ikoner (batteri, lyn, fod, hjerte, flamme, bjerg, sky). Tekst-etiket kun hvis ikon mangler.
2. Mørk glorie: 1 px sort omrids (8 retninger) bag klokke og alle felttal.
3. Fast rytme: 6 px luft over og under klokken; UGE flyttes til linjen med dato (fx "TOR 17 · U51").
4. Spor under sidebuer: buens bund tegnes i mørkegrå (0x555555), fyldet i feltets farve.
5. Ny indstilling **Klokkestørrelse**: Normal / Stor (Stor = +25 %, kun 4 felter vises).

## C. Mere nytte (6-10)
6. Datafelt "Næste aftale": tid + titel, højst 10 tegn (fx "14:00 TANDL"). "--" hvis ingen.
7. Datafelt "Vejrudsigt": 3 ikoner + høj/lav for i dag, i morgen, i overmorgen (kun i 8-felts layout, nederst).
8. Datafelter "Træningsstatus" og "Løbstid 5 km / 10 km" (fra datakatalog; "--" hvis uret ikke har dem).
9. Skridt vises som ring om skridt-ikonet; fyldes mod dagens mål; flueben når nået.
10. Statusrække: alarm-ikon med næste vækketid (06:30) og måne-ikon for Forstyr ikke.

## D. Stemning (11-15)
11. Vejret styrer billedet: regn = dråber i søen, sne = snefald, tåge = grå bånd over søen, klart = flere stjerner. Kun vågen.
12. Skumring/daggry: tredje billede `baggrund_skumring.png` ±45 min om solop-/nedgang.
13. Rigtig månefase i billedet: månen i landskabet maskeres efter fase; højden følger tid på natten (3 positioner).
14. Fuldmåne-aften: ekstra lys stribe på søen ±1 døgn om fuldmåne.
15. Sæsoner: grønne træer (jun-aug), gyldne (sep-nov), sne (dec-feb, findes), lysegrønne (mar-maj). Laves som farveskift af træ-pixels, ikke nye billeder.

## E. Strøm og ro (16-17)
16. Indstilling **Sekunder i lav-strøm** (standard Fra): kun et 30×20 px felt opdateres, < 20 ms.
17. Batteri-skån under 15 %: animation og julelys-blink fra, kun klokke + 2 felter. Automatisk tilbage over 20 %.

## F. Indstillinger og helhed (18-20)
18. Indstilling **Profil**: Egen / Hverdag / Løb / Fjeldtur / Minimal. Profil overskriver felter og farver; "Egen" bruger brugerens valg.
19. Tema 0 hedder nu "Måneskin": hvid tekst, isblå (0x55AAFF) accenter. Nyt tema 4 "Jul": hvid tekst, rød og grøn accent.
20. Flere ure: fēnix 8 Solar 47 mm (260×260 MIP, samme billeder skaleret) og en AMOLED-udgave (fēnix 8 AMOLED 454×454) med always-on efter gw-design. Egen runde til sidst.

## G. Nye indstillinger (samlet)
Juletema (0 Auto dec / 1 Fra / 2 Altid), Klokkestørrelse (0/1), Sekunder i lav-strøm (bool), Profil (0-4), Tema + "Jul".

## H. Rækkefølge til udvikleren (gw-udvikler)
Runde 1: juletema (A), 1, 2, 3, 4, 9, 10, 19.  Runde 2: 6, 7, 8, 17, 18, 5, 16.  Runde 3: 11, 12, 13, 14, 15.  Runde 4: 20.
Hver runde: byg på Mads' pc, simulator-billede, Mads' ja.

## I. Accepttest (tillæg)
- [ ] Juletema: Auto viser julebaggrund 1.-31. dec og ellers ikke (test med simulatorens dato 30-11, 01-12, 31-12, 01-01)
- [ ] Juletema Fra viser aldrig julebaggrund; Altid viser den hele året
- [ ] Alle felter kan læses over de lyse bjerge (glorie)
- [ ] Batteri < 15 % slår animation fra
- [ ] Hukommelse < 128 KB med julebaggrund
- [ ] Mads har set forhåndsvisning v2 og sagt ja

## J. Ændring 19-12 kl. 11:06: Mads' eget julebillede
- Julebaggrunden er Mads' billede "Vinterlandskab med nordlys" → `kilde/baggrund_jul_280.png` (prikket, valgt) / `_flad_` (reserve).
- Billedet har allerede slæden, nordlys, hytte med lys, lanterne og juletræ. Designchefens tegnede slæde-animation udgår.
- Animation (kun vågen, kan slås fra med Bevægelse): stjerner blinker, nordlyset bølger let (farveskift i nordlys-pixels), lys i hytte/lanterne flakker, snefnug falder. Ingen ekstra billeder.
- Juletema gælder både nat og dag i december (billedet er en aften/nat-scene).
- Mads bad om bygning 19-12 kl. 12:07 ("Kan du bygge det nye watchface med det juleagtige tema").
