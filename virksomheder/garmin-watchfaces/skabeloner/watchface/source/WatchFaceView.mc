import Toybox.ActivityMonitor;
import Toybox.Activity;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.WatchUi;

// Skabelon: digital tid i midten, dato over, puls / skridt / batteri under.
// Følger Garmins regler for AMOLED always-on: få lyse pixels og flyt indholdet lidt hvert minut.
class WatchFaceView extends WatchUi.WatchFace {

    private var _sleeping as Boolean = false;
    private var _burnIn as Boolean = false;
    private var _shiftStep as Number = 0;

    function initialize() {
        WatchFace.initialize();
        var settings = System.getDeviceSettings();
        if (settings has :requiresBurnInProtection) {
            _burnIn = settings.requiresBurnInProtection;
        }
    }

    function onLayout(dc as Dc) as Void {
    }

    function onUpdate(dc as Dc) as Void {
        var w = dc.getWidth();
        var h = dc.getHeight();
        var cx = w / 2;
        var cy = h / 2;

        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();

        if (_sleeping && _burnIn) {
            drawLowPower(dc, cx, cy);
            return;
        }

        // Tid
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx, cy, Graphics.FONT_NUMBER_HOT, timeString(), Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);

        // Dato
        var info = Gregorian.info(Time.now(), Time.FORMAT_MEDIUM);
        var dateStr = Lang.format("$1$ $2$", [info.day_of_week, info.day]);
        dc.setColor(Graphics.COLOR_ORANGE, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx, cy - h * 0.28, Graphics.FONT_SMALL, dateStr, Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);

        // Data under tiden
        dc.setColor(Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
        var dataStr = Lang.format("$1$  $2$  $3$%", [heartRateString(), stepsString(), batteryString()]);
        dc.drawText(cx, cy + h * 0.28, Graphics.FONT_XTINY, dataStr, Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
    }

    // AMOLED lav-strøm: kun tiden, grå, mindre skrift, flyttes op til 4 px hvert minut.
    private function drawLowPower(dc as Dc, cx as Number, cy as Number) as Void {
        _shiftStep = (_shiftStep + 1) % 4;
        var dx = (_shiftStep == 1 || _shiftStep == 2) ? 4 : -4;
        var dy = (_shiftStep >= 2) ? 4 : -4;
        dc.setColor(Graphics.COLOR_DK_GRAY, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx + dx, cy + dy, Graphics.FONT_NUMBER_MEDIUM, timeString(), Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
    }

    private function timeString() as String {
        var clock = System.getClockTime();
        var hour = clock.hour;
        if (!System.getDeviceSettings().is24Hour) {
            hour = hour % 12;
            if (hour == 0) {
                hour = 12;
            }
        }
        return Lang.format("$1$:$2$", [hour.format("%02d"), clock.min.format("%02d")]);
    }

    private function heartRateString() as String {
        var act = Activity.getActivityInfo();
        if (act != null && act.currentHeartRate != null) {
            return (act.currentHeartRate as Number).format("%d");
        }
        return "--";
    }

    private function stepsString() as String {
        var info = ActivityMonitor.getInfo();
        if (info.steps != null) {
            return (info.steps as Number).format("%d");
        }
        return "--";
    }

    private function batteryString() as String {
        return System.getSystemStats().battery.format("%d");
    }

    function onShow() as Void {
    }

    function onHide() as Void {
    }

    function onExitSleep() as Void {
        _sleeping = false;
        WatchUi.requestUpdate();
    }

    function onEnterSleep() as Void {
        _sleeping = true;
        WatchUi.requestUpdate();
    }
}
