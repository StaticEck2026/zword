//! The rules of the game, called by the Godot side sixty times a second.
use godot::prelude::*;

struct Rink;
#[gdextension]
unsafe impl ExtensionLibrary for Rink {}

#[derive(GodotClass)]
#[class(base=RefCounted, init)]
struct Rules { ticks: i64 }

#[godot_api]
impl Rules {
    #[func]
    fn tick(&mut self) -> i64 { self.ticks += 1; self.ticks }
}
