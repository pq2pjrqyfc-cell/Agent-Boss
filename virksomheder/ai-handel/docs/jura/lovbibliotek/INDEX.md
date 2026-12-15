# INDEX – lovbibliotek (grundlinje for ændringstjek)

Grundlinje lagt: **15-12-2026** af `ah-legal-compliance`. Fuld ordret tekst hentet maskinelt **15-12-2026** (engangskørsel). Næste tjek: den faste jurakørsel **tirsdag kl. 7:19**.
Kilde: retsinformation.dk (ELI-XML via [hent.py](hent.py)). Mærker og metode: se [README.md](README.md).

| Lov | Fil | Gældende version (grundlinje) | Ændringer efter grundteksten, som skal læses med | ELI | Senest tjekket | Status |
|---|---|---|---|---|---|---|
| Forbrugeraftaleloven | [forbrugeraftaleloven.md](forbrugeraftaleloven.md) | LBK 1184 af 28/09/2025 | LOV 723/2025 (i kraft 19/06/2026, § 20 a fortrydelsesfunktion); LOV 558/2025 § 2 (i kraft 27/09/2026) | /eli/lta/2025/1184 | 15-12-2026 | BEKRÆFTET (ordret) |
| Købeloven | [koebeloven.md](koebeloven.md) | LBK 1853 af 24/09/2021 | **NY:** LOV 723/2026 om reparation af varer, § 20 (i kraft ca. 02/09/2026: +12 mdr. reklamationsfrist ved reparation m.m.) | /eli/lta/2021/1853 | 15-12-2026 | BEKRÆFTET (ordret) |
| Markedsføringsloven | [markedsfoeringsloven.md](markedsfoeringsloven.md) | LBK 1420 af 02/12/2024 | LOV 1669/2024 (tobak, ikke relevant); LOV 558/2025 § 1 (i kraft 27/09/2026, grønne udsagn); LOV 1322/2025 (i kraft 20/11/2026, kredit) | /eli/lta/2024/1420 | 15-12-2026 | BEKRÆFTET (ordret) |
| E-handelsloven | [e-handelsloven.md](e-handelsloven.md) | LOV 227 af 22/04/2002 | LOV 569/2022; LOV 1765/2023 (§§ 14-16) | /eli/lta/2002/227 | 15-12-2026 | Version BEKRÆFTET; tekst UDLEDT (ingen tekst i XML) |
| Prismærkning | [prismaerkning.md](prismaerkning.md) | BEK 1696 af 14/12/2017 | BEK 2292/2021 (§ 9 a førpris); BEK 1351/2025 (brændstof) | /eli/lta/2017/1696 | 15-12-2026 | BEKRÆFTET (ordret, inkl. § 9 a) |
| Produktsikkerhed (DK) | [produktsikkerhed-gpsr.md](produktsikkerhed-gpsr.md) | LBK 22 af 08/01/2026 (produktloven) | ingen (retsinformations liste tom) | /eli/lta/2026/22 | 15-12-2026 | BEKRÆFTET (ordret) |
| GPSR (EU) | [produktsikkerhed-gpsr.md](produktsikkerhed-gpsr.md) | Forordning (EU) 2023/988 | – | eur-lex /eli/reg/2023/988/oj | 15-12-2026 | UDLEDT (EUR-Lex ikke åbnet i miljøet) |
| Databeskyttelsesloven | [persondata-gdpr.md](persondata-gdpr.md) | LBK 289 af 08/03/2024 | ingen (retsinformations liste tom) | /eli/lta/2024/289 | 15-12-2026 | BEKRÆFTET (ordret) |
| GDPR (EU) | [persondata-gdpr.md](persondata-gdpr.md) | Forordning (EU) 2016/679 | UKENDT (følg "digital omnibus") | eur-lex /eli/reg/2016/679/oj | 15-12-2026 | UDLEDT |
| Ophavsretsloven | [ophavsretsloven.md](ophavsretsloven.md) | LBK 1093 af 20/08/2023 | LOV 676/2024 | /eli/lta/2023/1093 | 15-12-2026 | BEKRÆFTET (ordret, inkl. §§ 76 og 83) |
| Varemærkeloven | [varemaerkeloven.md](varemaerkeloven.md) | LBK 88 af 29/01/2019 | **NY i biblioteket:** LOV 1668/2024 (opgavebortfald); LOV 1753/2025 (gebyrer) – administrative | /eli/lta/2019/88 | 15-12-2026 | BEKRÆFTET (ordret) |
| Momsloven (+ OSS) | [momsloven-oss.md](momsloven-oss.md) | LBK 209 af 27/02/2024 | LOV 1310/2019, 332/2024 (**§ 48 ophævet → § 71 e**), 1473/2024, 1489/2024, 1693-1695/2024, 1703/2024, 1783/2025; **NY:** LOV 763/2026 (rykkergebyr), LOV 1001/2026 (nulmoms på bøger, i kraft 01/07/2027) | /eli/lta/2024/209 | 15-12-2026 | BEKRÆFTET (ordret, inkl. § 71 e og §§ 66 d-66 j) |
| Bogføringsloven | [bogfoeringsloven.md](bogfoeringsloven.md) | LOV 700 af 24/05/2022 | ingen (retsinformations liste tom); BEK 205/2024 + BEK 303/2025 (bogføringssystemer) | /eli/lta/2022/700 | 15-12-2026 | BEKRÆFTET (ordret) |

ELI-links er relative til `https://www.retsinformation.dk`. Lovnumre for nye ændringslove er udledt af retsinformations journalnummer (fx `A20260072330` = LOV 723/2026); de nye er åbnet og læst.

## Sådan kører ændringstjekket (hver kørsel)
1. Kør `python hent.py status` (fra denne mappe). Den henter XML for hver lov i `LOVE` og viser `Status` og retsinformations liste over ændringer.
2. Sammenlign med kolonnerne "Gældende version" og "Ændringer". `Status` ≠ `Valid` = afløst (find den nye LBK). Ny linje i ændringslisten = ny ændringslov → hent den (`python hent.py tekst lta/<år>/<nr> <§>` eller læs ikrafttræden), opdatér lovfilen, rækken her og skriv en linje i [AENDRINGSLOG.md](AENDRINGSLOG.md).
3. Tjek Forbrugerombudsmandens nyheder og Forbrugerklagenævnets afgørelser om netsalg siden sidst; noter dem i ændringsloggen.
4. Vigtig for Money Maker (nyt krav til webshop, pris, fortrydelse, moms, produktsikkerhed)? → eskalér til `ah-udvikling` i dashboardets log og skriv til Mads.
5. Opdatér "Senest tjekket" for alle rækker, også når intet er ændret.

## Åbne huller (til næste kørsel)
- **E-handelsloven §§ 7, 8, 11-13:** ordret tekst kan ikke hentes maskinelt (retsinformation har kun metadata for loven fra 2002; siden kræver JavaScript). Kræver browserværktøj eller manuel indkopiering.
- GPSR og GDPR: EUR-Lex er ikke åbnet i miljøets netværk.
- LOV 558/2025 (grønne udsagn) og LOV 723/2025's ændringer af §§ 8, 19, 20: ændringsteksten er ikke gengivet ordret endnu (kun § 20 a).
- Cookiebekendtgørelsen og forbrugerklageloven mangler i biblioteket (forslag).

### Lukket 15-12-2026
- Momsloven § 48 og § 66 d ff. – hentet ordret; § 48 viste sig at være ophævet (nu § 71 e).
- Ophavsretsloven § 76 og § 83 – hentet ordret.
- Forbrugeraftaleloven § 20 a (LOV 723/2025) – hentet ordret.
- Prismærkning § 9 a (BEK 2292/2021) – hentet ordret.
- Fuld ordret tekst i stedet for "ordret åbning" i alle lovfiler undtagen e-handelsloven.
