import os,csv,re
from mv import *
O="out/complete/text/";os.makedirs(O,exist_ok=True)
A={"main":(0x1000,0x3c770,0x80000400),"menus":(0x3c770,0x834a0,0x80090000),"match":(0x834a0,0xdac50,0x80090000)};CE={"main":0x8002ee08,"menus":0x800c5acc,"match":0x800e2b10}
R=[]
for n,(lo,hi,ba) in A.items():
    s0=CE[n]-ba+lo
    for m in re.finditer(rb"[\x20-\x7e\n\t]{2,}(?=\0)",D[s0:hi]):
        a=s0+m.start()
        if a%4 and D[a-1]!=0:continue
        t=m.group().decode("latin1")
        if len(t)<4 and not re.fullmatch(r"[A-Za-z0-9 .!?']+",t):continue
        if len(re.findall(r"[A-Za-z0-9 .,!?'&()\n:/-]",t))<.8*len(t) or not re.search("[A-Za-z]{2}|[0-9]",t):continue
        R.append((n,"%06X"%a,"%08X"%(ba+a-lo),t.replace("\n","\\n")))
w=csv.writer(open(O+"all_text.csv","w",newline=""));w.writerow("segment rom_offset ram_address text".split());w.writerows(R);print(len(R))
T=[r[3] for r in R if r[0]=="menus"];i=next(k for k,x in enumerate(T) if "SHUJI" in x or x=="Executive Producer");open(O+"credits.txt","w").write("Credits text in the order it is stored in the ROM (a name and its job can be on separate lines).\n\n"+"\n".join(T[i-1:])+"\n");print(T[i-1:][-15:])
w=csv.writer(open(O+"wrestlers.csv","w",newline=""));w.writerow("group name name_in_rom height weight wrestler_id folder".split())
for k,c in enumerate(CH):w.writerow([c["group"],c["name"],c["raw"],c["height"],c["weight"],"0x%03x"%c["wid"],"%02d_%s"%(k+1,c["slug"])])
print([x for x in T[:40]])
