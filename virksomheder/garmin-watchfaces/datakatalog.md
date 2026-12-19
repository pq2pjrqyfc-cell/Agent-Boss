# Datakatalog – hvad et watch face kan vise (fēnix 8 Solar 51 mm)

Tjekket 17-12-2026 i SDK 9.3.1 (`Devices/fenix8solar51mm`) og Garmins API-docs (Toybox.Complications).
Ur: API 6.0, rund 280×280 MIP, 64 farver (ARGB2222), ingen alpha-blending, watch face-hukommelse 128 KB, Complications understøttet.
Alt skal stadig tjekkes med `has` og `null` ved kørsel: at API'et findes, betyder ikke, at sensoren altid har en værdi.

| Gruppe | Felt (dansk navn i indstillinger) | Kilde |
|---|---|---|
| Krop | Puls | Complication HEART_RATE / Activity.currentHeartRate |
| Krop | Body Battery | Complication BODY_BATTERY / SensorHistory.getBodyBatteryHistory |
| Krop | Stress | Complication STRESS |
| Krop | Iltmætning (Pulse Ox) | Complication PULSE_OX |
| Krop | Vejrtrækning | Complication RESPIRATION_RATE |
| Krop | Søvnscore | Complication SLEEP_SCORE |
| Krop | Restitutionstid | Complication RECOVERY_TIME |
| Krop | Træningsstatus | Complication TRAINING_STATUS |
| Krop | VO2 max (løb/cykel) | Complication VO2MAX_RUN / VO2MAX_BIKE |
| Aktivitet | Skridt (+ mål) | Complication STEPS / ActivityMonitor.steps, stepGoal |
| Aktivitet | Kalorier | Complication CALORIES |
| Aktivitet | Etager | Complication FLOORS_CLIMBED |
| Aktivitet | Intensitetsminutter | Complication INTENSITY_MINUTES |
| Aktivitet | Ugens løbe-/cykeldistance | Complication WEEKLY_RUN_DISTANCE / WEEKLY_BIKE_DISTANCE |
| Aktivitet | Løbstidsforudsigelse 5K/10K/halv/hel | Complication RACE_PREDICTOR_* |
| Friluft | Højde over havet | Complication ALTITUDE |
| Friluft | Lufttryk (havniveau) + tendens | Complication SEA_LEVEL_PRESSURE / SensorHistory.getPressureHistory |
| Friluft | Solopgang / solnedgang | Complication SUNRISE / SUNSET |
| Friluft | Solindfang (Solar) | Complication SOLAR_INPUT / SystemStats.solarIntensity |
| Vejr | Vejr nu (ikon + temperatur) | Complication CURRENT_WEATHER / Weather.getCurrentConditions |
| Vejr | Høj/lav i dag | Complication HIGH_LOW_TEMPERATURE |
| Vejr | Udsigt 1–3 dage | Complication FORECAST_WEATHER_1/2/3DAY |
| Vejr | Temperatur (urets sensor) | Complication CURRENT_TEMPERATURE |
| Ur | Batteri (% og dage) | Complication BATTERY / SystemStats.battery, batteryInDays |
| Ur | Dato / ugedag | Complication DATE / WEEKDAY_MONTHDAY |
| Ur | Notifikationer (antal) | Complication NOTIFICATION_COUNT / DeviceSettings.notificationCount |
| Ur | Næste kalenderaftale | Complication CALENDAR_EVENTS |
| Ur | Telefon forbundet / Forstyr ikke / alarmer | DeviceSettings.phoneConnected, doNotDisturb, alarmCount |
| Ur | Sekunder (kun ved armløft) | System.getClockTime |

Opbygning af valgbare felter (anbefalet, efter Garmin-forummet):
- Én `number`-property pr. felt (`Felt1Data` … `FeltNData`) og én pr. farve (`Felt1Farve` …), plus `KlokkeFarve`, `NotifikationFarve`, `BevaegeligBaggrund` (boolean).
- `settings.xml`: `list`-indstillinger med `listEntry value="<nummer>"`; samme dataliste genbruges for hvert felt. Ingen array/group-settings (virker dårligt).
- Én funktion `hentData(type) as String` og én `farve(nummer) as Number`, så alle muligheder står ét sted.
- `onSettingsChanged()` → læs properties igen + `WatchUi.requestUpdate()`.
- Complications: subscribe kun til de typer, der faktisk er valgt (der er et loft over antal abonnementer).
