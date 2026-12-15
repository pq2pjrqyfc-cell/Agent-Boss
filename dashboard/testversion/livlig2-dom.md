# Dom: sb-livlig2 (livlig testversion, runde 2)

Testet 2026-12-15 af Sandkasse Mode, uafhængigt af byggeren. Mine egne scripts og billeder ligger i `/tmp/sandkasse/sb-livlig2/mine/` (maal.js, maal2.js, ro.js, ro2.js/ro4.js, bueshot.js). Jeg testede kopier af foer.html og efter.html. Intet i repoet er rørt, og intet er skrevet til db.

## Dom: BEDRE, med ét forbehold

Fejl-boksen virker, og alle 10 forbedringer kan ses. Intet er gået i stykker, og der er ingen nye fejl. Efter briefens egen regel ("bedre = alle 5 bestået") består mål 4 dog ikke helt: to animationer fra runde 1 starter forfra med et hop på ca. 315 ms ved nye data. Det sker nøjagtig ens i FØR, så det er ikke blevet værre, men det er heller ikke løst. Der er også én synlig grim ting: buens etiket ligger oven i et andet korts navn. Begge rettelser er små (se nederst).

## Mål og tal (FØR -> EFTER)

| # | Mål | FØR | EFTER | Resultat |
|---|---|---|---|---|
| 1 | Fejl-flow, pc lys 1280 + mobil mørk 390 | Kortet tæller alle fejl i 7 dage og fører kun til Log | Begge størrelser: 3 -> 2 (flueben) -> 3 (Fortryd) -> "0 ulæste · alt er læst" + ok-klasse; "Læste (3)"; efter genindlæsning stadig 0; "Markér som ulæst" -> 1; ny E4 live øverst -> 2. `#cntL` 2->1->0->1. Knap 44x44 med rigtig aria-label. Escape lukker, fokus tilbage på kortet. localStorage `agentboss-test-laest` har 3 id'er. **0 db-skrivninger**, 0 mcp, 0 notifikationer, 0 netværkskald | **Bestået** |
| 2 | Regression, `dashboard-test.js` (original stub) + `dashboard-test2.js` (stub2) | 13/13 pr. størrelse, 0 fejl | 13/13 pr. størrelse, 0 fejl. Hele snapshottet er identisk med FØR i begge størrelser og med begge stubs. `skjultMenSynlig` tom. 0 konsolfejl/pageerror i alle mine kørsler | **Bestået** |
| 3 | Alle 10 forbedringer synlige | 0 af 10 | 10 af 10 (se tabellen herunder) | **Bestået** |
| 4 | Rolig bevægelse | Longtasks 0. Hop ved nye data: flow-linjer 1 ms; `beat` (avatar) og `wb` (stribe i beskedbanen) 315 ms | Longtasks 0 (30 s demo ved 4x + 5 nye snapshots). Layout-shift 0,000-0,001. Flow-linjer 1 ms. Kureren er engangs (0 tilbage efter 2 s). **`beat` og `wb@.wbar` hopper stadig 313-382 ms** | **Delvist**: alt nyt er roligt, men et hop fra runde 1 er uændret |
| 5 | Reduceret bevægelse + kontrast | – | Reduce: 0 kørende uendelige animationer, 0 kurerer og 0 fejringsprikker i 20 s demo ved 4x; stemplet "Færdig" vises stadig; "Arbejder" og "trin 2 af 5" står som tekst; intet rullende tal. Laveste kontrast i lys/mørk: boble 17,0/15,6; "nu" 7,6/10,5; puls-tip 6,7/8,3; hviler-kort 6,1/6,5; fejl-rækker 6,7/8,3; E-mærke 4,65/5,7; læste rækker 6,7/8,3; vejleder-mærke (mobil) 9,3 | **Bestået** (E-mærket i lyst tema er tæt på grænsen: 4,65) |
| 6 | Intet vandret scroll ved 390 | 0 | 0 px, også med fejlpanelet åbent og i kontrolrum | **Bestået** |

Filstørrelse: +26.619 B (grænse 30 KB). Ingen eksterne kald.

### De 10 forbedringer, målt hver for sig

1. Manuskript: 30 s ved 4x (`#spd` = "Tempo 4x", aria-pressed=true) gav 3 uddelinger, 9 trin-skift, 3 færdig, 3 vejledninger og 5 E-linjer. Det er over kravet for 60 s. Kører kun i demo.
2. Kurer: 1 `.kurer` under flyvningen, 0 efter 2 s. 2 kurerer set i demo. Ved reduce: 0.
3. Bue: forbinder ar-1 og jobkontrol, endepunkter 1 px fra kortkanten (krav: 12), `aria-hidden="true"`, etiketten står også i live-strømmen. Mobil: mærkerne "Vejleder Jobkontrol" og "Får vejledning af AR-1".
4. Ring: data-andel 0,400 og tegnet andel 0,400 (krav 0,4 ±0,02). "trin 2 af 5" står stadig som tekst.
5. Taleboble: skifter fra "Jeg følger med. 1 agent arbejder nu." til "Jeg har sendt Juridisk rådgiver i gang med opgaven." Ingen role/aria-live.
6. Hvile: 1 hvilende kort, og 1 var forventet. Teksten "Hviler · næste gang hver morgen kl. 8:15", opacity 0,72. Opvågning (`.wake`) kom 1 gang og blev slået fra ved reduce.
7. Fejring: præcis 1 pr. overgang (ingen ved gentaget snapshot) med stempel og 6 prikker. Alt var fjernet bagefter. Ved reduce: stempel og 0 prikker.
8. Rullende tal: ruller kun ved ændring og slutter på 2 (forventet 2). aria-label "2 forslag venter på dig". Ved reduce: ingen rul.
9. Puls: 5 prikker = 5 logliner i dag. Nålen står på 24,03 % (forventet 24,05 %). Prikkerne er knapper, 44x44 på mobil. 2 planlagte markører. Tooltip ved fokus.
10. Kontrolrum: tasten K og knappen åbner det (sidepanelet skjules, pyramiden og pulsen ses). Escape lukker, og fokus går tilbage til `#ctlbtn`. Tasten 2 går til Forslag og lukker kontrolrummet. 0 vandret scroll.

## Skærmbilleder, jeg har kigget på (deviceScaleFactor 1)

- `mine/mobil-moerk-fejlpanel.png`: pænt. Rækker, mærker, flueben, "Læste (1)" og Fortryd-toast ser fine ud, og intet flyder ud.
- `mine/pc-moerk-bue-hvile.png`: **grimt**. Etiketten "AR-1 vejleder Jobkontrol" ligger oven i navnet "Juridisk rådgiver" på kortet imellem, så tekst står på tekst. Buen krydser også det kort.
- `mine/mobil-moerk-kontrolrum.png`: ok. Live-strømmens næste brik ("05.4…") er skåret af i højre kant, men det er den vandrette brik-række inde i boksen og ikke vandret scroll på siden.
- `mine/demo-pc-bue.png`: ok. Pulsprikker samlet ved "nu" ligger tæt, men overlapper ikke grimt.

## Fejl og mindste rettelse (ret ikke selv)

1. **Buens etiket ligger oven i andre kort (pc).** Mindste rettelse: giv `.bue text` en glorie i kortets farve, så den kan læses oven på alt: `paint-order:stroke;stroke:var(--card);stroke-width:4px;stroke-linejoin:round`. Én CSS-linje.
2. **Hop på 315 ms i `beat` (avatar-puls) og `wb` i beskedbanen ved nye data** (arvet fra runde 1). Elementerne bygges om ved hvert snapshot, og deres animation starter så forfra. Mindste rettelse: sæt fasen ud fra uret, når de tegnes, ligesom flow-linjerne. Det vil sige inline `style="--d2:-${Date.now()%1800}ms"` på `.wbar` i `laneHTML`, og en tilsvarende `animation-delay:-${Date.now()%1500}ms` på arbejdende `.ava`. Det er to små ændringer i skabelonerne.
3. **Ikke en fejl i koden, men et punkt i briefen der ikke er opfyldt:** bobleteksterne og fejlpanelets tekster er ikke gennemlæst af Jobkontrol/humanizer (`raad-tekst.md` findes ikke). Det skal gøres, før det bliver et forslag.
4. Lille ting: E-mærket i lyst tema har kontrast 4,65 (byggeren skrev 4,9). Det består, men er tæt på grænsen.

Med rettelse 1 og 2 lavet og en ny kørsel af `mine/ro2.js` (forventet maxHop under 100 ms) består alle 5 mål.
