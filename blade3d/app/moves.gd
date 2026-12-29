extends "res://studio.gd"
# The animation editor: one man alone, a move frame by frame. Dots on hips, skates, hands ... are pulled where they shall
# be, everything else follows. What is changed counts in the match at once; it can be written into a text file.
const OWN := "user://moves.txt"
const DOTS := ["HEAD", "CHEST", "HIPS", "LEFT HAND", "RIGHT HAND", "BLADE", "LEFT SKATE", "RIGHT SKATE"]
const SHORT := ["HEAD", "CHEST", "HIPS", "L HAND", "R HAND", "BLADE", "L SKATE", "R SKATE"]
const HAVE := [[9, 10, 11], [6, 7, 8], [0, 1, 2, 3, 4, 5], [31, 32, 33, 34, 30], [24, 25, 26], [27, 28, 29], [12, 13, 14, 15, 16, 17], [18, 19, 20, 21, 22, 23]]
const SAY := {"side": "HIS RIGHT - LEFT", "back": "FORWARD - BACK", "up": "DOWN - UP", "lean": "LEANS", "tilt": "TILTS", "turn": "TURNS", "nod": "NODS", "toes": "TOES", "edge": "EDGE", "down": "DOWN THE STICK", "grip": "LETS GO"}
var list_ := [] # [group, name, frames, how it goes on]
var parts: PackedStringArray
var n := 0
var dot := 2
var man := 0
var last := [-1, -1] # what is shown
var fresh := true
var plain := false # as the game has it, to compare
var clip := PackedFloat32Array()
var goal := Vector3.INF # where the finger wants the point, in his own space
var deep := 0.0
var group := 0

func length() -> int: return list_[n][2]
func text() -> String: return r().moves_text()
func whole() -> String: return "# RINK 3D, MOVES CHANGED BY HAND\n# move = its name; key = frame ; what is moved, how far from where the game has it: metres, turns in degrees\n# In the game: menu, EDITORS, ANIMATION EDITOR, FILES. In the app as moves.txt it is the standard.\n\n" + text()
func called() -> String: return "rink3d-moves"
func take(t: String) -> int: var k: int = r().moves_take(t); fresh = true; return k
func restore(t: String) -> void:
	fresh = true; if t == "": r().moves_clear()
	else: r().moves_take(t)
func first() -> void: r().moves_clear(); fresh = true; if FileAccess.file_exists("res://moves.txt"): r().moves_take(FileAccess.get_file_as_string("res://moves.txt"))
func keep() -> void:
	var o := FileAccess.open(OWN, FileAccess.WRITE); if o == null: tell("THAT COULD NOT BE SAVED!"); return
	o.store_string(whole()); o.close()
# at the start of the game
func load_all() -> void:
	for p in ["res://moves.txt", OWN]: if FileAccess.file_exists(p): r().moves_clear(); r().moves_take(FileAccess.get_file_as_string(p))
func fill() -> void:
	if not list_.is_empty(): return
	parts = r().move_parts(); for q: String in r().moves(): var w := q.split("|"); list_.append([w[0], w[1], int(w[2]), int(w[3])])
func open() -> void: fill(); super.open(); plain = false; r().move_plain(false); fresh = true; mid = Vector3(0, 0.85, 0); yaw = 1.05; pitch = 0.16; dist = 4.7; tell("PULL A DOT OR MOVE A SLIDER: THAT MAKES A KEY.", 9.0)
func shut() -> void: plain = false; r().move_plain(false); super.shut()
func pick(k: int) -> void: n = posmod(k, list_.size()); f = 0.0; fresh = true; over = ""; goal = Vector3.INF
func keys() -> PackedInt32Array: return r().move_keys(n)
func near_marks() -> Array: return Array(keys())

func run(dt: float) -> void:
	super.run(dt); var len_ := length()
	if playing and f > len_ + (0.0 if list_[n][3] == 1 else 25.0): f = fposmod(f, len_) if list_[n][3] == 1 else 0.0
	if goal != Vector3.INF and mode == "dot": follow()
	show_()
func show_() -> void:
	if fresh or last != [n, frame()]: man = r().move_show(n, frame(), fresh, Vector2(0, 0), 0.0); last = [n, frame()]; fresh = false
func body() -> Transform3D: var m: Node3D = h.play.men; return (m.men[man] if man < m.men.size() else m.official).node.transform
func points() -> Array:
	var t := body(); return Array(r().move_points()).map(func(p: Vector3): return seen(t * p) if p.y > -50.0 else Vector2(-9999, -9999))
# adds to what is changed at this frame
func add(by: PackedFloat32Array) -> void:
	var p: PackedFloat32Array = r().move_at(n, frame()); for i in p.size(): p[i] += by[i]
	r().move_key(n, frame(), p); fresh = true
func touch(at: Vector2) -> bool:
	if over != "": return false
	var best := -1; var near := 46.0; var q := points(); for i in q.size(): var d: float = at.distance_to(q[i]) - (6.0 if i == dot else 0.0); if d < near: near = d; best = i
	if best < 0: return false
	dot = best; playing = false; plain = false; r().move_plain(false); f = frame(); remember(); show_(); var p: Vector3 = body() * r().move_points()[dot]; deep = (p - cam().position).dot(-cam().basis.z); goal = Vector3.INF; return true
func pull(at: Vector2) -> void: if moved: goal = body().affine_inverse() * cam().project_position(at, deep)
func follow() -> void: # towards the finger, as far as arms and legs reach
	for i in 3:
		var p: Vector3 = r().move_points()[dot]; var d := goal - p; if d.length() < 0.004: return
		add(r().move_pull(dot, d.limit_length(0.12))); show_()
func let_go() -> void: goal = Vector3.INF; keep()
func most(k: int) -> float: return 2.1 if r().move_turns(k) else (1.0 if k == 30 else 0.8)
func slide(id: String, k: int, x: float) -> void:
	if not id.begins_with("v"): return
	var p: PackedFloat32Array = r().move_at(n, frame()); var m := most(k); var v := lerpf(-m, m, x); if absf(v) < m * 0.03: v = 0.0
	p[k] = v; plain = false; r().move_plain(false); playing = false; f = frame(); r().move_key(n, frame(), p); fresh = true
func press(id: String, k: int, _at: Vector2) -> void:
	match id:
		"next": pick(n + k)
		"list": over = "" if over == "list" else "list"; group = n
		"pick": pick(k)
		"dot": dot = k
		"nudge": # one centimetre, one degree
			remember(); playing = false; f = frame(); var i := absi(k) - 1; var p: PackedFloat32Array = r().move_at(n, frame()); p[i] = clampf(p[i] + signf(k) * (deg_to_rad(2.0) if r().move_turns(i) else 0.01), -most(i), most(i)); r().move_key(n, frame(), p); fresh = true; keep()
		"key": remember(); playing = false; f = frame(); r().move_key(n, frame(), r().move_at(n, frame())); fresh = true; keep(); tell("A KEY AT FRAME %d: FROM HERE ON YOU CAN CHANGE IT." % frame(), 3.0)
		"unkey":
			if not frame() in keys(): tell("THERE IS NO KEY AT THIS FRAME. TOUCH A YELLOW MARK ON THE TIME LINE.", 4.0); return
			remember(); r().move_drop(n, frame()); fresh = true; keep()
		"copy": clip = r().move_at(n, frame()); tell("COPIED: WHAT IS CHANGED AT FRAME %d." % frame(), 3.0)
		"paste":
			if clip.is_empty(): tell("NOTHING WAS COPIED YET.", 3.0); return
			remember(); r().move_key(n, frame(), clip); fresh = true; keep()
		"reset":
			if keys().is_empty(): tell("THIS MOVE IS AS THE GAME HAS IT.", 3.0)
			elif sure("reset", "PRESS ONCE MORE: THIS MOVE GOES BACK TO HOW THE GAME HAS IT."): remember(); r().move_drop(n, -1); fresh = true; keep()
		"plain": plain = not plain; r().move_plain(plain); fresh = true
		"mark":
			var q := Array(keys()); if q.is_empty(): tell("NO KEYS YET.", 2.0); return
			playing = false; q = q.filter(func(x): return x > frame() if k > 0 else x < frame()); if not q.is_empty(): f = q[0] if k > 0 else q[-1]
func value(k: int, v: float) -> String:
	if k == 30: return "%d %%" % roundi(v * 100.0)
	if absf(v) < 0.0005: return "AS IT IS"
	return "%+d DEG" % roundi(rad_to_deg(v)) if r().move_turns(k) else "%+d CM" % roundi(v * 100.0)
func draw() -> void:
	hits = []; var q := points(); var at: PackedFloat32Array = r().move_at(n, frame()); var k := keys()
	if not playing and over == "":
		for i in q.size(): var c: Color = h.YELLOW if i == dot else h.WHITE; h.draw_circle(q[i], 15 if i == dot else 11, h.NAVY); h.draw_circle(q[i], 12 if i == dot else 8, c); h.draw_circle(q[i], 4, h.RED)
		if q[dot].x > 0: h.say(DOTS[dot], q[dot] + Vector2(0, -30), 20, h.YELLOW, 0, 2.0)
	# what the chosen point can do
	var b := panel(); plate(b); var x := b.position.x + 10; var w := (b.size.x - 20 - 18) / 4.0
	for i in 8: btn(Rect2(x + (i % 4) * (w + 6), b.position.y + 14 + (i / 4) * 40, w, 35), SHORT[i], "dot", i, h.YELLOW if i == dot else h.BLUE, 15)
	var y := b.position.y + 97; var have: Array = HAVE[dot]
	var gap := minf(56.0, (b.end.y - 112 - y) / 6.0); for i in have.size():
		var p: int = have[i]; var name_: String = parts[p].get_slice(".", 1); h.say(SAY.get(name_, name_.to_upper()), Vector2(x + 48, y + 9), 16, h.NAVY, -1); h.say(value(p, at[p]), Vector2(b.end.x - 58, y + 9), 17, h.RED if absf(at[p]) > 0.0005 else Color("7b8aa0"), 1)
		btn(Rect2(x, y, 40, gap - 7), "-", "nudge", -(p + 1), h.NAVY, 28); btn(Rect2(b.end.x - 50, y, 40, gap - 7), "+", "nudge", p + 1, h.NAVY, 28); bar(Rect2(x + 48, y + 20, b.size.x - 116, 20), "v", p, at[p] / most(p) * 0.5 + 0.5, 0.5); hits[-1][1] = "s:v%d" % p; y += gap
	# keys
	var on: bool = frame() in k; y = b.end.y - 104; var half := (b.size.x - 26) / 2.0; btn(Rect2(x, y, half, 42), "KEY AT %d" % frame() if on else "ADD A KEY", "key", 0, h.YELLOW if on else Color("1b8f5a"), 20); btn(Rect2(x + half + 6, y, half, 42), "DELETE KEY", "unkey", 0, h.RED if on else Color("6c7890"), 20)
	btn(Rect2(x, y + 48, half, 42), "COPY KEY", "copy", 0, h.NAVY, 20); btn(Rect2(x + half + 6, y + 48, half, 42), "PASTE KEY", "paste", 0, h.NAVY if not clip.is_empty() else Color("6c7890"), 20)
	x = transport(20.0); y = h.size.y - 146; for i in [["<KEY", "mark", -1, h.NAVY, 74], ["KEY>", "mark", 1, h.NAVY, 74], ["AS IT WAS" if not plain else "YOURS", "plain", 0, h.YELLOW if plain else h.NAVY, 126], ["RESET MOVE", "reset", 0, h.RED, 150]]: btn(Rect2(x, y, i[4], 46), i[0], i[1], i[2], i[3], 19); x += i[4] + 6
	ruler(); var l := line(); for i in k: var c := Vector2(x_of(i), l.end.y - 16); h.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -13), c + Vector2(12, 0), c + Vector2(0, 13), c + Vector2(-12, 0)]), h.NAVY); h.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -9), c + Vector2(8, 0), c + Vector2(0, 9), c + Vector2(-8, 0)]), h.YELLOW if i != frame() else h.RED)
	hand(); top_bar(list_[n][1], "list", []); h.say("%s   %d OF %d%s" % [list_[n][0], n + 1, list_.size(), "" if k.is_empty() else "   CHANGED"], Vector2(74, 82), 17, h.WHITE, -1, 2.0); say_it()
	if over == "files": file_sheet("MOVES AS TEXT")
	if over == "list": choose()
func choose() -> void:
	h.draw_rect(Rect2(Vector2.ZERO, h.size), Color(0.03, 0.06, 0.16, 0.72)); hits.append([Rect2(Vector2.ZERO, h.size), "close", 0]); var cols := 6; var w: float = (h.size.x - 40.0) / cols; var x := 20.0; var y := 20.0; var was := ""; var c := 0
	for i in list_.size():
		var new: bool = list_[i][0] != was; if y + (62 if new else 31) > h.size.y - 20: c += 1; x = 20.0 + c * w; y = 20.0
		if new: was = list_[i][0]; if y > 21.0: y += 8
		if new: h.say(was, Vector2(x + 4, y + 12), 18, h.YELLOW, -1); y += 27
		btn(Rect2(x, y, w - 10, 31), list_[i][1], "pick", i, h.RED if i == n else (Color("1b8f5a") if not r().move_keys(i).is_empty() else h.BLUE), 17 if list_[i][1].length() < 17 else (14 if list_[i][1].length() < 21 else (12 if list_[i][1].length() < 24 else 10))); y += 36
