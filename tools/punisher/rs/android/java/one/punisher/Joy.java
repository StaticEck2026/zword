package one.punisher;

import android.view.KeyEvent;
import android.view.MotionEvent;

/** Controllers and keyboards in the game's own keys (DirectInput's numbers). */
class Joy {
    static final int ESC = 1, TAB = 15, Q = 16, W = 17, E = 18, R = 19, T = 20, ENTER = 28, A = 30, S = 31, D = 32, F = 33, G = 34, C = 46, N = 49, SPACE = 57, UP = 200, LEFT = 203, RIGHT = 205, DOWN = 208;
    /** mouse buttons stand among the keys above this */
    static final int MOUSE = 1000;
    static void act(int what, boolean down) { if (what >= MOUSE) Stage.send(Stage.BUTTON, what - MOUSE, down ? 1 : 0); else if (what > 0) Stage.send(Stage.KEY, what, down ? 1 : 0); }

    /** Keyboards: the same key as on a PC. */
    static int key(int k) {
        if (k >= KeyEvent.KEYCODE_A && k <= KeyEvent.KEYCODE_Z) return new int[] { 30, 48, 46, 32, 18, 33, 34, 35, 23, 36, 37, 38, 50, 49, 24, 25, 16, 19, 31, 20, 22, 47, 17, 45, 21, 44 }[k - KeyEvent.KEYCODE_A];
        if (k >= KeyEvent.KEYCODE_1 && k <= KeyEvent.KEYCODE_9) return 2 + k - KeyEvent.KEYCODE_1;
        switch (k) {
            case KeyEvent.KEYCODE_0: return 11;
            case KeyEvent.KEYCODE_SPACE: return SPACE;
            case KeyEvent.KEYCODE_ENTER: case KeyEvent.KEYCODE_NUMPAD_ENTER: return ENTER;
            case KeyEvent.KEYCODE_TAB: return TAB;
            case KeyEvent.KEYCODE_ESCAPE: return ESC;
            case KeyEvent.KEYCODE_DEL: return 14;
            case KeyEvent.KEYCODE_CTRL_LEFT: return 29;
            case KeyEvent.KEYCODE_SHIFT_LEFT: return 42;
        }
        return 0;
    }
    static boolean known(int k) { return key(k) != 0 || new Joy().button(k, false) != 0; }
    private int button(int k, boolean flip) {
        int at = Stage.state(); boolean menu = at == 1;
        if (flip) k = k == KeyEvent.KEYCODE_BUTTON_A ? KeyEvent.KEYCODE_BUTTON_B : k == KeyEvent.KEYCODE_BUTTON_B ? KeyEvent.KEYCODE_BUTTON_A : k;
        switch (k) {
            case KeyEvent.KEYCODE_BUTTON_A: case KeyEvent.KEYCODE_DPAD_CENTER: return menu || at == 3 ? ENTER : at == 2 ? MOUSE : SPACE;
            case KeyEvent.KEYCODE_BUTTON_B: return menu ? ESC : C;
            case KeyEvent.KEYCODE_BUTTON_X: return E;
            case KeyEvent.KEYCODE_BUTTON_Y: return Q;
            case KeyEvent.KEYCODE_BUTTON_R1: return T;
            case KeyEvent.KEYCODE_BUTTON_L1: return R;
            case KeyEvent.KEYCODE_BUTTON_R2: return MOUSE;
            case KeyEvent.KEYCODE_BUTTON_L2: return MOUSE + 1;
            case KeyEvent.KEYCODE_BUTTON_THUMBL: return G;
            case KeyEvent.KEYCODE_BUTTON_THUMBR: return F;
            case KeyEvent.KEYCODE_BUTTON_START: return menu || at == 3 ? ENTER : at == 2 ? MOUSE : ESC;
            case KeyEvent.KEYCODE_DPAD_UP: return menu ? UP : TAB;
            case KeyEvent.KEYCODE_DPAD_DOWN: return menu ? DOWN : G;
            case KeyEvent.KEYCODE_DPAD_LEFT: return menu ? LEFT : 2;
            case KeyEvent.KEYCODE_DPAD_RIGHT: return menu ? RIGHT : 3;
        }
        return 0;
    }
    /** what each button pressed when it went down, for the menu may have opened or closed since */
    private final android.util.SparseIntArray held = new android.util.SparseIntArray();
    boolean key(int k, boolean down, boolean flip) {
        int v = key(k); if (v == 0) v = button(k, flip);
        if (v == 0) return false;
        if (down) held.put(k, v); else { v = held.get(k, v); held.delete(k); }
        act(v, down);
        return true;
    }

    private int on;
    private void set(int bit, int what, boolean now) { if ((on >> bit & 1) != (now ? 1 : 0)) { on ^= 1 << bit; act(what, now); } }
    private static float strong(float a, float b) { return Math.abs(a) > Math.abs(b) ? a : b; }
    private static float bend(float v) { float a = Math.max(0, (Math.abs(v) - .14f) / .86f); return Math.signum(v) * a * (.35f + .65f * a); }
    /** true if anything is held */
    boolean sticks(MotionEvent e, float speed, boolean upside) {
        boolean menu = Stage.state() == 1;
        float hx = e.getAxisValue(MotionEvent.AXIS_HAT_X), hy = e.getAxisValue(MotionEvent.AXIS_HAT_Y), x = e.getAxisValue(MotionEvent.AXIS_X), y = e.getAxisValue(MotionEvent.AXIS_Y);
        float mx = strong(x, hx), my = strong(y, hy);
        // the cross: arrows in menus, otherwise slaughter, pick up, the two kinds of weapon
        set(0, UP, menu && my < -.5f); set(1, DOWN, menu && my > .5f); set(2, LEFT, menu && mx < -.5f); set(3, RIGHT, menu && mx > .5f);
        set(4, TAB, !menu && hy < -.5f); set(5, G, !menu && hy > .5f); set(6, 2, !menu && hx < -.5f); set(7, 3, !menu && hx > .5f);
        set(8, W, !menu && y < -.35f); set(9, S, !menu && y > .35f); set(10, A, !menu && x < -.35f); set(11, D, !menu && x > .35f);
        float r = Math.max(e.getAxisValue(MotionEvent.AXIS_RTRIGGER), e.getAxisValue(MotionEvent.AXIS_GAS)), l = Math.max(e.getAxisValue(MotionEvent.AXIS_LTRIGGER), e.getAxisValue(MotionEvent.AXIS_BRAKE));
        set(12, MOUSE, r > .4f); set(13, MOUSE + 1, l > .4f);
        float tx = bend(e.getAxisValue(MotionEvent.AXIS_Z)), ty = bend(e.getAxisValue(MotionEvent.AXIS_RZ)); if (upside) ty = -ty;
        Stage.send(Stage.TURN, menu ? 0 : (int) (tx * speed * 900000), menu ? 0 : (int) (ty * speed * 550000));
        return on != 0 || tx != 0 || ty != 0;
    }
}
