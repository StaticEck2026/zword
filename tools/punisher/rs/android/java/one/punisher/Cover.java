package one.punisher;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.view.MotionEvent;
import android.view.View;
import java.util.ArrayList;

/** The page before the game: where is the disc image? Also says what went wrong. */
public class Cover extends View {
    private final Main main;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final RectF button = new RectF();
    private String text;
    /** after this page only leaving is left */
    boolean last;
    Cover(Main m) { super(m); main = m; }
    void say(String t) { text = t; invalidate(); }
    void go() { if (last) main.finish(); else main.choose(); }

    @Override protected void onDraw(Canvas c) {
        float w = getWidth(), h = getHeight(), u = Math.min(w / 16, h / 9);
        c.drawColor(0xff0c0c0d);
        Look.plate(c, p, new RectF(w / 2 - 7.2f * u, h / 2 - 4 * u, w / 2 + 7.2f * u, h / 2 + 4 * u), u * .16f, 0xff18181a, 0xff3a3a3d);
        p.setStyle(Paint.Style.FILL); p.setColor(0xffa01818); c.drawRect(w / 2 - 7.2f * u, h / 2 - 2.55f * u, w / 2 + 7.2f * u, h / 2 - 2.45f * u, p);
        p.setTypeface(Look.STENCIL); p.setTextAlign(Paint.Align.LEFT); p.setTextSize(u); p.setColor(0xfff0ece2); c.drawText("PUNISHER ONE", w / 2 - 6.7f * u, h / 2 - 2.85f * u, p);
        String t = text != null ? text : "The app holds the game's program, the pictures and sounds come from your own disc image.\n\nTap the button and choose the game's .iso file on this tablet. You only do this once.";
        float size = t.length() > 400 ? u * .24f : u * .48f; p.setTypeface(Typeface.SANS_SERIF); p.setTextSize(size); p.setColor(0xffd0ccc4);
        float y = h / 2 - 1.75f * u;
        for (String l : lines(t, 13.4f * u)) { if (y > h / 2 + 2.1f * u) break; c.drawText(l, w / 2 - 6.7f * u, y, p); y += size * 1.35f; }
        button.set(w / 2 - 3.4f * u, h / 2 + 2.35f * u, w / 2 + 3.4f * u, h / 2 + 3.55f * u);
        Look.plate(c, p, button, u * .12f, 0xff8c1414, 0xffd84a3a);
        p.setTypeface(Look.STENCIL); p.setTextAlign(Paint.Align.CENTER); p.setTextSize(u * .56f); p.setColor(0xfffff6ea); c.drawText(last ? "CLOSE" : "CHOOSE THE DISC IMAGE", w / 2, h / 2 + 3.15f * u, p);
    }
    private ArrayList<String> lines(String t, float wide) {
        ArrayList<String> o = new ArrayList<>();
        for (String part : t.split("\n", -1)) {
            String l = "";
            for (String s : part.split(" ")) { String q = l.isEmpty() ? s : l + " " + s; if (p.measureText(q) > wide && !l.isEmpty()) { o.add(l); l = s; } else l = q; }
            o.add(l);
        }
        return o;
    }
    @Override public boolean onTouchEvent(MotionEvent e) { if (e.getAction() == MotionEvent.ACTION_UP && button.contains(e.getX(), e.getY())) go(); return true; }
}
