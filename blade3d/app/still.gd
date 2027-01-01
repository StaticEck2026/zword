extends "res://try.gd"
# single pictures out of a match: godot -s still.gd -- OUT SEED:VIEW:TICK[:x,y,z,tx,ty,tz,fov][:DO] ...   DO is gdscript-free: "goal", "sheet", "cup", "menu", "glass"
func dark(n: int) -> void:
	for i in n: play.leds.run(1.0 / 60.0)
	await wait(4)
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false; var n := 0
	for w in a.slice(1):
		var q: PackedStringArray = w.split(":"); hud.set_ = {"reel": true, "logic": OS.get_environment("LOGIC") != "0", "touch": 0, "swap": false, "sound": false, "eight": true, "view": int(q[1]), "side": 0, "keepers": true, "buzz": false, "time": 1, "ends": true, "change": true, "crowd": 0, "fouls": true, "offside": true, "icing": true, "shine": true, "fights": true}; play.view = int(q[1]); play.own = []; play.side = 0; play.keepers = true; play.luck = int(q[0]); play.step = 1.0 / 60.0; play.paused = false; hud.menu = false; play.begin(); r.look_on(true)
		for i in int(q[2]):
			r.run(1.0 / 60.0, Vector2.ZERO, 0)
			if r.stage() == 1: r.go_on()
		r.news(); play.settle(); var p: Vector3 = r.puck().origin; play.focus = Vector2(clampf(p.x, -23, 23), clampf(p.z, -6, 6)); var do_ := q[4] if q.size() > 4 else ""
		match do_:
			"goal": main.cube.goal(0, "17 KETTERIDGE", 2, "BLUE 3 - RED 2", false); play.show_t = 4.2; play.show_x = 20.0; play.beacon.fire(20.0); r.set_score(2, 12); hud.strip = "BLUE GOAL: NO. 24   HELP: NO. 9, NO. 17"; hud.strip_t = 9.0; hud.banner = "GOAL!"; hud.show_ = 2.2; play.crowd.rise(0, 1.0, 5.0); play.crowd.snaps = 40.0; await wait(40)
			"glass": play.burst(Vector3(20.0, 1.9, -12.9)); await wait(int(q[5]))
			"sheet", "cup": while r.stage() == 0: r.run(1.0, Vector2.ZERO, 0)
			"over": while r.stage() < 2: r.run(1.0, Vector2.ZERO, 0); if r.stage() == 1: r.go_on()
			"interval": while r.stage() == 0: r.run(1.0, Vector2.ZERO, 0)
			"change":
				r.change_now(2 if r.you() == 1 else 1); for i in int(q[5]): r.run(1.0 / 60.0, Vector2.ZERO, 0); play.r.news(); if i > int(q[5]) - 12: await wait(1)
			"hats":
				play.hats_now(); hud.banner = "HAT TRICK!"; hud.show_ = 3.0; await wait(int(q[5]))
			"menu": hud.open(true)
			"page": hud.open(true); hud.page = q[5]; hud.list()
			"scrum": # two at the boards, one of them yours
				var me: int = r.you(); var foe := -1; for i in r.count(): if r.team(i) != r.team(me) and r.role(i) == 4: foe = i
				r.look_on(false); r.set_score(0, 0); r.put(foe, Vector2(16.0, 11.9), 1.4, Vector2.ZERO); r.put(me, Vector2(16.3, 11.0), 1.4, Vector2.ZERO); r.pin(foe, me); for i in 30: r.run(1.0 / 60.0, Vector2.ZERO, 1 if i % 20 == 5 else 0)
				r.news(); play.focus = Vector2(16, 5); await wait(6)
			"six": # the goalkeeper off, one more skater on
				var t0 := 0; r.set_score(0, 1); while r.period() < 3 and t0 < 20000:
					t0 += 1; r.set_clock(0.01); for i in 500: if r.stage() == 0: r.run(1.0 / 60.0, Vector2.ZERO, 0)
					r.go_on()
				r.set_clock(25.0); for i in 9000:
					if range(r.count()).any(func(k_): return r.sixth(k_)): break
					if i % 60 == 0 and r.clock() < 15.0: r.set_clock(25.0)
					r.run(1.0 / 60.0, Vector2.ZERO, 0); r.news()
				for i in int(q[5]): r.run(1.0 / 60.0, Vector2.ZERO, 0); r.news()
				var six := 0; for k_ in r.count(): if r.sixth(k_): six = k_
				print("six ", six, " role ", r.role(six), " line ", r.line(six), " at ", r.place(six).origin, " ", r.act(six), " keeper sits ", range(10).filter(func(b_): return r.keeper_sits(b_))); await wait(3); var o_: Vector3 = r.place(six).origin; main.looking = true; main.tour = false; main.pos = o_ + Vector3(2.4, 1.7, 3.0 if o_.z < 0.0 else -3.0); var d_: Vector3 = (o_ + Vector3(0, 0.9, 0) - main.pos).normalized(); main.yaw = atan2(-d_.x, -d_.z); main.pitch = asin(d_.y); main.fov = 42.0; await wait(6)
			"tricks": hud.open(true); hud.page = "tricks"; hud.line = 11; hud.list()
			"moves": # move, frame, what is changed: number=value
				hud.moves.fill(); hud.open(true); hud.menu = false; hud.moves.open(); hud.moves.pick(int(q[5])); hud.moves.f = float(q[6])
				if q.size() > 7:
					var p_: PackedFloat32Array = r.move_at(int(q[5]), int(q[6]))
					for w_ in q[7].split(","): if "=" in w_: p_[int(w_.get_slice("=", 0))] = float(w_.get_slice("=", 1))
					r.move_key(int(q[5]), int(q[6]), p_)
				if q.size() > 8: hud.moves.over = q[8]
				await wait(12)
			"scenes": # scene, frame, who, camera, sheet
				hud.open(true); hud.menu = false; hud.scenes.open(); hud.scenes.pick(int(q[5])); hud.scenes.f = float(q[6]); hud.scenes.who = int(q[7]); hud.scenes.view = int(q[8]); if q[8] != "0": hud.scenes.home()
				if q[8] == "2": hud.scenes.pitch = 0.35; hud.scenes.dist = 7.0
				if q.size() > 9: hud.scenes.over = q[9]
				await wait(12)
			"signs": hud.open(true); hud.page = "signs"; hud.signs.open(); hud.signs.pick(int(q[5])); await dark(int(q[6]))
			"wall": # the boards after so many frames, or a goal; k=v for the debug sliders
				for w_ in q[6].split(","): if "=" in w_: main.tune.read(w_)
				main.tune.use(); if q.size() > 7: play.show_t = 4.2; play.show_x = 20.0; play.show_s = int(q[7]); play.beacon.fire(20.0); play.leds.goal(int(q[7]), "17 KETTERIDGE", 2, "24 SOLVANG", "BLUE 3 - RED 2", false)
				await dark(int(q[5]))
			"dull": main.shine(false); await wait(4)
			"second":
				while r.period() < 2:
					r.set_clock(0.01); for i in 500: if r.stage() == 0: r.run(1.0 / 60.0, Vector2.ZERO, 0)
					r.go_on()
				for i in int(q[5]): r.run(1.0 / 60.0, Vector2.ZERO, 0)
				r.news(); play.after = 0.0; play.settle(); await wait(60)
			"ref", "box": # so long after the next whistle, close to the man in stripes; or beside the one who climbs into the box
				var who: int = r.count(); if do_ == "box": who = 7; r.accuse(7, 3); r.give(7)
				for i in 4000:
					if r.paused() if do_ == "ref" else r.act(7).begins_with("Vault"): break
					r.run(1.0 / 60.0, Vector2.ZERO, 0); r.news()
				for i in int(q[5]): r.run(1.0 / 60.0, Vector2.ZERO, 0); play.r.news()
				await wait(4); print(do_, " ", q[5], " ", r.act(who), " ", r.place(who).origin, " puck ", r.puck().origin, " drawing ", r.drawing(), " paused ", r.paused()); var o_: Vector3 = r.place(who).origin; main.looking = true; main.tour = false; main.pos = o_ + (Vector3(-3.6 * signf(o_.x), 2.3, -3.6 * signf(o_.z)) if do_ == "ref" else Vector3(3.2, 2.6, -4.2)); var d_: Vector3 = (o_ + Vector3(0, 0.8, 0) - main.pos).normalized(); main.yaw = atan2(-d_.x, -d_.z); main.pitch = asin(d_.y); main.fov = 48.0; await wait(6)
			"skate": await wait(int(q[5])); play.paused = true
			"party": # a goal by team q6 celebrated as q5, after q7 ticks; q8 the lens, q9 from where
				var t_ := int(q[6]); var tries := 0
				while tries < 90000 and not (r.hero() >= 0 and (t_ < 0 or r.team(r.hero()) == t_)): r.run(1.0 / 60.0, Vector2.ZERO, 0); tries += 1
				r.cheer(-1, int(q[5])); for i in int(q[7]): r.run(1.0 / 60.0, Vector2.ZERO, 0); if i > int(q[7]) - 14: await wait(1)
				r.news(); var h_: int = r.hero(); print("party ", q[5], " ", h_, " ", r.act(h_) if h_ >= 0 else "over", " ", r.place(maxi(h_, 0)).origin)
				if q.size() > 8 and h_ >= 0:
					var o_: Vector3 = r.place(h_).origin; var k_ := deg_to_rad(float(q[9])); main.looking = true; main.tour = false; main.pos = o_ + Vector3(sin(k_) * 5.0, 2.1, cos(k_) * 5.0); var d_: Vector3 = (o_ + Vector3(0, 0.9, 0) - main.pos).normalized(); main.yaw = atan2(-d_.x, -d_.z); main.pitch = asin(d_.y); main.fov = float(q[8])
				await wait(6)
			"near": # man number n from the front
				var u: Transform3D = r.place(int(q[5])); var e_ := u * Vector3(0.5, 1.5, 3.4); main.looking = true; main.tour = false; main.pos = e_; var d_: Vector3 = (u * Vector3(0, 0.75, 0.5) - e_).normalized(); main.yaw = atan2(-d_.x, -d_.z); main.pitch = asin(d_.y); main.fov = float(q[6]) if q.size() > 6 else 42.0
				if q.size() > 7: var k_ := float(q[7]); e_ = u * (Basis(Vector3.UP, deg_to_rad(k_)) * Vector3(0.0, 1.45, 3.3)); main.pos = e_; d_ = (u * Vector3(0, float(q[8]), 0.1) - e_).normalized(); main.yaw = atan2(-d_.x, -d_.z); main.pitch = asin(d_.y)
				await wait(6)
			"teams": hud.open(true); hud.page = "teams"; hud.team_ = int(q[5]) / 100; hud.line = int(q[5]) % 100
			"lab":
				hud.lab.open(true); hud.lab.page = int(q[5]); hud.set_.touch = 0
				for w_ in q[6].split(","): if "=" in w_: main.tune.read(w_)
				main.tune.use(); hud.lab.small_ = q.size() > 7; await wait(20)
			"match": hud.open(true); hud.choose(2, 1)
		if do_ == "sheet": hud.summary(true); await wait(70)
		if do_ == "interval":
			if q.size() > 8: r.wear_all(float(q[8])); play.floor_.show_ice()
			r.news(); play.recess(true); play.after = 5.0; while play.interval.shot < int(q[5]) or play.interval.t < float(q[6]): play.interval._process(1.0 / 20.0)
		if do_ == "over":
			hud.show_ = 0.0; for i in int(q[5]): r.run(1.0 / 60.0, Vector2.ZERO, 0); r.news(); play.aftermath(1.0 / 60.0)
			hud.ready_ = 2.0
		if not do_ in ["lab", "wall"]: main.tune.standard(); main.tune.use(); hud.lab.on = false
		await wait(3 if do_ == "interval" else 8)
		if do_ == "interval" and q.size() > 7: var b_: Transform3D = play.interval.body.transform; var e := q[7].split_floats(","); var e0 := b_ * Vector3(e[0], e[1], e[2]); var e1 := b_ * Vector3(e[3], e[4], e[5]); q[3] = "%f,%f,%f,%f,%f,%f,%f" % [e0.x, e0.y, e0.z, e1.x, e1.y, e1.z, e[6]]
		if q.size() > 3 and q[3] != "": var v := q[3].split_floats(","); main.looking = true; main.tour = false; main.pos = Vector3(v[0], v[1], v[2]); var d: Vector3 = (Vector3(v[3], v[4], v[5]) - main.pos).normalized(); main.yaw = atan2(-d.x, -d.z); main.pitch = asin(d.y); main.fov = v[6]; await wait(6)
		await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("%s%d.png" % [a[0], n]); main.looking = false; n += 1
	quit()
