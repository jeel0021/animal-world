package org.monsoon.host;

import android.util.Log;
import androidx.activity.ComponentActivity;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.IntentSenderRequest;
import androidx.activity.result.contract.ActivityResultContracts.StartIntentSenderForResult;
import com.google.android.play.core.appupdate.AppUpdateInfo;
import com.google.android.play.core.appupdate.AppUpdateManager;
import com.google.android.play.core.appupdate.AppUpdateManagerFactory;
import com.google.android.play.core.appupdate.AppUpdateOptions;
import com.google.android.play.core.install.model.AppUpdateType;
import com.google.android.play.core.install.model.UpdateAvailability;
import java.util.function.BooleanSupplier;

/**
 * Brings the newest Play Store version. Play shows its own update screen, installs and opens the game again.
 * A copy that did not come from the Play Store gets no answer and simply goes on.
 */
final class AppUpdate {
    private static final String TAG = "JungleCity";
    private final ComponentActivity screen;
    private final AppUpdateManager play;
    private final ActivityResultLauncher<IntentSenderRequest> launcher;

    /** Make it in onCreate, Android accepts no result launcher later than that. */
    AppUpdate(ComponentActivity screen) {
        this.screen = screen;
        play = AppUpdateManagerFactory.create(screen);
        launcher = screen.registerForActivityResult(new StartIntentSenderForResult(),
                result -> Log.i(TAG, "update screen closed, code " + result.getResultCode()));
    }

    /** Offers a newer version, unless the player is already in the game when Play answers. The next start asks again. */
    void offer(BooleanSupplier playing) {
        ask(info -> {
            if (info.updateAvailability() == UpdateAvailability.UPDATE_AVAILABLE
                    && info.isUpdateTypeAllowed(AppUpdateType.IMMEDIATE) && !playing.getAsBoolean()) show(info);
        });
    }

    /** Goes back to an update the player already accepted, when they left the game while it was loading. */
    void resume() {
        ask(info -> {
            if (info.updateAvailability() == UpdateAvailability.DEVELOPER_TRIGGERED_UPDATE_IN_PROGRESS) show(info);
        });
    }

    private interface Answer { void take(AppUpdateInfo info); }

    private void ask(Answer answer) {
        play.getAppUpdateInfo()
                .addOnSuccessListener(info -> { if (!screen.isFinishing() && !screen.isDestroyed()) answer.take(info); })
                .addOnFailureListener(error -> Log.i(TAG, "no update check: " + error.getMessage()));
    }

    private void show(AppUpdateInfo info) {
        try {
            play.startUpdateFlowForResult(info, launcher, AppUpdateOptions.newBuilder(AppUpdateType.IMMEDIATE).build());
        } catch (RuntimeException error) {
            Log.w(TAG, "update screen", error);
        }
    }
}
