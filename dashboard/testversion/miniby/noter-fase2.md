# sb-by2 noter (mini-byen i testversionen)
Filer: foer.html (original fra /home/claude/kx), efter.html (ændret, TEST=true). Bygges af parts/patch.py (CSS, HTML, hoved-script-rettelser) + parts/by.js (3D-modul, indsat som sidste <script type=module>).
Tests: t3.js (adfærd, 34 tjek), t8.js (reduced motion, FPS-vagt, uden WebGL), shots.js (skærmbilleder), lib.js (playwright-opsætning med routes). Skærmbilleder: skaermbillede-*.png.
Publicering kræver: declare_capabilities {assets:{}} (editor-upload) sammen med de nuværende (notifications, sample, tts, dictation, db). Fjern TEST=true og testbar som i de tidligere versioner. GLB'erne hentes fra /_blob/<id> (ids i by.js, SRC).
Afvigelser: "ny agent" = oprettet-felt < 24 t eller ny i snapshot (90 s), ikke sidstAktiv (ville ramme alle aktive agenter). Besøg/bud/pop: figuren "popper" ud/ind (skalerer) i stedet for at gå gennem vægge.
