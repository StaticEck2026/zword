package hockey.ninetynine;

import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;

/** How everything of the app looks: ice, the blue and red of its lines, rubber black, and capitals like on a jersey. */
class Look {
    static final Typeface BIG = Typeface.create("sans-serif-condensed", Typeface.BOLD), SMALL = BIG;
    static final int ICE = 0xffe9f1f6, NAVY = 0xff14284b, RED = 0xffc8202c, LINE = 0xff2a5fb0, YELLOW = 0xffe8b21c, WHITE = 0xfff6f9fb, RUBBER = 0xff15171b;
    /** a small plate like a puck from the side: flat, with round corners */
    static void plate(Canvas c, Paint p, RectF r, float round, int fill, int edge) {
        p.setStyle(Paint.Style.FILL); p.setColor(fill); c.drawRoundRect(r, round, round, p);
        p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(Math.max(2, round * .2f)); p.setColor(edge); c.drawRoundRect(r, round, round, p);
        p.setStyle(Paint.Style.FILL);
    }
}
