package androidx.test.runner.lifecycle;
import java.util.*;import android.app.*;import android.content.*;import android.os.*;
public final class ApplicationLifecycleMonitorRegistry {static ApplicationLifecycleMonitor x;public static void registerInstance(ApplicationLifecycleMonitor m){x=m;}public static ApplicationLifecycleMonitor getInstance(){return x;}}