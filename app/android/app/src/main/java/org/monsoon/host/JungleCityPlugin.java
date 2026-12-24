package org.monsoon.host;

import org.godotengine.godot.Godot;
import org.godotengine.godot.plugin.GodotPlugin;
import org.godotengine.godot.plugin.UsedByGodot;

public final class JungleCityPlugin extends GodotPlugin {
    private final MainActivity activity;
    private final boolean probe;

    JungleCityPlugin(Godot engine, MainActivity activity) {
        super(engine);
        this.activity = activity;
        probe = activity.getIntent().getBooleanExtra("jc_probe", false);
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
    @UsedByGodot public void doing(String state) { CloseReport.doing(state); }
    @UsedByGodot public boolean probeEnabled() { return probe; }
    /** Test only: "x y z tx ty tz" places the camera, to compare the island with its picture. */
    @UsedByGodot public String view() { String at = activity.getIntent().getStringExtra("jc_view"); return at == null ? "" : at; }
    @UsedByGodot public int highestRate() { return activity.highestRate(); }
    /** Memory of the phone in MB. */
    @UsedByGodot public int memory() { return CloseReport.phoneMemory(); }
    @UsedByGodot public void graphics(String name) { CloseReport.graphics(name); }
    @UsedByGodot public void renderPixels(int pixels) { activity.runOnUiThread(() -> activity.renderPixels(pixels)); }
    @UsedByGodot public void setTargetFrameRate(int fps) {
        activity.runOnUiThread(() -> activity.requestRate(fps));
    }
}
