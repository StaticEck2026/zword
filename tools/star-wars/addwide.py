"""the hand-written parts join the generated crate root"""
p="rs/game/src/lib.rs";s=open(p).read()
if "mod wide" not in s:
    s=s.replace("mod table_jumps;\n","mod table_jumps;\nmod wide;\nmod land;\n",1).replace("pub use sound::Sound;","pub use sound::Sound;\npub use wide::{TALL, WIDE};").replace("    g.fixes = true;\n","    g.fixes = true;\n    g.wide = Some(alloc::boxed::Box::new(wide::Wide::new()));\n").replace("pub use crate::state::DATA; }","pub use crate::state::DATA; pub use crate::wide::Wide; }")
    open(p,"w").write(s)
