# Lovbibliotek – Money Maker (sandkasse)

Samling af de offentlige danske og EU-regler, der rammer netsalg til forbrugere. Vedligeholdes af rollen **Legal & Compliance** (`ah-legal-compliance`). Ikke juridisk rådgivning: det er en kildesamling.

- **[INDEX.md](INDEX.md)** – hver lov, gældende version, link og senest tjekket. Grundlinje for ændringstjekket.
- **[AENDRINGSLOG.md](AENDRINGSLOG.md)** – hvad der er ændret siden sidst, med dato.
- Én fil pr. lov (se INDEX).

## Mærker
- **BEKRÆFTET** = læst i den officielle tekst (retsinformation.dk / EUR-Lex) ved denne kørsel.
- **UDLEDT** = sluttet ud fra officiel tekst eller sekundær kilde (fx lovguiden.dk, brancheorganisation).
- **UKENDT** = ikke fundet eller ikke læst.

## Sådan er teksten hentet (vigtig begrænsning)
- retsinformation.dk er **blokeret fra sandkassens kommandolinje** (netværksregel), og sidens HTML kræver JavaScript. Teksten er derfor hentet med web-hentning af ELI-PDF'en (`https://www.retsinformation.dk/eli/lta/<år>/<nr>/pdf`), som giver en gemt kopi med tidsstempel.
- Web-hentningen tillader kun **korte ordrette citater (højst ca. 125 tegn)**. Derfor står der ordret **åbningen** af hver paragraf (markeret "…" hvor den fortsætter). Den fulde paragraf læses via linket. Lovtekst er fri for ophavsret (ophavsretslovens § 9, stk. 1), så hele teksten må gerne gemmes senere.
- Citaterne er gengivet af et opsummeringsværktøj. De er derfor **BEKRÆFTET som åbningsord**, men skal kontrolleres mod PDF'en, før de bruges i handelsbetingelser.
- **Forslag til Mads (valgfrit):** tillad `www.retsinformation.dk` i miljøets netværksindstillinger. Så kan rollen hente hele teksten via ELI/API og sammenligne automatisk.

## Andre jurafiler
Handelsbetingelser, privatlivspolitik m.m. skrives af tråden "Gør Money Maker lovlig før salg" i `docs/jura/`. Deres resultat (PR #7, gren `claude/project-thread-t8sq1e`): [handelsbetingelser.md](../handelsbetingelser.md), [privatlivspolitik.md](../privatlivspolitik.md), [regler-som-kode.md](../regler-som-kode.md), [kilder.md](../kilder.md). Lovbiblioteket rører ikke deres filer; de kan henvise hertil. **Bemærk til dem:** handelsbetingelserne skal tage højde for ny § 20 a (fortrydelsesfunktion), se AENDRINGSLOG. Fortrydelsesret for varer med kundens eget tryk: se `docs/beslutninger/kundens-eget-tryk.md`.
