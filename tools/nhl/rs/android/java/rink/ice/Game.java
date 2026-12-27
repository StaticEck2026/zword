package rink.ice;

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
    static final int UP = 1, DOWN = 2, LEFT = 4, RIGHT = 8, B = 16, C = 32, A = 64, START = 128;
    static final int ROOM = 4096;
    /** One picture takes this many nanoseconds: 59.92 per second, as on American televisions. */
    static final double PICTURE = 1e9 / 59.9227;
    /** The picture has 256 x 224 dots, a little wider than high: it fills four thirds of its height, as on a television. */
    static final int WIDE = 256, TALL = 224, MOST = 4096;
    /** What both sides tell each other: see lib.rs. */
    static final int ACROSS = 0, NEW = 1, SAVED = 2, PADS = 3, NEXT = 4, DRAWN = 5, SEED = 6;

    volatile int keys, stick, fingers;
    /** the second player's */
    volatile int keys2, stick2;
    /** the look of an old television */
    volatile boolean crt;
    /** the new rink with its adverts and worn ice; or the old one */
    volatile boolean rink = true;
    /** the game waits while one looks at the settings */
    private boolean still, again;
    private final Tube tube = new Tube();
    private final Object lock = new Object();
    private final ByteBuffer dots = ByteBuffer.allocateDirect(MOST * TALL * 4).order(ByteOrder.nativeOrder());
    private final ShortBuffer samples = ByteBuffer.allocateDirect(ROOM * 4).order(ByteOrder.nativeOrder()).asShortBuffer();
    private final java.nio.IntBuffer wish = ByteBuffer.allocateDirect(32).order(ByteOrder.nativeOrder()).asIntBuffer();
    private final ByteBuffer save = ByteBuffer.allocateDirect(8192);
    private int saved;
    Bitmap picture = Bitmap.createBitmap(WIDE, TALL, Bitmap.Config.ARGB_8888);
    private final Paint sharp = new Paint();
    private final Rect place = new Rect();
    private boolean running, surface, started;
    volatile int shown;      // pictures so far
    int due;
    /** the game's dice; the tests want the same every time */
    static int seed;
    private double owed;
    private long last;
    private final int rate;
    Speaker speaker;

    native void play(ByteBuffer dots, ShortBuffer samples, java.nio.IntBuffer wish, ByteBuffer save, int room, int rate, boolean blueFirst);

    /** What can be chosen on the board with the settings: left, top, width; all 17 high. 1 to 3 touch controls of ice, basic, off; 4, 5 television look on, off; 6, 7 new rink, old rink; 8, 9 the controller's B and C flipped, not flipped; 10 done. */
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

    /** What the game's cartridge remembers: records, series, the last teams. Kept in a file of its own. */
    private java.io.File kept() { return new java.io.File(getContext().getFilesDir(), "cartridge.sav"); }
    private void load() {
        byte[] b = new byte[8192];
        try (java.io.DataInputStream f = new java.io.DataInputStream(new java.io.FileInputStream(kept()))) { f.readFully(b); } catch (java.io.IOException e) { return; }
        save.position(0); save.put(b);
    }
    private void store() {
        byte[] b = new byte[8192];
        save.position(0); save.get(b);
        java.io.File n = new java.io.File(getContext().getFilesDir(), "cartridge.new");
        // first the whole new file, then it takes the old one's place: nothing is lost if the tablet stops in between
        try { try (java.io.FileOutputStream f = new java.io.FileOutputStream(n)) { f.write(b); f.getFD().sync(); } n.renameTo(kept()); } catch (java.io.IOException e) { /* no room: the game goes on */ }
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

    /** Where the picture goes: as large as it fits, in whole steps so that every line is as high as the next. A curved picture: as large as it fits. */
    static void fit(int w, int h, boolean crt, Rect to) {
        float z = Math.min(w / (TALL * 4 / 3f), h / (float) TALL);
        // a curved picture has no even steps anyway: it may fill the screen
        if (z >= 1 && !crt) z = (float) Math.floor(z);
        int pw = (int) (TALL * 4 / 3f * z), ph = (int) (TALL * z), x = (w - pw) / 2, y = w >= h ? (h - ph) / 2 : Math.min((h - ph) / 2, h / 10);
        to.set(x, y, x + pw, y + ph);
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
                    System.loadLibrary("rink");
                    load();
                    wish.put(ACROSS, WIDE); wish.put(NEW, rink ? 1 : 0); wish.put(SEED, seed != 0 ? seed : (int) System.nanoTime());
                    play(dots, samples, wish, save, ROOM, rate, blueFirst());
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
            if (d > 2e8) d = PICTURE;                       // the first one, or after a break
            if (Math.abs(d - PICTURE) < 1.2e6) d = PICTURE; // a 60 Hz screen: exactly one each
            owed += d;
            while (owed >= PICTURE * .98) { owed -= PICTURE; due++; }
            if (due > 3) due = 3;
            if (due > 0) lock.notifyAll();
        }
    }

    /** The library calls this when a picture and its sound are ready. Waits until it is time for the next one and gives the buttons held then. */
    int show(int what) {
        int n = what & 0xffff;
        shown++;
        Speaker s;
        boolean draw;
        synchronized (lock) { s = speaker; draw = surface && due < 2; }
        if (s != null) s.add(samples, n);
        if (wish.get(SAVED) != saved) { saved = wish.get(SAVED); store(); }
        if (draw) draw();
        int b;
        while (true) {
            synchronized (lock) {
                while ((!running || due == 0) && !again) { try { lock.wait(); } catch (InterruptedException e) { /* keep waiting */ } }
                if (!again) break;
                again = false;
                draw = surface;
            }
            if (draw) draw();
        }
        synchronized (lock) {
            due--;
            b = both(keys | stick | fingers) | both(keys2 | stick2) << 8;
            s = speaker;
        }
        wish.put(PADS, b);
        wish.put(NEW, rink ? 1 : 0);
        wish.put(NEXT, s == null ? rate / 60 : s.wanted());
        return 0;
    }
    /** Up and down at once, or left and right, a real pad cannot give. */
    private static int both(int b) {
        if ((b & (UP | DOWN)) == (UP | DOWN)) b &= ~(UP | DOWN);
        if ((b & (LEFT | RIGHT)) == (LEFT | RIGHT)) b &= ~(LEFT | RIGHT);
        return b;
    }

    void paint(Canvas c) {
        int across = wish.get(DRAWN);
        if (across < 1) return;
        if (picture.getWidth() != across) picture = Bitmap.createBitmap(across, TALL, Bitmap.Config.ARGB_8888);
        dots.position(0);
        picture.copyPixelsFromBuffer(dots);
        c.drawColor(Color.BLACK);
        fit(c.getWidth(), c.getHeight(), crt, place);
        wish.put(ACROSS, Math.max(WIDE, Math.min(MOST, place.width())));   // from the next picture on exactly as wide as the screen shows it
        if (crt) tube.draw(c, picture, place); else c.drawBitmap(picture, null, place, sharp);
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
        // screens that can show 60 or 120 pictures per second are asked to: then every picture stands equally long
        if (Build.VERSION.SDK_INT >= 30) try { h.getSurface().setFrameRate(59.92f, android.view.Surface.FRAME_RATE_COMPATIBILITY_FIXED_SOURCE); } catch (RuntimeException e) { /* it stays as it is */ }
        synchronized (lock) { surface = true; }
    }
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
            for (int i = 0; i < n; i++, in++) { ring[2 * in & 32767] = s.get(2 * i); ring[2 * in + 1 & 32767] = s.get(2 * i + 1); }
            notifyAll();
        }
        /** How many samples the next picture should bring; a little more or less keeps the reserve level. */
        synchronized int wanted() {
            double n = rate * PICTURE / 1e9;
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
