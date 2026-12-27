"big.py OUT COLS T...: frames of the film without signs, twice as large"
import sys,numpy as np,plan;from PIL import Image,ImageDraw
C=int(sys.argv[2]);T=[int(t) for t in sys.argv[3:]];F={};z=2 if C<5 else 1;M=Image.new("RGB",(320*z*C,180*z*-(-len(T)//C)))
for i,t in enumerate(T):
    k=max(j for j in range(len(plan.S)) if plan.AT[j]<=t)
    if k not in F:F[k]=plan.S[k][1]()
    m=Image.fromarray(np.array(F[k](t-plan.AT[k])).repeat(z,0).repeat(z,1));ImageDraw.Draw(m).text((3,42),str(t),fill="white",stroke_width=2,stroke_fill="black");M.paste(m,(i%C*320*z,i//C*180*z))
M.save(sys.argv[1])
