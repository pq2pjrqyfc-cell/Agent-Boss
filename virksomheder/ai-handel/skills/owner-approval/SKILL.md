---
name: owner-approval
description: "Money Maker tværgående skill: Vis ejeren præcis handling, konsekvens og udløb."
---

# owner-approval

Vis ejeren præcis handling, konsekvens og udløb. Serveren laver WebAuthn-challenge bundet til handlingens hash (auth.action_options) og verificerer (auth.verify_action). En chatbesked er aldrig en godkendelse.

Gælder alle roller. Prompts instruerer; koden i src/moneymaker håndhæver.

## Versionshistorik
- 0.3.0 (14-12-2026): oprettet.
