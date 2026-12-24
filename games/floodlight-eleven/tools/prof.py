import sys, bisect, subprocess, collections
s = sorted((int(l.split()[0], 16), l.split()[2]) for l in subprocess.run(["m68k-linux-gnu-nm", sys.argv[1]], capture_output=True, text=True).stdout.splitlines() if l.split()[1] in "tT")
k = [a for a, _ in s]; c = collections.Counter(); a = collections.Counter()
for l in open(sys.argv[2]):
    p = int(l, 16); c[s[max(0, bisect.bisect_right(k, p) - 1)][1]] += 1; a[p & ~15] += 1
n = sum(c.values()); print(n, " ".join("%s=%.1f%%" % (f, 100 * v / n) for f, v in c.most_common(24))); print(" ".join("%x=%.1f%%" % (f, 100 * v / n) for f, v in a.most_common(14)))
