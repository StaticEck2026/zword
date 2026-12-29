extends SceneTree
# plays by touching the screen, as a hand would, and looks whether the right things come of it: godot -s try.gd -- OUT W
var main: Node; var play: Node3D; var hud: Control; var r: Object; var good := 0; var bad := 0; var out := ""; var was_ := {}
func check(what: String, ok: bool) -> void:
	if out == "+": print(Time.get_ticks_msec(), " ", what)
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
func _initialize() -> void:
	out = OS.get_cmdline_user_args()[0]; Engine.max_fps = 0; main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(3); play = main.play; hud = play.hud; r = play.r; check("rules run", r != null); if r == null: quit(1); return
	hud.set_ = {"touch": 0, "swap": false, "sound": true, "eight": true, "view": 0, "side": 0, "keepers": true, "buzz": true, "time": 4, "ends": true, "change": true, "crowd": 2, "fouls": true, "offside": true, "icing": true, "shine": true, "fights": false}; hud.pad = false; var part: String = OS.get_cmdline_user_args()[1]; play.view = 0; play.luck = 77; play.side = 0; play.keepers = true; play.own = [] if part in ["d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "o", "p"] else [1, 1]; play.begin(); await wait(2)
	play.house(); var z: Vector2 = hud.size; var s: Array = hud.spots(); check("everybody there", r.count() == (12 if part in ["d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "o", "p"] else 3)); await pic("start")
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
		finger(3, Vector2(80, 40), true); finger(3, Vector2(80, 40), false); await wait(2); check("and round again", play.view == 0)
		# menu
		finger(3, hud.corner().get_center(), true); finger(3, hud.corner().get_center(), false); await wait(3); check("the menu opens and time stands", hud.menu and play.paused); await pic("menu"); var p: Rect2 = hud.panel()
		var tap := func(key: String) -> void:
			for i in hud.rows.size():
				if hud.rows[i][0] == key: var q: Rect2 = hud.panel(); var at := q.position + Vector2(300, 88 + i * 48 + 24); finger(4, at, true); finger(4, at, false)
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
			for i in hud.rows.size(): if hud.rows[i][0] == key: var at: Vector2 = hud.panel().position + Vector2(300, 88 + i * 48 + 24); finger(4, at, true); finger(4, at, false); break
			await wait(2)
		check("the page fits", hud.panel().end.y < z.y and hud.panel().position.y > 0.0); await pic("rules"); for k in ["fouls", "offside", "icing"]: await tap.call(k); check(k + " off", not hud.set_[k]); await tap.call(k); check(k + " on again", hud.set_[k])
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
			await tap.call(lab.tab(p).get_center()); check("page %d" % p, lab.page == p); var n: Array = lab.names()
			for i in n.size():
				if n[i] == "view" or n[i] == "knock": continue
				var q: Array = tune.LIST[n[i]]; var g: Rect2 = lab.track(lab.row(i)); finger(3, Vector2(g.position.x + g.size.x * 0.5, g.get_center().y), true); await wait(1); slide(3, Vector2(g.end.x + 300, g.get_center().y)); await wait(1); var most: bool = is_equal_approx(tune.v[n[i]], q[3]); slide(3, Vector2(g.position.x - 200, g.get_center().y)); await wait(1); var least: bool = is_equal_approx(tune.v[n[i]], q[2]); finger(3, Vector2.ZERO, false); await wait(1)
				await tap.call(Vector2(lab.row(i).end.x - 24, g.get_center().y)); var up_: bool = tune.v[n[i]] > q[2]; await tap.call(Vector2(lab.row(i).end.x - 30, lab.row(i).position.y + 6)); check("slider %s %s %s %s" % [n[i], most, least, up_], most and least and up_ and is_equal_approx(tune.v[n[i]], q[4]))
			check("no knob outside the board", lab.row(n.size() - 1).end.y < lab.foot(0).position.y)
		check("all back to the standard", tune.write(0) == first)
		# point of view, freeze, and turning the camera with a finger on the picture
		await tap.call(lab.tab(0).get_center()); for k in 7: await tap.call(Vector2(lab.row(0).end.x - 24, lab.track(lab.row(0)).get_center().y)); await wait(3); check("view %d" % k, play.view == (k + 1) % 7 and main.cam.position.is_finite())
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
		for v in [3, 4, 6]:
			play.view = v; hud.set_.view = v; await wait(3); RenderingServer.render_loop_enabled = false; r.look_on(true); var was: Vector3 = main.cam.position; var speed := Vector3.ZERO; var top := 0.0; var jerk := 0.0; var low := 99.0; var out_ := 0.0; var turn := 0.0; var way: Vector3 = -main.cam.global_transform.basis.z
			for i in (1800 if v == 3 else 400):
				await process_frame; var p: Vector3 = main.cam.position; var s_ := (p - was) * 60.0; var w: Vector3 = -main.cam.global_transform.basis.z
				if i > 2: jerk = maxf(jerk, (s_ - speed).length())
				turn = maxf(turn, rad_to_deg(way.angle_to(w))); top = maxf(top, s_.length()); low = minf(low, p.y); out_ = maxf(out_, absf(p.x)); was = p; speed = s_; way = w
			print("view %d: right, fastest %.1f m/s, change in a frame %.2f m/s, lowest %.1f m, furthest %.1f m, turns %.1f deg a frame" % [v, top, jerk, low, out_, turn]); if v == 3: check("a quiet flight", top < 18.0 and jerk < 1.5 and low > 2.2 and out_ < 36.0 and turn < 3.0)
		RenderingServer.render_loop_enabled = true; r.look_on(false); play.view = 3; hud.set_.view = 3; await wait(20); var a_: Vector3 = -main.cam.global_transform.basis.z; var s2: Vector2 = play.steer(Vector2(0, -1)); check("up is away from the camera", s2.normalized().dot(Vector2(a_.x, a_.z).normalized()) > 0.95); play.view = 0; hud.set_.view = 0; check("as ever in the first view", play.steer(Vector2(0, -1)).dot(Vector2(1, 0)) > 0.99)
	if part == "n":
		# his body before the puck, by finger: the fourth button, and the first one held down; a short press still lifts the puck
		r.laws(false, false, false); RenderingServer.render_loop_enabled = false; for i in 200: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var set_up := func(): await until(func(): return r.act(r.you()) == "Free" and not r.paused() and not r.drawing(), 600); r.news(); r.put(r.you(), Vector2.ZERO, 0.0, Vector2(2, 0)); r.give(r.you()); await wait(2)
		await set_up.call(); check("the shield button is there with the puck", hud.shields()); finger(4, s[3][0], true); await wait(14); check("he puts his body before it", r.act(r.you()) == "Shield" and r.holder() == r.you()); finger(4, Vector2.ZERO, false); await wait(3); check("and stops as the finger is lifted", r.act(r.you()) != "Shield" and r.holder() == r.you())
		await set_up.call(); finger(4, s[0][0], true); await wait(20); check("the same with the first button held", r.act(r.you()) == "Shield"); finger(4, Vector2.ZERO, false); await wait(12); check("and the puck is still his", r.holder() == r.you())
		await set_up.call(); finger(4, s[3][0], true); await wait(12); finger(5, s[1][0], true); await wait(12); check("a pass straight out of it", r.holder() != r.you() or r.act(r.you()) == "Pass"); finger(4, Vector2.ZERO, false); finger(5, Vector2.ZERO, false)
		await set_up.call(); finger(4, s[0][0], true); await wait(4); finger(4, Vector2.ZERO, false); var up := 0.0; for i in 30: await wait(1); up = maxf(up, r.puck().origin.y)
		check("a short press lifts it as ever", up > 0.3); await wait(5); r.give(-1); await wait(2); check("without the puck no shield button", not hud.shields()); finger(4, s[3][0], true); await wait(5); check("and it does nothing", r.act(r.you()) != "Shield" and r.fight().is_empty()); finger(4, Vector2.ZERO, false); RenderingServer.render_loop_enabled = true
	if part == "p":
		# falling by himself: the button in the debug mode, over the boards at the bench, the switch, and a match with many falls
		var l: RefCounted = hud.lab; var t: Node = main.tune; var tap := func(at: Vector2) -> void: finger(4, at, true); await wait(1); finger(4, at, false); await wait(2)
		while r.drawing() or r.paused(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var fell := func() -> int: var q := range(r.count()).filter(func(i): return r.limp_now(i)); return -1 if q.is_empty() else q[0]
		l.open(true); l.page = t.PAGES.find("RAGDOLL"); await wait(3); check("the page", l.names().size() == 7 and l.names()[6] == "knock"); await pic("ragdoll"); check("nobody falls", fell.call() < 0)
		await tap.call(l.row(6).get_center()); var who: int = fell.call(); check("knocked over", who >= 0); await wait(12); await pic("fallen"); await until(func(): return who < 0 or r.act(who) == "Free", 400); check("up again", who >= 0 and r.act(who) == "Free")
		t.v.doll = 0.0; t.use(); await wait(2); await tap.call(l.row(6).get_center()); check("switched off: the old falls", fell.call() < 0); t.v.doll = 1.0; t.use(); l.open(false); await wait(400)
		while r.drawing() or r.paused(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var y: int = r.you(); r.put(y, Vector2(6.1, -11.7), -1.5, Vector2(0, -3)); await wait(2); r.knock(y, Vector2(0, -1), 14.0); var most := 0.0; var heard := false; var how: String = r.act(y)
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
		await tap.call(hud.corner().get_center()); var row := func(n: String) -> Vector2: return Vector2(z.x / 2, hud.panel().position.y + 88 + 48 * (hud.rows.map(func(w_): return w_[0]).find(n) + 0.5))
		check("the menu fits", hud.panel().position.y >= 0.0 and hud.panel().end.y <= z.y); await tap.call(row.call("signs")); check("the editor", hud.menu and hud.page == "signs" and g.show_.visible); check("it fits", g.box().position.y >= 0 and g.box().end.y <= z.y and g.box().end.x <= z.x); await pic("signs")
		await tap.call(g.row(2).get_center()); check("chosen", g.at == 2); var was: int = l.ads[2].anim; await tap.call(Vector2(g.field(2).end.x - 30, g.field(2).get_center().y)); check("another animation", l.ads[2].anim == (was + 1) % 20); await tap.call(Vector2(g.field(2).position.x + 190, g.field(2).get_center().y)); check("and back", l.ads[2].anim == was)
		var c0: String = l.ads[2].col; await tap.call(Vector2(g.field(3).end.x - 30, g.field(3).get_center().y)); check("colour", l.ads[2].col != c0); var p0: String = l.ads[2].pic; await tap.call(Vector2(g.field(4).end.x - 30, g.field(4).get_center().y)); check("picture", l.ads[2].pic != p0); var s0: float = l.ads[2].sec; await tap.call(Vector2(g.field(5).end.x - 30, g.field(5).get_center().y)); check("seconds", l.ads[2].sec == s0 + 1.0)
		await tap.call(g.do_(0).get_center()); check("a new one, ready to write", l.ads.size() == 21 and g.at == 3 and g.pen != null and g.pen.has_focus()); g.pen.text = "Hello Größe; = you/ #1 & all?"; g.pen.text_changed.emit(g.pen.text); await wait(2); await pic("writing"); g.pen.text_submitted.emit(g.pen.text); await wait(3); check("written: " + l.ads[3].text, g.pen == null and l.ads[3].text == "HELLO GROESSE YOU 1 & ALL?")
		await tap.call(g.do_(2).get_center()); check("up", g.at == 2 and l.ads[2].text.begins_with("HELLO")); await tap.call(g.do_(3).get_center()); check("down", g.at == 3); await tap.call(Vector2(g.row(3).end.x - 30, g.row(3).get_center().y)); check("switched off", not l.ads[3].on and l.live().size() == 20); await tap.call(g.do_(4).get_center()); check("asks first", l.ads.size() == 21); await tap.call(g.do_(4).get_center()); check("gone", l.ads.size() == 20)
		await tap.call(g.arrow(1).get_center()); check("further down the list", g.top == 10); await tap.call(g.arrow(0).get_center()); await tap.call(g.do_(1).get_center()); check("copy", l.ads.size() == 21); var want: Array = l.ads.map(func(a): return l.line(a)); await tap.call(g.file(3).get_center()); check("done, back in the menu", hud.menu and hud.page == "" and not g.show_.visible)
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
		var p: Vector3 = r.place(y).origin; p.x = clampf(p.x, -15, 15); p.z = clampf(p.z, -6, 6); r.put(y, Vector2(p.x, p.z), 0.0, Vector2.ZERO); r.put(foe, Vector2(p.x + 2.2, p.z), PI, Vector2.ZERO); await wait(1); check("nobody to fight without a reason", r.dare() < 0); await tap.call(s[3][0]); check("and the button does nothing", r.fight().is_empty())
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
		await tap.call(hud.corner().get_center()); var row := func(n: String) -> Vector2: return Vector2(z.x / 2, hud.panel().position.y + 88 + 48 * (hud.rows.map(func(w_): return w_[0]).find(n) + 0.5))
		await tap.call(row.call("match")); await pic("menu"); check("all of the page fits", hud.panel().position.y >= 0.0 and hud.panel().end.y <= z.y); var on_: bool = hud.set_.fights; await tap.call(row.call("fights")); check("off", on_ and not hud.set_.fights); await tap.call(row.call("fights")); check("on", hud.set_.fights)
		play.begin(); for i in 300: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		r.news(); await tap.call(row.call("scrap")); await wait(3); check("a fight from the menu", not play.boxing.is_empty() or hud.menu)
	print(good, " right, ", bad, " not"); quit(1 if bad else 0)
