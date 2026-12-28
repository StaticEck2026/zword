#!/bin/sh
# bv.sh W script shots cols [pokes]: plays, puts the pictures on one sheet v/sheet.png
P=${WORK:-..}; cd $P/bld; rm -f v/b_*.ppm; W=$1; S=$2; T=$3; C=$4; shift 4
rs/target/release/blades_bench $W v/b_ "$S" "$T" "$@" | tail -${LINES_:-3}
$P/pyenv/bin/python - $C <<'Q'
import glob,sys;from PIL import Image
f=sorted(glob.glob("v/b_*.ppm"),key=lambda p:int(p[4:-4]));I=[Image.open(p) for p in f];c=int(sys.argv[1]);w,h=I[0].size;S=Image.new("RGB",(c*(w+4),-(-len(I)//c)*(h+4)))
for i,a in enumerate(I):S.paste(a,(i%c*(w+4),i//c*(h+4)))
z=max(1,1900//S.width);S.resize((S.width*z,S.height*z),0).save("v/sheet.png");print(S.size,z)
Q
