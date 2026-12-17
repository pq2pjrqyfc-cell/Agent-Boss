# Statusblok til eksisterende planlagte opgaver

Godkendt af Mads 14-12-2026. Sættes øverst i prompten på hver agents planlagte opgave, med <ID> skiftet til agentens id fra agents/registry.json (fx ar-1-ai-radar, ea-1-mailsortering).
Opgaverne hører til projektet, hvor de blev oprettet, og deres prompt kan kun ændres derfra.

```
DASHBOARD (tilføjet 2026-12-14, godkendt af Mads): Meld status til Agent Boss' dashboard. Brug værktøjet ArtifactData med url https://claude.ai/artifact/9U8Q5S7jd6F7emkLGXGL7k (ret med update + if_version). Findes ArtifactData ikke: indlæs med ToolSearch "select:mcp__claude-artifacts__db_get,mcp__claude-artifacts__db_write" og brug slug 4492c00b-1310-42a2-a5b3-35603f67300b (her: op "merge" + ifVersion). Dit dokument: agenter/<ID>. Tider i millisekunder (date +%s%3N).
- Start: læs agenter/<ID>, ret derefter med version (update / op "merge"): {status:"arbejder", nu:"<hvad du gør>", trin:"1/<N>", sidstAktiv, model:"<haiku|sonnet|opus>", modelBegrundelse:"<kort>"}. Ved slut samme med status "klar" (eller "fejl") og nu = kort resultat. Højst 4 statusopdateringer pr. kørsel.
- Slut: skriv "set" på evalueringer/<ID>-<ÅÅÅÅMMDD>: {tid, agent:"<ID>", opgave, model, gikGodt, kunneBedre, hvordan, hvem, karakter (1-10)}. Kun ting du faktisk så.
- Fejl: skriv "set" på log/<ID>-<tid>: {tid, agent:"<ID>", niveau:"fejl", alvor:"E1-E4", tekst}.
- Rør aldrig feltet modelLaas. Dashboardet må aldrig forsinke eller ændre selve opgaven: fejler et kald, eller findes værktøjerne ikke, så fortsæt, og skriv i stedet linjen "DASHBOARD-STATUS: <status> · <kort resultat>" og en blok "EFTEREVALUERING:" (opgave / gik godt / kunne gøres bedre / hvordan / hvem / karakter) i din sidste besked.

```
