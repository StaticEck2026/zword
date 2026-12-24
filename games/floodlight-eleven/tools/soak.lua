-- leaves the game alone (demo matches of random teams) and reports faults, late frames and any match that gets stuck
local m=manager.machine.devices[":maincpu"].spaces["program"]; local d=tonumber(os.getenv("DBG"),16); local lg=tonumber(os.getenv("LAG"),16); local sd=tonumber(os.getenv("SEEDA"),16)
local n,still,worst,lx,ly,cur=0,0,0,0,0,0; local tot={g=0,c=0,f=0,w=0}; local last={}
local T0=os.getenv("SEED"); local lens={}; 
emu.register_frame_done(function() n=n+1 if n==60 then m:write_u16(sd,tonumber(T0)) end
 local x,y=m:read_i16(d+22),m:read_i16(d+24); if x==lx and y==ly then still=still+1 else still=0 end lx,ly=x,y
 local k=m:read_u16(d); if k~=cur then if cur>0 then io.write(string.format(" %d-%d",last[1],last[2])) end cur=k end
 if m:read_u16(d+2)>0 then last={m:read_u16(d+4),m:read_u16(d+6)} if still>worst then worst=still end end
 if m:read_u16(0xFFFE02)==0xFA17 then print(string.format("FAULT frame %d address=%x pc=%x",n,m:read_u32(0xFFFE04),m:read_u32(0xFFFE08))) manager.machine:exit() end
 if n==tonumber(os.getenv("FRAMES")) then print(string.format(" | seed %s matches %d late %d fouls %d corners %d woodwork %d saves %d longest-still-ball %d",T0,k,m:read_u16(lg),m:read_u16(d+12),m:read_u16(d+14),m:read_u16(d+16),m:read_u16(d+20),worst)) end end)
