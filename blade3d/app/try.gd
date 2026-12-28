extends SceneTree
# plays by touching the screen, as a hand would, and looks whether the right things come of it: godot -s try.gd -- OUT W
var main: Node; var play: Node3D; var hud: Control; var r: Object; var good := 0; var bad := 0; var out := ""
func check(what: String, ok: bool) -> void:
	if out == "+": print(Time.get_ticks_msec(), " ", what)
	if ok: good += 1
	else: bad += 1; print("NOT RIGHT: ", what)
func finger(i: int, at: Vector2, on: bool) -> void: var e := InputEventScreenTouch.new(); e.index = i; e.position = at * root.get_final_transform(); e.position = root.get_final_transform() * at; e.pressed = on; Input.parse_input_event(e)
func slide(i: int, at: Vector2) -> void: var e := InputEventScreenDrag.new(); e.index = i; e.position = root.get_final_transform() * at; Input.parse_input_event(e)
func wait(n: int) -> void: for i in n: await process_frame
func until(f: Callable, n: int) -> void:
	for i in n:
		if f.call(): return
		await process_frame
func pic(n: String) -> void:
	if out in ["-", "+"]: return
	await wait(1); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s_%s.png" % [out, n])
func _initialize() -> void:
	out = OS.get_cmdline_user_args()[0]; Engine.max_fps = 0; main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(3); play = main.play; hud = play.hud; r = play.r; check("rules run", r != null); if r == null: quit(1); return
	hud.set_ = {"touch": 0, "swap": false, "sound": true, "eight": true, "view": 0, "side": 0, "keepers": true, "buzz": true, "time": 4, "ends": true, "change": true, "crowd": 2}; hud.pad = false; var part: String = OS.get_cmdline_user_args()[1]; play.view = 0; play.luck = 77; play.side = 0; play.keepers = true; play.own = [] if part in ["d", "e", "f", "g", "h"] else [1, 1]; play.begin(); await wait(2)
	var z: Vector2 = hud.size; var s: Array = hud.spots(); check("everybody there", r.count() == (12 if part in ["d", "e", "f", "g", "h"] else 3)); await pic("start")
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
		for v in [1, 2]: finger(3, Vector2(80, 40), true); finger(3, Vector2(80, 40), false); await wait(25); check("camera %d" % v, play.view == v); await pic("cam%d" % v)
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
				await until(func(): return hud.sheet, 260); check("the sheet comes", hud.sheet); await wait(70); await pic("sheet%d" % n); await tap.call(); await wait(4); check("the next period", r.period() == n + 2 and r.stage() == 0 and not hud.sheet and r.clock() > 119.0)
				if n == 0: await wait(3); check("the other side of the rink", play.steer(Vector2(0, -1)).dot(up) < -0.9 and signf(main.cam.position.x) != signf(from)); await pic("second")
				else: check("and round again", play.steer(Vector2(0, -1)).dot(up) > 0.9)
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
	print(good, " right, ", bad, " not"); quit(1 if bad else 0)
