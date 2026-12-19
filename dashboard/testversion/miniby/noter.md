# Mini-by fase 1 – noter (Blender bpy 5.3.1)

Kør igen: `python3 byg_by.py alle` (eller `huse|moebler|figurer|kharvox|preview|check`). Scriptet er selvstændigt og skriver i sin egen mappe.
Alle GLB: glTF binary, +Y op, meter, uden Draco/meshopt, ingen teksturer (kun Principled-farver). Figurer vender mod +Z i three.js (Blender -Y).
Størrelse: huse 1,62 MB, moebler 0,80 MB, figurer 0,44 MB, kharvox_chibi 0,69 MB = ca. 3,5 MB.

## Trekanter
huse.glb 33.0k (alle 7) | moebler.glb 16.6k (én af hver) | figur 1,9k (reimportet) | Kharvox 3,0k (2,83k i Blender, kuvert+kop med)
Preview-byen (7 huse, 38 skriveborde/stole/pc, 23 figurer, træer, veje, torv, kran, sne): 147,6k trekanter.

## huse.glb
Rodnoder (ét pr. hus, står på række langs +X, nulstil position ved kloning): `hus_boss` (10x8 m, hems/mezzanin på bagsiden + trappe, portik, guldpyramide, flagstang),
`hus_L` (L-form, terrakotta), `hus_taarn` (rektangel + rundt tårn med tinder og spiraltrappe), `hus_glas` (drivhus med glasvægge),
`hus_terrasse` (hus + hævet træterrasse med parasol/grill), `hus_lab` (rundt laboratorium, kolber, glascylinder, sandkasse-hjørne = Sandkasse Mode),
`vagttaarn` (lille hus + udkigsplatform med øje og projektør, skærmvæg).
Hvert hus er tagløst; ydervægge ca. 1,2 m (+ 6 cm kantliste), indervægge danner 2-3 rum, døråbning, vinduer (glas = materiale `glas`, alphaMode BLEND), trin ved indgang.
Gulv/sokkel i `<kort>_gulv`, ikke-fadebare detaljer i `<kort>_dekor` (hems, trapper, terrasse, tårnbase, lab-udstyr).
Vægobjekter (kan fades): `<kort>_vaeg_*` med kort = boss, L, taarn, glas, terr, lab, vagt. Hems-rækværk og portik hedder også `boss_vaeg_*`.
Empties pr. hus (børn af rodnoden; suffikset efter `__` i Blender er fjernet i filen, så navnene er ens i alle huse – brug getObjectByName på den klonede rod):
`plads_0..N` (siddende figurs rod = hoftens gulvpunkt; rotation om Y i three.js = retning figuren kigger; plads_0 i hus_boss er chefens skrivebord, plads_4/5 i boss står på hems z=1,72),
`doer` (dørtærskel, vender udad), `tavle` (opgavetavle ved døren, vender ind i rummet), `sofa_plads` (sofaens midte, sædehøjde; `sov` ligger langs sofaens X-akse med hoved mod -X),
`kaffe_plads` (hvor figuren står og drikker kaffe, vender mod kaffemaskinen).
Antal pladser: boss 6, L 5, taarn 5, glas 5, terrasse 5, lab 5, vagttaarn 4.
Møbler hører til `moebler.glb`: placér `kontorstol` ved plads (samme rotation), `skrivebord` 0,6 m foran og `computer` oven på bordet (z +0,55) med samme rotation.
Kaffemaskine/sofa/planter vises i previewet, men står ikke i huse.glb.

## moebler.glb (hver node har pivot i gulvet/bordpladen, front = -Y som figuren)
`skrivebord`, `kontorstol` (hjul), `computer` (børn: `skaerm` med eget emissive materiale `skaerm`, `skaerm_linjer`; skærmen står til siden og er drejet mod brugeren),
`sofa`, `kaffemaskine`, `plante`, `plante_stor`, `plante_lille`, `opslagtavle`, `whiteboard`, `parabol`, `kapel` (lille kirke med tårn), `blomsterbue`,
`kassestabel`, `gadelampe` (barn `lys`, emissive), `trae` (gran med sne), `trae_blomst` (lyserød), `baenk`, `flyttebil`, `byggehegn` (+kegler), `kran`, `torv` (8x8 fliser),
`fontaene`, `vej` (3x4 m, kører langs Y), `sneplet` (græsfelt med sne). Meshes hedder `<node>_krop`.
Møbelmaterialer deles (`trae`, `sofa`, `stol` …) og kan farves i three.js.

## figurer.glb og kharvox_chibi.glb
Rod: armatur `figur`. Meshes: `krop`, `hoved_mesh` (shape keys), `haar`, `kuvert`, `kop` (kaffekop; begge skjules af appen ved behov, de er synlige i filen).
Materialer til farvning: `hud`, `toej`, `haar` (Kharvox har fast: teal hud, marineblåt toej, mørkt hår). Faste: `bukser`, `sko`, `oje`, `oje_glans`, `bryn`, `kind`, `mund`, `kuvert`, `kop`, `kaffe`.
Knogler: hofte, ryg, hoved, arm_o_L/R, arm_u_L/R (albue), ben_o_L/R, ben_u_L/R (knæ). Kharvox + hale_0..hale_3. L = figurens venstre (+X).
Shape keys på `hoved_mesh`: `glad`, `koncentreret`, `sur`, `sover` (alle default 0; sæt morphTargetInfluences[dict[navn]] = 1). Ansigt: øjne, bryn, blush, mund (kurve).
Clips (24 fps, glTF-animationer, in-place, loop): idle 3,0 s | gaa 0,8 | sid_tast 0,6 | sid_idle 3,2 | sov 4,0 | jubel 0,7 | hoved_i_haender 3,0 (siddende) | vink 1,4 | drik_kaffe 4,0 (vis `kop`) | snak 2,4 | bær_kuvert 0,85 (vis `kuvert`) | Kharvox desuden hale_svaj 3,0.
Alle Kharvox-clips har halesving. Siddende clips (sid_*, hoved_i_haender) forventer sædehøjde ca. 0,23 m (`kontorstol`), figurens rod står på gulvet (plads_N); sov forventer rod i sofaens sædehøjde.
Kharvox: drage-minotaur, teal skæl, horn, tilbagestrøgent hår, rektangulære briller, orange øjne, jakkesæt, hvid skjorte, bordeauxrødt slips, guld-underside på hale, kløvede hove. Lidt højere end de andre pga. horn.

## Preview
preview_by.png (Cycles, 24 samples, ortografisk skråt oppefra, let sne), preview_figurer.png, preview_hus.png.
Poser i previewet er hentet fra samme pose-funktioner som clips, ikke fra at afspille GLB'en.

## Begrænsninger / kendt
- Ingen teksturer: alt er flade farver. Skærmen "lyser" kun via emissive materiale.
- Rigid skinning (hel kropsdel pr. knogle, kun hale og kerne er glatte) – led ser lidt stive ud tæt på; fint i tycoon-afstand.
- Siddende ben dingler ca. 10 cm over gulvet (chibi-proportion).
- `hoved_i_haender` er siddende; en stående version findes ikke.
- Animationer har ikke morph-kanaler; udtryk skiftes i koden.
- Hus-tårn (taarn) og vagttårnets platform er åbne; ingen tage. Hems i hus_boss er den eneste 2. etage.
- Interiør i huse.glb er kun struktur + faste dekorationer. Preview-møbler placeres af scriptet ud fra pladserne.
- Cycles-preview har ingen tone-mapping ud over Standard; farver er mættede med vilje.
