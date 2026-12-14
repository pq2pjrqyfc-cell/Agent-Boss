# Sandkassens testværktøj til kode og dashboard

- `stub.js`: fast, opdigtet test-input (virksomheder, agenter, beskeder) og en falsk `window.claude`. Ingen rigtige data.
- `dashboard-test.js`: kører FØR og EFTER af dashboardet på samme input i pc (lys) og mobil (mørk), klikker de faste testtilfælde igennem og måler det, brugeren ser.

Kopierne lægges altid uden for repoet: `/tmp/sandkasse/<test-id>/foer.html` og `efter.html`.

    node scripts/sandkasse/dashboard-test.js /tmp/sandkasse/<id>/foer.html /tmp/sandkasse/<id>/efter.html

Se skillen boss-sandkasse, afsnit "Kode og dashboard".
