"""loudness and strongest tones of a recording, second by second"""
import sys, wave, numpy as np
w = wave.open(sys.argv[1]); r = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1); N = "C C# D D# E F F# G G# A A# B".split()
for t in range(0, len(a) // r):
    x = a[t * r:(t + 1) * r]; s = np.abs(np.fft.rfft(x * np.hanning(len(x)))); s[:50] = 0; k = np.argsort(s)[::-1][:60]; o = []
    for f in k:
        n = round(12 * np.log2(f / 440) + 57); m = N[n % 12] + str(n // 12)
        if m not in o: o.append(m)
    print(t, "rms %d peak %d" % (np.sqrt((x ** 2).mean()), np.abs(x).max()), " ".join(o[:7]))
