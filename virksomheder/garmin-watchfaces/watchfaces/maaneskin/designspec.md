# Designspec: Måneskin
Dato: 17-12-2026   Grill-me afsluttet: ja (17-12-2026 kl. 14:14)   Godkendt af Mads: plan ja; simulator-billede afventer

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
- Baggrund: "Måneskin over alpesøen" (Mads' ChatGPT-billede), Floyd-Steinberg til 64 farver, malet stjerneskud fjernet → `resources/drawables/baggrund.png`. Første udkast: `kilde/baggrund_280.png`.

## 6. Bevægelse
- Kun i high-power (~10 s ved armløft/lys). Indstilling "Bevægelig baggrund" Til/Fra.
- Stjerner blinker svagt, skyer driver, søen glitrer, stjerneskud flyver. Sekunder vises kun mens uret er vågent.

## 7. Indstillinger (Garmin Connect)
- Layout 6/8, Data pr. felt, Farve pr. felt, Klokkefarve, Notifikationsfarve, Bevægelig baggrund.

## 8. Ude af scope (v1)
- Andre ure, tryk på skærmen, analog klokke, udgivelse i butikken.

## 9. Accepttest
- [ ] Bygger til fenix8solar51mm uden fejl
- [ ] Alle felter kan skiftes og farves i indstillinger; ændring vises med det samme
- [ ] Manglende data viser "--"
- [ ] Animation kører kun i high-power og kan slås fra
- [ ] Hukommelse < 128 KB i simulatoren
- [ ] Mads har set forhåndsvisning/simulator-billede og sagt ja
