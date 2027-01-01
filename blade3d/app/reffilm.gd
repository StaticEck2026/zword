extends "res://try.gd"
# the referee at work in real matches, from close by:  -- SEED,SEED,... scan   |   -- SEED:MAN:FROM:TO:AZ:DIST ...   (with --write-movie)
var who := -1; var az := 0.5; var di := 4.5; var at := Vector3.ZERO; var fresh := true; var fresh_ := true; var dir_ := Vector3.ZERO
func begin(seed_: int) -> void:
	hud.set_ = {"reel": true, "touch": 2, "swap": false, "sound": true, "eight": true, "view": 2, "side": 0, "keepers": true, "buzz": false, "time": 1, "ends": true, "change": true, "crowd": 0, "fouls": true, "offside": true, "icing": true, "shine": true, "fights": false}
	play.view = 2; play.own = []; play.side = 0; play.keepers = true; play.luck = seed_; play.step = 1.0 / 60.0; play.paused = false; hud.menu = false; play.house(); play.begin(); r.look_on(true)
func look_() -> void:
	if who < 0: return
	var p: Vector3 = r.place(who).origin; var side := signf(p.x); var w := p + Vector3(0, 0.95, 0); at = w if fresh else at.lerp(w, 0.08); fresh = false
	if fresh_: var f: Vector3 = r.place(who).basis.z; dir_ = Vector3(f.x, 0, f.z).normalized().rotated(Vector3.UP, az); fresh_ = false
	var c := dir_ * di; main.cam.fov = 38.0; main.cam.global_position = at + c + Vector3(0, 0.16 * di, 0); main.cam.look_at(at); main.cam.force_update_transform(); play.men.show_men(main.cam.global_position)
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false; hud.visible = false
	if a[-1] == "scan":
		for s in a[0].split(","):
			begin(int(s)); var told := s + ":"; var was := {}
			var o: int = r.count(); var k0 := ""
			for i in 9000:
				r.run(1.0 / 60.0, Vector2.ZERO, 0); r.news(); var k: String = r.act(o)
				if k != k0 and k != "Free": told += " %d %s" % [i, k]
				k0 = k
			print("0: ", told)
		quit(); return
	RenderingServer.frame_pre_draw.connect(look_)
	for w in a:
		var q := w.split(":"); who = -1; RenderingServer.render_loop_enabled = false; begin(int(q[0])); for i in int(q[2]): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		r.news(); play.settle(); for i in 150 + 97 * (int(q[0]) % 5): play.leds.run(1.0 / 60.0)
		who = r.count(); az = float(q[4]); di = float(q[5]); fresh = true; fresh_ = true; play.view = 2; await wait(1); RenderingServer.render_loop_enabled = true
		print("0: cut ", w, " at ", Engine.get_frames_drawn()); await wait(int(q[3]) - int(q[2]))
	quit()
