package com.gathin.tvhome;

import android.app.Application;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.util.Log;

/** Mulan (API 28) can preload Home without creating its activity before the display comes on. */
public final class FamilyWake extends Application {
    private static final String TAG = "FamilyWake";
    private final Handler main = new Handler(Looper.getMainLooper());
    private final Runnable once = this::showHome;
    private boolean interacted;

    @Override public void onCreate() {
        super.onCreate();
        if (Build.VERSION.SDK_INT != 28 || !"mulan".equals(Build.DEVICE)) return;
        IntentFilter filter = new IntentFilter(Intent.ACTION_SCREEN_ON);
        filter.addAction(Intent.ACTION_SCREEN_OFF);
        // Both are protected Android broadcasts on this firmware.
        registerReceiver(new BroadcastReceiver() {
            @Override public void onReceive(Context c, Intent i) {
                main.removeCallbacks(once);
                if (Intent.ACTION_SCREEN_ON.equals(i.getAction())) {
                    Log.i(TAG, "Screen on");
                    interacted = false;
                    main.postDelayed(once, 900);
                }
            }
        }, filter);
        Log.i(TAG, "Ready");
    }

    void keyOnHome() {
        interacted = true;
        main.removeCallbacks(once);
    }

    private void showHome() {
        if (interacted || MainActivity.inFront || !getSystemService(PowerManager.class).isInteractive()) return;
        Intent i = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME);
        ResolveInfo chosen = getPackageManager().resolveActivity(i, PackageManager.MATCH_DEFAULT_ONLY);
        if (chosen == null || chosen.activityInfo == null
                || !getPackageName().equals(chosen.activityInfo.packageName)) {
            Log.i(TAG, "Other default Home");
            return;
        }
        i.setClass(this, MainActivity.class);
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED);
        try {
            startActivity(i);
            Log.i(TAG, "Requested Home");
        } catch (android.content.ActivityNotFoundException | SecurityException e) {
            Log.w(TAG, "Home unavailable");
        }
    }

    public static final class Boot extends BroadcastReceiver {
        @Override public void onReceive(Context c, Intent i) {
            if (Intent.ACTION_BOOT_COMPLETED.equals(i.getAction())
                    && Build.VERSION.SDK_INT == 28 && "mulan".equals(Build.DEVICE)) {
                FamilyWake app = (FamilyWake)c.getApplicationContext();
                app.main.removeCallbacks(app.once);
                app.showHome();
            }
        }
    }
}
