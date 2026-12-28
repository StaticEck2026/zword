extends "res://try.gd"
# single pictures out of a match: godot -s still.gd -- OUT SEED:VIEW:TICK[:x,y,z,tx,ty,tz,fov][:DO] ...   DO is gdscript-free: "goal", "sheet", "cup", "menu", "glass"
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false; var n := 0
	for w in a.slice(1):
		var q: PackedStringArray = w.split(":"); hud.set_ = {"touch": 0, "swap": false, "sound": false, "eight": true, "view": int(q[1]), "side": 0, "keepers": true, "buzz": false, "time": 1, "ends": true, "change": true, "crowd": 0}; play.view = int(q[1]); play.own = []; play.side = 0; play.keepers = true; play.luck = int(q[0]); play.step = 1.0 / 60.0; play.paused = false; hud.menu = false; play.begin(); r.look_on(true)
		for i in int(q[2]):
			r.run(1.0 / 60.0, Vector2.ZERO, 0)
			if r.stage() == 1: r.go_on()
		r.news(); play.settle(); var p: Vector3 = r.puck().origin; play.focus = Vector2(clampf(p.x, -23, 23), clampf(p.z, -6, 6)); var do_ := q[4] if q.size() > 4 else ""
		match do_:
			"goal": r.set_score(2, 12); hud.strip = "BLUE GOAL: NO. 24   HELP: NO. 9, NO. 17"; hud.strip_t = 9.0; hud.banner = "GOAL!"; hud.show_ = 2.2; play.crowd.rise(0, 1.0, 5.0); play.crowd.snaps = 40.0; await wait(40)
			"glass": play.burst(Vector3(20.0, 1.9, -12.9)); await wait(int(q[5]))
			"sheet", "cup": while r.stage() == 0: r.run(1.0, Vector2.ZERO, 0)
			"over": while r.stage() < 2: r.run(1.0, Vector2.ZERO, 0); if r.stage() == 1: r.go_on()
			"menu": hud.open(true)
			"match": hud.open(true); hud.choose(2, 1)
		if do_ == "sheet": hud.summary(true); await wait(70)
		if do_ == "over":
			hud.show_ = 0.0; for i in int(q[5]): r.run(1.0 / 60.0, Vector2.ZERO, 0); r.news(); play.aftermath(1.0 / 60.0)
			hud.ready_ = 2.0
		await wait(8)
		if q.size() > 3 and q[3] != "": var v := q[3].split_floats(","); main.looking = true; main.tour = false; main.pos = Vector3(v[0], v[1], v[2]); var d: Vector3 = (Vector3(v[3], v[4], v[5]) - main.pos).normalized(); main.yaw = atan2(-d.x, -d.z); main.pitch = asin(d.y); main.fov = v[6]; await wait(6)
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s%d.png" % [a[0], n]); main.looking = false; n += 1
	quit()
