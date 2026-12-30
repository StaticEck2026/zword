package nfl.challenge;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.view.MotionEvent;
import android.view.View;
import java.util.ArrayList;

/** The page that says why the game cannot go on. */
public class Cover extends View {
    private final Main main;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final RectF button = new RectF();
    private String text = "";
    Cover(Main m) { super(m); main = m; }
    void say(String t) { text = t; invalidate(); }

    @Override protected void onDraw(Canvas c) {
        float w = getWidth(), h = getHeight(), u = Math.min(w / 16, h / 9);
        c.drawColor(0xff0a0a0c);
        p.setColor(0xff06170b); c.drawRect(new RectF(w / 2 - 7.2f * u, h / 2 - 4 * u, w / 2 + 7.2f * u, h / 2 + 4 * u), p);
        p.setTypeface(Typeface.DEFAULT_BOLD); p.setTextAlign(Paint.Align.LEFT); p.setTextSize(u * .9f); p.setColor(0xffffc72c); c.drawText("THE GAME HAS STOPPED", w / 2 - 6.7f * u, h / 2 - 2.8f * u, p);
        float size = text.length() > 400 ? u * .24f : u * .42f; p.setTypeface(Typeface.SANS_SERIF); p.setTextSize(size); p.setColor(0xffd0ccc4);
        float y = h / 2 - 1.8f * u;
        for (String l : lines(text, 13.4f * u)) { if (y > h / 2 + 2.1f * u) break; c.drawText(l, w / 2 - 6.7f * u, y, p); y += size * 1.35f; }
        button.set(w / 2 - 2.4f * u, h / 2 + 2.4f * u, w / 2 + 2.4f * u, h / 2 + 3.5f * u);
        p.setColor(0xffffc72c); c.drawRect(button, p);
        p.setTypeface(Typeface.DEFAULT_BOLD); p.setTextAlign(Paint.Align.CENTER); p.setTextSize(u * .6f); p.setColor(0xff10160f); c.drawText("CLOSE", w / 2, h / 2 + 3.17f * u, p);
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
    @Override public boolean onTouchEvent(MotionEvent e) { if (e.getAction() == MotionEvent.ACTION_UP && button.contains(e.getX(), e.getY())) main.finish(); return true; }
}
