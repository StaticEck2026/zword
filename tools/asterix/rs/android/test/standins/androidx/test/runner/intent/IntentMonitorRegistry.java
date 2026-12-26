package androidx.test.runner.intent;
import java.util.*;import android.app.*;import android.content.*;import android.os.*;
public final class IntentMonitorRegistry {static IntentMonitor x;public static void registerInstance(IntentMonitor m){x=m;}public static IntentMonitor getInstance(){return x;}}