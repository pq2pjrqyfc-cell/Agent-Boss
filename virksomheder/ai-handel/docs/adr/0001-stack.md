# ADR 0001 – Teknisk grundvalg for sandkassen

Dato 14-12-2026. Status: accepteret for udvikling; ikke en produktionsbeslutning.

- **Python 3 + SQLite** (standardbibliotek): ingen pris, ingen konto, kan flyttes (D15/D23). `BEGIN IMMEDIATE` giver serialiserede skrivninger, så reservationer er atomiske. Til produktion kan schemaet flyttes til Postgres/D1; vurderes i fase 6.
- **py_webauthn 3.0.1** (Duo Labs, BSD) til passkey-verifikation. Ingen egen kryptografi. Testene bruger en software-passkey skrevet i testkoden (cryptography), fordi `soft-webauthn` ikke er kompatibel med cryptography ≥49.
- **Ingen eksterne tjenester** i denne fase. Alle adaptere er mocks med `is_mock=True`, som gatewayen aldrig lader gå live.
- Afvist: Shopify (fast månedsgebyr), GitHub Pages til shop (forbudt til e-handel), Supabase Free alene (pauser efter 7 dage).
