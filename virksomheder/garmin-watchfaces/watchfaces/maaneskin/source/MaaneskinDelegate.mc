import Toybox.Complications;
import Toybox.Lang;
import Toybox.WatchUi;

// Tryk på et felt åbner Garmins egen side for de data (fx puls eller vejr).
class MaaneskinDelegate extends WatchUi.WatchFaceDelegate {

    private var _view as MaaneskinView;

    function initialize(view as MaaneskinView) {
        WatchFaceDelegate.initialize();
        _view = view;
    }

    function onPress(evt as WatchUi.ClickEvent) as Boolean {
        if (!(Toybox has :Complications) || !(Complications has :exitTo)) {
            return false;
        }
        var xy = evt.getCoordinates();
        var typer = _view.feltTyper();
        var bedst = -1;
        var bedstAfstand = 35 * 35;
        for (var i = 0; i < _view.antalFelter(); i++) {
            var dx = xy[0] - _view.feltX[i];
            var dy = xy[1] - _view.feltY[i];
            var a = dx * dx + dy * dy;
            if (a < bedstAfstand) {
                bedstAfstand = a;
                bedst = i;
            }
        }
        if (bedst < 0) {
            return false;
        }
        var type = typer[bedst];
        // Kun Garmins egne datatyper (under 100) har en side at åbne.
        if (type <= 0 || type >= 100) {
            return false;
        }
        try {
            Complications.exitTo(new Complications.Id(type as Complications.Type));
            return true;
        } catch (e) {
            return false;
        }
    }
}
