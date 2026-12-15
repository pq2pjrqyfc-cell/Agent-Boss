# INDEX – lovbibliotek (grundlinje for ændringstjek)

Grundlinje lagt: **15-12-2026** af `ah-legal-compliance` (engangskørsel, sandkasse). Næste tjek: den faste jurakørsel **tirsdag kl. 7:19**.
Kilde: retsinformation.dk (ELI). Mærker og metode: se [README.md](README.md).

| Lov | Fil | Gældende version (grundlinje) | Ændringer efter grundteksten, som skal læses med | ELI | Senest tjekket | Status |
|---|---|---|---|---|---|---|
| Forbrugeraftaleloven | [forbrugeraftaleloven.md](forbrugeraftaleloven.md) | LBK 1184 af 28/09/2025 | LOV 723/2025 (i kraft 19/06/2026, § 20 a fortrydelsesfunktion); LOV 558/2025 § 2 (i kraft 27/09/2026) | /eli/lta/2025/1184 | 15-12-2026 | BEKRÆFTET |
| Købeloven | [koebeloven.md](koebeloven.md) | LBK 1853 af 24/09/2021 | ingen fundet | /eli/lta/2021/1853 | 15-12-2026 | BEKRÆFTET (ingen nyere: UDLEDT) |
| Markedsføringsloven | [markedsfoeringsloven.md](markedsfoeringsloven.md) | LBK 1420 af 02/12/2024 | LOV 558/2025 § 1 (i kraft 27/09/2026, grønne udsagn); LOV 1322/2025 (i kraft 20/11/2026, kredit) | /eli/lta/2024/1420 | 15-12-2026 | BEKRÆFTET |
| E-handelsloven | [e-handelsloven.md](e-handelsloven.md) | LOV 227 af 22/04/2002 | LOV 1765/2023 (§§ 14-16) | /eli/lta/2002/227 | 15-12-2026 | UDLEDT (tekst ikke hentet) |
| Prismærkning | [prismaerkning.md](prismaerkning.md) | BEK 1696 af 14/12/2017 | BEK 2292/2021 (§ 9 a førpris); BEK 1351/2025 (brændstof) | /eli/lta/2017/1696 | 15-12-2026 | BEKRÆFTET |
| Produktsikkerhed (DK) | [produktsikkerhed-gpsr.md](produktsikkerhed-gpsr.md) | LBK 22 af 08/01/2026 (produktloven) | – | /eli/lta/2026/22 | 15-12-2026 | BEKRÆFTET |
| GPSR (EU) | [produktsikkerhed-gpsr.md](produktsikkerhed-gpsr.md) | Forordning (EU) 2023/988 | – | eur-lex /eli/reg/2023/988/oj | 15-12-2026 | UDLEDT (ikke hentet i dag) |
| Databeskyttelsesloven | [persondata-gdpr.md](persondata-gdpr.md) | LBK 289 af 08/03/2024 | UKENDT om nyere | /eli/lta/2024/289 | 15-12-2026 | BEKRÆFTET |
| GDPR (EU) | [persondata-gdpr.md](persondata-gdpr.md) | Forordning (EU) 2016/679 | UKENDT (følg "digital omnibus") | eur-lex /eli/reg/2016/679/oj | 15-12-2026 | UDLEDT |
| Ophavsretsloven | [ophavsretsloven.md](ophavsretsloven.md) | LBK 1093 af 20/08/2023 | LOV 676/2024 | /eli/lta/2023/1093 | 15-12-2026 | BEKRÆFTET |
| Varemærkeloven | [varemaerkeloven.md](varemaerkeloven.md) | LBK 88 af 29/01/2019 | ingen fundet | /eli/lta/2019/88 | 15-12-2026 | BEKRÆFTET (ingen nyere: UDLEDT) |
| Momsloven (+ OSS) | [momsloven-oss.md](momsloven-oss.md) | LBK 209 af 27/02/2024 | LOV 332/2024, 1489/2024, 1693/1695/1703 af 2024, 1783/2025 | /eli/lta/2024/209 | 15-12-2026 | BEKRÆFTET (ændringsliste UDLEDT) |
| Bogføringsloven | [bogfoeringsloven.md](bogfoeringsloven.md) | LOV 700 af 24/05/2022 | BEK 205/2024 + BEK 303/2025 (bogføringssystemer) | /eli/lta/2022/700 | 15-12-2026 | BEKRÆFTET (nyere LBK: UKENDT) |

ELI-links er relative til `https://www.retsinformation.dk`.

## Sådan kører ændringstjekket (hver kørsel)
1. For hver række: søg på retsinformation.dk/lovguiden efter nyere LBK, ændringslove (LOV) og bekendtgørelser for loven siden "Senest tjekket". Hent kun ELI-PDF'er (siderne kræver JavaScript).
2. Sammenlign med kolonnen "Gældende version" og "Ændringer". Ny version → opdatér lovfilen, rækken her og skriv en linje i [AENDRINGSLOG.md](AENDRINGSLOG.md).
3. Tjek Forbrugerombudsmandens nyheder og Forbrugerklagenævnets afgørelser om netsalg siden sidst; noter dem i ændringsloggen.
4. Vigtig for Money Maker (nyt krav til webshop, pris, fortrydelse, moms, produktsikkerhed)? → eskalér til `ah-udvikling` i dashboardets log og skriv til Mads.
5. Opdatér "Senest tjekket" for alle rækker, også når intet er ændret.

## Åbne huller (til næste kørsel)
- E-handelsloven: ordret tekst ikke hentet.
- Momsloven § 48 og § 66 d ff. (OSS) ikke nået i teksten.
- Ophavsretsloven § 76/§ 83 ikke nået.
- GPSR og GDPR: EUR-Lex ikke hentet i dag.
- Cookiebekendtgørelsen og forbrugerklageloven mangler i biblioteket (forslag).
- Fuld ordret tekst kræver, at retsinformation.dk tillades i miljøets netværk (se README).
