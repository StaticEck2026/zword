"""Draws all art for Floodlight Eleven and writes it as Mega Drive tiles. Everything here is original and made by code."""
import numpy as np, sys, os, math, random
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else "build"
os.makedirs(OUT, exist_ok=True)

def md(c):  # '#rrggbb' -> 0000BBB0GGG0RRR0
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    q = lambda v: min(7, round(v / 36.4)) * 2
    return q(b) << 8 | q(g) << 4 | q(r)
def rgb(w): return tuple(((w >> s & 15) // 2) * 36 for s in (0, 4, 8))
def pack(a):  # 8x8 index block -> 32 bytes
    return bytes((a[:, 0::2] << 4 | a[:, 1::2]).astype(np.uint8).tobytes())

# ---------------------------------------------------------------- players
# palette slots: 1 outline 2/3 light skin 4/5 dark skin 6/7 shirt 8 trim 9/10 shorts 11 socks 12 boots 13 fair hair 14 brown hair 15 shadow
W, H, SS = 24, 32, 4
AX, AY = 12, 27  # feet
TILT = math.radians(38)
def rot(p, a):
    c, s = math.cos(a), math.sin(a); return np.array([p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]])
def limb(root, l1, l2, a, k, side=0.0):
    """two-part limb hanging down. a = swing forward, k = bend"""
    j = root + np.array([math.sin(a) * l1, side * l1, -math.cos(a) * l1])
    e = j + np.array([math.sin(a + k) * l2, side * l2 * .3, -math.cos(a + k) * l2]); return j, e
def figure(p):
    """p: pose -> list of capsules (a, b, radius a, radius b, part)"""
    g = p.get; lean = g("lean", 0); up = g("up", 0)
    hip = np.array([0, 0, 9.0 + g("bob", 0)])
    ld = np.array([math.sin(lean), 0, math.cos(lean)])
    chest = hip + ld * 6.2; neck = hip + ld * 8.2; head = hip + ld * 12.2 + np.array([g("nod", .3), 0, 0]); c = []
    for s, (a, k) in ((1, g("ll", (0, 0))), (-1, g("rl", (0, 0)))):
        r = hip + np.array([0, 1.9 * s, -.4]); j, e = limb(r, 4.2, 4.2, a, -k)
        c += [(r, r + (j - r) * .75, 2.3, 2.1, "shorts"), (r + (j - r) * .75, j, 1.6, 1.5, "skin"), (j, e, 1.6, 1.4, "socks")]
        t = e + np.array([math.cos(a - k) * 1.8, 0, math.sin(a - k) * 1.2]); c.append((e, t, 1.4, 1.2, "boots"))
    for s, (a, k, o) in ((1, g("la", (0, .5, .25))), (-1, g("ra", (0, .5, .25)))):
        r = neck + np.array([0, 3.1 * s, -1.0]); j, e = limb(r, 3.4, 3.4, a, k, o * s)
        c += [(r, j, 1.7, 1.5, "sleeve"), (j, e, 1.2, 1.2, "glove" if g("keeper") else "skin")]
    c += [(hip, chest, 3.0, 3.5, "shirt"), (chest, neck, 3.5, 2.6, "shirt"), (head, head, 3.7, 3.7, "head")]
    if g("ball"):
        q = (np.array([4.2, 0, 12.0]) if g("ball") == 1 else head + np.array([.5, 0, 5.2])); c.append((q, q, 2.3, 2.3, "ball"))
    roll, pitch = g("roll", 0), g("pitch", 0)
    def tf(v):
        v = v - np.array([0, 0, 8.0])
        if pitch: v = np.array([v[0] * math.cos(pitch) + v[2] * math.sin(pitch), v[1], -v[0] * math.sin(pitch) + v[2] * math.cos(pitch)])
        if roll: v = np.array([v[0], v[1] * math.cos(roll) + v[2] * math.sin(roll), -v[1] * math.sin(roll) + v[2] * math.cos(roll)])
        if roll or pitch: v = v * .84
        return v + np.array([0, 0, 8.0 - g("drop", 0) + up])
    return [(tf(a), tf(b), ra, rb, n) for a, b, ra, rb, n in c]
SH = np.array([-.45, .35, .82]); SH = SH / np.linalg.norm(SH)
def render(pose, ang, look, pat):
    """ang: heading, 0 = right on screen, +90 = down (towards viewer)"""
    skin, hair = {0: ((2, 3), 14), 1: ((4, 5), 1), 2: ((2, 3), 13)}[look]
    hh, ww = H * SS, W * SS; zb = np.full((hh, ww), -1e9); col = np.zeros((hh, ww), np.uint8)
    yy, xx = np.mgrid[0:hh, 0:ww]; sx = (xx + .5) / SS - AX; sy = (yy + .5) / SS - AY
    ct, st = math.cos(TILT), math.sin(TILT)
    fwd = np.array([math.cos(ang), math.sin(ang), 0]); left = np.array([math.sin(ang), -math.cos(ang), 0])
    parts = figure(pose)
    for a, b, ra, rb, n in parts:
        A, Bb = rot(a, ang), rot(b, ang); steps = max(1, int(np.linalg.norm(Bb - A) * 1.6) + 1)
        for i in range(steps + 1):
            t = i / steps; c = A + (Bb - A) * t; r = ra + (rb - ra) * t
            cx, cy, cd = c[0], c[1] * st - c[2] * ct, c[1] * ct + c[2] * st
            d2 = r * r - (sx - cx) ** 2 - (sy - cy) ** 2; m = d2 > 0; dz = np.sqrt(np.where(m, d2, 0)); dep = cd + dz
            m &= dep > zb
            if not m.any(): continue
            nx, ny, nd = (sx - cx) / r, (sy - cy) / r, dz / r
            N = np.stack([nx, ny * st + nd * ct, -ny * ct + nd * st], -1); lit = N @ SH > .12
            if n == "head":
                f = N @ fwd; up = N[..., 2]; k = np.where((f > .32) & (up < .62), np.where(lit, skin[0], skin[1]), hair)
            elif n == "shirt":
                k = np.where(lit, 6, 7); s = N @ left
                if pat == 1: k = np.where(np.abs(s) < .3, 8, np.where(np.abs(s) > .78, 8, k))
                if pat == 2:
                    h = (a + (b - a) * t)[2]; band = (np.array(h + N[..., 2] * 2) % 5.2) < 2.3; k = np.where(band, 8, k)
            elif n == "sleeve": k = np.where(lit, 8, 8) if pat != 2 else np.where(lit, 6, 7)
            elif n == "skin": k = np.where(lit, *skin)
            elif n == "shorts": k = np.where(lit, 9, 10)
            elif n == "ball": k = np.where(lit, 12, 10)
            else: k = np.full(lit.shape, {"socks": 11, "boots": 1, "glove": 12}[n])
            zb[m] = dep[m]; col[m] = k[m]
    out = np.zeros((H, W), np.uint8)
    for y in range(H):
        for x in range(W):
            b = col[y * SS:y * SS + SS, x * SS:x * SS + SS].ravel(); b = b[b > 0]
            if len(b) >= SS * SS * .45: out[y, x] = np.bincount(b).argmax()
    s = out > 0; e = np.zeros_like(s); e[1:] |= s[:-1]; e[:-1] |= s[1:]; e[:, 1:] |= s[:, :-1]; e[:, :-1] |= s[:, 1:]
    out[e & ~s] = 1
    # soft shadow to the lower right, as from the floodlights
    lo = min(q[2] for a, b, *_ in parts for q in (a, b)); sp = 5.5 if pose.get("roll") or pose.get("pitch") else 4.2
    ex = ((np.arange(W) - AX - 2.0) / (sp + 1.4))[None] ** 2 + ((np.arange(H) - AY - .2) / 2.1)[:, None] ** 2 < 1
    out[ex & (out == 0)] = 15
    return out
def runpose(i):
    t = i / 6 * 2 * math.pi; s = math.sin(t); c = math.cos(t)
    return dict(lean=.22, bob=abs(c) * .9, ll=(s * .95, .25 + max(0, c) * 1.3), rl=(-s * .95, .25 + max(0, -c) * 1.3), la=(-s * .9, 1.2, .22), ra=(s * .9, 1.2, .22))
POSES = [("STAND", [dict(ll=(.08, .1), rl=(-.08, .1))]),
 ("RUN", [runpose(i) for i in range(6)]),
 ("KICK", [dict(lean=.05, ll=(.1, .15), rl=(-1.0, 1.1), la=(.7, .4, .5), ra=(-.6, .4, .5)), dict(lean=-.12, ll=(-.05, .05), rl=(1.15, .1), la=(-.7, .4, .7), ra=(.7, .4, .6))]),
 ("SLIDE", [dict(pitch=-1.0, drop=3.6, ll=(.5, .9), rl=(.25, 0), la=(-.9, .3, .6), ra=(-.7, .3, .6))]),
 ("DOWN", [dict(pitch=1.45, drop=5.6, ll=(.1, .5), rl=(-.1, .1), la=(1.8, .5, .5), ra=(1.6, .4, .5))]),
 ("HEAD", [dict(lean=.35, up=3.5, nod=1.2, ll=(-.5, .8), rl=(-.3, .6), la=(-.5, .8, .6), ra=(-.5, .8, .6))]),
 ("THROW", [dict(lean=-.18, la=(2.7, .3, -.1), ra=(2.7, .3, -.1), ball=2, ll=(.15, 0), rl=(-.15, .1)), dict(lean=.3, la=(1.9, .1, 0), ra=(1.9, .1, 0), ll=(.25, .2), rl=(-.35, .2))]),
 ("CHEER", [dict(up=0, la=(2.7, .2, .35), ra=(2.7, .2, .35), ll=(.1, .1), rl=(-.1, .1)), dict(up=3, la=(3.0, .2, .4), ra=(3.0, .2, .4), ll=(.4, .9), rl=(-.4, .9))]),
 ("HOLD", [dict(la=(.9, .9, -.2), ra=(.9, .9, -.2), ball=1, keeper=1)]),
 ("READY", [dict(bob=-1, lean=.2, ll=(.45, .8), rl=(.45, .8), la=(.6, .9, .5), ra=(.6, .9, .5), keeper=1)]),
 ("DIVEL", [dict(roll=-.75, up=1.5, la=(2.9, 0, .2), ra=(2.7, 0, .2), ll=(.1, .3), rl=(.2, .8), keeper=1), dict(roll=-1.4, drop=3.4, la=(2.2, .9, .1), ra=(2.2, .9, .1), ll=(.1, .2), rl=(.2, .5), keeper=1)]),
 ("DIVER", [dict(roll=.75, up=1.5, la=(2.7, 0, .2), ra=(2.9, 0, .2), ll=(.2, .8), rl=(.1, .3), keeper=1), dict(roll=1.4, drop=3.4, la=(2.2, .9, .1), ra=(2.2, .9, .1), ll=(.2, .5), rl=(.1, .2), keeper=1)])]
ANG = [-90, -45, 0, 45, 90]  # N NE E SE S; the other three are mirrored
def players():
    from concurrent.futures import ProcessPoolExecutor
    F = [(n, p) for n, ps in POSES for p in ps]
    jobs = [(p, math.radians(a), look, pat) for pat in range(3) for look in range(3) for _, p in F for a in ANG]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(render, *zip(*jobs), chunksize=16))
    b = bytearray()
    for im in R:
        for cx in range(3):
            for cy in range(4): b += pack(im[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8])
    open(OUT + "/players.bin", "wb").write(b)
    h = ["#define NFRAMES %d" % len(F)]; i = 0
    for n, ps in POSES: h.append("#define F_%s %d" % (n, i)); i += len(ps)
    return R, len(F), h
def kitpal(shirt, trim, shorts, socks):
    dk = lambda c: "#" + "".join("%02x" % int(int(c[i:i + 2], 16) * .62) for i in (1, 3, 5))
    return [0, md("#000048")] + [md(c) for c in ("#f0b48c", "#b87850", "#94603c", "#603820", shirt, dk(shirt), trim, shorts, dk(shorts), socks, "#ffffff", "#f0d060", "#583018", "#184820")]
# ---------------------------------------------------------------- lettering, 5x7, drawn for this game
GLY = {"A": "0e11111f111111", "B": "1e11111e11111e", "C": "0f10101010100f", "D": "1e11111111111e", "E": "1f10101e10101f", "F": "1f10101e101010", "G": "0f10101311110f",
 "H": "1111111f111111", "I": "0e04040404040e", "J": "0701010101110e", "K": "11121418141211", "L": "1010101010101f", "M": "111b1515111111", "N": "11191915131311", "O": "0e11111111110e",
 "P": "1e11111e101010", "Q": "0e11111115120d", "R": "1e11111e141211", "S": "0f10100e01011e", "T": "1f040404040404", "U": "1111111111110e", "V": "11111111110a04", "W": "1111111515150a",
 "X": "11110a040a1111", "Y": "11110a04040404", "Z": "1f01020408101f", "0": "0e11131519110e", "1": "040c140404041f", "2": "0e11010608101f", "3": "1e01010e01011e", "4": "02060a121f0202",
 "5": "1f101e0101110e", "6": "0e10101e11110e", "7": "1f010202040404", "8": "0e11110e11110e", "9": "0e11110f01010e", ".": "00000000000c0c", ",": "00000000060204", "!": "04040404040004",
 "?": "0e110102040004", "-": "0000000e000000", ":": "000c0c000c0c00", "'": "04040800000000", "/": "01010204081010", "(": "02040808080402", ")": "08040202020408", "+": "0004041f040400",
 ">": "08040201020408", "<": "02040810080402", "*": "00040e1f0e0400", "%": "19190204081313", "&": "0c12140815120d", "=": "00001f001f0000"}
def glyph(c): b = bytes.fromhex(GLY[c]); return np.array([[r >> (4 - x) & 1 for x in range(5)] for r in b], bool)
def font():
    b = bytearray()
    for main in (12, 13):
        for code in range(32, 96):
            a = np.zeros((8, 8), np.uint8)
            if chr(code) in GLY:
                g = glyph(chr(code)); w = np.zeros((8, 9), bool); w[0:7, 1:6] |= g; w[0:7, 2:7] |= g
                a[1:8, 1:8][w[0:7, 0:7]] = 1; a[0:8, 0:8][w[:, 0:8]] = main
            b += pack(a)
    return b
# ---------------------------------------------------------------- the ground
WW, WH = 960, 512
L, Rr, T, Bt, CY = 72, 888, 112, 448, 280
def ground():
    rnd = random.Random(11); a = np.zeros((WH, WW), np.uint8); yy, xx = np.mgrid[0:WH, 0:WW]
    n = np.array([[rnd.random() for _ in range(16)] for _ in range(16)])[yy % 16, xx % 16]
    st = (xx // 48) % 2
    a[:] = np.where(st, np.where(n < .14, 3, 2), np.where(n < .14, 2, 3))
    a[(n > .93)] = 4
    # stand with a crowd, one repeating 32-pixel block
    a[0:72] = 1; blk = np.full((24, 32), 1, np.uint8)
    for r in range(2):
        for c in range(4):
            x, y = c * 8 + (r * 4), r * 12; body = rnd.choice([9, 10, 11, 12]); sk = rnd.choice([13, 7, 13])
            for dy, w in ((1, 2), (2, 3), (3, 3), (4, 2)):
                for dx in range(w): blk[(y + dy) % 24, (x + 2 + dx) % 32] = sk
            for dy in range(5, 11):
                for dx in range(6 if dy > 5 else 4): blk[(y + dy) % 24, (x + dx + (dy == 5)) % 32] = body
            if rnd.random() < .35:
                for dy in range(0, 5): blk[(y + dy) % 24, (x + 6) % 32] = sk
    for y in range(0, 72, 24): a[y:y + 24] = np.tile(blk, (1, WW // 32))
    for x in range(0, WW, 160): a[0:72, x:x + 8] = 8; a[0:72, x + 3:x + 5] = 7
    def boards(y):
        a[y:y + 16] = 1
        for i, x in enumerate(range(0, WW, 96)):
            bg = (15, 14, 5)[i % 3]; fg = (6, 1, 14)[i % 3]; a[y + 1:y + 14, x:x + 95] = bg; s = ("RIVET COLA", "BOLT TYRES", "MOTH LAMPS")[i % 3]
            for k, ch in enumerate(s):
                if ch != " ": g = glyph(ch); m = a[y + 4:y + 11, x + 18 + k * 6:x + 23 + k * 6]; m[g] = fg
    boards(72); a[88:92] = 5; boards(488); a[504:] = 1; a[484:488] = 5
    W6 = 6
    def ln(m): a[m] = W6
    e = lambda cx, cy, rx, ry: ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    ins = (xx >= L) & (xx <= Rr + 1) & (yy >= T) & (yy <= Bt + 1)
    ln(ins & ((xx <= L + 1) | (xx >= Rr) | (yy <= T + 1) | (yy >= Bt)))
    ln(ins & (np.abs(xx - 480) < 1.5)); q = np.sqrt(e(480, CY, 58, 44)); ln(np.abs(q - 1) < .02); ln(e(480, CY, 3.5, 2.8) < 1)
    for gx, s in ((L, 1), (Rr + 1, -1)):
        dx = (xx - gx) * s
        for dep, half in ((112, 118), (42, 72)):
            i = (dx >= 0) & (dx <= dep) & (np.abs(yy - CY) <= half); ln(i & ((dx >= dep - 1) | (np.abs(yy - CY) >= half - 1)))
        px = gx + s * 78; ln(e(px, CY, 3, 2.4) < 1); q = np.sqrt(e(px, CY, 50, 38)); ln((np.abs(q - 1) < .024) & (dx > 112))
        for cy0 in (T, Bt): q = np.sqrt(e(gx, cy0, 12, 9)); ln((np.abs(q - 1) < .1) & ins)
        # goal: net behind the line, frame 26 high
        for y in range(CY - 40 - 24, CY + 41):
            for d in range(1, 27):
                x = gx - s * d; roof = (CY - 66 + d * .9) ; lo = CY + 40
                if roof <= y <= lo and (y >= CY - 40 or True):
                    if y < CY - 40 and d * .9 + CY - 66 > y: continue
                    a[y, x] = 8 if ((x + y) % 5 == 0 or (x - y) % 5 == 0) else (5 if a[y, x] != 5 else 5)
        for x0 in (0, 1):
            x = gx + s * (x0 - 1); a[CY - 66:CY + 41, x] = 6
            a[CY + 14:CY + 41, x] = 6
        for d in range(0, 27): a[CY - 66 + int(d * .9), gx - s * d] = 7; a[CY + 40, gx - s * d] = 7
    for x in (L, Rr):
        for y in (T, Bt): a[y - 16:y + 1, x] = 14; a[y - 16:y - 10, x + 1:x + 7] = 14
    return a
GP = ["#000000", "#181830", "#40a038", "#309030", "#60b848", "#206828", "#ffffff", "#c8a080", "#a0a8b8", "#d84038", "#e8e8e8", "#3868d0", "#e0b830", "#f0c8a0", "#ffd830", "#2838a0"]
def title():
    a = np.zeros((224, 320), np.uint8); yy, xx = np.mgrid[0:224, 0:320]; rnd = random.Random(5)
    bay = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[yy % 4, xx % 4] / 16
    sky = yy / 150 * 3; a[:] = np.clip(np.floor(sky + bay), 0, 3) + 1          # 1..4 night blues
    a[150:] = np.where((xx[150:] + (yy[150:] - 150) * 0) // 32 % 2, 5, 6)
    v = (yy - 150) / 74; persp = ((xx - 160) / (.35 + np.clip(v, 0, 1)) / 40)
    a[150:] = np.where(np.floor(persp[150:]).astype(int) % 2, 5, 6)
    a[138:150] = np.where(bay[138:150] < .5, 1, 9)
    for s, cx in ((1, 34), (-1, 286)):   # light towers and beams
        for y in range(96, 200):
            w = (y - 96) * .55; cen = cx + s * (y - 96) * .5; m = (np.abs(xx[y] - cen) < w) & (bay[y] < .32 * (1 - (y - 96) / 120)); a[y][m & (y < 150)] = 7; a[y][m & (y >= 150)] = 8
        a[96:150, cx - 1:cx + 2] = 9
        a[80:98, cx - 18:cx + 19] = 9
        for r in range(3):
            for c in range(6): a[82 + r * 5:85 + r * 5, cx - 16 + c * 6:cx - 13 + c * 6] = 15
    for ch, x0, y0, sc, col in [(c, 13 + i * 30, 18, 5, 13) for i, c in enumerate("FLOODLIGHT")] + [(c, 73 + i * 30, 100 - 40 + 2, 5, 11) for i, c in enumerate("ELEVEN")]:
        g = glyph(ch)
        for r in range(7):
            for c in range(5):
                if g[r, c]:
                    x, y = x0 + c * sc, y0 + r * sc; a[y + 1:y + 6, x + 1:x + 6] = 1
        for r in range(7):
            for c in range(5):
                if g[r, c]: x, y = x0 + c * sc, y0 + r * sc; a[y:y + 4, x + 0:x + 4] = col; a[y + 3, x:x + 4] = col - 1; a[y:y + 4, x + 3] = col - 1; a[y, x] = 15
    return a
TP = ["#000000", "#080820", "#101040", "#182060", "#283088", "#287030", "#348838", "#5868b0", "#80c060", "#484860", "#b84020", "#f86838", "#c08818", "#ffc830", "#8890a8", "#ffffff"]
def tiles(a, base):
    """tile set and map (with mirrored tiles shared)"""
    h, w = a.shape; T = {}; L = bytearray(); m = np.zeros((h // 8, w // 8), np.uint16)
    for y in range(h // 8):
        for x in range(w // 8):
            t = a[y * 8:y * 8 + 8, x * 8:x * 8 + 8]
            for f, v in ((0, t), (0x800, t[:, ::-1]), (0x1000, t[::-1]), (0x1800, t[::-1, ::-1])):
                k = pack(v)
                if k in T: m[y, x] = T[k] + base | f; break
            else: k = pack(t); T[k] = len(T); L += k; m[y, x] = T[k] + base
    return bytes(L), m
def small():
    """ball 4 frames, ball shadow, player markers, menu backdrop"""
    b = bytearray()
    for f in range(4):
        a = np.zeros((8, 8), np.uint8)
        for y in range(8):
            for x in range(8):
                d = (x - 3) ** 2 + (y - 3) ** 2
                if d <= 6: a[y, x] = 12
                elif d <= 13 and x < 7 and y < 7: a[y, x] = 1
        for px, py in (((3, 3), (1, 4)), ((2, 2), (4, 4)), ((4, 2), (3, 5)), ((2, 4), (5, 3)))[f]: a[py, px] = 1
        b += pack(a)
    a = np.zeros((8, 8), np.uint8); a[3, 1:6] = 15; a[4, 0:7] = 15; a[5, 1:6] = 15; b += pack(a)
    for c in (13, 12):
        a = np.zeros((8, 8), np.uint8)
        for y, (l, r) in enumerate(((0, 7), (1, 6), (2, 5), (3, 4))): a[y, l:r] = c; a[y + 1, l:r] = np.where(a[y + 1, l:r], a[y + 1, l:r], 1)
        for y, (l, r) in enumerate(((0, 7), (1, 6), (2, 5), (3, 4))): a[y, l:r] = c
        b += pack(a)
    a = np.full((8, 8), 1, np.uint8); b += pack(a)                      # solid dark, for panels
    a = np.full((8, 8), 12, np.uint8); a[2:6] = 13; b += pack(a)          # power bar
    a = np.zeros((8, 8), np.uint8); a[::2, ::2] = 1; a[1::2, 1::2] = 1; b += pack(a)   # see-through shade
    return b
def show(a, P, fn): Image.fromarray(np.array([rgb(md(c)) for c in P], np.uint8)[a]).save(fn)
def carr(n, v): return "const unsigned short %s[] = {%s};" % (n, ",".join("0x%x" % x for x in v))
if __name__ == "__main__":
    BASE_BG = 480
    R, nf, hdr = players(); g = ground(); gt, gm = tiles(g, BASE_BG); t = title(); tt, tm = tiles(t, 160)
    show(g, GP, OUT + "/ground.png"); show(t, TP, OUT + "/title.png")
    wr = lambda n, b: open(OUT + "/" + n, "wb").write(b)
    wr("ground_t.bin", gt); wr("ground_m.bin", gm.T.astype(">u2").tobytes()); wr("title_t.bin", tt); wr("title_m.bin", tm.astype(">u2").tobytes()); wr("font.bin", font()); wr("small.bin", small())
    hdr += ["#define GROUND_TILES %d" % (len(gt) // 32), "#define TITLE_TILES %d" % (len(tt) // 32), "#define BASE_BG %d" % BASE_BG]
    open(OUT + "/art.h", "w").write("\n".join(hdr) + "\n"); print("frames", nf, "ground tiles", len(gt) // 32, "title tiles", len(tt) // 32)
    open(OUT + "/pal.c", "w").write(carr("pal_ground", [md(c) for c in GP]) + "\n" + carr("pal_title", [md(c) for c in TP]) + "\n")
    P = [rgb(w) for w in kitpal("#e04830", "#f8f8f8", "#203890", "#e04830")]; P[0] = (56, 128, 56); pal = np.array(P, np.uint8)
    sh = Image.new("RGB", (nf * 24, 160))
    for f in range(nf):
        for d in range(5): sh.paste(Image.fromarray(pal[R[f * 5 + d]]), (f * 24, d * 32))
    sh.resize((sh.width * 3, sh.height * 3), 0).save(OUT + "/players.png")
