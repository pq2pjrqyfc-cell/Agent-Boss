# Lovbibliotek – Money Maker (sandkasse)

Samling af de offentlige danske og EU-regler, der rammer netsalg til forbrugere. Vedligeholdes af rollen **Legal & Compliance** (`ah-legal-compliance`). Ikke juridisk rådgivning: det er en kildesamling.

- **[INDEX.md](INDEX.md)** – hver lov, gældende version, link og senest tjekket. Grundlinje for ændringstjekket.
- **[AENDRINGSLOG.md](AENDRINGSLOG.md)** – hvad der er ændret siden sidst, med dato.
- Én fil pr. lov (se INDEX).

## Mærker
- **BEKRÆFTET** = læst i den officielle tekst (retsinformation.dk / EUR-Lex) ved denne kørsel. "BEKRÆFTET (ordret)" = hele paragraffen står i filen.
- **UDLEDT** = sluttet ud fra officiel tekst eller sekundær kilde (fx lovguiden.dk, brancheorganisation).
- **UKENDT** = ikke fundet eller ikke læst.

## Sådan er teksten hentet
- **Fra 15-12-2026 (aften):** miljøet tillader `www.retsinformation.dk` og `lovtidende.dk` direkte. Teksten hentes maskinelt fra retsinformations ELI-XML (`https://www.retsinformation.dk/eli/lta/<år>/<nr>/xml`) med [hent.py](hent.py) og står **ordret i fuld længde** (alle stk. og nr.) i afsnittet "Ordret tekst" i hver lovfil. Kun fodnoter er udeladt. Love er fri for ophavsret (ophavsretslovens § 9, stk. 1).
- `python hent.py status` viser for hver lov retsinformations `Status` og listen over senere ændringslove – det er grundlaget for tirsdagstjekket.
- `python hent.py tekst lta/2025/1184 18 20a` skriver de nævnte paragraffer som markdown.
- **Begrænsninger:** retsinformations HTML-sider og lovtidende.dk kræver JavaScript (bruges ikke). Meget gamle love (fx e-handelsloven, LOV 227/2002) har kun metadata i XML'en, ingen tekst. EUR-Lex (GPSR, GDPR) er ikke åbnet i miljøet.
- En ændringslov ændrer teksten først, når den er i kraft. Står en ændring i "Senere ændringer" øverst i en lovfil, er den ordrette grundtekst den gamle – læs ændringen med.
- Før 15-12-2026 (aften) stod kun paragraffernes åbningsord (web-hentning med citatgrænse). Det er nu erstattet.

## Andre jurafiler
Handelsbetingelser, privatlivspolitik m.m. skrives af tråden "Gør Money Maker lovlig før salg" i `docs/jura/`. Deres resultat (PR #7, gren `claude/project-thread-t8sq1e`): [handelsbetingelser.md](../handelsbetingelser.md), [privatlivspolitik.md](../privatlivspolitik.md), [regler-som-kode.md](../regler-som-kode.md), [kilder.md](../kilder.md). Lovbiblioteket rører ikke deres filer; de kan henvise hertil. **Bemærk til dem:** handelsbetingelserne skal tage højde for ny § 20 a (fortrydelsesfunktion: knapperne »Fortryd aftale« og »Bekræft fortrydelse«) og købelovens nye § 83, stk. 4 (+12 måneder ved reparation), se AENDRINGSLOG. Fortrydelsesret for varer med kundens eget tryk: se `docs/beslutninger/kundens-eget-tryk.md`.
