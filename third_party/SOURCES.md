# Eksterne skills – kilder og versioner

Hentet 14-12-2026 fra de originale repos, gennemlæst og låst til disse commits.
Opdatér kun med `scripts/vendor-skills.sh` efter Mads' ja, og læs diffen først.

| Pakke | Kilde | Commit | Licens | Hvad er med |
|---|---|---|---|---|
| Ponytail | github.com/DietrichGebert/ponytail | c01848810e99 | MIT | 7 skills (ponytail, -review, -audit, -debt, -gain, -help, -task-to-pr). Pluginets hooks er ikke med (de kører ikke i cloud-tråde). |
| Matt Pocock engineering | github.com/mattpocock/skills | 665a2d04a818 | MIT | 20 skills fra `skills/engineering`. `code-review` hedder `mp-code-review` her for ikke at støde sammen med den indbyggede /code-review. |
| Corey Haines marketing | github.com/coreyhaines31/marketingskills | 913b9028f339 | MIT | 46 marketing-skills. Nogle bruger API-nøgler til betalte tjenester; de bruges kun, hvis Mads selv sætter en nøgle op. |
| Apple Design | github.com/dickwu/apple-design-skill | 244c4464ceac | MIT | Skillen `apple-design` (plugin-udgaven med den kuraterede guide). |
| Humanizer | github.com/blader/humanizer | a7d8ee075f06 | MIT | Skillen `humanizer`. |
| Anthropic skills | github.com/anthropics/skills | c82f95bc9d46 | Apache-2.0 | Kun `webapp-testing` (Playwright-test af web-sider), til Sandkassen. Gennemlæst 14-12-2026: kun lokale scripts, intet sendes ud. |
| UI UX Pro Max | github.com/nextlevelbuilder/ui-ux-pro-max-skill | 8b1c52645dde | MIT | Kun hoved-skillen `ui-ux-pro-max` (stil-, farve-, font- og UX-database med lokalt søgescript). Gennemlæst 15-12-2026: ingen netværkskald, ingen hooks. Til dashboardets testversion i Sandkassen. |

Brugt i GitHub-workflowet (ikke som skill):
- **connect-iq-sdk-manager-cli** (github.com/lindell/connect-iq-sdk-manager-cli, Apache-2.0), tag v0.8.4 / commit ed5d91fbacc0. Henter Connect IQ SDK og ure i `.github/workflows/garmin-byg.yml`. Gennemlæst 15-12-2026: kontakter kun Garmins egne servere (developer.garmin.com, api.gcs.garmin.com, sso.garmin.com, services.garmin.com); install-scriptet tjekker sha256.

Ikke installeret:
- **Garmin-skills/plugins**: der fandtes ingen gennemprøvede Claude-skills eller plugins til Connect IQ/Monkey C (søgt 15-12-2026). Skillene gw-* er derfor skrevet her ud fra Garmins dokumentation.
- **Connect IQ-dokumentations-MCP'er** (fx ztuskes/garmin-documentation-mcp-server, deugene/connect-iq-mcp): lokale servere, der kun kan køre på Mads' pc, ikke i cloud-tråde. Ikke nødvendige nu.
- **garmin-dev** (github.com/wistrand/garmin-dev): Docker-miljø med simulator. Ingen licens → ikke kopieret; kun brugt som læsning om faldgruber.
- **RTK** (github.com/rtk-ai/rtk, Apache-2.0 + BUSL-1.1): sparer tokens ved at komprimere kommando-output via et hook og et program. Hooks fra repoet kører ikke i cloud-tråde, og programmet findes ikke i containeren. Kan i stedet installeres på Mads' egen pc eller via miljøets opsætningsscript (Mads' indstilling).

Allerede på Mads' konto, derfor ikke kopieret hertil:
- **Caveman** (github.com/JuliusBrussee/caveman, Apache-2.0): plugin på kontoen. `.caveman/config.json` sætter den til at starte slukket (`manual`) i dette repo, så Boss ikke skriver hulemandssprog til Mads.
- **Graphify** (Graphify Labs, Apache-2.0): connector på kontoen.
- **skill-creator** (anthropics/skills): findes som konto-skill (`anthropic-skills:skill-creator`). Sandkassen bruger den til evals og blind A/B-sammenligning af skills og prompts.

Licenstekster: `third_party/licenses/`.
Tjek ved hentning: ingen skjulte instruktioner, ingen kode der sender data ud; hooks i Ponytail og Caveman skriver kun lokale filer (Ponytails webhook er tom som standard).
