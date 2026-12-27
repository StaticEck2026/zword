package one.punisher;

import android.content.SharedPreferences;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.view.HapticFeedbackConstants;
import android.view.MotionEvent;
import android.view.View;

/** Everything to touch: stick on the left, turning on the right, buttons; in menus only OK and BACK; and the board with the settings. */
public class Pad extends View {
    static final int FIRE = 0, ALT = 1, GRAB = 2, KILL = 3, DODGE = 4, DUCK = 5, LOAD = 6, ARMS = 7, TAKE = 8, RAGE = 9, AIM = 10, DROP = 11, PAUSE = 12, GEAR = 13, OK = 14, BACK = 15, SKIP = 16, NOTE = 17, COUNT = 18;
    private static final String[] NAME = { "FIRE", "ALT", "GRAB", "KILL", "DODGE", "DUCK", "LOAD", "ARMS", "TAKE", "RAGE", "AIM", "DROP", "", "", "OK", "BACK", "SKIP", "OK" };
    /** the game's own messages name the keys of a keyboard */
    private static final String[] KEYS = { "", "", "E", "Q", "", "C", "R", "T", "G", "TAB", "F", "N", "", "", "", "", "", "" };
    private static final int[] DOES = { Joy.MOUSE, Joy.MOUSE + 1, Joy.E, Joy.Q, Joy.SPACE, Joy.C, Joy.R, Joy.T, Joy.G, Joy.TAB, Joy.F, Joy.N, Joy.ESC, 0, Joy.ENTER, Joy.ESC, Joy.MOUSE, Joy.ENTER };
    /** place from the right (negative: from the left) and the bottom, or from the top where the third number says so, and size; in sixteenths of the breadth */
    private static final float[][] PLACE = {
        { 1.75f, 3.45f, 0, .98f }, { 3.55f, 2.35f, 0, .64f }, { 3.75f, 4.05f, 0, .72f }, { 2.15f, 5.35f, 0, .62f }, { 1.6f, 1.55f, 0, .64f }, { 5.15f, 1.5f, 0, .56f },
        { 5.2f, 3.05f, 0, .54f }, { 3.75f, 5.65f, 0, .54f }, { 5.3f, 4.6f, 0, .54f }, { -1.05f, 5.75f, 0, .58f }, { -2.45f, 5.95f, 0, .54f }, { -3.85f, 5.75f, 0, .54f },
        { -.75f, .75f, 1, .46f }, { .75f, .75f, 1, .46f }, { .95f, 1.9f, 0, .72f }, { -.95f, 1.9f, 0, .72f }, { 1.05f, 1.35f, 0, .72f }, { 0, 1.35f, 0, .66f } };
    static final int FULL = 0, BASIC = 1, OFF = 2;

    private final Main main;
    private final Stage stage;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path path = new Path();
    private boolean hidden;
    boolean open;
    // ---- settings
    int kind, bright, fine, loud;
    float speed;
    boolean upside, flip, meter;

    Pad(Main m, Stage s) {
        super(m); main = m; stage = s;
        SharedPreferences k = m.kept();
        kind = k.getInt("touch", FULL); bright = k.getInt("bright", 130); fine = k.getInt("fine", 0); loud = k.getInt("loud", 200); speed = k.getFloat("speed", 1); upside = k.getBoolean("upside", false); flip = k.getBoolean("flip", false); meter = k.getBoolean("meter", false);
        apply();
    }
    private void apply() { Stage.look(0, bright); Stage.look(1, fine); Stage.look(2, loud); }
    private void keep() {
        main.kept().edit().putInt("touch", kind).putInt("bright", bright).putInt("fine", fine).putInt("loud", loud).putFloat("speed", speed).putBoolean("upside", upside).putBoolean("flip", flip).putBoolean("meter", meter).apply();
        apply(); invalidate();
    }

    private float u() { return Math.min(getWidth() / 16f, getHeight() / 9f); }
    private float x(int b) { if (b == NOTE) return getWidth() / 2f; float v = PLACE[b][0] * u(); return v < 0 ? -v : getWidth() - v; }
    private float y(int b) { float v = PLACE[b][1] * u(); return PLACE[b][2] != 0 ? v : getHeight() - v; }
    private boolean there(int b) {
        if (b == GEAR) return true;
        if (hidden) return false;
        int at = Stage.state();
        if (b == OK || b == BACK) return at == 1;
        if (b == SKIP) return at == 2;
        if (b == NOTE) return at == 3;
        if (at == 1 || at == 2) return false;
        if (kind == OFF) return b == PAUSE;
        return kind == FULL || b == FIRE || b == GRAB || b == DODGE || b == LOAD || b == PAUSE;
    }
    private boolean menu() { return Stage.state() == 1; }
    private boolean film() { return Stage.state() == 2; }

    // ---- fingers
    private static final int NONE = -1, STICK = 100, LOOK = 101, MENU = 102;
    private final int[] job = new int[32];
    private final float[] px = new float[32], py = new float[32];
    private float cx, cy, sx, sy, restX, restY;
    private boolean walking;
    private int held;       // bits of the buttons under a finger
    private int dirs;       // W A S D
    { java.util.Arrays.fill(job, NONE); }

    void press(int b) { Joy.act(DOES[b], true); Joy.act(DOES[b], false); }
    void hide() { if (!hidden) { hidden = true; letGo(); invalidate(); } }
    void show() { hidden = false; invalidate(); }
    void letGo() {
        for (int b = 0; b < COUNT; b++) if ((held >> b & 1) != 0) Joy.act(DOES[b], false);
        held = 0; walk(0, 0); walking = false; java.util.Arrays.fill(job, NONE); Stage.send(Stage.TURN, 0, 0); invalidate();
    }
    private void walk(float x, float y) {
        float r = (float) Math.hypot(x, y); int d = 0;
        if (r > .28f) { double a = Math.atan2(y, x) / Math.PI * 4; int s = (int) Math.round(a) & 7; d = new int[] { 8, 12, 4, 6, 2, 3, 1, 9 }[s]; }
        // 1 forward, 2 left, 4 back, 8 right
        int[] k = { Joy.W, Joy.A, Joy.S, Joy.D };
        for (int i = 0; i < 4; i++) if (((d ^ dirs) >> i & 1) != 0) Joy.act(k[i], (d >> i & 1) != 0);
        dirs = d;
    }
    private int at(float x, float y) {
        int best = NONE; float near = 1.22f;
        for (int b = 0; b < COUNT; b++) if (there(b)) { float q = (float) Math.hypot(x - x(b), y - y(b)) / (PLACE[b][3] * u()); if (q < near) { near = q; best = b; } }
        return best;
    }
    private void turn(float dx, float dy) {
        // one height of the screen is about 130 degrees at the usual speed: four counts are one degree
        float k = 520f / getHeight() * speed;
        restX += dx * k; restY += (upside ? -dy : dy) * k * .8f;
        int a = (int) restX, b = (int) restY; restX -= a; restY -= b;
        if (a != 0 || b != 0) Stage.send(Stage.MOTION, a, b);
    }

    @Override public boolean onTouchEvent(MotionEvent e) {
        int what = e.getActionMasked(), i = e.getActionIndex(), id = Math.min(e.getPointerId(i), 31);
        if (open) { if (what == MotionEvent.ACTION_DOWN) board(e.getX(), e.getY()); return true; }
        switch (what) {
            case MotionEvent.ACTION_DOWN: case MotionEvent.ACTION_POINTER_DOWN: {
                float x = e.getX(i), y = e.getY(i);
                if (hidden && at(x, y) != GEAR) { hidden = false; invalidate(); if (menu()) tap(x, y); return true; }
                int b = at(x, y); px[id] = x; py[id] = y;
                if (b == GEAR) { open(true); return true; }
                if (b != NONE) { job[id] = b; held |= 1 << b; Joy.act(DOES[b], true); performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); }
                else if (menu()) { job[id] = MENU; tap(x, y); }
                else if (film()) job[id] = NONE;
                else if (kind != OFF && x < getWidth() * .4f && !walking) { job[id] = STICK; walking = true; float r = 1.35f * u(); cx = Math.max(r, x); cy = Math.min(getHeight() - r, y); sx = x - cx; sy = y - cy; }
                else job[id] = LOOK;
                break; }
            case MotionEvent.ACTION_MOVE:
                for (int j = 0; j < e.getPointerCount(); j++) {
                    int d = Math.min(e.getPointerId(j), 31); float x = e.getX(j), y = e.getY(j);
                    if (job[d] == STICK) { float r = 1.05f * u(); sx = (x - cx) / r; sy = (y - cy) / r; float n = (float) Math.hypot(sx, sy); if (n > 1) { // the ring follows a finger that has gone beyond it
                            cx += (sx - sx / n) * r; cy += (sy - sy / n) * r; sx /= n; sy /= n; } walk(sx, sy); }
                    else if (job[d] == LOOK || job[d] == FIRE || job[d] == ALT || job[d] == GRAB || job[d] == AIM) turn(x - px[d], y - py[d]);
                    else if (job[d] == MENU && menu()) point(x, y);
                    px[d] = x; py[d] = y;
                }
                break;
            case MotionEvent.ACTION_UP: case MotionEvent.ACTION_POINTER_UP: free(id); if (what == MotionEvent.ACTION_UP && held != 0) letGo(); break;
            case MotionEvent.ACTION_CANCEL: letGo(); break;
        }
        invalidate();
        return true;
    }
    private void free(int id) {
        int j = job[id]; job[id] = NONE;
        if (j == STICK) { walking = false; walk(0, 0); }
        else if (j >= 0 && j < COUNT) { held &= ~(1 << j); Joy.act(DOES[j], false); }
    }
    /** The game's menus know a pointer: it goes where the finger is. The picture may be a little smaller than the screen. */
    private void tap(float x, float y) { place(Stage.TAP, x, y); }
    private void point(float x, float y) { place(Stage.POINT, x, y); }
    private void place(int how, float x, float y) {
        float w = getWidth(), h = getHeight(), s = Math.max(4 / 3f, Math.min(2.4f, w / h)), pw = Math.min(w, h * s), ph = pw / s;
        float a = (x - (w - pw) / 2) / pw, b = (y - (h - ph) / 2) / ph;
        Stage.send(how, (int) (Math.max(0, Math.min(1, a)) * 65535), (int) (Math.max(0, Math.min(1, b)) * 65535));
    }

    // ---- drawing
    private boolean wasMenu; private int seen;
    @Override protected void onDraw(Canvas c) {
        float u = u(); boolean menu = menu(), rest = menu || film();
        if (rest != wasMenu) { wasMenu = rest; if (rest) letGo(); }
        if (!hidden && !rest && kind != OFF && !open) {
            float x = walking ? cx : 2.35f * u, y = walking ? cy : getHeight() - 3.55f * u, r = 1.3f * u;
            p.setStyle(Paint.Style.FILL); p.setColor(0x30000000); c.drawCircle(x, y, r, p); p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(u * .05f); p.setColor(walking ? 0xb0d8d2c6 : 0x60d8d2c6); c.drawCircle(x, y, r, p);
            p.setStyle(Paint.Style.FILL); p.setColor(walking ? 0xc0b02020 : 0x70857f76); c.drawCircle(x + (walking ? sx : 0) * u * 1.05f, y + (walking ? sy : 0) * u * 1.05f, u * .52f, p);
        }
        for (int b = 0; b < COUNT; b++) if (there(b) && !open) button(c, b, x(b), y(b), PLACE[b][3] * u, (held >> b & 1) != 0);
        if (meter) { p.setTypeface(Typeface.MONOSPACE); p.setTextAlign(Paint.Align.LEFT); p.setTextSize(u * .3f); p.setColor(0xffe8e0d0); c.drawText(Stage.speed(0) / 10f + " / s   " + Stage.speed(1) + " lines", 1.5f * u, .55f * u, p); }
        if (open) board(c);
        // the menu flag comes from the game: look again a few times a second
        postInvalidateDelayed(menu ? 60 : 100);
    }
    private void button(Canvas c, int b, float x, float y, float r, boolean down) {
        boolean small = b == PAUSE || b == GEAR, red = b == FIRE || b == OK || b == SKIP || b == NOTE;
        int fill = down ? 0xd0a81c1c : red ? 0x80701010 : small ? 0x40101012 : 0x70141416, edge = down ? 0xffffd8c0 : small ? 0x60d8d2c6 : 0xa0d8d2c6;
        p.setStyle(Paint.Style.FILL); p.setColor(fill); c.drawCircle(x, y, r, p);
        p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(r * .07f); p.setColor(edge); c.drawCircle(x, y, r, p);
        p.setStyle(Paint.Style.FILL); p.setColor(small ? 0x90f0eae0 : 0xe8f0eae0);
        if (b == PAUSE) { c.drawRect(x - r * .35f, y - r * .4f, x - r * .1f, y + r * .4f, p); c.drawRect(x + r * .1f, y - r * .4f, x + r * .35f, y + r * .4f, p); return; }
        if (b == GEAR) { for (int i = -1; i < 2; i++) { c.drawRect(x - r * .5f, y + i * r * .32f - r * .05f, x + r * .5f, y + i * r * .32f + r * .05f, p); c.drawCircle(x + (i == 0 ? -.2f : .22f) * r, y + i * r * .32f, r * .13f, p); } return; }
        if (b == FIRE) { // sight
            p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(r * .06f); c.drawCircle(x, y - r * .18f, r * .36f, p); c.drawLine(x - r * .56f, y - r * .18f, x - r * .2f, y - r * .18f, p); c.drawLine(x + r * .2f, y - r * .18f, x + r * .56f, y - r * .18f, p); c.drawLine(x, y - r * .74f, x, y - r * .38f, p); c.drawLine(x, y + r * .02f, x, y + r * .38f, p); p.setStyle(Paint.Style.FILL); }
        p.setTypeface(Look.STENCIL); p.setTextAlign(Paint.Align.CENTER); String t = NAME[b]; float size = r * (b == FIRE ? .4f : t.length() > 4 ? .56f : .64f); p.setTextSize(size); c.drawText(t, x, b == FIRE ? y + r * .76f : y + size * .36f, p);
        if (KEYS[b].length() > 0) { p.setTextSize(r * .36f); p.setColor(0xc0e0a040); c.drawText(KEYS[b], x, y + r * .72f, p); }
    }

    // ---- the board
    private static final String[] ROW = { "TOUCH CONTROLS", "TURNING SPEED", "LOOKING UP AND DOWN", "BRIGHTNESS", "LOUDNESS", "SHARPNESS", "CONTROLLER A AND B", "SPEED DISPLAY" };
    private static final String[][] PICK = { { "FULL", "BASIC", "OFF" }, null, { "NORMAL", "FLIPPED" }, null, null, { "BY ITSELF", "FINE", "MIDDLE", "FAST" }, { "NORMAL", "FLIPPED" }, { "ON", "OFF" } };
    private static final int[] FINE = { 0, 1080, 720, 480 };
    private int picked(int row) { switch (row) { case 0: return kind; case 2: return upside ? 1 : 0; case 5: return fine == 0 ? 0 : fine >= 1000 ? 1 : fine >= 700 ? 2 : 3; case 6: return flip ? 1 : 0; default: return meter ? 0 : 1; } }
    private String level(int row) { return (row == 1 ? Math.round(speed * 100) : row == 3 ? bright : loud / 2) + " %"; }
    void open(boolean on) { if (on) letGo(); open = on; stage.still(on); if (on) { hiddenBefore = hidden; hidden = false; } else hidden = hiddenBefore; invalidate(); }
    private boolean hiddenBefore;
    private final RectF r = new RectF();
    private RectF cell(int row, int i, int n) { float u = u(), x = getWidth() / 2f - .9f * u, w = 7.6f * u, y = getHeight() / 2f - 3.15f * u + row * .74f * u; r.set(x + w * i / n + .05f * u, y, x + w * (i + 1) / n - .05f * u, y + .64f * u); return r; }
    private RectF foot(int i) { float u = u(), x = getWidth() / 2f - 6.7f * u, y = getHeight() / 2f + 3.0f * u; r.set(x + (i == 0 ? 0 : 7.4f) * u, y, x + (i == 0 ? 7.1f : 13.4f) * u, y + .8f * u); return r; }
    private void board(Canvas c) {
        float u = u(), w = getWidth() / 2f, h = getHeight() / 2f;
        c.drawColor(0xa0000000);
        Look.plate(c, p, new RectF(w - 7.1f * u, h - 4.2f * u, w + 7.1f * u, h + 4.1f * u), u * .14f, 0xf0161618, 0xff4a4a4e);
        p.setColor(0xffa01818); c.drawRect(w - 7.1f * u, h - 3.42f * u, w + 7.1f * u, h - 3.35f * u, p);
        p.setTypeface(Look.STENCIL); p.setTextAlign(Paint.Align.LEFT); p.setTextSize(u * .56f); p.setColor(0xfff0ece2); c.drawText("SETTINGS", w - 6.7f * u, h - 3.6f * u, p);
        for (int k = 0; k < ROW.length; k++) {
            RectF q = cell(k, 0, 1); p.setTextAlign(Paint.Align.LEFT); p.setTextSize(u * .38f); p.setColor(0xffc8c2b8); c.drawText(ROW[k], w - 6.7f * u, q.centerY() + u * .14f, p);
            if (PICK[k] != null) for (int i = 0; i < PICK[k].length; i++) choice(c, cell(k, i, PICK[k].length), PICK[k][i], picked(k) == i);
            else { choice(c, cell(k, 0, 4), "\u2212", false); choice(c, cell(k, 3, 4), "+", false); q = cell(k, 1, 2); p.setTextAlign(Paint.Align.CENTER); p.setTextSize(u * .4f); p.setColor(0xfff0ece2); c.drawText(level(k), w - .9f * u + 3.8f * u, q.centerY() + u * .14f, p); }
        }
        choice(c, foot(0), "OTHER DISC IMAGE", false); choice(c, foot(1), "BACK TO THE GAME", true);
    }
    private void choice(Canvas c, RectF q, String t, boolean on) { float u = u(); Look.plate(c, p, q, u * .08f, on ? 0xff8c1414 : 0xff242427, on ? 0xffd84a3a : 0xff505055); p.setTypeface(Look.STENCIL); p.setTextAlign(Paint.Align.CENTER); p.setTextSize(u * .36f); p.setColor(on ? 0xfffff6ea : 0xffb8b2a8); c.drawText(t, q.centerX(), q.centerY() + u * .13f, p); }
    private void board(float x, float y) {
        if (foot(1).contains(x, y)) { open(false); return; }
        if (foot(0).contains(x, y)) { main.other(); return; }
        for (int k = 0; k < ROW.length; k++) {
            int n = PICK[k] != null ? PICK[k].length : 4;
            for (int i = 0; i < n; i++) if (cell(k, i, n).contains(x, y)) {
                int way = i == 0 ? -1 : i == 3 ? 1 : 0;
                switch (k) {
                    case 0: kind = i; hiddenBefore = false; break;
                    case 1: speed = Math.max(.2f, Math.min(3, speed + way * .1f)); break;
                    case 2: upside = i == 1; break;
                    case 3: bright = Math.max(60, Math.min(300, bright + way * 10)); break;
                    case 4: loud = Math.max(0, Math.min(400, loud + way * 20)); break;
                    case 5: fine = FINE[i]; break;
                    case 6: flip = i == 1; break;
                    case 7: meter = i == 0; break;
                }
                performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); keep(); return;
            }
        }
    }
}
