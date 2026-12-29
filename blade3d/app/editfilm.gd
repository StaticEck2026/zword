extends "res://try.gd"
# shows both editors at work, with a finger that can be seen: godot --write-movie X.avi -s editfilm.gd -- moves|scenes
class Tip extends Control:
	var at := Vector2(900, 500)
	var on := false
	func _process(_d: float) -> void: queue_redraw()
	func _draw() -> void: draw_circle(at, 26 if on else 20, Color(1, 1, 1, 0.45 if on else 0.22)); draw_arc(at, 26 if on else 20, 0, TAU, 40, Color(0.02, 0.05, 0.15, 0.9), 3.0, true)
var tip: Tip
func go(b: Vector2, n: int) -> void:
	var a := tip.at
	for i in n:
		var k := (i + 1.0) / n; tip.at = a.lerp(b, k * k * (3.0 - 2.0 * k)); if tip.on: slide(4, tip.at)
		await wait(1)
func hit(g: RefCounted, id: String, k := 0) -> void:
	for i in range(g.hits.size() - 1, -1, -1): if g.hits[i][1] == id and g.hits[i][2] == k: await touch(g.hits[i][0].get_center()); return
	print("no button ", id)
func touch(p: Vector2) -> void: await go(p, 12); tip.on = true; finger(4, p, true); await wait(3); tip.on = false; finger(4, p, false); await wait(5)
func drag(a: Vector2, b: Vector2, n := 26) -> void: await go(a, 12); tip.on = true; finger(4, a, true); await wait(3); await go(b, n); await wait(5); tip.on = false; finger(4, b, false); await wait(5)
func _initialize() -> void:
	var what: String = OS.get_cmdline_user_args()[0]; main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false
	hud.set_.merge({"touch": 0, "sound": true, "view": 0, "side": 0, "keepers": true, "buzz": false, "time": 1, "crowd": 0, "shine": true}, true); play.own = []; play.luck = 5; play.house(); play.begin(); hud.open(true); hud.menu = false; var layer := CanvasLayer.new(); layer.layer = 9; root.add_child(layer); tip = Tip.new(); layer.add_child(tip)
	if what == "moves":
		var g: RefCounted = hud.moves; r.moves_clear(); g.open(); g.pick(6); g.f = 0; await wait(20); await hit(g, "play"); await wait(34); await hit(g, "play"); await touch(Vector2(g.x_of(11), g.line().end.y - 8)); var p: Vector2 = g.points()[2]; await drag(p, p + Vector2(-20, 46)); p = g.points()[5]; await drag(p, p + Vector2(-60, -90)); p = g.points()[0]; await drag(p, p + Vector2(26, 20)); await drag(Vector2(120, 200), Vector2(330, 210), 30); await hit(g, "slow"); await hit(g, "play"); await wait(70); await hit(g, "play"); await hit(g, "plain"); await wait(12); await hit(g, "play"); await wait(40)
	else:
		var g: RefCounted = hud.scenes; g.first(); g.open(); g.pick(0); await wait(30); await hit(g, "who", 1); await touch(Vector2(g.x_of(45), g.line().end.y - 8)); await wait(6); var p: Vector2 = g.seen(r.place(1).origin); await drag(p, p + Vector2(60, 30)); await hit(g, "undo"); await hit(g, "cam"); g.dist = 13.0; g.mid = Vector3(4, 0.8, -8); g.pitch = 0.32; await wait(6); await hit(g, "play"); await wait(100); await hit(g, "slow"); await wait(70); await hit(g, "slow"); await hit(g, "slow"); await hit(g, "slow"); await wait(60)
		await hit(g, "next", 1); await hit(g, "cam"); await hit(g, "cam"); await wait(4); await hit(g, "play"); await wait(125)
	quit()
