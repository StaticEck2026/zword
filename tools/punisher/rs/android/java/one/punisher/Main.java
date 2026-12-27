package one.punisher;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.hardware.input.InputManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.ParcelFileDescriptor;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.widget.FrameLayout;
import java.io.File;
import java.io.FileInputStream;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;

/** The one screen of the app: first the question where the disc image is, then the game with the touch controls on top. */
public class Main extends Activity implements InputManager.InputDeviceListener, Stage.End {
    static final int CHOOSE = 7;
    Stage stage;
    Pad pad;
    Cover cover;
    private FrameLayout all;
    private boolean connected;
    static { System.loadLibrary("punisher"); }

    SharedPreferences kept() { return getSharedPreferences("kept", MODE_PRIVATE); }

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
        pad = new Pad(this, stage);
        cover = new Cover(this);
        wholeScreen();
        String where = kept().getString("disc", null);
        if (where == null || !start(Uri.parse(where))) cover(null);
    }

    /** The page before the game: what to do, or what went wrong. */
    void cover(String text) {
        all.removeAllViews();
        cover.say(text);
        all.addView(cover);
    }
    void choose() {
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
        try { startActivityForResult(i, CHOOSE); } catch (RuntimeException e) { cover.say("This tablet has no window for choosing files."); }
    }
    @Override protected void onActivityResult(int which, int result, Intent data) {
        super.onActivityResult(which, result, data);
        if (which != CHOOSE || result != RESULT_OK || data == null || data.getData() == null) return;
        Uri u = data.getData();
        try { getContentResolver().takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch (RuntimeException e) { /* then one chooses again next time */ }
        if (start(u)) kept().edit().putString("disc", u.toString()).apply();
    }

    /** Forgets the image; the next start asks for another one. */
    void other() { kept().edit().remove("disc").apply(); pad.open(false); cover("The next start of the app asks for the disc image again."); cover.last = true; }

    /** Begins the game with this image, or says why not. */
    private boolean start(Uri u) {
        try {
            ParcelFileDescriptor p = getContentResolver().openFileDescriptor(u, "r");
            if (p == null) { cover("That file cannot be opened."); return false; }
            String wrong = check(p);
            if (wrong != null) { p.close(); cover(wrong); return false; }
            play(p.detachFd());
            return true;
        } catch (Exception e) {
            cover("That file cannot be opened. Is it still where it was?");
            return false;
        }
    }
    void play(int fd) {
        all.removeAllViews();
        all.addView(stage);
        all.addView(pad);
        stage.begin(fd, getFilesDir().getPath(), this);
        look();
    }
    /** A disc image says CD001 at its 32769th byte. What is not really on the tablet cannot be read at any place. */
    static String check(ParcelFileDescriptor p) {
        ByteBuffer b = ByteBuffer.allocate(5);
        try {
            FileChannel in = new FileInputStream(p.getFileDescriptor()).getChannel();
            while (b.hasRemaining() && in.read(b, 32769 + b.position()) > 0) { /* more */ }
        } catch (Exception e) { return "That file is not on the tablet itself. Please copy it into Downloads first."; }
        return new String(b.array()).equals("CD001") ? null : "That is not a disc image. The right file ends in .iso and has about 1.5 GB.";
    }

    /** The game has ended, or cannot go on. From the game's thread. */
    @Override public void stopped(final String why) {
        final Object done = new Object();
        runOnUiThread(new Runnable() { @Override public void run() {
            if (why.isEmpty()) { finishAndRemoveTask(); return; }
            if (why.equals("NO GAME")) { kept().edit().remove("disc").apply(); cover("The Punisher is not on that disc image."); cover.last = true; return; }
            cover("The game has stopped. A picture of this page helps to put it right.\n\n" + why); cover.last = true;
        } });
        // the game's thread stays here: behind it there is nothing that could go on
        synchronized (done) { while (true) try { done.wait(); } catch (InterruptedException e) { /* stay */ } }
    }

    @SuppressWarnings("deprecation")
    private void wholeScreen() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
    @Override public void onWindowFocusChanged(boolean has) { super.onWindowFocusChanged(has); if (has) wholeScreen(); else pad.letGo(); }
    @Override protected void onResume() { super.onResume(); stage.resume(); devices().registerInputDeviceListener(this, null); look(); }
    @Override protected void onPause() { devices().unregisterInputDeviceListener(this); pad.letGo(); stage.pause(); super.onPause(); }
    @Override protected void onDestroy() { super.onDestroy(); if (isFinishing()) android.os.Process.killProcess(android.os.Process.myPid()); }

    // ---- while a controller is connected, nothing to touch is on the screen
    private InputManager devices() { return (InputManager) getSystemService(INPUT_SERVICE); }
    /** A real controller: it has a stick or a cross, and buttons. Some tablets call their fingerprint reader a controller; that has neither. */
    static boolean controller(InputDevice d) {
        if (d == null || d.isVirtual() || (d.getSources() & InputDevice.SOURCE_GAMEPAD) != InputDevice.SOURCE_GAMEPAD) return false;
        return d.getMotionRange(MotionEvent.AXIS_X) != null || d.getMotionRange(MotionEvent.AXIS_HAT_X) != null;
    }
    private void look() {
        boolean any = false;
        for (int i : InputDevice.getDeviceIds()) any |= controller(InputDevice.getDevice(i));
        if (any != connected) { connected = any; if (any) pad.hide(); else { pad.letGo(); pad.show(); } }
    }
    @Override public void onInputDeviceAdded(int id) { look(); }
    @Override public void onInputDeviceRemoved(int id) { look(); }
    @Override public void onInputDeviceChanged(int id) { look(); }

    /** Back is the game's own Esc; the game's Quit leaves. */
    @SuppressWarnings("deprecation")
    @Override public void onBackPressed() {
        if (cover.getParent() != null) { finish(); return; }
        if (pad.open) { pad.open(false); return; }
        pad.press(Pad.BACK);
    }

    // ---- keyboards and controllers
    private final Joy joy = new Joy();
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        if (cover.getParent() != null) {
            int k = e.getKeyCode();
            if (k == KeyEvent.KEYCODE_ENTER || k == KeyEvent.KEYCODE_BUTTON_A || k == KeyEvent.KEYCODE_DPAD_CENTER) { if (e.getAction() == KeyEvent.ACTION_UP) cover.go(); return true; }
            return super.dispatchKeyEvent(e);
        }
        boolean down = e.getAction() == KeyEvent.ACTION_DOWN;
        if (e.getKeyCode() == KeyEvent.KEYCODE_BUTTON_SELECT || pad.open && Joy.key(e.getKeyCode()) != 0) { if (down && e.getRepeatCount() == 0) pad.open(!pad.open); return true; }
        if (e.getRepeatCount() > 0 && Joy.known(e.getKeyCode())) return true;
        if (joy.key(e.getKeyCode(), down, pad.flip)) { pad.hide(); return true; }
        return super.dispatchKeyEvent(e);
    }
    @Override public boolean dispatchGenericMotionEvent(MotionEvent e) {
        if ((e.getSource() & InputDevice.SOURCE_JOYSTICK) != InputDevice.SOURCE_JOYSTICK || e.getAction() != MotionEvent.ACTION_MOVE) return super.dispatchGenericMotionEvent(e);
        if (pad.open || cover.getParent() != null) return true;
        if (joy.sticks(e, pad.speed, pad.upside)) pad.hide();
        return true;
    }
}
