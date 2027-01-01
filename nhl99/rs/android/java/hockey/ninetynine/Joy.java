package hockey.ninetynine;

import android.util.SparseIntArray;
import android.view.KeyEvent;
import android.view.MotionEvent;

/** One controller (or keyboard), and what all of them together with the fingers hold down for each of the four players. */
class Joy {
    static final int A = 0x8000, B = 0x4000, Z = 0x2000, START = 0x1000, UP = 0x800, DOWN = 0x400, LEFT = 0x200, RIGHT = 0x100, L = 0x20, R = 0x10, CUP = 8, CDOWN = 4, CLEFT = 2, CRIGHT = 1;

    // ---- all together
    private static final int[] fingers = new int[4], pads = new int[4], sent = new int[4], stick = new int[4], pushed = new int[4];
    private static int thumb;
    private static void tell(int p) {
        int v = (fingers[p] | pads[p]) & 0xffff, s = p == 0 && thumb != 0 ? thumb : stick[p];
        if (v != sent[p]) { sent[p] = v; Stage.send(Stage.BUTTONS, p, v); }
        if (s != pushed[p]) { pushed[p] = s; Stage.send(Stage.STICK, p, s); }
    }
    /** the stick as the game wants it: right and up count upwards, 80 is all the way */
    static int full(float x, float y) { return Math.round(x * 80) << 16 | Math.round(-y * 80) & 0xffff; }
    /** the stick drawn on the screen */
    static void thumb(int s) { thumb = s; tell(0); }
    static void touch(int mask) { fingers[0] = mask; tell(0); }

    // ---- one of them
    final int player, device;
    private final SparseIntArray held = new SparseIntArray();
    private int axes;
    Joy(int device, int player) { this.device = device; this.player = player; }
    private void now() { int v = axes; for (int i = 0; i < held.size(); i++) v |= held.valueAt(i); pads[player] = v; tell(player); }
    void letGo() { held.clear(); axes = 0; stick[player] = 0; now(); }

    /** what a key means at this moment: in the menus the lower button says yes and the right one no, whatever is flipped for the match */
    static int does(int k, boolean flip) {
        boolean match = Stage.state() == 2;
        switch (k) {
            case KeyEvent.KEYCODE_BUTTON_A: case KeyEvent.KEYCODE_DPAD_CENTER: return match && flip ? B : A;
            case KeyEvent.KEYCODE_BUTTON_X: return match ? flip ? A : B : CDOWN;
            case KeyEvent.KEYCODE_BUTTON_B: return match ? CDOWN : B;
            case KeyEvent.KEYCODE_BUTTON_Y: return CUP;
            case KeyEvent.KEYCODE_BUTTON_L1: return L;
            case KeyEvent.KEYCODE_BUTTON_R1: return R;
            case KeyEvent.KEYCODE_BUTTON_L2: return Z;
            case KeyEvent.KEYCODE_BUTTON_R2: return CDOWN;
            case KeyEvent.KEYCODE_BUTTON_START: case KeyEvent.KEYCODE_ENTER: return START;
            case KeyEvent.KEYCODE_DPAD_UP: case KeyEvent.KEYCODE_W: return UP;
            case KeyEvent.KEYCODE_DPAD_DOWN: case KeyEvent.KEYCODE_S: return DOWN;
            case KeyEvent.KEYCODE_DPAD_LEFT: case KeyEvent.KEYCODE_A: return LEFT;
            case KeyEvent.KEYCODE_DPAD_RIGHT: case KeyEvent.KEYCODE_D: return RIGHT;
            case KeyEvent.KEYCODE_J: return A;
            case KeyEvent.KEYCODE_K: return B;
            case KeyEvent.KEYCODE_L: return CDOWN;
            case KeyEvent.KEYCODE_I: return CUP;
            case KeyEvent.KEYCODE_COMMA: return CLEFT;
            case KeyEvent.KEYCODE_PERIOD: return CRIGHT;
            case KeyEvent.KEYCODE_U: return L;
            case KeyEvent.KEYCODE_O: return R;
            case KeyEvent.KEYCODE_P: return Z;
        }
        return 0;
    }
    boolean key(int k, boolean down, boolean flip) {
        int v = does(k, flip);
        if (v == 0) return false;
        if (down) held.put(k, v); else held.delete(k);
        now();
        return true;
    }
    /** eight directions, as the cross has them */
    static int way(float x, float y, float least) {
        if (Math.hypot(x, y) < least) return 0;
        int s = (int) Math.round(Math.atan2(y, x) / Math.PI * 4) & 7;
        return new int[] { RIGHT, RIGHT | DOWN, DOWN, DOWN | LEFT, LEFT, LEFT | UP, UP, UP | RIGHT }[s];
    }
    /** in the menus only up, down, left or right */
    static int four(int way, float x, float y) { return Math.abs(x) > Math.abs(y) ? way & (LEFT | RIGHT) : way & (UP | DOWN); }
    /** true if anything is held */
    boolean sticks(MotionEvent e) {
        float hx = e.getAxisValue(MotionEvent.AXIS_HAT_X), hy = e.getAxisValue(MotionEvent.AXIS_HAT_Y), x = e.getAxisValue(MotionEvent.AXIS_X), y = e.getAxisValue(MotionEvent.AXIS_Y);
        int v = hx != 0 || hy != 0 ? way(hx, hy, .5f) : 0; float n = (float) Math.hypot(x, y);
        if (Stage.state() == 1) { stick[player] = 0; if (v == 0) v = four(way(x, y, .45f), x, y); }
        else if (n < .16f) stick[player] = 0;
        else { float k = Math.min(1, (n - .16f) / .74f) / n; stick[player] = full(x * k, y * k); }
        float r = Math.max(e.getAxisValue(MotionEvent.AXIS_RTRIGGER), e.getAxisValue(MotionEvent.AXIS_GAS)), l = Math.max(e.getAxisValue(MotionEvent.AXIS_LTRIGGER), e.getAxisValue(MotionEvent.AXIS_BRAKE));
        if (r > .4f) v |= CDOWN; if (l > .4f) v |= Z;
        // the right stick is the four yellow buttons
        float tx = e.getAxisValue(MotionEvent.AXIS_Z), ty = e.getAxisValue(MotionEvent.AXIS_RZ);
        if (Math.hypot(tx, ty) > .6) v |= Math.abs(tx) > Math.abs(ty) ? tx < 0 ? CLEFT : CRIGHT : ty < 0 ? CUP : CDOWN;
        axes = v; now();
        return v != 0 || stick[player] != 0;
    }
}
