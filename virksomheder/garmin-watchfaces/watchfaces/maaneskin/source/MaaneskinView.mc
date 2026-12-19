import Toybox.Application;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.Timer;
import Toybox.WatchUi;

// Måneskin: stor digital klokke på et nattebjerglandskab.
// 6 eller 8 valgbare felter. Bevægelse (stjerner, skyer, sø, stjerneskud) kun i høj-strøm (~10 s ved armløft).
class MaaneskinView extends WatchUi.WatchFace {

    // Stjerner i baggrundsbilledet (x, y), fundet i billedet.
    const STJERNER = [117, 11, 160, 11, 143, 16, 93, 17, 175, 18, 199, 24, 70, 29, 80, 33, 99, 33, 158, 33, 144, 38, 62, 45, 227, 45, 157, 52, 119, 53, 70, 57, 38, 58, 127, 63, 97, 66] as Array<Number>;

    private var _baggrund as BitmapResource?;
    // 0 nat, 1 dag, 2 jul, 3 skumring, 4 efterår (dag), 5 forår (dag)
    private const BILLEDER = [Rez.Drawables.Baggrund, Rez.Drawables.BaggrundDag, Rez.Drawables.BaggrundJul,
        Rez.Drawables.BaggrundSkumring, Rez.Drawables.BaggrundEfteraar, Rez.Drawables.BaggrundForaar] as Array<ResourceId>;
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
        // Profil overskriver felter og layout (0 = Egen).
        var profil = tal("Profil", 0);
        if (profil >= 1 && profil <= 4) {
            var pr = PROFILER[profil - 1] as Array<Number>;
            _layout = pr[0];
            for (var k = 0; k < 8; k++) {
                _data[k] = pr[1 + k];
            }
        }
        // Farvetema overskriver de enkelte farver (0 = Eget).
        var tema = tal("Tema", 0);
        if (tema >= 1 && tema <= 5) {
            var t = TEMAER[tema - 1] as Array<Number>;
            _klokkeFarve = t[0];
            _notifFarve = t[1];
            for (var j = 0; j < 8; j++) {
                _farver[j] = t[2 + (j % 2)];
            }
        }
        _baggrundValg = tal("Baggrund", 0);
        _urtype = tal("Urtype", 0);
        _julValg = tal("Jul", 0);
        Data.sprog = tal("Sprog", 0);
        _ugeVed = sand("UgeVedKlokke", true);
        _pulsZoner = sand("PulsZoner", true);
        _rolig = sand("RoligHvile", false);
        _vinter = sand("Vinter", true);
        _nat = sand("Nat", false);
        _ikoner = sand("Ikoner", true);
        _storKlokke = tal("Klokke", 0) == 1;
        _sekLav = sand("SekLav", false);
        _vejrBillede = sand("VejrBillede", true);
        _natStart = tal("NatStart", 23);
        _natSlut = tal("NatSlut", 6);
    }

    // Tema: klokke, notifikation, felt A, felt B.
    const TEMAER = [
        [0xFFFFFF, 0x00FFFF, 0xAAFFFF, 0x55AAFF],
        [0xFFAA00, 0xFF55AA, 0xFFFF55, 0xFF5500],
        [0x55FFAA, 0x55FFFF, 0x00FF55, 0xAA55FF],
        [0xFFFFFF, 0x55AAFF, 0xFFFFFF, 0x55AAFF],
        [0xFFFFFF, 0xFF0000, 0xFF5555, 0x55FF55]
    ] as Array<Array<Number> >;

    // Profiler: layout, så felt 1-8 (Hverdag, Løb, Fjeldtur, Minimal).
    const PROFILER = [
        [6, 104, 8, 18, 2, 1, 23, 106, 13],
        [8, 104, 8, 18, 21, 2, 24, 109, 110],
        [8, 104, 16, 15, 101, 1, 37, 100, 102],
        [6, 104, 0, 0, 0, 0, 0, 0, 0]
    ] as Array<Array<Number> >;

    private var _nat as Boolean = false;
    private var _urtype as Number = 0; // 0 digital, 1 analog, 2 begge
    private var _ugeVed as Boolean = true;
    private var _pulsZoner as Boolean = true;
    private var _rolig as Boolean = false;
    private var _vinter as Boolean = true;
    private var _ikoner as Boolean = true;
    private var _storKlokke as Boolean = false;
    private var _sekLav as Boolean = false;
    private var _vejrBillede as Boolean = true;
    private var _sparer as Boolean = false; // batteri-skån under 15 %, slås fra igen over 20 %

    // Felternes placering (x, y) og type, så et tryk kan finde det rigtige felt.
    const FELT_X = [82, 160, 82, 198, 30, 250, 92, 188] as Array<Number>;
    const FELT_Y = [72, 72, 192, 192, 140, 140, 226, 226] as Array<Number>;
    var feltX as Array<Number> = [82, 160, 82, 198, 30, 250, 92, 188] as Array<Number>;
    var feltY as Array<Number> = [72, 72, 192, 192, 140, 140, 226, 226] as Array<Number>;

    function feltTyper() as Array<Number> {
        return _data;
    }

    function antalFelter() as Number {
        return _layout == 8 ? 8 : 6;
    }
    private var _baggrundValg as Number = 0; // 0 automatisk, 1 altid nat, 2 altid dag
    private var _dag as Boolean = false;
    private var _visesDag as Number? = null; // hvilket billede er indlæst: 0 nat, 1 dag, 2 jul
    private var _jul as Boolean = false;
    private var _julValg as Number = 0; // 0 automatisk i december, 1 fra, 2 altid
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

    // Alt er tegnet til en skærm på 280 pixels. ssk() skalerer en position til urets egen skærm
    // (fx 260 pixels på fēnix 8 47 mm). På 280 pixels ændrer den intet.
    private var _w as Number = 280;

    private function sk(v as Number) as Number {
        return _w == 280 ? v : (v * _w + 140) / 280;
    }

    function onLayout(dc as Dc) as Void {
        _visesDag = null;
        _w = dc.getWidth();
        for (var i = 0; i < 8; i++) {
            feltX[i] = sk(FELT_X[i]);
            feltY[i] = sk(FELT_Y[i]);
        }
    }

    function onUpdate(dc as Dc) as Void {
        var w = dc.getWidth();
        var cx = w / 2;

        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        // Dag- eller natbillede. Kun ét billede er indlæst ad gangen.
        _dag = _baggrundValg == 2 || (_baggrundValg == 0 && Data.erDag());
        _jul = _julValg == 2 || (_julValg == 0 && (Gregorian.info(Time.now(), Time.FORMAT_SHORT).month as Number) == 12);
        var billede = _jul ? 2 : (_dag ? 1 : 0);
        if (!_jul && _baggrundValg == 0 && Data.erSkumring()) {
            billede = 3;
        } else if (billede == 1) {
            var md = Gregorian.info(Time.now(), Time.FORMAT_SHORT).month as Number;
            if (md >= 9 && md <= 11) {
                billede = 4; // efterår: gyldne træer
            } else if (md >= 3 && md <= 5) {
                billede = 5; // forår: lysegrønne træer
            }
        }
        if (_visesDag == null || _visesDag != billede || _baggrund == null) {
            _baggrund = null;
            _baggrund = WatchUi.loadResource(BILLEDER[billede]) as BitmapResource;
            _visesDag = billede;
        }
        if (_baggrund != null) {
            dc.drawBitmap(0, 0, _baggrund as BitmapResource);
        }
        if (!_dag && !_jul && _visesDag != 3) {
            tegnMaanefase(dc);
        }

        // Natlig strømspar: dæmpet baggrund og kun klokken.
        if (erNat()) {
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
            for (var y = 0; y < w; y += 2) {
                dc.drawLine(0, y, w, y);
            }
            tegnKlokke(dc, cx, false);
            return;
        }

        // Rolig hviletilstand: når uret sover, kun klokken og de to øverste felter.
        var bat = System.getSystemStats().battery;
        if (bat < 15.0) {
            _sparer = true;
        } else if (bat > 20.0) {
            _sparer = false;
        }
        var rolig = (_rolig && !_vaagen) || _sparer;

        if (!rolig) {
            if (_jul) {
                tegnJul(dc);
            } else {
                tegnBevaegelse(dc);
                tegnSol(dc);
            }
        }

        // Buer i siderne (felt 5 og 6)
        if (!rolig) {
            tegnBue(dc, _data[4], _farver[4], true);
            tegnBue(dc, _data[5], _farver[5], false);
        }

        // Notifikationer øverst
        tegnNotifikation(dc, cx, sk(22));
        tegnStatusikoner(dc, cx, sk(22));

        // Felter over klokken
        tegnFelt(dc, _data[0], _farver[0], feltX[0], feltY[0]);
        // Felt 2 rykket ind mod midten, så det ikke ligger oven i månen.
        tegnFelt(dc, _data[1], _farver[1], feltX[1], feltY[1]);

        if (rolig || _storKlokke) {
            tegnKlokke(dc, cx, true);
            return;
        }

        // Felter under klokken
        tegnFelt(dc, _data[2], _farver[2], feltX[2], feltY[2]);
        tegnFelt(dc, _data[3], _farver[3], feltX[3], feltY[3]);

        // Ekstra række ved 8 felter
        if (_layout == 8) {
            tegnFelt(dc, _data[6], _farver[6], feltX[6], feltY[6]);
            tegnFelt(dc, _data[7], _farver[7], feltX[7], feltY[7]);
        }

        // Klokken tegnes sidst, så viserne ligger øverst.
        tegnKlokke(dc, cx, true);
    }

    // Digital, analog eller begge. Ugenummer og sekunder på linjen under klokken.
    private function tegnKlokke(dc as Dc, cx as Number, ekstra as Boolean) as Void {
        if (_urtype == 0) {
            tekstMedKant(dc, cx, sk(_storKlokke ? 140 : 128), _storKlokke ? Graphics.FONT_NUMBER_THAI_HOT : Graphics.FONT_NUMBER_HOT, tidTekst(), _klokkeFarve);
        } else if (_urtype == 2) {
            tekstMedKant(dc, cx, sk(106), Graphics.FONT_MEDIUM, tidTekst(), _klokkeFarve);
        }
        if (ekstra) {
            var linje = "";
            if (_ugeVed) {
                linje = Data.ugeOrd() + " " + Data.ugeNu().format("%d");
            } else if (_vaagen && _urtype == 0 && !_sekLav) {
                // Sekunder kun når ugenummeret er slået fra (analog har sekundviser).
                linje = System.getClockTime().sec.format("%02d");
            }
            if (linje.length() > 0 && !(_storKlokke && _urtype == 0)) {
                // Med sekunder hele tiden rykker ugenummeret lidt til venstre, så sekunderne får plads.
                var lx = (_sekLav && _urtype == 0) ? cx - sk(12) : cx;
                tekstMedKant(dc, lx, sk(_urtype == 0 ? 172 : 168), Graphics.FONT_XTINY, linje, _klokkeFarve);
            }
            if (_sekLav && _urtype == 0 && !_storKlokke) {
                tegnSekunder(dc);
            }
        }
        if (_urtype != 0) {
            tegnAnalog(dc, cx);
        }
    }

    // Sekunder til højre for ugenummeret. Tegnes også hvert sekund i lav-strøm (onPartialUpdate).
    private const SEK_X = 166;
    private const SEK_Y = 172;

    private function tegnSekunder(dc as Dc) as Void {
        tekstMedKant(dc, sk(SEK_X), sk(SEK_Y), Graphics.FONT_XTINY, System.getClockTime().sec.format("%02d"), _klokkeFarve);
    }

    function onPartialUpdate(dc as Dc) as Void {
        if (!_sekLav || _urtype != 0 || _storKlokke || erNat() || _baggrund == null) {
            return;
        }
        dc.setClip(sk(SEK_X) - 9, sk(SEK_Y) - 8, 18, 16);
        dc.drawBitmap(0, 0, _baggrund as BitmapResource);
        tegnSekunder(dc);
        dc.clearClip();
    }

    // ---------- Analogt ur ----------

    private function tegnAnalog(dc as Dc, cx as Number) as Void {
        var ur = System.getClockTime();
        // 12 korte streger langs kanten, tykkere ved 12, 3, 6 og 9.
        for (var i = 0; i < 12; i++) {
            var v = Math.toRadians(i * 30);
            var s = Math.sin(v);
            var c = Math.cos(v);
            var inde = sk(i % 3 == 0 ? 118 : 124);
            var x1 = cx + (inde * s).toNumber();
            var y1 = cx - (inde * c).toNumber();
            var x2 = cx + (sk(134) * s).toNumber();
            var y2 = cx - (sk(134) * c).toNumber();
            dc.setPenWidth(i % 3 == 0 ? 5 : 3);
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
            dc.drawLine(x1, y1, x2, y2);
            dc.setPenWidth(i % 3 == 0 ? 3 : 1);
            dc.setColor(_klokkeFarve, Graphics.COLOR_TRANSPARENT);
            dc.drawLine(x1, y1, x2, y2);
        }
        dc.setPenWidth(1);
        var timeVinkel = ((ur.hour % 12) * 60 + ur.min) / 720.0 * 2 * Math.PI;
        var minVinkel = ur.min / 60.0 * 2 * Math.PI;
        tegnViser(dc, cx, timeVinkel, sk(62), 5, _klokkeFarve);
        tegnViser(dc, cx, minVinkel, sk(100), 4, _klokkeFarve);
        if (_vaagen) {
            var sekVinkel = ur.sec / 60.0 * 2 * Math.PI;
            tegnViser(dc, cx, sekVinkel, sk(108), 1, 0xFF5500);
        }
        // Midterknap
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(cx, cx, 7);
        dc.setColor(_klokkeFarve, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(cx, cx, 5);
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(cx, cx, 2);
    }

    // Viser som aflang polygon med sort kant og en mørk midterstribe (teknisk look).
    private function tegnViser(dc as Dc, cx as Number, vinkel as Float or Double, laengde as Number, bredde as Number, farve as Number) as Void {
        var s = Math.sin(vinkel);
        var c = Math.cos(vinkel);
        var kant = viserPunkter(cx, s, c, laengde + 2, bredde + 2, 14);
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillPolygon(kant);
        dc.setColor(farve, Graphics.COLOR_TRANSPARENT);
        dc.fillPolygon(viserPunkter(cx, s, c, laengde, bredde, 12));
        if (bredde >= 4) {
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
            dc.drawLine(cx + (14 * s).toNumber(), cx - (14 * c).toNumber(), cx + ((laengde - 14) * s).toNumber(), cx - ((laengde - 14) * c).toNumber());
        }
    }

    private function viserPunkter(cx as Number, s as Float or Double, c as Float or Double, laengde as Number, bredde as Number, bag as Number) as Array<[Numeric, Numeric]> {
        var px = (c * bredde).toNumber();
        var py = (s * bredde).toNumber();
        var bx = cx - (bag * s).toNumber();
        var by = cx + (bag * c).toNumber();
        var tx = cx + (laengde * s).toNumber();
        var ty = cx - (laengde * c).toNumber();
        var mx = cx + ((laengde - 8) * s).toNumber();
        var my = cx - ((laengde - 8) * c).toNumber();
        return [[bx - px, by - py], [mx - px, my - py], [tx, ty], [mx + px, my + py], [bx + px, by + py]] as Array<[Numeric, Numeric]>;
    }

    // ---------- Månefase, sol og ikoner ----------

    // Mørk skygge over den malede måne (center 192,58, radius 18) ud fra dagens månefase.
    private function tegnMaanefase(dc as Dc) as Void {
        var p = Data.maanefase();
        if (p > 0.47 && p < 0.53) {
            return; // fuldmåne: ingen skygge
        }
        var mx = sk(192);
        var my = sk(58);
        var r = sk(18);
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
        tegnVejrikonType(dc, Data.vejrikon(), x, y, farve);
    }

    private function tegnVejrikonType(dc as Dc, ikon as Number?, x as Number, y as Number, farve as Number) as Void {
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

    // Små ikoner (ca. 12 x 12) i stedet for etiketter. Returnerer false, hvis typen ikke har et ikon.
    private function tegnIkon(dc as Dc, type as Number, x as Number, y as Number, farve as Number) as Boolean {
        if (type != 1 && type != 2 && type != 3 && type != 15 && type != 18 && type != 23) {
            return false;
        }
        // Sort bund, så ikonet kan ses over lyse bjerge.
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillRoundedRectangle(x - 9, y - 8, 18, 16, 4);
        dc.setColor(farve, Graphics.COLOR_TRANSPARENT);
        if (type == 1) {
            // Batteri med fyld efter niveau.
            dc.drawRectangle(x - 7, y - 4, 13, 8);
            dc.fillRectangle(x + 6, y - 2, 2, 4);
            var b = System.getSystemStats().battery.toNumber();
            dc.fillRectangle(x - 5, y - 2, (9 * b / 100) < 1 ? 1 : 9 * b / 100, 4);
        } else if (type == 2) {
            // Fod (to aftryk) og en ring, der fyldes mod dagens mål.
            dc.fillEllipse(x - 2, y + 1, 2, 4);
            dc.fillEllipse(x + 2, y - 2, 2, 4);
            var p = Data.procent(2);
            dc.setPenWidth(2);
            dc.setColor(0x555555, Graphics.COLOR_TRANSPARENT);
            dc.drawCircle(x, y, 8);
            if (p != null && (p as Number) > 0) {
                dc.setColor(farve, Graphics.COLOR_TRANSPARENT);
                if ((p as Number) >= 100) {
                    dc.drawCircle(x, y, 8);
                    // Flueben: målet er nået.
                    dc.drawLine(x + 5, y - 9, x + 8, y - 6);
                    dc.drawLine(x + 8, y - 6, x + 13, y - 12);
                } else {
                    dc.drawArc(x, y, 8, Graphics.ARC_CLOCKWISE, 90, 90 - 360 * (p as Number) / 100);
                }
            }
            dc.setPenWidth(1);
        } else if (type == 3) {
            // Flamme.
            dc.fillPolygon([[x, y - 7], [x + 5, y + 1], [x + 3, y + 6], [x - 3, y + 6], [x - 5, y + 1], [x - 2, y - 2]]);
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
            dc.fillCircle(x, y + 3, 2);
        } else if (type == 15) {
            // Bjerg.
            dc.fillPolygon([[x - 8, y + 5], [x - 2, y - 5], [x + 1, y], [x + 3, y - 3], [x + 8, y + 5]]);
        } else if (type == 18) {
            // Hjerte.
            dc.fillCircle(x - 3, y - 2, 3);
            dc.fillCircle(x + 3, y - 2, 3);
            dc.fillPolygon([[x - 6, y - 1], [x + 6, y - 1], [x, y + 6]]);
        } else if (type == 23) {
            // Lyn (Body Battery).
            dc.fillPolygon([[x + 2, y - 7], [x - 5, y + 1], [x, y + 1], [x - 2, y + 7], [x + 5, y - 1], [x, y - 1]]);
        }
        return true;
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
        if (s.alarmCount > 0) {
            // Lille vækkeur-klokke: der er en alarm sat.
            var ax = cx + 58;
            dc.drawArc(ax, y + 1, 5, Graphics.ARC_COUNTER_CLOCKWISE, 0, 180);
            dc.drawLine(ax - 5, y + 1, ax - 5, y + 4);
            dc.drawLine(ax + 5, y + 1, ax + 5, y + 4);
            dc.drawLine(ax - 6, y + 4, ax + 7, y + 4);
            dc.fillRectangle(ax - 1, y + 5, 3, 2);
        }
        if (s has :doNotDisturb && s.doNotDisturb) {
            var mx = cx + 40;
            dc.drawCircle(mx, y, 5);
            dc.drawLine(mx - 3, y, mx + 4, y);
        }
    }

    // Lille trekant: op når trykket stiger, ned når det falder. Lyn ved storm (-2).
    private function tegnPil(dc as Dc, x as Number, y as Number, retning as Number, farve as Number) as Void {
        if (retning == 0) {
            return;
        }
        if (retning == -2) {
            dc.setColor(0xFFFF00, Graphics.COLOR_TRANSPARENT);
            dc.fillPolygon([[x + 1, y - 7], [x - 4, y + 1], [x, y + 1], [x - 2, y + 7], [x + 4, y - 1], [x, y - 1]]);
            return;
        }
        dc.setColor(farve, Graphics.COLOR_TRANSPARENT);
        var d = retning > 0 ? -4 : 4;
        dc.fillPolygon([[x - 4, y - d], [x + 4, y - d], [x, y + d]]);
    }

    // Lille kurve over højden de sidste 4 timer (50 x 16 pixels).
    private function tegnHoejdekurve(dc as Dc, x as Number, y as Number, farve as Number) as Void {
        var k = Data.hoejdekurve();
        if (k == null) {
            tekstMedKant(dc, x, y, Graphics.FONT_TINY, "--", farve);
            return;
        }
        var pkt = k as Array<Float>;
        var lav = pkt[0];
        var hoej = pkt[0];
        for (var i = 1; i < pkt.size(); i++) {
            if (pkt[i] < lav) { lav = pkt[i]; }
            if (pkt[i] > hoej) { hoej = pkt[i]; }
        }
        var spaend = hoej - lav < 5.0 ? 5.0 : hoej - lav;
        var bredde = 50;
        var x0 = x - bredde / 2;
        var forX = 0;
        var forY = 0;
        for (var j = 0; j < pkt.size(); j++) {
            var px = x0 + j * bredde / (pkt.size() - 1);
            var py = y + 8 - ((pkt[j] - lav) / spaend * 16).toNumber();
            if (j > 0) {
                dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
                dc.fillRectangle(forX - 1, (forY < py ? forY : py) - 2, px - forX + 3, (forY - py).abs() + 5);
            }
            forX = px;
            forY = py;
        }
        // Selve kurven i 2 pixels bredde oven på den sorte kant.
        dc.setColor(farve, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(2);
        for (var m = 1; m < pkt.size(); m++) {
            var ax = x0 + (m - 1) * bredde / (pkt.size() - 1);
            var bx = x0 + m * bredde / (pkt.size() - 1);
            var ay = y + 8 - ((pkt[m - 1] - lav) / spaend * 16).toNumber();
            var by = y + 8 - ((pkt[m] - lav) / spaend * 16).toNumber();
            dc.drawLine(ax, ay, bx, by);
        }
        dc.setPenWidth(1);
    }

    // ---------- Tegning ----------

    private function tekstMedKant(dc as Dc, x as Number, y as Number, font as Graphics.FontType, tekst as String, farve as Number) as Void {
        var just = Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER;
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x - 1, y, font, tekst, just);
        dc.drawText(x + 1, y, font, tekst, just);
        dc.drawText(x, y - 1, font, tekst, just);
        dc.drawText(x, y + 1, font, tekst, just);
        dc.drawText(x - 1, y - 1, font, tekst, just);
        dc.drawText(x + 1, y - 1, font, tekst, just);
        dc.drawText(x - 1, y + 1, font, tekst, just);
        dc.drawText(x + 1, y + 1, font, tekst, just);
        dc.setColor(farve, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x, y, font, tekst, just);
    }

    private function tegnFelt(dc as Dc, type as Number, farve as Number, x as Number, y as Number) as Void {
        if (type == 0) {
            return;
        }
        farve = Data.signalFarve(type, farve);
        if (type == 18 && _pulsZoner) {
            farve = Data.pulsFarve(farve);
        }
        var pil = type == 16 ? Data.trykPil() : 0;
        if (pil == -2) {
            farve = 0xFF0000; // storm på vej
        }
        var et = Data.etiket(type);
        var vaerdi = Data.tekst(type);
        if (type == 100) {
            tekstMedKant(dc, x, y - 11, Graphics.FONT_XTINY, et, farve);
            tegnHoejdekurve(dc, x, y + 7, farve);
            return;
        }
        if (type == 8) {
            tegnVejrikon(dc, x - 26, y + 6, farve);
        }
        if (type == 107) {
            var fc = Data.imorgen();
            if (fc != null) {
                tegnVejrikonType(dc, Data.ikonFraKode(fc.condition as Number?), x - 30, y + 6, farve);
            }
        }
        if (_ikoner && type != 8 && tegnIkon(dc, type, x, y - 11, farve)) {
            tekstMedKant(dc, x, y + 7, Graphics.FONT_TINY, vaerdi, farve);
            if (type == 16) {
                tegnPil(dc, x + dc.getTextWidthInPixels(vaerdi, Graphics.FONT_TINY) / 2 + 7, y + 7, pil, farve);
            }
        } else if (et.length() > 0) {
            tekstMedKant(dc, x, y - 11, Graphics.FONT_XTINY, et, farve);
            tekstMedKant(dc, x, y + 7, Graphics.FONT_TINY, vaerdi, farve);
            if (type == 16) {
                tegnPil(dc, x + dc.getTextWidthInPixels(vaerdi, Graphics.FONT_TINY) / 2 + 7, y + 7, pil, farve);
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
        dc.setColor(0x555555, Graphics.COLOR_TRANSPARENT);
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
        // Skridt: små streger for hver 25 % af dagens mål.
        if (type == 2) {
            dc.setPenWidth(2);
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
            for (var q = 1; q < 4; q++) {
                var g = venstre ? start - 15 * q : start + 15 * q;
                var v = Math.toRadians(g);
                dc.drawLine(cx + ((r - 5) * Math.cos(v)).toNumber(), cy - ((r - 5) * Math.sin(v)).toNumber(),
                            cx + ((r + 4) * Math.cos(v)).toNumber(), cy - ((r + 4) * Math.sin(v)).toNumber());
            }
        }
        dc.setPenWidth(1);
        // Værdi og etiket inden for buen
        var x = venstre ? 30 : dc.getWidth() - 30;
        if (!(_ikoner && tegnIkon(dc, type, x, cy - 9, farve))) {
            tekstMedKant(dc, x, cy - 8, Graphics.FONT_XTINY, Data.etiket(type), farve);
        }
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
        tegnSky(dc, sk(((40 + f) % 320) - 40), sk(76));
        tegnSky(dc, sk(((210 + f / 2) % 320) - 40), sk(92));

        if (!(_vaagen && _bevaegelse)) {
            return;
        }

        // Stjerner blinker svagt (kun om natten): nogle dæmpes skiftevis.
        if (!_dag) {
            dc.setColor(0x000055, Graphics.COLOR_TRANSPARENT);
            var n = STJERNER.size() / 2;
            for (var i = 0; i < n; i++) {
                if ((f + i * 3) % 8 < 2) {
                    dc.fillRectangle(sk(STJERNER[i * 2]) - 1, sk(STJERNER[i * 2 + 1]) - 1, 3, 3);
                }
            }
        }

        // Søen glitrer: korte lysstriber, der flytter sig.
        for (var j = 0; j < 7; j++) {
            var x = sk(100 + ((j * 37 + f * 5) % 125));
            var y = sk(216 + ((j * 11 + f) % 24));
            if (_dag) {
                dc.setColor(j % 2 == 0 ? 0xFFFFAA : 0xFFFFFF, Graphics.COLOR_TRANSPARENT);
            } else {
                dc.setColor(j % 2 == 0 ? 0xAAFFFF : 0x55AAFF, Graphics.COLOR_TRANSPARENT);
            }
            dc.drawLine(x, y, x + 4 + (j % 3) * 3, y);
        }

        // Dag: solstråler pulserer, fugle flyver, bækken glitrer.
        if (_dag) {
            tegnDagsliv(dc, f);
        }

        // Fuldmåne (±1 døgn): en ekstra lysstribe på søen under månen.
        var fase = Data.maanefase();
        if (!_dag && fase > 0.466 && fase < 0.534) {
            for (var m = 0; m < 10; m++) {
                var my = sk(206 + m * 3);
                var bredde = 2 + ((f + m) % 4);
                dc.setColor(m % 2 == 0 ? 0xFFFFAA : 0xFFFFFF, Graphics.COLOR_TRANSPARENT);
                dc.drawLine(sk(192) - bredde, my, sk(192) + bredde, my);
            }
        }

        // Vejret styrer billedet: regn i søen, sne, tåge, og flere stjerner når det er klart.
        if (_vejrBillede) {
            tegnVejrEffekt(dc, f);
        }

        // Vinter (dec-feb): let snefald, mens uret er vågent.
        if (_vinter) {
            var md = Gregorian.info(Time.now(), Time.FORMAT_SHORT).month as Number;
            if (md == 12 || md <= 2) {
                dc.setColor(0xFFFFFF, Graphics.COLOR_TRANSPARENT);
                for (var k = 0; k < 18; k++) {
                    var sx = (k * 53 + (f % 9) * (k % 3 - 1)) % 280;
                    var sy = (k * 37 + f * (2 + k % 3)) % 280;
                    dc.fillRectangle(sx, sy, 2, 2);
                }
            }
        }

        // Stjerneskud de første ~1,5 sekunder (kun om natten).
        if (!_dag && f >= 2 && f <= 12) {
            var t = f - 2;
            var hx = sk(150 - t * 7);
            var hy = sk(20 + t * 3);
            dc.setColor(0x55AAFF, Graphics.COLOR_TRANSPARENT);
            dc.setPenWidth(2);
            dc.drawLine(hx, hy, hx + 21, hy - 9);
            dc.setPenWidth(1);
            dc.setColor(0xFFFFFF, Graphics.COLOR_TRANSPARENT);
            dc.fillRectangle(hx - 1, hy - 1, 3, 3);
        }
    }

    // Julebilledet: julemandens kane flyver, nordlyset bølger, vandet glitrer,
    // lygten og hyttens vinduer blafrer, og sneen falder.
    private var _slaede as BitmapResource? = null;

    private function tegnJul(dc as Dc) as Void {
        var f = _vaagen && _bevaegelse ? _frame : 0;
        var levende = _vaagen && _bevaegelse;

        if (levende) {
            tegnNordlys(dc, f);
            tegnJuleVand(dc, f);
        }

        // Kanen: står stille på sin plads, når uret sover. Når det er vågent,
        // flyver den ud til højre og kommer ind fra venstre (90 billeder = én runde).
        if (_slaede == null) {
            _slaede = WatchUi.loadResource(Rez.Drawables.JulSlaede) as BitmapResource;
        }
        var kx = -112 + ((f * 4 + 208) % 360);
        var ky = 14 + ((96 - kx) * 35) / 100;
        dc.drawBitmap(sk(kx), sk(ky), _slaede as BitmapResource);

        if (!levende) {
            return;
        }
        // Lygten (ca. 48, 199) og hyttens vinduer blafrer.
        dc.setColor(f % 4 < 2 ? 0xFFFF55 : 0xFFAA00, Graphics.COLOR_TRANSPARENT);
        dc.fillRectangle(sk(46), sk(196), 4, 6);
        dc.setColor((f + 1) % 6 < 3 ? 0xFFFF55 : 0xFFAA00, Graphics.COLOR_TRANSPARENT);
        dc.fillRectangle(sk(214), sk(196), 3, 3);
        dc.setColor((f + 2) % 6 < 3 ? 0xFFAA00 : 0xFFFF55, Graphics.COLOR_TRANSPARENT);
        dc.fillRectangle(sk(236), sk(196), 3, 3);

        // Sne: mange fnug i forskellige størrelser, der daler med lidt vind.
        dc.setColor(0xFFFFFF, Graphics.COLOR_TRANSPARENT);
        for (var k = 0; k < 40; k++) {
            var fart = 2 + k % 3;
            var sx = (k * 47 + (f / 2) * (k % 2 == 0 ? 1 : -1) + 280) % 280;
            var sy = (k * 31 + f * fart) % 280;
            var st = k % 4 == 0 ? 3 : 2;
            dc.fillRectangle(sx, sy, st, st);
        }
    }

    // Nordlysets nederste kant i billedet (ca.): venstre bue op mod (60,30), bred bånd ved y 58, højre top ved (220,40).
    private function nordlysTop(x as Number) as Number {
        if (x < 100) {
            return 30 + (x < 60 ? 0 : (x - 60) / 4);
        }
        if (x < 215) {
            return 56;
        }
        return 40;
    }

    // Nordlyset bølger: lodrette lysstriber, der glider sidelæns og skifter længde.
    private function tegnNordlys(dc as Dc, f as Number) as Void {
        for (var i = 0; i < 14; i++) {
            var x0 = 50 + ((i * 23 + f * 2) % 190);
            var top = sk(nordlysTop(x0));
            var x = sk(x0);
            var laengde = 6 + ((f + i * 5) % 12);
            dc.setColor(i % 3 == 0 ? 0xAAFFAA : (i % 3 == 1 ? 0x55FFAA : 0x00FF55), Graphics.COLOR_TRANSPARENT);
            // Prikket stribe (hver anden pixel), så den glimter i stedet for at stå skarpt.
            for (var py = top + (f + i) % 2; py < top + laengde; py += 2) {
                dc.drawPoint(x, py);
            }
            if (i % 4 == 0) {
                dc.setColor(0xAA55FF, Graphics.COLOR_TRANSPARENT);
                dc.drawLine(x + 1, top - 4, x + 1, top);
            }
        }
    }

    // Søen og bækken: lysstriber på søen (varme ved hytten) og prikker, der løber ned ad bækken.
    private function tegnJuleVand(dc as Dc, f as Number) as Void {
        for (var j = 0; j < 9; j++) {
            var x = sk(70 + ((j * 29 + f * 3) % 130));
            var y = sk(168 + ((j * 7 + f / 2) % 20));
            dc.setColor(x > sk(160) ? 0xFFAA55 : (j % 2 == 0 ? 0xAAFFFF : 0x55AAFF), Graphics.COLOR_TRANSPARENT);
            dc.drawLine(x, y, x + 5 + (j % 3) * 3, y);
        }
        dc.setColor(0xFFFFFF, Graphics.COLOR_TRANSPARENT);
        for (var k = 0; k < 7; k++) {
            var t = ((f * 3 + k * 15) % 100) / 100.0;
            var px = sk(160 - (40 * t).toNumber() + (k % 3) * 4);
            var py = sk(238 + (26 * t).toNumber());
            dc.fillRectangle(px, py, 2, 2);
        }
    }

    private function tegnVejrEffekt(dc as Dc, f as Number) as Void {
        var ikon = Data.vejrikon();
        if (ikon == 2) {
            // Regn: skrå streger og små ringe i søen.
            dc.setColor(0x55AAFF, Graphics.COLOR_TRANSPARENT);
            for (var i = 0; i < 22; i++) {
                var x = (i * 41 + f * 2) % 280;
                var y = (i * 29 + f * 9) % 280;
                dc.drawLine(x, y, x - 2, y + 6);
            }
            dc.setColor(0xAAFFFF, Graphics.COLOR_TRANSPARENT);
            for (var j = 0; j < 4; j++) {
                var rx = sk(110 + ((j * 37 + f * 7) % 100));
                var ry = sk(218 + (j * 5) % 18);
                dc.drawEllipse(rx, ry, 2 + (f + j) % 4, 1);
            }
        } else if (ikon == 3 && !_vinter) {
            // Sne (vintersneen tegner allerede, hvis den er slået til).
            dc.setColor(0xFFFFFF, Graphics.COLOR_TRANSPARENT);
            for (var k = 0; k < 24; k++) {
                dc.fillRectangle((k * 53 + f) % 280, (k * 37 + f * 3) % 280, 2, 2);
            }
        } else if (Data.erTaage()) {
            // Tåge: grå prikkede bånd, der glider hen over søen.
            dc.setColor(0xAAAAAA, Graphics.COLOR_TRANSPARENT);
            for (var b = 0; b < 3; b++) {
                var by = sk(200 + b * 12);
                for (var x = (f * 2 + b * 7) % 6; x < 280; x += 6) {
                    dc.drawPoint(x, by);
                    dc.drawPoint(x + 3, by + 2);
                }
            }
        } else if (ikon == 0 && !_dag) {
            // Klar nat: ekstra stjerner blinker.
            dc.setColor(0xFFFFFF, Graphics.COLOR_TRANSPARENT);
            for (var st = 0; st < 8; st++) {
                if ((f + st * 2) % 6 < 3) {
                    dc.drawPoint(sk(30 + (st * 31) % 220), sk(14 + (st * 17) % 50));
                }
            }
        }
    }

    // Solen i dagbilledet har centrum (191, 57).
    private function tegnDagsliv(dc as Dc, f as Number) as Void {
        var lang = f % 6 < 3;
        dc.setColor(0xFFFF55, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(2);
        for (var i = 0; i < 8; i++) {
            var v = Math.toRadians(i * 45 + (lang ? 0 : 22));
            var r1 = 24;
            var r2 = lang ? 31 : 28;
            dc.drawLine(191 + (r1 * Math.cos(v)).toNumber(), 57 - (r1 * Math.sin(v)).toNumber(),
                        191 + (r2 * Math.cos(v)).toNumber(), 57 - (r2 * Math.sin(v)).toNumber());
        }
        dc.setPenWidth(1);

        // To små fugle (V-form), der flyver fra venstre mod højre.
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        for (var b = 0; b < 2; b++) {
            var bx = ((f * 3 + b * 150) % 320) - 20;
            var by = sk(44 + b * 14) + ((f + b * 4) % 8 < 4 ? 0 : 1);
            var vinge = (f + b) % 4 < 2 ? 3 : 1;
            dc.drawLine(bx - 4, by - vinge, bx, by);
            dc.drawLine(bx, by, bx + 4, by - vinge);
        }

        // Bækken: hvide prikker, der løber ned ad strømmen.
        dc.setColor(0xFFFFFF, Graphics.COLOR_TRANSPARENT);
        for (var k = 0; k < 6; k++) {
            var t = ((f * 2 + k * 17) % 100) / 100.0;
            var px = sk(150 - (25 * t).toNumber() + (k % 2) * 3);
            var py = sk(246 + (26 * t).toNumber());
            dc.fillRectangle(px, py, 2, 2);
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
