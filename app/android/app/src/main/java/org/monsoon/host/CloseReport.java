package org.monsoon.host;

import android.app.ActivityManager;
import android.app.ApplicationExitInfo;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import android.os.Debug;
import android.util.Log;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.List;
import java.util.Locale;

/**
 * Remembers why the game closed, so a tester can send it. Kept only on the phone, in files/closes.txt, until the tester
 * shares it. Holds the reason Android gives, what the game was doing and its memory, no personal data.
 */
final class CloseReport {
    private static final int KEEP = 60000, TRACE = 9000;
    private static File file;
    private static Context app;
    private static long started;
    private static boolean unexpected;

    /** Call once for each process, before anything else runs. */
    static void start(Context context) {
        app = context;
        file = new File(context.getFilesDir(), "closes.txt");
        started = System.currentTimeMillis();
        Thread.UncaughtExceptionHandler system = Thread.getDefaultUncaughtExceptionHandler();
        Thread.setDefaultUncaughtExceptionHandler((thread, error) -> {
            try { add("ERROR in " + thread.getName() + "\n" + Log.getStackTraceString(error)); } catch (Throwable ignored) { }
            if (system != null) system.uncaughtException(thread, error);
        });
        try { readLast(); } catch (Throwable error) { Log.w("JungleCity", "close report", error); }
    }

    private static SharedPreferences notes() { return app.getSharedPreferences("closes", Context.MODE_PRIVATE); }

    private static void readLast() {
        SharedPreferences notes = notes();
        String doing = notes.getString("doing", null);
        if (Build.VERSION.SDK_INT < 30) {
            if (doing != null && notes.getBoolean("open", false)) {
                unexpected = true;
                add("CLOSED while playing. Android " + Build.VERSION.RELEASE + " gives no reason.\nlast: " + doing);
            }
            notes.edit().putBoolean("open", false).apply();
            return;
        }
        long seen = notes.getLong("seen", 0), newest = seen;
        List<ApplicationExitInfo> exits = app.getSystemService(ActivityManager.class).getHistoricalProcessExitReasons(null, 0, 8);
        for (int i = exits.size() - 1; i >= 0; i--) {
            ApplicationExitInfo exit = exits.get(i);
            if (exit.getTimestamp() <= seen) continue;
            newest = Math.max(newest, exit.getTimestamp());
            if (!app.getPackageName().equals(exit.getProcessName())) continue;
            boolean shown = exit.getImportance() <= ActivityManager.RunningAppProcessInfo.IMPORTANCE_VISIBLE;
            byte[] state = exit.getProcessStateSummary();
            unexpected = bad(exit.getReason(), shown);
            add("CLOSED " + time(exit.getTimestamp()) + ": " + reason(exit.getReason()) + ", status " + exit.getStatus()
                    + (shown ? ", on screen" : ", in the background") + ", memory " + exit.getPss() / 1024 + "/" + exit.getRss() / 1024 + " MB"
                    + "\nAndroid says: " + exit.getDescription()
                    + "\nlast: " + (state == null ? "nothing noted" : new String(state, StandardCharsets.UTF_8)) + trace(exit));
        }
        notes.edit().putLong("seen", newest).apply();
    }

    private static boolean bad(int reason, boolean shown) {
        return reason == ApplicationExitInfo.REASON_CRASH || reason == ApplicationExitInfo.REASON_CRASH_NATIVE
                || reason == ApplicationExitInfo.REASON_ANR || reason == ApplicationExitInfo.REASON_INITIALIZATION_FAILURE
                || shown && (reason == ApplicationExitInfo.REASON_LOW_MEMORY || reason == ApplicationExitInfo.REASON_SIGNALED
                || reason == ApplicationExitInfo.REASON_EXCESSIVE_RESOURCE_USAGE);
    }

    private static String reason(int reason) {
        String[] names = {"unknown", "closed by itself", "killed by a signal", "phone low on memory", "app error", "engine crash",
                "not answering", "could not start", "permission changed", "using too much", "closed by the user", "user stopped",
                "needed app closed", "other", "frozen", "app changed", "app updated"};
        return reason >= 0 && reason < names.length ? names[reason] : "reason " + reason;
    }

    /** Memory of the phone in MB. */
    static int phoneMemory() {
        ActivityManager.MemoryInfo memory = new ActivityManager.MemoryInfo();
        app.getSystemService(ActivityManager.class).getMemoryInfo(memory);
        return (int) (memory.totalMem / 1048576);
    }

    static void graphics(String name) { notes().edit().putString("graphics", name).apply(); }

    /** The system's crash note: for an engine crash the thread that crashed, else its first lines. */
    private static String trace(ApplicationExitInfo exit) {
        try (InputStream in = exit.getTraceInputStream()) {
            if (in == null) return "";
            java.io.ByteArrayOutputStream all = new java.io.ByteArrayOutputStream();
            byte[] part = new byte[65536];
            int n;
            while ((n = in.read(part)) > 0 && all.size() < 8 << 20) all.write(part, 0, n);
            String text = exit.getReason() == ApplicationExitInfo.REASON_CRASH_NATIVE ? CrashNote.read(all.toByteArray())
                    : new String(all.toByteArray(), StandardCharsets.UTF_8);
            return "\n" + (text.length() > TRACE ? text.substring(0, TRACE) : text);
        } catch (Exception error) { return ""; }
    }

    /** What the game is doing now. Android hands it back with the reason if the process dies. At most 128 bytes. */
    static void doing(String state) {
        String text = (System.currentTimeMillis() - started) / 60000 + "min " + Debug.getNativeHeapAllocatedSize() / 1048576 + "MB " + state;
        if (text.length() > 120) text = text.substring(0, 120);
        try {
            // A report shared while the game is running must include its current sample.
            notes().edit().putString("latest", time(System.currentTimeMillis()) + " " + text).apply();
            if (Build.VERSION.SDK_INT >= 30)
                app.getSystemService(ActivityManager.class).setProcessStateSummary(text.getBytes(StandardCharsets.US_ASCII));
            else notes().edit().putString("doing", text).putBoolean("open", true).apply();
        } catch (RuntimeException ignored) { }
    }

    /** Older phones only: a process that ends in the background was not a crash. */
    static void hidden() {
        if (Build.VERSION.SDK_INT < 30) notes().edit().putBoolean("open", false).apply();
    }

    static synchronized void add(String entry) {
        try {
            String text = "== " + time(System.currentTimeMillis()) + "\n" + entry + "\n\n" + (file.isFile() ? read() : "");
            if (text.length() > KEEP) text = text.substring(0, KEEP);
            try (FileOutputStream out = new FileOutputStream(file)) { out.write(text.getBytes(StandardCharsets.UTF_8)); }
        } catch (Exception error) { Log.w("JungleCity", "close report", error); }
    }

    private static String read() throws Exception {
        byte[] all = new byte[(int) file.length()];
        try (InputStream in = new java.io.FileInputStream(file)) {
            int at = 0, n;
            while (at < all.length && (n = in.read(all, at, all.length - at)) > 0) at += n;
        }
        return new String(all, StandardCharsets.UTF_8);
    }

    private static String time(long at) { return new SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US).format(new Date(at)); }

    /** True once, when the last run ended in a way the player did not choose. */
    static boolean takeUnexpected() {
        boolean value = unexpected;
        unexpected = false;
        return value;
    }

    static String text() {
        ActivityManager.MemoryInfo memory = new ActivityManager.MemoryInfo();
        app.getSystemService(ActivityManager.class).getMemoryInfo(memory);
        String version = "?";
        try { version = app.getPackageManager().getPackageInfo(app.getPackageName(), 0).versionName; } catch (Exception ignored) { }
        String head = "Animal World " + version + "\n" + Build.MANUFACTURER + " " + Build.MODEL + ", Android " + Build.VERSION.RELEASE
                + ", " + memory.totalMem / 1048576 + " MB, free " + memory.availMem / 1048576 + " MB, " + Build.SUPPORTED_ABIS[0]
                + ", " + notes().getString("graphics", "graphics unknown") + "\n\n";
        String latest = notes().getString("latest", "no live sample yet");
        try { return head + "Latest gameplay sample (updated about every 5 seconds; sampled FPS is a 30 second window):\n" + latest
                + "\n\nExit history:\n" + (file.isFile() ? read() : "No closing noted yet."); } catch (Exception error) { return head + error; }
    }
}
