package one.punisher;

import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;

/** Dark metal plates with bright edges, as all buttons and boards of the app have them. */
class Look {
    static final Typeface STENCIL = Typeface.create("sans-serif-condensed", Typeface.BOLD);
    static void plate(Canvas c, Paint p, RectF r, float round, int fill, int edge) {
        p.setStyle(Paint.Style.FILL); p.setColor(fill); c.drawRoundRect(r, round, round, p);
        p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(Math.max(2, Math.min(r.height() / 28, round * .4f))); p.setColor(edge); c.drawRoundRect(r, round, round, p);
        p.setStyle(Paint.Style.FILL);
    }
}
