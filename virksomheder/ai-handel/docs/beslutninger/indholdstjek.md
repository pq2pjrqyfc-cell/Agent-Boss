# Indholdstjek af kundens billeder – valg

Dato: 15-12-2026. Mads bad om et forslag og lod Agent Boss vælge. Valgt af udviklingsagenten på Boss' vegne.

**Valg: to led.**
1. **Automatisk: Google Cloud Vision** (logoer, ansigter, upassende indhold) ved upload. Kode: `src/moneymaker/moderation_google.py`, testet mod dokumenterede svar (ikke mod den rigtige tjeneste endnu).
2. **Agenten ah-design-kontrol** (Claude, skill `skills/design-kontrol/SKILL.md`) ser kun de tilbageholdte designs og giver Mads en anbefaling. Frigivelse kræver stadig Mads' passkey.

| Mulighed | Finder logoer | Pris | Vurdering |
|---|---|---|---|
| **Google Cloud Vision** | Ja (Logo Detection) | 1.000 gratis pr. funktion pr. måned, derefter 1,50 USD pr. 1.000 (cloud.google.com/vision/pricing). 3 funktioner pr. billede ≈ 3 øre | **Valgt.** Det eneste af de tre, der finder varemærker, og det er den største risiko |
| Azure AI Content Safety | Nej (kun had, vold, seksuelt, selvskade) | 5.000 billeder/md. gratis, stopper ved grænsen (azure.microsoft.com/pricing/details/content-safety) | Fanger ikke logoer. Kan senere bruges som ekstra tjek |
| Kun en Claude-agent | Ja, med skøn | Inden for abonnementet, men en session tager ca. 1 minut og kører ikke døgnet rundt | God som andet led, for langsom og ustabil som eneste tjek |

**Mads' skridt (når CVR er på plads):** Opret en Google Cloud-konto med fakturering, slå Cloud Vision API til, lav en API-nøgle, der kun må bruge Vision API, og sæt et budget-loft (fx 10 kr./md.). Indtil da bliver alle personlige designs holdt tilbage til hans manuelle godkendelse.
