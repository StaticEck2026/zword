extends SceneTree
# the viewer as a film: a row of moves, one after the other
func _initialize() -> void:
	var m: Node = load("res://main.tscn").instantiate(); root.add_child(m); for i in 4: await process_frame
	var h: Object = m.play.hud; h.set_.sound = false; var s: Object = h.reels; h.open(true)
	for w in ["skate|csovf l", "puckh|PFH FWD", "pl act|HIPHIT R", "g_saves|HBRSTACK", "g_saves|GLOV H1", "fight|HAYMKR", "pl_act|CELEBR5", "refcalls|cl icing"]:
		if not s == h.studio: h.choose(0, 0); s.open()
		for i in s.list_.size():
			if s.list_[i][1] == w.split("|")[1]: s.pick(i); s.said_t = 0.0; s.yaw = 0.9; s.dist = 4.2; break
		for i in clampi(s.length(), 70, 110): s.yaw += 0.004; await process_frame
	quit()
