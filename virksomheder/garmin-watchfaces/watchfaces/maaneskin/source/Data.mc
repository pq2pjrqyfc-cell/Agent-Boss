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
import Toybox.Weather;

// Alt om datafelter samlet ét sted. Datatype = Complications.Type-nummer (0 = tomt).
module Data {

    const FARVER = [0xFFFFFF, 0xAAAAAA, 0xFF5500, 0xFFFF00, 0x00FF00, 0x55AAFF, 0x0055FF, 0xFF0000, 0xFF55AA, 0x00FFFF] as Array<Number>;

    function farve(nr as Number) as Number {
        if (nr < 0 || nr >= FARVER.size()) {
            return 0xFFFFFF;
        }
        return FARVER[nr];
    }

    // Kort dansk etiket, der står foran værdien.
    function etiket(type as Number) as String {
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
            default: return "";
        }
    }

    // Værdien som tekst. Mangler data: "--".
    function tekst(type as Number) as String {
        if (type == 0) {
            return "";
        }
        if (type == 6) {
            var info = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
            var dage = ["SØN", "MAN", "TIR", "ONS", "TOR", "FRE", "LØR"] as Array<String>;
            return dage[(info.day_of_week as Number) - 1] + " " + (info.day as Number).format("%d");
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
        var v = komplikation(type);
        if (v == null) {
            return "--";
        }
        if (type == 13 || type == 14) {
            // Sekunder efter midnat → tt:mm
            var s = (v as Number).toNumber();
            return (s / 3600).format("%02d") + ":" + ((s % 3600) / 60).format("%02d");
        }
        if (type == 21 && (v instanceof Number || v instanceof Float)) {
            // Restitution kommer i minutter → vis hele timer, rundet op.
            var min = (v as Numeric).toNumber();
            return ((min + 59) / 60).format("%d") + "t";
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
        var c = vejr.condition as Number;
        if (c == 0 || c == 22 || c == 23 || c == 40) {
            return 0;
        }
        if (c == 4 || c == 7 || c == 16 || c == 17 || c == 18 || c == 19 || c == 21 || (c >= 43 && c <= 51)) {
            return 3;
        }
        if (c == 3 || c == 6 || c == 10 || c == 11 || c == 12 || c == 13 || c == 14 || c == 15 || (c >= 24 && c <= 28) || c == 31) {
            return 2;
        }
        return 1;
    }

    // Lufttrykkets retning de sidste 3 timer: 1 stiger, -1 falder (mere end 1 hPa), 0 ellers.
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
        if (forskel > 100.0) {
            return 1;
        }
        if (forskel < -100.0) {
            return -1;
        }
        return 0;
    }

    function komplikation(type as Number) as Object? {
        if (!(Toybox has :Complications)) {
            return null;
        }
        try {
            var c = Complications.getComplication(new Complications.Id(type as Complications.Type));
            return c.value;
        } catch (e) {
            return null;
        }
    }
}
