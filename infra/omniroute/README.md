# OmniRoute på Azure (v1)

OmniRoute er en "omstillingscentral" for AI-modeller. Agent Boss sender en opgave til OmniRoute,
og OmniRoute sender den videre til OpenAI eller Gemini. Claude-modellerne bruges stadig direkte.

## Hvad scriptet laver
| Del | Valg | Hvorfor |
|---|---|---|
| Server | 1 Linux-VM `Standard_B2ats_v2` i Sweden Central | Billigst stabil løsning. Samme størrelse som Azures 12-måneders gratis-niveau. |
| Disk | 64 GB P6 SSD | Også med i gratis-niveauet. OmniRoutes database (SQLite) ligger her. |
| HTTPS | Caddy + Let's Encrypt | Gratis certifikat, automatisk fornyelse. |
| Adgang | Kun port 80/443 åben, ingen SSH | Mindre angrebsflade. |
| Sikkerhed | `REQUIRE_API_KEY=true`, tilfældig dashboard-kode, krypteret database | API-nøgler til OpenAI/Gemini ligger krypteret. |

Hvorfor ikke Container Apps (skalering til nul)? OmniRoute gemmer sin opsætning i SQLite, og SQLite
på netværksdisk (Azure Files) er ustabilt. En lille VM med egen disk er enklere og mere robust.

## Pris
- Prøveperioden (credits, udløber ca. 7. jan 2027): alt betales af credits. Azure lukker
  tjenesterne, når credits er brugt eller udløbet. Ingen regning, så længe kontoen ikke opgraderes.
- Skøn: ca. 60-80 kr. af credits pr. måned (VM + disk + offentlig IP).
- Efter credits: kontoen skal opgraderes til pay-as-you-go for at fortsætte. VM og disk er så gratis i
  12 måneder; den offentlige IP koster ca. 25 kr./md. **Det kræver Mads' ja.**

## Installation (Mads)
1. Åbn https://shell.azure.com og vælg **Bash**.
2. Upload `deploy.sh` (knappen "Manage files" → Upload) eller indsæt indholdet.
3. Kør `bash deploy.sh`.
4. Scriptet viser adressen og kommandoen til at hente dashboard-koden. Gem koden i din password-manager.

## Opsætning i OmniRoute-dashboardet
1. Log ind på adressen med koden.
2. Tilføj udbydere med **API-nøgler** (ikke abonnement-login):
   - Gemini: nøgle fra https://aistudio.google.com/apikey (har et gratis niveau).
   - OpenAI: nøgle fra https://platform.openai.com/api-keys (betales pr. brug).
3. Opret én API-nøgle til agenterne (fx navnet `agent-boss`).

## Sådan kalder Agent Boss OmniRoute
OmniRoute taler samme sprog som OpenAI's API:

```bash
curl https://<adresse>/v1/chat/completions \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "gemini/gemini-2.5-flash", "messages": [{"role": "user", "content": "Hej"}]}'
```

- `OMNIROUTE_URL` og `OMNIROUTE_API_KEY` lægges som miljøvariabler i Claude-miljøet (Projektindstillinger →
  Cloud environment), aldrig i repoet eller i chatten.
- Claude-skyens netværk blokerer Azure-adresser som standard. Adressen (`<navn>.swedencentral.cloudapp.azure.com`)
  skal tilføjes under **Allowed domains** i samme cloud environment.
- Liste over modeller: `GET /v1/models` med samme nøgle.

## Drift
- Hent dashboard-kode: se sidste linje i scriptets output.
- Opdatér OmniRoute: `az vm run-command invoke -g agentboss-omniroute -n omniroute --command-id RunShellScript --scripts 'docker pull diegosouzapw/omniroute:latest && /opt/omniroute/setup.sh'`
- Slet alt: `az group delete -n agentboss-omniroute --yes`
