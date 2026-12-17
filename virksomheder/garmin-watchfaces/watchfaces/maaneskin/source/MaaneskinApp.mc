import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

class MaaneskinApp extends Application.AppBase {

    private var _view as MaaneskinView?;

    function initialize() {
        AppBase.initialize();
    }

    function onStart(state as Dictionary?) as Void {
    }

    function onStop(state as Dictionary?) as Void {
    }

    function getInitialView() as [Views] or [Views, InputDelegates] {
        _view = new MaaneskinView();
        return [_view as MaaneskinView, new MaaneskinDelegate(_view as MaaneskinView)];
    }

    // Kaldes når brugeren ændrer indstillinger i Garmin Connect.
    function onSettingsChanged() as Void {
        if (_view != null) {
            (_view as MaaneskinView).laesIndstillinger();
        }
        WatchUi.requestUpdate();
    }
}
