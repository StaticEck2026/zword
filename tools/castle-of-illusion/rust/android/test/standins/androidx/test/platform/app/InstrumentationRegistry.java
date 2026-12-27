package androidx.test.platform.app;
import java.util.*;import android.app.*;import android.content.*;import android.os.*;
public final class InstrumentationRegistry {static Instrumentation x;public static void registerInstance(Instrumentation i,Bundle b){x=i;}public static Instrumentation getInstrumentation(){if(x==null)throw new IllegalStateException();return x;}}