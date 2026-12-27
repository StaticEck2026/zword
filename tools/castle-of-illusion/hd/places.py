"""a place for every kind of object: places.py [TYPE ...]"""
import csv,sys
LN=["1_Enchanted_Forest","2_Toyland","3_Dessert_Factory","4_Library","5_Clock_Tower","6_Castle","practice_1_Forest","practice_2_Toyland","practice_3_Dessert_Factory","7_Mizrabels_tower"]
s={}
for r in csv.reader(open("../zipd/castle-of-illusion/levels/placements.csv")):
    if r[0] in LN and r[2]!="exit" and r[2][0]!="a":s.setdefault(int(r[3],16),[]).append("%d.%d@%d@%d"%(LN.index(r[0]),int(r[1])-1,max(100,int(r[5])-50),max(40,int(r[6])-40)))
want=[int(x,16) for x in sys.argv[1:]] or sorted(s)
print(" ".join((s[t][len(s[t])//2])+"/90" for t in want if t in s))
