---
name: gw-monkeyc
description: "Sådan skrives Monkey C til Garmin watch faces (Connect IQ SDK 8): projektstruktur, WatchFace-klassen, data fra uret, AMOLED lav-strøm, indstillinger og typiske fejl. Brug i trin 3 af gw-proces."
---

# Monkey C til watch faces

Startpunkt: `virksomheder/garmin-watchfaces/skabeloner/watchface/` (bygger tid, dato, puls, skridt, batteri, AMOLED lav-strøm).
Officiel reference: developer.garmin.com/connect-iq/api-docs/ og /monkey-c/. Slå op dér ved tvivl; gæt ikke API-navne.

## Projekt
- `manifest.xml`: `type="watchface"`, unik 32-tegns id, `minApiLevel`, `<iq:products>` med ur-id'er (fx `fr265`, `fr965`, `venu3`, `fenix7`, `epix2pro47mm`). Ur-id'er tjekkes i SDK'ets `devices`-mappe eller Garmins enhedsliste.
- `monkey.jungle`: `project.manifest = manifest.xml`. Ressourcer til én skærmstørrelse: `resources-round-454x454/` osv.
- `resources/strings`, `resources/drawables` (launcher-ikon påkrævet), evt. `resources/fonts`, `resources/settings` + `resources/properties` til brugerindstillinger.
- Butikken kræver bygget med SDK ≥ 8.1.

## WatchFace-klassen
- `onLayout(dc)` én gang; `onUpdate(dc)` tegner alt (ryd skærmen først).
- `onEnterSleep()` / `onExitSleep()`: lav-strøm til/fra. Kald `WatchUi.requestUpdate()`.
- `onPartialUpdate(dc)` kun til sekunder: brug `dc.setClip(...)`, tegn kun et lille felt, ≤ 20 ms.
- AMOLED: `System.getDeviceSettings().requiresBurnInProtection` (tjek med `has` først).

## Data fra uret (alle kan være `null` → vis "--")
- Tid: `System.getClockTime()`; 12/24: `System.getDeviceSettings().is24Hour`.
- Dato: `Time.Gregorian.info(Time.now(), Time.FORMAT_MEDIUM)`.
- Skridt, mål, etager, kalorier: `ActivityMonitor.getInfo()`.
- Puls: `Activity.getActivityInfo().currentHeartRate` (eller `ActivityMonitor.getHeartRateHistory(1, true)`).
- Batteri: `System.getSystemStats().battery` (Float).
- Body Battery, stress, søvn: `Toybox.SensorHistory` (tjek `has` og kræver evt. tilladelse `SensorHistory` i manifestet).
- Vejr: `Toybox.Weather.getCurrentConditions()` (API 3.2+).
- Notifikationer: `System.getDeviceSettings().notificationCount`.
- Complications (API 4.2+): `Toybox.Complications` – kun hvis uret understøtter det.

## Regler
- Ingen hukommelseskrævende billeder i fuld skærm på MIP-ure; hold under urets hukommelsesgrænse (se SDK'ets compiler.json for uret).
- Typer: SDK 8 bruger gradvis typetjek. Sæt `as String`, `as Number` m.m. på funktioner; tjek `null` før brug.
- `Lang.format("$1$:$2$", [a, b])` til tekst; `n.format("%02d")` til tal.
- Ingen netværk, ingen baggrundsopgaver i et watch face, medmindre specen kræver det (og Mads har sagt ja).

## Typiske fejl
- Manglende `import Toybox.Lang;` → typefejl på `Number`/`String`.
- Forkert ur-id i manifest → device download / byg fejler.
- Glemt null-tjek på sensordata → crash på uret ("IQ!"-ikon).
- For mange lyse pixels i AMOLED lav-strøm → uret slukker skærmen.

## Ændringslog
- 15-12-2026: oprettet ud fra Garmins dokumentation og SDK 8-krav.
