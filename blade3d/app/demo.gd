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
# the new moves one after the other, by finger, v:1 with the puck, v:2 without
func tricks_(part: String) -> void:
	play.own = [5, 5]; play.side = 0; play.keepers = true; play.step = 1.0 / 60.0; play.view = 2; hud.set_.view = 2; hud.set_.touch = 0; hud.set_.crowd = 0; hud.set_.sound = true; hud.set_.fights = false; play.luck = 3; play.house(); play.begin(); r.laws(false, false, false); for i in 200: r.run(1.0 / 60.0, Vector2.ZERO, 0)
	var me := [0]; var mate := [1, 2]; var foe := [6, 7]
	var place := func(name_: String, at: Vector2, face: float, v: Vector2, has: bool, others: Array): # others: who, where, face, speed
		while r.paused() or r.drawing() or r.act(r.you()) != "Free": r.run(1.0 / 60.0, Vector2.ZERO, 0)
		me[0] = r.you(); var m := []; var f := []; for k in r.count(): if r.role(k) != 0 and k != me[0]: (m if r.team(k) == 0 else f).append(k)
		var x := -22.0; for k in m + f: r.put(k, Vector2(x, 9.0 if k % 2 else -9.0), 0.0, Vector2.ZERO); x += 1.0
		mate.assign(m.slice(0, 2)); foe.assign(f.slice(0, 2)); r.put(me[0], at, face, v); r.give(me[0]) if has else r.give(-1)
		for o in others: var k: int = mate[o[0]] if o[0] < 2 else foe[o[0] - 2]; r.put(k, o[1], o[2], o[3]); if o.size() > 4: r.give(k)
		if r.you() != me[0]: print("other man for ", name_)
		r.news(); play.settle(); play.focus = Vector2(clampf(at.x, -23, 23), clampf(at.y, -6, 6)); play.feet = []; for i in r.count() + 1: play.feet.append([Vector3.INF, Vector3.INF])
		hud.show_ = 0.0; hud.strip = name_; hud.strip_t = 2.4; stick(Vector2(0, 0))
	var tap := func(b: int, n: int): press(b, true); await wait(n); press(b, false)
	finger(0, Vector2(200, hud.size.y - 200), true); await wait(2); var up := Vector2(0, -1)
	var last := [""]; process_frame.connect(func(): var q_ := "%s %s mate %s offers %s holder %d %s" % [r.you(), r.act(me[0]), r.act(mate[0]), r.offers(), r.holder(), hud.strip]; if q_ != last[0]: last[0] = q_; print("  ", q_))
	if part == "v:1":
		await place.call("TOE DRAG: TAP D", Vector2(-2, 1), 0.0, Vector2(6.5, 0), true, [[2, Vector2(6.5, 1.1), PI, Vector2(-2.5, 0)]]); stick(up); await wait(24); await tap.call(3, 4); await wait(66)
		await place.call("SPIN-O-RAMA: TAP D TWICE", Vector2(-2, 1), 0.0, Vector2(6.5, 0), true, [[2, Vector2(7, 1.2), PI, Vector2(-2.5, 0)]]); stick(up); await wait(22); await tap.call(3, 4); await wait(5); await tap.call(3, 4); await wait(76)
		await place.call("DROP PASS: PULL BACK, B", Vector2(2, 0), 0.0, Vector2(7, 0), true, [[0, Vector2(-3.5, 0.6), 0.0, Vector2(7, 0)]]); stick(up); await wait(20); stick(-up); await wait(5); await tap.call(1, 4); stick(up); await wait(76)
		await place.call("SAUCER PASS: B OVER A STICK", Vector2(6, 5), -0.5, Vector2(4, 0), true, [[0, Vector2(14, -4), 0.0, Vector2(3, 0)], [2, Vector2(10.6, -0.4), 2.4, Vector2.ZERO]]); stick(Vector2(-0.7, -0.7).normalized()); await wait(9); await tap.call(1, 4); stick(Vector2.ZERO); await wait(76)
		await place.call("WRAPAROUND: C BEHIND THE GOAL", Vector2(28.6, -4.6), PI / 2, Vector2(0, 5), true, []); stick(Vector2(1, 0)); await wait(16); await tap.call(2, 5); await wait(80)
	else:
		await place.call("BLOCK A SHOT: D", Vector2(-14, 0.4), 0.0, Vector2(2, 0), false, [[2, Vector2(-7, 0.4), PI, Vector2(-1, 0), true]]); await wait(24); await tap.call(3, 4); await wait(9); var o_: Vector3 = r.place(foe[0]).origin; var w_: Vector3 = r.place(me[0]).origin; r.give(-1); r.throw_puck(Vector3(o_.x - 1.3, 0.02, o_.z), Vector3(w_.x - o_.x + 1.3, 0, w_.z - o_.z).normalized() * 24.0 + Vector3(0, 1.2, 0), Vector3.ZERO, 0.0); play.sound("shot"); await wait(70)
		await place.call("DIVING POKE CHECK: B TWICE", Vector2(-3, 0), 0.0, Vector2(7, 0), false, [[2, Vector2(1.4, 0.3), 0.0, Vector2(6, 0), true]]); stick(up); await wait(14); await tap.call(1, 3); await wait(5); await tap.call(1, 3); await wait(96)
		await place.call("HIP CHECK: C AT THE BOARDS", Vector2(-2.4, -10.4), 0.0, Vector2(5, 0), false, [[2, Vector2(4.2, -11.9), PI, Vector2(-3.5, 0), true]]); stick(up)
		for i in 70:
			if r.offers().y == 3: break
			await wait(1)
		await tap.call(2, 4); await wait(110)
		await place.call("TIP A SHOT IN: SHOOT, C AGAIN", Vector2(12, 2.4), -0.15, Vector2(2, 0), true, [[0, Vector2(24.2, 1.9), PI, Vector2.ZERO]]); await wait(10); await tap.call(2, 4)
		for i in 60:
			if r.offers().y == 2: break
			await wait(1)
		await tap.call(2, 4); await wait(110)
	quit()
# a real goal and how it is celebrated, p:KIND:LUCK:VIEW:BEFORE:AFTER[:FOR WHOM]
func cheer(part: String) -> void:
	var q := part.split(":"); play.own = []; play.side = 0; play.keepers = true; play.step = 1.0 / 60.0; play.view = int(q[3]); hud.set_.view = play.view; hud.set_.touch = 2; hud.set_.crowd = 0; hud.set_.sound = true; hud.set_.fights = false; play.luck = int(q[2]); play.house(); play.begin(); r.look_on(true); var n := 0
	while not (r.hero() >= 0 and (q.size() < 7 or r.team(r.hero()) == int(q[6]))) and n < 90000: r.run(1.0 / 60.0, Vector2.ZERO, 0); n += 1
	play.begin(); r.look_on(true); for i in n - int(q[4]): r.run(1.0 / 60.0, Vector2.ZERO, 0)
	r.news(); play.feet = []; for i in r.count() + 1: play.feet.append([Vector3.INF, Vector3.INF])
	var p: Vector3 = r.puck().origin; play.focus = Vector2(clampf(p.x, -23, 23), clampf(p.z, -6, 6)); for i in 500: play.leds.run(1.0 / 60.0)
	var done := false
	for i in int(q[4]) + int(q[5]):
		if r.hero() >= 0 and not done: done = true; r.cheer(-1, int(q[1])); print("CHEER ", part, " at ", i, " tick ", n)
		await process_frame
	quit()
# behind and late: the goalkeeper leaves for one more skater, late:SEED:VIEW:BEFORE:AFTER
func late(part: String) -> void:
	var q := part.split(":"); play.own = []; play.side = 0; play.keepers = true; play.step = 1.0 / 60.0; play.view = int(q[2]); hud.set_.view = play.view; hud.set_.touch = 2; hud.set_.crowd = 0; hud.set_.fights = false; play.luck = int(q[1]); play.house()
	var third := func() -> void:
		play.begin(); r.look_on(true)
		while r.period() < 3:
			r.set_clock(0.01)
			for i in 600: if r.stage() == 0: r.run(1.0 / 60.0, Vector2.ZERO, 0)
			r.go_on()
		r.set_score(1, 0); r.set_clock(28.0)
	third.call(); var n := 0
	while not r.pulled(1) and n < 9000: r.run(1.0 / 60.0, Vector2.ZERO, 0); n += 1
	print("LATE ", n, " clock ", r.clock(), " stage ", r.stage()); third.call(); for i in maxi(n - int(q[3]), 0): r.run(1.0 / 60.0, Vector2.ZERO, 0)
	r.news(); play.feet = []; for i in r.count() + 1: play.feet.append([Vector3.INF, Vector3.INF])
	play.after = 0.0; var p: Vector3 = r.puck().origin; play.focus = Vector2(clampf(p.x, -23, 23), clampf(p.z, -6, 6)); for i in 500: play.leds.run(1.0 / 60.0)
	if "find" in part: quit(); return
	for i in int(q[3]) + int(q[4]): await process_frame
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
	hud.set_ = {"touch": 0, "swap": false, "sound": true, "eight": true, "view": {"1": 0, "2": 0, "3": 2, "9": 2, "4": 1}.get(part, 0), "side": 0, "keepers": true, "buzz": false, "time": 1, "ends": true, "change": true, "crowd": 0, "fouls": true, "offside": true, "icing": true, "shine": true, "fights": true, "reel": true, "logic": OS.get_environment("LOGIC") != "0"}; play.view = hud.set_.view; play.own = [0, 0] if part == "3" else [1, 1]; if part.begins_with("f:"): await bout(part); return
	if part.begins_with("p:"): await cheer(part); return
	if part.begins_with("late:"): await late(part); return
	if part.begins_with("v:"): await tricks_(part); return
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
