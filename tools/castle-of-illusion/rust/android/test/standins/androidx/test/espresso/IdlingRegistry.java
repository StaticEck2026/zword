package androidx.test.espresso;
import java.util.*;import android.app.*;import android.content.*;import android.os.*;
public final class IdlingRegistry {static IdlingRegistry x=new IdlingRegistry();public static IdlingRegistry getInstance(){return x;}public Collection<IdlingResource> getResources(){return new ArrayList<>();}public Collection<Looper> getLoopers(){return new ArrayList<>();}}