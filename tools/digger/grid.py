from figs import *
pal=np.array([[52,54,78],[150,75,0],[232,230,130],[255,190,240]],"u1")
def sheet(F,out,cols=6,z=8,w=40,h=36,x0=-8,y0=-3):
    S=Image.new("RGB",(cols*(w*z+8),-(-len(F)//cols)*(h*z+8)),(20,20,30));d=ImageDraw.Draw(S)
    for i,f in enumerate(F):
        a,o=digger(f);X,Y=i%cols*(w*z+8),i//cols*(h*z+8);c=np.zeros((h,w),"u1")
        for y in range(a.shape[0]):
            for x in range(a.shape[1]):
                yy,xx=y+o[1]-y0,x+o[0]-x0
                if 0<=yy<h and 0<=xx<w:c[yy,xx]=a[y,x]
        S.paste(Image.fromarray(pal[c]).resize((w*z,h*z),0),(X,Y))
        for g in range(0,w,4):d.line([(X+g*z,Y),(X+g*z,Y+h*z)],fill=(90,95,130) if (g+x0)%8 else (150,150,190));
        for g in range(1,h,4):d.line([(X,Y+(g+2)*z),(X+w*z,Y+(g+2)*z)],fill=(90,95,130) if (g+2+y0)%8 else (150,150,190))
        for g in range(0,w,8):d.text((X+g*z+1,Y+h*z-10),str(g+x0),fill=(160,255,160))
        for g in range(3,h,8):d.text((X+1,Y+g*z),str(g+y0),fill=(160,255,160))
        d.text((X+w*z-24,Y+2),"#%d"%f,fill=(255,255,0))
    S.save(out)
if __name__=="__main__":
    import sys
    sheet([0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,17,18,21],"out/g1.png")
    sheet([23,24,25,26,27,28,29,30,31,32,33,34,35,36,39,40,41,42],"out/g2.png")
    sheet([43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60],"out/g3.png")
    sheet([61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78],"out/g4.png")
    sheet([79,80,81,82,83,84,85,86],"out/g5.png")
