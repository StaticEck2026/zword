import sys,all;from all import sheet
if sys.argv[1]=='-o':all.OLD=1;sys.argv.pop(1)
# "cave:x,y:frame[:keys]" ...
sheet([(a.split(":")[0],a.split(":")[1],"0:"+(a.split(":")[3] if a.count(":")>2 else ""),int(a.split(":")[2])) for a in sys.argv[1:]])
