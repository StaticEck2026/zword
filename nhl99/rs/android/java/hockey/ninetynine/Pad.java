package hockey.ninetynine;

import android.content.SharedPreferences;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.view.HapticFeedbackConstants;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;

/** Everything to touch: the stick on the left, the buttons on the right; and the board with the settings. */
public class Pad extends View {
    static final int PASS = 0, SHOOT = 1, SPEED = 2, SPIN = 3, BLOCK = 4, GOALIE = 5, LINES = 6, ATTACK = 7, DEFEND = 8, START = 9, GEAR = 10, COUNT = 11;
    /** in a match, and wherever there is something to choose */
    private static final String[][] NAME = { { "PASS", "SHOOT", "SPEED", "SPIN", "BLOCK", "GOALIE", "LINES", "ATTACK", "DEFEND", "START", "" }, { "OK", "BACK", "HELP", "Z", "L", "R", "", "", "", "START", "" } };
    private static final int[] DOES = { Joy.A, Joy.B, Joy.CDOWN, Joy.Z, Joy.L, Joy.R, Joy.CUP, Joy.CLEFT, Joy.CRIGHT, Joy.START, 0 };
    /** the colours these buttons always had */
    private static final int BLUE = 0xff2f6be0, GREEN = 0xff2c9a48, GREY = 0xff8b95a3;
    private static final int[] INK = { BLUE, GREEN, Look.YELLOW, GREY, GREY, GREY, Look.YELLOW, Look.YELLOW, Look.YELLOW, Look.RED, GREY };
    /** place from the right (negative: from the left) and the bottom, or from the top where the third number says so, and size; in sixteenths of the breadth */
    private static final float[][] PLACE = {
        { 1.6f, 3.1f, 0, .98f }, { 3.7f, 2.35f, 0, .88f }, { 1.45f, 5.1f, 0, .8f }, { 3.35f, 4.4f, 0, .68f }, { 5.45f, 1.6f, 0, .6f }, { 5.15f, 3.45f, 0, .56f },
        { 1.15f, 6.65f, 0, .52f }, { 3.45f, 6.15f, 0, .52f }, { 2.35f, 6.9f, 0, .52f }, { -.85f, .85f, 1, .6f }, { .75f, .75f, 1, .46f } };
    /** L and R beside the gear while there is a menu, so that they cover nothing of it */
    private static final float[][] TOP = { { 3.3f, .75f, 1, .5f }, { 2.1f, .75f, 1, .5f } };
    /** BACK below OK, so that it does not lie on the score of the pause page */
    private static final float[] UNDER = { 1.4f, 1.1f, 0, .8f };
    /** START while a menu asks for it again and again: large, where the thumb is */
    private static final float[] NEXT = { 3.55f, 4.5f, 0, .86f };
    static final int FULL = 0, BASIC = 1, OFF = 2;

    private final Main main;
    private final Stage stage;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private boolean hidden;
    boolean open;
    // ---- settings
    int kind, fine, loud;
    boolean broad, flip, meter;

    Pad(Main m, Stage s) {
        super(m); main = m; stage = s;
        SharedPreferences k = m.kept();
        kind = k.getInt("touch", FULL); fine = k.getInt("fine", 0); loud = k.getInt("loud", 100); broad = k.getBoolean("broad", true); flip = k.getBoolean("flip", false); meter = k.getBoolean("meter", false);
        apply();
    }
    private void apply() { Stage.look(1, fine); Stage.look(2, loud); Stage.look(3, broad ? 1 : 0); }
    private void keep() { main.kept().edit().putInt("touch", kind).putInt("fine", fine).putInt("loud", loud).putBoolean("broad", broad).putBoolean("flip", flip).putBoolean("meter", meter).apply(); apply(); invalidate(); }

    private float u() { return Math.min(getWidth() / 16f, getHeight() / 9f); }
    /** the three buttons for it stand where START is large in the menus */
    private boolean menu() { return Stage.state() == 1; }
    /** flipped, passing and shooting change their places */
    private float[] spot(int b) {
        if (Stage.state() != 2 && (b == BLOCK || b == GOALIE)) return TOP[b - BLOCK];
        return b == START && menu() && kind != OFF ? NEXT : b == SHOOT && Stage.state() == 3 ? UNDER : PLACE[flip && b < 2 && Stage.state() == 2 ? 1 - b : b];
    }
    float x(int b) { float v = spot(b)[0] * u(); return v < 0 ? -v : getWidth() - v; }
    float y(int b) { float[] s = spot(b); return s[2] != 0 ? s[1] * u() : getHeight() - s[1] * u(); }
    private float size(int b) { return spot(b)[3] * u(); }
    boolean there(int b) {
        if (b == GEAR) return true;
        int at = Stage.state(); if (hidden || at == 0) return false;
        if (b == START) return true;
        if (kind == OFF) return false;
        if (at == 1) return b <= SPEED || kind == FULL && (b == BLOCK || b == GOALIE);
        return kind == FULL || b <= SPIN;
    }

    // ---- fingers
    private static final int NONE = -1, STICK = 100;
    private final int[] job = new int[32];
    private float cx, cy, sx, sy;
    private boolean walking;
    private int held, way;       // buttons under a finger, direction
    { java.util.Arrays.fill(job, NONE); }

    private void tell() { int v = way; for (int b = 0; b < COUNT; b++) if ((held >> b & 1) != 0) v |= DOES[b]; Joy.touch(v); }
    void tap(int mask) { Joy.touch(mask); Joy.touch(0); }
    void hide() { if (!hidden && !open) { hidden = true; letGo(); invalidate(); } }
    void show() { hidden = false; invalidate(); }
    void letGo() { Joy.thumb(0); held = 0; way = 0; walking = false; java.util.Arrays.fill(job, NONE); tell(); invalidate(); }
    private int at(float x, float y) {
        int best = NONE; float near = 1.22f;
        for (int b = 0; b < COUNT; b++) if (there(b)) { float q = (float) Math.hypot(x - x(b), y - y(b)) / size(b); if (q < near) { near = q; best = b; } }
        return best;
    }
    private void walk(float x, float y) {
        float r = 1.05f * u(); sx = (x - cx) / r; sy = (y - cy) / r; float n = (float) Math.hypot(sx, sy);
        if (n > 1) { cx += (sx - sx / n) * r; cy += (sy - sy / n) * r; sx /= n; sy /= n; }      // the ring follows a finger that has gone beyond it
        n = Math.min(1, n);
        if (menu()) { way = Joy.four(Joy.way(sx, sy, .35f), sx, sy); Joy.thumb(0); }
        else { way = 0; float k = n < .12f ? 0 : Math.min(1, (n - .12f) / .7f) / n; Joy.thumb(Joy.full(sx * k, sy * k)); }
    }
    private void stand() { walking = false; way = 0; sx = sy = 0; Joy.thumb(0); }

    @Override public boolean onTouchEvent(MotionEvent e) {
        int what = e.getActionMasked(), i = e.getActionIndex(), id = Math.min(e.getPointerId(i), 31);
        if (open) { if (what == MotionEvent.ACTION_DOWN) board(e.getX(), e.getY()); return true; }
        switch (what) {
            case MotionEvent.ACTION_DOWN: case MotionEvent.ACTION_POINTER_DOWN: {
                float x = e.getX(i), y = e.getY(i);
                if (hidden && at(x, y) != GEAR) { show(); return true; }
                int b = at(x, y);
                if (b == GEAR) { open(true); return true; }
                if (b != NONE) { job[id] = b; held |= 1 << b; performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); }
                else if (kind != OFF && x < getWidth() * .42f && !walking) { job[id] = STICK; walking = true; float r = 1.35f * u(); cx = Math.max(r, x); cy = Math.min(getHeight() - r, y); walk(x, y); }
                break; }
            case MotionEvent.ACTION_MOVE:
                for (int j = 0; j < e.getPointerCount(); j++) {
                    int d = Math.min(e.getPointerId(j), 31); float x = e.getX(j), y = e.getY(j);
                    if (job[d] == STICK) walk(x, y);
                    else if (job[d] >= 0) { // a finger may slide from one button to the next
                        int b = at(x, y); if (b != NONE && b != GEAR && b != START && b != job[d]) { held &= ~(1 << job[d]); job[d] = b; held |= 1 << b; } }
                }
                break;
            case MotionEvent.ACTION_UP: case MotionEvent.ACTION_POINTER_UP: { int j = job[id]; job[id] = NONE; if (j == STICK) stand(); else if (j >= 0) held &= ~(1 << j); if (what == MotionEvent.ACTION_UP) { held = 0; stand(); } break; }
            case MotionEvent.ACTION_CANCEL: letGo(); break;
        }
        tell(); invalidate();
        return true;
    }

    // ---- drawing
    private int was;
    private final android.graphics.Path arrow = new android.graphics.Path();
    private final RectF q = new RectF();
    @Override protected void onDraw(Canvas c) {
        float u = u(); int at = Stage.state();
        if (at != was) { was = at; letGo(); }
        if (!hidden && at != 0 && kind != OFF && !open) ring(c, walking ? cx : 2.4f * u, walking ? cy : getHeight() - 3.35f * u, u);
        for (int b = 0; b < COUNT; b++) if (there(b) && !open) button(c, b, x(b), y(b), size(b), (held >> b & 1) != 0);
        if (meter) { p.setTypeface(Typeface.MONOSPACE); p.setTextAlign(Paint.Align.LEFT); p.setTextSize(u * .3f); p.setColor(Look.WHITE); c.drawText(Stage.speed(0) / 10f + " / s   " + Stage.speed(1) + " lines", 1.6f * u, .55f * u, p); }
        if (open) board(c);
        postInvalidateDelayed(100);       // whether a match runs comes from the game: look again a few times a second
    }
    /** a face-off circle with its red dot, and a puck that goes where the thumb goes */
    private void ring(Canvas c, float x, float y, float u) {
        float r = 1.25f * u; p.setStyle(Paint.Style.FILL); p.setColor(walking ? 0x50e9f1f6 : 0x30e9f1f6); c.drawCircle(x, y, r, p);
        p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(u * .07f); p.setColor(0xc0c8202c); c.drawCircle(x, y, r, p);
        // the little lines at the edge of the circle where the players stand
        p.setStrokeWidth(u * .05f); for (int s = -1; s < 2; s += 2) for (int t = -1; t < 2; t += 2) c.drawLine(x + s * r, y + t * u * .17f, x + s * (r + .2f * u), y + t * u * .17f, p);
        p.setStyle(Paint.Style.FILL); p.setColor(0xc0c8202c); c.drawCircle(x, y, u * .14f, p);
        float nx = x + (walking ? sx : 0) * u * .85f, ny = y + (walking ? sy : 0) * u * .85f, k = u * .5f;
        p.setColor(0xff000000); q.set(nx - k, ny - k * .82f, nx + k, ny + k * 1.06f); c.drawOval(q, p); p.setColor(walking ? 0xff33373f : 0xff24272d); q.set(nx - k, ny - k, nx + k, ny + k * .88f); c.drawOval(q, p);
        p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(u * .035f); p.setColor(walking ? 0xffe9f1f6 : 0x90e9f1f6); q.set(nx - k * .68f, ny - k * .7f, nx + k * .68f, ny + k * .58f); c.drawOval(q, p);
    }
    private void button(Canvas c, int b, float x, float y, float r, boolean down) {
        int ink = INK[b]; boolean yellow = ink == Look.YELLOW;
        p.setStyle(Paint.Style.FILL); p.setColor(b == GEAR ? 0x50101014 : down ? 0xf0000000 | ink & 0xffffff : 0xb0101319); c.drawCircle(x, y, r, p);
        p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(r * .13f); p.setColor(b == GEAR ? 0x908b95a3 : down ? Look.WHITE : 0xe0000000 | ink & 0xffffff); c.drawCircle(x, y, r * .93f, p);
        p.setStyle(Paint.Style.FILL); p.setColor(down && yellow ? Look.RUBBER : Look.WHITE);
        if (b == GEAR) { p.setColor(0xb0f4f1ea); for (int i = -1; i < 2; i++) { c.drawRect(x - r * .5f, y + i * r * .32f - r * .05f, x + r * .5f, y + i * r * .32f + r * .05f, p); c.drawCircle(x + (i == 0 ? -.2f : .22f) * r, y + i * r * .32f, r * .13f, p); } return; }
        String t = NAME[Stage.state() == 2 ? 0 : 1][b];
        if (t.isEmpty()) { c.save(); c.rotate(b == LINES ? 0 : b == ATTACK ? -90 : 90, x, y); arrow.rewind(); arrow.moveTo(x, y - r * .5f); arrow.lineTo(x - r * .45f, y + r * .3f); arrow.lineTo(x + r * .45f, y + r * .3f); arrow.close(); c.drawPath(arrow, p); c.restore(); return; }
        p.setTypeface(Look.BIG); p.setTextAlign(Paint.Align.CENTER); float s = r * (t.length() < 3 ? .9f : .72f); p.setTextSize(s); float w = p.measureText(t); if (w > r * 1.5f) p.setTextSize(s *= r * 1.5f / w); c.drawText(t, x, y + s * .36f, p);
    }

    // ---- the board: a rink from above, the settings lie on the ice
    private static final String[] ROW = { "TOUCH CONTROLS", "MATCH PICTURE", "SHARPNESS", "LOUDNESS", "PASS AND SHOOT", "SPEED DISPLAY" };
    private static final String[][] PICK = { { "FULL", "BASIC", "OFF" }, { "WHOLE SCREEN", "4 : 3" }, { "BY ITSELF", "FINE", "MIDDLE", "FAST" }, null, { "NORMAL", "FLIPPED" }, { "ON", "OFF" } };
    private static final int[] FINE = { 0, 1080, 720, 480 };
    private int picked(int row) { switch (row) { case 0: return kind; case 1: return broad ? 0 : 1; case 2: return fine == 0 ? 0 : fine >= 1000 ? 1 : fine >= 700 ? 2 : 3; case 4: return flip ? 1 : 0; default: return meter ? 0 : 1; } }
    private int row;       // where a controller stands on the board
    private boolean led;
    void open(boolean on) { if (on) letGo(); open = on; led = false; stage.still(on); invalidate(); }
    RectF cell(int k, int i, int n) { float u = u(), x = getWidth() / 2f - 1.5f * u, w = 7.7f * u, y = getHeight() / 2f - 2.3f * u + k * .8f * u; q.set(x + w * i / n + .07f * u, y, x + w * (i + 1) / n - .07f * u, y + .64f * u); return q; }
    private RectF foot() { float u = u(), x = getWidth() / 2f, y = getHeight() / 2f + 2.75f * u; q.set(x - 3.2f * u, y, x + 3.2f * u, y + .8f * u); return q; }
    private final android.graphics.Path edge = new android.graphics.Path();
    private void board(Canvas c) {
        float u = u(), w = getWidth() / 2f, h = getHeight() / 2f;
        c.drawColor(0xb0060c18);
        RectF r = new RectF(w - 7.4f * u, h - 4.1f * u, w + 7.4f * u, h + 4.0f * u); float k = 1.5f * u;
        p.setStyle(Paint.Style.FILL); p.setColor(Look.ICE); c.drawRoundRect(r, k, k, p);
        // the lines under the ice
        edge.rewind(); edge.addRoundRect(r, k, k, android.graphics.Path.Direction.CW); c.save(); c.clipPath(edge);
        p.setColor(0x30c8202c); c.drawRect(w - .09f * u, r.top, w + .09f * u, r.bottom, p); p.setColor(0x302a5fb0); c.drawRect(w - 3.3f * u, r.top, w - 3.02f * u, r.bottom, p); c.drawRect(w + 3.02f * u, r.top, w + 3.3f * u, r.bottom, p);
        p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(.07f * u); p.setColor(0x302a5fb0); c.drawCircle(w, h, 1.5f * u, p); p.setColor(0x30c8202c); c.drawLine(w - 6.3f * u, r.top, w - 6.3f * u, r.bottom, p); c.drawLine(w + 6.3f * u, r.top, w + 6.3f * u, r.bottom, p); c.restore();
        // the boards: white with a red rail on top and the yellow kick plate inside
        p.setStrokeWidth(.24f * u); p.setColor(0xffffffff); c.drawRoundRect(r, k, k, p); p.setStrokeWidth(.07f * u); p.setColor(Look.RED); r.inset(-.14f * u, -.14f * u); c.drawRoundRect(r, k + .14f * u, k + .14f * u, p); p.setColor(Look.YELLOW); r.inset(.28f * u, .28f * u); c.drawRoundRect(r, k - .14f * u, k - .14f * u, p);
        p.setStyle(Paint.Style.FILL); p.setTypeface(Look.BIG); p.setTextAlign(Paint.Align.LEFT); p.setTextSize(u * .72f); p.setColor(Look.NAVY); c.drawText("SETTINGS", w - 6.2f * u, h - 2.85f * u, p);
        for (int i = 0; i < ROW.length; i++) {
            RectF q = cell(i, 0, 1); p.setTypeface(Look.SMALL); p.setTextAlign(Paint.Align.LEFT); p.setTextSize(u * .44f); p.setColor(led && row == i ? Look.RED : Look.NAVY); c.drawText(ROW[i], w - 6.2f * u, q.centerY() + u * .16f, p);
            if (PICK[i] != null) for (int j = 0; j < PICK[i].length; j++) choice(c, cell(i, j, PICK[i].length), PICK[i][j], picked(i) == j);
            else { choice(c, cell(i, 0, 4), "\u2212", false); choice(c, cell(i, 3, 4), "+", false); q = cell(i, 0, 1); p.setTextAlign(Paint.Align.CENTER); p.setTextSize(u * .46f); p.setColor(Look.NAVY); c.drawText(loud + " %", q.centerX(), q.centerY() + u * .16f, p); }
        }
        RectF f = foot(); Look.plate(c, p, f, u * .2f, Look.RED, Look.WHITE); p.setTypeface(Look.BIG); p.setTextAlign(Paint.Align.CENTER); p.setTextSize(u * .44f); p.setColor(Look.WHITE); c.drawText("BACK TO THE GAME", f.centerX(), f.centerY() + u * .16f, p);
    }
    private void choice(Canvas c, RectF q, String t, boolean on) { float u = u(); Look.plate(c, p, q, u * .16f, on ? Look.RUBBER : 0xe0ffffff, on ? 0xff4a515c : 0xff9fb2c4); p.setTypeface(Look.BIG); p.setTextAlign(Paint.Align.CENTER); p.setTextSize(u * .4f); p.setColor(on ? Look.WHITE : 0xff46597a); c.drawText(t, q.centerX(), q.centerY() + u * .145f, p); }
    private void pick(int k, int i) {
        switch (k) {
            case 0: kind = i; hidden = false; break;
            case 1: broad = i == 0; break;
            case 2: fine = FINE[i]; break;
            case 3: loud = Math.max(0, Math.min(200, loud + (i == 0 ? -10 : i == 3 ? 10 : 0))); break;
            case 4: flip = i == 1; break;
            case 5: meter = i == 0; break;
        }
        keep();
    }
    private void board(float x, float y) {
        if (foot().contains(x, y)) { open(false); return; }
        for (int k = 0; k < ROW.length; k++) { int n = PICK[k] != null ? PICK[k].length : 4; for (int i = 0; i < n; i++) if (cell(k, i, n).contains(x, y)) { performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); pick(k, i); return; } }
    }
    /** the same with a controller */
    void steer(int key) {
        int v = Joy.does(key, false), n = PICK[row] != null ? PICK[row].length : 4; if (!led) { led = true; if (v != Joy.B && v != Joy.START && v != Joy.CDOWN) { invalidate(); return; } }
        if (v == Joy.UP) row = (row + ROW.length - 1) % ROW.length; else if (v == Joy.DOWN) row = (row + 1) % ROW.length;
        else if (v == Joy.LEFT || v == Joy.RIGHT || v == Joy.A) { boolean back = v == Joy.LEFT; if (PICK[row] == null) pick(row, back ? 0 : 3); else { boolean h = hidden; pick(row, (picked(row) + (back ? n - 1 : 1)) % n); hidden = h; } }
        else if (v == Joy.B || v == Joy.START || v == Joy.CDOWN) open(false);
        invalidate();
    }
}
