# Designspec: Bjergnat (arbejdsnavn)
Dato: 17-12-2026   Grill-me afsluttet: nej (i gang)   Godkendt af Mads: nej

## 1. Formål og stemning
- Hverdag + friluftsliv. Mange data, men stylet.
- Stil: robust, teknisk, moderne. Nattebjerglandskab i pixelkunst.

## 2. Ure
- Primært: fēnix 8 Solar 51 mm (`fenix8solar51mm`), rund 280×280 MIP, 64 farver, 128 KB.

## 3. Tid
- Digital, stor, i midten. 12/24 t følger urets indstilling. (Sekunder: ikke besluttet.)

## 4. Data
- Layout valgbart i indstillinger: 6 felter (2 over, 2 under klokken, 2 buer i siderne) eller 8 felter (+1 i hver side ved klokken).
- Hvert felt: bruger vælger data fra `../../datakatalog.md` og farve.
- Notifikationsikon øverst med antal; skjules ved 0; egen farve.

## 5. Farver og skrift
- Standard: hvid alle steder (klokke, felter, buer, notifikationsikon).
- Farvelister i indstillinger: Hvid, Lysegrå, Orange, Gul, Grøn, Lyseblå, Blå, Rød, Pink (endelig liste fastlægges i kode).
- Baggrund: `kilde/baggrund_280.png` (fra Mads' ChatGPT-billede, nedskaleret nearest-neighbor, 64-farvepalet, uden for cirklen sort).

## 6. Bevægelse
- Kun i high-power (~10 s ved armløft/lys). Indstilling "Bevægelig baggrund" Til/Fra.
- Hvad der bevæger sig: ikke besluttet (spm. 8).

## 7. Indstillinger (Garmin Connect)
- Layout 6/8, Data pr. felt, Farve pr. felt, Klokkefarve, Notifikationsfarve, Bevægelig baggrund.

## 8. Ude af scope
- (ikke besluttet)

## 9. Accepttest
- [ ] Bygger til fenix8solar51mm uden fejl
- [ ] Alle felter kan skiftes og farves i indstillinger; ændring vises med det samme
- [ ] Manglende data viser "--"
- [ ] Animation kører kun i high-power og kan slås fra
- [ ] Hukommelse < 128 KB i simulatoren
- [ ] Mads har set forhåndsvisning/simulator-billede og sagt ja
