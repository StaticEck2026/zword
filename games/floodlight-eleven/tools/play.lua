-- MAME script: KEYS="frame:BUTTON:frames ..." SHOTS="frame ..." VARS="name=addr ..."
local n=0; local keys,shots,vars={},{},{}
for f,b,l in (os.getenv("KEYS") or ""):gmatch("(%d+):(%w+):(%d+)") do keys[#keys+1]={tonumber(f),b,tonumber(l)} end
for f in (os.getenv("SHOTS") or ""):gmatch("%d+") do shots[tonumber(f)]=true end
for k,a in (os.getenv("VARS") or ""):gmatch("(%w+)=(%x+)") do vars[#vars+1]={k,tonumber(a,16)} end
local pokes={} for f,a,v in (os.getenv("POKE") or ""):gmatch("(%d+):(%x+):(%d+)") do pokes[#pokes+1]={tonumber(f),tonumber(a,16),tonumber(v)} end
local every=tonumber(os.getenv("EVERY") or "600")
local cpu=manager.machine.devices[":maincpu"]; local mem=cpu.spaces["program"]; local fields={}
for t,p in pairs(manager.machine.ioport.ports) do for f,v in pairs(p.fields) do fields[f]=v end end
local map={U="P1 Up",D="P1 Down",L="P1 Left",R="P1 Right",A="P1 A",B="P1 B",C="P1 C",S="P1 Start",["2U"]="P2 Up",["2D"]="P2 Down",["2L"]="P2 Left",["2R"]="P2 Right",["2A"]="P2 A",["2B"]="P2 B",["2S"]="P2 Start"}
for k,v in pairs(map) do if not fields[v] then print("missing",v) end end
if #keys==0 and os.getenv("LIST") then for f in pairs(fields) do print(f) end end
emu.register_frame_done(function() n=n+1
 local on={} for _,k in ipairs(keys) do if n>=k[1] and n<k[1]+k[3] then on[k[2]]=true end end
 for k,v in pairs(map) do if fields[v] then fields[v]:set_value(on[k] and 1 or 0) end end
 for _,p in ipairs(pokes) do if n==p[1] then mem:write_u8(p[2],p[3]) end end
 if shots[n] then manager.machine.video:snapshot() end
 if n%every==0 then local o="F"..n for _,v in ipairs(vars) do o=o.." "..v[1].."="..mem:read_u16(v[2]) end
  if mem:read_u16(0xFFFE02)==0xFA17 then o=o..string.format(" FAULT address=%x pc=%x",mem:read_u32(0xFFFE04),mem:read_u32(0xFFFE08)) end print(o) end
end)
