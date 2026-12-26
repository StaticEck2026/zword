package androidx.test.runner.lifecycle;
import java.util.*;import android.app.*;import android.content.*;import android.os.*;
public final class ActivityLifecycleMonitorRegistry {static ActivityLifecycleMonitor x;public static void registerInstance(ActivityLifecycleMonitor m){x=m;}public static ActivityLifecycleMonitor getInstance(){return x;}}