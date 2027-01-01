package hockey.ninetynine;

import android.app.Activity;
import android.content.SharedPreferences;
import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.hardware.input.InputManager;
import android.os.Build;
import android.os.Bundle;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.util.SparseArray;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.widget.FrameLayout;
import java.io.InputStream;
import java.nio.ByteBuffer;

/** The one screen of the app: the game, and on top of it the touch controls. */
public class Main extends Activity implements InputManager.InputDeviceListener, Stage.End {
    Stage stage;
    Pad pad;
    Cover cover;
    private FrameLayout all;
    /** the controllers, each with its player; and the one for whatever else has keys */
    final SparseArray<Joy> joys = new SparseArray<>();
    private final Joy keys = new Joy(-1, 0);
    static { System.loadLibrary("hockey99"); }

    SharedPreferences kept() { return getSharedPreferences("kept", MODE_PRIVATE); }

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_USER_LANDSCAPE);
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON | WindowManager.LayoutParams.FLAG_FULLSCREEN);
        if (Build.VERSION.SDK_INT >= 28) w.getAttributes().layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        sixty(w);
        setVolumeControlStream(android.media.AudioManager.STREAM_MUSIC);
        all = new FrameLayout(this);
        all.setBackgroundColor(Color.BLACK);
        setContentView(all);
        stage = new Stage(this);
        pad = new Pad(this, stage);
        cover = new Cover(this);
        all.addView(stage);
        all.addView(pad);
        wholeScreen();
        stage.begin(getFilesDir().getPath(), this);
    }

    /** Sixty pictures a second come out evenly only on a screen that shows sixty (or a hundred and twenty): asks for that among the modes of this size. */
    @SuppressWarnings("deprecation")
    private void sixty(Window w) {
        if (Build.VERSION.SDK_INT < 23) return;
        try {
            android.view.Display d = getWindowManager().getDefaultDisplay(); android.view.Display.Mode now = d.getMode(), best = null; float off = 1f;
            for (android.view.Display.Mode m : d.getSupportedModes()) {
                float r = m.getRefreshRate(), o = Math.min(Math.abs(r - 60f), 0.2f + Math.abs(r - 120f) / 2);
                if (m.getPhysicalWidth() == now.getPhysicalWidth() && m.getPhysicalHeight() == now.getPhysicalHeight() && o < off) { off = o; best = m; }
            }
            if (best == null || best.getModeId() == now.getModeId()) return;
            WindowManager.LayoutParams a = w.getAttributes(); a.preferredDisplayModeId = best.getModeId(); w.setAttributes(a);
        } catch (RuntimeException e) { /* then the screen stays as it is */ }
    }

    /** What the game consists of besides its rules; it lies in the app. From the game's thread. */
    @Override public ByteBuffer data() {
        try (InputStream in = getAssets().open("game.dat")) {
            ByteBuffer b = ByteBuffer.allocateDirect(12 << 20); byte[] piece = new byte[1 << 16]; int n;
            while ((n = in.read(piece)) > 0) b.put(piece, 0, n);
            return b.hasRemaining() ? null : b;
        } catch (Exception e) { return null; }
    }

    /** The game cannot go on. From the game's thread, which stays here: behind it there is nothing that could go on. */
    @Override public void stopped(final String why) {
        final Object done = new Object();
        runOnUiThread(new Runnable() { @Override public void run() { all.removeAllViews(); cover.say("A picture of this page helps to put it right.\n\n" + why); all.addView(cover); } });
        synchronized (done) { while (true) try { done.wait(); } catch (InterruptedException e) { /* stay */ } }
    }
    /** Which players' controllers shake. From the game's thread. */
    @SuppressWarnings("deprecation")
    @Override public void shake(final int players) {
        runOnUiThread(new Runnable() { @Override public void run() {
            for (int i = 0; i < joys.size(); i++) {
                Joy j = joys.valueAt(i); InputDevice d = InputDevice.getDevice(j.device); if (d == null) continue;
                try {
                    Vibrator v = d.getVibrator(); if (!v.hasVibrator()) continue;
                    if ((players >> j.player & 1) == 0) v.cancel(); else if (Build.VERSION.SDK_INT >= 26) v.vibrate(VibrationEffect.createOneShot(800, VibrationEffect.DEFAULT_AMPLITUDE)); else v.vibrate(800);
                } catch (RuntimeException e) { /* a controller that has just gone */ }
            }
        } });
    }

    @SuppressWarnings("deprecation")
    private void wholeScreen() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
    private void letGo() { pad.letGo(); keys.letGo(); for (int i = 0; i < joys.size(); i++) joys.valueAt(i).letGo(); }
    @Override public void onWindowFocusChanged(boolean has) { super.onWindowFocusChanged(has); if (has) wholeScreen(); else letGo(); }
    @Override protected void onResume() { super.onResume(); stage.resume(); devices().registerInputDeviceListener(this, null); look(); }
    @Override protected void onPause() { devices().unregisterInputDeviceListener(this); letGo(); stage.pause(); super.onPause(); }
    @Override protected void onDestroy() { super.onDestroy(); if (isFinishing()) android.os.Process.killProcess(android.os.Process.myPid()); }

    // ---- controllers: the first plays for player one, the next ones for two, three and four; nothing to touch is on the screen meanwhile
    private InputManager devices() { return (InputManager) getSystemService(INPUT_SERVICE); }
    /** A real controller: it has a stick or a cross, and buttons. Some tablets call their fingerprint reader a controller; that has neither. */
    static boolean controller(InputDevice d) {
        if (d == null || d.isVirtual() || (d.getSources() & InputDevice.SOURCE_GAMEPAD) != InputDevice.SOURCE_GAMEPAD) return false;
        return d.getMotionRange(MotionEvent.AXIS_X) != null || d.getMotionRange(MotionEvent.AXIS_HAT_X) != null;
    }
    private void look() {
        boolean before = joys.size() > 0;
        for (int i = joys.size() - 1; i >= 0; i--) if (!controller(InputDevice.getDevice(joys.keyAt(i)))) gone(joys.valueAt(i));
        for (int i : InputDevice.getDeviceIds()) if (controller(InputDevice.getDevice(i))) joy(i);
        if (joys.size() > 0 != before) { if (!before) pad.hide(); else { pad.letGo(); pad.show(); } }
    }
    private void gone(Joy j) { j.letGo(); joys.remove(j.device); if (j.player > 0) Stage.send(Stage.THERE, j.player, 0); }
    /** the controller with this number, with a player for it if it is new and one is free */
    Joy joy(int device) {
        Joy j = joys.get(device); if (j != null) return j;
        for (int p = 0; p < 4; p++) {
            boolean taken = false; for (int i = 0; i < joys.size(); i++) taken |= joys.valueAt(i).player == p;
            if (!taken) { j = new Joy(device, p); joys.put(device, j); Stage.send(Stage.THERE, p, 1); return j; }
        }
        return keys;
    }
    @Override public void onInputDeviceAdded(int id) { look(); }
    @Override public void onInputDeviceRemoved(int id) { look(); }
    @Override public void onInputDeviceChanged(int id) { look(); }

    /** Back is B in the menus and START in a match. */
    @SuppressWarnings("deprecation")
    @Override public void onBackPressed() {
        if (cover.getParent() != null) { finish(); return; }
        if (pad.open) { pad.open(false); return; }
        pad.tap(Stage.state() == 2 ? Joy.START : Joy.B);
    }

    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        int k = e.getKeyCode(); boolean down = e.getAction() == KeyEvent.ACTION_DOWN;
        if (cover.getParent() != null) { if (k == KeyEvent.KEYCODE_BUTTON_A || k == KeyEvent.KEYCODE_ENTER) { finish(); return true; } return super.dispatchKeyEvent(e); }
        if (k == KeyEvent.KEYCODE_BUTTON_SELECT || k == KeyEvent.KEYCODE_TAB) { if (down && e.getRepeatCount() == 0) pad.open(!pad.open); return true; }
        if (pad.open && Joy.does(k, false) != 0) { if (down) pad.steer(k); return true; }
        if (Joy.does(k, false) == 0) return super.dispatchKeyEvent(e);
        if (e.getRepeatCount() > 0) return true;
        (controller(e.getDevice()) ? joy(e.getDeviceId()) : keys).key(k, down, pad.flip); pad.hide();
        return true;
    }
    private int hat;
    @Override public boolean dispatchGenericMotionEvent(MotionEvent e) {
        if ((e.getSource() & InputDevice.SOURCE_JOYSTICK) != InputDevice.SOURCE_JOYSTICK || e.getAction() != MotionEvent.ACTION_MOVE) return super.dispatchGenericMotionEvent(e);
        if (cover.getParent() != null) return true;
        if (pad.open) {
            float x = e.getAxisValue(MotionEvent.AXIS_HAT_X), y = e.getAxisValue(MotionEvent.AXIS_HAT_Y); if (x == 0 && y == 0) { x = e.getAxisValue(MotionEvent.AXIS_X); y = e.getAxisValue(MotionEvent.AXIS_Y); }
            int v = Joy.four(Joy.way(x, y, .5f), x, y);
            if (v != hat) { hat = v; if (v != 0) pad.steer(v == Joy.UP ? KeyEvent.KEYCODE_DPAD_UP : v == Joy.DOWN ? KeyEvent.KEYCODE_DPAD_DOWN : v == Joy.LEFT ? KeyEvent.KEYCODE_DPAD_LEFT : KeyEvent.KEYCODE_DPAD_RIGHT); }
            return true;
        }
        if (joy(e.getDeviceId()).sticks(e)) pad.hide();
        return true;
    }
}
