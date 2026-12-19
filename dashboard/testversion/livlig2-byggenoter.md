# Byggenoter runde 2 (efter.html)

Bygget ud fra foer.html (= livlig.html). Ingen repofiler rørt. Størrelse: foer 90.224 B, efter ca. 116.8 KB (+26,6 KB, under 30 KB). Én fil, ingen eksterne filer, alt dansk.
Hjælpefiler i mappen: stub2.js (med `window.__push(samling, doc)`, `window.__writes`), dashboard-test2.js, quick.js / quick2.js / demo.js / kontrast.js (mine hurtige tests), tools/ (patch-script, kan slettes).

## Fejl-boksen
- Kortet er nu `button[data-errs]` (ikke data-go). Tæller kun ulæste. Tekst: "N ulæste fejl og advarsler"; N=1: "ulæst fejl eller advarsel" (korrekt dansk); 0: "0 ulæste · alt er læst" + klasse `ok` + grønt flueben-ikon. Mellemrum står mellem tal og tekst, så textContent giver "0 ulæste ...".
- Panel: `#insp.on.errs`, liste `#errlist`, rækker `.errrow`, knap `button[data-laest="<id>"]` (44x44, aria-label "Markér som læst: <agent>, for 2 t siden"), `#errall` (hidden ved 0 ulæste), `<details id="errread"><summary>Læste (n)</summary>` med rækker `.errrow.rd` og `button[data-ulaest="<id>"]`. `<time title>` har fuld dato. Mærke `.sev` viser E1-E4 eller "Fejl"/"Advarsel". Sortering: alvor højest, derefter nyeste.
- Fortryd: den eksisterende toast (`#tundo`, 6 s) efter "læst" og "ulæst".
- Lagring: `localStorage['agentboss-test-laest']` = `{id: ms}`. Ryddes ved indlæsning for poster ældre end 7 dage og, når loggen er hentet, for id'er der ikke findes i loggen. Ingen db-kald.
- `#cntL` i sidemenuen tæller ulæste med niveau `fejl` (advarsler tælles ikke dér, som før).
- Live: nye fejl dukker op øverst mens panelet er åbent (renderAll -> renderErrs). "Se hele loggen" (`data-go="log"`) lukker panelet og går til Log. Escape/`#iclose` lukker, fokus går tilbage til kortet.
- "Læst" rører hverken log eller (kommende) E3/E4-notifikation.

## De ti
1. **Manuskript**: `#spd` (kun synlig i demo; "Tempo 1x" / "4x", `aria-pressed`). Cyklus ca. 40 s ved 1x, 10 s ved 4x: log "Opgave uddelt til X: ..." -> "Trin 1/2/3 af 3: ..." -> vejledning (`niveau:'vejledning'`, felt `til`) -> "Færdig: ..." -> "Skrev efterevaluering" -> "Nyt forslag fra X" -> advarsel/fejl E1/E2/E3. Målt: 60 s ved 4x giver 6 uddelinger, 18 trin, 6 færdig, 6 vejledninger, 8 E-linjer. Kører kun i demo (ingen rigtige data).
2. **Kurer**: `.kurer` i `#fx` (indeni `.org`), Web Animations (transform), 900 ms, fjernes bagefter (0 efter 2 s) og pinger kortet. Udløses, når en besked skifter til `startet`. Reduce: kun ping.
3. **Bue**: `svg.bue` i `#fx` med `data-van`, `data-til`, `data-x1/y1/x2/y2` (endepunkter ligger på kortenes kant), etiket "AR-1 vejleder Jobkontrol", står 8 s. Etiketten står også i `#sstat` og i live-strømmen. Log-feltet for modtager: `til` (også `modtager`/`tilAgent`; ellers findes agenten i teksten). Under 980 px (lodret liste): `.vmark` på begge kort ("Vejleder X" / "Får vejledning af X") i stedet for bue.
4. **Ring**: `svg.ring[data-andel]` (0..1) inde i avataren, når status er arbejder og `trin` er "N af M". Ring erstatter den ubestemte stribe på det kort; uden `trin` er striben som før. Ringen er statisk (ingen overgang).
5. **Taleboble**: `#talk` under Boss-kortet. 9 skabeloner, slice til 80 tegn. Højst ét skift pr. 10 s (næste hændelse udskydes); første hændelse efter indlæsning vises med det samme. Ikke live-region. Udløses af: uddeling, færdig, start, vejledning, fejl, advarsel, nyt forslag, ny evaluering (højeste prioritet i samme runde vinder). Efter 5 min uden hændelse vises standardtekst.
6. **Hvile**: `.ag.rest` (opacity .72, stiplet kant), tekst "Hviler · næste gang <plan>". Hviler = status klar + `sidstAktiv` over 2 t gammel. Agenter uden `sidstAktiv` regnes IKKE som hvilende. Tekstfarver sat til fuld `--label`, så kontrast bliver >= 6 efter dæmpning. Opvågning: `.ag.wake` (scale .97->1, 300 ms).
7. **Færdig**: `.fei` i fast lag `#fxf` med `.st` ("Færdig" + flueben) og 6 `i`-prikker, 600 ms, fjernes efter ca. 1,1 s. Udløses ved arbejder -> klar og ved klik på Godkend i TEST. Reduce: kun `.st`.
8. **Rullende tal**: `.att b.rl > .roll` (translateY, 350 ms) hele tallet (ikke ciffer for ciffer). Rulles kun ved ændring og først efter første indlæsning; efter 450 ms erstattes med almindeligt tal. `aria-label` på kortet = "<tal> <tekst>". Kortene bygges kun om, når indholdet ændres.
9. **Puls**: `#puls` med `#ptr`, `#pdots`, `.pd` (en knap pr. log i dag, `data-pd=<id>`, klasse = niveau), `.pm` (hule planlagte kørsler fra `plan`: "kl. 8:15"; ugedag i teksten skal passe til i dag), `#pnow` (nål, `style.left` i %, opdateres hvert 10. s), `#ptip` (tekst for valgt/hover/fokus). Trykflade 44 px ved <= 760 px eller pointer:coarse.
10. **Kontrolrum**: `#ctlbtn` og tasten K (ikke i felter, ikke når panel er åbent). `body.kr` skjuler menu, kort, besked og lister. Escape lukker (først panel, så kontrolrum); skift til anden fane (1-5) lukker også. Fokus tilbage på `#ctlbtn`. Gemmes ikke.

## Test
- `dashboard-test.js` (original stub) og `dashboard-test2.js` (stub2): 13/13 for FØR og EFTER, 0 fejl, hele snapshot identisk FØR/EFTER i begge størrelser.
- 0 konsolfejl/pageerror, 0 db-skrivninger (`__writes`), ingen horisontal scroll ved 390 (heller ikke i kontrolrum), 0 longtasks i 60 s demo, layout-shift 0,002 (pc) / 0,018 (mobil). Reduce: 0 uendelige animationer, ingen `.kurer`, ingen prikker i `.fei`.
- Kontrast (begge temaer): boble 15-17, fejl-række 6,7-17, `.sev` 4,9 (lys) / 8,3 (mørk), "0 ulæste"/kort 6,7-8,3, hviler 6,0-8,1, puls 6,7-8,3. ("nu" målte 1,2 fordi min måler brugte nålens farve som baggrund; teksten ligger på kortet, accent-ink på kort er > 5.)

## Kendte begrænsninger
- Rullende tal ruller hele tallet, ikke hvert ciffer.
- Ringen springer til ny værdi (ingen animation).
- Tæt på hinanden overlapper prikkernes 44 px trykflader på mobil (øverste vinder); ved mange hændelser samme minut kan en prik være svær at ramme. Tooltip kan også nås via tastatur (fokus).
- Vejleder-mærker på mobil sættes kun på `.ag`-kort (ikke på Boss/stab).
- Bue tegnes én gang ved hændelsen; ændres layout inden for de 8 s (resize), står den forkert til den forsvinder.
- Boss' bobler er skabeloner; "Jeg har sendt X i gang" siges også når Mads selv sender en besked (status startet). Tekst er ikke gennemlæst af Jobkontrol/humanizer endnu (rådgiver-filer fandtes ikke ved bygning).
- Kontrolrum bruger ikke browserens fuldskærms-API, kun fuld bredde/højde i siden.
- Dagens puls tæller logs fra kl. 00:00 lokal tid; `plan`-tekster uden "kl." vises ikke som markør.
