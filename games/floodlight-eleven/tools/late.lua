-- prints when each late frame happened. Load after soak.lua
local mm=manager.machine.devices[":maincpu"].spaces["program"]; local lgx=tonumber(os.getenv("LAG"),16); local dd=tonumber(os.getenv("DBG"),16); local mo=tonumber(os.getenv("MODE"),16); local c,pv=0,0
emu.register_frame_done(function() c=c+1 local v=mm:read_u16(lgx) if v~=pv then print(string.format("LATE frame %d mode %d minute %d score %d-%d restart %d",c,mm:read_u8(mo),mm:read_u16(dd+2),mm:read_u16(dd+4),mm:read_u16(dd+6),mm:read_u16(dd+10))) pv=v end end)
