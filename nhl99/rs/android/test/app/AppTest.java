package hockey.ninetynine;

import static org.junit.Assert.*;
import android.graphics.*;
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
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@LooperMode(LooperMode.Mode.PAUSED)
public class AppTest {
    static final String OUT = System.getProperty("out"), GAME = System.getProperty("game");
    static final int W = 1920, H = 1200;
    ActivityController<Real> c; Real m;
    /** the simulator has no files of the app: the game's data comes from beside it */
    public static class Real extends Main {
        @Override public java.nio.ByteBuffer data() { try { byte[] d = java.nio.file.Files.readAllBytes(new File(GAME).toPath()); java.nio.ByteBuffer b = java.nio.ByteBuffer.allocateDirect(d.length); b.put(d); return b; } catch (IOException e) { return null; } }
        volatile String why; @Override public void stopped(String w) { why = w; super.stopped(w); }
        int shaken; @Override public void shake(int p) { shaken |= p; }
    }
    void lay(int w, int h, View... all) { for (View v : all) { v.measure(View.MeasureSpec.makeMeasureSpec(w, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(h, View.MeasureSpec.EXACTLY)); v.layout(0, 0, w, h); } }
    void photo(String name, View v, int w, int h, String behind) throws Exception {
        lay(w, h, v); Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); Canvas k = new Canvas(b); k.drawColor(0xff101012);
        if (behind != null && new File(behind).exists()) k.drawBitmap(BitmapFactory.decodeFile(behind), null, new Rect(0, 0, w, h), null);
        v.draw(k); try (FileOutputStream o = new FileOutputStream(OUT + "/" + name + ".png")) { b.compress(Bitmap.CompressFormat.PNG, 100, o); }
    }
    void finger(int what, float... xy) {
        int n = xy.length / 2; MotionEvent.PointerProperties[] p = new MotionEvent.PointerProperties[n]; MotionEvent.PointerCoords[] k = new MotionEvent.PointerCoords[n];
        for (int i = 0; i < n; i++) { p[i] = new MotionEvent.PointerProperties(); p[i].id = i; k[i] = new MotionEvent.PointerCoords(); k[i].x = xy[2 * i]; k[i].y = xy[2 * i + 1]; k[i].pressure = 1; }
        long t = SystemClock.uptimeMillis(); m.pad.dispatchTouchEvent(MotionEvent.obtain(t, t, what, n, p, k, 0, 0, 1, 1, 0, 0, InputDevice.SOURCE_TOUCHSCREEN, 0));
    }
    void idle() { Shadows.shadowOf(android.os.Looper.getMainLooper()).idle(); }
    void until(int n) throws Exception { int was = -1, same = 0; while (m.stage.shown < n) { idle(); Thread.sleep(5); same = m.stage.shown == was ? same + 1 : 0; was = m.stage.shown; assertNull(m.why, m.why); assertTrue("stuck at " + was, same < 3000); } }
    void more(int n) throws Exception { until(m.stage.shown + n); }
    void touch(int b) throws Exception { assertTrue("button " + b + " is there", m.pad.there(b)); finger(0, m.pad.x(b), m.pad.y(b)); more(4); finger(1, m.pad.x(b), m.pad.y(b)); more(4); }
    void key(int k, boolean down, int device) { long t = SystemClock.uptimeMillis(); m.dispatchKeyEvent(new KeyEvent(t, t, down ? KeyEvent.ACTION_DOWN : KeyEvent.ACTION_UP, k, 0, 0, device, 0, 0, InputDevice.SOURCE_GAMEPAD)); }
    @Before public void open() { for (File f : new File(System.getProperty("kept")).listFiles()) f.delete(); c = Robolectric.buildActivity(Real.class); m = c.setup().get(); lay(W, H, m.pad, m.cover); }
    void start(int lines) throws Exception { m.pad.fine = lines; Stage.look(1, lines); m.stage.surfaceChanged(m.stage.getHolder(), 1, W, H); lay(W, H, m.pad); for (int i = 0; Stage.state() == 0; i++) { assertTrue("no picture", i < 4000); assertNull(m.why, m.why); idle(); Thread.sleep(5); } }
    /** from the title into a match, only with START; player one is on the home team by himself */
    void match() throws Exception { for (int i = 0; Stage.state() != 2; i++) { assertTrue("no match", i < 40); touch(Pad.START); if (Stage.state() == 1) more(60); } }

    /** a choice on the board: its row, which one, out of how many */
    void press(int row, int i, int n) { RectF r = new RectF(m.pad.cell(row, i, n)); finger(0, r.centerX(), r.centerY()); finger(1, r.centerX(), r.centerY()); }
    @Test public void board() throws Exception {
        m.pad.open(true); photo("board", m.pad, W, H, OUT + "/bgm.png"); photo("board-phone", m.pad, 2400, 1080, null); lay(W, H, m.pad);
        press(0, 1, 3); assertEquals(Pad.BASIC, m.pad.kind); press(1, 1, 2); assertFalse(m.pad.broad); press(2, 3, 4); assertEquals(480, m.pad.fine); press(3, 3, 4); assertEquals(110, m.pad.loud); press(4, 1, 2); assertTrue(m.pad.flip); press(5, 0, 2); assertTrue(m.pad.meter);
        // the same with a controller
        m.pad.steer(KeyEvent.KEYCODE_DPAD_DOWN); m.pad.steer(KeyEvent.KEYCODE_DPAD_RIGHT); assertEquals(Pad.OFF, m.pad.kind); photo("board-led", m.pad, W, H, null);
        m.pad.steer(KeyEvent.KEYCODE_BUTTON_B); assertFalse(m.pad.open); assertTrue(m.kept().getBoolean("flip", false)); assertEquals(110, m.kept().getInt("loud", 0)); assertEquals(480, new Pad(m, m.stage).fine);
        m.cover.say("A picture of this page helps to put it right.\n\npanicked at src/sys.rs:10"); photo("cover", m.cover, W, H, null);
        assertEquals(80 << 16, Joy.full(1, 0)); assertEquals(80, Joy.full(0, -1)); assertEquals(-80 & 0xffff, Joy.full(0, 1)); assertEquals(-80, Joy.full(-1, 0) >> 16);
    }
    @Test public void touches() throws Exception {
        start(240); until(500); photo("menu", m.pad, W, H, OUT + "/bgn.png"); match(); System.out.println("match after " + m.stage.shown + " beats"); assertTrue(m.pad.there(Pad.LINES)); more(300); touch(Pad.PASS); more(200);
        // skate with one finger, shoot with the other
        photo("match", m.pad, W, H, null); finger(0, 330, 800); finger(2, 430, 700); more(5); int got = Stage.speed(2); assertTrue("stick " + Integer.toHexString(got), (byte) (got >> 24) > 30 && (byte) (got >> 16) > 30); long t = SystemClock.uptimeMillis(); more(10); photo("skate", m.pad, W, H, OUT + "/bgm.png");
        MotionEvent.PointerProperties[] p = { new MotionEvent.PointerProperties(), new MotionEvent.PointerProperties() }; p[1].id = 1; MotionEvent.PointerCoords[] k = { new MotionEvent.PointerCoords(), new MotionEvent.PointerCoords() }; k[0].x = 430; k[0].y = 700; k[1].x = m.pad.x(Pad.SHOOT); k[1].y = m.pad.y(Pad.SHOOT);
        m.pad.dispatchTouchEvent(MotionEvent.obtain(t, t, MotionEvent.ACTION_POINTER_DOWN | 1 << 8, 2, p, k, 0, 0, 1, 1, 0, 0, InputDevice.SOURCE_TOUCHSCREEN, 0)); photo("both", m.pad, W, H, OUT + "/bgm.png"); more(5); got = Stage.speed(2); assertEquals("shoots while skating", Joy.B, got & 0xffff); assertTrue((byte) (got >> 24) > 30);
        m.pad.dispatchTouchEvent(MotionEvent.obtain(t, t, MotionEvent.ACTION_POINTER_UP | 1 << 8, 2, p, k, 0, 0, 1, 1, 0, 0, InputDevice.SOURCE_TOUCHSCREEN, 0)); finger(1, 430, 700); more(60); assertEquals("let go", 0, Stage.speed(2));
        touch(Pad.START); for (int i = 0; Stage.state() != 3; i++) { assertTrue("no pause", i < 200); more(1); } more(30); photo("pause", m.pad, W, H, OUT + "/bgp.png"); touch(Pad.START); for (int i = 0; Stage.state() != 2; i++) { assertTrue("goes on", i < 300); more(1); }
        m.pad.kind = Pad.BASIC; photo("basic", m.pad, W, H, OUT + "/bgm.png"); assertFalse(m.pad.there(Pad.LINES)); m.pad.kind = Pad.OFF; assertTrue(m.pad.there(Pad.START)); assertFalse(m.pad.there(Pad.PASS)); m.pad.kind = Pad.FULL; m.pad.flip = true; assertTrue(m.pad.x(Pad.SHOOT) > m.pad.x(Pad.PASS)); m.pad.flip = false;
    }
    @Test public void rests() throws Exception {
        start(240); until(300); c.pause(); int n = m.stage.shown; Thread.sleep(400); assertTrue("goes on while away", m.stage.shown <= n + 2);
        m.stage.surfaceDestroyed(m.stage.getHolder()); Thread.sleep(200); c.resume(); m.stage.surfaceChanged(m.stage.getHolder(), 1, W, H); more(60);
        m.pad.open(true); Thread.sleep(200); n = m.stage.shown; Thread.sleep(300); assertTrue("goes on under the board", m.stage.shown <= n + 1); m.pad.open(false); more(400);
    }
    @Test public void controllers() throws Exception {
        start(240); Joy a = m.joy(41), b = m.joy(42); assertEquals(0, a.player); assertEquals(1, b.player); assertSame(a, m.joy(41)); assertEquals(2, m.joy(43).player); assertEquals(3, m.joy(44).player);
        assertEquals(Joy.B, Joy.does(KeyEvent.KEYCODE_BUTTON_B, true)); assertEquals(Joy.A, Joy.does(KeyEvent.KEYCODE_BUTTON_A, true));
        until(500); for (int i = 0; Stage.state() != 2; i++) { assertTrue("no match", i < 40); a.key(KeyEvent.KEYCODE_BUTTON_START, true, false); more(4); a.key(KeyEvent.KEYCODE_BUTTON_START, false, false); more(60); }
        assertEquals(Joy.B, Joy.does(KeyEvent.KEYCODE_BUTTON_A, true)); assertEquals(Joy.A, Joy.does(KeyEvent.KEYCODE_BUTTON_A, false)); assertEquals(Joy.CDOWN, Joy.does(KeyEvent.KEYCODE_BUTTON_B, false));
        key(KeyEvent.KEYCODE_J, true, 0); assertFalse(m.pad.there(Pad.PASS)); key(KeyEvent.KEYCODE_J, false, 0); more(30); finger(0, 900, 300); finger(1, 900, 300); assertTrue(m.pad.there(Pad.PASS)); more(60);
    }
    public static void main(String[] a) throws Exception { Result r = new JUnitCore().run(Request.method(AppTest.class, a[0])); r.getFailures().forEach(f -> System.out.println("FAIL " + f.getTrace())); System.out.println(a[0] + (r.wasSuccessful() ? " OK" : " FAILED") + " in " + r.getRunTime() / 1000.0 + " s"); System.out.flush(); Runtime.getRuntime().halt(r.wasSuccessful() ? 0 : 1); }
}
