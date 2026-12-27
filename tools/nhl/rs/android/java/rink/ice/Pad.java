package rink.ice;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.view.HapticFeedbackConstants;
import android.view.MotionEvent;
import android.view.View;

/** The touch buttons: a cross on the left, the pucks A, B and C on the right; in the corner start, the settings and the switch for the television look. */
public class Pad extends View {
    private final Game game;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint dots = new Paint();
    private final android.graphics.Bitmap[] buttons = Game.buttons(getContext());
    private final RectF r = new RectF();
    private final Rect picture = new Rect();
    float crossX, crossY, crossR, aX, aY, bX, bY, cX, cY, buttonR, pauseX, pauseY, pauseR, crtX, crtY, crtW, crtH, setX, setW;
    /** how the touch controls look: of ice and rubber, plain, or not there at all */
    static final int ICE = 0, BASIC = 1, OFF = 2;
    int touch;
    /** a controller's B and C the other way round */
    boolean flip;
    /** the board with the settings, while it is open */
    boolean open;
    final RectF board = new RectF();
    private float knobX, knobY;
    boolean hidden;
    private int before;

    public Pad(Context c, Game g) { super(c); game = g; p.setTextAlign(Paint.Align.CENTER); p.setTypeface(Typeface.DEFAULT_BOLD); dots.setFilterBitmap(false); dots.setAntiAlias(false);
        touch = c.getSharedPreferences("look", Context.MODE_PRIVATE).getInt("touch", ICE);
        flip = c.getSharedPreferences("look", Context.MODE_PRIVATE).getBoolean("flip", false); }

    @Override protected void onSizeChanged(int w, int h, int ow, int oh) {
        float dp = getResources().getDisplayMetrics().density, small = Math.min(w, h);
        // thumb size: as wide as a thumb can roll, on a tablet and on a phone alike; it may lie on the picture, one can see through it
        crossR = 32 * Math.max(1, Math.round(Math.min(124 * dp, small * .25f) / 32));
        Game.fit(w, h, true, picture);
        buttonR = crossR * 18 / 32;
        pauseR = 10.5f * Math.max(1, Math.round(Math.max(24 * dp, crossR * .24f) / 10.5f));
        float side = Math.min(26 * dp, w * .02f);
        crossX = side + crossR;
        // sideways: well above the lower edge, where the thumbs are when one holds the tablet; upright: below the picture
        crossY = w >= h ? h - crossR - h * .17f : Math.min(h - crossR - h * .10f, Math.max(picture.bottom + crossR + 10 * dp, h * .68f));
        cX = w - side - buttonR;
        cY = crossY - crossR * .62f;
        bX = cX - buttonR * 1.95f;
        bY = crossY + crossR * .02f;
        aX = bX - buttonR * 1.95f;
        aY = crossY + crossR * .52f;
        // the three pucks stand in a triangle at the edge: A, needed least, does not lie on the ice, and on a narrow screen they do not reach the cross
        {
            bX = Math.max(Math.min(crossX + crossR + buttonR + 6 * dp, cX), cX - buttonR * 1.8f); aX = cX;
            float up = Math.max(buttonR * 1.04f, (float) Math.sqrt(Math.max(0, 4.1f * buttonR * buttonR - (cX - bX) * (cX - bX))));
            bY = Math.min(crossY, h - buttonR - up - 6 * dp); cY = bY - up; aY = bY + up;
        }
        aY = Math.min(aY, h - buttonR - 6 * dp);
        // the switch for the television look: in the corner
        // every dot of theirs as large as the next
        float dot = Math.max(1, Math.round(2 * dp));
        crtW = 18 * dot; crtH = 8.5f * dot;
        crtX = w - 8 * dp - crtW;
        setW = 9.5f * dot; setX = crtX - crtW - 5 * dp - setW;
        float z = Math.max(1, (float) Math.floor(Math.min(Math.min(w * .94f / 176, h * .96f / 166), Math.max(3, small / 180))));
        board.set((int) (w / 2f - 88 * z), (int) (h / 2f - 83 * z), (int) (w / 2f - 88 * z) + 176 * z, (int) (h / 2f - 83 * z) + 166 * z);
        // above the picture if there is room, otherwise in the corner of the screen
        crtY = picture.top >= 2 * crtH + 6 * dp ? (picture.top - 2 * dp) / 2f : 8 * dp + crtH;
        pauseX = w - 12 * dp - pauseR;
        pauseY = crtY + crtH + 8 * dp + pauseR;
        // a low screen: there the start button stands beside those in the corner, and the pucks have the edge to themselves
        if (cY - buttonR < pauseY + pauseR + 6 * dp) {
            pauseX = setX - setW - 8 * dp - pauseR; pauseY = Math.max(crtY, pauseR + 2 * dp);
            float lack = crtY + crtH + buttonR + 6 * dp - cY;
            if (lack > 0) { cY += lack; bY += lack; aY = Math.min(h - buttonR - 2 * dp, aY + lack); }
        }
    }

    /** Switches the look of an old television on or off and remembers it. */
    void crt(boolean on) {
        game.crt = on;
        getContext().getSharedPreferences("look", Context.MODE_PRIVATE).edit().putBoolean("tv", on).apply();
        game.again();
        invalidate();
    }
    /** The new rink or the old one. */
    void rink(boolean on) {
        game.rink = on;
        getContext().getSharedPreferences("look", Context.MODE_PRIVATE).edit().putBoolean("rink", on).apply();
        game.next();
        invalidate();
    }
    /** Pass and shoot change places on a controller; fingers and keyboard stay as they are. What is held down at that moment counts as let go. */
    void flip(boolean on) {
        flip = on; game.keys = game.keys2 = 0;
        getContext().getSharedPreferences("look", Context.MODE_PRIVATE).edit().putBoolean("flip", on).apply();
        invalidate();
    }
    void touch(int how) {
        touch = how; letGo();
        getContext().getSharedPreferences("look", Context.MODE_PRIVATE).edit().putInt("touch", how).apply();
    }
    /** Opens or closes the board with the settings; the game waits as long. */
    void open(boolean on) { open = on; game.still(on); letGo(); }

    /** Somebody plays with a controller or a keyboard: nothing on the screen is needed. A touch, or the controller going away, brings it back. */
    void hide() { if (!hidden) { if (open) open(false); hidden = true; letGo(); } }
    void show() { if (hidden) { hidden = false; invalidate(); } }
    void letGo() { game.fingers = 0; before = 0; knobX = knobY = 0; invalidate(); }

    private boolean onCrt(float x, float y) { return Math.abs(x - crtX) < crtW * 1.05f && Math.abs(y - crtY) < crtH * 1.4f; }
    private boolean onSettings(float x, float y) { return Math.abs(x - setX) < setW * 1.15f && Math.abs(y - crtY) < crtH * 1.4f; }
    private boolean onStart(float x, float y) { return Math.hypot(x - pauseX, y - pauseY) < pauseR * 1.3f; }
    /** What a finger at this place presses. */
    int at(float x, float y, boolean first) {
        float dx = x - crossX, dy = y - crossY, d = (float) Math.hypot(dx, dy);
        if (x < getWidth() / 2f) {
            if (touch == OFF) return 0;
            if (d > crossR * 2.1f && first) return 0;
            float k = Math.min(1, crossR * .52f / Math.max(d, 1));
            knobX = dx * k; knobY = dy * k;
            if (d < crossR * .16f) return 0;
            double w = Math.toDegrees(Math.atan2(dy, dx));
            int b = 0;
            if (Math.abs(w) < 62) b |= Game.RIGHT;
            if (Math.abs(w) > 118) b |= Game.LEFT;
            if (w > 38 && w < 142) b |= Game.DOWN;
            if (w < -38 && w > -142) b |= Game.UP;
            return b;
        }
        if (onStart(x, y)) return Game.START;
        if (onCrt(x, y) || onSettings(x, y) || touch == OFF) return 0;   // those are no buttons of the game
        double[] d3 = {Math.hypot(x - aX, y - aY), Math.hypot(x - bX, y - bY), Math.hypot(x - cX, y - cY)};
        int[] what = {Game.A, Game.B, Game.C};
        int near = d3[0] < d3[1] ? d3[0] < d3[2] ? 0 : 2 : d3[1] < d3[2] ? 1 : 2;
        if (d3[near] > buttonR * 1.6f) return 0;
        // between B and C: both
        if (near > 0 && Math.abs(d3[1] - d3[2]) < buttonR * .2f) return Game.B | Game.C;
        return what[near];
    }

    @Override public boolean onTouchEvent(MotionEvent e) {
        int what = e.getActionMasked(), which = e.getActionIndex();
        if (hidden) { hidden = false; invalidate(); return true; }
        if (open) {
            if (what != MotionEvent.ACTION_DOWN) return true;
            float z = board.width() / 176;
            int c = Game.choice((int) Math.floor((e.getX() - board.left) / z), (int) Math.floor((e.getY() - board.top) / z));
            if (c >= 1 && c <= 3) touch(c - 1);
            if (c == 4 || c == 5) crt(c == 4);
            if (c == 6 || c == 7) rink(c == 6);
            if (c == 8 || c == 9) flip(c == 8);
            if (c == 10 || !board.contains(e.getX(), e.getY())) open(false);
            if (c != 0) performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
            return true;
        }
        boolean press = what == MotionEvent.ACTION_DOWN || what == MotionEvent.ACTION_POINTER_DOWN;
        if (press && onCrt(e.getX(which), e.getY(which))) {
            crt(!game.crt);
            performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
        }
        if (press && onSettings(e.getX(which), e.getY(which))) {
            open(true);
            performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
            return true;
        }
        int b = 0;
        knobX = knobY = 0;
        if (what != MotionEvent.ACTION_UP && what != MotionEvent.ACTION_CANCEL)
            for (int i = 0; i < e.getPointerCount(); i++)
                if (what != MotionEvent.ACTION_POINTER_UP || i != which) b |= at(e.getX(i), e.getY(i), press && i == which);
        if ((b & ~before & (Game.A | Game.B | Game.C | Game.START)) != 0) performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
        before = b;
        game.fingers = b;
        invalidate();
        return true;
    }

    @Override protected void onDraw(Canvas c) {
        if (hidden) return;
        if (touch == BASIC) basic(c);
        if (touch == ICE) {
            dots.setAlpha(205);   // one can still see what is behind
            put(c, 4, crossX, crossY, crossR, crossR);
            put(c, 5, crossX + knobX, crossY + knobY, crossR * 9 / 32, crossR * 9 / 32);
            put(c, (before & Game.A) != 0 ? 7 : 6, aX, aY, buttonR, buttonR);
            put(c, (before & Game.B) != 0 ? 9 : 8, bX, bY, buttonR, buttonR);
            put(c, (before & Game.C) != 0 ? 11 : 10, cX, cY, buttonR, buttonR);
            dots.setAlpha(255);
        }
        // those in the corner belong to the score board
        put(c, game.crt ? 1 : 0, crtX, crtY, crtW, crtH);
        put(c, 3, setX, crtY, setW, crtH);
        put(c, 2, pauseX, pauseY, pauseR, pauseR);
        if (open) {
            c.drawColor(0x90000000);
            c.drawBitmap(buttons[12], null, board, dots);
            float z = board.width() / 176;
            boolean[] on = {touch == ICE, touch == BASIC, touch == OFF, game.crt, !game.crt, game.rink, !game.rink, flip, !flip, false};
            for (int i = 0; i < on.length; i++) { int[] k = Game.CHOICES[i]; r.set(board.left + k[0] * z, board.top + k[1] * z, board.left + (k[0] + k[2]) * z, board.top + (k[1] + 17) * z); c.drawBitmap(buttons[13 + 2 * i + (on[i] ? 1 : 0)], null, r, dots); }
        }
    }
    private void put(Canvas c, int which, float x, float y, float w, float h) {
        r.set(Math.round(x - w), Math.round(y - h), Math.round(x - w) + 2 * w, Math.round(y - h) + 2 * h);
        c.drawBitmap(buttons[which], null, r, dots);
    }

    /** The plain look: circles one can see through. */
    private void basic(Canvas c) {
        p.setStyle(Paint.Style.FILL);
        p.setColor(0x40081828);
        c.drawCircle(crossX, crossY, crossR, p);
        p.setColor(0x80c03044);
        float a = crossR * .86f, b = crossR * .3f, n = crossR * .1f;
        r.set(crossX - a, crossY - b, crossX + a, crossY + b); c.drawRoundRect(r, n, n, p);
        r.set(crossX - b, crossY - a, crossX + b, crossY - b); c.drawRoundRect(r, n, n, p);
        r.set(crossX - b, crossY + b, crossX + b, crossY + a); c.drawRoundRect(r, n, n, p);
        p.setColor(0xc0d8f0ff);
        c.drawCircle(crossX + knobX, crossY + knobY, crossR * .24f, p);
        round(c, aX, aY, "A", (before & Game.A) != 0);
        round(c, bX, bY, "B", (before & Game.B) != 0);
        round(c, cX, cY, "C", (before & Game.C) != 0);
        rim(c, crossX, crossY, crossR);
        rim(c, aX, aY, buttonR);
        rim(c, bX, bY, buttonR);
        rim(c, cX, cY, buttonR);
    }
    private void round(Canvas c, float x, float y, String s, boolean on) {
        p.setColor(on ? 0xd03868d8 : 0x78203c80);
        c.drawCircle(x, y, buttonR, p);
        p.setColor(0xe0f2faff);
        p.setTextSize(buttonR * .8f);
        c.drawText(s, x, y + buttonR * .28f, p);
    }

    /** a light edge, so that one finds the buttons on every kind of scenery */
    private void rim(Canvas c, float x, float y, float r) {
        p.setStyle(Paint.Style.STROKE);
        p.setStrokeWidth(Math.max(2, r * .045f));
        p.setColor(0x90f2ecff);
        c.drawCircle(x, y, r, p);
        p.setStyle(Paint.Style.FILL);
    }
}
