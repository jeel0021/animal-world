package org.monsoon.host;

import com.facebook.react.bridge.ReactApplicationContext;
import com.facebook.react.bridge.ReactContextBaseJavaModule;
import com.facebook.react.bridge.ReactMethod;

public final class JungleCityModule extends ReactContextBaseJavaModule {
    JungleCityModule(ReactApplicationContext context) { super(context); }
    @Override public String getName() { return "JungleCityBridge"; }

    @ReactMethod public void command(String json) {
        MainActivity game = MainActivity.active;
        if (game != null) game.commands.add(json);
    }

    @ReactMethod(isBlockingSynchronousMethod = true)
    public boolean controls(double steer, double throttle, double x, double y, boolean brake, boolean boost) {
        MainActivity game = MainActivity.active;
        if (game == null) return false;
        game.slot.write(steer, throttle, x, y, brake, boost);
        return true;
    }

    @ReactMethod public void look(double x, double y) {
        MainActivity game = MainActivity.active;
        if (game != null) game.slot.look(x, y);
    }

    @ReactMethod public void subscribe() {
        MainActivity game = MainActivity.active;
        if (game != null) game.runOnUiThread(game::replay);
    }
}
