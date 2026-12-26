package asterix.game;

import static org.junit.Assert.*;
import android.graphics.*;
import android.os.SystemClock;
import android.view.*;
import java.io.*;
import java.nio.file.*;
import org.junit.*;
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
    static final String OUT = System.getProperty("out");
    long now = 1000000000L;
    ActivityController<Main> c; Main m;
    static float dp(View v) { return v.getResources().getDisplayMetrics().density; }

    void waitFor(int n) throws Exception { for (int i = 0; m.game.shown < n; i++) { assertTrue("stuck at " + m.game.shown, i < 20000); Thread.sleep(0, 200000); } }
    void step() throws Exception { int n = m.game.shown; now += (long) Game.PICTURE; m.game.doFrame(now); waitFor(n + 1); }
    void lay(int w, int h) { for (View v : new View[]{m.game, m.pad}) { v.measure(View.MeasureSpec.makeMeasureSpec(w, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(h, View.MeasureSpec.EXACTLY)); v.layout(0, 0, w, h); } }
    void finger(int what, float... xy) {
        int n = xy.length / 2;
        MotionEvent.PointerProperties[] p = new MotionEvent.PointerProperties[n]; MotionEvent.PointerCoords[] k = new MotionEvent.PointerCoords[n];
        for (int i = 0; i < n; i++) { p[i] = new MotionEvent.PointerProperties(); p[i].id = i; k[i] = new MotionEvent.PointerCoords(); k[i].x = xy[2 * i]; k[i].y = xy[2 * i + 1]; k[i].pressure = 1; }
        long t = SystemClock.uptimeMillis();
        m.pad.dispatchTouchEvent(MotionEvent.obtain(t, t, what, n, p, k, 0, 0, 1, 1, 0, 0, InputDevice.SOURCE_TOUCHSCREEN, 0));
    }
    void photo(String name, int w, int h) throws Exception {
        lay(w, h);
        Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); Canvas v = new Canvas(b);
        m.game.paint(v); m.pad.draw(v);
        try (FileOutputStream o = new FileOutputStream(OUT + "/" + name + ".png")) { b.compress(Bitmap.CompressFormat.PNG, 100, o); }
    }
    // a loudspeaker that takes as long as a real one, and remembers what it got
    static volatile boolean slow; static volatile int heard, silent; static volatile long loud;
    static void ear(byte[] d) {
        int n = d.length / 2, max = 0;
        for (int i = 0; i < n; i++) { int v = Math.abs((short) (d[2 * i] & 255 | d[2 * i + 1] << 8)); if (v > max) max = v; loud += v; }
        heard += n; if (max == 0) silent += n;
        try { Thread.sleep(0, 1); if (slow) { long until = begun + heard * 1000000000L / 48000; long w = until - System.nanoTime(); if (w > 0) Thread.sleep(w / 1000000, (int) (w % 1000000)); } else Thread.sleep(4); } catch (InterruptedException e) { }
    }
    static volatile long begun;
    @After public void close() { m.game.pause(); slow = false; }
    @Before public void open() throws Exception {
        org.robolectric.shadows.ShadowAudioTrack.addAudioDataListener((t, d, f) -> ear(d));
        org.robolectric.shadows.ShadowChoreographer.setPaused(true);   // the tests move the screen's clock by hand
        c = Robolectric.buildActivity(Main.class); m = c.setup().get(); lay(1920, 1200); waitFor(1); }

    /** The tap pattern of the desktop version's --test, given with a finger on button 1: picture 1500 must be the same. */
    @Test public void samePicture() throws Exception {
        Pad p = m.pad;
        for (int n = 1; n < 1500; n++) {
            if (n % 60 == 0) finger(MotionEvent.ACTION_DOWN, p.oneX, p.oneY);
            if (n % 60 == 3) finger(MotionEvent.ACTION_UP, p.oneX, p.oneY);
            assertEquals(n % 60 < 3 && n >= 60 ? Game.ONE : 0, m.game.fingers);
            if (n < 3) m.game.keys = Game.ONE; else m.game.keys = 0;
            step();
        }
        byte[] want = Files.readAllBytes(Paths.get(System.getProperty("want")));
        int w = m.game.picture.getWidth(), h = m.game.picture.getHeight();
        Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); m.game.paint(new Canvas(b));
        int at = want.length - w * h * 3, bad = 0;
        System.out.println("size " + w + " x " + h);
        for (int i = 0; i < w * h; i++) { int q = b.getPixel(i % w, i / w); if (Color.red(q) != (want[at + 3 * i] & 255) || Color.green(q) != (want[at + 3 * i + 1] & 255) || Color.blue(q) != (want[at + 3 * i + 2] & 255)) bad++; }
        photo("flat-tablet", 2560, 1600);
        // both looks; the game stands still for them only as long as the picture is taken
        m.pad.dof(true); step(); step(); photo("dof-tablet", 2560, 1600); m.pad.crt(true); photo("both-tablet", 2560, 1600);
        m.pad.dof(false); step(); step();
        photo("tablet-sideways", 2560, 1600); photo("tablet-169", 1920, 1080); photo("tablet-upright", 1600, 2560); photo("small-tablet", 1280, 800); photo("phone-sideways", 2400, 1080); photo("phone-upright", 1080, 2400);
        System.out.println("pictures 1500, different dots " + bad);
        assertEquals(0, bad);
    }
    @Test public void fingers() throws Exception {
        Pad p = m.pad; float r = p.crossR * .7f;
        Object[][] t = {{0f, -1f, Game.UP}, {0f, 1f, Game.DOWN}, {-1f, 0f, Game.LEFT}, {1f, 0f, Game.RIGHT}, {.7f, -.7f, Game.UP | Game.RIGHT}, {-.7f, .7f, Game.DOWN | Game.LEFT}};
        for (Object[] q : t) { finger(MotionEvent.ACTION_DOWN, p.crossX + (Float) q[0] * r, p.crossY + (Float) q[1] * r); assertEquals(q[2], m.game.fingers); }
        // walk right and jump with a second finger, let go of the jump, then of everything
        finger(MotionEvent.ACTION_DOWN, p.crossX + r, p.crossY);
        finger(MotionEvent.ACTION_POINTER_DOWN | 1 << 8, p.crossX + r, p.crossY, p.twoX, p.twoY); assertEquals(Game.RIGHT | Game.TWO, m.game.fingers);
        finger(MotionEvent.ACTION_MOVE, p.crossX - r, p.crossY, p.oneX, p.oneY); assertEquals(Game.LEFT | Game.ONE, m.game.fingers);
        finger(MotionEvent.ACTION_POINTER_UP | 1 << 8, p.crossX - r, p.crossY, p.oneX, p.oneY); assertEquals(Game.LEFT, m.game.fingers);
        finger(MotionEvent.ACTION_UP, p.crossX - r, p.crossY); assertEquals(0, m.game.fingers);
        for (int[] s : new int[][]{{2560, 1600}, {1600, 2560}, {1280, 800}, {800, 1280}, {2400, 1080}, {1080, 2400}, {1024, 600}}) {
            lay(s[0], s[1]);
            for (float[] k : new float[][]{{p.crossX, p.crossY, p.crossR}, {p.oneX, p.oneY, p.buttonR}, {p.twoX, p.twoY, p.buttonR}, {p.pauseX, p.pauseY, p.pauseR}})
                assertTrue(s[0] + "x" + s[1], k[0] - k[2] >= 0 && k[0] + k[2] <= s[0] && k[1] - k[2] >= 0 && k[1] + k[2] <= s[1]);
        }
    }
    /** The two looks: off at first, a tap on a button switches only that one, and both are remembered. */
    @Test public void looks() throws Exception {
        Pad p = m.pad; assertFalse(m.game.crt); assertFalse(m.game.dof);
        for (int[] s : new int[][]{{2560, 1600}, {1600, 2560}, {1920, 1080}, {2400, 1080}, {1080, 2400}, {1024, 600}}) {
            lay(s[0], s[1]);
            assertTrue(p.dofX + p.crtW < p.crtX - p.crtW && p.dofX - p.crtW > s[0] / 4f && p.crtX + p.crtW <= s[0] && p.crtY - p.crtH >= 0 && p.crtY + p.crtH < p.pauseY - p.pauseR);
            boolean a = m.game.crt, b = m.game.dof;
            finger(MotionEvent.ACTION_DOWN, p.crtX, p.crtY); assertEquals(!a, m.game.crt); assertEquals(b, m.game.dof); assertEquals(0, m.game.fingers); finger(MotionEvent.ACTION_UP, p.crtX, p.crtY);
            finger(MotionEvent.ACTION_DOWN, p.dofX, p.crtY); assertEquals(!a, m.game.crt); assertEquals(!b, m.game.dof); assertEquals(0, m.game.fingers); finger(MotionEvent.ACTION_UP, p.dofX, p.crtY);
            finger(MotionEvent.ACTION_DOWN, p.pauseX, p.pauseY); assertEquals(!a, m.game.crt); assertEquals(!b, m.game.dof); finger(MotionEvent.ACTION_UP, p.pauseX, p.pauseY);
        }
        m.pad.crt(false); m.pad.dof(true);
        Main again = Robolectric.buildActivity(Main.class).create().get(); assertFalse(again.game.crt); assertTrue(again.game.dof);
        m.dispatchKeyEvent(new KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_C)); assertTrue(m.game.crt);
        m.dispatchKeyEvent(new KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_B)); assertFalse(m.game.dof);
    }
    @Test public void keysAndPads() throws Exception {
        int[][] k = {{KeyEvent.KEYCODE_DPAD_LEFT, Game.LEFT}, {KeyEvent.KEYCODE_BUTTON_A, Game.TWO}, {KeyEvent.KEYCODE_BUTTON_X, Game.ONE}, {KeyEvent.KEYCODE_SPACE, Game.TWO}};
        for (int[] q : k) { m.dispatchKeyEvent(new KeyEvent(KeyEvent.ACTION_DOWN, q[0])); assertEquals(q[1], m.game.keys); m.dispatchKeyEvent(new KeyEvent(KeyEvent.ACTION_UP, q[0])); assertEquals(0, m.game.keys); }
    }
    /** Away from the app: no picture is made; back again: it goes on where it was. Turning the tablet keeps the game. */
    @Test public void awayAndBack() throws Exception {
        for (int i = 0; i < 200; i++) step();
        c.pause().stop(); int n = m.game.shown; Thread.sleep(300); assertEquals(n, m.game.shown);
        c.start().resume(); for (int i = 0; i < 100; i++) step(); assertTrue(m.game.shown >= n + 100);
        // five seconds away from the main thread do not make it run fast afterwards
        n = m.game.shown; now += 5000000000L; m.game.doFrame(now); Thread.sleep(200); assertTrue(m.game.shown - n <= 3);
        assertFalse(m.isFinishing()); m.onBackPressed(); assertFalse(m.isFinishing()); m.onBackPressed(); assertTrue(m.isFinishing());
    }
    /** Ten seconds at real speed: the sound never runs dry once it has begun, and is as loud as the desktop version's. */
    @Test public void sound() throws Exception {
        m.game.crt = m.game.dof = true;
        for (int i = 0; i < 60; i++) { m.game.keys = Game.ONE; step(); }
        m.game.pause(); Thread.sleep(50); m.game.resume(); begun = System.nanoTime(); heard = silent = 0; loud = 0; slow = true;
        long t = System.nanoTime(); int was = 0; Game.Speaker sp = m.game.speaker;
        for (int i = 0; i < 497; i++) {
            m.game.keys = i % 60 < 3 ? Game.ONE : 0; now += (long) Game.PICTURE; m.game.doFrame(now);
            if (i == 60) was = silent;
            t += (long) Game.PICTURE; long w = t - System.nanoTime(); if (w > 0) Thread.sleep(w / 1000000, (int) (w % 1000000));
        }
        System.out.println("sound: " + heard / 48000.0 + " s played, silence at the start " + was / 48.0 + " ms, later " + (silent - was) / 48.0 + " ms, ran dry " + sp.gaps + " times, mean loudness " + loud / Math.max(1, heard));
        assertEquals(480000, heard, 8000); assertTrue(loud / heard > 300); assertEquals(0, sp.gaps);
    }
    /** Screens of 60, 90 and 120 pictures a second all give 49.7 pictures of the game (50 on a 50 Hz screen). */
    @Test public void speed() throws Exception {
        m.game.crt = m.game.dof = true;
        for (int hz : new int[]{50, 60, 90, 120, 144}) {
            m.game.doFrame(now += 1000000000L / hz); Thread.sleep(50); int n = m.game.shown;
            for (int i = 0; i < hz * 4; i++) { m.game.doFrame(now += 1000000000L / hz); for (int k = 0; m.game.due > 0 && k < 5000; k++) Thread.sleep(0, 200000); }
            Thread.sleep(50); System.out.println(hz + " Hz: " + (m.game.shown - n) / 4.0 + " pictures a second"); assertEquals(hz == 50 ? 200 : 199, m.game.shown - n, 2);
        }
    }
}
