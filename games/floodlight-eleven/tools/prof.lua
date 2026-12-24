-- samples the program counter; tools/prof.py turns the addresses into function names
local cpu=manager.machine.devices[":maincpu"]; local f=io.open("pc.txt","w"); local fields={}
for t,p in pairs(manager.machine.ioport.ports) do for k,v in pairs(p.fields) do fields[k]=v end end
local n=0; local st=fields["P1 Start"]; local dn=fields["P1 Down"]
emu.register_frame_done(function() n=n+1 local function r(a,b) return n>=a and n<b end
 st:set_value((r(100,104) or r(200,204) or r(260,264) or r(300,304)) and 1 or 0); dn:set_value((r(160,163) or r(170,173) or r(180,183)) and 1 or 0) end)
emu.wait(9) for i=1,12000 do emu.wait(0.00137) f:write(string.format("%x\n",cpu.state["CURPC"].value)) end f:close() manager.machine:exit()
