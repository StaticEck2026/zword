package one.punisher;
/** Stands in for the app's Stage on a computer: the real library with a made-up window. Args: library, image, folder, pictures, events FRAME:KIND:A:B ... */
public class Stage {
    static native void send(int kind, int a, int b); static native int state(); static native int speed(int which); static native void look(int which, int v);
    static native void mix(java.nio.ByteBuffer to, int pairs, int rate); native void play(int fd, String folder, int w, int h);
    static int shown, most, wi, he; static int[][] list; static long loud, t0; static boolean was; static int away = -1;
    int begin() { shown++; if (shown < 14 || System.getenv("TIMES") != null) System.out.println(shown + " at " + (System.nanoTime() - t0) / 1000000); if ((state() != 0) != was) { was = !was; System.out.println("picture " + shown + " menu " + was + " after " + (System.nanoTime() - t0) / 1000000 + " ms"); }
        for (int[] e : list) if (e[0] == shown) { if (e[1] == 9) try { Thread.sleep(e[2]); } catch (InterruptedException x) { } else send(e[1], e[2], e[3]); }
        if (shown >= most) { System.out.println(shown + " pictures, " + speed(0) / 10. + " per second, " + speed(1) + " lines, loudest " + loud); System.out.flush(); Runtime.getRuntime().halt(0); } return he | wi << 16; }
    int end() { return 0; }
    int stopped(String s) { System.out.println("STOPPED " + s); System.out.flush(); Runtime.getRuntime().halt(1); return 0; }
    public static void main(String[] a) throws Exception {
        System.load(a[0]); most = Integer.parseInt(a[3]); wi = Integer.parseInt(a[4]); he = Integer.parseInt(a[5]); list = new int[a.length - 6][];
        for (int i = 6; i < a.length; i++) { String[] q = a[i].split(":"); list[i - 6] = new int[] { Integer.parseInt(q[0]), Integer.parseInt(q[1]), Integer.parseInt(q[2]), q.length > 3 ? Integer.parseInt(q[3]) : 0 }; }
        java.io.FileInputStream f = new java.io.FileInputStream(a[1]); java.lang.reflect.Field g = java.io.FileDescriptor.class.getDeclaredField("fd"); g.setAccessible(true); final int fd = g.getInt(f.getFD());
        Thread s = new Thread(() -> { java.nio.ByteBuffer b = java.nio.ByteBuffer.allocateDirect(1024).order(java.nio.ByteOrder.nativeOrder()); while (true) { b.clear(); mix(b, 256, 48000); for (int i = 0; i < 512; i++) loud = Math.max(loud, Math.abs(b.getShort(2 * i))); try { Thread.sleep(5); } catch (InterruptedException x) { } } }); s.setDaemon(true); s.start();
        t0 = System.nanoTime(); Thread t = new Thread(null, () -> new Stage().play(fd, a[2], wi, he), "game", 256L << 20); t.start(); t.join();
    }
}
