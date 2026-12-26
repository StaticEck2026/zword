export ROOMS=rooms.bin
R="8x45,24x16,8x40,24x18,8x50,24x14,8x60,24x18,8x60"
c(){ ./ht $2 $3 $4 $5 280 c_$1.raw $6 god free > /dev/null; $PY sheet.py c_$1.png 1 4 c_$1.raw:50:110:180:270 > /dev/null; }; export -f c; export PY=../../pyenv/bin/python
printf '%s\n' "01 1.1 200 60 0 $R" "02 2.3 1500 60 1 $R" "03 3.6 1560 60 0 $R" "04 4.13 300 60 1 $R" "05 5.0 1250 90 0 $R" "06 5.7 720 60 1 $R" "07 6.3 880 60 0 $R" "08 6.6 700 60 1 $R" "09 7.0 250 90 1 $R" "10 8.1 150 90 0 $R" | xargs -P2 -L1 bash -c 'c $0 $@'
$PY -c "
from PIL import Image
import glob
L=sorted(glob.glob('c_*.png'));a=[Image.open(f) for f in L];o=Image.new('RGB',(a[0].width,a[0].height*len(a)))
for i,p in enumerate(a):o.paste(p,(0,i*a[0].height))
o.save('a.png');print(L)"
