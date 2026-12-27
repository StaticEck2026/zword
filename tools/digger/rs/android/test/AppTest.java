package digger.rock;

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

    /** The tap pattern of the desktop version's --test, given with a finger on start: picture 1500 must be the same. */
    @Test public void samePicture() throws Exception {
        Pad p = m.pad;
        for (int n = 1; n < 1500; n++) {
            if (n % 60 == 0) finger(MotionEvent.ACTION_DOWN, p.pauseX, p.pauseY);
            if (n % 60 == 3) finger(MotionEvent.ACTION_UP, p.pauseX, p.pauseY);
            assertEquals(n % 60 < 3 && n >= 60 ? Game.START : 0, m.game.fingers);
            if (n < 3) m.game.keys = Game.START; else m.game.keys = 0;
            step();
        }
        byte[] want = Files.readAllBytes(Paths.get(System.getProperty("want")));
        int w = m.game.picture.getWidth(), h = m.game.picture.getHeight();
        Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); m.game.paint(new Canvas(b));
        int at = want.length - w * h * 3, bad = 0;
        System.out.println("size " + w + " x " + h);
        for (int i = 0; i < w * h; i++) { int q = b.getPixel(i % w, i / w); if (Color.red(q) != (want[at + 3 * i] & 255) || Color.green(q) != (want[at + 3 * i + 1] & 255) || Color.blue(q) != (want[at + 3 * i + 2] & 255)) bad++; }
        photo("flat-tablet", 2560, 1600); m.pad.crt(true);
        photo("tablet-sideways", 2560, 1600); photo("tablet-169", 1920, 1080); photo("tablet-upright", 1600, 2560); photo("small-tablet", 1280, 800); photo("phone-sideways", 2400, 1080); photo("phone-upright", 1080, 2400);
        System.out.println("pictures " + m.game.shown + ", different dots " + bad);
        assertEquals(0, bad);
    }
    @Test public void fingers() throws Exception {
        Pad p = m.pad; float r = p.crossR * .7f;
        Object[][] t = {{0f, -1f, Game.UP}, {0f, 1f, Game.DOWN}, {-1f, 0f, Game.LEFT}, {1f, 0f, Game.RIGHT}, {.7f, -.7f, Game.UP | Game.RIGHT}, {-.7f, .7f, Game.DOWN | Game.LEFT}};
        for (Object[] q : t) { finger(MotionEvent.ACTION_DOWN, p.crossX + (Float) q[0] * r, p.crossY + (Float) q[1] * r); assertEquals(q[2], m.game.fingers); }
        // walk right and jump with a second finger, let go of the jump, then of everything
        finger(MotionEvent.ACTION_DOWN, p.crossX + r, p.crossY);
        finger(MotionEvent.ACTION_POINTER_DOWN | 1 << 8, p.crossX + r, p.crossY, p.twoX, p.twoY); assertEquals(Game.RIGHT | Game.JUMP, m.game.fingers);
        finger(MotionEvent.ACTION_MOVE, p.crossX - r, p.crossY, p.oneX, p.oneY); assertEquals(Game.LEFT | Game.FIRE, m.game.fingers);
        finger(MotionEvent.ACTION_POINTER_UP | 1 << 8, p.crossX - r, p.crossY, p.oneX, p.oneY); assertEquals(Game.LEFT, m.game.fingers);
        finger(MotionEvent.ACTION_UP, p.crossX - r, p.crossY); assertEquals(0, m.game.fingers);
        for (int[] s : new int[][]{{2560, 1600}, {1600, 2560}, {1280, 800}, {800, 1280}, {2400, 1080}, {1080, 2400}, {1024, 600}}) {
            lay(s[0], s[1]);
            for (float[] k : new float[][]{{p.crossX, p.crossY, p.crossR}, {p.oneX, p.oneY, p.buttonR}, {p.twoX, p.twoY, p.buttonR}, {p.pauseX, p.pauseY, p.pauseR}, {p.teamX, p.teamY, p.teamW}})
                assertTrue(s[0] + "x" + s[1], k[0] - k[2] >= 0 && k[0] + k[2] <= s[0] && k[1] - k[2] >= 0 && k[1] + k[2] <= s[1]);
        }
    }
    /** A tap on a tool of the panel takes it; the corner buttons never lie on the score. */
    @Test public void tools() throws Exception {
        Pad p = m.pad;
        for (int[] s : new int[][]{{2560, 1600}, {1600, 2560}, {1920, 1080}, {1280, 800}, {2400, 1080}, {1080, 2400}}) {
            lay(s[0], s[1]); Rect r = new Rect(); Game.fit(s[0], s[1], 384, 216, false, r);
            for (int k = 0; k < 4; k++) { finger(MotionEvent.ACTION_DOWN, r.left + (155 + 25 * k) * r.width() / 384f, r.top + 12 * r.height() / 216f); assertEquals(k + 1, m.game.taken); assertEquals(0, m.game.fingers); m.game.taken = 0; finger(MotionEvent.ACTION_UP, 5, 5); }
            Game.fit(s[0], s[1], 384, 216, true, r); float low = r.top + r.height() * 45 / 216f;
            assertTrue(s[0] + "x" + s[1], p.crtY + p.crtH <= r.top || p.crtY - p.crtH >= low); assertTrue(p.pauseY - p.pauseR >= low); assertTrue(p.teamX - p.teamW > s[0] / 2f); assertTrue(s[0] + "x" + s[1], p.twoY - p.buttonR > p.pauseY + p.pauseR && Math.hypot(p.oneX - p.twoX, p.oneY - p.twoY) > 2 * p.buttonR);
        }
    }
    /** The television look: off at first, a tap on its button switches it, and it is remembered. */
    @Test public void crt() throws Exception {
        Pad p = m.pad; assertFalse(m.game.crt);
        for (int[] s : new int[][]{{2560, 1600}, {1600, 2560}, {1920, 1080}, {2400, 1080}, {1080, 2400}, {1024, 600}}) {
            lay(s[0], s[1]);
            assertTrue(p.crtX - p.crtW > s[0] / 2f && p.crtX + p.crtW <= s[0] && p.crtY - p.crtH >= 0 && p.crtY + p.crtH < p.pauseY - p.pauseR);
            boolean was = m.game.crt;
            finger(MotionEvent.ACTION_DOWN, p.crtX, p.crtY); assertEquals(!was, m.game.crt); assertEquals(0, m.game.fingers); finger(MotionEvent.ACTION_UP, p.crtX, p.crtY); assertEquals(!was, m.game.crt);
            finger(MotionEvent.ACTION_DOWN, p.pauseX, p.pauseY); assertEquals(!was, m.game.crt); finger(MotionEvent.ACTION_UP, p.pauseX, p.pauseY);
        }
        m.pad.crt(true);
        Main again = Robolectric.buildActivity(Main.class).create().get(); assertTrue(again.game.crt); m.pad.crt(false);
        m.dispatchKeyEvent(new KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_C)); assertTrue(m.game.crt);
        long t = System.nanoTime(); Tube.shade(2560, 1440, 216, 16 / 9.0); System.out.println("shade made in " + (System.nanoTime() - t) / 1000000 + " ms");
    }
    private boolean shows(int x, int y) { Bitmap b = Bitmap.createBitmap(m.pad.getWidth(), m.pad.getHeight(), Bitmap.Config.ARGB_8888); m.pad.draw(new Canvas(b)); return Color.alpha(b.getPixel(x, y)) != 0; }
    private void choose(int x, int y) { Pad p = m.pad; float z = p.board.width() / 168; float a = p.board.left + x * z, b = p.board.top + y * z; finger(MotionEvent.ACTION_DOWN, a, b); finger(MotionEvent.ACTION_UP, a, b); }
    /** The settings: the game waits; stone, basic, off; remembered. */
    @Test public void settings() throws Exception {
        Pad p = m.pad; assertEquals(Pad.STONE, p.touch);
        for (int i = 0; i < 1400; i++) { m.game.keys = i % 60 < 3 ? Game.START : 0; step(); }
        for (int[] s : new int[][]{{2560, 1600}, {1600, 2560}, {1920, 1080}, {2400, 1080}, {1080, 2400}, {1024, 600}}) {
            lay(s[0], s[1]); String at = s[0] + "x" + s[1];
            assertTrue(at, p.setX - p.setW > 0 && p.setX + p.setW < p.crtX - p.crtW && p.board.left >= 0 && p.board.top >= 0 && p.board.right <= s[0] && p.board.bottom <= s[1]);
            boolean tv = m.game.crt;
            finger(MotionEvent.ACTION_DOWN, p.setX, p.crtY); finger(MotionEvent.ACTION_UP, p.setX, p.crtY); assertTrue(at, p.open); assertEquals(tv, m.game.crt);
            Thread.sleep(30); int n = m.game.shown; for (int i = 0; i < 20; i++) { now += (long) Game.PICTURE; m.game.doFrame(now); } Thread.sleep(50); assertEquals(n, m.game.shown);
            choose(80, 45); assertEquals(Pad.BASIC, p.touch); choose(130, 45); assertEquals(Pad.OFF, p.touch); choose(30, 45); assertEquals(Pad.STONE, p.touch);
            choose(30, 78); assertTrue(m.game.crt); choose(80, 78); assertFalse(m.game.crt); assertTrue(p.open); assertEquals(0, m.game.fingers);
            n = m.game.shown; choose(30, 111); assertTrue(m.game.dof); Thread.sleep(60); assertEquals(n + 1, m.game.shown); choose(80, 111); assertFalse(m.game.dof); Thread.sleep(60); assertEquals(n + 2, m.game.shown); assertTrue(p.open);
            choose(30, 147); assertTrue(p.flip); assertTrue(p.open); choose(80, 147); assertFalse(p.flip); assertTrue(p.open); choose(130, 147); assertFalse(p.open); for (int i = 0; i < 5; i++) step(); assertTrue(m.game.shown >= n + 7);
        }
        p.dof(false); assertFalse(Robolectric.buildActivity(Main.class).create().get().game.dof); for (int i = 0; i < 3; i++) step(); photo("dof-off", 2560, 1600);
        m.dispatchKeyEvent(new KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_B)); assertTrue(m.game.dof); for (int i = 0; i < 3; i++) step(); photo("dof-on", 2560, 1600);
        p.open(true); photo("settings-tablet", 2560, 1600); photo("settings-upright", 1080, 2400); m.onBackPressed(); assertFalse(p.open);
        p.touch(Pad.BASIC); photo("basic-tablet", 2560, 1600); assertTrue(shows((int) p.oneX, (int) p.oneY));
        p.touch(Pad.OFF); photo("off-tablet", 2560, 1600); assertFalse(shows((int) p.oneX, (int) p.oneY)); assertTrue(shows((int) p.teamX, (int) p.teamY)); assertFalse(shows((int) p.crossX, (int) p.crossY)); assertTrue(shows((int) p.setX, (int) p.crtY)); assertTrue(shows((int) p.pauseX, (int) p.pauseY));
        finger(MotionEvent.ACTION_DOWN, p.oneX, p.oneY); assertEquals(0, m.game.fingers);
        Main again = Robolectric.buildActivity(Main.class).create().get(); assertEquals(Pad.OFF, again.pad.touch);
        p.touch(Pad.STONE); finger(MotionEvent.ACTION_DOWN, p.oneX, p.oneY); assertEquals(Game.FIRE, m.game.fingers); photo("pressed-tablet", 2560, 1600);
    }
    /** A controller: nothing to touch is shown as long as it is there; a touch brings it back, its buttons hide it again. */
    @Test public void controller() throws Exception {
        Pad p = m.pad; lay(2560, 1600); int x = (int) p.oneX, y = (int) p.oneY;
        assertTrue(shows(x, y)); m.connected(true); assertFalse(shows(x, y)); assertFalse(shows((int) p.crtX, (int) p.crtY)); photo("controller-tablet", 2560, 1600);
        finger(MotionEvent.ACTION_DOWN, 900, 900); finger(MotionEvent.ACTION_UP, 900, 900); assertTrue(shows(x, y)); assertEquals(0, m.game.fingers);
        m.dispatchKeyEvent(new KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_BUTTON_A)); assertFalse(shows(x, y)); assertEquals(Game.JUMP, m.game.keys);
        m.connected(false); assertTrue(shows(x, y)); assertEquals(0, m.game.keys);
        p.open(true); m.connected(true); assertFalse(p.open); assertFalse(shows(x, y)); int n = m.game.shown; step(); assertEquals(n + 1, m.game.shown);
        // the system says so itself when one is plugged in, and a thing that only calls itself a controller is none
        assertFalse(Main.controller(null));
    }
    private void key(int what, int code) { m.dispatchKeyEvent(new KeyEvent(what, code)); }
    /** Flipped: 1 and 2 change places on the controller, and only there; remembered; nothing hangs when one flips while a button is down. */
    @Test public void flipped() throws Exception {
        Pad p = m.pad; assertFalse(p.flip); int D = KeyEvent.ACTION_DOWN, U = KeyEvent.ACTION_UP;
        for (int turn = 0; turn < 2; turn++) {
            boolean f = turn == 1; if (f) { lay(1920, 1080); p.open(true); choose(30, 147); photo("settings-flipped", 1920, 1080); choose(130, 147); assertFalse(p.open); } assertEquals(f, p.flip);
            for (int[] q : new int[][]{{KeyEvent.KEYCODE_BUTTON_A, f ? Game.FIRE : Game.JUMP}, {KeyEvent.KEYCODE_BUTTON_Y, f ? Game.FIRE : Game.JUMP}, {KeyEvent.KEYCODE_BUTTON_B, f ? Game.JUMP : Game.FIRE}, {KeyEvent.KEYCODE_BUTTON_X, f ? Game.JUMP : Game.FIRE}, {KeyEvent.KEYCODE_Z, Game.FIRE}, {KeyEvent.KEYCODE_X, Game.JUMP}, {KeyEvent.KEYCODE_SPACE, Game.JUMP}, {KeyEvent.KEYCODE_DPAD_UP, Game.UP}, {KeyEvent.KEYCODE_DPAD_RIGHT, Game.RIGHT}}) {
                key(D, q[0]); assertEquals(q[1], m.game.keys); key(U, q[0]); assertEquals(0, m.game.keys); }
            p.show(); finger(MotionEvent.ACTION_DOWN, p.oneX, p.oneY); assertEquals(Game.FIRE, m.game.fingers); finger(MotionEvent.ACTION_UP, p.oneX, p.oneY);
        }
        assertTrue(Robolectric.buildActivity(Main.class).create().get().pad.flip);
        key(D, KeyEvent.KEYCODE_BUTTON_A); key(D, KeyEvent.KEYCODE_V); assertFalse(p.flip); key(U, KeyEvent.KEYCODE_BUTTON_A); assertEquals(0, m.game.keys);
        key(D, KeyEvent.KEYCODE_BUTTON_A); assertEquals(Game.JUMP, m.game.keys); key(U, KeyEvent.KEYCODE_BUTTON_A); assertEquals(0, m.game.keys);
        // a controller is there: a touch brings the screen's buttons back, the settings open, the controller's next button closes them and plays on
        m.connected(true); finger(MotionEvent.ACTION_DOWN, 900, 500); finger(MotionEvent.ACTION_UP, 900, 500); finger(MotionEvent.ACTION_DOWN, p.setX, p.crtY); finger(MotionEvent.ACTION_UP, p.setX, p.crtY); assertTrue(p.open);
        choose(30, 147); assertTrue(p.flip); key(D, KeyEvent.KEYCODE_BUTTON_A); assertFalse(p.open); assertEquals(Game.FIRE, m.game.keys); key(U, KeyEvent.KEYCODE_BUTTON_A);
    }
    @Test public void keysAndPads() throws Exception {
        int[][] k = {{KeyEvent.KEYCODE_DPAD_LEFT, Game.LEFT}, {KeyEvent.KEYCODE_BUTTON_A, Game.JUMP}, {KeyEvent.KEYCODE_BUTTON_X, Game.FIRE}, {KeyEvent.KEYCODE_SPACE, Game.JUMP}};
        k = new int[][]{k[0], k[1], k[2], k[3], {KeyEvent.KEYCODE_BUTTON_START, Game.START}, {KeyEvent.KEYCODE_ENTER, Game.START}, {KeyEvent.KEYCODE_BUTTON_SELECT, Game.SELECT}, {KeyEvent.KEYCODE_T, Game.SELECT}};
        finger(MotionEvent.ACTION_DOWN, m.pad.teamX, m.pad.teamY); assertEquals(Game.SELECT, m.game.fingers); finger(MotionEvent.ACTION_UP, m.pad.teamX, m.pad.teamY); assertEquals(0, m.game.fingers);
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
    /** Twelve seconds at real speed: the sound never runs dry once it has begun, and is as loud as the desktop version's. */
    @Test public void sound() throws Exception {
        m.game.crt = true;
        for (int i = 0; i < 1000; i++) { m.game.keys = 0; step(); }
        m.game.pause(); Thread.sleep(50); m.game.resume(); begun = System.nanoTime(); heard = silent = 0; loud = 0; slow = true;
        long t = System.nanoTime(); int was = 0; Game.Speaker sp = m.game.speaker;
        for (int i = 0; i < 600; i++) {
            m.game.keys = i % 60 < 3 ? Game.START : 0; now += (long) Game.PICTURE; m.game.doFrame(now);
            if (i == 60) was = silent;
            t += (long) Game.PICTURE; long w = t - System.nanoTime(); if (w > 0) Thread.sleep(w / 1000000, (int) (w % 1000000));
        }
        System.out.println("sound: " + heard / 48000.0 + " s played, silence at the start " + was / 48.0 + " ms, later " + (silent - was) / 48.0 + " ms, ran dry " + sp.gaps + " times, mean loudness " + loud / Math.max(1, heard));
        assertEquals(576000, heard, 9600); assertTrue(loud / heard > 300); assertEquals(0, sp.gaps);
    }
    /** Screens of 60, 90 and 120 pictures a second all give 50 pictures of the game. */
    @Test public void speed() throws Exception {
        m.game.crt = true;
        for (int hz : new int[]{50, 60, 90, 120, 144}) {
            m.game.doFrame(now += 1000000000L / hz); Thread.sleep(50); int n = m.game.shown;
            for (int i = 0; i < hz * 4; i++) { m.game.doFrame(now += 1000000000L / hz); for (int k = 0; m.game.due > 0 && k < 5000; k++) Thread.sleep(0, 200000); }
            Thread.sleep(50); System.out.println(hz + " Hz: " + (m.game.shown - n) / 4.0 + " pictures a second"); assertEquals(200, m.game.shown - n, 2);
        }
    }
}
