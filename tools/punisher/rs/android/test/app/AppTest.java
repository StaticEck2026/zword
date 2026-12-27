package one.punisher;

import static org.junit.Assert.*;
import android.content.Intent;
import android.graphics.*;
import android.net.Uri;
import android.os.SystemClock;
import android.view.*;
import java.io.*;
import org.junit.*;
import org.junit.runner.*;
import org.junit.runner.RunWith;
import org.robolectric.*;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.*;

/** Runs the app's own code and library with Android's system classes on a computer (Robolectric). */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34, manifest = Config.NONE, qualifiers = "w960dp-h600dp-land-xhdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@LooperMode(LooperMode.Mode.PAUSED)
public class AppTest {
    static final String OUT = System.getProperty("out"), ISO = System.getProperty("iso");
    ActivityController<Main> c; Main m;
    void lay(int w, int h, View... all) { for (View v : all) { v.measure(View.MeasureSpec.makeMeasureSpec(w, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(h, View.MeasureSpec.EXACTLY)); v.layout(0, 0, w, h); } }
    void photo(String name, View v, int w, int h, String behind) throws Exception {
        lay(w, h, v); Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); Canvas k = new Canvas(b);
        k.drawColor(0xff101012); if (behind != null && new File(behind).exists()) k.drawBitmap(BitmapFactory.decodeFile(behind), null, new Rect(0, 0, w, h), null);
        v.draw(k); try (FileOutputStream o = new FileOutputStream(OUT + "/" + name + ".png")) { b.compress(Bitmap.CompressFormat.PNG, 100, o); }
    }
    void finger(int what, float... xy) {
        int n = xy.length / 2; MotionEvent.PointerProperties[] p = new MotionEvent.PointerProperties[n]; MotionEvent.PointerCoords[] k = new MotionEvent.PointerCoords[n];
        for (int i = 0; i < n; i++) { p[i] = new MotionEvent.PointerProperties(); p[i].id = i; k[i] = new MotionEvent.PointerCoords(); k[i].x = xy[2 * i]; k[i].y = xy[2 * i + 1]; k[i].pressure = 1; }
        long t = SystemClock.uptimeMillis(); m.pad.dispatchTouchEvent(MotionEvent.obtain(t, t, what, n, p, k, 0, 0, 1, 1, 0, 0, InputDevice.SOURCE_TOUCHSCREEN, 0));
    }
    void until(int n) throws Exception { for (int i = 0; m.stage.shown < n; i++) { assertTrue("stuck at " + m.stage.shown, i < 5000); Shadows.shadowOf(android.os.Looper.getMainLooper()).idle(); Thread.sleep(10); } }
    void more(int n) throws Exception { until(m.stage.shown + n); }
    void menu(boolean on) throws Exception { for (int i = 0; (Stage.state() == 1) != on; i++) { assertTrue("menu does not become " + on, i < 3000); Shadows.shadowOf(android.os.Looper.getMainLooper()).idle(); Thread.sleep(10); } }
    void state(int n) throws Exception { int was = -1; for (int i = 0; Stage.state() != n; i++) { if (was != Stage.state()) System.out.println("AT " + m.stage.shown + " state " + (was = Stage.state())); assertTrue("state does not become " + n + " but " + Stage.state(), i < 2500); Shadows.shadowOf(android.os.Looper.getMainLooper()).idle(); Thread.sleep(10); } }
    @Before public void open() { c = Robolectric.buildActivity(Main.class); m = c.setup().get(); lay(1920, 1200, m.pad, m.cover); }

    @Test public void cover() throws Exception {
        assertNotNull(m.cover.getParent()); photo("cover", m.cover, 1920, 1200, null); photo("cover-phone", m.cover, 2400, 1080, null);
        lay(1920, 1200, m.cover); long t = SystemClock.uptimeMillis(); m.cover.onTouchEvent(MotionEvent.obtain(t, t, MotionEvent.ACTION_UP, 960, 960, 0));
        Intent i = Shadows.shadowOf(m).getNextStartedActivityForResult().intent; assertEquals(Intent.ACTION_OPEN_DOCUMENT, i.getAction());
        File wrong = new File(OUT, "wrong.bin"); try (FileOutputStream o = new FileOutputStream(wrong)) { o.write(new byte[50000]); }
        m.onActivityResult(Main.CHOOSE, -1, new Intent().setData(Uri.fromFile(wrong))); assertNotNull(m.cover.getParent()); photo("cover-wrong", m.cover, 1920, 1200, null);
        m.cover("The game has stopped. A picture of this page helps to put it right.\n\nSTOPPED in picture 1234: the game touched 0\neax 0 ecx 1 edx 2\nstack: 4de2b0 4de790 4de940 5dd508 4de2b0 4de790 4de940 5dd508 4de2b0 4de790 4de940 5dd508 4de2b0 4de790 4de940 5dd508 4de2b0 4de790 4de940 5dd508 4de2b0 4de790 4de940 5dd508 4de2b0 4de790 4de940 5dd508 4de2b0 4de790 4de940 5dd508 4de2b0 4de790 4de940 5dd508"); m.cover.last = true; photo("cover-stopped", m.cover, 1920, 1200, null);
    }
    @Test public void board() throws Exception {
        String b = OUT + "/alley.png"; m.pad.open(true); photo("board", m.pad, 1920, 1200, b); photo("board-phone", m.pad, 2400, 1080, b); lay(1920, 1200, m.pad);
        assertEquals(Pad.FULL, m.pad.kind); finger(0, 1350, 260); assertEquals(Pad.BASIC, m.pad.kind); float s = m.pad.speed; finger(0, 1750, 345); assertTrue(m.pad.speed > s); m.pad.kind = Pad.FULL;
        finger(0, 1400, 1010); assertFalse(m.pad.open); assertEquals(Pad.BASIC, m.kept().getInt("touch", -1));
    }
    /** The whole way: choose the image, tap through the menus, leave the app and come back. */
    @Test public void game() throws Exception {
        FileInputStream f = new FileInputStream(ISO); java.lang.reflect.Field g = FileDescriptor.class.getDeclaredField("fd"); g.setAccessible(true);
        // (the simulator cannot hand over an open file the way Android does; choosing one is tried in cover())
        m.play(g.getInt(f.getFD())); assertNotNull(m.pad.getParent()); assertNull(m.cover.getParent());
        m.stage.surfaceChanged(m.stage.getHolder(), 1, 1920, 1200); lay(1920, 1200, m.pad);
        menu(true); until(60); photo("menu", m.pad, 1920, 1200, null); Pad p = m.pad; float u = 120;
        finger(0, 1920 - .95f * u, 1200 - 1.9f * u); finger(1, 1920 - .95f * u, 1200 - 1.9f * u); more(45);   // OK: the name
        finger(0, 1920 - .95f * u, 1200 - 1.9f * u); finger(1, 1920 - .95f * u, 1200 - 1.9f * u); more(45);   // OK: difficulty
        c.pause(); int n = m.stage.shown; Thread.sleep(400); assertTrue("goes on while away", m.stage.shown <= n + 2);
        m.stage.surfaceDestroyed(m.stage.getHolder()); Thread.sleep(200); c.resume(); m.stage.surfaceChanged(m.stage.getHolder(), 1, 1920, 1200); more(30);
        // war zone, by a tap on its line; the first mission; the briefing; start
        finger(0, 400, 255); finger(1, 400, 255); more(60); finger(0, 400, 255); finger(1, 400, 255); more(60);
        for (int i = 0; i < 3; i++) { finger(0, 1920 - .95f * u, 1200 - 1.9f * u); finger(1, 1920 - .95f * u, 1200 - 1.9f * u); more(60); }
        System.out.println("pictures " + m.stage.shown + ", " + Stage.speed(0) / 10. + " per second, " + Stage.speed(1) + " lines, menu " + Stage.state());
        menu(false); state(2); more(30); photo("film", m.pad, 1920, 1200, OUT + "/alley.png");
        for (int i = 0; i < 12 && Stage.state() == 2; i++) { finger(0, 1920 - 1.05f * u, 1200 - 1.35f * u); more(3); finger(1, 1920 - 1.05f * u, 1200 - 1.35f * u); more(40); }
        // the first notice waits with the pointer on the picture, as a menu does
        state(1); more(40); photo("notice", m.pad, 1920, 1200, OUT + "/alley.png");
        for (int i = 0; i < 6 && Stage.state() != 0; i++) { finger(0, 1920 - .95f * u, 1200 - 1.9f * u); more(3); finger(1, 1920 - .95f * u, 1200 - 1.9f * u); more(30); }
        state(0); more(20); photo("play", m.pad, 1920, 1200, OUT + "/alley.png");
        // stick and fire together
        finger(0, 250, 900); finger(2, 250, 780); m.pad.dispatchTouchEvent(two(MotionEvent.ACTION_POINTER_DOWN | 1 << 8, 250, 780, 1920 - 1.75f * u, 1200 - 3.45f * u)); photo("both", m.pad, 1920, 1200, OUT + "/alley.png"); m.pad.dispatchTouchEvent(two(MotionEvent.ACTION_POINTER_UP | 1 << 8, 250, 780, 1710, 786)); finger(1, 250, 780);
    }
    MotionEvent two(int what, float... xy) { MotionEvent.PointerProperties[] p = new MotionEvent.PointerProperties[2]; MotionEvent.PointerCoords[] k = new MotionEvent.PointerCoords[2]; for (int i = 0; i < 2; i++) { p[i] = new MotionEvent.PointerProperties(); p[i].id = i; k[i] = new MotionEvent.PointerCoords(); k[i].x = xy[2 * i]; k[i].y = xy[2 * i + 1]; } long t = SystemClock.uptimeMillis(); return MotionEvent.obtain(t, t, what, 2, p, k, 0, 0, 1, 1, 0, 0, InputDevice.SOURCE_TOUCHSCREEN, 0); }
    public static void main(String[] a) throws Exception { Result r = new JUnitCore().run(Request.method(AppTest.class, a[0])); r.getFailures().forEach(f -> System.out.println("FAIL " + f.getTrace())); System.out.println(a[0] + (r.wasSuccessful() ? " OK" : " FAILED") + " in " + r.getRunTime() / 1000.0 + " s"); System.out.flush(); Runtime.getRuntime().halt(r.wasSuccessful() ? 0 : 1); }
}
