package nfl.challenge;

import static org.junit.Assert.*;
import android.os.SystemClock;
import android.view.*;
import java.io.*;
import org.junit.*;
import org.junit.runner.*;
import org.robolectric.*;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.*;

/** Runs the app's own code and library with Android's system classes on a computer (Robolectric). */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34, manifest = Config.NONE, qualifiers = "w960dp-h600dp-land-xhdpi")
@LooperMode(LooperMode.Mode.PAUSED)
public class AppTest {
    static final String GAME = System.getProperty("game");
    static final int W = System.getenv("WIN") == null ? 1920 : Integer.parseInt(System.getenv("WIN").split("x")[0]), H = System.getenv("WIN") == null ? 1200 : Integer.parseInt(System.getenv("WIN").split("x")[1]);
    ActivityController<Real> c; Real m;
    public static class Real extends Main {
        @Override public java.nio.ByteBuffer data() { try (FileInputStream in = new FileInputStream(GAME)) { return in.getChannel().map(java.nio.channels.FileChannel.MapMode.READ_ONLY, 0, in.getChannel().size()); } catch (IOException e) { return null; } }
        volatile String why; @Override public void stopped(String w) { why = w; super.stopped(w); }
        volatile boolean left; @Override public void leave() { left = true; super.leave(); }
    }
    void finger(int what, float x, float y) { long t = SystemClock.uptimeMillis(); m.stage.dispatchTouchEvent(MotionEvent.obtain(t, t, what, x * W / 1000, y * H / 1000, 0)); }
    void tap(float x, float y) { finger(MotionEvent.ACTION_DOWN, x, y); finger(MotionEvent.ACTION_UP, x, y); }
    void key(int k) { long t = SystemClock.uptimeMillis(); m.dispatchKeyEvent(new KeyEvent(t, t, KeyEvent.ACTION_DOWN, k, 0)); m.dispatchKeyEvent(new KeyEvent(t, t, KeyEvent.ACTION_UP, k, 0)); idle(); }
    void idle() { Shadows.shadowOf(android.os.Looper.getMainLooper()).idle(); }
    void rounds(int n) throws Exception { int s = m.stage.shown; long t = System.currentTimeMillis(); while (m.stage.shown < s + n && System.currentTimeMillis() - t < 50000) { Thread.sleep(5); idle(); } assertNull(m.why); }
    @Before public void start() throws Exception {
        c = Robolectric.buildActivity(Real.class); m = c.create().start().resume().visible().get(); idle();
        m.stage.surfaceChanged(m.stage.getHolder(), 0, W, H); rounds(30);
    }
    /** the start page by touch, a game with the controller, pause, menu, leaving */
    @Test public void plays() throws Exception {
        tap(350, 930); rounds(200); m.stage.pause(); int s = m.stage.shown; Thread.sleep(400); assertTrue(m.stage.shown - s < 3); m.stage.resume(); rounds(100);
        for (int i = 0; i < 6; i++) { key(KeyEvent.KEYCODE_BUTTON_A); rounds(40); }
        key(KeyEvent.KEYCODE_BUTTON_START); rounds(20); key(KeyEvent.KEYCODE_BUTTON_START); rounds(20); m.onBackPressed(); rounds(10); m.onBackPressed(); rounds(10);
        assertFalse(m.left);
        tap(40, 500); rounds(5); m.onBackPressed(); rounds(20);
    }
    /** a career: choose a club, start, let the week be played, look round with the controller, close */
    @Test public void season() throws Exception {
        tap(300, 45); rounds(20); tap(610, 622); rounds(20); tap(650, 935); rounds(60); java.io.File d = null; for (java.io.File f : m.getFilesDir().listFiles()) if (new java.io.File(f, "career1/career.txt").exists()) d = f; if (new java.io.File(m.getFilesDir(), "career1/career.txt").exists()) d = m.getFilesDir();
        assertNotNull("no career", d); tap(538, 620); rounds(20); for (int i = 0; i < 4; i++) { key(KeyEvent.KEYCODE_BUTTON_R1); rounds(8); } m.onBackPressed(); rounds(20); assertFalse(m.left); tap(408, 620); java.io.File box = new java.io.File(d, "career1/box"); long t = System.currentTimeMillis(); while ((box.list() == null || box.list().length < 14) && System.currentTimeMillis() - t < 40000) rounds(5); System.out.println("week " + (System.currentTimeMillis() - t) + " ms"); assertEquals(14, box.list().length);
        rounds(30); for (int i = 0; i < 8; i++) { key(KeyEvent.KEYCODE_BUTTON_R1); rounds(8); } m.onBackPressed(); rounds(10); assertFalse(m.left);
    }
    /** two clubs meet fifty times: begin, look away, come back, see every game, one report, and leave with the tablet's back key */
    @Test public void fifty() throws Exception {
        tap(844, 865); rounds(20); tap(904, 945); rounds(20); java.io.File f = null; long t = System.currentTimeMillis(); while (f == null && System.currentTimeMillis() - t < 90000) { rounds(5); for (java.io.File d : new java.io.File[] { m.getFilesDir(), new java.io.File(m.getFilesDir(), "game") }) if (new java.io.File(d, "fifty.txt").exists()) f = new java.io.File(d, "fifty.txt"); }
        System.out.println("fifty " + (System.currentTimeMillis() - t) + " ms " + f); assertNotNull("no games", f); int n = 0; for (byte b : java.nio.file.Files.readAllBytes(f.toPath())) if (b == 12) n++; assertEquals(50, n);
        tap(844, 865); rounds(20); tap(352, 328); rounds(20); tap(100, 700); rounds(20); m.onBackPressed(); rounds(10); assertFalse(m.left); m.onBackPressed(); rounds(10); assertFalse(m.left); m.onBackPressed(); long s = System.currentTimeMillis(); while (!m.left && System.currentTimeMillis() - s < 5000) { Thread.sleep(20); idle(); } assertTrue(m.left);
    }
    java.io.File kept(int n, long ms) throws Exception { long t = System.currentTimeMillis(); while (System.currentTimeMillis() - t < ms) { for (java.io.File d : new java.io.File[] { m.getFilesDir(), new java.io.File(m.getFilesDir(), "game") }) { java.io.File f = new java.io.File(d, "84/GAME." + n); if (f.length() > 1500) { rounds(20); return f; } } rounds(5); } return null; }
    /** a match is saved from the menu, left, opened again from the start page and saved once more: both must tell of the same moment */
    @Test public void saves() throws Exception {
        // saving is asked for before the coin is tossed: it has to happen by itself at the first pick
        tap(350, 930); long go = System.currentTimeMillis(); while (System.currentTimeMillis() - go < 3000) rounds(5); tap(43, 49); rounds(10); tap(40, 827); java.io.File one = null; while (one == null && System.currentTimeMillis() - go < 70000) { tap(680, 845); rounds(10); tap(870, 400); one = kept(1, 300); } assertNotNull("not saved", one); System.out.println("saved after " + (System.currentTimeMillis() - go) + " ms");
        tap(624, 560); rounds(20); tap(844, 784); rounds(10); tap(260, 208); long at = System.currentTimeMillis(); while (System.currentTimeMillis() - at < 5000) rounds(5); tap(43, 49); rounds(10); tap(40, 827); java.io.File two = kept(2, 40000); assertNotNull("not opened again", two);
        String[] a = new String(java.nio.file.Files.readAllBytes(one.toPath()), "ISO-8859-1").split("\r\n"), b = new String(java.nio.file.Files.readAllBytes(two.toPath()), "ISO-8859-1").split("\r\n"); for (int i = 1; i < 11; i++) if (i != 3) assertEquals(a[i].trim().replaceAll(" +", " "), b[i].trim().replaceAll(" +", " ")); System.out.println("saved at " + a[5] + ", again at " + b[5]);
    }
    @Test public void keys() throws Exception {
        long t = SystemClock.uptimeMillis();
        assertEquals(0x1e61, Main.typed(new KeyEvent(t, t, 0, KeyEvent.KEYCODE_A, 0))); assertEquals(0x1f00, Main.typed(new KeyEvent(t, t, 0, KeyEvent.KEYCODE_S, 0, KeyEvent.META_ALT_ON | KeyEvent.META_ALT_LEFT_ON)));
        assertEquals(0x3b00, Main.typed(new KeyEvent(t, t, 0, KeyEvent.KEYCODE_F1, 0))); assertEquals(0x4f31, Main.typed(new KeyEvent(t, t, 0, KeyEvent.KEYCODE_NUMPAD_1, 0))); assertEquals(0x1c0d, Main.typed(new KeyEvent(t, t, 0, KeyEvent.KEYCODE_ENTER, 0)));
        // back on the start page leaves the app
        m.onBackPressed(); long s = System.currentTimeMillis(); while (!m.left && System.currentTimeMillis() - s < 5000) { Thread.sleep(20); idle(); } assertTrue(m.left); idle(); assertTrue(m.isFinishing());
    }
    public static void main(String[] a) throws Exception { Result r = new JUnitCore().run(Request.method(AppTest.class, a[0])); r.getFailures().forEach(f -> System.out.println("FAIL " + f.getTrace())); System.out.println(a[0] + (r.wasSuccessful() ? " OK" : " FAILED") + " in " + r.getRunTime() / 1000.0 + " s"); System.out.flush(); Runtime.getRuntime().halt(r.wasSuccessful() ? 0 : 1); }
}
