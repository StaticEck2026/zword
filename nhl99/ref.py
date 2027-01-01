def unref(b,p=0):
    "EA RefPack: (data, bytes read)"
    s=p;f=b[p];assert b[p+1]==0xfb; big=3+(f>>7&1); p+=2
    if f&1:p+=big
    n=int.from_bytes(b[p:p+big],'big');p+=big;o=bytearray()
    while 1:
        c=b[p]
        if c<0x80:
            d=b[p+1];p+=2;k=c&3;o+=b[p:p+k];p+=k;q=((c&0x60)<<3)+d+1;m=((c>>2)&7)+3
        elif c<0xc0:
            d,e=b[p+1],b[p+2];p+=3;k=d>>6;o+=b[p:p+k];p+=k;q=((d&63)<<8)+e+1;m=(c&63)+4
        elif c<0xe0:
            d,e,g=b[p+1],b[p+2],b[p+3];p+=4;k=c&3;o+=b[p:p+k];p+=k;q=((c&16)<<12)+(d<<8)+e+1;m=((c&12)<<6)+g+5
        elif c<0xfc:
            k=((c&31)<<2)+4;p+=1;o+=b[p:p+k];p+=k;continue
        else:
            k=c&3;p+=1;o+=b[p:p+k];p+=k;break
        x=len(o)-q
        assert x>=0
        if q>=m:o+=o[x:x+m]
        else:
            for i in range(m):o.append(o[x+i])
    assert len(o)==n,(len(o),n);return bytes(o),p-s
