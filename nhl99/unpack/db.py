def tables(p):
    d=open(p,'rb').read(); g=lambda o:int.from_bytes(d[o:o+4],'big'); r=[]; o=0x30
    while o+20<=g(0)+4 and len(r)<40:
        size,i,rows,w,off=[g(o+4*k) for k in range(5)]
        if size==0 and off==0 or off+size>len(d): break
        r.append((i,rows,w,off,size,d[off:off+rows*w],d[off+rows*w:off+size])); o+=32
        if off+size==len(d): break
    return r
if __name__=="__main__":
    import sys
    for p in ('un/files/nhl98000.dbf','un/files/nhl98001.dbf'):
        for i,rows,w,off,size,R,S in tables(p):
            print(p[-12:],'table',i,'rows',rows,'x',w,'at',hex(off),'size',size,'rest',len(S),S[:70])
            for k in range(4): print('    ',R[k*w:k*w+w].hex(' ',2))
