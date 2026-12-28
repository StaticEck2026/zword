"sheet.py OUT COLUMNS names... : four moments of each clip"
import sys,subprocess,numpy as np;sys.path.insert(0,"trl");import plan;from PIL import Image
N=dict(plan.S);A=[]
for q in sys.argv[3:]:
    n=N[q]["n"];b=subprocess.run(["ffmpeg","-v","error","-i","trl/c/%s.mp4"%q,"-vf","select='"+"+".join("eq(n,%d)"%int(n*k) for k in(.12,.4,.62,.9))+"',scale=480:270:flags=area","-fps_mode","passthrough","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE).stdout
    a=list(np.frombuffer(b,"u1").reshape(-1,270,480,3));A+=a+[a[0]*0]*(4-len(a))
c=int(sys.argv[2])
while len(A)%c:A.append(A[0]*0)
Image.fromarray(np.concatenate([np.concatenate(A[i:i+c],1) for i in range(0,len(A),c)])).save(sys.argv[1])
