# Ti forslag (15-12-2026)

## Agent Boss bliver dygtigere
1. **Fast "huskeliste over kendte huller" i boss-runde** – en tabel med åbne problemer (EA-1 slået fra, push fra beskedopgaver, Opus-overvågning). Hvorfor: i dag huskes de kun i noter og glemmes let. Kræver af Mads: et ja.
2. **Overvågning på Haiku/Sonnet i stedet for Opus** – flyt overvågningerne i det andet projekt til en billigere model, med Opus kun ved E3/E4. Hvorfor: sparer brug, så EA-1 kan tændes igen. Kræver: et ja + Sandkasse-test først.
3. **EA-1 tilbage i drift med en "spareplan"** – kør Haiku, færre mails pr. kørsel, start 3 dage om ugen. Hvorfor: den er slået fra pga. brugsgrænsen siden 10-12. Kræver: et ja, og du tænder opgaven.
4. **Humanizer-tjek som fast trin, før tekster sendes til dig** – i boss-efterevaluering og ved alle beskeder/rapporter. Hvorfor: teksterne er ikke humanizer-læst i dag. Kræver: et ja.
5. **Mønster-tæller i efterevalueringerne** – Boss tæller samme svaghed på tværs af evalueringer og foreslår automatisk en rettelse ved 2+ gange (står i boss-runde trin 4, men mangler et felt/tæller). Hvorfor: gør trin 4 målbart. Kræver: et ja.

## Appen (dashboardet) bliver bedre
6. **Beskeder fra planlagte opgaver ind via dashboardet i stedet for repo-push** – opgaver, der ikke kan pushe til repoet, skriver deres forslag i `forslag`, og Boss laver PR'en ved næste runde. Hvorfor: lukker hullet med manglende push. Kræver: et ja.
7. **Forsideboks "Det skal du gøre"** – højst 3 ting øverst (ventende forslag, E3/E4-fejl, slåede-fra agenter). Hvorfor: du skal ikke lede. Kræver: intet ud over et ja til testversionen.
8. **Forbrugs-måler** – lille bjælke, der viser hvor meget af brugsgrænsen agenterne bruger pr. uge (ud fra log og modelvalg, anslået). Hvorfor: så EA-1-situationen ikke kommer bag på os. Kræver: et ja.
9. **Mindre fil, hurtigere side** – dashboard/index.html er ca. 760 kB; flyt store indlejrede dele (fx biblioteker) til CDN eller del filen. Hvorfor: hurtigere på mobil. Kræver: et ja; testes i Sandkassen.
10. **Fast automatisk test før hver udrulning** – Sandkassens Playwright-tests (pc + 390px + reduced-motion) køres altid, før en ny version publiceres. Hvorfor: fanger fejl som "Vis samtale"-knappen før du ser dem. Kræver: et ja.
