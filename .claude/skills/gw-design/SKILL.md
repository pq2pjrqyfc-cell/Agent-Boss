---
name: gw-design
description: "Designregler for Garmin watch faces: skærmtyper, opløsninger, læsbarhed, farver, AMOLED always-on og hvordan forhåndsvisningen (preview.svg) laves. Brug i trin 2 af gw-proces og ved design-review."
---

# Garmin watch faces – design

Kilde: Garmins Watch Face-retningslinjer (developer.garmin.com/connect-iq/user-experience-guidelines/watch-faces), læst 15-12-2026. Brug sammen med **apple-design** og **ui-ux-pro-max** til stil og farver.

## Skærme
- De fleste ure er runde (1:1). Brug relative mål (procent af bredde/højde), så ét design passer på flere ure.
- Typiske opløsninger: 454×454 (AMOLED: Forerunner 965, Venu 3, Epix/fēnix 8 47 mm), 416×416 (Forerunner 265), 260×260 og 280×280 (MIP: fēnix 7, Forerunner 255/955, Instinct er sort-hvid og firkantet-ish).
- MIP-skærme har få farver (64). Brug rene farver; ingen fine gradienter.
- Tjek det rigtige ur i grill-me, og design først til det.

## Læsbarhed
- Tiden er det vigtigste og største. Højst 4-5 andre data.
- Hold tekst mindst ~8 % af skærmens bredde fra kanten på runde ure (hjørner findes ikke).
- Høj kontrast: lys tekst på sort. Accentfarve sparsomt.
- Manglende data vises som "--", aldrig som tomt felt eller fejl.

## Strøm og AMOLED
- Normal: opdatering ca. hvert minut. Når man løfter håndleddet: høj-strøm i ca. 10 sek. (sekunder og animation tilladt).
- Sekunder hele tiden (partial update) må højst tage 20 ms og kun tegne et lille område. Koster batteri: kun hvis Mads beder om det.
- **AMOLED always-on**: højst 10 % lyse pixels, opdatering hvert minut, flyt alt op til 4 px hvert minut, ingen store hvide/blå flader, brug lysegrå og tynd skrift. Always-on forventes på AMOLED.

## Forhåndsvisning (preview.svg)
- Lav en SVG i urets opløsning med sort rund maske, eksempeldata (10:08, puls 62, 8.432 skridt, 78 %).
- Lav også lav-strøm-udgaven ved siden af.
- Render til PNG med Playwright (`chromium.launch()`, deviceScaleFactor 2) og vis Mads billedet; eller udgiv som privat artifact.
- Forhåndsvisningen er en tegning, ikke selve uret. Sig det til Mads.

## Ændringslog
- 15-12-2026: oprettet.
