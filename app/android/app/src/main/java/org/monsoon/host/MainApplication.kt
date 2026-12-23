package org.monsoon.host

import android.app.Application
import android.os.Build
import com.facebook.react.PackageList
import com.facebook.react.ReactApplication
import com.facebook.react.ReactHost
import com.facebook.react.ReactNativeApplicationEntryPoint.loadReactNative
import com.facebook.react.defaults.DefaultReactHost.getDefaultReactHost
import java.io.File

class MainApplication : Application(), ReactApplication {
    override val reactHost: ReactHost by lazy {
        getDefaultReactHost(
            context = applicationContext,
            packageList = PackageList(this).packages.apply { add(JungleCityPackage()) },
            useDevSupport = false
        )
    }

    // The restart helper runs in a second process.
    private fun processName(): String =
        if (Build.VERSION.SDK_INT >= 28) getProcessName() else File("/proc/self/cmdline").readText().trim('\u0000', ' ')

    override fun onCreate() {
        super.onCreate()
        if (packageName == processName()) CloseReport.start(this)
        loadReactNative(this)
    }
}
