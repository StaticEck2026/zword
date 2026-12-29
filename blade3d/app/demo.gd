extends "res://try.gd"
# plays little scenes for a film: godot --write-movie x.avi --fixed-fps 60 -s demo.gd -- - SCENE
var pads := Vector2.ZERO; var t := 0
func stick(d: Vector2) -> void: slide(0, Vector2(200, hud.size.y - 200) + d * 78)
func press(i: int, on: bool) -> void: finger(1 + i, hud.spots()[i][0], on)
# a fight, f:LUCK:FROM:TO, begun in the middle of play
func bout(part: String) -> void:
	var q := part.split(":"); play.own = []; play.side = 0; play.keepers = true; play.luck = int(q[1]); play.step = 1.0 / 60.0; play.view = 3; hud.set_.view = 3; hud.set_.touch = 2; hud.set_.crowd = 0; hud.set_.fights = true; play.house(); play.begin(); r.look_on(true); for i in 300: r.run(1.0 / 60.0, Vector2.ZERO, 0)
	while not play.fight_now(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
	# played from the start, painted only from FROM on: cut the rest off afterwards
	r.news(); play.settle(); RenderingServer.render_loop_enabled = int(q[2]) == 0; var was := ["", ""]; var told := ""
	for i in int(q[3]):
		if i == int(q[2]): RenderingServer.render_loop_enabled = true
		await process_frame; if play.boxing.is_empty(): continue
		for k in 2: var n: String = r.act(play.both[k]).replace("Fight(", "").trim_suffix(")"); told += " %d%s%s" % [i, "br"[k], n] if n != was[k] and n in ["Pull", "Swing", "Shove", "Upper", "Floor", "Pin"] else ""; was[k] = n
	print("BOUT ", part, told)
	quit()
# a piece of a whole match with the computer on both sides, SEED:VIEW:FROM:TO
func match_(part: String) -> void:
	var q := part.split(":"); play.own = []; play.side = 0; play.keepers = true; play.luck = int(q[0]); play.step = 1.0 / 60.0; play.view = int(q[1]); hud.set_.view = play.view; hud.set_.touch = 2; hud.set_.crowd = 2 if OS.has_environment("EMPTY") else 0; play.house(); play.begin(); r.look_on(true)
	if q.size() > 4: # the end of the match, the cup, the sheet
		while r.stage() < 2:
			r.run(1.0 / 60.0, Vector2.ZERO, 0); if r.stage() == 1: r.go_on()
		r.news(); play.after = 2.2
	elif int(q[2]) > 0:
		for i in int(q[2]): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		r.news(); play.feet = []; for i in r.count() + 1: play.feet.append([Vector3.INF, Vector3.INF])
		var p: Vector3 = r.puck().origin; play.focus = Vector2(clampf(p.x, -23, 23), clampf(p.z, -6, 6))
	var tour := OS.has_environment("TOUR"); var n := int(q[3]) - int(q[2]); for i in 500: play.leds.run(1.0 / 60.0)
	if OS.has_environment("FOG"): main.tune.v.fog = 1.0; main.tune.use()
	if tour: hud.visible = false; main.looking = true; main.tour = false
	for i in n:
		if tour: var k := float(i) / n; var e := k * k * (3 - 2 * k); main.pos = Vector3(lerpf(-4, 20, e), lerpf(1.7, 2.6, e), lerpf(3.0, 1.0, e)); var d: Vector3 = (Vector3(lerpf(4, 30, e), 0.5, lerpf(12.9, 2.0, e)) - main.pos).normalized(); main.yaw = atan2(-d.x, -d.z); main.pitch = asin(d.y); main.fov = 48.0
		await process_frame
	quit()
# the debug mode, the teams, the interval, a change of players
func show_(part: String) -> void:
	play.own = []; play.side = 0; play.keepers = true; play.luck = 8 if part == "5" else 22; hud.set_.crowd = 0; hud.set_.touch = 2; play.house(); play.begin(); r.look_on(true)
	if part != "7":
		for i in (640 if part == "5" else 900): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		r.news(); play.settle()
	var tap := func(at: Vector2): finger(3, at, true); await wait(2); finger(3, at, false); await wait(1)
	var drag := func(k: String, x: float, n: int):
		var i: int = hud.lab.names().find(k); var q: Array = main.tune.LIST[k]; var g: Rect2 = hud.lab.track(hud.lab.row(i)); var at := func(v: float) -> Vector2: return Vector2(g.position.x + 12 + inverse_lerp(q[2], q[3], v) * (g.size.x - 24), g.get_center().y)
		var a: float = main.tune.v[k]; finger(3, at.call(a), true); for m in n: slide(3, at.call(lerpf(a, x, ease((m + 1.0) / n, -1.8)))); await wait(1)
		finger(3, Vector2.ZERO, false); await wait(8)
	match part:
		"5":
			hud.lab.open(true); await wait(30); await drag.call("turn", 70.0, 50); await drag.call("high", -5.0, 40); await drag.call("far", 0.6, 30); await tap.call(hud.lab.box().position + Vector2(128, 40)); await wait(10); await drag.call("dof", 0.8, 40); await drag.call("sharp", 3.0, 25); await tap.call(hud.lab.box().position + Vector2(208, 40)); await wait(8); await drag.call("mirror", 2.4, 40); await tap.call(hud.lab.box().position + Vector2(288, 40)); await wait(8); await drag.call("lines", 0.2, 35); await tap.call(hud.lab.box().position + Vector2(448, 40)); await wait(70)
		"6":
			hud.open(true); hud.page = "teams"; hud.line = 0; await wait(50); for i in 4: hud.line += 1; await wait(28)
			hud.team_ = 1; hud.line = 2; await wait(70)
		"7":
			while r.stage() == 0: r.run(1.0, Vector2.ZERO, 0)
			r.news(); play.recess(true); play.after = 5.0; await wait(330)
		"8":
			main.looking = true; main.tour = false; main.pos = Vector3(9.5, 2.5, -7.5); var d: Vector3 = (Vector3(5.6, 0.9, -13.0) - main.pos).normalized(); main.yaw = atan2(-d.x, -d.z); main.pitch = asin(d.y); main.fov = 48.0; hud.visible = false; await wait(10); r.change_now(2 if r.you() == 1 else 1); for i in 170: r.run(1.0 / 60.0, Vector2.ZERO, 0); r.news(); await process_frame
	quit()
func _initialize() -> void:
	main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false; var part: String = OS.get_cmdline_user_args()[1]
	hud.set_ = {"touch": 0, "swap": false, "sound": true, "eight": true, "view": {"1": 0, "2": 0, "3": 2, "9": 2, "4": 1}.get(part, 0), "side": 0, "keepers": true, "buzz": false, "time": 1, "ends": true, "change": true, "crowd": 0, "fouls": true, "offside": true, "icing": true, "shine": true, "fights": true}; play.view = hud.set_.view; play.own = [0, 0] if part == "3" else [1, 1]; if part.begins_with("f:"): await bout(part); return
	if part.contains(":"): await match_(part); return
	if part in ["5", "6", "7", "8"]: await show_(part); return
	play.begin(); finger(0, Vector2(200, hud.size.y - 200), true)
	var u := Vector2(0, -1); var d := Vector2(0, 1); var l := Vector2(-1, 0); var g := Vector2(1, 0); var plan := []
	match part:
		"1": r.put(1, Vector2(2, -6), 0.0, Vector2(2, 0)); r.put(2, Vector2(17, 6), PI, Vector2.ZERO); plan = [[0, u], [45, u + l], [70, 2, 1], [76, 2, 0], [90, u + g], [112, u], [118, 3, 1], [124, u + g], [160, 3, 0], [330, null]] # carry, pass, slap shot into the corner
		"2": r.put(2, Vector2(8, 0.5), PI, Vector2(-5, 0)); r.give(2); plan = [[0, u], [18, 3, 1], [24, 3, 0], [80, u], [140, g], [175, u], [215, 1, 1], [220, 1, 0], [260, u], [420, null]] # check him, take it, flip it
		"3": plan = [[0, u], [70, g], [115, u], [160, l], [205, d], [255, d], [330, Vector2.ZERO], [360, null]] # skating, turning, stopping
		"9": r.put(1, Vector2(-6, 0), 0.0, Vector2(6, 0)); r.give(1); r.put(2, Vector2(-1.5, 1.2), PI, Vector2(-2, 0)); plan = [[0, u], [22, 4, 1], [60, u + l], [110, u], [150, u + g], [200, u], [236, 4, 0], [262, 3, 1], [270, 3, 0], [340, null]] # his body before the puck, with the fourth button, then a shot
		"4": plan = [[0, g], [70, g + u], [100, g + d], [140, g], [180, 3, 1], [184, 3, 0], [330, null]] # from the side
	for q in plan:
		while t < q[0]: await process_frame; t += 1
		if q.size() == 3: press(q[1] - 1, q[2] == 1)
		elif q[1] != null: stick((q[1] as Vector2).normalized())
	quit()
