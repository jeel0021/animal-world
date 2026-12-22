package org.monsoon.host;

import android.app.Activity;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.view.Surface;
import android.view.SurfaceView;
import android.widget.FrameLayout;
import androidx.core.graphics.Insets;
import androidx.core.view.*;
import com.facebook.react.ReactActivity;
import com.facebook.react.ReactActivityDelegate;
import com.facebook.react.bridge.ReactContext;
import com.facebook.react.defaults.DefaultReactActivityDelegate;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentLinkedQueue;
import org.godotengine.godot.Godot;
import org.godotengine.godot.GodotFragment;
import org.godotengine.godot.GodotHost;
import org.godotengine.godot.plugin.GodotPlugin;
import org.godotengine.godot.utils.ProcessPhoenix;

public final class MainActivity extends ReactActivity implements GodotHost {
    static volatile MainActivity active;
    private static boolean restarting;
    private boolean replacement;
    private GodotFragment fragment;
    private JungleCityPlugin plugin;
    final ControlSlot slot = new ControlSlot();
    final ConcurrentLinkedQueue<String> commands = new ConcurrentLinkedQueue<>();
    private String snapshot;
    private String safeArea;
    private int rate = 30;
    private boolean diagnostics;

    @Override protected String getMainComponentName() { return "JungleCity"; }

    @Override protected ReactActivityDelegate createReactActivityDelegate() {
        return new DefaultReactActivityDelegate(this, getMainComponentName()) {
            @Override public String getMainComponentName() {
                return replacement ? null : super.getMainComponentName();
            }
        };
    }

    @Override protected void onCreate(Bundle saved) {
        Godot engine = Godot.getInstance(getApplicationContext());
        boolean closing = engine.getRunStatus() == Godot.RunStatus.TERMINATING;
        replacement = restarting || closing || active != null || engine.getActivity() != null;
        diagnostics = getIntent().getBooleanExtra("jc_probe", false);
        if (!replacement) active = this;
        super.onCreate(null);
        if (replacement) {
            if (!restarting) {
                restarting = true;
                Intent launch = new Intent(getIntent()).setComponent(getComponentName());
                Runnable restart = () -> ProcessPhoenix.triggerRebirth(this, launch);
                if (closing) restart.run();
                else engine.destroyAndKillProcess(restart);
            }
            return;
        }
        FrameLayout root = findViewById(android.R.id.content);
        ViewCompat.setOnApplyWindowInsetsListener(root, (view, insets) -> {
            Insets safe = insets.getInsets(WindowInsetsCompat.Type.displayCutout()
                    | WindowInsetsCompat.Type.mandatorySystemGestures());
            float dp = getResources().getDisplayMetrics().density;
            safeArea = "[" + safe.left/dp + "," + safe.top/dp + "," + safe.right/dp + "," + safe.bottom/dp + "]";
            publish("insets", safeArea);
            return ViewCompat.onApplyWindowInsets(view, insets);
        });
        FrameLayout layer = new FrameLayout(this);
        layer.setId(R.id.game_surface);
        root.addView(layer, 0, new FrameLayout.LayoutParams(-1, -1));
        fragment = new GodotFragment();
        getSupportFragmentManager().beginTransaction().add(layer.getId(), fragment).commitNow();
        immersive();
    }

    private void immersive() {
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        WindowInsetsControllerCompat bars = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        bars.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        bars.hide(WindowInsetsCompat.Type.systemBars());
    }

    @Override public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if (focus) immersive();
        else slot.clear();
    }

    @Override public Activity getActivity() { return this; }
    @Override public Godot getGodot() { return fragment == null ? null : fragment.getGodot(); }
    @Override public List<String> getCommandLine() {
        return Arrays.asList("--xr-mode", "off", "--fullscreen", "--main-pack", "res://jungle.pck");
    }

    @Override public synchronized Set<GodotPlugin> getHostPlugins(Godot engine) {
        if (plugin == null) plugin = new JungleCityPlugin(engine, this);
        return Collections.singleton(plugin);
    }

    @Override public void onGodotForceQuit(Godot godot) { runOnUiThread(this::finish); }
    @Override public void onGodotMainLoopStarted() { runOnUiThread(() -> requestRate(rate)); }

    void requestRate(int fps) {
        rate = fps;
        Godot engine = getGodot();
        if (Build.VERSION.SDK_INT < 30 || engine == null || engine.getRenderView() == null) return;
        SurfaceView view = engine.getRenderView().getView();
        Surface surface = view.getHolder().getSurface();
        if (surface.isValid()) surface.setFrameRate(fps, Surface.FRAME_RATE_COMPATIBILITY_DEFAULT);
    }

    void publish(String event, String payload) {
        if (active != this) return;
        if (diagnostics && !event.equals("insets")) android.util.Log.i("JungleCity", event + " " + payload);
        if ("state".equals(event)) snapshot = payload;
        ReactContext context = getReactHost().getCurrentReactContext();
        if (context != null && context.hasActiveReactInstance()) context.emitDeviceEvent("JC_" + event, payload);
    }

    void replay() {
        if (snapshot != null) publish("state", snapshot);
        if (safeArea != null) publish("insets", safeArea);
    }

    @Override protected void onResume() {
        super.onResume();
        slot.resume();
        requestRate(rate);
    }

    @Override protected void onPause() {
        slot.pause();
        super.onPause();
    }

    @Override protected void onDestroy() {
        slot.pause();
        commands.clear();
        if (active == this) active = null;
        super.onDestroy();
    }
}
