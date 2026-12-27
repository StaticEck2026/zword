import sys,subprocess,numpy as np;from PIL import Image
def go(k,spot,script,shots):
    print(subprocess.run(["rs/target/release/bench","play",str(k),spot,script,shots],capture_output=True,text=True).stdout.strip())
    return [np.fromfile("v/s%s.raw"%s,"u1").reshape(432,768,3) for s in shots.split(",")]
if __name__=="__main__":
    k,spot,script,shots=sys.argv[1:5];z=int(sys.argv[5]) if len(sys.argv)>5 else 2;I=go(k,spot,script,shots);n=len(I);c=1 if n==1 else 2
    S=Image.new("RGB",(c*(768*z+6),-(-n//c)*(432*z+6)))
    for i,a in enumerate(I):S.paste(Image.fromarray(a).resize((768*z,432*z),0),(i%c*(768*z+6),i//c*(432*z+6)))
    S.save("v/see.png")
