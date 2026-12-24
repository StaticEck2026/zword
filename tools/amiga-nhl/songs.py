"""Reads the note data of NHL '94: a list of 4-byte events (delay, command|channel, two values)."""
import struct
TAB,N=0x2c648,123
def parse(rom,a,limit=20000):
    """events of a song as (tick, cmd, ch, p2, p3), tick length, where it loops to (event index or None), end address"""
    ev=[];t=rom[a];seen={};start=a
    while len(ev)<limit:
        seen[a]=len(ev);c=rom[a+1]
        if c==0:
            w=struct.unpack('>I',rom[a+2:a+6])[0]
            if w&0x80000000:return ev,t,None,a+4
            return ev,t,(w,seen.get(w)),a+6
        ev.append((t,c>>4,c&15,rom[a+2],rom[a+3]));a+=4;t+=rom[a]+0
    return ev,t,'long',a
