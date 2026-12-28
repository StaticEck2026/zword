extends "res://try.gd"
# does anything stick through the boards while he climbs? every corner of the figure, tick by tick
const NAMES := ["hips", "spine", "chest", "neck", "head", "arm.L", "fore.L", "hand.L", "arm.R", "fore.R", "hand.R", "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R", "stick"]
func measure(m: Dictionary) -> Dictionary:
	var mesh: Mesh = m.body.mesh
	var tr: Transform3D = m.node.transform; var low := {}; var b := []; for i in 18: b.append(tr * RenderingServer.skeleton_bone_get_transform(m.bones, i))
	for s in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(s); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var bo = a[Mesh.ARRAY_BONES]; var w = a[Mesh.ARRAY_WEIGHTS]
		for i in range(0, v.size()):
			var p := Vector3.ZERO; for k in 4: p += (b[bo[i * 4 + k]] * v[i]) * w[i * 4 + k]
			var u: float = absf(p.z) - 12.95; if p.y > 0.98: continue
			var n: String = NAMES[bo[i * 4]]; if not low.has(n): low[n] = [9.0, -9.0, 0.0, 9.0]
			var q: Array = low[n]; if u < q[0]: q[0] = u; q[2] = p.y
			q[1] = maxf(q[1], u)
	return low
func _initialize() -> void:
	main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false; hud.set_.sound = false; play.luck = 22; play.house(); play.begin(); r.look_on(true)
	main.looking = true; main.tour = false; for i in 900: r.run(1.0 / 60.0, Vector2.ZERO, 0)
	var who: int = 2 if r.you() == 1 else 1; r.change_now(who); r.news(); await wait(1); var bad := 0
	for t in 150:
		r.run(1.0 / 60.0, Vector2.ZERO, 0); r.news(); await process_frame; var m: Dictionary = play.men.men[who]; if m.body.mesh == null or not str(r.act(who)).begins_with("Vault"): continue
		var low := measure(m)
		var say := ""; for n in low: if low[n][0] < 0.0 and low[n][1] > 0.02: say += " %s %.2f..%.2f at %.2f" % [n, low[n][0], low[n][1], low[n][2]]; bad += 1
		if say: print(t, " ", r.act(who), say)
		for j in play.men.bench.size():
			var d: Dictionary = play.men.bench[j]; if d.body.mesh == null or not d.node.visible: continue
			var e := measure(d); for n in e: if e[n][0] < 0.0: print(t, " bench ", j, " %s %.2f..%.2f at %.2f" % [n, e[n][0], e[n][1], e[n][2]]); bad += 1
	print("through the boards: ", bad); quit()
