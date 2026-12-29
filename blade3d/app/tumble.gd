extends "res://try.gd"
# falls as rows of small pictures: godot -s tumble.gd -- OUT EVERY COUNT "x,y,face,vx,vy,dx,dy,hard" ...  (rink metres; hard 0: tripped)
class Eye extends Node:
	var cam: Camera3D; var view := []
	func _process(_d: float) -> void: if not view.is_empty(): cam.position = view[0]; cam.rotation = Vector3(view[2], view[1], 0); cam.fov = 42.0
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false; hud.visible = false; var eye := Eye.new(); eye.cam = main.cam; eye.process_priority = 1000; root.add_child(eye)
	hud.set_.touch = 2; hud.set_.sound = false; hud.set_.crowd = 0; play.house(); play.own = []; play.side = 0; play.keepers = true; play.step = 1.0 / 60.0; var every := int(a[1]); var many := int(a[2]); var s := Vector2i(480, 360)
	for c in range(3, a.size()):
		var v := Array(a[c].split(",")).map(func(x): return float(x)); play.luck = c; play.begin(); r.look_on(true); for i in 60: r.run(1.0 / 60.0, Vector2.ZERO, 0)
		while r.drawing() or r.paused(): r.run(1.0 / 60.0, Vector2.ZERO, 0)
		var who := 2; r.put(who, Vector2(v[0], v[1]), v[2], Vector2(v[3], v[4])); for i in r.count(): if i != who and r.place(i).origin.distance_to(Vector3(v[0], 0, v[1])) < 5.0: r.put(i, Vector2(-v[0], 9.0 - i), 0.0, Vector2.ZERO)
		r.news(); play.settle(); RenderingServer.render_loop_enabled = false; for i in 14: await process_frame; r.put(who, Vector2(v[0], v[1]), v[2], Vector2(v[3], v[4]))
		await process_frame; await process_frame; r.knock(who, Vector2(v[5], v[6]).normalized(), v[7]); var sheet := Image.create(s.x * 5, s.y * ((many + 4) / 5), false, Image.FORMAT_RGB8); var told := ""; var at := Vector3(v[0], 0, v[1])
		for i in many * every:
			var draw := i % every == 0; if draw: RenderingServer.render_loop_enabled = true
			var p: Vector3 = r.place(who).origin; at = at.lerp(p, 0.3); var from := Vector3(at.x + 0.9, 1.25, at.z + 3.9) if v[1] < -8.0 else Vector3(at.x + 2.4, 1.6, at.z + 3.3); from.z = minf(from.z, 12.0); if v.size() > 8: from = Vector3(at.x + 1.6, 3.3, at.z + 2.7)
			var d := (Vector3(at.x, 0.62, at.z) - from).normalized(); eye.view = [from, atan2(-d.x, -d.z), asin(d.y)]
			await process_frame
			if draw: await RenderingServer.frame_post_draw; var im := root.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); im.resize(s.x, s.y); var n := i / every; sheet.blit_rect(im, Rect2i(Vector2i.ZERO, s), Vector2i(n % 5 * s.x, n / 5 * s.y)); RenderingServer.render_loop_enabled = false; told += "%d:%s%s " % [n, r.act(who), "*" if r.limp_now(who) else ""]
		print("CASE ", c - 3, " ", told); sheet.save_png("%s%d.png" % [a[0], c - 3])
	quit()
