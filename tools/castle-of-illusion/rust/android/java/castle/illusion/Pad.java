package castle.illusion;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.view.HapticFeedbackConstants;
import android.view.MotionEvent;
import android.view.View;

/** The touch buttons: a cross on the left, 1 and 2 on the right, pause in the corner. */
public class Pad extends View {
    private final Game game;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final RectF r = new RectF();
    private final Rect picture = new Rect();
    float crossX, crossY, crossR, oneX, oneY, twoX, twoY, buttonR, pauseX, pauseY, pauseR;
    private float knobX, knobY;
    private boolean hidden;
    private int before;

    public Pad(Context c, Game g) { super(c); game = g; p.setTextAlign(Paint.Align.CENTER); p.setTypeface(Typeface.DEFAULT_BOLD); }

    @Override protected void onSizeChanged(int w, int h, int ow, int oh) {
        float dp = getResources().getDisplayMetrics().density, small = Math.min(w, h);
        // thumb size: larger on a tablet, but never so large that a phone's picture is covered
        crossR = Math.min(96 * dp, small * .21f);
        Game.fit(w, h, picture);
        // sideways on a tablet: beside the picture rather than on it
        if (w >= h) crossR = Math.min(crossR, Math.max(64 * dp, picture.left / 2f - 8 * dp));
        buttonR = crossR * .47f;
        pauseR = Math.max(20 * dp, crossR * .25f);
        float edge = 10 * dp + crossR;
        crossX = edge;
        // sideways: above the line with power, tries and score; upright: below the picture
        crossY = w >= h ? Math.min(h - edge, h * .66f) : Math.min(h - edge * 1.15f, Math.max(picture.bottom + edge, h * .74f));
        twoX = w - 10 * dp - buttonR;
        twoY = crossY - crossR * .38f;
        oneX = twoX - buttonR * 2.15f;
        oneY = crossY + crossR * .38f;
        pauseX = w - 14 * dp - pauseR;
        pauseY = 14 * dp + pauseR;
    }

    void hide() { if (!hidden) { hidden = true; letGo(); } }
    void letGo() { game.fingers = 0; before = 0; knobX = knobY = 0; invalidate(); }

    /** What a finger at this place presses. */
    int at(float x, float y, boolean first) {
        float dx = x - crossX, dy = y - crossY, d = (float) Math.hypot(dx, dy);
        if (x < getWidth() / 2f) {
            if (d > crossR * 1.9f && first) return 0;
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
        if (Math.min(one, two) > buttonR * 1.7f) return 0;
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
        p.setColor(0x5a1b1830);
        c.drawCircle(crossX, crossY, crossR, p);
        p.setColor(0x9a5a5290);
        float a = crossR * .86f, b = crossR * .3f, n = crossR * .1f;
        r.set(crossX - a, crossY - b, crossX + a, crossY + b); c.drawRoundRect(r, n, n, p);
        r.set(crossX - b, crossY - a, crossX + b, crossY - b); c.drawRoundRect(r, n, n, p);
        r.set(crossX - b, crossY + b, crossX + b, crossY + a); c.drawRoundRect(r, n, n, p);
        p.setColor(0xb4b9b0ee);
        c.drawCircle(crossX + knobX, crossY + knobY, crossR * .24f, p);
        round(c, oneX, oneY, "1", (before & Game.ONE) != 0);
        round(c, twoX, twoY, "2", (before & Game.TWO) != 0);
        p.setColor(0x7a1b1830);
        c.drawCircle(pauseX, pauseY, pauseR, p);
        p.setColor(0xc8e9e4f5);
        float t = pauseR * .16f, g = pauseR * .2f, k = pauseR * .42f;
        c.drawRect(pauseX - g - t, pauseY - k, pauseX - g + t, pauseY + k, p);
        c.drawRect(pauseX + g - t, pauseY - k, pauseX + g + t, pauseY + k, p);
    }
    private void round(Canvas c, float x, float y, String s, boolean on) {
        p.setColor(on ? 0xe0d8557f : 0x9a8c3558);
        c.drawCircle(x, y, buttonR, p);
        p.setColor(0xe0ffe9f1);
        p.setTextSize(buttonR * .8f);
        c.drawText(s, x, y + buttonR * .28f, p);
    }
}
