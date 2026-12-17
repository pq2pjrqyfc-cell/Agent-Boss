import Toybox.Activity;
import Toybox.ActivityMonitor;
import Toybox.Complications;
import Toybox.Graphics;
import Toybox.Lang;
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
