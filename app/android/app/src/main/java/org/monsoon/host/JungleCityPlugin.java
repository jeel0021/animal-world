package org.monsoon.host;

import org.godotengine.godot.Godot;
import org.godotengine.godot.plugin.GodotPlugin;
import org.godotengine.godot.plugin.UsedByGodot;

public final class JungleCityPlugin extends GodotPlugin {
    private final MainActivity activity;

    JungleCityPlugin(Godot engine, MainActivity activity) {
        super(engine);
        this.activity = activity;
    }

    @Override public String getPluginName() { return "JungleCityHost"; }

    @UsedByGodot public long readControls() { return activity.slot.read(); }
    @UsedByGodot public long takeLook() { return activity.slot.takeLook(); }
    @UsedByGodot public void clearControls() { activity.slot.clear(); }
    @UsedByGodot public String pollCommand() {
        String value = activity.commands.poll();
        return value == null ? "" : value;
    }
    @UsedByGodot public void publish(String event, String payload) {
        activity.runOnUiThread(() -> activity.publish(event, payload));
    }
    @UsedByGodot public void setTargetFrameRate(int fps) {
        activity.runOnUiThread(() -> activity.requestRate(fps));
    }
}
