"""The cartridge as eight pages of 32 KB: the switched part below, the part that is always there above."""
_r=open(__import__("os").path.dirname(__import__("os").path.abspath(__file__))+"/rom/blades.nes","rb").read()[16:]
prg=b"".join(_r[b*0x4000:b*0x4000+0x4000]+_r[7*0x4000:] for b in range(8))
