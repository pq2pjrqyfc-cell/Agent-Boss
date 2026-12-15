# Blokeringer – Garmin Watch Faces

Ting kun Mads kan gøre. Intet af det koster penge.

| # | Hvad | Hvorfor | Status |
|---|---|---|---|
| B1 | Opret en gratis Garmin-konto (har du Garmin Connect, har du den allerede) | SDK'et kan kun hentes med login | Åben |
| B2 | Læg login i GitHub som hemmeligheder: `GARMIN_USERNAME` og `GARMIN_PASSWORD` (repo → Settings → Secrets and variables → Actions) | Så workflowet kan hente SDK'et og bygge | Åben |
| B3 | Læs Garmins SDK-licens og godkend den: læs licensen på https://developer.garmin.com/downloads/connect-iq/sdks/agreement.html og læg derefter hashen (står i workflowet `garmin-byg`'s log under "Vis SDK-licensen") som hemmeligheden `CIQ_AGREEMENT_HASH` | Licensen skal godkendes af en person, ikke af en AI | Åben |
| B4 | Har kontoen totrinsbekræftelse (MFA), kan login i GitHub fejle | Så bygger vi på Mads' pc i stedet (Remote Control) | Ukendt |
| B5 | Fast udviklernøgle (`CIQ_DEVELOPER_KEY`) | Kun nødvendig før butik: samme nøgle skal bruges ved hver opdatering | Senere |
| B6 | Udgivelse i Connect IQ Store | Kræver Mads' ja pr. watch face | Senere |
