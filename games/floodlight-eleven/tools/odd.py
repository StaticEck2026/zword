"""Fails if the 68000 code holds a word or long access at an odd address, which stops a real console."""
import re, sys
bad = []
for l in sys.stdin:
    f = l.rstrip().split("\t")
    if len(f) < 3: continue
    m = f[2].split(None, 1)
    if len(m) < 2 or not re.match(r"(move|movem|movea|clr|add|sub|and|or|eor|cmp|tst|neg|not|as|ls|ro)\w*[wl]$", m[0]): continue
    # an odd absolute address is always wrong; an odd offset is fine if its base register is odd too, so it is only shown
    if any(int(x, 16) & 1 for x in re.findall(r"(?<!#)\b(00ff[0-9a-f]{4})\b", m[1])): bad.append(l.rstrip())
    elif any(int(x) & 1 for x in re.findall(r"%a\d@\((-?\d+)\)", m[1])): print("odd offset, check the base:", l.rstrip())
print("\n".join(bad)); print("odd accesses:", len(bad)); sys.exit(bool(bad))
