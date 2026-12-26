package asterix.game;

import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Rect;
import java.nio.ByteBuffer;

/**
 * The look of an old television: a curved picture tube, dark lines between the rows of dots, shaded corners.
 * The idea and the strength of the curve are those of the CRT mode in github.com/GOROman/famicom-rf-hackrf-decoder (MIT licence).
 */
class Tube {
    /** how much the glass is curved; the middle of each edge touches the edge of its place on the screen */
    static final double CURVE = .055, EDGE = inward(1, 0);
    private static final int ACROSS = 32, DOWN = 18;
    private final float[] net = new float[(ACROSS + 1) * (DOWN + 1) * 2];
    private final Paint sharp = new Paint(), soft = new Paint(), black = new Paint();
    private Bitmap shade;
    private int w, h, rows, x0 = -1, y0 = -1;

    Tube() { sharp.setFilterBitmap(false); sharp.setAntiAlias(false); soft.setFilterBitmap(true); black.setColor(Color.BLACK); black.setFilterBitmap(false); }

    /** Where a point of the flat picture (-1 to 1) is seen: this many times as far from the middle. */
    static double inward(double x, double y) {
        double r2 = x * x + y * y, f = 1;
        for (int i = 0; i < 24; i++) f = 1 / (1 + CURVE * r2 * f * f);
        return f;
    }

    /** `behind`: what is seen through the empty places of the picture, or null */
    void draw(Canvas c, Bitmap behind, Bitmap picture, Rect to) {
        int pw = to.width(), ph = to.height();
        if (pw < 8 || ph < 8) return;
        if (shade == null || pw != w || ph != h || rows != picture.getHeight()) { w = pw; h = ph; rows = picture.getHeight(); shade = shade(w, h, rows, picture.getWidth() / (double) rows); x0 = -1; }
        if (to.left != x0 || to.top != y0) {
            x0 = to.left; y0 = to.top;
            int i = 0;
            for (int b = 0; b <= DOWN; b++) for (int a = 0; a <= ACROSS; a++) {
                double x = 2.0 * a / ACROSS - 1, y = 2.0 * b / DOWN - 1, f = inward(x, y) / EDGE;
                net[i++] = (float) (x0 + w / 2.0 * (1 + x * f));
                net[i++] = (float) (y0 + h / 2.0 * (1 + y * f));
            }
        }
        if (behind != null) c.drawBitmapMesh(behind, ACROSS, DOWN, net, 0, null, 0, soft);
        c.drawBitmapMesh(picture, ACROSS, DOWN, net, 0, null, 0, sharp);
        c.drawBitmap(shade, x0, y0, black);
    }

    /** How dark each dot of the screen gets. All four quarters are alike. */
    static Bitmap shade(int w, int h, int rows, double wide) {
        Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ALPHA_8);
        int line = b.getRowBytes();
        byte[] a = new byte[line * h];
        // where a row has only two or three dots of the screen, strong lines would shimmer
        double deep = .36 * Math.max(0, Math.min(1, (h / (double) rows - 1) / 2)), corner = .07, dot = 2.0 / h;
        for (int y = 0; y < (h + 1) / 2; y++) {
            double ny = (2 * y + 1.0 - h) / h * EDGE;
            for (int x = 0; x < (w + 1) / 2; x++) {
                double nx = (2 * x + 1.0 - w) / w * EDGE, r2 = nx * nx + ny * ny, f = 1 + CURVE * r2, sx = -nx * f, sy = -ny * f;
                // inside the glass, whose corners are round?
                double qx = Math.max(0, (sx - 1) * wide + corner), qy = Math.max(0, sy - 1 + corner);
                double out = (qx > 0 && qy > 0 ? Math.sqrt(qx * qx + qy * qy) : Math.max(qx, qy)) - corner;
                double in = Math.max(0, Math.min(1, .5 - out / dot));
                double row = (1 - sy) * .5 * rows, z = 2 * Math.abs(row - Math.floor(row) - .5);   // 0 in the middle of a row, 1 between two
                double light = (1 - deep * z * z) * (1 - .10 * r2 * r2) * in;
                byte v = (byte) (int) (255.5 - 255 * light);
                a[y * line + x] = a[y * line + w - 1 - x] = a[(h - 1 - y) * line + x] = a[(h - 1 - y) * line + w - 1 - x] = v;
            }
        }
        b.copyPixelsFromBuffer(ByteBuffer.wrap(a));
        return b;
    }
}
