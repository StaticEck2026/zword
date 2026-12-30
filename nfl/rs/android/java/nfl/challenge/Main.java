package nfl.challenge;

import android.app.Activity;
import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.widget.FrameLayout;
import java.nio.ByteBuffer;

/** The one screen of the app. Everything seen on it is drawn by the library; here fingers, controllers and keyboards are passed on. */
public class Main extends Activity implements Stage.End {
    Stage stage;
    Cover cover;
    private FrameLayout all;
    static { System.loadLibrary("nfl"); }

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_USER_LANDSCAPE);
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON | WindowManager.LayoutParams.FLAG_FULLSCREEN);
        if (Build.VERSION.SDK_INT >= 28) w.getAttributes().layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        setVolumeControlStream(android.media.AudioManager.STREAM_MUSIC);
        all = new FrameLayout(this);
        all.setBackgroundColor(Color.BLACK);
        setContentView(all);
        stage = new Stage(this);
        cover = new Cover(this);
        all.addView(stage);
        wholeScreen();
        stage.begin(getFilesDir().getPath(), this);
    }

    /** The game's files lie in the app as they are. From the drawing thread. */
    @Override public ByteBuffer data() {
        try (android.content.res.AssetFileDescriptor f = getAssets().openFd("game.dat"); java.io.FileInputStream in = f.createInputStream()) {
            return in.getChannel().map(java.nio.channels.FileChannel.MapMode.READ_ONLY, f.getStartOffset(), f.getLength());
        } catch (Exception e) { return null; }
    }
    /** The game cannot go on. From the drawing thread, which stays here. */
    @Override public void stopped(final String why) {
        runOnUiThread(new Runnable() { @Override public void run() { all.removeAllViews(); cover.say("A picture of this page helps to put it right.\n\n" + why); all.addView(cover); } });
        stay();
    }
    @Override public void leave() { runOnUiThread(new Runnable() { @Override public void run() { finish(); } }); stay(); }
    private static void stay() { final Object done = new Object(); synchronized (done) { while (true) try { done.wait(); } catch (InterruptedException e) { /* stay */ } } }

    @SuppressWarnings("deprecation")
    private void wholeScreen() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
    @Override public void onWindowFocusChanged(boolean has) { super.onWindowFocusChanged(has); if (has) wholeScreen(); else steer(-1); }
    @Override protected void onResume() { super.onResume(); stage.resume(); }
    @Override protected void onPause() { steer(-1); stage.pause(); super.onPause(); }
    @Override protected void onDestroy() { super.onDestroy(); if (isFinishing()) android.os.Process.killProcess(android.os.Process.myPid()); }

    @SuppressWarnings("deprecation")
    @Override public void onBackPressed() { if (cover.getParent() != null) finish(); else Stage.send(Stage.BUTTON, 12, 0, 0); }

    // ---- controllers
    /** Fingerprint readers and the like sometimes call themselves controllers; they have no stick and no cross. */
    static boolean controller(InputDevice d) {
        if (d == null || d.isVirtual() || (d.getSources() & InputDevice.SOURCE_GAMEPAD) != InputDevice.SOURCE_GAMEPAD) return false;
        return d.getMotionRange(MotionEvent.AXIS_X) != null || d.getMotionRange(MotionEvent.AXIS_HAT_X) != null;
    }
    static int button(int k) {
        switch (k) {
            case KeyEvent.KEYCODE_DPAD_UP: return 0; case KeyEvent.KEYCODE_DPAD_DOWN: return 1; case KeyEvent.KEYCODE_DPAD_LEFT: return 2; case KeyEvent.KEYCODE_DPAD_RIGHT: return 3;
            case KeyEvent.KEYCODE_BUTTON_A: case KeyEvent.KEYCODE_DPAD_CENTER: return 4; case KeyEvent.KEYCODE_BUTTON_B: return 5; case KeyEvent.KEYCODE_BUTTON_X: return 6; case KeyEvent.KEYCODE_BUTTON_Y: return 7;
            case KeyEvent.KEYCODE_BUTTON_L1: case KeyEvent.KEYCODE_BUTTON_L2: return 8; case KeyEvent.KEYCODE_BUTTON_R1: case KeyEvent.KEYCODE_BUTTON_R2: return 9; case KeyEvent.KEYCODE_BUTTON_START: return 10; case KeyEvent.KEYCODE_BUTTON_SELECT: return 11;
        }
        return -1;
    }
    /** A key of a real keyboard as the old machine knew it: its place, and its letter in the lower byte; -1 if it had none. */
    static int typed(KeyEvent e) {
        int k = e.getKeyCode();
        if (k >= KeyEvent.KEYCODE_F1 && k <= KeyEvent.KEYCODE_F10) return 0x3b + k - KeyEvent.KEYCODE_F1 << 8;
        if (k >= KeyEvent.KEYCODE_NUMPAD_0 && k <= KeyEvent.KEYCODE_NUMPAD_9) { int n = k - KeyEvent.KEYCODE_NUMPAD_0; return new int[] { 0x52, 0x4f, 0x50, 0x51, 0x4b, 0x4c, 0x4d, 0x47, 0x48, 0x49 }[n] << 8 | '0' + n; }
        switch (k) {
            case KeyEvent.KEYCODE_ENTER: case KeyEvent.KEYCODE_NUMPAD_ENTER: return 0x1c0d; case KeyEvent.KEYCODE_ESCAPE: return 0x011b; case KeyEvent.KEYCODE_TAB: return 0x0f09; case KeyEvent.KEYCODE_DEL: return 0x0e08; case KeyEvent.KEYCODE_SPACE: return 0x3920;
            case KeyEvent.KEYCODE_DPAD_UP: return 0x4800; case KeyEvent.KEYCODE_DPAD_DOWN: return 0x5000; case KeyEvent.KEYCODE_DPAD_LEFT: return 0x4b00; case KeyEvent.KEYCODE_DPAD_RIGHT: return 0x4d00; case KeyEvent.KEYCODE_PAGE_UP: return 0x4900; case KeyEvent.KEYCODE_PAGE_DOWN: return 0x5100;
            case KeyEvent.KEYCODE_NUMPAD_SUBTRACT: return 0x4a2d; case KeyEvent.KEYCODE_NUMPAD_DIVIDE: return 0x352f;
        }
        if (k >= KeyEvent.KEYCODE_A && k <= KeyEvent.KEYCODE_Z) {
            int n = k - KeyEvent.KEYCODE_A, s = "\u001e\u0030\u002e\u0020\u0012\u0021\"\u0023\u0017\u0024\u0025\u0026\u0032\u0031\u0018\u0019\u0010\u0013\u001f\u0014\u0016\u002f\u0011\u002d\u0015\u002c".charAt(n);
            return s << 8 | (e.isAltPressed() ? 0 : (e.isShiftPressed() ? 'A' : 'a') + n);
        }
        if (k >= KeyEvent.KEYCODE_0 && k <= KeyEvent.KEYCODE_9 && !e.isShiftPressed()) { int n = k - KeyEvent.KEYCODE_0; return (n == 0 ? 0x0b : n + 1) << 8 | '0' + n; }
        int c = e.getUnicodeChar(); return c > 32 && c < 127 ? (c == '/' || c == '?' ? 0x35 : c == '\\' || c == '|' ? 0x2b : c == '-' ? 0x0c : 0x29) << 8 | c : -1;
    }
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        int k = e.getKeyCode(); boolean down = e.getAction() == KeyEvent.ACTION_DOWN, joy = controller(e.getDevice()) || k >= KeyEvent.KEYCODE_BUTTON_A && k <= KeyEvent.KEYCODE_BUTTON_MODE;
        if (cover.getParent() != null) { if (k == KeyEvent.KEYCODE_BUTTON_A || k == KeyEvent.KEYCODE_ENTER) { finish(); return true; } return super.dispatchKeyEvent(e); }
        // some controllers send "back" along with their B
        if (joy && k == KeyEvent.KEYCODE_BACK) return true;
        int b = joy ? button(k) : -1;
        if (b >= 0) { if (b < 4) { if (e.getRepeatCount() == 0) steer(down ? b : -1); } else if (down && e.getRepeatCount() == 0) Stage.send(Stage.BUTTON, b, 0, 0); return true; }
        int t = joy || k == KeyEvent.KEYCODE_BACK ? -1 : typed(e);
        if (t >= 0) { if (down) Stage.send(Stage.KEY, 0, t & 255, t >> 8); return true; }
        return super.dispatchKeyEvent(e);
    }
    private int way = -1;
    private final Handler clock = new Handler(Looper.getMainLooper());
    private final Runnable again = new Runnable() { @Override public void run() { if (way >= 0) { Stage.send(Stage.BUTTON, way, 0, 0); clock.postDelayed(this, 110); } } };
    /** up, down, left or right is held: once at once, then again and again */
    private void steer(int b) { if (b == way) return; way = b; clock.removeCallbacks(again); if (b >= 0) { Stage.send(Stage.BUTTON, b, 0, 0); clock.postDelayed(again, 380); } }
    @Override public boolean dispatchGenericMotionEvent(MotionEvent e) {
        if ((e.getSource() & InputDevice.SOURCE_JOYSTICK) != InputDevice.SOURCE_JOYSTICK || e.getAction() != MotionEvent.ACTION_MOVE) return super.dispatchGenericMotionEvent(e);
        if (cover.getParent() != null) return true;
        float x = e.getAxisValue(MotionEvent.AXIS_HAT_X), y = e.getAxisValue(MotionEvent.AXIS_HAT_Y); if (x == 0 && y == 0) { x = e.getAxisValue(MotionEvent.AXIS_X); y = e.getAxisValue(MotionEvent.AXIS_Y); }
        // once a way is taken it is kept until the stick is nearly back
        float m = Math.max(Math.abs(x), Math.abs(y)); if (m < (way >= 0 ? .35f : .55f)) steer(-1); else steer(Math.abs(x) > Math.abs(y) ? x < 0 ? 2 : 3 : y < 0 ? 0 : 1);
        return true;
    }
}
