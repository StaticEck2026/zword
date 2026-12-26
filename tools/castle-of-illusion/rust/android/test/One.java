package castle.illusion;
import org.junit.runner.*;
public class One { public static void main(String[] a) throws Exception { Result r = new JUnitCore().run(Request.method(AppTest.class, a[0])); r.getFailures().forEach(f -> System.out.println("FAIL " + f.getTrace())); System.out.println(a[0] + (r.wasSuccessful() ? " OK" : " FAILED") + " in " + r.getRunTime() / 1000.0 + " s"); System.exit(r.wasSuccessful() ? 0 : 1); } }
