package one.punisher;

import android.content.Context;
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.opengl.EGL14;
import android.opengl.EGLConfig;
import android.opengl.EGLContext;
import android.opengl.EGLDisplay;
import android.opengl.EGLSurface;
import android.view.SurfaceHolder;
import android.view.SurfaceView;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;

/** The picture and the sound of the game, which runs in the Rust library on a thread of its own. */
public class Stage extends SurfaceView implements SurfaceHolder.Callback {
    static final int KEY = 0, BUTTON = 1, MOTION = 2, TAP = 3, POINT = 4, TURN = 5;

    /** Something the player did: key (DirectInput number, down), mouse button, motion, tap in a menu, pointer, steady turning. */
    static native void send(int kind, int a, int b);
    /** 1 while a menu or a message is open. */
    static native int state();
    /** 0 pictures per second times ten, 1 the height drawn at. */
    static native int speed(int which);
    /** 0 brightness in percent, 1 height to draw at (0 by itself), 2 loudness in percent. */
    static native void look(int which, int value);
    private static native void mix(ByteBuffer to, int pairs, int rate);
    private native void play(int fd, String folder, int width, int height);

    interface End { void stopped(String why); }

    private final Object lock = new Object();
    private boolean running, still, surface, fresh, started;
    private int width, height;
    private int fd = -1;
    private String folder;
    private End end;
    private Speaker speaker;
    volatile int shown;

    public Stage(Context c) {
        super(c);
        getHolder().addCallback(this);
    }

    /** Starts the game from this disc image as soon as there is a window. */
    void begin(int fd, String folder, End end) {
        this.fd = fd; this.folder = folder; this.end = end;
        go();
    }
    private void go() {
        synchronized (lock) {
            if (started || !surface || fd < 0) return;
            started = true;
        }
        // the game's routines are turned over one by one and call each other deeply: a large stack, of which only the used part counts
        new Thread(null, new Runnable() {
            @Override public void run() {
                if (!open()) { end.stopped("This tablet cannot draw the game: it needs OpenGL ES 3."); return; }
                play(fd, folder, width, height);
            }
        }, "game", 256L << 20).start();
    }

    void resume() { synchronized (lock) { running = true; lock.notifyAll(); } if (speaker == null) { speaker = new Speaker(); speaker.start(); } }
    void pause() { synchronized (lock) { running = false; } if (speaker != null) speaker.on = false; speaker = null; }
    /** The game waits, for the settings. */
    void still(boolean on) { synchronized (lock) { still = on; lock.notifyAll(); } }
    boolean waits() { synchronized (lock) { return !running || still; } }

    // ---- called by the library, on the game's thread
    /** Waits while the app rests; the window's height and, above it, its width, or 0 without one. */
    int begin() {
        synchronized (lock) {
            shown++;
            if (!surface && window != null) drop();
            while (!running || still || !surface) {
                if (!surface && window != null) drop();
                try { lock.wait(300); } catch (InterruptedException e) { /* keep waiting */ }
            }
            if (fresh) { fresh = false; drop(); }
            if (window == null && !take()) return 0;
            return height | width << 16;
        }
    }
    private long last;
    int end() {
        if (!EGL14.eglSwapBuffers(display, window)) synchronized (lock) { drop(); }
        // no more than 60 pictures per second, on faster screens as well
        long now = System.nanoTime(), left = last + 16500000L - now;
        if (left > 1000000L) { try { Thread.sleep(left / 1000000L); } catch (InterruptedException e) { /* never mind */ } now = System.nanoTime(); }
        last = now;
        return 0;
    }
    int stopped(String why) { end.stopped(why); return 0; }

    // ---- the drawing context
    private EGLDisplay display;
    private EGLContext context;
    private EGLConfig config;
    private EGLSurface window, none;
    private boolean open() {
        display = EGL14.eglGetDisplay(EGL14.EGL_DEFAULT_DISPLAY);
        int[] v = new int[2];
        if (!EGL14.eglInitialize(display, v, 0, v, 1)) return false;
        EGLConfig[] c = new EGLConfig[1];
        // 0x40: a context for OpenGL ES 3
        int[] want = { EGL14.EGL_RED_SIZE, 8, EGL14.EGL_GREEN_SIZE, 8, EGL14.EGL_BLUE_SIZE, 8, EGL14.EGL_RENDERABLE_TYPE, 0x40, EGL14.EGL_SURFACE_TYPE, EGL14.EGL_WINDOW_BIT | EGL14.EGL_PBUFFER_BIT, EGL14.EGL_NONE };
        if (!EGL14.eglChooseConfig(display, want, 0, c, 0, 1, v, 0) || v[0] < 1) return false;
        config = c[0];
        context = EGL14.eglCreateContext(display, config, EGL14.EGL_NO_CONTEXT, new int[] { EGL14.EGL_CONTEXT_CLIENT_VERSION, 3, EGL14.EGL_NONE }, 0);
        if (context == null || context == EGL14.EGL_NO_CONTEXT) return false;
        // where the context stays while there is no window, so that nothing it holds is lost
        none = EGL14.eglCreatePbufferSurface(display, config, new int[] { EGL14.EGL_WIDTH, 16, EGL14.EGL_HEIGHT, 16, EGL14.EGL_NONE }, 0);
        return EGL14.eglMakeCurrent(display, none, none, context);
    }
    private boolean take() {
        try { window = EGL14.eglCreateWindowSurface(display, config, getHolder().getSurface(), new int[] { EGL14.EGL_NONE }, 0); } catch (RuntimeException e) { window = null; }
        if (window == null || window == EGL14.EGL_NO_SURFACE) { window = null; return false; }
        if (!EGL14.eglMakeCurrent(display, window, window, context)) { drop(); return false; }
        EGL14.eglSwapInterval(display, 1);
        return true;
    }
    private void drop() {
        if (window == null) return;
        EGL14.eglMakeCurrent(display, none, none, context);
        EGL14.eglDestroySurface(display, window);
        window = null;
        lock.notifyAll();
    }

    @Override public void surfaceCreated(SurfaceHolder h) { }
    @Override public void surfaceChanged(SurfaceHolder h, int format, int w, int hh) {
        synchronized (lock) { fresh = true; surface = true; width = w; height = hh; lock.notifyAll(); }
        go();
    }
    @Override public void surfaceDestroyed(SurfaceHolder h) {
        synchronized (lock) {
            surface = false;
            lock.notifyAll();
            // the game must have let go of the window before this returns
            for (int i = 0; i < 20 && window != null; i++) { try { lock.wait(50); } catch (InterruptedException e) { break; } }
        }
    }

    /** Asks the game's mixer for sound whenever the loudspeaker has room. */
    private class Speaker extends Thread {
        volatile boolean on = true;
        Speaker() { super("sound"); }
        @Override public void run() {
            android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_URGENT_AUDIO);
            int rate = AudioTrack.getNativeOutputSampleRate(AudioManager.STREAM_MUSIC);
            if (rate < 22050 || rate > 96000) rate = 48000;
            AudioTrack t;
            try {
                int least = AudioTrack.getMinBufferSize(rate, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_16BIT);
                t = new AudioTrack(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build(),
                    new AudioFormat.Builder().setSampleRate(rate).setChannelMask(AudioFormat.CHANNEL_OUT_STEREO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build(),
                    Math.max(least, rate / 20 * 4), AudioTrack.MODE_STREAM, AudioManager.AUDIO_SESSION_ID_GENERATE);
                t.play();
            } catch (RuntimeException e) { return; }       // no loudspeaker is no reason not to play
            int n = 256;
            ByteBuffer b = ByteBuffer.allocateDirect(n * 4).order(ByteOrder.nativeOrder());
            byte[] piece = new byte[n * 4];
            while (on) {
                b.clear();
                if (waits()) java.util.Arrays.fill(piece, (byte) 0); else { mix(b, n, rate); b.get(piece); }
                if (t.write(piece, 0, piece.length) < 0) break;
            }
            try { t.stop(); } catch (IllegalStateException e) { /* already stopped */ }
            t.release();
        }
    }
}
