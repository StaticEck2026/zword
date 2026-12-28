package blades.steel;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Rect;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.os.Build;
import android.view.Choreographer;
import android.view.SurfaceHolder;
import android.view.SurfaceView;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.ShortBuffer;

/** Shows the pictures and plays the sound of the game, which runs in the Rust library on a thread of its own. */
public class Game extends SurfaceView implements SurfaceHolder.Callback, Choreographer.FrameCallback {
    static final int UP = 1, DOWN = 2, LEFT = 4, RIGHT = 8, B = 16, A = 32, START = 64, SELECT = 128;
    static final int ROOM = 4096;
    /** ground and front, both a little larger than the screen; the score; the sheet with all figures (layers.rs) */
    static final int SHEET = 640, PARTS = 648 * 290 * 2 + 640 * 24 + SHEET * 360;
    /** One picture takes this many nanoseconds: 60 a second, the speed the game was made for; or the 50 of European televisions, on which everything went a sixth slower. */
    static final double FAST = 1e9 / 60.0988, SLOW = 1e9 / 50.007;
    volatile double period = FAST;
    boolean fast() { return period == FAST; }
    /** The picture is made as wide and as high as the screen allows with dots of whole size. */
    static final int WIDE = 640, TALL = 280, LEAST = 240;
    /** What both sides tell each other: see lib.rs. */
    static final int ACROSS = 0, DOWNWARD = 1, DRAWN = 2, PADS = 3, NEXT = 4;

    volatile int keys, stick, fingers;
    /** the second player's */
    volatile int keys2, stick2;
    /** the finer way of thumb, stick and second stick: 1 to 128 clockwise from the right, 0: none */
    volatile int fingerAim, stickAim, stick2Aim;
    /** near one of the eight main ways it is exactly that one, so that straight ahead stays easy */
    static int aim(double x, double y) {
        double w = Math.toDegrees(Math.atan2(y, x)) / 45, main = Math.rint(w), d = w - main, a = Math.abs(d);
        d = a < .15 ? 0 : Math.signum(d) * (a - .15) / .35 * .5;
        return 1 + ((int) Math.rint((main + d) * 16) & 127);
    }
    /** the look of an old television */
    volatile boolean crt;
    /** the game waits while one looks at the settings */
    private boolean still, again;
    private final Tube tube = new Tube();
    private final Object lock = new Object();
    private final ByteBuffer dots = ByteBuffer.allocateDirect(PARTS * 4).order(ByteOrder.nativeOrder());
    private final ShortBuffer samples = ByteBuffer.allocateDirect(ROOM * 2).order(ByteOrder.nativeOrder()).asShortBuffer();
    private final java.nio.IntBuffer wish = ByteBuffer.allocateDirect(32).order(ByteOrder.nativeOrder()).asIntBuffer();
    /** where the parts belong: see lib.rs */
    private final java.nio.IntBuffer list = ByteBuffer.allocateDirect(4096).order(ByteOrder.nativeOrder()).asIntBuffer();
    final int[] at = new int[1024];
    /** the parts of the last picture and of the one before, which may still be on its way to the screen */
    private final Bitmap[][] parts = new Bitmap[2][4];
    private int turn, read = -1;
    private boolean apart;
    Bitmap picture = Bitmap.createBitmap(LEAST, LEAST, Bitmap.Config.ARGB_8888);
    private final Paint sharp = new Paint();
    private final Rect place = new Rect();
    private boolean running, surface, started;
    private int frames;
    volatile int shown;      // pictures so far
    int due;
    private double owed;
    private long last;
    /** The screen's own pace: each of its pictures is `num` / `den` of the game's, if that is a simple number; den 0: it is not. */
    int num, den, count;
    private double screen;
    /** pictures a second of the screen */
    double hz;
    /** how far between the picture before (0) and this one (1) */
    float between = 1;
    /** the screen has begun a new picture */
    private boolean beat;
    /** 60 pictures of a 120 Hz screen: 1 of 2; 90 Hz: 2 of 3; 144 Hz: 5 of 12 */
    private void measure() {
        android.view.Display d = getDisplay();
        if (d != null) hz = d.getRefreshRate();
        screen = hz > 20 ? 1e9 / hz : 0; den = 0;
        double part = screen / period;
        if (screen > 0) for (int s = 1; s <= 12 && den == 0; s++) { double v = part * s; if (Math.round(v) > 0 && Math.abs(v - Math.round(v)) < .006 * v) { den = s; num = (int) Math.round(v); } }
        count = 0; owed = 0;
    }
    private final int rate;
    Speaker speaker;

    native void play(ByteBuffer dots, ShortBuffer samples, java.nio.IntBuffer wish, java.nio.IntBuffer list, int room, int rate, boolean blueFirst);

    /** What can be chosen on the board with the settings: left, top, width; all 17 high. 1 to 3 touch controls of ice, basic, off; 4, 5 television look on, off; 6, 7 60 or 50 pictures a second; 8, 9 the controller's A and B flipped, not flipped; 10 done. */
    static final int[][] CHOICES = {{12, 37, 48}, {64, 37, 48}, {116, 37, 48}, {12, 71, 48}, {64, 71, 48}, {12, 105, 48}, {64, 105, 48}, {12, 139, 48}, {64, 139, 48}, {116, 139, 48}};
    static int choice(int x, int y) {
        for (int i = 0; i < CHOICES.length; i++) { int[] c = CHOICES[i]; if (x >= c[0] - 1 && x < c[0] + c[2] + 2 && y >= c[1] - 2 && y < c[1] + 20) return i + 1; }
        return 0;
    }
    private static Bitmap[] buttons;
    /** The pictures of everything one can touch (art/ui.py). */
    static synchronized Bitmap[] buttons(Context c) {
        if (buttons == null) try (java.io.DataInputStream f = new java.io.DataInputStream(new java.io.BufferedInputStream(c.getAssets().open("ui.dat"), 65536))) {
            Bitmap[] all = new Bitmap[f.readInt()];
            for (int i = 0; i < all.length; i++) {
                int w = f.readInt(), h = f.readInt();
                int[] colours = new int[w * h];
                for (int k = 0; k < colours.length; k++) colours[k] = f.readInt();
                all[i] = Bitmap.createBitmap(colours, w, h, Bitmap.Config.ARGB_8888);
            }
            buttons = all;
        } catch (java.io.IOException e) { throw new IllegalStateException(e); }
        return buttons;
    }

    public Game(Context c) {
        super(c);
        sharp.setFilterBitmap(false);
        sharp.setAntiAlias(false);
        int r = AudioTrack.getNativeOutputSampleRate(AudioManager.STREAM_MUSIC);
        rate = r >= 22050 && r <= 96000 ? r : 48000;
        getHolder().addCallback(this);
    }

    /** How this device keeps a picture's colours in memory: Android says red first, but asking is safer. */
    private static boolean blueFirst() {
        Bitmap b = Bitmap.createBitmap(1, 1, Bitmap.Config.ARGB_8888);
        b.setPixel(0, 0, Color.RED);
        ByteBuffer q = ByteBuffer.allocate(4);
        b.copyPixelsToBuffer(q);
        return q.get(0) == 0;
    }

    /** How many dots wide and high, and where they go: every dot as large as the next, and the screen as full as that allows. */
    static int[] fit(int w, int h, boolean crt, Rect to) {
        float z = Math.min(h / (float) LEAST, w / (w >= h ? 340f : 256f));
        if (z >= 1) z = (float) Math.floor(z);
        int pw = Math.min(WIDE, (int) Math.ceil(w / z)), ph = Math.min(TALL, (int) Math.ceil(h / z));
        // what is less than a dot goes over the edge of the screen
        int x = (int) Math.floor((w - pw * z) / 2), y = w >= h ? (int) Math.floor((h - ph * z) / 2) : Math.min((int) ((h - ph * z) / 2), h / 12);
        if (crt) { x = Math.max(0, x); y = Math.max(0, y); }
        to.set(x, y, crt ? Math.min(w, x + (int) (pw * z)) : x + (int) (pw * z), crt ? Math.min(h, y + (int) (ph * z)) : y + (int) (ph * z));
        return new int[]{pw, ph};
    }

    void still(boolean on) { synchronized (lock) { still = on; due = 0; owed = 0; fingers = 0; } }
    /** Shows the same picture once more, with another look. */
    void again() { synchronized (lock) { again = true; lock.notifyAll(); } }

    /** One more picture although the game waits, so that one sees what has been chosen. */
    void next() { synchronized (lock) { if (still && due == 0) { due = 1; lock.notifyAll(); } } }

    void resume() {
        synchronized (lock) {
            running = true; due = 0; owed = 0; last = 0;
            speaker = new Speaker(rate);
            speaker.start();
            lock.notifyAll();
        }
        Choreographer.getInstance().removeFrameCallback(this);
        Choreographer.getInstance().postFrameCallback(this);
        if (!started) {
            started = true;
            new Thread(null, new Runnable() {
                @Override public void run() {
                    System.loadLibrary("blades");
                    try { android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_DISPLAY); } catch (RuntimeException e) { /* as it is */ }
                    size(getWidth(), getHeight());
                    play(dots, samples, wish, list, ROOM, rate, blueFirst());
                }
            }, "game", 64 << 20).start();
        }
    }
    void pause() {
        Choreographer.getInstance().removeFrameCallback(this);
        synchronized (lock) { running = false; keys = stick = fingers = keys2 = stick2 = 0; if (speaker != null) speaker.end(); speaker = null; }
    }

    /** Called once for every picture of the screen, which may show 60, 90 or 120 per second. */
    @Override public void doFrame(long now) {
        Choreographer.getInstance().postFrameCallback(this);
        synchronized (lock) {
            double d = now - last;
            last = now;
            if (still) return;
            double one = period;
            if (frames++ % 240 == 0) measure();
            if (d > 2e8) d = one;                       // the first one, or after a break
            double k = screen > 0 ? Math.rint(d / screen) : 0;
            if (den > 0 && k > 0 && Math.abs(d - k * screen) < .12 * screen) {
                // whole pictures of the screen: counted, so that every step is exactly as long as the next
                count += (int) k * num;
                while (count >= den) { count -= den; due++; }
                between = (count + 1f) / den;
                owed = 0;
            } else {
                if (Math.abs(d - one) < 1.2e6) d = one; // a screen with the same pace: exactly one each
                owed += d;
                while (owed >= one * .98) { owed -= one; due++; }
                between = d == one ? 1 : (float) Math.max(0, Math.min(1, owed / one + .1));
            }
            beat = true;
            if (due > 3) due = 3;
            lock.notifyAll();
        }
    }

    /** The library calls this when a picture and its sound are ready. Waits until it is time for the next one and gives the buttons held then. */
    int show(int what) {
        int n = what & 0xffff;
        shown++;
        Speaker s;
        boolean draw;
        read = -1;
        synchronized (lock) { s = speaker; draw = surface && due < 2; beat = false; }
        if (s != null) s.add(samples, n);
        if (draw) draw();
        int b;
        // until it is time for the next one, every picture of the screen shows the parts a little further on
        while (true) {
            synchronized (lock) {
                while ((!running || due == 0) && !again && !(beat && running && list.get(0) != 0)) { try { lock.wait(); } catch (InterruptedException e) { /* keep waiting */ } }
                if (running && due > 0 && !again) break;
                again = false; beat = false;
                draw = surface;
            }
            if (draw) draw();
        }
        synchronized (lock) {
            due--;
            int way = UP | DOWN | LEFT | RIGHT;
            b = both(keys | stick | fingers) | both(keys2 | stick2) << 8
                | ((keys & way) != 0 ? 0 : (stick & way) != 0 ? stickAim : (fingers & way) != 0 ? fingerAim : 0) << 16 | ((keys2 & way) != 0 ? 0 : (stick2 & way) != 0 ? stick2Aim : 0) << 24;
            s = speaker;
        }
        wish.put(PADS, b);
        wish.put(NEXT, s == null ? rate / 60 : s.wanted(period));
        return 0;
    }
    /** Up and down at once, or left and right, a real pad cannot give. */
    private static int both(int b) {
        if ((b & (UP | DOWN)) == (UP | DOWN)) b &= ~(UP | DOWN);
        if ((b & (LEFT | RIGHT)) == (LEFT | RIGHT)) b &= ~(LEFT | RIGHT);
        return b;
    }

    private void size(int w, int h) { if (w < 8 || h < 8) { w = 1920; h = 1200; } int[] n = fit(w, h, crt, place); wish.put(ACROSS, n[0]); wish.put(DOWNWARD, n[1]); }
    void paint(Canvas c) {
        int drawn = wish.get(DRAWN), w = drawn & 0xffff, h = drawn >> 16;
        size(c.getWidth(), c.getHeight());   // from the next picture on it has this size
        c.drawColor(Color.BLACK);
        if (w < 1 || h < 1) return;
        load(w, h);
        if (crt) { if (apart) { fresh(w, h); compose(new Canvas(picture), 0, 0, 1, 1); } tube.draw(c, picture, place); }
        else if (apart) { c.save(); c.clipRect(place); compose(c, place.left, place.top, place.width() / (float) w, between); c.restore(); }
        else c.drawBitmap(picture, null, place, sharp);
    }
    /** The picture in one piece, one dot for one: for the television and the tests. */
    Bitmap whole() { int d = wish.get(DRAWN); load(d & 0xffff, d >> 16); if (apart) { fresh(d & 0xffff, d >> 16); compose(new Canvas(picture), 0, 0, 1, 1); } return picture; }
    private void fresh(int w, int h) { if (picture.getWidth() != w || picture.getHeight() != h) picture = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); }
    /** Takes over what the library has drawn, once for each picture. */
    private void load(int w, int h) {
        if (read == shown) return;
        read = shown;
        list.position(0); list.get(at);
        apart = at[0] != 0;
        if (!apart) { fresh(w, h); dots.position(0); picture.copyPixelsFromBuffer(dots); return; }
        turn ^= 1;
        int from = 0;
        int[][] sizes = {{at[1], at[2]}, {at[1], at[2]}, {w, at[9]}, {SHEET, at[10]}};
        for (int i = 0; i < 4; i++) {
            int pw = sizes[i][0], ph = sizes[i][1], room = i == 3 ? Math.min(360, (ph + 59) / 60 * 60) : ph;
            Bitmap b = parts[turn][i];
            if (b == null || b.getWidth() != pw || b.getHeight() < room || i < 3 && b.getHeight() != room) { b = parts[turn][i] = Bitmap.createBitmap(pw, room, Bitmap.Config.ARGB_8888); }
            dots.position(from * 4); b.copyPixelsFromBuffer(dots);
            from += pw * ph;
        }
        dots.position(0);
    }
    private static int near(float v) { return (int) Math.floor(v + .5f); }
    private final Rect cut = new Rect(), to = new Rect();
    /** Puts the parts together at a moment between the picture before and this one; the same sums as in layers.rs. */
    private void compose(Canvas c, int left, int top, float z, float a) {
        Bitmap[] p = parts[turn];
        float k = 1 / 1024f, cx = (at[5] + (at[7] - at[5]) * a) * k, cy = (at[6] + (at[8] - at[6]) * a) * k;
        int gx = left + near((at[3] - cx) * z), gy = top + near((at[4] - cy) * z), gw = Math.round(at[1] * z), gh = Math.round(at[2] * z);
        to.set(gx, gy, gx + gw, gy + gh); c.drawBitmap(p[0], null, to, sharp);
        for (int i = 0; i < at[11]; i++) {
            int q = 16 + i * 8, w = at[q + 2], h = at[q + 3];
            int x = gx + near(((at[q + 4] + (at[q + 6] - at[q + 4]) * a) * k - at[3]) * z), y = gy + near(((at[q + 5] + (at[q + 7] - at[q + 5]) * a) * k - at[4]) * z);
            cut.set(at[q], at[q + 1], at[q] + w, at[q + 1] + h); to.set(x, y, x + Math.round(w * z), y + Math.round(h * z)); c.drawBitmap(p[3], cut, to, sharp);
        }
        to.set(gx, gy, gx + gw, gy + gh); c.drawBitmap(p[1], null, to, sharp);
        to.set(left, top, left + Math.round(p[2].getWidth() * z), top + Math.round(p[2].getHeight() * z)); c.drawBitmap(p[2], null, to, sharp);
    }
    private void draw() {
        SurfaceHolder h = getHolder();
        Canvas c = null;
        try {
            c = Build.VERSION.SDK_INT >= 26 ? h.lockHardwareCanvas() : h.lockCanvas();
            if (c == null) return;
            paint(c);
        } catch (IllegalStateException e) {
            // the surface has just gone
        } finally {
            if (c != null) try { h.unlockCanvasAndPost(c); } catch (IllegalStateException e) { /* gone as well */ }
        }
    }

    @Override public void surfaceCreated(SurfaceHolder h) {
        // the screen is asked for as many pictures a second as it can show: everything on the ice moves with each of them
        pace();
        synchronized (lock) { surface = true; }
    }
    void pace() {
        float best = 0; android.view.Display d = getDisplay();
        if (Build.VERSION.SDK_INT >= 23 && d != null) for (android.view.Display.Mode o : d.getSupportedModes()) if (o.getPhysicalWidth() == d.getMode().getPhysicalWidth() && o.getRefreshRate() > best && o.getRefreshRate() < 145) best = o.getRefreshRate();
        if (Build.VERSION.SDK_INT >= 30 && best > 0) try { getHolder().getSurface().setFrameRate(best, android.view.Surface.FRAME_RATE_COMPATIBILITY_DEFAULT); } catch (RuntimeException e) { /* it stays as it is */ }
        synchronized (lock) { frames = 0; }
    }
    void speed(boolean fast) { synchronized (lock) { period = fast ? FAST : SLOW; owed = 0; } pace(); }
    @Override public void surfaceChanged(SurfaceHolder h, int f, int w, int hh) { }
    @Override public void surfaceDestroyed(SurfaceHolder h) { synchronized (lock) { surface = false; } }

    /** Keeps a small reserve of sound and hands it to the loudspeaker. */
    static class Speaker extends Thread {
        private final short[] ring = new short[32768];
        private int in, out;
        private boolean on = true;
        int gaps;             // how often the sound ran dry
        private final int rate, reserve;
        private double part;
        Speaker(int rate) { super("sound"); this.rate = rate; reserve = rate / 22; }
        synchronized void end() { on = false; notifyAll(); }
        synchronized void add(ShortBuffer s, int n) {
            if ((in - out) * 2 > ring.length - ROOM * 2) return;
            for (int i = 0; i < n; i++, in++) { ring[2 * in & 32767] = ring[2 * in + 1 & 32767] = s.get(i); }
            notifyAll();
        }
        /** How many samples the next picture should bring; a little more or less keeps the reserve level. */
        synchronized int wanted(double period) {
            double n = rate * period / 1e9;
            n *= 1 + Math.max(-.004, Math.min(.004, (reserve - (in - out)) / (double) reserve * .004));
            part += n;
            int k = (int) part;
            part -= k;
            return Math.min(k, ROOM);
        }
        @SuppressWarnings("deprecation")
        @Override public void run() {
            android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_URGENT_AUDIO);
            AudioTrack t;
            try {
                int least = AudioTrack.getMinBufferSize(rate, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_16BIT);
                t = new AudioTrack(AudioManager.STREAM_MUSIC, rate, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_16BIT, Math.max(least, rate / 30 * 4), AudioTrack.MODE_STREAM);
                t.play();
            } catch (RuntimeException e) { return; }       // no loudspeaker is no reason not to play
            byte[] piece = new byte[1024];                 // 256 times left and right, of two bytes
            boolean going = false;
            while (true) {
                synchronized (this) {
                    if (!on) break;
                    if (!going && in - out >= reserve) going = true;
                    if (in - out > reserve * 4) out = in - reserve;    // too far behind: catch up
                    if (going && in - out < 256) { going = false; gaps++; }
                    for (int i = 0; i < 1024; i += 4) {
                        int l = going ? ring[2 * out & 32767] : 0, r = going ? ring[2 * out + 1 & 32767] : 0;
                        if (going) out++;
                        piece[i] = (byte) l; piece[i + 1] = (byte) (l >> 8); piece[i + 2] = (byte) r; piece[i + 3] = (byte) (r >> 8);
                    }
                }
                if (t.write(piece, 0, piece.length) < 0) break;
            }
            try { t.stop(); } catch (IllegalStateException e) { /* already stopped */ }
            t.release();
        }
    }
}
