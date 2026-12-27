package digger.rock;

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
    static final int UP = 1, DOWN = 2, LEFT = 4, RIGHT = 8, FIRE = 16, JUMP = 32, START = 64, SELECT = 128, SOFT = 256, TOOL = 512;
    static final int ROOM = 4096;
    /** One picture takes this many nanoseconds: 50.01 per second, as on European televisions. */
    static final double PICTURE = 1e9 / 50.007;
    static final int WIDE = 384, TALL = 216;

    volatile int keys, stick, fingers;
    /** a tool taken with a finger, until the game has seen it */
    volatile int taken;
    /** the look of an old television */
    volatile boolean crt;
    /** what lies far behind is a very little softer */
    volatile boolean dof;
    /** the game waits while one looks at the settings */
    private boolean still, again;
    private final Tube tube = new Tube();
    private final Object lock = new Object();
    private final ByteBuffer dots = ByteBuffer.allocateDirect(WIDE * TALL * 4).order(ByteOrder.nativeOrder());
    private final ShortBuffer samples = ByteBuffer.allocateDirect(ROOM * 2).order(ByteOrder.nativeOrder()).asShortBuffer();
    final Bitmap picture = Bitmap.createBitmap(WIDE, TALL, Bitmap.Config.ARGB_8888);
    private final Paint sharp = new Paint();
    private final Rect place = new Rect();
    private boolean running, surface, started;
    volatile int shown;      // pictures so far
    int due;
    private double owed;
    private long last;
    private final int rate;
    Speaker speaker;

    native void play(ByteBuffer dots, ShortBuffer samples, int room, int rate, boolean blueFirst);

    /** Draws one of the things to touch; which is which stands in touch.rs. */
    private static native int button(int which, ByteBuffer dots);
    /** What is at this dot of the board with the settings: 1 to 3 touch controls of stone, basic, off; 4, 5 television look on, off; 6, 7 soft distance on, off; 8 done; 9, 10 the controller's A and B flipped, not flipped. */
    static native int choice(int x, int y);
    /** Which of the four tools on the panel is at this dot of the picture, from 1; 0 none. */
    static native int tool(int x, int y);
    private static Bitmap[] buttons;
    /** The pictures of the buttons, made once, before the game itself uses the library. */
    static synchronized Bitmap[] buttons() {
        if (buttons == null) {
            System.loadLibrary("digger");
            Bitmap[] all = new Bitmap[36];
            ByteBuffer dots = ByteBuffer.allocateDirect(168 * 172 * 4).order(ByteOrder.nativeOrder());
            for (int i = 0; i < all.length; i++) {
                int size = button(i, dots), w = size & 0xffff, h = size >> 16;
                int[] colours = new int[w * h];
                dots.asIntBuffer().get(colours);
                all[i] = Bitmap.createBitmap(colours, w, h, Bitmap.Config.ARGB_8888);
            }
            buttons = all;
        }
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

    /** Where the picture goes: as large as it fits, in whole steps so that every dot has the same size. A curved picture: as large as it fits. */
    static void fit(int w, int h, int bw, int bh, boolean crt, Rect to) {
        float z = Math.min(w / (float) bw, h / (float) bh);
        // a curved picture has no even steps anyway: it may fill the screen
        if (z >= 1 && !crt) z = (float) Math.floor(z);
        int pw = (int) (bw * z), ph = (int) (bh * z), x = (w - pw) / 2, y = w >= h ? (h - ph) / 2 : Math.min((h - ph) / 2, h / 10);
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
                    System.loadLibrary("digger");
                    play(dots, samples, ROOM, rate, blueFirst());
                }
            }, "game", 64 << 20).start();
        }
    }
    void pause() {
        Choreographer.getInstance().removeFrameCallback(this);
        synchronized (lock) { running = false; keys = stick = fingers = 0; if (speaker != null) speaker.end(); speaker = null; }
    }

    /** Called once for every picture of the screen, which may show 60, 90 or 120 per second. */
    @Override public void doFrame(long now) {
        Choreographer.getInstance().postFrameCallback(this);
        synchronized (lock) {
            double d = now - last;
            last = now;
            if (still) return;
            if (d > 2e8) d = PICTURE;                       // the first one, or after a break
            if (Math.abs(d - PICTURE) < 1.2e6) d = PICTURE; // a 50 Hz screen: exactly one each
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
            b = keys | stick | fingers;
            s = speaker;
        }
        if ((b & (UP | DOWN)) == (UP | DOWN)) b &= ~(UP | DOWN);
        if ((b & (LEFT | RIGHT)) == (LEFT | RIGHT)) b &= ~(LEFT | RIGHT);
        if (dof) b |= SOFT;
        b |= taken * TOOL;
        taken = 0;
        return b | (s == null ? rate / 50 : s.wanted()) << 16;
    }

    void paint(Canvas c) {
        dots.position(0);
        picture.copyPixelsFromBuffer(dots);
        c.drawColor(Color.BLACK);
        fit(c.getWidth(), c.getHeight(), picture.getWidth(), picture.getHeight(), crt, place);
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
        // screens that can show 50 or 100 pictures per second are asked to: then every picture stands equally long
        if (Build.VERSION.SDK_INT >= 30) try { h.getSurface().setFrameRate(50, android.view.Surface.FRAME_RATE_COMPATIBILITY_FIXED_SOURCE); } catch (RuntimeException e) { /* it stays as it is */ }
        synchronized (lock) { surface = true; }
    }
    @Override public void surfaceChanged(SurfaceHolder h, int f, int w, int hh) { }
    @Override public void surfaceDestroyed(SurfaceHolder h) { synchronized (lock) { surface = false; } }

    /** Keeps a small reserve of sound and hands it to the loudspeaker. */
    static class Speaker extends Thread {
        private final short[] ring = new short[16384];
        private int in, out;
        private boolean on = true;
        int gaps;             // how often the sound ran dry
        private final int rate, reserve;
        private double part;
        Speaker(int rate) { super("sound"); this.rate = rate; reserve = rate / 22; }
        synchronized void end() { on = false; notifyAll(); }
        synchronized void add(ShortBuffer s, int n) {
            if (in - out > ring.length - ROOM) return;
            for (int i = 0; i < n; i++) ring[in++ & 16383] = s.get(i);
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
                int least = AudioTrack.getMinBufferSize(rate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT);
                t = new AudioTrack(AudioManager.STREAM_MUSIC, rate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT, Math.max(least, rate / 30 * 2), AudioTrack.MODE_STREAM);
                t.play();
            } catch (RuntimeException e) { return; }       // no loudspeaker is no reason not to play
            byte[] piece = new byte[512];                  // 256 samples of two bytes
            boolean going = false;
            while (true) {
                synchronized (this) {
                    if (!on) break;
                    if (!going && in - out >= reserve) going = true;
                    if (in - out > reserve * 4) out = in - reserve;    // too far behind: catch up
                    if (going && in - out < 256) { going = false; gaps++; }
                    for (int i = 0; i < 512; i += 2) { int v = going ? ring[out++ & 16383] : 0; piece[i] = (byte) v; piece[i + 1] = (byte) (v >> 8); }
                }
                if (t.write(piece, 0, piece.length) < 0) break;
            }
            try { t.stop(); } catch (IllegalStateException e) { /* already stopped */ }
            t.release();
        }
    }
}
