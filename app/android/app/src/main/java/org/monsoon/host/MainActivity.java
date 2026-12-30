package org.monsoon.host;

import android.app.Activity;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.view.Display;
import android.view.KeyEvent;
import android.view.Surface;
import android.view.SurfaceView;
import android.view.View;
import android.view.WindowManager;
import android.widget.FrameLayout;
import android.widget.ImageView;
import androidx.core.graphics.Insets;
import androidx.core.view.*;
import com.facebook.react.ReactActivity;
import com.facebook.react.ReactActivityDelegate;
import com.facebook.react.bridge.ReactContext;
import com.facebook.react.defaults.DefaultReactActivityDelegate;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Iterator;
import java.util.List;
import org.json.JSONException;
import org.json.JSONObject;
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
    private AppUpdate update;
    final ControlSlot slot = new ControlSlot();
    final ConcurrentLinkedQueue<String> commands = new ConcurrentLinkedQueue<>();
    private final JSONObject snapshot = new JSONObject();
    private String safeArea;
    private int rate = 30;
    private boolean diagnostics;
    private boolean playing;
    private ImageView splash;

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
                CloseReport.add("RESTARTED: Android built the screen again, change " + Integer.toHexString(getChangingConfigurations()));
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
        splash = new ImageView(this);   // under the app's title, over the game that is still loading
        splash.setScaleType(ImageView.ScaleType.CENTER_CROP);
        splash.setImageResource(R.drawable.splash);
        root.addView(splash, 1, new FrameLayout.LayoutParams(-1, -1));
        // Over a 3D surface Android skips every part of the window that had nothing on it at the last layout. React adds
        // buttons without a new layout, so they were cut off after a quality change. An empty view keeps the whole window drawn.
        root.addView(new View(this), 2, new FrameLayout.LayoutParams(-1, -1));
        // The menu is up before the engine, so it has to know already whether there is a game to load.
        try { snapshot.put("saved", getPreferences(MODE_PRIVATE).getBoolean("saved", false)); }
        catch (JSONException impossible) { throw new AssertionError(impossible); }
        // Starting the engine holds this thread for a second or two. Two frames later the picture is on the screen.
        root.postOnAnimation(() -> root.postOnAnimation(() -> root.post(() -> {
            if (isFinishing() || isDestroyed()) return;
            fragment = new GodotFragment();
            getSupportFragmentManager().beginTransaction().add(layer.getId(), fragment).commitNowAllowingStateLoss();
        })));
        immersive();
        update = new AppUpdate(this);
        update.offer(() -> playing);
    }

    /** The engine's view holds the keyboard focus and would close the game on Back. The app answers it instead. */
    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        if (event.getKeyCode() != KeyEvent.KEYCODE_BACK) return super.dispatchKeyEvent(event);
        if (event.getAction() == KeyEvent.ACTION_UP && !event.isCanceled()) onBackPressed();
        return true;
    }

    private void immersive() {
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        WindowInsetsControllerCompat bars = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        bars.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        bars.hide(WindowInsetsCompat.Type.systemBars());
        // The line above does not yet hold while the engine starts: the first touch then only brought the bars back, and was lost.
        View window = getWindow().getDecorView();
        window.setSystemUiVisibility(window.getSystemUiVisibility() | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN);
    }

    @Override public void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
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
    /** The phone took the graphics memory away. The engine cannot draw any more, so begin again instead of showing a frozen picture. */
    @Override public void onGodotRestartRequested(Godot godot) {
        CloseReport.add("RESTARTED: graphics were lost");
        runOnUiThread(() -> ProcessPhoenix.triggerRebirth(this, new Intent(getIntent()).setComponent(getComponentName())));
    }
    @Override public void onGodotMainLoopStarted() { runOnUiThread(() -> requestRate(rate)); }

    void requestRate(int fps) {
        rate = fps;
        Godot engine = getGodot();
        if (Build.VERSION.SDK_INT < 30 || engine == null || engine.getRenderView() == null) return;
        SurfaceView view = engine.getRenderView().getView();
        Surface surface = view.getHolder().getSurface();
        if (surface.isValid()) surface.setFrameRate(fps, Surface.FRAME_RATE_COMPATIBILITY_DEFAULT);
        Display.Mode best = null;
        for (Display.Mode mode : modes())
            if (mode.getRefreshRate() < fps + 1 && (best == null || mode.getRefreshRate() > best.getRefreshRate())) best = mode;
        WindowManager.LayoutParams window = getWindow().getAttributes();
        int id = best == null || fps <= 60 ? 0 : best.getModeId();   // 0 leaves the choice to the phone
        if (window.preferredDisplayModeId == id) return;
        window.preferredDisplayModeId = id;
        getWindow().setAttributes(window);
    }

    /** The phone runs out of memory: ask the game to keep less around the player. */
    @Override public void onTrimMemory(int level) {
        super.onTrimMemory(level);
        if (active == this && level >= TRIM_MEMORY_RUNNING_LOW && level < TRIM_MEMORY_UI_HIDDEN) commands.add("{\"action\":\"less\"}");
    }

    /** Screen modes with the present size. */
    private List<Display.Mode> modes() {
        Display display = getWindowManager().getDefaultDisplay();
        Display.Mode now = display.getMode();
        List<Display.Mode> same = new ArrayList<>();
        for (Display.Mode mode : display.getSupportedModes())
            if (mode.getPhysicalWidth() == now.getPhysicalWidth() && mode.getPhysicalHeight() == now.getPhysicalHeight()) same.add(mode);
        return same;
    }

    /** Pictures a second the screen can show. */
    int highestRate() {
        float best = 60;
        for (Display.Mode mode : modes()) best = Math.max(best, mode.getRefreshRate());
        return Math.round(best);
    }

    synchronized void publish(String event, String payload) {
        if (active != this) return;
        boolean state = "state".equals(event);
        if (state) {
            // JS may subscribe after play has started. Preserve JSON null as a field reset.
            try {
                JSONObject patch = new JSONObject(payload);
                for (Iterator<String> keys = patch.keys(); keys.hasNext();) {
                    String key = keys.next();
                    snapshot.put(key, patch.get(key));
                }
                if (patch.has("saved")) getPreferences(MODE_PRIVATE).edit().putBoolean("saved", patch.getBoolean("saved")).apply();
            } catch (JSONException error) {
                android.util.Log.e("JungleCity", "Invalid state update", error);
                return;
            }
        }
        if (diagnostics && !event.equals("insets"))
            android.util.Log.i("JungleCity", event + " " + (state ? snapshot.toString() : payload));
        ReactContext context = getReactHost().getCurrentReactContext();
        if (context == null || !context.hasActiveReactInstance()) return;
        context.emitDeviceEvent("JC_" + event, payload);
        String screen = snapshot.optString("screen");
        if (!playing && state && ("menu".equals(screen) || "play".equals(screen))) {
            playing = true;
            runOnUiThread(this::endSplash);
            if (CloseReport.takeUnexpected()) publish("notice", "{\"message\":\"The game closed last time. Phone, then Report\",\"duration\":8}");
        }
    }

    private void endSplash() {
        if (splash == null) return;
        ImageView picture = splash;
        splash = null;
        picture.animate().alpha(0).setDuration(250).withEndAction(() -> {
            ((FrameLayout) picture.getParent()).removeView(picture);
            picture.setImageDrawable(null);
        });
    }

    synchronized void replay() {
        if (snapshot.length() > 0) publish("state", snapshot.toString());
        if (safeArea != null) publish("insets", safeArea);
    }

    @Override protected void onResume() {
        super.onResume();
        slot.resume();
        requestRate(rate);
        if (update != null) update.resume();
    }

    @Override protected void onPause() {
        slot.pause();
        CloseReport.hidden();
        super.onPause();
    }

    @Override protected void onDestroy() {
        slot.pause();
        commands.clear();
        if (active == this) active = null;
        super.onDestroy();
    }
}
