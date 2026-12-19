# Byggenoter sb-livlig (efter.html)

- Alle 10 ændringer er lavet. Kun CSS (én blok før </style>) + vanilla JS i samme fil. Ingen nye db-felter, ingen eksterne filer.
- TEST=true styrer: bånd, titel, db.doc-værn (set/update/delete -> toast), ingen mcp, ingen notifikationer/badge, demodata. send/answer/setLock/træk-og-slip stopper tidligt med toast "Testversion: intet blev sendt" (så feltet ikke tømmes og "Godkendt" ikke vises).
- Demo: kun hvis db mangler/fejler eller virksomheder/agenter er tomme efter 3 s. Simulator hvert 6-8 s. Stopper, hvis rigtige data kommer.
- renderOrg springer over, hvis HTML er uændret (setOrg). Så glider flow/striber videre ved snapshots uden ændring; ved ændring sættes animation-delay via --d/--d2 fra Date.now().
- Ping på agentkort bruger ::after (::before på .ag er allerede forbindelseslinjen). Flow-prikker bruger ::after på .vline/.col/.ags.
- Beskedbane: nuværende trin viser MST-teksten; øvrige trin aria-hidden. Fejl vises som den gamle pille.
- Kontrast: nuværende trin bruger --label på tonet baggrund (--run som tekst gav ca. 3,8:1).
- Uret opdateres i eget 10 s-interval (ikke det 60 s-interval), så det ikke halter.
- Fade på fanerne ved skift; på lister kun for nye rækker efter første fulde indlæsning (data-k).

## Runde 2 (rettelser efter Sandkassen)
- Flow: setOrg låser nu flowY/wb-animationerne til dokumentets tidslinje (getAnimations({subtree:true}), startTime=0) i stedet for Date.now()-forsinkelse. Afvigelse før 75-251 ms, efter 6-10 ms (8 af 8 målinger < 100 ms).
- Træk-og-slip: i TEST stopper handleren før S.cos ændres (skærm = toast "intet blev sendt").
- Demo: live-strømmens etiket "Demo" + neutral prik (.sdot.demo) når DEMO.
- Model-mærke på Boss-kort: lys: hvid på rgba(0,0,0,.25) over #0b6e5b = 9,1:1 (før 3,9:1). Mørk: --on-accent (#00110d) på rgba(255,255,255,.3) over #3ccfab = 11,9:1. Gælder også .opus/.haiku/.sonnet/.auto.
- TEST: dock.setIcon kaldes ikke.
- Arbejdende agentkort: "Arbejder · <nu/rolle>".
- Testbånd ≤760px: én linje "TESTVERSION · intet gemmes", fuld bredde uden runde hjørner (radius 0).
