package blades.steel;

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
@Config(sdk = 34, qualifiers = "w960dp-h600dp-land-xhdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@LooperMode(LooperMode.Mode.PAUSED)
public class AppTest {
    static final String OUT = System.getProperty("out");
    long now = 1000000000L;
    ActivityController<Main> c; Main m;
    static float dp(View v) { return v.getResources().getDisplayMetrics().density; }

    void waitFor(int n) throws Exception { for (int i = 0; m.game.shown < n; i++) { assertTrue("stuck at " + m.game.shown, i < 20000); Thread.sleep(0, 200000); } }
    void step() throws Exception { int n = m.game.shown; now += (long) m.game.period; m.game.doFrame(now); waitFor(n + 1); }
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
        int n = d.length / 4, max = 0;
        for (int i = 0; i < 2 * n; i++) { int v = Math.abs((short) (d[2 * i] & 255 | d[2 * i + 1] << 8)); if (v > max) max = v; loud += v; }
        if (slow && tape != null) tape.write(d, 0, d.length);
        heard += n; if (max == 0) silent += n;
        try { Thread.sleep(0, 1); if (slow) { long until = begun + heard * 1000000000L / 48000; long w = until - System.nanoTime(); if (w > 0) Thread.sleep(w / 1000000, (int) (w % 1000000)); } else Thread.sleep(4); } catch (InterruptedException e) { }
    }
    static volatile long begun; static volatile java.io.ByteArrayOutputStream tape;
    @After public void close() { m.game.pause(); slow = false; }
    @Before public void open() throws Exception {
        org.robolectric.shadows.ShadowAudioTrack.addAudioDataListener((t, d, f) -> ear(d));
        org.robolectric.shadows.ShadowChoreographer.setPaused(true);   // the tests move the screen's clock by hand
        c = Robolectric.buildActivity(Main.class); m = c.setup().get(); lay(1920, 1200); waitFor(1); }

    /** The keys of the desktop version, given to the app: picture 2700, in the middle of play, must be the same dot for dot. */
    @Test public void samePicture() throws Exception {
        lay(1704, 1064); m.game.paint(new Canvas(Bitmap.createBitmap(1704, 1064, Bitmap.Config.ARGB_8888)));   // this tells the library how large the screen is
        for (int n = 1; n < 2701; n++) {
            boolean tap = n % 16 < 4; int k = n < 300 ? 0 : n < 420 ? tap ? Game.START : 0 : n < 1500 ? tap ? Game.A : 0 : (n < 2500 ? Game.RIGHT : Game.LEFT) | (tap ? Game.A : 0);
            m.game.keys = k; step();
        }
        byte[] want = Files.readAllBytes(Paths.get(System.getProperty("want")));
        Bitmap b = m.game.whole(); int w = b.getWidth(), h = b.getHeight(), at = want.length - w * h * 3, bad = 0;
        System.out.println("size " + w + " x " + h); assertEquals(426, w); assertEquals(266, h);
        // the reflections are blended by Android here: one step of brightness more or less is its rounding
        int most = 0, soft = 0;
        for (int i = 0; i < w * h; i++) { int q = b.getPixel(i % w, i / w), d = Math.max(Math.abs(Color.red(q) - (want[at + 3 * i] & 255)), Math.max(Math.abs(Color.green(q) - (want[at + 3 * i + 1] & 255)), Math.abs(Color.blue(q) - (want[at + 3 * i + 2] & 255)))); most = Math.max(most, d); if (d > 2) bad++; else if (d > 0) soft++; }
        System.out.println("pictures " + m.game.shown + ", different dots " + bad + ", rounded " + soft + ", most " + most); assertEquals(0, bad); m.game.keys = m.game.keys2 = 0;
        both("flat-tablet", 2560, 1600); m.pad.crt(true); both("tablet-sideways", 2560, 1600); both("tablet-upright", 1600, 2560); both("small-tablet", 1280, 800); both("phone-sideways", 2400, 1080); both("phone-upright", 1080, 2400);
        m.pad.crt(false); both("flat-upright", 1600, 2560); both("flat-phone", 2400, 1080); both("flat-4-3", 2048, 1536); m.pad.open(true); photo("settings-tablet", 2560, 1600); photo("settings-upright", 1080, 2400); m.onBackPressed(); assertFalse(m.pad.open);
        m.pad.touch(Pad.BASIC); photo("basic-tablet", 2560, 1600); m.pad.touch(Pad.ICE); finger(MotionEvent.ACTION_DOWN, m.pad.bX, m.pad.bY); both("pressed-tablet", 1920, 1200);
    }
    /** Every screen is filled: no bars at the sides, dots of whole size, and never less than the game's own picture. */
    @Test public void fills() {
        Rect r = new Rect();
        for (int[] s : new int[][]{{2560, 1600}, {1920, 1200}, {1920, 1080}, {1280, 800}, {2048, 1536}, {2400, 1080}, {2000, 1200}, {2800, 1752}, {2960, 1848}, {1340, 800}, {2304, 1440}, {1024, 600}}) {
            int[] n = Game.fit(s[0], s[1], false, r); System.out.println(s[0] + " x " + s[1] + ": " + n[0] + " x " + n[1] + " dots at " + r);
            assertTrue(r.left <= 0 && r.right >= s[0]); assertTrue(n[0] >= 340 && n[0] <= 640 && n[1] >= 240 && n[1] <= 280); assertEquals(0, r.width() % n[0]); assertEquals(r.width() / n[0], r.height() / n[1]);
            assertTrue(r.top <= s[1] / 20 && r.bottom >= s[1] * 19 / 20);
        }
    }
    /** One picture to tell the library the size, then the photo. */
    private void both(String name, int w, int h) throws Exception { photo(name, w, h); step(); step(); photo(name, w, h); }
    @Test public void fingers() throws Exception {
        Pad p = m.pad; float r = p.crossR * .7f;
        Object[][] t = {{0f, -1f, Game.UP}, {0f, 1f, Game.DOWN}, {-1f, 0f, Game.LEFT}, {1f, 0f, Game.RIGHT}, {.7f, -.7f, Game.UP | Game.RIGHT}, {-.7f, .7f, Game.DOWN | Game.LEFT}};
        for (Object[] q : t) { finger(MotionEvent.ACTION_DOWN, p.crossX + (Float) q[0] * r, p.crossY + (Float) q[1] * r); assertEquals(q[2], m.game.fingers); }
        finger(MotionEvent.ACTION_DOWN, p.crossX + r, p.crossY);
        finger(MotionEvent.ACTION_POINTER_DOWN | 1 << 8, p.crossX + r, p.crossY, p.aX, p.aY); assertEquals(Game.RIGHT | Game.A, m.game.fingers);
        finger(MotionEvent.ACTION_MOVE, p.crossX - r, p.crossY, p.bX, p.bY); assertEquals(Game.LEFT | Game.B, m.game.fingers);
        finger(MotionEvent.ACTION_MOVE, p.crossX - r, p.crossY, p.aX, p.aY); assertEquals(Game.LEFT | Game.A, m.game.fingers);
        finger(MotionEvent.ACTION_POINTER_UP | 1 << 8, p.crossX - r, p.crossY, p.aX, p.aY); assertEquals(Game.LEFT, m.game.fingers);
        finger(MotionEvent.ACTION_UP, p.crossX - r, p.crossY); assertEquals(0, m.game.fingers);
        finger(MotionEvent.ACTION_DOWN, p.pauseX, p.pauseY); assertEquals(Game.START, m.game.fingers); finger(MotionEvent.ACTION_UP, p.pauseX, p.pauseY);
        for (int[] s : new int[][]{{2560, 1600}, {1600, 2560}, {1920, 1080}, {1280, 800}, {800, 1280}, {2400, 1080}, {1080, 2400}, {1024, 600}}) {
            lay(s[0], s[1]); String at = s[0] + "x" + s[1]; float[][] all = {{p.crossX, p.crossY, p.crossR}, {p.aX, p.aY, p.buttonR}, {p.bX, p.bY, p.buttonR}, {p.pauseX, p.pauseY, p.pauseR}};
            for (float[] k : all) assertTrue(at, k[0] - k[2] >= 0 && k[0] + k[2] <= s[0] && k[1] - k[2] >= 0 && k[1] + k[2] <= s[1]);
            for (int i = 0; i < 4; i++) for (int j = 0; j < i; j++) assertTrue(at + " " + i + " on " + j, Math.hypot(all[i][0] - all[j][0], all[i][1] - all[j][1]) >= (all[i][2] + all[j][2]) * .96);
            assertTrue(at, p.pauseY - p.pauseR > p.crtY + p.crtH || p.pauseX + p.pauseR < p.setX - p.setW); if (s[1] >= 1080) assertTrue(at, p.pauseY > p.crtY + p.crtH);
        }
    }
    /** Any way a thumb points is told to the skater; close to the eight main ways it is exactly those. */
    @Test public void aim() throws Exception {
        assertEquals(1, Game.aim(1, 0)); assertEquals(1, Game.aim(1, .08)); assertEquals(1 + 16, Game.aim(1, 1)); assertEquals(1 + 32, Game.aim(0, 1)); assertEquals(1 + 64, Game.aim(-1, 0)); assertEquals(1 + 96, Game.aim(0, -1)); assertEquals(1 + 112, Game.aim(1, -1));
        int was = 1; for (int d = 0; d <= 360; d++) { int a = Game.aim(Math.cos(Math.toRadians(d)), Math.sin(Math.toRadians(d))); int s = a - was & 127; assertTrue(d + ": " + s, s <= 1); was = a; }
        Pad p = m.pad; float r = p.crossR * .7f; double w = Math.toRadians(22.5);
        finger(MotionEvent.ACTION_DOWN, p.crossX + (float) Math.cos(w) * r, p.crossY + (float) Math.sin(w) * r); assertEquals(9, m.game.fingerAim, 1); assertTrue((m.game.fingers & Game.RIGHT) != 0); finger(MotionEvent.ACTION_UP, p.crossX, p.crossY);
        // in the match he skates that way: up to play, then the thumb a little below the right
        for (int n = 1; n < 2420; n++) { m.game.keys = n < 300 ? 0 : n < 420 ? n % 16 < 4 ? Game.START : 0 : n < 1500 ? n % 16 < 4 ? Game.A : 0 : 0; step(); }
        finger(MotionEvent.ACTION_DOWN, p.crossX + (float) Math.cos(w) * r, p.crossY + (float) Math.sin(w) * r); for (int i = 0; i < 40; i++) step();
        photo("aim", 1920, 1200);
    }
    /** The television look: off at first, a tap on its button switches it, and it is remembered. */
    @Test public void crt() throws Exception {
        Pad p = m.pad; assertFalse(m.game.crt);
        for (int[] s : new int[][]{{2560, 1600}, {1600, 2560}, {1920, 1080}, {2400, 1080}, {1080, 2400}, {1024, 600}}) {
            lay(s[0], s[1]);
            assertTrue(p.crtX - p.crtW > s[0] / 2f && p.crtX + p.crtW <= s[0] && p.crtY - p.crtH >= 0 && (p.crtY + p.crtH < p.pauseY - p.pauseR || p.pauseX + p.pauseR < p.setX - p.setW));
            boolean was = m.game.crt;
            finger(MotionEvent.ACTION_DOWN, p.crtX, p.crtY); assertEquals(!was, m.game.crt); assertEquals(0, m.game.fingers); finger(MotionEvent.ACTION_UP, p.crtX, p.crtY); assertEquals(!was, m.game.crt);
        }
        m.pad.crt(true);
        Main again = Robolectric.buildActivity(Main.class).create().get(); assertTrue(again.game.crt); m.pad.crt(false);
        m.dispatchKeyEvent(new KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_T)); assertTrue(m.game.crt);
    }
    private boolean shows(int x, int y) { Bitmap b = Bitmap.createBitmap(m.pad.getWidth(), m.pad.getHeight(), Bitmap.Config.ARGB_8888); m.pad.draw(new Canvas(b)); return Color.alpha(b.getPixel(x, y)) != 0; }
    private void choose(int x, int y) { Pad p = m.pad; float z = p.board.width() / 176; float a = p.board.left + x * z, b = p.board.top + y * z; finger(MotionEvent.ACTION_DOWN, a, b); finger(MotionEvent.ACTION_UP, a, b); }
    /** The settings: the game waits; ice, basic, off; rink; remembered. */
    @Test public void settings() throws Exception {
        Pad p = m.pad; assertEquals(Pad.ICE, p.touch); assertTrue(m.game.fast());
        for (int i = 0; i < 100; i++) step();
        for (int[] s : new int[][]{{2560, 1600}, {1600, 2560}, {1920, 1080}, {2400, 1080}, {1080, 2400}, {1024, 600}}) {
            lay(s[0], s[1]); String at = s[0] + "x" + s[1];
            assertTrue(at, p.setX - p.setW > 0 && p.setX + p.setW < p.crtX - p.crtW && p.board.left >= 0 && p.board.top >= 0 && p.board.right <= s[0] && p.board.bottom <= s[1]);
            finger(MotionEvent.ACTION_DOWN, p.setX, p.crtY); finger(MotionEvent.ACTION_UP, p.setX, p.crtY); assertTrue(at, p.open);
            Thread.sleep(30); int n = m.game.shown; for (int i = 0; i < 20; i++) { now += (long) m.game.period; m.game.doFrame(now); } Thread.sleep(50); assertEquals(n, m.game.shown);
            choose(85, 45); assertEquals(Pad.BASIC, p.touch); choose(135, 45); assertEquals(Pad.OFF, p.touch); choose(30, 45); assertEquals(Pad.ICE, p.touch);
            choose(30, 79); assertTrue(m.game.crt); choose(85, 79); assertFalse(m.game.crt); assertTrue(p.open); assertEquals(0, m.game.fingers);
            choose(85, 113); assertFalse(m.game.fast()); choose(30, 113); assertTrue(m.game.fast()); Thread.sleep(60); assertEquals(n, m.game.shown); assertTrue(p.open);
            choose(30, 147); assertTrue(p.flip); choose(85, 147); assertFalse(p.flip); assertTrue(p.open); choose(135, 147); assertFalse(p.open); for (int i = 0; i < 5; i++) step(); assertTrue(m.game.shown >= n + 5);
        }
        p.speed(false); assertFalse(Robolectric.buildActivity(Main.class).create().get().game.fast()); p.speed(true);
        p.touch(Pad.OFF); assertFalse(shows((int) p.bX, (int) p.bY)); assertFalse(shows((int) p.crossX, (int) p.crossY)); assertTrue(shows((int) p.setX, (int) p.crtY)); assertTrue(shows((int) p.pauseX, (int) p.pauseY));
        finger(MotionEvent.ACTION_DOWN, p.bX, p.bY); assertEquals(0, m.game.fingers);
        assertEquals(Pad.OFF, Robolectric.buildActivity(Main.class).create().get().pad.touch);
    }
    /** A controller: nothing to touch is shown as long as it is there; a touch brings it back, its buttons hide it again. */
    @Test public void controller() throws Exception {
        Pad p = m.pad; lay(2560, 1600); int x = (int) p.bX, y = (int) p.bY;
        assertTrue(shows(x, y)); m.connected(true); assertFalse(shows(x, y)); assertFalse(shows((int) p.crtX, (int) p.crtY));
        finger(MotionEvent.ACTION_DOWN, 900, 900); finger(MotionEvent.ACTION_UP, 900, 900); assertTrue(shows(x, y)); assertEquals(0, m.game.fingers);
        key(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_BUTTON_A); assertFalse(shows(x, y)); assertEquals(Game.A, m.game.keys);
        m.connected(false); assertTrue(shows(x, y)); assertEquals(0, m.game.keys);
        p.open(true); m.connected(true); assertFalse(p.open); int n = m.game.shown; step(); assertEquals(n + 1, m.game.shown);
        assertFalse(Main.controller(null));
    }
    private void from(int device, int what, int code) { m.dispatchKeyEvent(new KeyEvent(0, 0, what, code, 0, 0, device, 0, 0, InputDevice.SOURCE_GAMEPAD)); }
    /** Two controllers are two players: whoever presses first plays the first team. */
    @Test public void twoPlayers() throws Exception {
        int D = KeyEvent.ACTION_DOWN, U = KeyEvent.ACTION_UP;
        from(7, D, KeyEvent.KEYCODE_BUTTON_A); assertEquals(Game.A, m.game.keys); from(4, D, KeyEvent.KEYCODE_BUTTON_B); assertEquals(Game.B, m.game.keys2); assertEquals(Game.A, m.game.keys);
        from(7, U, KeyEvent.KEYCODE_BUTTON_A); assertEquals(0, m.game.keys); assertEquals(Game.B, m.game.keys2); from(4, U, KeyEvent.KEYCODE_BUTTON_B); assertEquals(0, m.game.keys2);
        m.onInputDeviceRemoved(7); from(9, D, KeyEvent.KEYCODE_BUTTON_START); assertEquals(Game.START, m.game.keys); from(9, U, KeyEvent.KEYCODE_BUTTON_START);
    }
    private void key(int what, int code) { m.dispatchKeyEvent(new KeyEvent(what, code)); }
    /** Flipped: 1 and 2 change places on the controller, and only there; remembered; nothing hangs when one flips while a button is down. */
    @Test public void flipped() throws Exception {
        Pad p = m.pad; assertFalse(p.flip); int D = KeyEvent.ACTION_DOWN, U = KeyEvent.ACTION_UP;
        for (int turn = 0; turn < 2; turn++) {
            boolean f = turn == 1; if (f) { lay(1920, 1080); p.open(true); choose(30, 147); photo("settings-flipped", 1920, 1080); choose(135, 147); assertFalse(p.open); } assertEquals(f, p.flip);
            for (int[] q : new int[][]{{KeyEvent.KEYCODE_BUTTON_A, f ? Game.B : Game.A}, {KeyEvent.KEYCODE_BUTTON_B, f ? Game.A : Game.B}, {KeyEvent.KEYCODE_BUTTON_X, f ? Game.A : Game.B}, {KeyEvent.KEYCODE_BUTTON_START, Game.START}, {KeyEvent.KEYCODE_BUTTON_SELECT, Game.SELECT}, {KeyEvent.KEYCODE_Z, Game.B}, {KeyEvent.KEYCODE_X, Game.A}, {KeyEvent.KEYCODE_SPACE, Game.A}, {KeyEvent.KEYCODE_DPAD_UP, Game.UP}, {KeyEvent.KEYCODE_DPAD_RIGHT, Game.RIGHT}}) {
                key(D, q[0]); assertEquals(q[1], m.game.keys); key(U, q[0]); assertEquals(0, m.game.keys); }
            p.show(); finger(MotionEvent.ACTION_DOWN, p.bX, p.bY); assertEquals(Game.B, m.game.fingers); finger(MotionEvent.ACTION_UP, p.bX, p.bY);
        }
        assertTrue(Robolectric.buildActivity(Main.class).create().get().pad.flip);
        key(D, KeyEvent.KEYCODE_BUTTON_A); key(D, KeyEvent.KEYCODE_V); assertFalse(p.flip); key(U, KeyEvent.KEYCODE_BUTTON_A); assertEquals(0, m.game.keys);
        key(D, KeyEvent.KEYCODE_BUTTON_A); assertEquals(Game.A, m.game.keys); key(U, KeyEvent.KEYCODE_BUTTON_A); assertEquals(0, m.game.keys);
        // a controller is there: a touch brings the screen's buttons back, the settings open, the controller's next button closes them and plays on
        m.connected(true); finger(MotionEvent.ACTION_DOWN, 900, 500); finger(MotionEvent.ACTION_UP, 900, 500); finger(MotionEvent.ACTION_DOWN, p.setX, p.crtY); finger(MotionEvent.ACTION_UP, p.setX, p.crtY); assertTrue(p.open);
        choose(30, 147); assertTrue(p.flip); key(D, KeyEvent.KEYCODE_BUTTON_A); assertFalse(p.open); assertEquals(Game.B, m.game.keys); key(U, KeyEvent.KEYCODE_BUTTON_A);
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
        m.game.pause(); Thread.sleep(50); m.game.resume(); begun = System.nanoTime(); heard = silent = 0; loud = 0; tape = new java.io.ByteArrayOutputStream(); slow = true;
        m.game.keys = 0; long t = System.nanoTime(); int was = 0; Game.Speaker sp = m.game.speaker;
        for (int i = 0; i < 600; i++) {
            m.game.keys = i % 60 < 3 ? Game.START : 0; now += (long) m.game.period; m.game.doFrame(now);
            if (i == 60) was = silent;
            t += (long) m.game.period; long w = t - System.nanoTime(); if (w > 0) Thread.sleep(w / 1000000, (int) (w % 1000000));
        }
        Files.write(Paths.get(OUT + "/sound.raw"), tape.toByteArray());
        System.out.println("sound: " + heard / 48000.0 + " s played, silence at the start " + was / 48.0 + " ms, later " + (silent - was) / 48.0 + " ms, ran dry " + sp.gaps + " times, mean loudness " + loud / Math.max(1, heard));
        byte[] d = tape.toByteArray(); long worst = 0;   // no level that stands still: over any second the waves are as often above as below
        for (int a = 0; a + 192000 <= d.length; a += 96000) { long sum = 0; for (int i = a; i < a + 192000; i += 4) sum += (short) (d[i] & 255 | d[i + 1] << 8); worst = Math.max(worst, Math.abs(sum / 48000)); }
        System.out.println("sound: standing level at most " + worst); assertTrue(worst < 400);
        assertEquals(480000, heard, 9600); assertTrue(loud / heard > 300 && loud / heard < 5000); assertEquals(0, sp.gaps);
    }
    /** Screens of 60, 90 and 120 pictures a second all give 60.1 pictures, or 50 if one wants those of the game. */
    @Test public void speed() throws Exception {
        m.game.crt = true;
        for (boolean fast : new boolean[]{true, false}) for (int hz : new int[]{50, 60, 90, 120, 144}) {
            m.pad.speed(fast);
            m.game.doFrame(now += 1000000000L / hz); Thread.sleep(50); int n = m.game.shown;
            for (int i = 0; i < hz * 4; i++) { m.game.doFrame(now += 1000000000L / hz); for (int k = 0; m.game.due > 0 && k < 5000; k++) Thread.sleep(0, 200000); }
            Thread.sleep(50); System.out.println(hz + " Hz: " + (m.game.shown - n) / 4.0 + " pictures a second"); assertEquals(fast ? 240 : 200, m.game.shown - n, 2);
        }
    }
    /** On every kind of screen the time shown goes on by the same step with each picture of the screen, also when Android's clock trembles a little. */
    @Test public void flow() throws Exception {
        java.util.Random r = new java.util.Random(5);
        for (int hz : new int[]{60, 90, 120, 144}) {
            m.game.hz = hz; m.game.pace();
            double least = 9, most = -9, was = 0; float drawn = 0; double cam = 0; int n0 = 0;
            for (int i = 0; i < hz * 2; i++) {
                now += 1000000000L / hz; m.game.doFrame(now + (long) (r.nextGaussian() * 1e5)); for (int k = 0; m.game.due > 0 && k < 5000; k++) Thread.sleep(0, 200000);
                Thread.sleep(12); double t = m.game.shown + m.game.between; if (i > 20) { least = Math.min(least, t - was); most = Math.max(most, t - was); } was = t;
            }
            System.out.println("sound " + hz + " Hz: each picture goes on by " + least + " to " + most + " of a step"); assertEquals(60.0 / hz, least, .002); assertEquals(60.0 / hz, most, .002);
        }
    }
}
