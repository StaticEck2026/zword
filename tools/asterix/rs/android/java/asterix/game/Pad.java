package asterix.game;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.view.HapticFeedbackConstants;
import android.view.MotionEvent;
import android.view.View;

/** The touch buttons: a cross on the left, 1 and 2 on the right, pause and the switches for the television look and for the soft distance in the corner. */
public class Pad extends View {
    private final Game game;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final RectF r = new RectF();
    private final Rect picture = new Rect();
    float crossX, crossY, crossR, oneX, oneY, twoX, twoY, buttonR, pauseX, pauseY, pauseR, crtX, dofX, crtY, crtW, crtH;
    private float knobX, knobY;
    private boolean hidden;
    private int before;

    public Pad(Context c, Game g) { super(c); game = g; p.setTextAlign(Paint.Align.CENTER); p.setTypeface(Typeface.DEFAULT_BOLD); }

    @Override protected void onSizeChanged(int w, int h, int ow, int oh) {
        float dp = getResources().getDisplayMetrics().density, small = Math.min(w, h);
        // thumb size: as wide as a thumb can roll, on a tablet and on a phone alike; it may lie on the picture, one can see through it
        crossR = Math.min(124 * dp, small * .25f);
        Game.fit(w, h, 320, 180, true, picture);
        buttonR = crossR * .56f;
        pauseR = Math.max(24 * dp, crossR * .24f);
        float side = Math.min(26 * dp, w * .02f);
        crossX = side + crossR;
        // sideways: well above the lower edge, where the thumbs are when one holds the tablet; upright: below the picture
        crossY = w >= h ? h - crossR - h * .17f : Math.min(h - crossR - h * .10f, Math.max(picture.bottom + crossR + 10 * dp, h * .68f));
        twoX = w - side - buttonR;
        twoY = crossY - crossR * .46f;
        oneX = twoX - buttonR * 2.1f;
        oneY = crossY + crossR * .40f;
        // the switches: in the corner, where the screen has room beside the picture, else below the row of figures, so that it hides none of them
        crtW = 32 * dp; crtH = 15 * dp;
        crtX = w - 8 * dp - crtW;
        dofX = crtX - 2 * crtW - 8 * dp;
        boolean covers = w >= h && picture.right - picture.width() * .03f > crtX - crtW && picture.top < 34 * dp;
        crtY = covers ? picture.top + picture.height() * .15f + crtH : 6 * dp + crtH;
        pauseX = w - 12 * dp - pauseR;
        pauseY = Math.max(crtY + crtH + 10 * dp + pauseR, w >= h && picture.right > pauseX - pauseR ? picture.top + picture.height() * .15f + pauseR : 0);
    }

    /** Switches the look of an old television on or off and remembers it. */
    void crt(boolean on) {
        game.crt = on;
        keep("tv", on);
    }
    /** The same for what is far away: a little out of focus or not. */
    void dof(boolean on) {
        game.dof = on;
        keep("dof", on);
    }
    private void keep(String name, boolean on) {
        getContext().getSharedPreferences("look", Context.MODE_PRIVATE).edit().putBoolean(name, on).apply();
        invalidate();
    }

    void hide() { if (!hidden) { hidden = true; letGo(); } }
    void letGo() { game.fingers = 0; before = 0; knobX = knobY = 0; invalidate(); }

    /** What a finger at this place presses. */
    int at(float x, float y, boolean first) {
        float dx = x - crossX, dy = y - crossY, d = (float) Math.hypot(dx, dy);
        if (x < getWidth() / 2f) {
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
        double one = Math.hypot(x - oneX, y - oneY), two = Math.hypot(x - twoX, y - twoY);
        if (Math.min(one, two) > buttonR * 1.6f) return 0;
        // between the two: both
        if (Math.abs(one - two) < buttonR * .22f) return Game.ONE | Game.TWO;
        return one < two ? Game.ONE : Game.TWO;
    }

    @Override public boolean onTouchEvent(MotionEvent e) {
        int what = e.getActionMasked(), which = e.getActionIndex();
        if (hidden) { hidden = false; invalidate(); return true; }
        boolean press = what == MotionEvent.ACTION_DOWN || what == MotionEvent.ACTION_POINTER_DOWN;
        if (press && Math.hypot(e.getX(which) - pauseX, e.getY(which) - pauseY) < pauseR * 1.5f) {
            game.once(Game.PAUSE);
            performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
        }
        float x = e.getX(which);
        if (press && x > dofX - crtW * 1.2f && x < crtX + crtW * 1.3f && Math.abs(e.getY(which) - crtY) < crtH * 1.4f) {
            if (x > (crtX + dofX) / 2) crt(!game.crt); else dof(!game.dof);
            performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
        }
        int b = 0;
        knobX = knobY = 0;
        if (what != MotionEvent.ACTION_UP && what != MotionEvent.ACTION_CANCEL)
            for (int i = 0; i < e.getPointerCount(); i++)
                if (what != MotionEvent.ACTION_POINTER_UP || i != which) b |= at(e.getX(i), e.getY(i), press && i == which);
        if ((b & ~before & (Game.ONE | Game.TWO)) != 0) performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
        before = b;
        game.fingers = b;
        invalidate();
        return true;
    }

    @Override protected void onDraw(Canvas c) {
        if (hidden) return;
        p.setStyle(Paint.Style.FILL);
        p.setColor(0x401b1830);
        c.drawCircle(crossX, crossY, crossR, p);
        p.setColor(0x745a5290);
        float a = crossR * .86f, b = crossR * .3f, n = crossR * .1f;
        r.set(crossX - a, crossY - b, crossX + a, crossY + b); c.drawRoundRect(r, n, n, p);
        r.set(crossX - b, crossY - a, crossX + b, crossY - b); c.drawRoundRect(r, n, n, p);
        r.set(crossX - b, crossY + b, crossX + b, crossY + a); c.drawRoundRect(r, n, n, p);
        p.setColor(0xa0b9b0ee);
        c.drawCircle(crossX + knobX, crossY + knobY, crossR * .24f, p);
        round(c, oneX, oneY, "1", (before & Game.ONE) != 0);
        round(c, twoX, twoY, "2", (before & Game.TWO) != 0);
        p.setColor(0x7a1b1830);
        c.drawCircle(pauseX, pauseY, pauseR, p);
        toggle(c, crtX, "CRT", game.crt);
        toggle(c, dofX, "DOF", game.dof);
        rim(c, crossX, crossY, crossR);
        rim(c, oneX, oneY, buttonR);
        rim(c, twoX, twoY, buttonR);
        rim(c, pauseX, pauseY, pauseR);
        p.setColor(0xc8e9e4f5);
        float t = pauseR * .16f, g = pauseR * .2f, k = pauseR * .42f;
        c.drawRect(pauseX - g - t, pauseY - k, pauseX - g + t, pauseY + k, p);
        c.drawRect(pauseX + g - t, pauseY - k, pauseX + g + t, pauseY + k, p);
    }
    private void round(Canvas c, float x, float y, String s, boolean on) {
        p.setColor(on ? 0xd0d8557f : 0x788c3558);
        c.drawCircle(x, y, buttonR, p);
        p.setColor(0xe0ffe9f1);
        p.setTextSize(buttonR * .8f);
        c.drawText(s, x, y + buttonR * .28f, p);
    }

    /** a switch: a small plate with its name, lit when it is on */
    private void toggle(Canvas c, float x, String name, boolean on) {
        r.set(x - crtW, crtY - crtH, x + crtW, crtY + crtH);
        p.setColor(on ? 0xb0276b4a : 0x8a1b1830);
        c.drawRoundRect(r, crtH * .55f, crtH * .55f, p);
        p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(Math.max(2, crtH * .1f)); p.setColor(on ? 0xd0b8ffd6 : 0x90f2ecff);
        c.drawRoundRect(r, crtH * .55f, crtH * .55f, p);
        p.setStyle(Paint.Style.FILL);
        c.drawCircle(x - crtW * .66f, crtY, crtH * .28f, p);
        p.setColor(on ? 0xffffffff : 0xc0e9e4f5); p.setTextSize(crtH * 1.05f);
        c.drawText(name, x + crtW * .16f, crtY + crtH * .37f, p);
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
