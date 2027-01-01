extends SceneTree
# plays by touching the screen, as a hand would, and looks whether the right things come of it: godot -s try.gd -- OUT W
var main: Node; var play: Node3D; var hud: Control; var r: Object; var good := 0; var bad := 0; var out := ""; var was_ := {}
func check(what: String, ok: bool) -> void:
	if out == "+" or OS.has_environment("SAY"): print(Time.get_ticks_msec(), " ", what)
	if ok: good += 1
	else: bad += 1; print("NOT RIGHT: ", what)
func finger(i: int, at: Vector2, on: bool) -> void: var e := InputEventScreenTouch.new(); e.index = i; e.position = at * root.get_final_transform(); e.position = root.get_final_transform() * at; e.pressed = on; was_[i] = e.position; Input.parse_input_event(e)
func slide(i: int, at: Vector2) -> void: var e := InputEventScreenDrag.new(); e.index = i; e.position = root.get_final_transform() * at; e.relative = e.position - was_.get(i, e.position); was_[i] = e.position; Input.parse_input_event(e)
# long waits are not painted, only played
func blind(on: bool) -> void: RenderingServer.render_loop_enabled = not (on and out == "-")
func wait(n: int) -> void:
	blind(n >= 40); for i in n: await process_frame
	blind(false)
func until(f: Callable, n: int) -> void:
	blind(true)
	for i in n:
		if f.call(): break
		await process_frame
	blind(false)
func pic(n: String) -> void:
	if out in ["-", "+"]: return
	await wait(1); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s_%s.png" % [out, n])
# the sixth man: a skater's body, not the goalkeeper's
var six_ok := 0
var six_bad := 0
func check_six(i: int) -> void:
	var m: Dictionary = play.men.men[i]; if m.who < 2 or r.role(i) == 0: return
	if m.set == play.men.keep or m.kind < 0 or m.kind > 2: six_bad += 1
	else: six_ok += 1
func _initialize() -> void:
	out = OS.get_cmdline_user_args()[0]; Engine.max_fps = 0; main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(3); play = main.play; hud = play.hud; r = play.r; check("rules run", r != null); if r == null: quit(1); return
	hud.set_ = {"touch": 0, "swap": false, "sound": true, "eight": true, "view": 0, "side": 0, "keepers": true, "buzz": true, "time": 4, "ends": true, "change": true, "crowd": 2, "fouls": true, "offside": true, "icing": true, "shine": true, "fights": false, "logic": OS.get_environment("LOGIC") != "0"}; hud.pad = false; var part: String = OS.get_cmdline_user_args()[1]; play.view = 0; play.luck = 77; play.side = 0; play.keepers = true; play.own = [] if part in ["d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "o", "p", "w", "x"] else [1, 1]; play.begin(); await wait(2)
	play.house(); var z: Vector2 = hud.size; var s: Array = hud.spots(); check("everybody there", r.count() == (12 if part in ["d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "o", "p", "w", "x"] else 3)); await pic("start")
	if part == "a":
		# up the ice with the thumb
		finger(0, Vector2(200, z.y - 200), true); slide(0, Vector2(200, z.y - 290)); var x0: float = r.place(0).origin.x; await wait(30); check("up is up the ice", r.place(r.you()).origin.x > x0 + 1.0); await until(func(): return r.holder() == r.you(), 60)
		check("he picks the puck up", r.holder() == r.you()); await wait(10); await pic("carry")
		# pass
		r.put(0, Vector2(-2, 0), 0.0, Vector2(6, 0)); r.put(1, Vector2(6, -5), 0.0, Vector2(5, 0)); r.put(2, Vector2(14, 9), PI, Vector2.ZERO); r.give(0); await wait(2)
		var from: int = r.you(); finger(1, s[1][0], true); await wait(4); check("B passes", r.holder() < 0 or r.holder() != from); finger(1, s[1][0], false); await wait(2); check("then you are the other one", r.you() != from); await pic("pass"); await until(func(): return r.holder() == r.you(), 90)
		check("the pass arrives", r.holder() == r.you()); slide(0, Vector2(200, z.y - 200)); await wait(3)
		# a slap shot high to the right
		r.put(r.you(), Vector2(13, 0), 0.0, Vector2(4, 0)); r.give(r.you()); await wait(2); finger(2, s[2][0], true); await wait(3); slide(0, Vector2(270, z.y - 270)); await wait(9); check("the aim shows", r.aim().y > 0.7 and r.aim().z > 0.4); await pic("wind"); await until(func(): return r.holder() < 0, 60)
		finger(2, s[2][0], false); check("the shot goes", r.puck_speed().length() > 25.0); await wait(3); await pic("shot"); await until(func(): return r.score(0) > 0, 60)
		check("goal, or saved by the post", r.score(0) > 0 or r.puck().origin.x > 20.0); await wait(9); await pic("goal"); check("and it is called for blue", r.score(0) == 0 or hud.strip.begins_with("BLUE")); finger(0, Vector2.ZERO, false); await wait(2); check("thumb off, nobody pushes", hud.stick() == Vector2.ZERO)
	if part == "b":
		# check without the puck
		play.own = [0, 1]; play.begin(); await wait(2); r.put(0, Vector2(-4, 0), 0.0, Vector2(6, 0)); r.put(1, Vector2(1, 0.0), PI, Vector2.ZERO); r.give(1); play.r.give(1); finger(0, Vector2(200, z.y - 200), true); slide(0, Vector2(200, z.y - 290)); await wait(4); finger(2, s[2][0], true); var fell := false
		await until(func(): return String(r.act(1)).begins_with("Down"), 50); fell = String(r.act(1)).begins_with("Down")
		finger(2, s[2][0], false); await wait(6); await pic("check"); await wait(24); check("C knocks him down", fell)
		# hockey stop
		r.put(0, Vector2(-10, 3), 0.0, Vector2(11, 0)); await wait(2); slide(0, Vector2(200, z.y - 110)); await wait(14); check("a hockey stop", r.act(0) == "Stop"); await pic("stop"); finger(0, Vector2.ZERO, false)
	if part == "c":
		# the other cameras
		for v in [1, 2, 3]: finger(3, Vector2(80, 40), true); finger(3, Vector2(80, 40), false); await wait(25); check("camera %d" % v, play.view == v); await pic("cam%d" % v)
		finger(3, Vector2(80, 40), true); finger(3, Vector2(80, 40), false); await wait(2); check("the sky cam", play.view == 7)
		finger(3, Vector2(80, 40), true); finger(3, Vector2(80, 40), false); await wait(2); check("and round again", play.view == 0)
		# menu
		finger(3, hud.corner().get_center(), true); finger(3, hud.corner().get_center(), false); await wait(3); check("the menu opens and time stands", hud.menu and play.paused); await pic("menu"); var p: Rect2 = hud.panel()
		var tap := func(key: String) -> void:
			for i in hud.rows.size():
				if hud.rows[i][0] == key: var q: Rect2 = hud.panel(); var at := q.position + Vector2(300, 88 + (i + 0.5) * hud.step()); finger(4, at, true); finger(4, at, false)
			await wait(2)
		await tap.call("controls"); check("the page with the controls", hud.page == "controls"); await tap.call("swap"); check("B and C change places", hud.set_.swap); await tap.call("swap"); check("and back", not hud.set_.swap)
		await tap.call("touch"); check("fewer buttons", hud.set_.touch == 1); await tap.call("touch"); await tap.call("touch"); await tap.call("back"); play.own = []; await tap.call("match"); await tap.call("players"); check("four on four", r.count() == 10); await pic("menu4"); await tap.call("keepers"); check("no goalkeepers", r.count() == 8 and not hud.set_.keepers); await tap.call("players"); await tap.call("players"); check("you alone", r.count() == 1); await tap.call("keepers"); check("against a goalkeeper", r.count() == 3); await tap.call("players"); check("whole teams again", r.count() == 12)
		await tap.call("crowd"); check("a full house", hud.set_.crowd == 0 and play.crowd.spots.size() > 900); await tap.call("crowd"); check("half a crowd", hud.set_.crowd == 1); await tap.call("crowd"); check("nobody", hud.set_.crowd == 2); await tap.call("periods"); check("two minutes a period", absf(r.clock() - 120.0) < 1.0); await tap.call("ends"); await tap.call("change"); check("ends and changes off", not hud.set_.ends and not hud.set_.change); await tap.call("back"); check("back on the first page", hud.page == "")
		await tap.call("look"); await wait(20); check("a look round", main.looking); await pic("look"); finger(3, hud.corner().get_center(), true); finger(3, hud.corner().get_center(), false); await wait(3); check("back to the menu", hud.menu and not main.looking); await tap.call("on"); check("play on", not hud.menu and not play.paused)
		# pad and keys
		var j := InputEventJoypadButton.new(); j.button_index = JOY_BUTTON_A; j.pressed = true; Input.parse_input_event(j); await wait(2); check("a pad hides the touch buttons", not hud.touch_on()); await pic("pad"); finger(5, Vector2(640, 300), true); finger(5, Vector2(640, 300), false); await wait(2); check("a finger brings them back", hud.touch_on())
		var k := InputEventKey.new(); k.physical_keycode = KEY_RIGHT; k.keycode = KEY_RIGHT; k.pressed = true; Input.parse_input_event(k); await wait(2); check("arrow keys steer", hud.stick().x > 0.5)
		# an hour's worth of hands in a few seconds of picture
		k = InputEventKey.new(); k.physical_keycode = KEY_RIGHT; k.keycode = KEY_RIGHT; k.pressed = false; Input.parse_input_event(k); seed(3); var ok := true
		for i in 90:
			finger(0, Vector2(200, z.y - 200), i % 7 != 0); slide(0, Vector2(200, z.y - 200) + Vector2.from_angle(randf() * TAU) * 80); finger(1 + randi() % 2, s[randi() % 3][0], randf() < 0.5); await wait(2); var q: Vector3 = r.puck().origin; ok = ok and q.is_finite() and absf(q.x) < 31 and absf(q.z) < 13.5 and main.cam.position.is_finite()
		check("wild hands", ok); check("limbs reach", r.stuck_limbs() < 0.2)
	if part == "d":
		# whole teams: a face-off, then a while of play with nobody touching the screen but for a button now and then
		check("two goalkeepers", r.role(5) == 0 and r.role(11) == 0); check("a face-off", r.drawing() and r.role(r.you()) == 4); await wait(30); await pic("draw"); finger(0, Vector2(200, z.y - 200), true); slide(0, Vector2(200, z.y - 110)); var land := func(): return r.puck().origin.y < 0.2
		var won := 0
		for n in 5:
			if n: r.restart(); await wait(2)
			await until(land, 240); finger(1, s[1][0], true); await wait(3); finger(1, s[1][0], false); await until(func(): return not r.drawing(), 60); won += int(r.puck_speed().x < 0.0 and not r.drawing())
		check("pressing in time wins face-offs", won >= 2); print("went for: won ", won, " of 5 face-offs"); await pic("won"); finger(0, Vector2.ZERO, false)
	if part == "i":
		# the referee and his rules, all from the screen: a foul, the box, the man back; offside; a penalty shot
		finger(3, hud.corner().get_center(), true); finger(3, hud.corner().get_center(), false); await wait(3); hud.choose(2, 1); var tap := func(key: String) -> void:
			for i in hud.rows.size(): if hud.rows[i][0] == key: var at: Vector2 = hud.panel().position + Vector2(300, 88 + (i + 0.5) * hud.step()); finger(4, at, true); finger(4, at, false); break
			await wait(2)
		check("the page fits", hud.panel().end.y < z.y and hud.panel().position.y > 0.0); await pic("match"); await tap.call("rules"); check("the rules", hud.page == "rules" and hud.panel().position.y > 0.0); await pic("rules"); for k in ["fouls", "offside", "icing"]: await tap.call(k); check(k + " off", not hud.set_[k]); await tap.call(k); check(k + " on again", hud.set_[k])
		hud.open(false); play.begin(); await wait(3); check("the referee is there", play.men.official.size() > 0 and play.men.official.node.visible); await until(func(): return not r.drawing(), 400)
		r.accuse(8, 7); check("his arm goes up", r.arm_up()); await until(func(): return r.called().x == 7, 900); check("tripping", r.called() == Vector2i(7, 8) and hud.banner == "TRIPPING"); await wait(80); check("the camera looks at him", play.close() and main.cam.position.distance_to(r.place(r.count()).origin) < 6.0); await pic("sign")
		await until(func(): return r.drawing(), 600); check("a man less, in the box", r.on_ice(1) == 4 and r.serving().size() == 4 and r.act(8) == "Boxed"); await pic("less"); await until(func(): return not r.drawing(), 400); var left: int = r.serving()[2]; await wait(130); check("his time runs", r.serving().is_empty() or r.serving()[2] < left)
		play.begin(); await wait(2); await until(func(): return not r.drawing(), 400); r.alone_now(4); await until(func(): return r.alone() >= 0 and not r.paused(), 700); check("a penalty shot, and it is yours", r.alone() == 4 and r.you() == 4 and r.holder() == 4); await pic("alone"); finger(0, Vector2(200, z.y - 200), true); slide(0, Vector2(200, z.y - 290)); await wait(60); check("he skates", r.speed(4) > 4.0); await until(func(): return r.place(4).origin.x > 19.0, 200); finger(2, s[2][0], true); await wait(10); finger(2, s[2][0], false); finger(0, Vector2.ZERO, false); await until(func(): return r.alone() < 0, 700); check("and the match goes on", r.alone() < 0)
		check("limbs reach", r.stuck_limbs() < 0.25)
	if part == "f":
		var home := true; var most := 0.0; var t0 := Time.get_ticks_usec()
		for i in 420:
			await process_frame; for k in [5, 11]: home = home and absf(r.place(k).origin.x) > 17.0
			most = maxf(most, r.stuck_limbs()); if i in [100, 200, 300, 400]: await pic("play%d" % i)
		check("goalkeepers stay at home", home); check("limbs are long enough", most < 0.22); check("nobody steers a goalkeeper", r.role(r.you()) != 0)
	if part in ["g", "h"]:
		# a whole match against the clock, its last seconds at least; each time a finger brings the next thing
		hud.set_.time = 0; play.own = []; play.begin(); await wait(2); var tap := func() -> void: finger(6, Vector2(640, 420), true); await wait(1); finger(6, Vector2(640, 420), false); await wait(1)
		check("two minutes on the clock", absf(r.clock() - 120.0) < 1.0); var up: Vector2 = play.steer(Vector2(0, -1)); var from: float = main.cam.position.x
		if part == "h": # quickly to the third period
			for n in 2:
				r.set_clock(0.01); for i in 500: if r.stage() == 0: r.run(1.0 / 60.0, Vector2.ZERO, 0)
				r.go_on()
			r.news(); play.after = 0.0; check("the third period", r.period() == 3)
		for n in ([0, 1] if part == "g" else [2]):
			r.set_score(1 if n < 2 else 2, 1); for i in 400: if r.drawing(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
			r.set_clock(0.4); await until(func(): return r.stage() > 0, 200); check("siren %d" % n, r.stage() == (2 if n == 2 else 1)); await wait(20); if n == 0: await pic("siren")
			if n < 2:
				await until(func(): return play.scene, 260); check("the machine comes out", play.scene and play.interval.visible and not hud.sheet and not play.men.men[0].node.visible); await wait(200); check("and drives", play.interval.s > 5.0); if n == 0: await pic("machine")
				await tap.call(); await wait(2); check("the sheet comes", hud.sheet); await wait(70); await pic("sheet%d" % n); await tap.call(); await wait(4); check("the next period", r.period() == n + 2 and r.stage() == 0 and not hud.sheet and r.clock() > 119.0 and not play.scene and play.men.men[0].node.visible)
				if n == 0: await wait(3); check("the arena lies as before, the sides have changed ends", play.steer(Vector2(0, -1)).dot(up) > 0.9 and main.cam.position.x < play.focus.x and r.way(0) < 0.0 and r.way(1) > 0.0); await pic("second")
				else: check("and back again", play.steer(Vector2(0, -1)).dot(up) > 0.9 and main.cam.position.x < play.focus.x and r.way(0) > 0.0)
		if part == "g": print(good, " right, ", bad, " not"); quit(1 if bad else 0); return
		await until(func(): return play.party >= 0, 300); check("the cup", play.party >= 0 and r.team(play.party) == 0 and play.cup.visible); await wait(200); await pic("cup"); await tap.call(); check("the last sheet", hud.sheet and r.stage() == 2); await wait(70); await pic("final"); await tap.call(); await wait(3); check("a new match", r.stage() == 0 and r.score(0) == 0 and r.period() == 1)
	if part == "e":
		# a shot at the goalkeeper: he does something about it
		var saves := 0
		for n in 6:
			play.begin(); await wait(1); r.put(0, Vector2(15 + n, n * 0.7 - 2), 0.0, Vector2(4, 0)); for k in range(6, 11): r.put(k, Vector2(-8, k - 8), PI, Vector2.ZERO)
			r.give(0); await wait(12); finger(0, Vector2(200, z.y - 200), true); slide(0, Vector2(200 + (70 if n % 2 else -70), z.y - 200 - (70 if n % 3 else -70))); finger(2, s[2][0], true); await wait(4); finger(2, s[2][0], false); await wait(2); var did := false
			for i in 60:
				await process_frame; if out == "+" and i % 5 == 0: print(n, " ", i, " ", r.act(11), " ", r.act(0), " puck ", r.puck().origin, " holder ", r.holder(), " he ", r.place(11).origin)
				did = did or r.act(11).begins_with("Save") or r.act(11) == "Hold"; if i == 28 - n * 3: await pic("save%d" % n)
			finger(0, Vector2.ZERO, false); await wait(1); saves += int(did)
		check("he goes for the puck", saves >= 4); print("went for ", saves, " of 6; score ", r.score(0), ":", r.score(1))
	if part == "j":
		# the debug mode: everything with a finger
		var tap := func(at: Vector2): finger(3, at, true); await wait(1); finger(3, at, false); await wait(1)
		var tune: Node = main.tune; var lab: RefCounted = hud.lab; DirAccess.remove_absolute(ProjectSettings.globalize_path("user://tuning.txt")); tune.standard(); tune.use(); tune.folders = [OS.get_user_data_dir()]; var first: String = tune.write(0); var pos: Vector3 = main.cam.position
		await tap.call(hud.corner().get_center()); var rows := []; for q in hud.rows: rows.append(q[0])
		await tap.call(Vector2(z.x / 2, hud.panel().position.y + 88 + 48 * (rows.find("lab") + 0.5))); check("the debug mode opens and the game goes on", lab.on and not hud.menu and not play.paused); await pic("debug")
		check("opening it changes nothing", tune.write(0) == first and tune.lens == null)
		# every slider to both ends and back to its standard by its number
		for p in lab.last():
			await tap.call(lab.tab(p).get_center()); check("page %d" % p, lab.page == p); var n: Array = lab.names(); if lab.switches(): continue # those are tried in part u

			for i in n.size():
				if n[i] == "view" or n[i] == "knock": continue
				var q: Array = tune.LIST[n[i]]; var g: Rect2 = lab.track(lab.row(i)); finger(3, Vector2(g.position.x + g.size.x * 0.5, g.get_center().y), true); await wait(1); slide(3, Vector2(g.end.x + 300, g.get_center().y)); await wait(1); var most: bool = is_equal_approx(tune.v[n[i]], q[3]); slide(3, Vector2(g.position.x - 200, g.get_center().y)); await wait(1); var least: bool = is_equal_approx(tune.v[n[i]], q[2]); finger(3, Vector2.ZERO, false); await wait(1)
				await tap.call(Vector2(lab.row(i).end.x - 24, g.get_center().y)); var up_: bool = tune.v[n[i]] > q[2]; await tap.call(Vector2(lab.row(i).end.x - 30, lab.row(i).position.y + 6)); check("slider %s %s %s %s" % [n[i], most, least, up_], most and least and up_ and is_equal_approx(tune.v[n[i]], q[4]))
			check("no knob outside the board", lab.row(n.size() - 1).end.y < lab.foot(0).position.y)
		check("all back to the standard", tune.write(0) == first)
		# point of view, freeze, and turning the camera with a finger on the picture
		await tap.call(lab.tab(0).get_center()); for k in 8: await tap.call(Vector2(lab.row(0).end.x - 24, lab.track(lab.row(0)).get_center().y)); await wait(3); check("view %d" % k, play.view == (k + 1) % 8 and main.cam.position.is_finite())
		await tap.call(lab.foot(0).get_center()); check("frozen", play.paused); finger(3, Vector2(300, 300), true); await wait(1); slide(3, Vector2(200, 300)); await wait(1); finger(3, Vector2(200, 300), false); await wait(3); check("the finger turns the camera", absf(tune.v.turn) > 10.0); await pic("turned"); await tap.call(lab.foot(0).get_center()); check("and goes on", not play.paused)
		# other values, saved, changed, read again
		tune.v.dof = 0.6; tune.v.lines = 0.4; tune.v.mirror = 1.5; tune.v.far = 1.2; tune.use(); await wait(5); await pic("lens"); check("the lens is there", tune.lens.visible); hud.set_.view = 3; play.view = 3; await tap.call(lab.tab(lab.last()).get_center()); check("page file", lab.page == lab.last()); await pic("file"); var want: String = tune.write(3)
		await tap.call(lab.row(0).get_center()); check("saved", FileAccess.get_file_as_string("user://tuning.txt") == want); await tap.call(lab.row(1).get_center()); check("exported " + lab.said, lab.said.begins_with("WRITTEN")); var file: String = lab.said.trim_prefix("WRITTEN: "); if FileAccess.file_exists(file): check("the same text", FileAccess.get_file_as_string(file) == want)
		await tap.call(lab.row(3).get_center()); check("copied", lab.said.begins_with("COPIED")); var clip := DisplayServer.clipboard_get(); check("copy is whole", clip == want)
		await tap.call(lab.row(5).get_center()); check("asks first", tune.v.dof > 0.5); await tap.call(lab.row(5).get_center()); check("standard again", tune.v.dof == 0.0 and tune.v.lines == 1.0); play.view = 0; hud.set_.view = 0
		await tap.call(lab.row(4).get_center()); check("pasted", tune.v.dof == 0.6 and tune.v.lines == 0.4 and play.view == 3 and lab.said.begins_with("TAKEN"))
		DisplayServer.clipboard_set("hello\nfar = nan\nzoom = 99\nmirror = x\nview = MOON"); lab.take(DisplayServer.clipboard_get(), "none"); check("nonsense does no harm", tune.v.zoom == 3.0 and tune.v.far == 1.2 and tune.v.mirror == 1.5); lab.take("hello", "NONE"); check("and is said", lab.said == "NONE")
		if FileAccess.file_exists(file): lab.chosen(true, PackedStringArray([file])); check("the file is read", tune.write(play.view) == want); DirAccess.remove_absolute(file)
		lab.chosen(true, PackedStringArray(["/nowhere.txt"])); check("no such file", lab.said.contains("READ")); lab.chosen(false, PackedStringArray()); check("nothing chosen", lab.said == "NO FILE CHOSEN.")
		# as at the next start
		tune.standard(); tune.start(main); check("the next start has them", tune.write(3) == want); await tap.call(lab.foot(1).get_center()); check("hidden", lab.small_ and hud.touch_on()); await pic("hidden"); await tap.call(lab.box().get_center()); check("and back", not lab.small_); await tap.call(lab.foot(2).get_center()); check("closed", not lab.on); DirAccess.remove_absolute(ProjectSettings.globalize_path("user://tuning.txt")); tune.standard(); tune.use()
	if part == "k":
		# both teams on paper
		var tap := func(at: Vector2): finger(3, at, true); await wait(1); finger(3, at, false); await wait(1)
		await tap.call(hud.corner().get_center()); var rows := []; for q in hud.rows: rows.append(q[0])
		await tap.call(Vector2(z.x / 2, hud.panel().position.y + 88 + 48 * (rows.find("teams") + 0.5))); check("the teams", hud.menu and hud.page == "teams"); var seen := {}
		for t in 2:
			await tap.call(Vector2(z.x / 2 - 458 + t * 190, z.y / 2 - 266)); check("team %d" % t, hud.team_ == t)
			for i in 11: await tap.call(hud.team_row(i).get_center()); var a: Array = hud.people()[i]; var c: PackedStringArray = play.men.card(t, a[0], a[1]); seen[c[0]] = hud.shirt(t, a[0], a[1]); if hud.line != i or c.size() != (16 if a[0] == 0 else 19): check("player %d" % i, false)
			await pic("team%d" % t)
		check("22 players", seen.size() == 22); await tap.call(Vector2(z.x / 2 + 490, z.y / 2 - 266)); check("back in the menu", hud.menu and hud.page == ""); await tap.call(hud.corner().get_center()); check("shut", not hud.menu)
	if part == "l":
		# the camera on the cables, half a minute (not painted, only worked out): never through the roof or the ice, never a jerk
		RenderingServer.render_loop_enabled = false; main.tune.v.shake = 0.0
		for v in [3, 7, 4, 6]:
			play.view = v; hud.set_.view = v; await wait(3); RenderingServer.render_loop_enabled = false; r.look_on(true); var was: Vector3 = main.cam.position; var speed := Vector3.ZERO; var top := 0.0; var jerk := 0.0; var low := 99.0; var out_ := 0.0; var turn := 0.0; var way: Vector3 = -main.cam.global_transform.basis.z
			for i in (1800 if v in [3, 7] else 400):
				await process_frame; var p: Vector3 = main.cam.position; var s_ := (p - was) * 60.0; var w: Vector3 = -main.cam.global_transform.basis.z
				if i > 2: jerk = maxf(jerk, (s_ - speed).length())
				turn = maxf(turn, rad_to_deg(way.angle_to(w))); top = maxf(top, s_.length()); low = minf(low, p.y); out_ = maxf(out_, absf(p.x)); was = p; speed = s_; way = w
			print("view %d: right, fastest %.1f m/s, change in a frame %.2f m/s, lowest %.1f m, furthest %.1f m, turns %.1f deg a frame" % [v, top, jerk, low, out_, turn]); if v == 3: check("a quiet flight", top < 18.0 and jerk < 1.5 and low > 2.2 and out_ < 36.0 and turn < 3.0); if v == 7: check("the sky camera", top < 26.0 and top > 8.0 and jerk < 1.8 and low > 8.0 and out_ < 32.0 and turn < 3.0)
		RenderingServer.render_loop_enabled = true; r.look_on(false); play.view = 3; hud.set_.view = 3; await wait(20); var a_: Vector3 = -main.cam.global_transform.basis.z; var s2: Vector2 = play.steer(Vector2(0, -1)); check("up is away from the camera", s2.normalized().dot(Vector2(a_.x, a_.z).normalized()) > 0.95); play.view = 0; hud.set_.view = 0; check("as ever in the first view", play.steer(Vector2(0, -1)).dot(Vector2(1, 0)) > 0.99)
	if part == "n":
		# his body before the puck, by finger: the fourth button, and the first one held down; a short press still lifts the puck
		r.laws(false, false, false); RenderingServer.render_loop_enabled = false; for i in 200: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var set_up := func(): await until(func(): return r.act(r.you()) == "Free" and not r.paused() and not r.drawing(), 600); r.news(); r.put(r.you(), Vector2.ZERO, 0.0, Vector2(2, 0)); r.give(r.you()); await wait(2)
		await set_up.call(); check("the shield button is there with the puck", hud.shields()); finger(4, s[3][0], true); await wait(14); check("he puts his body before it", r.act(r.you()) == "Shield" and r.holder() == r.you()); finger(4, Vector2.ZERO, false); await wait(3); check("and stops as the finger is lifted", r.act(r.you()) != "Shield" and r.holder() == r.you())
		await set_up.call(); finger(4, s[0][0], true); await wait(20); check("the same with the first button held", r.act(r.you()) == "Shield"); finger(4, Vector2.ZERO, false); await wait(12); check("and the puck is still his", r.holder() == r.you())
		await set_up.call(); finger(4, s[3][0], true); await wait(12); finger(5, s[1][0], true); await wait(12); check("a pass straight out of it", r.holder() != r.you() or r.act(r.you()) == "Pass"); finger(4, Vector2.ZERO, false); finger(5, Vector2.ZERO, false)
		await set_up.call(); finger(4, s[0][0], true); await wait(4); finger(4, Vector2.ZERO, false); var up := 0.0; for i in 30: await wait(1); up = maxf(up, r.puck().origin.y)
		check("a short press lifts it as ever", up > 0.3); await wait(5); r.give(-1); await wait(2); check("without the puck the button blocks", hud.shields()); finger(4, s[3][0], true); await wait(5); check("down he goes before the shot", r.act(r.you()) == "Block" and r.fight().is_empty()); finger(4, Vector2.ZERO, false); RenderingServer.render_loop_enabled = true
	if part == "s":
		# every one of the new moves by finger, and the page that tells how
		r.laws(false, false, false); RenderingServer.render_loop_enabled = false; for i in 200: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var me := [0]; var calm := func(at: Vector2, face: float, v: Vector2, has: bool):
			await until(func(): return r.act(r.you()) == "Free" and not r.paused() and not r.drawing(), 700); r.news(); me[0] = r.you(); var x_ := -24.0
			for k in r.count(): if k != me[0] and r.role(k) != 0: r.put(k, Vector2(x_, 9.0 if k % 2 else -9.0), 0.0, Vector2.ZERO); x_ += 0.9
			r.put(me[0], at, face, v); r.give(me[0] if has else -1); if not has: r.throw_puck(Vector3(-15, 0, 0), Vector3.ZERO, Vector3.ZERO, 0.0)
			await wait(1)
		var tap := func(b: int): finger(4, s[b][0], true); await wait(3); finger(4, Vector2.ZERO, false); await wait(1)
		var mate := -1; var foe := -1; var pick := func():
			mate = -1; foe = -1
			for k in r.count(): if r.role(k) != 0 and k != r.you(): if r.team(k) == 0: mate = k
			for k in r.count(): if r.role(k) != 0 and r.team(k) == 1: foe = k
			return [mate, foe]
		var is_ := func(a: String) -> bool: return r.act(me[0]).begins_with(a)
		await calm.call(Vector2.ZERO, 0.0, Vector2(6, 0), true); await tap.call(3); await wait(2); check("toe drag, " + r.act(me[0]), is_.call("Drag") and r.holder() == me[0]); await tap.call(3); await wait(3); check("spin-o-rama", is_.call("Reverse")); await wait(40); check("and still his", r.holder() == me[0])
		await calm.call(Vector2.ZERO, 0.0, Vector2(6, 0), true); var q_: Array = pick.call(); r.put(q_[0], Vector2(-4.5, 0.3), 0.0, Vector2(6, 0)); finger(0, Vector2(200, z.y - 200), true); slide(0, Vector2(200, z.y - 122)); await wait(3); check("a drop pass is offered %s %s" % [r.offers(), r.act(me[0])], r.offers().x == 2); await tap.call(1); check("left behind", is_.call("Leave")); finger(0, Vector2.ZERO, false); await wait(50); check("the man behind has it", r.holder() == q_[0] or r.holder() == r.you() and r.you() == q_[0])
		await calm.call(Vector2(28.3, -2.4), PI / 2, Vector2(0, 3), true); check("round the goal is offered", r.offers().y == 1); await tap.call(2); check("wraparound", is_.call("Wrap"))
		await calm.call(Vector2.ZERO, 0.0, Vector2(2, 0), false); await tap.call(3); check("block", is_.call("Block")); await calm.call(Vector2.ZERO, 0.0, Vector2(4, 0), false); r.throw_puck(Vector3(3.2, 0, 0), Vector3.ZERO, Vector3.ZERO, 0.0); q_ = pick.call(); r.put(q_[1], Vector2(3.6, 0), PI, Vector2.ZERO); r.give(q_[1]); await tap.call(1); check("the dive is offered", r.offers().x == 1 or is_.call("Dive")); await tap.call(1); check("dive", is_.call("Dive"))
		await calm.call(Vector2(0, -10.6), 0.0, Vector2(5, 0), false); q_ = pick.call(); r.put(q_[1], Vector2(1.6, -11.9), PI, Vector2(-3, 0)); r.give(q_[1]); await wait(1); check("a hip check is offered", r.offers().y == 3); await tap.call(2); check("hip check", is_.call("Hip"))
		await calm.call(Vector2(24.6, 0.4), PI, Vector2.ZERO, false); q_ = pick.call(); r.put(q_[0], Vector2(14, 3), 0.0, Vector2.ZERO); r.give(q_[0]); r.put(me[0], Vector2(24.6, 0.4), PI, Vector2.ZERO); await wait(1); var mine: bool = r.you() == me[0]
		if mine: check("a tip is offered", r.offers().y == 2); finger(4, s[2][0], true); await wait(4); check("blade ready", is_.call("Tip")); finger(4, Vector2.ZERO, false)
		# a goal, his celebration, and past it with a button
		for k in 11:
			await until(func(): return not r.paused() and not r.drawing() and r.act(r.you()) == "Free", 900); r.cheer(0, k); await wait(100); check("celebration %d is running" % k, r.hero() >= 0 and r.cheering() in [k, 2]); await tap.call(0); await wait(60); check("a button ends it", r.hero() < 0)
		RenderingServer.render_loop_enabled = true; var row := func(n: String) -> Vector2: return Vector2(z.x / 2, hud.panel().position.y + 88 + hud.step() * (hud.rows.map(func(w_): return w_[0]).find(n) + 0.5))
		await until(func(): return not r.paused(), 900); await wait(1); finger(4, hud.corner().get_center(), true); await wait(2); finger(4, Vector2.ZERO, false); await wait(2); for w_ in ["controls", "tricks"]: finger(4, row.call(w_), true); await wait(2); finger(4, Vector2.ZERO, false); await wait(2)
		check("how to do the moves", hud.page == "tricks" and hud.rows.size() == 14); check("it fits", hud.panel().position.y >= 0.0 and hud.panel().end.y <= z.y); await pic("tricks"); finger(4, Vector2(z.x / 2, hud.panel().position.y + 130), true); await wait(2); finger(4, Vector2.ZERO, false); await wait(2); check("nothing to choose there", hud.page == "tricks"); finger(4, row.call("back"), true); await wait(2); finger(4, Vector2.ZERO, false); await wait(2); check("and back", hud.page == "controls")
	if part == "p":
		# falling by himself: the button in the debug mode, over the boards at the bench, the switch, and a match with many falls
		var l: RefCounted = hud.lab; var t: Node = main.tune; var tap := func(at: Vector2) -> void: finger(4, at, true); await wait(1); finger(4, at, false); await wait(2)
		while r.drawing() or r.paused(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var fell := func() -> int: var q := range(r.count()).filter(func(i): return r.limp_now(i)); return -1 if q.is_empty() else q[0]
		l.open(true); l.page = t.PAGES.find("RAGDOLL"); await wait(3); check("the page", l.names().size() == 7 and l.names()[6] == "knock"); await pic("ragdoll"); check("nobody falls", fell.call() < 0)
		await tap.call(l.row(6).get_center()); var who: int = fell.call(); check("knocked over", who >= 0); await wait(12); await pic("fallen"); await until(func(): return who < 0 or r.act(who) == "Free", 400); check("up again", who >= 0 and r.act(who) == "Free")
		t.v.doll = 0.0; t.use(); await wait(2); await tap.call(l.row(6).get_center()); check("switched off: the old falls", fell.call() < 0); t.v.doll = 1.0; t.use(); l.open(false); await wait(400)
		while r.drawing() or r.paused(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var y: int = r.you(); var most := 0.0; var heard := false; var how := ""; var goes := 0 # now and then the boards stop him
		while goes < 4 and not (most > 13.4 and heard):
			goes += 1; y = r.you(); await until(func(): return r.act(y) == "Free" and not r.paused() and not r.drawing(), 900); r.put(y, Vector2(6.1, -11.7), -1.5, Vector2(0, -3)); await wait(2); r.knock(y, Vector2(0, -1), 14.0); how = r.act(y); most = 0.0; heard = false
			for i in 130: await wait(1); most = maxf(most, -r.place(y).origin.z); heard = heard or play.thud > 0.0
		check("over the boards %.1f %s" % [most, how], most > 13.4); check("it can be heard", heard); await until(func(): return -r.place(y).origin.z < 12.6 and r.act(y) == "Free", 600); check("back on the ice", -r.place(y).origin.z < 12.7)
		var falls := 0; var wrong := 0; var down := {}
		for i in 5000:
			if i % 40 == 0: var k: int = randi() % r.count(); if r.role(k) != 0 and r.act(k) == "Free" and not r.drawing() and not r.paused(): r.knock(k, Vector2.from_angle(randf() * TAU), randf_range(0.0, 20.0)); falls += 1
			r.run(1.0 / 60.0, Vector2.ZERO, 0)
			for k in r.count():
				var p: Vector3 = r.place(k).origin; if not p.is_finite() or absf(p.x) > 33.0 or absf(p.z) > 15.5: wrong += 1
				down[k] = down.get(k, 0) + 1 if r.limp_now(k) else 0; if down[k] > 200: wrong += 1
		check("%d falls in a match, %d wrong" % [falls, wrong], falls > 25 and wrong == 0)
	if part == "o":
		# the LED boards and their editor, the show after a goal, the fog
		var l: Node3D = play.leds; var g: RefCounted = hud.signs; l.first(); var tap := func(at: Vector2) -> void: finger(4, at, true); await wait(1); finger(4, at, false); await wait(2)
		var kinds := {}; for a in l.ads: kinds[a.anim] = true
		check("20 texts, 20 animations", l.ads.size() == 20 and kinds.size() == 20 and l.ANIMS.size() == 20 and l.MASK.size() == 20 and l.LONG.size() == 20); var glyphs := true
		for a in l.ads: for c in a.text + a.small: glyphs = glyphs and (c == " " or hud.big.has_char(c.unicode_at(0)))
		check("every letter can be painted", glyphs); for a in l.ads: check("in and out again: " + a.text, l.parse(l.line(a)).hash() == {"on": a.on, "text": a.text, "small": a.small, "anim": a.anim, "col": a.col, "pic": a.pic, "sec": a.sec}.hash())
		l.restart(); for i in 2400: l.run(1.0 / 60.0)
		var up := {}; for k in 4: up[l.rows[4 + k].now.text] = true
		check("four different ones at a time", up.size() == 4); var all := {}; for i in 9000: l.run(1.0 / 60.0); all[l.rows[4].now.text] = true
		check("each comes in turn %d" % all.size(), all.size() == 20)
		await tap.call(hud.corner().get_center()); var row := func(n: String) -> Vector2: return Vector2(z.x / 2, hud.panel().position.y + 88 + hud.step() * (hud.rows.map(func(w_): return w_[0]).find(n) + 0.5))
		check("the menu fits", hud.panel().position.y >= 0.0 and hud.panel().end.y <= z.y); await tap.call(row.call("make")); check("the editors", hud.page == "make" and hud.rows.size() == (4 if r.reel_list().is_empty() else 5)); await tap.call(row.call("signs")); check("the editor", hud.menu and hud.page == "signs" and g.show_.visible); check("it fits", g.box().position.y >= 0 and g.box().end.y <= z.y and g.box().end.x <= z.x); await pic("signs")
		await tap.call(g.row(2).get_center()); check("chosen", g.at == 2); var was: int = l.ads[2].anim; await tap.call(Vector2(g.field(2).end.x - 30, g.field(2).get_center().y)); check("another animation", l.ads[2].anim == (was + 1) % 20); await tap.call(Vector2(g.field(2).position.x + 190, g.field(2).get_center().y)); check("and back", l.ads[2].anim == was)
		var c0: String = l.ads[2].col; await tap.call(Vector2(g.field(3).end.x - 30, g.field(3).get_center().y)); check("colour", l.ads[2].col != c0); var p0: String = l.ads[2].pic; await tap.call(Vector2(g.field(4).end.x - 30, g.field(4).get_center().y)); check("picture", l.ads[2].pic != p0); var s0: float = l.ads[2].sec; await tap.call(Vector2(g.field(5).end.x - 30, g.field(5).get_center().y)); check("seconds", l.ads[2].sec == s0 + 1.0)
		await tap.call(g.do_(0).get_center()); check("a new one, ready to write", l.ads.size() == 21 and g.at == 3 and g.pen != null and g.pen.has_focus()); g.pen.text = "Hello Größe; = you/ #1 & all?"; g.pen.text_changed.emit(g.pen.text); await wait(2); await pic("writing"); g.pen.text_submitted.emit(g.pen.text); await wait(3); check("written: " + l.ads[3].text, g.pen == null and l.ads[3].text == "HELLO GROESSE YOU 1 & ALL?")
		await tap.call(g.do_(2).get_center()); check("up", g.at == 2 and l.ads[2].text.begins_with("HELLO")); await tap.call(g.do_(3).get_center()); check("down", g.at == 3); await tap.call(Vector2(g.row(3).end.x - 30, g.row(3).get_center().y)); check("switched off", not l.ads[3].on and l.live().size() == 20); await tap.call(g.do_(4).get_center()); check("asks first", l.ads.size() == 21); await tap.call(g.do_(4).get_center()); check("gone", l.ads.size() == 20)
		await tap.call(g.arrow(1).get_center()); check("further down the list", g.top == 10); await tap.call(g.arrow(0).get_center()); await tap.call(g.do_(1).get_center()); check("copy", l.ads.size() == 21); var want: Array = l.ads.map(func(a): return l.line(a)); await tap.call(g.file(3).get_center()); check("done, back in the menu", hud.menu and hud.page == "make" and not g.show_.visible)
		if not r.reel_list().is_empty(): # every recorded move to look at, by finger
			var clock: float = r.clock(); await tap.call(row.call("reels")); var w: RefCounted = hud.reels; check("the viewer", hud.studio == w and not hud.menu and w.list_.size() == 533); var hit := func(id: String, k_: int) -> Vector2: return w.hits.filter(func(q): return q[1] == id and q[2] == k_)[-1][0].get_center()
			await wait(3); await tap.call(hit.call("next", 1)); check("the next one", w.n == 1); await pic("viewer"); await tap.call(hit.call("list", 0)); await wait(2); await tap.call(hit.call("group", 6)); await wait(2); var n_: int = w.hits.filter(func(q): return q[1] == "pick")[2][2]; await pic("viewer2"); await tap.call(hit.call("pick", n_)); check("picked from the list", w.n == n_ and w.over == "")
			await tap.call(hit.call("along", 0)); check("he goes along", w.along); await tap.call(hit.call("play", 0)); var f0: float = w.f; await wait(5); check("stands still", not w.playing and w.f == f0); await tap.call(hit.call("step", 1)); check("a step", w.f > f0)
			var out_ := false; for q in w.hits: out_ = out_ or q[1] != "" and not Rect2(Vector2.ZERO, z).grow(20).encloses(q[0])
			check("it all fits", not out_); await tap.call(hit.call("done", 0)); check("back in the menu, the match as it was", hud.studio == null and hud.menu and hud.page == "make" and absf(r.clock() - clock) < 0.001)
		check("kept for the next time", FileAccess.get_file_as_string(l.OWN).strip_edges().split("\n") == PackedStringArray(want)); var text: String = main.tune.write(0); l.first(); check("other texts again", l.ads.size() == 20); check("in the text file too", main.tune.read(text) > 60 and l.ads.map(func(a): return l.line(a)) == want)
		main.tune.read("board = rubbish\nboard = ON ; ; ; \n"); check("rubbish does no harm", l.ads.size() == 1 and l.ads[0].text == "HELLO" or l.ads.map(func(a): return l.line(a)) == want); l.first(); DirAccess.remove_absolute(ProjectSettings.globalize_path(l.OWN)); await tap.call(hud.corner().get_center()); check("shut", not hud.menu)
		for i in 12:
			while r.drawing() or r.paused(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
			r.news(); r.throw_puck(Vector3(26.7, 0.7, 0.72 if i % 2 == 0 else -0.72), Vector3(24, 1, 0), Vector3.ZERO, 0.0); await wait(3)
			if l.shown >= 0.0 and l.show_.size() > 2: break
		await until(func(): return l.shown >= 0.0 and l.show_.size() > 2, 60); check("after a goal the boards tell it", l.show_.size() >= 4 and l.show_[0].text == "GOAL!"); await wait(30); await pic("boards")
		if l.show_.size() > 2: check("with his name and number: " + l.show_[1].text, l.show_[1].text.split(" ")[0].is_valid_int() and l.show_[1].text.length() > 4)
		for i in 1500: l.run(1.0 / 60.0)
		check("then the texts again", l.shown < 0.0); check("no fog by itself", main.tune.fog == null); main.tune.v.fog = 1.0; main.tune.use(); await wait(4); check("fog", main.tune.fog.visible); await pic("fog"); main.tune.v.fog = 0.0; main.tune.use(); check("and none", not main.tune.fog.visible); main.tune.v.led = 0.0; await wait(2); check("boards off", not l.visible)
	if part == "t":
		# what bodies, sticks, glass, net and ice do to each other, in the running game and by its own sliders
		r.laws(false, false, false); RenderingServer.render_loop_enabled = false; for i in 200: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var t_: Node = main.tune; var me := [0]; var clear := func(at: Vector2, face: float, v: Vector2):
			await until(func(): return r.act(r.you()) == "Free" and not r.paused() and not r.drawing(), 700); r.news(); me[0] = r.you()
			var x_ := -20.0
			for k in r.count(): if k != me[0]: r.put(k, Vector2(x_, 9.0 if k % 2 else -9.0), 0.0, Vector2.ZERO); x_ += 0.9
			r.put(me[0], at, face, v); r.give(-1); r.throw_puck(Vector3(-15, 0, 0), Vector3.ZERO, Vector3.ZERO, 0.0); await wait(1)
		await clear.call(Vector2(0, 0), 0.0, Vector2.ZERO); r.throw_puck(Vector3(14, 1.6, 6), Vector3(0.5, 2, 30), Vector3.ZERO, 0.0); var bend := 0.0; var deep := 0.0
		for i in 70: await wait(1); deep = maxf(deep, r.puck().origin.z); for h in play.floor_.hits: bend = maxf(bend, absf(h[1]))
		check("the pane gives way to the puck %.3f and lets none through %.2f" % [bend, deep], bend > 0.003 and bend < 0.05 and deep < 13.0)
		await clear.call(Vector2(14, 8), PI / 2, Vector2(0, 11)); bend = 0.0; var still := false
		for i in 60: await wait(1); for h in play.floor_.hits: bend = maxf(bend, absf(h[1]))
		await wait(200); still = play.floor_.hits.is_empty(); check("and to a man %.3f, then it is still again" % bend, bend > 0.006 and bend < 0.12 and still)
		await clear.call(Vector2(0, 0), 0.0, Vector2.ZERO); r.throw_puck(Vector3(22, 0.6, 0.6), Vector3(31, 1.6, -1.0), Vector3.ZERO, 0.0); var out_ := 0.0; for i in 50: await wait(1); out_ = maxf(out_, r.net_bulge(1)); deep = r.puck().origin.x
		check("the net catches it, bulge %.2f, puck at %.2f" % [out_, deep], out_ > 0.05 and deep > 27.1 and deep < 28.3); await until(func(): return not r.paused() and not r.drawing(), 1500)
		t_.v.pegs = 2.0; t_.use(); await clear.call(Vector2(19, 0), 0.0, Vector2(12, 0)); var off_ := false; finger(0, Vector2(200, z.y - 200), true); slide(0, Vector2(200, z.y - 290)); for i in 70: await wait(1); off_ = off_ or r.goal_off(1)
		finger(0, Vector2.ZERO, false); finger(4, Vector2.ZERO, false)
		check("the goal comes off", off_ and not play.floor_.goals[1][0].transform.is_equal_approx(Transform3D.IDENTITY) and play.floor_.pegs.any(func(o): return o.visible)); await pic("off")
		await until(func(): return not r.goal_off(1) and not r.paused(), 2400); await wait(3); check("and is put back", not r.goal_off(1) and play.floor_.goals[1][0].transform == Transform3D.IDENTITY and not play.floor_.pegs.any(func(o): return o.visible))
		t_.v.pegs = 1.0; t_.v.brittle = 1000000.0; t_.use(); await until(func(): return not r.drawing(), 600); await clear.call(Vector2(2, 0), 0.0, Vector2(4, 0)); r.give(me[0]); var flex := 0.0; var n_: int = r.gear_count(); var more := 0
		finger(4, s[2][0], true); for i in 26: await wait(1); flex = maxf(flex, absf(r.flex(me[0])))
		finger(4, Vector2.ZERO, false); for i in 40: await wait(1); flex = maxf(flex, absf(r.flex(me[0]))); more = maxi(more, r.gear_count() - n_)
		check("the stick bends %.3f and breaks, %d pieces" % [flex, more], flex > 0.01 and more == 2); await pic("snap")
		t_.v.brittle = 1.0; t_.v.wearbase = 0.7; t_.use(); await wait(60); var q: PackedByteArray = r.wear_map(); check("worn ice %.2f" % r.worn(), r.worn() > 0.69 and q[q.size() / 2] > 170 and play.floor_.worn.get_size() == Vector2(r.wear_size())); await pic("worn")
		t_.standard(); t_.use(); check("and as it was", r.worn() < 0.3)
		await clear.call(Vector2(-4, 0), 0.0, Vector2(9, 0)); var snowy := false; finger(0, Vector2(200, z.y - 200), true); slide(0, Vector2(200, z.y - 110)); for i in 16: await wait(1); snowy = snowy or play.snow[me[0]].emitting
		finger(0, Vector2.ZERO, false); check("a stop throws snow", snowy); RenderingServer.render_loop_enabled = true
	if part == "u":
		# the way the players think: the switch in the menu, the page with its ten parts, the battle at the boards, the sixth skater
		check("the new way from the start", hud.set_.logic and r.wits() == 1023); var tap := func(at: Vector2): finger(3, at, true); await wait(1); finger(3, at, false); await wait(1)
		var row := func(n: String) -> Vector2: return Vector2(z.x / 2, hud.panel().position.y + 88 + hud.step() * (hud.rows.map(func(w_): return w_[0]).find(n) + 0.5))
		await tap.call(hud.corner().get_center()); await tap.call(row.call("match")); check("all of the page fits", hud.panel().position.y >= 0.0 and hud.panel().end.y <= z.y); await tap.call(row.call("logic")); check("classic", not hud.set_.logic and r.wits() == 0); await tap.call(row.call("back")); await tap.call(row.call("new")); await wait(5); check("a new match is classic too", r.wits() == 0)
		var lab: RefCounted = hud.lab; var t_: Node = main.tune; lab.open(true); for p in lab.last(): if t_.PAGES[p] == "LOGIC": await tap.call(lab.tab(p).get_center())
		check("its own page", lab.switches() and lab.names().size() == 11); await tap.call(lab.row(1).get_center()); check("the parts wait for the big switch", r.wits() == 0 and t_.v.wit0 == 1.0); await tap.call(lab.row(0).get_center()); check("new again", hud.set_.logic and r.wits() == 1023)
		for k in 10: await tap.call(lab.row(k + 1).get_center()); check("part %d off" % (k + 1), r.wits() == 1023 & ~(1 << k)); await tap.call(lab.row(k + 1).get_center()); check("and on", r.wits() == 1023)
		for p in lab.last(): if t_.PAGES[p] == "GOALIES": await tap.call(lab.tab(p).get_center())
		check("the goalkeepers as always", is_equal_approx(r.keen_now(), 1.0) and lab.names() == ["keen"]); await pic("goalies"); t_.v.keen = 0.3; t_.use(); check("easier", is_equal_approx(r.keen_now(), 0.3)); play.begin(); check("in the next match too", is_equal_approx(r.keen_now(), 0.3)); t_.v.keen = 1.0; t_.use(); check("and back", is_equal_approx(r.keen_now(), 1.0))
		await pic("logic"); lab.open(false); play.begin(); check("it stays", r.wits() == 1023); r.laws(false, false, false); RenderingServer.render_loop_enabled = false; await until(func(): return not r.drawing() and not r.paused(), 900); await wait(60)
		var won := 0; var said := false; for n in 4:
			for i in 1500:
				if not r.drawing() and not r.paused() and r.act(r.you()) in ["Free", "Stop"]: break
				r.run(1.0 / 60.0, Vector2.ZERO, 0)
			r.news(); var me: int = r.you(); var foe := 9; for i in r.count(): if r.team(i) != r.team(me) and r.role(i) == 4: foe = i
			r.put(foe, Vector2(12.0, 11.9), PI / 2, Vector2.ZERO); r.put(me, Vector2(12.3, 11.0), PI / 2, Vector2.ZERO); r.pin(foe, me); await wait(1); said = said or hud.in_scrum(r); var t := 0
			while not r.scrum().is_empty() and t < 400: finger(4, hud.spots()[1][0], t % 9 < 4); await wait(1); t += 1
			finger(4, Vector2.ZERO, false); await wait(4); if r.holder() >= 0 and r.team(r.holder()) == r.team(me): won += 1
		check("tapping wins most of them: %d of 4" % won, won >= 2); check("the picture says so", said)
		RenderingServer.render_loop_enabled = true
	if part == "v":
		hud.set_.time = 1; play.own = []; play.side = 0; play.begin(); r.laws(false, false, false); RenderingServer.render_loop_enabled = false
		# behind and late: their goalkeeper leaves, a skater comes, and a goalkeeper stands there again
		r.look_on(true); r.set_score(1, 0); var seen := -1; var notes := {}; var sat := false
		for n in 4:
			while r.period() < 3:
				r.set_clock(0.01); for i in 600: if r.stage() == 0: r.run(1.0 / 60.0, Vector2.ZERO, 0)
				r.go_on()
			r.news(); play.after = 0.0; play.settle()
			r.set_clock(25.0); for i in 1200:
				if not r.pulled(1) and seen < 0:
					for k in 30: if not r.pulled(1): r.run(1.0 / 60.0, Vector2.ZERO, 0)
					if r.clock() < 14.0: r.set_clock(25.0)
				else: for k in 4: r.run(1.0 / 60.0, Vector2.ZERO, 0)
				if r.pulled(1) or i % 8 == 0: await wait(1); notes[hud.strip.get_slice(":", 0)] = true
				for q in r.count(): if r.sixth(q): seen += 2 if seen < 0 else 1; sat = sat or range(10).any(func(b): return r.keeper_sits(b)); check_six(q)
				if seen > 40 or r.stage() == 2: break
			if seen >= 0: break
			play.begin(); r.look_on(true); r.set_score(1, 0)
		check("the goalkeeper comes off", seen > 0 and sat); check("and it says so", notes.keys().any(func(s_): return "PULL THEIR GOALKEEPER" in s_)); check("the man for him looks like himself", six_ok > 0 and six_bad == 0); RenderingServer.render_loop_enabled = true
	if part == "q" or part == "r":
		var g: RefCounted = hud.moves if part == "q" else hud.scenes; var tap := func(at: Vector2) -> void: finger(4, at, true); await wait(1); finger(4, at, false); await wait(2)
		var spot := func(id: String, k: int = 0) -> Vector2:
			for i in range(g.hits.size() - 1, -1, -1): if g.hits[i][1] == id and g.hits[i][2] == k: return g.hits[i][0].get_center()
			print("no button ", id, " ", k); return Vector2(-50, -50)
		var row := func(n: String) -> Vector2: return Vector2(z.x / 2, hud.panel().position.y + 88 + hud.step() * (hud.rows.map(func(w_): return w_[0]).find(n) + 0.5))
		var pullit := func(a: Vector2, b: Vector2) -> void:
			finger(4, a, true); await wait(1)
			for i in 12: slide(4, a.lerp(b, (i + 1) / 12.0)); await wait(1)
			await wait(3); finger(4, b, false); await wait(3)
		var time := func(f: int) -> void: var l: Rect2 = g.line(); await tap.call(Vector2(g.x_of(f), l.end.y - 6)); if part == "r": var n_ := 0; while not g.there and n_ < 30: await wait(1); n_ += 1 # a slow machine works it out over some frames
		var fits := func(what: String) -> void:
			await wait(1); var ok := true; for q in g.hits: if q[1] != "" and q[1] != "close" and q[1] != "time" and (q[0].position.x < 0 or q[0].position.y < 0 or q[0].end.x > z.x or q[0].end.y > z.y): ok = false; print(q)
			for i in g.hits.size(): for k in i: var a: Array = g.hits[i]; var b: Array = g.hits[k]; if g.over == "" and a[1] != "" and b[1] != "" and a[1] != "time" and b[1] != "time" and a[0].grow(-6).intersects(b[0].grow(-6)): ok = false; print("one upon the other: ", a, b)
			check("everything fits: " + what, ok)
		main.tune.folders = [OS.get_user_data_dir().path_join("own_" + part)]; DirAccess.make_dir_recursive_absolute(main.tune.folders[0]); for q in DirAccess.get_files_at(main.tune.folders[0]): DirAccess.remove_absolute(main.tune.folders[0].path_join(q))
		play.own = []; play.side = 0; hud.set_.side = 0; play.keepers = true; hud.set_.keepers = true; hud.set_.time = 1; play.begin(); for i in 400: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		r.news(); await tap.call(hud.corner().get_center()); check("the menu", hud.menu); var men0 := []; for i in r.count(): men0.append(r.place(i).origin)
		var clock0: float = r.clock(); await tap.call(row.call("make")); await tap.call(row.call("moves" if part == "q" else "scenes")); check("open", hud.studio == g and not hud.menu)
		if part == "q":
			r.moves_clear(); await fits.call("moves"); await pic("moves"); check("92 moves", g.list_.size() == 92 and g.man == 0); await tap.call(spot.call("next", 1)); check("the next one", g.n == 1); await tap.call(spot.call("next", -1)); await tap.call(spot.call("list")); check("all of them", g.over == "list"); await fits.call("the list"); await pic("list"); await tap.call(spot.call("pick", 6)); check("the shot", g.n == 6 and g.over == "" and g.length() == 22)
			await time.call(11); check("frame 11", g.frame() == 11); await tap.call(spot.call("step", 1)); await tap.call(spot.call("step", -10)); check("frame 2", g.frame() == 2); await time.call(11)
			# every point is pulled by a finger and follows it
			for k in 8:
				await tap.call(spot.call("dot", k)); var p: Vector2 = g.points()[k]; if p.x < 0: check("point %d is seen" % k, false); continue
				var to := p + Vector2(-26, -18); await pullit.call(p, to); var o: Vector2 = g.points()[k]; check("%s goes with the finger, %.0f away" % [g.DOTS[k], o.distance_to(to)], g.dot == k and o.distance_to(to) < (40.0 if k == 3 else 25.0 if k == 4 else 20.0)) # both arms hold the stick, they reach only so far
			check("a key at 11", Array(g.keys()) == [11]); await fits.call("with a key"); await pic("pulled"); var all: String = r.moves_text(); await tap.call(spot.call("undo")); check("one step back", r.moves_text() != all); r.moves_take(all); g.fresh = true
			for k in 8: await tap.call(spot.call("dot", k)); await fits.call(g.DOTS[k])
			await tap.call(spot.call("dot", 2)); var v0: PackedFloat32Array = r.move_at(6, 11); await tap.call(spot.call("nudge", 3)); check("one centimetre up", absf(r.move_at(6, 11)[2] - v0[2] - 0.01) < 0.0002); await tap.call(spot.call("nudge", -6)); check("two degrees back", absf(r.move_at(6, 11)[5] - v0[5] + deg_to_rad(2.0)) < 0.0005)
			for q in g.hits: if q[1] == "s:v0": await pullit.call(q[0].get_center(), Vector2(q[0].end.x - 12, q[0].get_center().y)); break
			check("the slider", r.move_at(6, 11)[0] > 0.7); await tap.call(spot.call("undo")); await time.call(5); await tap.call(spot.call("key")); check("a second key", Array(g.keys()) == [5, 11]); await tap.call(spot.call("copy")); await tap.call(spot.call("mark", 1)); check("to the next key", g.frame() == 11); await tap.call(spot.call("paste")); check("pasted", r.move_at(6, 5) == r.move_at(6, 11)); await tap.call(spot.call("unkey")); check("deleted", Array(g.keys()) == [5]); r.moves_take(all); g.fresh = true
			await time.call(11); var here: Vector2 = g.points()[2]; await tap.call(spot.call("plain")); check("as it was", g.points()[2].distance_to(here) > 8.0); await tap.call(spot.call("plain")); check("as it is", g.points()[2].distance_to(here) < 1.0); await tap.call(spot.call("slow")); await tap.call(spot.call("play")); var f0: float = g.f; await wait(20); check("half as fast %.1f" % (g.f - f0), g.playing and absf(g.f - f0 - 10.0) < 2.0); await tap.call(spot.call("play")); check("stopped", not g.playing)
			var yaw0: float = g.yaw; await pullit.call(Vector2(80, 160), Vector2(260, 200)); check("the camera goes round", absf(g.yaw - yaw0) > 0.5)
			for i in 92: g.pick(i); g.f = g.length() / 2; await wait(1); var ok: bool = g.man == (5 if i > 42 and i < 63 else (12 if i > 62 and i < 71 else 0)); if not ok: check("move %d is shown" % i, false)
			g.pick(6); await tap.call(spot.call("files")); await fits.call("files"); await tap.call(spot.call("export")); var d := DirAccess.get_files_at(main.tune.folders[0]); check("a file: " + str(d), d.size() == 1 and d[0].begins_with("rink3d-moves")); var t: String = FileAccess.get_file_as_string(main.tune.folders[0].path_join(d[0])); check("with what was changed", "move = SHOT" in t and "key = 11" in t and "lefthand" in t)
			await tap.call(spot.call("files")); await tap.call(spot.call("first")); await tap.call(spot.call("first")); check("everything back", r.moves_text() == ""); g.bring(t, "nothing"); check("and in again out of the file", r.moves_text() == all); g.bring("view = 3", "nothing"); check("another file does no harm", r.moves_text() == all)
			await tap.call(spot.call("reset")); check("asks first", r.moves_text() != ""); await tap.call(spot.call("reset")); check("reset", r.moves_text() == ""); await tap.call(spot.call("undo")); check("and undone", r.moves_text() == all); g.keep(); r.moves_clear(); g.load_all(); check("kept for the next start", r.moves_text() == all); r.moves_clear(); DirAccess.remove_absolute(ProjectSettings.globalize_path(g.OWN)); await tap.call(spot.call("done"))
		else:
			g.first(); await wait(3); await fits.call("scenes"); await pic("above"); check("five scenes", g.all.size() == 5 and g.there); var a0: String = g.text(); g.restore(a0); check("in and out again", g.text() == a0); await wait(3)
			await time.call(40); check("frame 40", g.frame() == 40 and g.there); await tap.call(spot.call("who", 6)); var p: Vector2 = g.seen(r.place(6).origin); await pullit.call(p, p + Vector2(40, 70)); await wait(4); check("pulled along the ice", g.actor().path.size() == 5 and g.seen(r.place(6).origin).distance_to(p + Vector2(40, 70)) < 6.0); await tap.call(spot.call("undo")); await wait(3); check("undone", g.text() == a0)
			await tap.call(spot.call("who", 8)); await fits.call("one who is not there"); check("not there", r.scene_out(8)); await tap.call(spot.call("in")); await wait(3); check("there now", not r.scene_out(8)); await time.call(120); await tap.call(Vector2(300, 400)); await wait(3); await until(func(): return g.there, 40); check("touch the ice and he is there", g.actor().path.size() == 2 and g.seen(r.place(8).origin).distance_to(Vector2(300, 400)) < 6.0)
			var e: Vector2 = g.seen(g.looks()); await pullit.call(e, g.seen(g.stands(8)) + Vector2(0, -60)); await wait(3); await until(func(): return g.there, 40); check("he looks where he is told %.2f" % r.scene_looks(8), absf(r.scene_looks(8) + PI / 2) < 0.15); await tap.call(spot.call("look")); check("or where he skates", g.actor().path[1][3] == null)
			await tap.call(spot.call("deed")); check("what he can do", g.over == "deed"); await fits.call("actions"); await pic("actions"); await tap.call(spot.call("do", g.order.find("IS KNOCKED DOWN"))); check("knocked down", g.deed()[1] == "IS KNOCKED DOWN"); await tap.call(spot.call("how", 1)); check("harder: " + g.deed()[2], g.deed()[2] == "HARD"); await tap.call(spot.call("way", 1)); check("that way", g.deed()[3] == 0.0); await tap.call(spot.call("way", -1)); check("by itself", g.deed()[3] == null); await fits.call("an action")
			await time.call(150); await wait(3); check("he lies: " + r.act(8), r.act(8).begins_with("Down") and r.limp_now(8)); await tap.call(spot.call("play")); await wait(30); check("it runs", g.playing and g.f > 170); await tap.call(spot.call("play")); await tap.call(spot.call("who", 12)); await fits.call("the puck"); await tap.call(spot.call("free")); check("nobody has it", g.s().holder == -1)
			await time.call(0); await wait(3); await tap.call(Vector2(400, 300)); await wait(4); check("the puck lies there", g.seen(r.puck().origin).distance_to(Vector2(400, 300)) < 5.0); await time.call(60); await tap.call(Vector2(500, 480)); await wait(3); check("the puck is still chosen", g.who == 12); for q in g.hits: if q[1] == "s:high": await pullit.call(q[0].position + Vector2(20, 12), q[0].get_center()); break
			await wait(3); check("up in the air %.2f" % r.puck().origin.y, absf(r.puck().origin.y - 1.5) < 0.1)
			for i in 4: await tap.call(spot.call("cam")); await wait(3); await fits.call(g.CAMS[g.view]); await pic("cam%d" % g.view)
			await tap.call(spot.call("long", 30)); check("longer", g.length() == 450); await tap.call(spot.call("list")); await fits.call("the shelf"); await tap.call(spot.call("new")); check("a new one", g.all.size() == 6 and g.n == 5); await tap.call(spot.call("list")); await tap.call(spot.call("name")); g.pen.text = "Mine; = #1"; g.pen.text_submitted.emit(""); await wait(4); check("its name: " + g.s().name, g.s().name == "MINE  1" or g.s().name == "MINE 1"); await tap.call(spot.call("list")); await tap.call(spot.call("double")); check("copied", g.all.size() == 7); await tap.call(spot.call("list")); await tap.call(spot.call("delete")); check("asks", g.all.size() == 7); await tap.call(spot.call("delete")); check("deleted", g.all.size() == 6); g.over = ""
			await tap.call(spot.call("list")); await tap.call(spot.call("match")); await wait(3); await until(func(): return g.there, 40); check("out of the match %s %s %s %s" % [g.s().name, r.scene_out(0), r.place(0).origin, men0[0]], g.s().name.begins_with("FROM THE MATCH") and not r.scene_out(0) and Vector2(r.place(0).origin.x - men0[0].x, r.place(0).origin.z - men0[0].z).length() < 0.35)
			await tap.call(spot.call("files")); await tap.call(spot.call("export")); var d := DirAccess.get_files_at(main.tune.folders[0]); check("a file: " + str(d), d.size() == 1 and d[0].begins_with("rink3d-scenes")); var t: String = FileAccess.get_file_as_string(main.tune.folders[0].path_join(d[0])); var all: String = "\n".join(g.all.map(g.one)); g.first(); g.bring(t, "nothing"); check("and in again", g.all.size() == 7 and g.all.any(func(d_): return d_.name.begins_with("MINE"))); check("nothing was lost", g.all.map(g.one).all(func(o): return o in all)); g.bring("move = SHOT", "nothing"); check("another file does no harm", g.all.size() == 7)
			g.all = []; g.load_all(); check("kept for the next start", g.all.size() == 7); g.pick(0); g.view = 0; g.home(); await wait(4)
			# every scene from end to end, to and fro; twice the same
			for k in 5:
				g.pick(k); await wait(3); g.f = g.length(); for i in 400: await wait(1); if g.there and g.frame() == g.length(): break
				var end: Vector3 = r.puck().origin; g.f = 33; await wait(6); g.f = g.length(); for i in 60: await wait(1); if g.there: break
				check("%s: the same again" % g.s().name, g.there and end.distance_to(r.puck().origin) < 0.0001)
			g.pick(0); await time.call(60); await wait(6); DirAccess.remove_absolute(ProjectSettings.globalize_path(g.OWN)); var stand: Vector3 = r.place(6).origin; await tap.call(spot.call("go")); check("the match goes on from here", hud.studio == null and not hud.menu and not play.paused and r.place(6).origin.distance_to(stand) < 1.0 and r.count() == 12); await wait(200); check("and is played", r.stage() == 0 and r.clock() < clock0); DirAccess.remove_absolute(ProjectSettings.globalize_path(g.OWN))
			await tap.call(hud.corner().get_center()); await tap.call(row.call("make")); await tap.call(row.call("scenes")); men0 = []; r.aside(false); for i in r.count(): men0.append(r.place(i).origin)
			clock0 = r.clock(); r.aside(true); g.changed(); await wait(4); await tap.call(spot.call("done"))
		check("back in the menu", hud.studio == null and hud.menu and hud.page == "make"); var same: bool = r.count() == men0.size() and absf(r.clock() - clock0) < 0.001; for i in mini(r.count(), men0.size()): same = same and r.place(i).origin.distance_to(men0[i]) < 0.001
		check("the match stands as it was", same); await tap.call(row.call("back")); check("one page up", hud.page == ""); await tap.call(row.call("on")); await until(func(): return r.clock() < clock0, 500); check("and goes on", not hud.menu and r.clock() < clock0)
		for q in DirAccess.get_files_at(main.tune.folders[0]): DirAccess.remove_absolute(main.tune.folders[0].path_join(q))
		main.tune.folders = []; play.side = 3; hud.set_.side = 3; play.begin(); await wait(3); var few: int = r.count(); g.open(); await wait(6); g.shut(); await wait(3); check("with fewer men as well", r.count() == few); hud.open(false); await wait(10)
	if part == "m":
		# a fight by finger: the menu, the challenge, every button, and what comes after
		r.fights(true); hud.set_.fights = true; hud.set_.crowd = 2; for i in 200: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		r.news(); var y: int = r.you(); var tap := func(at: Vector2): finger(3, at, true); await wait(1); finger(3, at, false); await wait(1)
		var foe := -1; for i in r.count(): if r.team(i) == 1 and r.role(i) != 0: foe = i; break
		for q in 40: # an old quarrel out of the match has to cool down first
			y = r.you(); var o: Vector3 = r.place(y).origin; o.x = clampf(o.x, -15, 15); o.z = clampf(o.z, -6, 6); r.put(y, Vector2(o.x, o.z), 0.0, Vector2.ZERO); r.put(foe, Vector2(o.x + 2.2, o.z), PI, Vector2.ZERO); r.throw_puck(Vector3(-22.0 if o.x > 0.0 else 22.0, 0, 9), Vector3.ZERO, Vector3.ZERO, 0.0); r.run(1.0 / 60.0, Vector2.ZERO, 0)
			if r.dare() < 0 and not r.paused() and not r.drawing(): break
			for i in 45: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		r.news()
		var p: Vector3 = r.place(y).origin; p.x = clampf(p.x, -15, 15); p.z = clampf(p.z, -6, 6); r.put(y, Vector2(p.x, p.z), 0.0, Vector2.ZERO); r.put(foe, Vector2(p.x + 2.2, p.z), PI, Vector2.ZERO); await wait(1); check("nobody to fight without a reason", r.dare() < 0); await tap.call(s[3][0]); check("and the button only makes him block", r.fight().is_empty()); await until(func(): return r.act(y) == "Free", 200)
		p = r.place(y).origin; p.x = clampf(p.x, -15, 15); p.z = clampf(p.z, -6, 6); r.put(y, Vector2(p.x, p.z), 0.0, Vector2.ZERO); r.put(foe, Vector2(p.x + 2.2, p.z), PI, Vector2.ZERO); r.throw_puck(Vector3(-22.0 if p.x > 0.0 else 22.0, 0, 9), Vector3.ZERO, Vector3.ZERO, 0.0)
		r.rile(y, foe); await wait(1); check("now one can be challenged", r.dare() >= 0); finger(4, s[3][0], true); await wait(3); finger(4, Vector2.ZERO, false); check("gloves off", play.boxing.size() == 13); await until(func(): return r.kit(play.both[0]) == 7 and r.kit(play.both[1]) == 7, 90); check("everything thrown down", r.kit(y) == 7 and r.gear_count() == 6 and play.scrap.fists.size() == 2)
		await wait(20); await pic("guard"); var hits := 0; var seen := {}; var thrown := {}; var worst := 0.0; var deep := 0.0; var t := 0
		RenderingServer.render_loop_enabled = false
		while not play.boxing.is_empty() and t < 2600:
			if t % 14 == 0: var b := 2 if t % 42 else (1 if t % 84 else 0); finger(1, s[b][0], true)
			if t % 14 == 5: finger(1, Vector2.ZERO, false)
			await process_frame; t += 1
			if play.boxing.is_empty(): break
			for k in 2: var a: String = r.act(play.both[k]); (seen if k == 0 else thrown)[a] = true
			for k in r.gear_count(): var g: Transform3D = r.gear_at(k); deep = minf(deep, g.origin.y); worst = maxf(worst, absf(g.origin.z))
			if t > 60: hits = maxi(hits, int(play.boxing[9])); var c_: Vector3 = main.cam.position; if not play.on_ice(c_, 0.3): worst = 99.0
		finger(1, Vector2.ZERO, false); print("m: %d ticks, yours: %s" % [t, " ".join(seen.keys())]); check("it ends", t > 200 and t < 2500); check("you punched", hits > 2 and seen.size() >= 6); check("nothing through the ice or the boards, camera inside", deep > -0.05 and worst < 13.2)
		RenderingServer.render_loop_enabled = true; await wait(40); check("the referee calls it", r.called().x == 18 and hud.sent.size() == 2); await pic("called"); RenderingServer.render_loop_enabled = false; await until(func(): return r.serving().size() >= 2, 900); check("both must sit", r.serving().size() >= 2); await until(func(): return not r.paused(), 1200); check("the ice is swept and all is on again", r.gear_count() == 0 and play.scrap.fists.is_empty() and play.scrap.bared.is_empty() and r.kit(y) == 0 and not r.paused()); RenderingServer.render_loop_enabled = true
		# out of the menu, and never
		await tap.call(hud.corner().get_center()); var row := func(n: String) -> Vector2: return Vector2(z.x / 2, hud.panel().position.y + 88 + hud.step() * (hud.rows.map(func(w_): return w_[0]).find(n) + 0.5))
		await tap.call(row.call("match")); await tap.call(row.call("rules")); await pic("menu"); check("all of the page fits", hud.panel().position.y >= 0.0 and hud.panel().end.y <= z.y); var on_: bool = hud.set_.fights; await tap.call(row.call("fights")); check("off", on_ and not hud.set_.fights); await tap.call(row.call("fights")); check("on", hud.set_.fights)
		play.begin(); for i in 300: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		r.news(); await tap.call(row.call("scrap")); await wait(3); check("a fight from the menu", not play.boxing.is_empty() or hud.menu)
	if part == "w":
		# the evening: they come out in the dark, a goal is shown again, gloves at the bench, and every bit of it can be skipped
		var g: Node = play.gala; var touch := func() -> void: finger(5, Vector2(z.x * 0.5, z.y * 0.45), true); await wait(2); finger(5, Vector2.ZERO, false); await wait(2)
		hud.set_.gala = true; hud.set_.draw = 0; hud.set_.time = 1; play.own = []; play.side = 0; play.luck = 3; play.begin(); await wait(8); check("the hall is dark", g.showing() and g.lit and g.busy()); check("no stick and no buttons while they come", hud.stick() == Vector2.ZERO and not hud.tv.holds())
		await until(func(): return g.list_.size() == 6, 900); check("all six come out of the gate", g.list_.size() == 6); await pic("show"); var c0: float = r.clock(); await until(func(): return not g.showing(), 1500); await wait(3); check("the lights are on again and nobody has played", not g.lit and absf(r.clock() - c0) < 0.5 and not g.cones[0].visible and play.men.men[0].node.visible)
		check("they stand for the face-off", r.drawing() or r.paused()); check("the card of the period", hud.tv.big.size() > 0 or hud.tv.period == 1)
		play.begin(); await wait(30); check("dark again", g.showing()); await touch.call(); await wait(30); check("one touch and it begins", not g.showing() and not g.lit)
		# no passing of the time while the game is stopped
		play.begin(); await wait(20); finger(4, hud.corner().get_center(), true); await wait(2); finger(4, Vector2.ZERO, false); await wait(2); check("the menu opens over it", hud.menu and play.paused); var e0: int = r.entering().x; await wait(20); check("and they wait", r.entering().x == e0); hud.open(false); await wait(5); r.enter_done(); await wait(5); check("lights", not g.lit)
		for round_ in 3: # seen to the end, skipped, and with the replays off
			if round_ == 2: play.tune.v.x1 = 0.0; g.tell()
			r.news(); var ready := func() -> bool: return r.hero() >= 0
			for i in 60000:
				if ready.call(): break
				r.run(1.0 / 60.0, Vector2.ZERO, 0)
				if r.stage() == 1: r.go_on()
				if r.hero() < 0: r.news()
			check("a goal %d" % round_, r.hero() >= 0); var sum: int = r.score(0) + r.score(1); await wait(4)
			if round_ == 2: await until(func(): return r.drawing(), 1500); check("no replay when it is off", g.due < 0.0 and not g.filming() and r.drawing()); continue
			await until(func(): return g.filming(), 700); check("it is shown again", g.filming()); var looks := {}; var n_ := 0
			if round_ == 1: await wait(24); var at: Transform3D = r.place(3); await touch.call(); await until(func(): return not g.filming(), 60); check("skipped", not g.filming()); print("w: was ", at.origin)
			else:
				while g.filming() and n_ < 3000: looks[g.look] = true; n_ += 1; blind(n_ % 90 != 0); await process_frame
				blind(false)
				check("more than one place to see it from: %s" % [looks.keys()], looks.size() >= 2); check("not for ever: %.1f seconds" % (n_ / 60.0), n_ > 120 and n_ < 1200)
			check("the score is as it was", r.score(0) + r.score(1) == sum); check("nothing of it is left", not g.filming() and g.pace_() == 1.0)
			await until(func(): return r.drawing(), 1500); check("on to the face-off", r.drawing()); await wait(3); check("buttons again, camera back", not hud.tv.quiet() and g.tapping <= 0.0 and g.look == "")
		play.tune.v.x1 = 1.0; g.tell()
		# what is heard, and the cuts in the ice
		for i in 1500: r.run(1.0 / 60.0, Vector2.ZERO, 0); play.hear(); play.draw_all(1.0 / 60.0)
		check("the ice keeps the marks: %d metres" % play.scars.skated, play.scars.skated > 300.0); play.interval.begin(); play.interval.end(); check("clean after the machine", play.scars.skated == 0.0)
		hud.set_.crowd = 1; play.house(); await wait(200); print("w: loud ", g.heat); check("the hall is heard", g.heat > 0.0 and g.roar.playing)
	if part == "x":
		# a shoot-out out of the menu, whoever plays it; overtime; the switches; everything as before without them
		var g: Node = play.gala; var tap := func(at: Vector2) -> void: finger(4, at, true); await wait(2); finger(4, Vector2.ZERO, false); await wait(2)
		var row := func(n: String) -> Vector2: return Vector2(z.x / 2, hud.panel().position.y + 88 + hud.step() * (hud.rows.map(func(w_): return w_[0]).find(n) + 0.5))
		hud.set_.time = 1; play.own = []; play.side = 0; play.luck = 5; play.begin(); await wait(3); check("as before: nobody comes out, no board of theirs", not g.showing() and not g.lit and not hud.tv.on() and not play.scars.used)
		await tap.call(hud.corner().get_center()); await tap.call(row.call("match")); check("classic", hud.rows[1][2] == "CLASSIC" and hud.rows[2][2] == "AS BEFORE"); await tap.call(row.call("gala")); check("new", hud.set_.gala and hud.rows[1][2] == "NEW" and hud.rows[2][2] == "SHOOT-OUT"); for w_ in ["PLAY UNTIL A GOAL", "IT STAYS A DRAW", "SHOOT-OUT"]: await tap.call(row.call("draw")); check(w_, hud.rows[2][2] == w_)
		await pic("match"); await tap.call(row.call("duel")); await wait(4); check("the shoot-out starts", r.duel() >= 0 and not hud.menu and not play.paused); await pic("duel"); var shown := 0; var mine := 0; var n_ := 0
		finger(0, Vector2(200, z.y - 200), true)
		while r.duel_won() < 0 and n_ < 9000:
			n_ += 1; var y: int = r.you(); var mine_: bool = r.duel() == 0 and r.holder() == y
			if mine_: # straight for the goal, and a shot
				slide(0, Vector2(200, z.y - 290)); mine += int(not hud.tv.quiet())
				if n_ % 3 == 0 and absf(r.place(y).origin.x) > 17.0: finger(2, s[2][0], true); await wait(3); finger(2, Vector2.ZERO, false)
			else: slide(0, Vector2(200, z.y - 200))
			shown += int(hud.tv.fact.get("kind", "") == "man"); blind(n_ % 60 != 0); await process_frame
		blind(false); finger(0, Vector2.ZERO, false); var a: int = r.tries(0).size(); var b: int = r.tries(1).size(); print("x: %d ticks, %s %s" % [n_, r.tries(0), r.tries(1)]); check("decided", r.duel_won() >= 0); check("both had their turn", a >= 2 and b >= 1 and absi(a - b) < 2); check("who shoots is written", shown > 60); check("your buttons are there when it is you", mine > 60)
		await pic("won"); await until(func(): return r.stage() == 2, 2500); check("and the match is over", r.stage() == 2 and absi(r.score(0) - r.score(1)) == 1)
		# extra time
		hud.set_.draw = 1; play.begin(); await wait(3); r.enter_done(); await wait(3); g.tell()
		for k in 3:
			r.set_score(0, 0); r.set_clock(0.01); await until(func(): return r.stage() != 0, 400)
			if r.stage() == 1: r.go_on()
			r.news(); play.settle(); await wait(6)
		check("extra time", r.period() == 4 and r.stage() == 0); await wait(3); check("and it says so", hud.tv.period == 4 or hud.tv.big.get("text", "") == "OVERTIME"); await pic("extra")
		# one by one in the debug mode, and all at once
		await tap.call(hud.corner().get_center()); await tap.call(row.call("lab")); var l: RefCounted = hud.lab; check("the debug mode", l.on); await tap.call(l.tab(play.tune.PAGES.find("EXTRAS")).get_center()); await wait(2); await pic("extras")
		for k in 9: check("%d is on" % k, g.on(k))
		await tap.call(l.row(0).get_center()); check("all off at once", not hud.set_.gala and not g.on(0) and not g.on(8)); await tap.call(l.row(0).get_center()); check("all on", hud.set_.gala and g.on(3)); play.tune.v.x2 = 0.0; play.tune.use(); await wait(2); check("only that one is off", not hud.tv.on() and g.on(1)); play.tune.v.x2 = 1.0; play.tune.use(); l.open(false); await wait(2)
		hud.set_.gala = false; g.tell(); play.begin(); await wait(3); check("as before again", not g.showing() and not hud.tv.on() and r.duel() < 0)
	print(good, " right, ", bad, " not"); quit(1 if bad else 0)
