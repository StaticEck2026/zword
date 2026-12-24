-- a simple scripted player for one-player matches. Load it AFTER play.lua, which sets every button each frame and would wipe these presses
local mm=manager.machine.devices[":maincpu"].spaces["program"]; local F={} for t,p in pairs(manager.machine.ioport.ports) do for k,v in pairs(p.fields) do F[k]=v end end
local PL,CTL,BA,SI=tonumber(os.getenv("PL"),16),tonumber(os.getenv("CTL"),16),tonumber(os.getenv("BALL"),16),tonumber(os.getenv("SIDE"),16); local n,hold=0,0
local function set(b,v) F["P1 "..b]:set_value(v and 1 or 0) end
emu.register_frame_done(function() n=n+1 if n<700 then return end
 local c=mm:read_i8(CTL); if c<0 then return end local p=PL+c*64; local x,y=mm:read_i16(p+8),mm:read_i16(p+10); local bx,by=mm:read_i16(BA+18),mm:read_i16(BA+20); local own=mm:read_i8(BA+26); local s=mm:read_i8(SI)
 local gx=s>0 and 888 or 72; local tx,ty=bx,by; local mine=own==c; if mine then tx,ty=gx,280 end
 set("Right",tx>x+4) set("Left",tx<x-4) set("Down",ty>y+6) set("Up",ty<y-6)
 local press=false; if mine then for i=0,21 do local q=PL+i*64; if (i>10)~=(c>10) and math.abs(mm:read_i16(q+8)-x)+math.abs(mm:read_i16(q+10)-y)<26 then press=true end end end
 local a,b=false,false; if mine then if math.abs(gx-x)<190 then hold=hold+1; b=hold%40<16 elseif press and n%30<3 then a=true end else hold=0 if n%150<3 then a=true end end set("A",a) set("B",b)
 end)
