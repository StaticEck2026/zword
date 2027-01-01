import glob,os,sys
def strings(p):
    d=open(p,'rb').read(); n=int.from_bytes(d[:4],'little')//4; O=[int.from_bytes(d[4*i:4*i+4],'little') for i in range(n)]
    return [d[o:d.find(b'\0',o)].decode('latin1') if o<len(d) else '' for o in O]
if __name__=="__main__":
    for b in ('front','gametext'):
        L={e:strings('un/files/zzlocal.viv/%s.%s'%(b,e)) for e in ('eng','ger','fin','swe')}; print(b,{k:len(v) for k,v in L.items()})
        import csv; os.makedirs('open/text',exist_ok=True)
        with open('open/text/%s.csv'%b,'w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f); w.writerow(['no','English','German','Finnish','Swedish']); n=max(map(len,L.values())); [w.writerow([i]+[L[e][i] if i<len(L[e]) else '' for e in ('eng','ger','fin','swe')]) for i in range(n)]
