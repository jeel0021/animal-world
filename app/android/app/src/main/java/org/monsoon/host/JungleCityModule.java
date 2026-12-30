package org.monsoon.host;

import android.content.Intent;
import com.facebook.react.bridge.ReactApplicationContext;
import com.facebook.react.bridge.ReactContextBaseJavaModule;
import com.facebook.react.bridge.ReactMethod;

public final class JungleCityModule extends ReactContextBaseJavaModule {
    JungleCityModule(ReactApplicationContext context) { super(context); }
    @Override public String getName() { return "JungleCityBridge"; }

    @ReactMethod(isBlockingSynchronousMethod = true)
    public boolean command(String json) {
        MainActivity game = MainActivity.active;
        if (game == null) return false;
        game.commands.add(json);
        return true;
    }

    @ReactMethod(isBlockingSynchronousMethod = true)
    public boolean controls(double steer, double throttle, double x, double y, boolean brake, boolean boost, boolean jump) {
        MainActivity game = MainActivity.active;
        if (game == null) return false;
        game.slot.write(steer, throttle, x, y, brake, boost, jump);
        return true;
    }

    @ReactMethod public void look(double x, double y) {
        MainActivity game = MainActivity.active;
        if (game != null) game.slot.look(x, y);
    }

    /** Lets the player send the close report with any app on the phone. */
    @ReactMethod public void shareReport() {
        MainActivity game = MainActivity.active;
        if (game == null) return;
        Intent send = new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, CloseReport.text());
        game.runOnUiThread(() -> game.startActivity(Intent.createChooser(send, "Report")));
    }

    @ReactMethod public void subscribe() {
        MainActivity game = MainActivity.active;
        if (game != null) game.runOnUiThread(game::replay);
    }
}
