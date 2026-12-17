import Toybox.Application;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.System;
import Toybox.Timer;
import Toybox.WatchUi;

// Måneskin: stor digital klokke på et nattebjerglandskab.
// 6 eller 8 valgbare felter. Bevægelse (stjerner, skyer, sø, stjerneskud) kun i høj-strøm (~10 s ved armløft).
class MaaneskinView extends WatchUi.WatchFace {

    // Stjerner i baggrundsbilledet (x, y), fundet i billedet.
    const STJERNER = [117, 11, 160, 11, 143, 16, 93, 17, 175, 18, 199, 24, 70, 29, 80, 33, 99, 33, 158, 33, 144, 38, 62, 45, 227, 45, 157, 52, 119, 53, 70, 57, 38, 58, 127, 63, 97, 66] as Array<Number>;

    private var _baggrund as BitmapResource?;
    private var _timer as Timer.Timer?;
    private var _vaagen as Boolean = false;
    private var _frame as Number = 0;

    // Indstillinger
    private var _layout as Number = 6;
    private var _bevaegelse as Boolean = true;
    private var _klokkeFarve as Number = 0xFFFFFF;
    private var _notifFarve as Number = 0xFFFFFF;
    private var _data as Array<Number> = [6, 8, 18, 2, 1, 23, 13, 15] as Array<Number>;
    private var _farver as Array<Number> = [0xFFFFFF, 0xFFFFFF, 0xFFFFFF, 0xFFFFFF, 0xFFFFFF, 0xFFFFFF, 0xFFFFFF, 0xFFFFFF] as Array<Number>;

    function initialize() {
        WatchFace.initialize();
        laesIndstillinger();
    }

    function laesIndstillinger() as Void {
        _layout = tal("Layout", 6);
        _bevaegelse = sand("Bevaegelse", true);
        _klokkeFarve = Data.farve(tal("KlokkeFarve", 0));
        _notifFarve = Data.farve(tal("NotifFarve", 0));
        for (var i = 0; i < 8; i++) {
            _data[i] = tal("F" + (i + 1) + "Data", _data[i]);
            _farver[i] = Data.farve(tal("F" + (i + 1) + "Farve", 0));
        }
        // Farvetema overskriver de enkelte farver (0 = Eget).
        var tema = tal("Tema", 0);
        if (tema >= 1 && tema <= 3) {
            var t = TEMAER[tema - 1] as Array<Number>;
            _klokkeFarve = t[0];
            _notifFarve = t[1];
            for (var j = 0; j < 8; j++) {
                _farver[j] = t[2 + (j % 2)];
            }
        }
        _baggrundValg = tal("Baggrund", 0);
        _nat = sand("Nat", false);
        _natStart = tal("NatStart", 23);
        _natSlut = tal("NatSlut", 6);
    }

    // Tema: klokke, notifikation, felt A, felt B.
    const TEMAER = [
        [0xFFFFFF, 0x00FFFF, 0xAAFFFF, 0x55AAFF],
        [0xFFAA00, 0xFF55AA, 0xFFFF55, 0xFF5500],
        [0x55FFAA, 0x55FFFF, 0x00FF55, 0xAA55FF]
    ] as Array<Array<Number> >;

    private var _nat as Boolean = false;
    private var _baggrundValg as Number = 0; // 0 automatisk, 1 altid nat, 2 altid dag
    private var _dag as Boolean = false;
    private var _visesDag as Boolean? = null;
    private var _natStart as Number = 23;
    private var _natSlut as Number = 6;

    private function erNat() as Boolean {
        if (!_nat) {
            return false;
        }
        var h = System.getClockTime().hour;
        if (_natStart <= _natSlut) {
            return h >= _natStart && h < _natSlut;
        }
        return h >= _natStart || h < _natSlut;
    }

    private function tal(noegle as String, standard as Number) as Number {
        try {
            var v = Application.Properties.getValue(noegle);
            if (v instanceof Number) {
                return v as Number;
            }
        } catch (e) {
        }
        return standard;
    }

    private function sand(noegle as String, standard as Boolean) as Boolean {
        try {
            var v = Application.Properties.getValue(noegle);
            if (v instanceof Boolean) {
                return v as Boolean;
            }
        } catch (e) {
        }
        return standard;
    }

    function onLayout(dc as Dc) as Void {
        _visesDag = null;
    }

    function onUpdate(dc as Dc) as Void {
        var w = dc.getWidth();
        var cx = w / 2;

        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        // Dag- eller natbillede. Kun ét billede er indlæst ad gangen.
        _dag = _baggrundValg == 2 || (_baggrundValg == 0 && Data.erDag());
        if (_visesDag == null || _visesDag != _dag || _baggrund == null) {
            _baggrund = null;
            _baggrund = WatchUi.loadResource(_dag ? Rez.Drawables.BaggrundDag : Rez.Drawables.Baggrund) as BitmapResource;
            _visesDag = _dag;
        }
        if (_baggrund != null) {
            dc.drawBitmap(0, 0, _baggrund as BitmapResource);
        }
        if (!_dag) {
            tegnMaanefase(dc);
        }

        // Natlig strømspar: dæmpet baggrund og kun klokken.
        if (erNat()) {
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
            for (var y = 0; y < w; y += 2) {
                dc.drawLine(0, y, w, y);
            }
            tekstMedKant(dc, cx, 128, Graphics.FONT_NUMBER_HOT, tidTekst(), _klokkeFarve);
            return;
        }

        tegnBevaegelse(dc);
        tegnSol(dc);

        // Buer i siderne (felt 5 og 6)
        tegnBue(dc, _data[4], _farver[4], true);
        tegnBue(dc, _data[5], _farver[5], false);

        // Notifikationer øverst
        tegnNotifikation(dc, cx, 22);
        tegnStatusikoner(dc, cx, 22);

        // Felter over klokken
        tegnFelt(dc, _data[0], _farver[0], 82, 72);
        // Felt 2 rykket ind mod midten, så det ikke ligger oven i månen.
        tegnFelt(dc, _data[1], _farver[1], 160, 72);

        // Klokken
        var tid = tidTekst();
        tekstMedKant(dc, cx, 128, Graphics.FONT_NUMBER_HOT, tid, _klokkeFarve);
        if (_vaagen) {
            var sek = System.getClockTime().sec.format("%02d");
            tekstMedKant(dc, cx, 172, Graphics.FONT_XTINY, sek, _klokkeFarve);
        }

        // Felter under klokken
        tegnFelt(dc, _data[2], _farver[2], 82, 192);
        tegnFelt(dc, _data[3], _farver[3], 198, 192);

        // Ekstra række ved 8 felter
        if (_layout == 8) {
            tegnFelt(dc, _data[6], _farver[6], 92, 226);
            tegnFelt(dc, _data[7], _farver[7], 188, 226);
        }
    }

    // ---------- Månefase, sol og ikoner ----------

    // Mørk skygge over den malede måne (center 192,58, radius 18) ud fra dagens månefase.
    private function tegnMaanefase(dc as Dc) as Void {
        var p = Data.maanefase();
        if (p > 0.47 && p < 0.53) {
            return; // fuldmåne: ingen skygge
        }
        var mx = 192;
        var my = 58;
        var r = 18;
        var c = Math.cos(2 * Math.PI * p);
        dc.setColor(0x000055, Graphics.COLOR_TRANSPARENT);
        for (var dy = -r; dy <= r; dy++) {
            var hw = Math.sqrt(r * r - dy * dy);
            var fra;
            var til;
            if (p < 0.5) {
                fra = -hw;
                til = hw * c;
            } else {
                fra = -hw * c;
                til = hw;
            }
            if (til > fra) {
                dc.drawLine(mx + fra.toNumber(), my + dy, mx + til.toNumber() + 1, my + dy);
            }
        }
    }

    // Lille sol langs den nederste kant: venstre = solopgang, højre = solnedgang.
    private function tegnSol(dc as Dc) as Void {
        var andel = Data.dagsAndel();
        if (andel == null) {
            return;
        }
        var cx = dc.getWidth() / 2;
        var r = cx - 12;
        var vinkel = Math.toRadians(210 + 120 * (andel as Float));
        var x = cx + (r * Math.cos(vinkel)).toNumber();
        var y = cx - (r * Math.sin(vinkel)).toNumber();
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(x, y, 6);
        dc.setColor(0xFFFF00, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(x, y, 4);
    }

    // Små vejrikoner: 0 sol, 1 sky, 2 regn, 3 sne.
    private function tegnVejrikon(dc as Dc, x as Number, y as Number, farve as Number) as Void {
        var ikon = Data.vejrikon();
        if (ikon == null) {
            return;
        }
        if (ikon == 0) {
            dc.setColor(0xFFFF00, Graphics.COLOR_TRANSPARENT);
            dc.fillCircle(x, y, 4);
            return;
        }
        dc.setColor(farve, Graphics.COLOR_TRANSPARENT);
        dc.fillRoundedRectangle(x - 6, y - 3, 12, 6, 3);
        dc.fillCircle(x - 1, y - 3, 3);
        if (ikon == 2) {
            dc.setColor(0x55AAFF, Graphics.COLOR_TRANSPARENT);
            dc.drawLine(x - 4, y + 5, x - 5, y + 8);
            dc.drawLine(x, y + 5, x - 1, y + 8);
            dc.drawLine(x + 4, y + 5, x + 3, y + 8);
        } else if (ikon == 3) {
            dc.setColor(0xFFFFFF, Graphics.COLOR_TRANSPARENT);
            dc.fillRectangle(x - 4, y + 5, 2, 2);
            dc.fillRectangle(x, y + 7, 2, 2);
            dc.fillRectangle(x + 4, y + 5, 2, 2);
        }
    }

    // Telefon forbundet og Forstyr ikke, på hver side af notifikationen.
    private function tegnStatusikoner(dc as Dc, cx as Number, y as Number) as Void {
        var s = System.getDeviceSettings();
        dc.setColor(_notifFarve, Graphics.COLOR_TRANSPARENT);
        if (s.phoneConnected) {
            var px = cx - 40;
            dc.drawRoundedRectangle(px - 3, y - 6, 7, 12, 2);
            dc.drawLine(px - 1, y + 3, px + 2, y + 3);
        }
        if (s has :doNotDisturb && s.doNotDisturb) {
            var mx = cx + 40;
            dc.drawCircle(mx, y, 5);
            dc.drawLine(mx - 3, y, mx + 4, y);
        }
    }

    // Lille trekant: op når trykket stiger, ned når det falder.
    private function tegnPil(dc as Dc, x as Number, y as Number, retning as Number, farve as Number) as Void {
        if (retning == 0) {
            return;
        }
        dc.setColor(farve, Graphics.COLOR_TRANSPARENT);
        var d = retning > 0 ? -4 : 4;
        dc.fillPolygon([[x - 4, y - d], [x + 4, y - d], [x, y + d]]);
    }

    // ---------- Tegning ----------

    private function tekstMedKant(dc as Dc, x as Number, y as Number, font as Graphics.FontType, tekst as String, farve as Number) as Void {
        var just = Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER;
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x - 1, y, font, tekst, just);
        dc.drawText(x + 1, y, font, tekst, just);
        dc.drawText(x, y - 1, font, tekst, just);
        dc.drawText(x, y + 1, font, tekst, just);
        dc.setColor(farve, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x, y, font, tekst, just);
    }

    private function tegnFelt(dc as Dc, type as Number, farve as Number, x as Number, y as Number) as Void {
        if (type == 0) {
            return;
        }
        farve = Data.signalFarve(type, farve);
        var et = Data.etiket(type);
        var vaerdi = Data.tekst(type);
        if (type == 8) {
            tegnVejrikon(dc, x - 26, y + 6, farve);
        }
        if (et.length() > 0) {
            tekstMedKant(dc, x, y - 11, Graphics.FONT_XTINY, et, farve);
            tekstMedKant(dc, x, y + 7, Graphics.FONT_TINY, vaerdi, farve);
            if (type == 16) {
                tegnPil(dc, x + dc.getTextWidthInPixels(vaerdi, Graphics.FONT_TINY) / 2 + 7, y + 7, Data.trykPil(), farve);
            }
        } else {
            tekstMedKant(dc, x, y, Graphics.FONT_TINY, vaerdi, farve);
        }
    }

    // Bue langs kanten. Venstre: 150°-210°, højre: 330°-30°.
    private function tegnBue(dc as Dc, type as Number, farve as Number, venstre as Boolean) as Void {
        if (type == 0) {
            return;
        }
        farve = Data.signalFarve(type, farve);
        var cx = dc.getWidth() / 2;
        var cy = dc.getHeight() / 2;
        var r = cx - 6;
        var start = venstre ? 210 : 330;
        var slut = venstre ? 150 : 30;
        dc.setPenWidth(5);
        dc.setColor(0x000055, Graphics.COLOR_TRANSPARENT);
        if (venstre) {
            dc.drawArc(cx, cy, r, Graphics.ARC_CLOCKWISE, start, slut);
        } else {
            dc.drawArc(cx, cy, r, Graphics.ARC_COUNTER_CLOCKWISE, start, slut);
        }
        var p = Data.procent(type);
        if (p != null && (p as Number) > 0) {
            var grader = 60 * (p as Number) / 100;
            dc.setColor(farve, Graphics.COLOR_TRANSPARENT);
            // Fyldes nedefra og op.
            if (venstre) {
                dc.drawArc(cx, cy, r, Graphics.ARC_CLOCKWISE, start, start - grader);
            } else {
                dc.drawArc(cx, cy, r, Graphics.ARC_COUNTER_CLOCKWISE, start, (start + grader) % 360);
            }
        }
        dc.setPenWidth(1);
        // Værdi og etiket inden for buen
        var x = venstre ? 30 : dc.getWidth() - 30;
        tekstMedKant(dc, x, cy - 8, Graphics.FONT_XTINY, Data.etiket(type), farve);
        tekstMedKant(dc, x, cy + 8, Graphics.FONT_XTINY, Data.tekst(type), farve);
    }

    private function tegnNotifikation(dc as Dc, x as Number, y as Number) as Void {
        var antal = System.getDeviceSettings().notificationCount;
        if (antal <= 0) {
            return;
        }
        // Lille kuvert + antal
        var bx = x - 16;
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillRectangle(bx - 1, y - 6, 16, 12);
        dc.setColor(_notifFarve, Graphics.COLOR_TRANSPARENT);
        dc.drawRectangle(bx, y - 5, 14, 10);
        dc.drawLine(bx, y - 5, bx + 7, y + 1);
        dc.drawLine(bx + 13, y - 5, bx + 6, y + 1);
        tekstMedKant(dc, x + 8, y, Graphics.FONT_XTINY, antal.format("%d"), _notifFarve);
    }

    private function tidTekst() as String {
        var clock = System.getClockTime();
        var time = clock.hour;
        if (!System.getDeviceSettings().is24Hour) {
            time = time % 12;
            if (time == 0) {
                time = 12;
            }
        }
        return time.format("%02d") + ":" + clock.min.format("%02d");
    }

    // ---------- Bevægelse ----------

    private function tegnBevaegelse(dc as Dc) as Void {
        var f = _vaagen && _bevaegelse ? _frame : 0;

        // Skyer: står stille i lav-strøm, driver når uret er vågent.
        tegnSky(dc, ((40 + f) % 320) - 40, 76);
        tegnSky(dc, ((210 + f / 2) % 320) - 40, 92);

        if (!(_vaagen && _bevaegelse)) {
            return;
        }

        // Stjerner blinker svagt (kun om natten): nogle dæmpes skiftevis.
        if (!_dag) {
            dc.setColor(0x000055, Graphics.COLOR_TRANSPARENT);
            var n = STJERNER.size() / 2;
            for (var i = 0; i < n; i++) {
                if ((f + i * 3) % 8 < 2) {
                    dc.fillRectangle(STJERNER[i * 2] - 1, STJERNER[i * 2 + 1] - 1, 3, 3);
                }
            }
        }

        // Søen glitrer: korte lysstriber, der flytter sig.
        for (var j = 0; j < 7; j++) {
            var x = 100 + ((j * 37 + f * 5) % 125);
            var y = 216 + ((j * 11 + f) % 24);
            if (_dag) {
                dc.setColor(j % 2 == 0 ? 0xFFFFAA : 0xFFFFFF, Graphics.COLOR_TRANSPARENT);
            } else {
                dc.setColor(j % 2 == 0 ? 0xAAFFFF : 0x55AAFF, Graphics.COLOR_TRANSPARENT);
            }
            dc.drawLine(x, y, x + 4 + (j % 3) * 3, y);
        }

        // Stjerneskud de første ~1,5 sekunder (kun om natten).
        if (!_dag && f >= 2 && f <= 12) {
            var t = f - 2;
            var hx = 150 - t * 7;
            var hy = 20 + t * 3;
            dc.setColor(0x55AAFF, Graphics.COLOR_TRANSPARENT);
            dc.setPenWidth(2);
            dc.drawLine(hx, hy, hx + 21, hy - 9);
            dc.setPenWidth(1);
            dc.setColor(0xFFFFFF, Graphics.COLOR_TRANSPARENT);
            dc.fillRectangle(hx - 1, hy - 1, 3, 3);
        }
    }

    private function tegnSky(dc as Dc, x as Number, y as Number) as Void {
        dc.setColor(0x5555AA, Graphics.COLOR_TRANSPARENT);
        dc.fillRoundedRectangle(x, y, 40, 8, 4);
        dc.fillRoundedRectangle(x + 8, y - 5, 18, 8, 4);
        dc.setColor(0x0055AA, Graphics.COLOR_TRANSPARENT);
        dc.fillRectangle(x + 4, y + 6, 32, 2);
    }

    function onTimer() as Void {
        _frame++;
        if (_frame > 90) {
            stopTimer();
        }
        WatchUi.requestUpdate();
    }

    private function stopTimer() as Void {
        if (_timer != null) {
            (_timer as Timer.Timer).stop();
            _timer = null;
        }
    }

    function onExitSleep() as Void {
        _vaagen = true;
        _frame = 0;
        if (_bevaegelse && !erNat() && _timer == null) {
            _timer = new Timer.Timer();
            (_timer as Timer.Timer).start(method(:onTimer), 120, true);
        }
        WatchUi.requestUpdate();
    }

    function onEnterSleep() as Void {
        _vaagen = false;
        stopTimer();
        WatchUi.requestUpdate();
    }

    function onHide() as Void {
        stopTimer();
    }
}
