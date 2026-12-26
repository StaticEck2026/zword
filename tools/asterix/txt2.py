from exp_txt import *
import sys
def txt(s):
    v=np.array(s.vram[0x3800:0x3f00]).reshape(28,32,2).astype(int);v=v[:,:,0];return "\n".join(t for t in("".join(CH.get(int(x),"{%x}"%x) for x in r).rstrip() for r in v[:,1:]) if t.strip())
if __name__=='__main__':
    L=int(sys.argv[1]);s=SMS();seen=[]
    for f in range(0,7400,10):
        s.ram[0xb8]=L;s.fast(10)
        if f%50==0:
            t=txt(s)
            if t.count("{")<len(t)/30 and t not in seen and len(t)>20:
                seen=[x for x in seen if not t.startswith(x)]+[t]
    print("LANG",L);print("\n----\n".join(seen))
    