-- takes one penalty after another for player one and counts goals; AIM=none|up|down. Load after play.lua
local m=manager.machine.devices[":maincpu"].spaces["program"]; local function A(s) return tonumber(os.getenv(s),16) end
local F={} for _,p in pairs(manager.machine.ioport.ports) do for k,v in pairs(p.fields) do F[k]=v end end
local n,t0,kicks,goals,sc=0,nil,0,0,0; local BA,MO=A"BALL",A"MODE"
emu.register_frame_done(function() n=n+1 if n<700 then return end local w=(n-700)%420
 if w==0 then if n>700 then kicks=kicks+1 if m:read_u8(A"MM"+8)>sc then goals=goals+1 end end sc=m:read_u8(A"MM"+8)
  m:write_u32(A"CLK",1000) m:write_u8(A"KICKK",5) m:write_u8(A"RTEAM",0) m:write_i16(A"RX",m:read_i8(A"SIDE")>0 and 810 or 150) m:write_i16(A"RY",280) m:write_u8(BA+26,255) m:write_u8(A"DEAD",40) m:write_u8(MO,1) m:write_u16(A"SEEDA",(n*7919)%65521+1) end
 local aim=os.getenv("AIM"); local r=m:read_u8(MO)==3; if r and not t0 then t0=n end if w==0 then t0=nil end
 local k=t0 and n-t0 or -1; F["P1 Up"]:set_value(aim=="up" and k>5 and k<50 and 1 or 0) F["P1 Down"]:set_value(aim=="down" and k>5 and k<50 and 1 or 0) F["P1 B"]:set_value(k>10 and k<28 and 1 or 0)
 if kicks==40 then print(string.format("aim %s: %d goals from %d",aim,goals,kicks)) manager.machine:exit() end end)
