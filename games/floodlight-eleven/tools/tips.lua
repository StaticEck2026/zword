-- follows the ball for 40 frames after every tipped save
local mem=manager.machine.devices[":maincpu"].spaces["program"]; local d=tonumber(os.getenv("DBG"),16); local last,left=0,0
emu.register_frame_done(function() local t=mem:read_u16(d+30); if t~=last then last=t left=40 print("TIP "..t) end if left>0 then left=left-1 if left%4==0 then print(string.format("TIPB %d,%d mode=%d",mem:read_i16(d+22),mem:read_i16(d+24),mem:read_u16(d+8))) end end end)
