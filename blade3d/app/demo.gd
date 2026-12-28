extends "res://try.gd"
# plays little scenes for a film: godot --write-movie x.avi --fixed-fps 60 -s demo.gd -- - SCENE
var pads := Vector2.ZERO; var t := 0
func stick(d: Vector2) -> void: slide(0, Vector2(200, hud.size.y - 200) + d * 78)
func press(i: int, on: bool) -> void: finger(1 + i, hud.spots()[i][0], on)
func go(a: Node2D) -> void: pass
func _initialize() -> void:
	main = load("res://main.tscn").instantiate(); root.add_child(main); await wait(2); play = main.play; hud = play.hud; r = play.r; hud.pad = false; var part: String = OS.get_cmdline_user_args()[1]
	hud.set_ = {"touch": 0, "swap": false, "sound": true, "eight": true, "view": {"1": 0, "2": 0, "3": 2, "4": 1}[part], "mates": 1, "foes": 1, "buzz": false}; play.view = hud.set_.view; play.mates = 0 if part == "3" else 1; play.foes = 0 if part == "3" else 1; play.begin(); finger(0, Vector2(200, hud.size.y - 200), true)
	var u := Vector2(0, -1); var d := Vector2(0, 1); var l := Vector2(-1, 0); var g := Vector2(1, 0); var plan := []
	match part:
		"1": r.put(1, Vector2(2, -6), 0.0, Vector2(2, 0)); r.put(2, Vector2(17, 6), PI, Vector2.ZERO); plan = [[0, u], [45, u + l], [70, 2, 1], [76, 2, 0], [90, u + g], [112, u], [118, 3, 1], [124, u + g], [160, 3, 0], [330, null]] # carry, pass, slap shot into the corner
		"2": r.put(2, Vector2(8, 0.5), PI, Vector2(-5, 0)); r.give(2); plan = [[0, u], [18, 3, 1], [24, 3, 0], [80, u], [140, g], [175, u], [215, 1, 1], [220, 1, 0], [260, u], [420, null]] # check him, take it, flip it
		"3": plan = [[0, u], [70, g], [115, u], [160, l], [205, d], [255, d], [330, Vector2.ZERO], [360, null]] # skating, turning, stopping
		"4": plan = [[0, g], [70, g + u], [100, g + d], [140, g], [180, 3, 1], [184, 3, 0], [330, null]] # from the side
	for q in plan:
		while t < q[0]: await process_frame; t += 1
		if q.size() == 3: press(q[1] - 1, q[2] == 1)
		elif q[1] != null: stick((q[1] as Vector2).normalized())
	quit()
