package digger.rock;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.view.HapticFeedbackConstants;
import android.view.MotionEvent;
import android.view.View;

/** The touch buttons: a cross on the left, B and A on the right; in the corner start, the next tool, the settings and the switch for the television look. */
public class Pad extends View {
    private final Game game;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint dots = new Paint();
    private final android.graphics.Bitmap[] buttons = Game.buttons();
    private final RectF r = new RectF();
    private final Rect picture = new Rect(), seen = new Rect();
    float crossX, crossY, crossR, oneX, oneY, twoX, twoY, buttonR, pauseX, pauseY, pauseR, crtX, crtY, crtW, crtH, setX, setW, teamX, teamY, teamW;
    /** how the touch controls look: of stone, plain, or not there at all */
    static final int STONE = 0, BASIC = 1, OFF = 2;
    int touch;
    /** a controller's A and B the other way round */
    boolean flip;
    /** the board with the settings, while it is open */
    boolean open;
    final RectF board = new RectF();
    private float knobX, knobY;
    boolean hidden;
    private int before;

    public Pad(Context c, Game g) { super(c); game = g; p.setTextAlign(Paint.Align.CENTER); p.setTypeface(Typeface.DEFAULT_BOLD); dots.setFilterBitmap(false); dots.setAntiAlias(false);
        touch = c.getSharedPreferences("look", Context.MODE_PRIVATE).getInt("touch", STONE);
        flip = c.getSharedPreferences("look", Context.MODE_PRIVATE).getBoolean("flip", false); }

    @Override protected void onSizeChanged(int w, int h, int ow, int oh) {
        float dp = getResources().getDisplayMetrics().density, small = Math.min(w, h);
        // thumb size: as wide as a thumb can roll, on a tablet and on a phone alike; it may lie on the picture, one can see through it
        crossR = 32 * Math.max(1, Math.round(Math.min(124 * dp, small * .25f) / 32));
        Game.fit(w, h, Game.WIDE, Game.TALL, true, picture);
        buttonR = crossR * 18 / 32;
        pauseR = 10.5f * Math.max(1, Math.round(Math.max(24 * dp, crossR * .24f) / 10.5f));
        float side = Math.min(26 * dp, w * .02f);
        crossX = side + crossR;
        // sideways: well above the lower edge, where the thumbs are when one holds the tablet; upright: below the picture
        crossY = w >= h ? h - crossR - h * .17f : Math.min(h - crossR - h * .10f, Math.max(picture.bottom + crossR + 10 * dp, h * .68f));
        twoX = w - side - buttonR;
        twoY = crossY - crossR * .46f;
        oneX = twoX - buttonR * 2.1f;
        oneY = crossY + crossR * .40f;
        // the switch for the television look: in the corner; the game shows its figures on the left
        // every dot of theirs as large as the next
        float dot = Math.max(1, Math.round(2 * dp));
        crtW = 18 * dot; crtH = 8.5f * dot;
        crtX = w - 8 * dp - crtW;
        setW = 9.5f * dot; setX = crtX - crtW - 5 * dp - setW;
        float z = Math.max(1, (float) Math.floor(Math.min(Math.min(w * .94f / 168, h * .96f / 172), Math.max(3, small / 180))));
        board.set((int) (w / 2f - 84 * z), (int) (h / 2f - 86 * z), (int) (w / 2f - 84 * z) + 168 * z, (int) (h / 2f - 86 * z) + 172 * z);
        // above the picture if there is room, otherwise below the panel: the score stays free
        float below = picture.top + picture.height() * 48 / 216f;
        crtY = picture.top >= 2 * crtH + 6 * dp ? (picture.top - 2 * dp) / 2f : below + crtH;
        pauseX = w - 12 * dp - pauseR;
        pauseY = Math.max(crtY + crtH + 8 * dp, below) + pauseR;
        // a low screen: the round buttons stay clear of those in the corner
        float free = pauseY + pauseR + buttonR + 6 * dp;
        if (twoY < free) { oneY = Math.min(h - buttonR - 4 * dp, oneY + (free - twoY) * .6f); twoY = free; }
        teamW = 20 * dot;
        teamX = pauseX - pauseR - 10 * dp - teamW; teamY = pauseY;
    }

    /** Switches the look of an old television on or off and remembers it. */
    void crt(boolean on) {
        game.crt = on;
        getContext().getSharedPreferences("look", Context.MODE_PRIVATE).edit().putBoolean("tv", on).apply();
        game.again();
        invalidate();
    }
    /** The same for the soft distance. */
    void dof(boolean on) {
        game.dof = on;
        getContext().getSharedPreferences("look", Context.MODE_PRIVATE).edit().putBoolean("dof", on).apply();
        game.next();
        invalidate();
    }
    /** Jump and hit change places on a controller; fingers and keyboard stay as they are. What is held down at that moment counts as let go. */
    void flip(boolean on) {
        flip = on; game.keys = 0;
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
    private boolean onTeam(float x, float y) { return Math.abs(x - teamX) < teamW * 1.05f && Math.abs(y - teamY) < crtH * 1.5f; }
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
        if (onTeam(x, y)) return Game.SELECT;
        if (onCrt(x, y) || onSettings(x, y) || touch == OFF) return 0;   // those are no buttons of the game
        double one = Math.hypot(x - oneX, y - oneY), two = Math.hypot(x - twoX, y - twoY);
        if (Math.min(one, two) > buttonR * 1.6f) return 0;
        // between the two: both
        if (Math.abs(one - two) < buttonR * .22f) return Game.FIRE | Game.JUMP;
        return one < two ? Game.FIRE : Game.JUMP;
    }

    @Override public boolean onTouchEvent(MotionEvent e) {
        int what = e.getActionMasked(), which = e.getActionIndex();
        if (hidden) { hidden = false; invalidate(); return true; }
        if (open) {
            if (what != MotionEvent.ACTION_DOWN) return true;
            float z = board.width() / 168;
            int c = Game.choice((int) Math.floor((e.getX() - board.left) / z), (int) Math.floor((e.getY() - board.top) / z));
            if (c >= 1 && c <= 3) touch(c - 1);
            if (c == 4 || c == 5) crt(c == 4);
            if (c == 6 || c == 7) dof(c == 6);
            if (c == 9 || c == 10) flip(c == 9);
            if (c == 8 || !board.contains(e.getX(), e.getY())) open(false);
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
        // a tap on a tool of the panel takes it
        if (press) {
            Game.fit(getWidth(), getHeight(), Game.WIDE, Game.TALL, game.crt, seen);
            int t = Game.tool((int) Math.floor((e.getX(which) - seen.left) * Game.WIDE / seen.width()), (int) Math.floor((e.getY(which) - seen.top) * Game.TALL / seen.height()));
            if (t != 0) { game.taken = t; performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY); }
        }
        int b = 0;
        knobX = knobY = 0;
        if (what != MotionEvent.ACTION_UP && what != MotionEvent.ACTION_CANCEL)
            for (int i = 0; i < e.getPointerCount(); i++)
                if (what != MotionEvent.ACTION_POINTER_UP || i != which) b |= at(e.getX(i), e.getY(i), press && i == which);
        if ((b & ~before & (Game.FIRE | Game.JUMP | Game.START | Game.SELECT)) != 0) performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY);
        before = b;
        game.fingers = b;
        invalidate();
        return true;
    }

    @Override protected void onDraw(Canvas c) {
        if (hidden) return;
        if (touch == BASIC) basic(c);
        if (touch == STONE) {
            dots.setAlpha(205);   // one can still see what is behind
            put(c, 4, crossX, crossY, crossR, crossR);
            put(c, 5, crossX + knobX, crossY + knobY, crossR * 9 / 32, crossR * 9 / 32);
            put(c, (before & Game.FIRE) != 0 ? 7 : 6, oneX, oneY, buttonR, buttonR);
            put(c, (before & Game.JUMP) != 0 ? 9 : 8, twoX, twoY, buttonR, buttonR);
            dots.setAlpha(255);
        }
        // those in the corner are made of the same wood as the panel
        put(c, game.crt ? 1 : 0, crtX, crtY, crtW, crtH);
        put(c, 3, setX, crtY, setW, crtH);
        put(c, 2, pauseX, pauseY, pauseR, pauseR);
        put(c, (before & Game.SELECT) != 0 ? 11 : 10, teamX, teamY, teamW, crtH);
        if (open) {
            c.drawColor(0x90000000);
            c.drawBitmap(buttons[12 + (flip ? 12 : 0) + 4 * touch + (game.dof ? 2 : 0) + (game.crt ? 1 : 0)], null, board, dots);
        }
    }
    private void put(Canvas c, int which, float x, float y, float w, float h) {
        r.set(Math.round(x - w), Math.round(y - h), Math.round(x - w) + 2 * w, Math.round(y - h) + 2 * h);
        c.drawBitmap(buttons[which], null, r, dots);
    }

    /** The plain look: circles one can see through. */
    private void basic(Canvas c) {
        p.setStyle(Paint.Style.FILL);
        p.setColor(0x40201408);
        c.drawCircle(crossX, crossY, crossR, p);
        p.setColor(0x74906038);
        float a = crossR * .86f, b = crossR * .3f, n = crossR * .1f;
        r.set(crossX - a, crossY - b, crossX + a, crossY + b); c.drawRoundRect(r, n, n, p);
        r.set(crossX - b, crossY - a, crossX + b, crossY - b); c.drawRoundRect(r, n, n, p);
        r.set(crossX - b, crossY + b, crossX + b, crossY + a); c.drawRoundRect(r, n, n, p);
        p.setColor(0xa0ffd078);
        c.drawCircle(crossX + knobX, crossY + knobY, crossR * .24f, p);
        round(c, oneX, oneY, "B", (before & Game.FIRE) != 0);
        round(c, twoX, twoY, "A", (before & Game.JUMP) != 0);
        rim(c, crossX, crossY, crossR);
        rim(c, oneX, oneY, buttonR);
        rim(c, twoX, twoY, buttonR);
    }
    private void round(Canvas c, float x, float y, String s, boolean on) {
        p.setColor(on ? 0xd0e06048 : 0x78903028);
        c.drawCircle(x, y, buttonR, p);
        p.setColor(0xe0ffe9f1);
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
