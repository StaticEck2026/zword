package digger.rock;

import android.app.Activity;
import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.hardware.input.InputManager;
import android.os.Build;
import android.os.Bundle;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.widget.FrameLayout;
import android.widget.Toast;

/** The one screen of the app: the picture, with the touch buttons on top of it. */
public class Main extends Activity implements InputManager.InputDeviceListener {
    Game game;
    Pad pad;
    private long back;

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_FULL_USER);
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON | WindowManager.LayoutParams.FLAG_FULLSCREEN);
        if (Build.VERSION.SDK_INT >= 28) w.getAttributes().layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        setVolumeControlStream(android.media.AudioManager.STREAM_MUSIC);
        FrameLayout all = new FrameLayout(this);
        all.setBackgroundColor(Color.BLACK);
        game = new Game(this);
        // off until one switches it on
        game.crt = getSharedPreferences("look", MODE_PRIVATE).getBoolean("tv", false);
        game.dof = getSharedPreferences("look", MODE_PRIVATE).getBoolean("dof", false);
        pad = new Pad(this, game);
        all.addView(game);
        all.addView(pad);
        setContentView(all);
        wholeScreen();
    }

    @SuppressWarnings("deprecation")
    private void wholeScreen() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
    @Override public void onWindowFocusChanged(boolean has) {
        super.onWindowFocusChanged(has);
        if (has) wholeScreen(); else { game.keys = 0; game.stick = 0; pad.letGo(); }
    }
    @Override protected void onResume() { super.onResume(); game.resume(); devices().registerInputDeviceListener(this, null); look(); }
    @Override protected void onPause() { devices().unregisterInputDeviceListener(this); game.pause(); super.onPause(); }

    // ---- while a controller is connected, nothing to touch is on the screen
    private boolean connected;
    private InputManager devices() { return (InputManager) getSystemService(INPUT_SERVICE); }
    /** A real controller: it has a stick or a cross, and buttons. Some tablets call their fingerprint reader a controller; that has neither. */
    static boolean controller(InputDevice d) {
        if (d == null || d.isVirtual() || (d.getSources() & InputDevice.SOURCE_GAMEPAD) != InputDevice.SOURCE_GAMEPAD) return false;
        return d.getMotionRange(MotionEvent.AXIS_X) != null || d.getMotionRange(MotionEvent.AXIS_HAT_X) != null;
    }
    private void look() {
        boolean any = false;
        for (int i : InputDevice.getDeviceIds()) any |= controller(InputDevice.getDevice(i));
        connected(any);
    }
    void connected(boolean now) {
        if (now && !connected) pad.hide();
        if (!now && connected) { game.keys = game.stick = 0; pad.show(); }
        connected = now;
    }
    @Override public void onInputDeviceAdded(int id) { look(); }
    @Override public void onInputDeviceRemoved(int id) { look(); }
    @Override public void onInputDeviceChanged(int id) { look(); }
    @Override protected void onDestroy() {
        super.onDestroy();
        // the game's own loop has no end, so the program ends with its screen
        if (isFinishing()) android.os.Process.killProcess(android.os.Process.myPid());
    }

    @SuppressWarnings("deprecation")
    @Override public void onBackPressed() {
        if (pad.open) { pad.open(false); return; }
        long now = System.currentTimeMillis();
        if (now - back < 2500) { finish(); return; }
        back = now;
        Toast.makeText(this, "Press back again to leave", Toast.LENGTH_SHORT).show();
    }

    // ---- keyboards and controllers
    private static int button(int key) {
        switch (key) {
            case KeyEvent.KEYCODE_DPAD_UP: case KeyEvent.KEYCODE_W: return Game.UP;
            case KeyEvent.KEYCODE_DPAD_DOWN: case KeyEvent.KEYCODE_S: return Game.DOWN;
            case KeyEvent.KEYCODE_DPAD_LEFT: case KeyEvent.KEYCODE_A: return Game.LEFT;
            case KeyEvent.KEYCODE_DPAD_RIGHT: case KeyEvent.KEYCODE_D: return Game.RIGHT;
            case KeyEvent.KEYCODE_BUTTON_X: case KeyEvent.KEYCODE_BUTTON_B: case KeyEvent.KEYCODE_Z: case KeyEvent.KEYCODE_Y: case KeyEvent.KEYCODE_J: return Game.FIRE;
            case KeyEvent.KEYCODE_BUTTON_A: case KeyEvent.KEYCODE_BUTTON_Y: case KeyEvent.KEYCODE_X: case KeyEvent.KEYCODE_K: case KeyEvent.KEYCODE_SPACE: return Game.JUMP;
            case KeyEvent.KEYCODE_BUTTON_START: case KeyEvent.KEYCODE_ENTER: case KeyEvent.KEYCODE_P: return Game.START;
            case KeyEvent.KEYCODE_BUTTON_SELECT: case KeyEvent.KEYCODE_TAB: case KeyEvent.KEYCODE_T: case KeyEvent.KEYCODE_DEL: return Game.SELECT;
        }
        return 0;
    }
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        if (e.getKeyCode() == KeyEvent.KEYCODE_C || e.getKeyCode() == KeyEvent.KEYCODE_BUTTON_THUMBR) { if (e.getAction() == KeyEvent.ACTION_DOWN && e.getRepeatCount() == 0) pad.crt(!game.crt); return true; }
        if (e.getKeyCode() == KeyEvent.KEYCODE_B) { if (e.getAction() == KeyEvent.ACTION_DOWN && e.getRepeatCount() == 0) pad.dof(!game.dof); return true; }
        if (e.getKeyCode() == KeyEvent.KEYCODE_V) { if (e.getAction() == KeyEvent.ACTION_DOWN && e.getRepeatCount() == 0) pad.flip(!pad.flip); return true; }
        int b = button(e.getKeyCode());
        if (pad.flip && e.getKeyCode() >= KeyEvent.KEYCODE_BUTTON_A && e.getKeyCode() <= KeyEvent.KEYCODE_BUTTON_Y && b != 0) b ^= Game.FIRE | Game.JUMP;
        if (b == 0) return super.dispatchKeyEvent(e);
        if (e.getAction() == KeyEvent.ACTION_DOWN) {
            pad.hide();
            game.keys |= b;
        } else if (e.getAction() == KeyEvent.ACTION_UP) game.keys &= ~b;
        return true;
    }
    @Override public boolean dispatchGenericMotionEvent(MotionEvent e) {
        if ((e.getSource() & InputDevice.SOURCE_JOYSTICK) != InputDevice.SOURCE_JOYSTICK || e.getAction() != MotionEvent.ACTION_MOVE) return super.dispatchGenericMotionEvent(e);
        float x = strong(e.getAxisValue(MotionEvent.AXIS_X), e.getAxisValue(MotionEvent.AXIS_HAT_X)), y = strong(e.getAxisValue(MotionEvent.AXIS_Y), e.getAxisValue(MotionEvent.AXIS_HAT_Y));
        int b = (x < -.45f ? Game.LEFT : x > .45f ? Game.RIGHT : 0) | (y < -.45f ? Game.UP : y > .45f ? Game.DOWN : 0);
        if (b != 0) pad.hide();
        game.stick = b;
        return true;
    }
    private static float strong(float a, float b) { return Math.abs(a) > Math.abs(b) ? a : b; }
}
