import Toybox.Activity;
import Toybox.ActivityMonitor;
import Toybox.Complications;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.Position;
import Toybox.SensorHistory;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.UserProfile;
import Toybox.Weather;

// Alt om datafelter samlet ét sted. Datatype = Complications.Type-nummer (0 = tomt).
// Egne typer: 100 højdekurve, 101 tid til solnedgang, 102 kompas, 103 ugenummer, 104 dato + uge, 105 måned + dag,
// 106 næste aftale, 107 vejr i morgen, 108 træningsstatus, 109 løbstid 5 km, 110 løbstid 10 km.
module Data {

    // Sprog på urskiven: 0 dansk, 1 engelsk.
    var sprog as Number = 0;

    function ugeOrd() as String {
        return sprog == 1 ? "WEEK" : "UGE";
    }

    const FARVER = [0xFFFFFF, 0xAAAAAA, 0xFF5500, 0xFFFF00, 0x00FF00, 0x55AAFF, 0x0055FF, 0xFF0000, 0xFF55AA, 0x00FFFF] as Array<Number>;

    function farve(nr as Number) as Number {
        if (nr < 0 || nr >= FARVER.size()) {
            return 0xFFFFFF;
        }
        return FARVER[nr];
    }

    // Kort dansk etiket, der står foran værdien.
    function etiket(type as Number) as String {
        if (type == 104) {
            return ugeOrd() + " " + ugeNu().format("%d");
        }
        if (sprog == 1) {
            return etiketEngelsk(type);
        }
        switch (type) {
            case 1: return "BAT";
            case 2: return "SKR";
            case 3: return "KCAL";
            case 4: return "ETG";
            case 5: return "INT";
            case 13: return "OP";
            case 14: return "NED";
            case 15: return "HØJ";
            case 16: return "TRYK";
            case 17: return "NOT";
            case 18: return "PULS";
            case 19: return "LØB";
            case 20: return "CYK";
            case 21: return "REST";
            case 22: return "STR";
            case 23: return "BB";
            case 24: return "VO2";
            case 35: return "O2";
            case 36: return "ÅND";
            case 37: return "SOL";
            case 38: return "TMP";
            case 39: return "H/L";
            case 42: return "SØVN";
            case 100: return "HØJDE";
            case 101: return "SOL NED";
            case 102: return "KURS";
            case 103: return "UGE";
            case 106: return "AFTALE";
            case 107: return "I MORGEN";
            case 108: return "TRÆNING";
            case 109: return "5 KM";
            case 110: return "10 KM";
            default: return "";
        }
    }

    function etiketEngelsk(type as Number) as String {
        switch (type) {
            case 1: return "BAT";
            case 2: return "STEPS";
            case 3: return "KCAL";
            case 4: return "FLOORS";
            case 5: return "INT";
            case 13: return "RISE";
            case 14: return "SET";
            case 15: return "ALT";
            case 16: return "BARO";
            case 17: return "NOTIF";
            case 18: return "HR";
            case 19: return "RUN";
            case 20: return "BIKE";
            case 21: return "RECOV";
            case 22: return "STRESS";
            case 23: return "BB";
            case 24: return "VO2";
            case 35: return "SPO2";
            case 36: return "RESP";
            case 37: return "SOLAR";
            case 38: return "TEMP";
            case 39: return "H/L";
            case 42: return "SLEEP";
            case 100: return "ALT";
            case 101: return "SUNSET";
            case 102: return "HDG";
            case 103: return "WEEK";
            case 106: return "NEXT";
            case 107: return "TOMORROW";
            case 108: return "TRAINING";
            case 109: return "5K";
            case 110: return "10K";
            default: return "";
        }
    }

    // Værdien som tekst. Mangler data: "--".
    function tekst(type as Number) as String {
        if (type == 0) {
            return "";
        }
        if (type == 6 || type == 104 || type == 105) {
            var info = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
            var dag = (info.day as Number).format("%d");
            if (type == 105) {
                return (sprog == 1 ? MONTHS : MAANEDER)[(info.month as Number) - 1] + " " + dag;
            }
            return (sprog == 1 ? DAYS : DAGE)[(info.day_of_week as Number) - 1] + " " + dag;
        }
        if (type == 103) {
            return ugeNu().format("%d");
        }
        if (type == 100) {
            return ""; // tegnes som kurve
        }
        if (type == 101) {
            var m = minTilSolnedgang();
            if (m == null) {
                return "--";
            }
            return ((m as Number) / 60).format("%d") + (sprog == 1 ? "h" : "t") + ((m as Number) % 60).format("%02d");
        }
        if (type == 102) {
            var a = Activity.getActivityInfo();
            if (a == null || a.currentHeading == null) {
                return "--";
            }
            var grader = Math.toDegrees(a.currentHeading as Float).toNumber();
            grader = (grader + 360) % 360;
            return (sprog == 1 ? DIRECTIONS : RETNINGER)[((grader + 22) % 360) / 45] + " " + grader.format("%d") + "°";
        }
        if (type == 8) {
            var vejr = Weather.getCurrentConditions();
            if (vejr != null && vejr.temperature != null) {
                return (vejr.temperature as Numeric).format("%d") + "°";
            }
            return "--";
        }
        if (type == 1) {
            return System.getSystemStats().battery.format("%d") + "%";
        }
        if (type == 17) {
            return System.getDeviceSettings().notificationCount.format("%d");
        }
        if (type == 18) {
            var act = Activity.getActivityInfo();
            if (act != null && act.currentHeartRate != null) {
                return (act.currentHeartRate as Number).format("%d");
            }
        }
        if (type == 2) {
            var am = ActivityMonitor.getInfo();
            if (am.steps != null) {
                return (am.steps as Number).format("%d");
            }
        }
        if (type == 107) {
            var fc = imorgen();
            if (fc == null) {
                return "--";
            }
            var hi = fc.highTemperature;
            var lo = fc.lowTemperature;
            if (hi == null || lo == null) {
                return "--";
            }
            return (hi as Numeric).toNumber().format("%d") + "/" + (lo as Numeric).toNumber().format("%d") + "°";
        }
        var v = komplikation(type);
        if (v == null) {
            return "--";
        }
        if (type == 106) {
            // Næste aftale: kort, højst 10 tegn.
            var t = v.toString().toUpper();
            return t.length() > 10 ? t.substring(0, 10) : t;
        }
        if ((type == 109 || type == 110) && (v instanceof Number || v instanceof Float)) {
            // Løbstid i sekunder → m:ss eller t:mm:ss.
            var sek = (v as Numeric).toNumber();
            if (sek >= 3600) {
                return (sek / 3600).format("%d") + ":" + ((sek % 3600) / 60).format("%02d") + ":" + (sek % 60).format("%02d");
            }
            return (sek / 60).format("%d") + ":" + (sek % 60).format("%02d");
        }
        if (type == 13 || type == 14) {
            // Sekunder efter midnat → tt:mm
            var s = (v as Number).toNumber();
            return (s / 3600).format("%02d") + ":" + ((s % 3600) / 60).format("%02d");
        }
        if (type == 21 && (v instanceof Number || v instanceof Float)) {
            // Restitution kommer i minutter → vis hele timer, rundet op.
            var min = (v as Numeric).toNumber();
            return ((min + 59) / 60).format("%d") + (sprog == 1 ? "h" : "t");
        }
        if (type == 16 && (v instanceof Number || v instanceof Float) && (v as Numeric).toFloat() > 2000.0) {
            // Lufttryk kommer i pascal → vis hPa.
            return ((v as Numeric).toFloat() / 100.0).toNumber().format("%d");
        }
        if (v instanceof String) {
            return v as String;
        }
        if (v instanceof Float || v instanceof Double) {
            var f = (v as Float).toFloat();
            if (f < 100.0 && f != f.toNumber().toFloat()) {
                return f.format("%.1f");
            }
            return f.toNumber().format("%d");
        }
        if (v instanceof Number || v instanceof Long) {
            return (v as Number).toNumber().format("%d");
        }
        return "--";
    }

    const DAGE = ["SØN", "MAN", "TIR", "ONS", "TOR", "FRE", "LØR"] as Array<String>;
    const MAANEDER = ["JAN", "FEB", "MAR", "APR", "MAJ", "JUN", "JUL", "AUG", "SEP", "OKT", "NOV", "DEC"] as Array<String>;
    const RETNINGER = ["N", "NØ", "Ø", "SØ", "S", "SV", "V", "NV"] as Array<String>;
    const DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"] as Array<String>;
    const MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"] as Array<String>;
    const DIRECTIONS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"] as Array<String>;

    // ---------- Ugenummer (ISO 8601) ----------
    // Mandag er første ugedag; uge 1 er ugen med årets første torsdag.

    function ugeNu() as Number {
        var i = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        return isoUge(i.year as Number, i.month as Number, i.day as Number);
    }

    function erSkudaar(aar as Number) as Boolean {
        return (aar % 4 == 0 && aar % 100 != 0) || aar % 400 == 0;
    }

    // Ugedag 1 = mandag ... 7 = søndag (Sakamotos metode).
    function isoUgedag(aar as Number, md as Number, dag as Number) as Number {
        var t = [0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4] as Array<Number>;
        var a = md < 3 ? aar - 1 : aar;
        var d = (a + a / 4 - a / 100 + a / 400 + t[md - 1] + dag) % 7; // 0 = søndag
        return d == 0 ? 7 : d;
    }

    function dagIAaret(aar as Number, md as Number, dag as Number) as Number {
        var foer = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334] as Array<Number>;
        var n = foer[md - 1] + dag;
        if (md > 2 && erSkudaar(aar)) {
            n += 1;
        }
        return n;
    }

    function ugerIAaret(aar as Number) as Number {
        var jan1 = isoUgedag(aar, 1, 1);
        return (jan1 == 4 || (jan1 == 3 && erSkudaar(aar))) ? 53 : 52;
    }

    function isoUge(aar as Number, md as Number, dag as Number) as Number {
        var uge = (dagIAaret(aar, md, dag) - isoUgedag(aar, md, dag) + 10) / 7;
        if (uge < 1) {
            return ugerIAaret(aar - 1);
        }
        if (uge > ugerIAaret(aar)) {
            return 1;
        }
        return uge;
    }

    // Selvtest af kendte grænsedatoer. Returnerer antal fejl (0 = alt rigtigt).
    function testUger() as Number {
        var cases = [
            [2025, 12, 29, 1], [2026, 1, 1, 1], [2026, 12, 17, 51], [2026, 12, 31, 53],
            [2027, 1, 1, 53], [2027, 1, 3, 53], [2027, 1, 4, 1], [2020, 12, 31, 53],
            [2021, 1, 3, 53], [2024, 12, 30, 1], [2023, 1, 1, 52], [2023, 1, 2, 1]
        ] as Array<Array<Number> >;
        var fejl = 0;
        for (var i = 0; i < cases.size(); i++) {
            var c = cases[i];
            if (isoUge(c[0], c[1], c[2]) != c[3]) {
                fejl++;
            }
        }
        return fejl;
    }

    // ---------- Sol, højde, puls, tryk ----------

    // Minutter til solnedgang (kun i dagtimerne), eller null.
    function minTilSolnedgang() as Number? {
        var a = solTider();
        if (a == null) {
            return null;
        }
        var rest = (a as Array<Number>)[1] - Time.now().value();
        if (rest < 0 || Time.now().value() < (a as Array<Number>)[0]) {
            return null;
        }
        return rest / 60;
    }

    // Højde de sidste 4 timer, ældste først, højst 40 punkter.
    function hoejdekurve() as Array<Float>? {
        if (!(Toybox has :SensorHistory) || !(SensorHistory has :getElevationHistory)) {
            return null;
        }
        var it = SensorHistory.getElevationHistory({:period => new Time.Duration(4 * 3600), :order => SensorHistory.ORDER_OLDEST_FIRST});
        var alle = [] as Array<Float>;
        var s = it.next();
        while (s != null) {
            if (s.data != null) {
                alle.add((s.data as Numeric).toFloat());
            }
            s = it.next();
        }
        if (alle.size() < 2) {
            return null;
        }
        var trin = (alle.size() + 39) / 40;
        var ud = [] as Array<Float>;
        for (var i = 0; i < alle.size(); i += trin) {
            ud.add(alle[i]);
        }
        return ud;
    }

    // Farve efter pulszone, eller den givne farve hvis zoner/puls mangler.
    function pulsFarve(farve as Number) as Number {
        var act = Activity.getActivityInfo();
        if (act == null || act.currentHeartRate == null) {
            return farve;
        }
        var z = UserProfile.getHeartRateZones(UserProfile.getCurrentSport());
        if (z == null || z.size() < 6) {
            return farve;
        }
        var hr = act.currentHeartRate as Number;
        if (hr < z[0]) {
            return farve;
        }
        if (hr < z[1]) {
            return 0x55AAFF;
        }
        if (hr < z[2]) {
            return 0x00FF00;
        }
        if (hr < z[3]) {
            return 0xFFFF00;
        }
        if (hr < z[4]) {
            return 0xFF5500;
        }
        return 0xFF0000;
    }

    // Procent (0-100) til buerne, eller null hvis typen ikke er en procent.
    function procent(type as Number) as Number? {
        if (type == 1) {
            return System.getSystemStats().battery.toNumber();
        }
        if (type == 2) {
            var am = ActivityMonitor.getInfo();
            if (am.steps != null && am.stepGoal != null && (am.stepGoal as Number) > 0) {
                var p = (am.steps as Number) * 100 / (am.stepGoal as Number);
                return p > 100 ? 100 : p;
            }
            return null;
        }
        if (type == 23 || type == 22 || type == 35 || type == 42) {
            var v = komplikation(type);
            if (v != null && (v instanceof Number || v instanceof Float)) {
                var p = (v as Numeric).toNumber();
                return p < 0 ? 0 : (p > 100 ? 100 : p);
            }
        }
        return null;
    }

    // Advarselsfarver: batteri under 15 % altid rødt, skridtmål nået altid grønt.
    function signalFarve(type as Number, farve as Number) as Number {
        if (type == 1 && System.getSystemStats().battery < 15.0) {
            return 0xFF0000;
        }
        if (type == 14 || type == 101) {
            var m = minTilSolnedgang();
            if (m != null && (m as Number) < 60) {
                return 0xFF5500; // under en time til mørke
            }
        }
        if (type == 2) {
            var p = procent(2);
            if (p != null && (p as Number) >= 100) {
                return 0x00FF00;
            }
        }
        return farve;
    }

    // Månefase 0..1 (0 = nymåne, 0,5 = fuldmåne). Kendt nymåne: 6-1-2000 18:14 UTC.
    function maanefase() as Float {
        var dage = (Time.now().value() - 947182440) / 86400.0;
        var p = dage / 29.530589;
        return (p - Math.floor(p)).toFloat();
    }

    // Skumring eller daggry: inden for 45 minutter af solopgang eller solnedgang.
    function erSkumring() as Boolean {
        var a = solTider();
        if (a == null) {
            return false;
        }
        var nu = Time.now().value();
        var op = (a as Array<Number>)[0];
        var ned = (a as Array<Number>)[1];
        return (nu - op).abs() < 2700 || (nu - ned).abs() < 2700;
    }

    // Er det lyst nu? Mellem solopgang og solnedgang; uden vejrdata: kl. 7-17.
    function erDag() as Boolean {
        var a = solTider();
        var nu = Time.now().value();
        if (a != null) {
            return nu >= (a as Array<Number>)[0] && nu <= (a as Array<Number>)[1];
        }
        var h = System.getClockTime().hour;
        return h >= 7 && h < 17;
    }

    // Solopgang og solnedgang i dag som [start, slut] i sekunder, eller null.
    function solTider() as Array<Number>? {
        if (!(Toybox has :Weather) || !(Weather has :getSunrise)) {
            return null;
        }
        var vejr = Weather.getCurrentConditions();
        if (vejr == null || vejr.observationLocationPosition == null) {
            return null;
        }
        var nu = Time.now();
        var op = Weather.getSunrise(vejr.observationLocationPosition as Position.Location, nu);
        var ned = Weather.getSunset(vejr.observationLocationPosition as Position.Location, nu);
        if (op == null || ned == null) {
            return null;
        }
        return [(op as Time.Moment).value(), (ned as Time.Moment).value()] as Array<Number>;
    }

    // Hvor langt dagen er nået mellem solopgang og solnedgang (0..1), eller null.
    function dagsAndel() as Float? {
        if (!(Toybox has :Weather) || !(Weather has :getSunrise)) {
            return null;
        }
        var vejr = Weather.getCurrentConditions();
        if (vejr == null || vejr.observationLocationPosition == null) {
            return null;
        }
        var nu = Time.now();
        var op = Weather.getSunrise(vejr.observationLocationPosition as Position.Location, nu);
        var ned = Weather.getSunset(vejr.observationLocationPosition as Position.Location, nu);
        if (op == null || ned == null) {
            return null;
        }
        var start = (op as Time.Moment).value();
        var slut = (ned as Time.Moment).value();
        if (slut <= start || nu.value() < start || nu.value() > slut) {
            return null;
        }
        return (nu.value() - start).toFloat() / (slut - start);
    }

    // Vejrikon: 0 sol, 1 sky, 2 regn, 3 sne, eller null.
    function vejrikon() as Number? {
        var vejr = Weather.getCurrentConditions();
        if (vejr == null || vejr.condition == null) {
            return null;
        }
        return ikonFraKode(vejr.condition as Number);
    }

    // Tåge eller dis lige nu (vejrkode 8 tåge, 9 dis, 29 tåget, 33 røg osv.).
    function erTaage() as Boolean {
        var vejr = Weather.getCurrentConditions();
        if (vejr == null || vejr.condition == null) {
            return false;
        }
        var c = vejr.condition as Number;
        return c == 8 || c == 9 || c == 29 || c == 30 || c == 33 || c == 35 || c == 39;
    }

    // Lufttrykkets retning de sidste 3 timer: 1 stiger, -1 falder (mere end 1 hPa), -2 falder over 3 hPa, 0 ellers.
    function trykPil() as Number {
        if (!(Toybox has :SensorHistory) || !(SensorHistory has :getPressureHistory)) {
            return 0;
        }
        var it = SensorHistory.getPressureHistory({:period => new Time.Duration(3 * 3600), :order => SensorHistory.ORDER_NEWEST_FIRST});
        var nyeste = it.next();
        var aeldste = nyeste;
        var s = it.next();
        while (s != null) {
            aeldste = s;
            s = it.next();
        }
        if (nyeste == null || aeldste == null || nyeste.data == null || aeldste.data == null) {
            return 0;
        }
        var forskel = (nyeste.data as Numeric).toFloat() - (aeldste.data as Numeric).toFloat();
        if (forskel < -300.0) {
            return -2; // storm på vej: fald over 3 hPa
        }
        if (forskel > 100.0) {
            return 1;
        }
        if (forskel < -100.0) {
            return -1;
        }
        return 0;
    }

    // Vejrudsigten for i morgen, eller null.
    function imorgen() as Weather.DailyForecast? {
        if (!(Weather has :getDailyForecast)) {
            return null;
        }
        var d = Weather.getDailyForecast();
        if (d == null || d.size() < 2) {
            return null;
        }
        return d[1];
    }

    // Vejrikon (0 sol, 1 sky, 2 regn, 3 sne) for en vejrkode.
    function ikonFraKode(c as Number?) as Number? {
        if (c == null) {
            return null;
        }
        var k = c as Number;
        if (k == 0 || k == 22 || k == 23 || k == 40) {
            return 0;
        }
        if (k == 4 || k == 7 || k == 16 || k == 17 || k == 18 || k == 19 || k == 21 || (k >= 43 && k <= 51)) {
            return 3;
        }
        if (k == 3 || k == 6 || k == 10 || k == 11 || k == 12 || k == 13 || k == 14 || k == 15 || (k >= 24 && k <= 28) || k == 31) {
            return 2;
        }
        return 1;
    }

    // Garmins egen datatype for et felt (egne typer 106-110 peger på Garmins nyere typer).
    function garminType(type as Number) as Complications.Type? {
        switch (type) {
            case 106: return Complications.COMPLICATION_TYPE_CALENDAR_EVENTS;
            case 108: return Complications.COMPLICATION_TYPE_TRAINING_STATUS;
            case 109: return Complications.COMPLICATION_TYPE_RACE_PREDICTOR_5K;
            case 110: return Complications.COMPLICATION_TYPE_RACE_PREDICTOR_10K;
        }
        if (type > 0 && type < 100) {
            return type as Complications.Type;
        }
        return null;
    }

    function komplikation(type as Number) as Object? {
        if (!(Toybox has :Complications)) {
            return null;
        }
        var gt = garminType(type);
        if (gt == null) {
            return null;
        }
        try {
            var c = Complications.getComplication(new Complications.Id(gt as Complications.Type));
            return c.value;
        } catch (e) {
            return null;
        }
    }
}
