"""After gen_rs.py: lets the skaters of this version (rs/game/src/skate.rs) stand in for the old routine that moves a man.
Only when the match asks for it (skate::on); the comparison with the original runs without."""
import re
p="rs/game/src/course.rs";s=open(p).read();a=s.index("pub fn h_d7d2(g: &mut Game) {");b=s.index("\npub fn ",a+9);f=s[a:b]
if "skate::" not in f:
    f=f.replace("{\n","{\n    let who = g.x as usize; let free = crate::skate::on(g, who); let was = if free { crate::skate::before(g, who) } else { (0.0, 0.0) };\n",1)
    f,n=re.subn(r"\n    '(at_d8db): \{",r"\n    if free { crate::skate::skate(g, who) } else { '\1: {",f,1);assert n==1
    k=f.index("\n    h_d8f7(g);");f=f[:k]+"\n    h_d8f7(g); }"+f[k+len("\n    h_d8f7(g);"):]
    e=f.index("        g.set(0x04ed + g.x as u16, g.a);\n        return;");e+=len("        g.set(0x04ed + g.x as u16, g.a);\n");f=f[:e]+"        if free { crate::skate::after(g, who, was) }\n"+f[e:]
    open(p,"w").write(s[:a]+f+s[b:])
else:print("already there")
# the goalkeepers (rs/game/src/keeper.rs)
p="rs/game/src/players.rs";s=open(p).read()
if "keeper::" not in s:
    for f,t in(("pub fn a_b390(g: &mut Game) {\n","    if crate::keeper::on(g) { crate::keeper::step(g); return }\n"),("pub fn a_b192(g: &mut Game) {\n","    if crate::keeper::on(g) { g.carry = crate::keeper::touch(g); return }\n")):
        assert s.count(f)==1;s=s.replace(f,f+t)
    open(p,"w").write(s)
# the puck off the ice (rs/game/src/puck.rs)
def into(p,name,*q):
    s=open(p).read();a=s.index("pub fn %s(g: &mut Game) {"%name);b=s.index("\npub fn ",a+9);f=s[a:b]
    if "puck::" in f:return
    for old,new in q:assert f.count(old)==1,(name,old,f.count(old));f=f.replace(old,new)
    open(p,"w").write(s[:a]+f+s[b:])
into("rs/game/src/course.rs","h_e252",("        if g.a == 0 {\n            h_e450(g);","        if g.a == 0 && crate::puck::on(g) { crate::puck::fly(g) } else if g.a == 0 {\n            h_e450(g);"))
into("rs/game/src/players.rs","a_aef2",("        a_b2f6(g);\n","        a_b2f6(g);\n        if crate::puck::on(g) { crate::puck::release(g); break 'at_af59 }\n"))
into("rs/game/src/players.rs","a_b1b0",("{\n    g.a = g.get(0x0301","{\n    if !crate::puck::reach(g) { a_b18a(g); return }\n    g.a = g.get(0x0301"))
