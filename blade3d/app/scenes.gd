extends "res://studio.gd"
# The scenario editor: twelve men and the puck are put on the ice, each gets a path through the time and things to do.
# Whoever is hit falls by himself as in the match. A scene can be played on as a match from any frame.
const OWN := "user://scenes.txt"
const STEPS := 1800
const CAMS := ["ABOVE", "FREE", "AFTER HIM", "AS IN PLAY"]
const NAMES := ["BLUE 1", "BLUE 2", "BLUE 3", "BLUE 4", "BLUE 5", "BLUE KEEPER", "RED 1", "RED 2", "RED 3", "RED 4", "RED 5", "RED KEEPER"]
const PLACES := ["CENTRE", "RIGHT DEFENDER", "RIGHT WING", "LEFT DEFENDER", "LEFT WING", "GOALKEEPER"]
const PUCK := 12
const THROWN := ["CHECKS HIM", "IS KNOCKED DOWN", "IS TRIPPED", "HEAD OVER HEELS", "INTO THE BOARDS", "OVER THE BOARDS", "STAYS DOWN HURT"]
var all := [] # {name, len, holder, puck: [[frame, x, y, high]], men: [{path: [[frame, x, y, look or null]], deeds: [[frame, what, how, way or null]]}]}
var n := 0
var who := 0
var what := {} # name -> how
var order := []
var view := 0
var part := "" # what the finger moves: man, look, puck
var stale := false # has to be handed over
var there := true
var wait_ := 0.0
var paths := {}

func s() -> Dictionary: return all[n]
func length() -> int: return s().len
func actor() -> Dictionary: return s().men[who]
func empty(name_: String) -> Dictionary: var men := []; men.resize(12); return {"name": name_, "len": 300, "holder": -1, "puck": [[0, 0.0, 0.0, 0.0]], "men": men.map(func(_m): return {"path": [], "deeds": []})}
func one(d: Dictionary) -> String:
	var t := "scene = %s\nlength = %d\n" % [d.name, d.len]; var look := func(v: Variant) -> String: return "" if v == null else " ; %.1f" % v
	if d.holder >= 0: t += "puck = %s\n" % NAMES[d.holder]
	if d.holder < 0 or d.puck.size() > 1: for q in d.puck: t += "puck = %d ; %.2f ; %.2f ; %.2f\n" % q
	for i in 12:
		var a: Dictionary = d.men[i]; if a.path.is_empty(): continue
		t += "man = %s\n" % NAMES[i]
		for q in a.path: t += "at = %d ; %.2f ; %.2f%s\n" % [q[0], q[1], q[2], look.call(q[3])]
		for q in a.deeds: t += "do = %d ; %s ; %s%s\n" % [q[0], q[1], q[2], look.call(q[3])]
	return t
func text() -> String: return "# open: %d\n" % n + "\n".join(all.map(one))
func whole() -> String: return "# RINK 3D, SCENES\n# at = frame ; along the rink ; across it, in metres ; where he looks in degrees, left out: where he skates\n# do = frame ; what ; how ; which way he is thrown in degrees, left out: away from who is nearest\n# puck = who has it, or frame ; along ; across ; height\n# In the game: menu, EDITORS, SCENARIO EDITOR, FILES. In the app as scenes.txt they are the standard.\n\n" + "\n".join(all.map(one))
func called() -> String: return "rink3d-scenes"
func parse(t: String) -> Array:
	var o := []; var a := {}
	for l: String in String(r().scenes_tidy(t)).split("\n"):
		var q := l.split(" = "); if q.size() < 2: continue
		var w := q[1].split(" ; ")
		if q[0] == "scene": o.append(empty(q[1])); o[-1].puck = []; continue
		var d: Dictionary = o[-1]
		match q[0]:
			"length": d.len = int(q[1])
			"man": a = d.men[NAMES.find(q[1])]
			"at": a.path.append([int(w[0]), float(w[1]), float(w[2]), float(w[3]) if w.size() > 3 else null])
			"do": a.deeds.append([int(w[0]), w[1], w[2], float(w[3]) if w.size() > 3 else null])
			"puck":
				if w.size() < 2: d.holder = NAMES.find(q[1])
				else: d.puck.append([int(w[0]), float(w[1]), float(w[2]), float(w[3])])
	for d in o: if d.puck.is_empty(): d.puck.append([0, 0.0, 0.0, 0.0])
	return o
# scenes with a new name come on top of those that are there, the others replace them
func take(t: String) -> int:
	var new := parse(t); if new.is_empty(): return 0
	for d in new:
		var k := -1; for i in all.size(): if all[i].name == d.name: k = i
		if k >= 0: all[k] = d
		elif all.size() < 60: all.append(d); k = all.size() - 1
		n = maxi(k, 0)
	pick(n); return t.count("\n") + 1
func restore(t: String) -> void:
	all = parse(t); if all.is_empty(): all = [empty("SCENE 1")]
	n = clampi(int(t.get_slice("open: ", 1).get_slice("\n", 0)), 0, all.size() - 1); changed()
func first() -> void: all = parse(FileAccess.get_file_as_string("res://scenes.txt")); pick(0)
func keep() -> void:
	var o := FileAccess.open(OWN, FileAccess.WRITE); if o == null: tell("THAT COULD NOT BE SAVED!"); return
	o.store_string(whole()); o.close()
func load_all() -> void:
	for q: String in r().scene_deeds(): var w := q.split("|"); order.append(w[0]); what[w[0]] = Array(w.slice(1))
	for p in [OWN, "res://scenes.txt"]: if all.is_empty() and FileAccess.file_exists(p): all = parse(FileAccess.get_file_as_string(p))
	if all.is_empty(): all = [empty("SCENE 1")]
	n = 0
func open() -> void: super.open(); who = 0; view = 0; n = clampi(n, 0, all.size() - 1); pick(n); tell("PULL HIM OR TOUCH THE ICE: THERE HE IS AT THIS FRAME.", 9.0)
func pick(k: int) -> void:
	n = posmod(k, all.size()); f = 0.0; playing = false; over = ""; stale = true; if h.studio == self: if view < 2: home()
	for i in 12: if actor_out() and who < 12 and not s().men[i].path.is_empty(): who = i
func actor_out() -> bool: return who < 12 and actor().path.is_empty()
func home() -> void: # everything that happens is in the picture
	if view == 0: yaw = PI * 0.5; pitch = 1.5; dist = 69.0; mid = Vector3.ZERO; return
	var a := Vector2(99, 99); var b := -a
	for m in s().men: for q in m.path: a = a.min(Vector2(q[1], q[2])); b = b.max(Vector2(q[1], q[2]))
	if a.x > 90: a = Vector2(-5, -5); b = -a
	yaw = PI * 0.5; pitch = 0.5; mid = Vector3((a.x + b.x) * 0.5, 0.8, (a.y + b.y) * 0.5); dist = clampf(maxf((b.x - a.x) * 1.25, (b.y - a.y) * 1.8) + 6.0, 9.0, 34.0)
func changed() -> void: stale = true; there = false
func done_() -> void: changed(); keep()

# ---------------------------------------------------------------- time and camera
func lines() -> bool: return playing
func run(dt: float) -> void:
	super.run(dt); wait_ -= dt
	if stale and wait_ <= 0.0: stale = false; there = false; paths = {}; wait_ = 0.06; r().scene_load(one(s()))
	if playing and f > length(): f = length(); playing = false
	var ms := 40.0 if mode == "" else 14.0
	there = r().scene_seek(floori(f) if playing else frame(), playing and there, ms)
	if playing and not there: f -= dt * 60.0 * SPEEDS[slow][1]
func look(dt: float) -> void:
	if view == 3: cam().h_offset = 0.0; cam().v_offset = 0.0; cam().near = 0.1; play().camera(dt); return
	if view == 2 and who < 12 and not r().scene_out(who): mid = mid.lerp(r().place(who).origin + Vector3(0, 0.8, 0), 1.0 if not playing else 1.0 - exp(-dt * 6.0))
	elif view == 2: mid = r().puck().origin
	put(yaw, pitch, dist, mid, 40.0)
func orbit(d: Vector2) -> void:
	if view == 0: shift(d)
	elif view == 1 or view == 2: super.orbit(d)
func shift(d: Vector2) -> void:
	var c := cam(); var k := dist * 0.00101; var a := c.basis.y if view == 0 else -c.basis.z; a.y = 0.0; mid -= c.basis.x * d.x * k - a.normalized() * d.y * k; mid.x = clampf(mid.x, -31.0, 31.0); mid.z = clampf(mid.z, -16.0, 16.0)

# ---------------------------------------------------------------- finger
func ground(i: int) -> Vector3: var p: Vector2 = r().scene_at(i, frame()); return Vector3(p.x, 0.0, p.y)
func stands(i: int) -> Vector3: return r().place(i).origin if there and not r().scene_out(i) else ground(i)
func marks(i: int) -> Array: return s().puck if i == PUCK else s().men[i].path
func at_(list: Array, k: int) -> int:
	for i in list.size(): if list[i][0] == k: return i
	return -1
func looks() -> Vector3: # the handle for where he looks
	var a: float = r().scene_looks(who); return stands(who) + Vector3(cos(a), 0, sin(a)) * (2.4 if view > 0 else 3.2)
func touch(p: Vector2) -> bool:
	if over != "" or view == 3 or playing: return false
	part = ""; var near := 42.0
	if who < 12 and not actor_out(): var d := p.distance_to(seen(looks())); if d < 34.0: part = "look"; near = d
	for i in 12: if not s().men[i].path.is_empty(): var d := minf(p.distance_to(seen(stands(i))), p.distance_to(seen(stands(i) + Vector3(0, 1.1, 0)))) - (4.0 if i == who else 0.0); if d < near: near = d; part = "man"; who = i
	var q := p.distance_to(seen(r().puck().origin)); if q < 24.0 and q < near and r().holder() < 0: part = "puck"; who = PUCK
	if part == "": return false
	f = frame(); remember(); return true
func pull(p: Vector2) -> void:
	if not moved: return
	var w := world(p, 0.0); if w == Vector3.INF: return
	match part:
		"look": var d := w - stands(who); if d.length() > 0.3: turn(rad_to_deg(Vector2(d.x, d.z).angle()))
		"man": place(who, w)
		"puck": place_puck(w)
	changed()
func let_go() -> void: done_()
func tap(p: Vector2) -> void:
	if view == 3 or playing or over != "": return
	var w := world(p, 0.0); if w == Vector3.INF or absf(w.x) > 31.0 or absf(w.z) > 13.5: return
	remember(); if who == PUCK: place_puck(w)
	else: place(who, w)
	done_()
func place(i: int, w: Vector3) -> void: # there he is at this frame
	var l: Array = s().men[i].path; var k := at_(l, frame()); if i % 6 == 5 and l.size() == 1: k = 0 # a goalkeeper has one place and looks after himself
	if k >= 0: l[k][1] = w.x; l[k][2] = w.z; return
	l.append([frame() if not l.is_empty() else 0, w.x, w.z, null]); l.sort_custom(func(a, b): return a[0] < b[0])
func turn(a: float) -> void: var k := key(); if k >= 0: actor().path[k][3] = a
func key() -> int: # the place at this frame; one is made where his path has him
	var l: Array = actor().path; var k := at_(l, frame()); if k >= 0: return k
	if who % 6 == 5 and l.size() == 1: return 0
	var p := ground(who); l.append([frame(), p.x, p.z, null]); l.sort_custom(func(a, b): return a[0] < b[0]); return at_(l, frame())
func place_puck(w: Vector3) -> void:
	var l: Array = s().puck; var k := at_(l, frame()); if k < 0: l.append([frame(), w.x, w.z, r().puck().origin.y]); l.sort_custom(func(a, b): return a[0] < b[0]); return
	l[k][1] = w.x; l[k][2] = w.z
func slide(id: String, _n: int, x: float) -> void:
	if id != "high": return
	var l: Array = s().puck; var k := at_(l, frame()); if k < 0: place_puck(r().puck().origin); k = at_(l, frame())
	l[k][3] = snappedf(x * 3.0, 0.05); changed()
func deed() -> Array: var k := at_(actor().deeds, frame()); return actor().deeds[k] if k >= 0 else []
func near_marks() -> Array:
	var o := marks(who).map(func(q): return q[0]); if who < 12: o += actor().deeds.map(func(q): return q[0])
	return o

func press(id: String, k: int, _at: Vector2) -> void:
	match id:
		"next": keep(); pick(n + k)
		"list": over = "" if over == "list" else "list"; top = 0
		"pick": keep(); pick(k)
		"who": who = k; if k < 12 and view == 2: playing = false
		"cam":
			view = (view + 1) % 4; play().fly = []; if view < 2: home()
			if view == 2: pitch = 0.35; dist = 7.0
		"long": remember(); s().len = clampi(s().len + k, 60, STEPS); f = minf(f, s().len); trim(); done_()
		"mark":
			var q := near_marks(); q.sort(); q = q.filter(func(x): return x > frame() if k > 0 else x < frame()); playing = false; if not q.is_empty(): f = q[0] if k > 0 else q[-1]
		"in": remember(); var m := world(Vector2((h.size.x - wide_) * 0.5, h.size.y * 0.5), 0.0); place(who, m if m != Vector3.INF else Vector3.ZERO); done_()
		"out":
			if not sure("out", "PRESS ONCE MORE: %s LEAVES THIS SCENE." % NAMES[who]): return
			remember(); actor().path = []; actor().deeds = []; if s().holder == who: s().holder = -1
			done_()
		"place":
			remember(); if who == PUCK: if at_(s().puck, frame()) < 0: place_puck(r().puck().origin)
			if who < 12: key()
			done_()
		"unplace":
			var l := marks(who); var i := at_(l, frame()); if i < 0: tell("THERE IS NO PLACE AT THIS FRAME. TOUCH A BLUE MARK ON THE TIME LINE.", 4.0); return
			if l.size() < 2: tell("HIS ONLY PLACE HAS TO STAY.", 3.0); return
			remember(); l.remove_at(i); done_()
		"look":
			remember()
			if actor().path[key()][3] == null: turn(snappedf(rad_to_deg(r().scene_looks(who)), 1.0))
			else: actor().path[key()][3] = null
			done_()
		"deed": over = "deed"
		"do":
			remember(); over = ""; var l: Array = actor().deeds; var i := at_(l, frame()); if i >= 0: l.remove_at(i)
			if k >= 0: var w: String = order[k]; var how: Array = what[w]; l.append([frame(), w, how[mini(1, how.size() - 1)] if w in THROWN else (mate() if w == "PASSES TO" else how[0]), null]); l.sort_custom(func(a, b): return a[0] < b[0])
			done_()
		"how": remember(); var d := deed(); var l: Array = what[d[1]]; d[2] = l[posmod(l.find(d[2]) + k, l.size())]; done_()
		"way": # by itself, then round in steps
			remember(); var d := deed(); var a: float = -30.0 if d[3] == null and k > 0 else (360.0 if d[3] == null else fposmod(d[3], 360.0)); a += 30.0 * k; d[3] = null if a < -0.5 or a > 345.0 else a
			done_()
		"has":
			remember(); s().holder = who if s().holder != who else -1; if s().holder < 0: var p := ground(who); s().puck[0] = [0, p.x, p.z, 0.0]
			done_()
		"free": remember(); s().holder = -1; done_()
		"new": keep(); all.append(empty(name_("SCENE"))); pick(all.size() - 1); who = 0; tell("AN EMPTY SCENE: CHOOSE A MAN AND TOUCH THE ICE.", 7.0); keep()
		"double": var d: Dictionary = s().duplicate(true); d.name = name_(d.name.left(22)); all.insert(n + 1, d); pick(n + 1); keep()
		"match":
			var t: String = r().scene_from_match(); if t == "": tell("THAT NEEDS A MATCH WITH WHOLE TEAMS.", 5.0); return
			var d: Dictionary = parse(t)[0]; d.name = name_("FROM THE MATCH"); all.append(d); pick(all.size() - 1); keep(); tell("AS THE MATCH STANDS JUST NOW. WHAT HAPPENS NEXT IS YOURS.", 6.0)
		"delete":
			if all.size() < 2: tell("ONE SCENE HAS TO STAY.", 3.0)
			elif sure("delete", "PRESS ONCE MORE: %s IS DELETED." % s().name): remember(); all.remove_at(n); pick(mini(n, all.size() - 1)); keep()
		"name": over = ""; write(s().name, Rect2(70, 16, 430, 50), func(t: String): remember(); s().name = clean(t); keep())
		"go": go_on()
func mate() -> String:
	for i in 6: var k := who / 6 * 6 + i; if k != who and i != 5 and not s().men[k].path.is_empty(): return NAMES[k]
	return "STRAIGHT ON"
func clean(t: String) -> String:
	var o := ""; for c in t.to_upper(): if c.unicode_at(0) > 31 and c.unicode_at(0) < 127 and not c in "#;=": o += c
	return o.strip_edges().left(28) if o.strip_edges() != "" else "SCENE"
func name_(t: String) -> String:
	var k := 1; while all.any(func(d): return d.name == ("%s %d" % [t, k])): k += 1
	return "%s %d" % [t, k]
func trim() -> void: # what lies behind the end goes
	var l: int = s().len; for m in s().men: m.path = m.path.filter(func(q): return q[0] <= l); m.deeds = m.deeds.filter(func(q): return q[0] <= l)
	s().puck = s().puck.filter(func(q): return q[0] <= l)
# the match takes over from here
func go_on() -> void:
	if not there: return
	if not r().scene_play_on(): tell("THAT NEEDS A MATCH WITH WHOLE TEAMS THAT IS STILL ON.", 6.0); return
	keep(); pen_down(); playing = false; h.studio = null; play().fly = []; cam().near = 0.1; cam().h_offset = 0.0; cam().v_offset = 0.0; play().fit(); play().settle(); h.menu = false; h.page = ""; play().paused = false; play().sound("whistle", -8.0)

# ---------------------------------------------------------------- painting
func colour(i: int) -> Color: return Color("20242e") if i == PUCK else (h.BLUE if i < 6 else h.RED)
func draw() -> void:
	hits = []; if not playing and over == "" and view != 3: picture()
	side(); var x := transport(20.0); var y: float = h.size.y - 146
	for i in [["<MARK", "mark", -1, 78], ["MARK>", "mark", 1, 78], ["-", "long", -30, 40]]: btn(Rect2(x, y, i[3], 46), i[0], i[1], i[2], h.NAVY, 18); x += i[3] + 6
	h.draw_rect(Rect2(x - 4, y, 92, 46), h.WHITE); h.say("%.1f SEC" % (length() / 60.0), Vector2(x + 42, y + 23), 19, h.NAVY); x += 92; btn(Rect2(x, y, 40, 46), "+", "long", 30, h.NAVY, 24)
	ruler(); var l := line(); for i in 13: if i != who: for q in marks(i): h.draw_rect(Rect2(x_of(q[0]) - 1.5, l.end.y - 11, 3, 7), Color(colour(i), 0.45))
	for q in marks(who): var c := Vector2(x_of(q[0]), l.end.y - 20); h.draw_circle(c, 9, h.NAVY); h.draw_circle(c, 6, h.YELLOW if q[0] == frame() else h.ICE)
	if who < 12: for q in actor().deeds: var a := x_of(q[0]); h.draw_rect(Rect2(a - 2, l.position.y + 2, 4, 32), h.RED); var t: String = q[1]; var w: float = h.small.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 10; h.draw_rect(Rect2(a, l.position.y + 2, w, 18), h.RED); h.say(t, Vector2(a + 5, l.position.y + 11), 14, h.WHITE, -1)
	hand(); top_bar(s().name, "list", [["CAM: " + CAMS[view], "cam", h.NAVY, 214]]); h.say("SCENE %d OF %d" % [n + 1, all.size()] + ("" if there else "   WORKING IT OUT ..."), Vector2(74, 82), 17, h.WHITE, -1, 2.0); say_it()
	match over:
		"files": file_sheet("SCENES AS TEXT")
		"list": shelf()
		"deed": deeds()
func picture() -> void: # paths and places on the ice
	for i in 13:
		var on: bool = i == who; var c := colour(i)
		if i < 12:
			if s().men[i].path.is_empty(): continue
			if not paths.has(i): paths[i] = r().scene_path(i)
			var l := PackedVector2Array(); for p: Vector2 in paths[i]: var q := seen(Vector3(p.x, 0.02, p.y)); if q.x > -9000: l.append(q)
			if l.size() > 1: h.draw_polyline(l, Color(h.WHITE, 0.9 if on else 0.35), 7.0 if on else 4.0, true); h.draw_polyline(l, Color(c, 1.0 if on else 0.55), 4.0 if on else 2.0, true)
		if on: for q in marks(i): var p := seen(Vector3(q[1], q[3] if i == PUCK else 0.02, q[2])); h.draw_circle(p, 8, h.NAVY); h.draw_circle(p, 5, h.YELLOW if q[0] == frame() else h.ICE)
		if on and i < 12: for q in actor().deeds: var g: Vector2 = r().scene_at(i, q[0]); var p := seen(Vector3(g.x, 0.02, g.y)); h.draw_rect(Rect2(p - Vector2(8, 8), Vector2(16, 16)), h.NAVY); h.draw_rect(Rect2(p - Vector2(5, 5), Vector2(10, 10)), h.RED)
	for i in 12: if not s().men[i].path.is_empty(): var p := seen(stands(i)); var on := i == who; h.draw_circle(p, 17 if on else 13, h.YELLOW if on else h.WHITE); h.draw_circle(p, 14 if on else 11, colour(i)); h.say(str(i % 6 + 1) if i % 6 != 5 else "K", p, 18, h.WHITE)
	if who < 12 and not actor_out(): var p := seen(stands(who)); var q := seen(looks()); h.draw_line(p + (q - p).normalized() * 18, q, h.NAVY, 6.0, true); h.draw_line(p + (q - p).normalized() * 18, q, h.YELLOW, 3.0, true); h.draw_circle(q, 11, h.NAVY); h.draw_circle(q, 8, h.YELLOW)
	if view == 0 or who == PUCK: var p := seen(r().puck().origin); h.draw_circle(p, 8, h.WHITE); h.draw_circle(p, 6, Color("101318"))
func side() -> void: # everything about the chosen one
	var b := panel(); plate(b); var x := b.position.x + 10; var w := (b.size.x - 20 - 36) / 7.0; var y := b.position.y + 14; var full := b.size.x - 20; var half := (full - 6) / 2.0
	for i in 12: var here: bool = not s().men[i].path.is_empty(); var q := Rect2(x + (i % 6) * (w + 6), y + (i / 6) * 42, w, 37); btn(q, str(i % 6 + 1) if i % 6 != 5 else "K", "who", i, colour(i) if here else Color("a9b5c6"), 22); if i == who: h.draw_rect(q.grow(3), h.YELLOW, false, 5.0)
	var o := Rect2(x + 6 * (w + 6), y, w, 79); btn(o, "PUCK", "who", PUCK, colour(PUCK), 13); if who == PUCK: h.draw_rect(o.grow(3), h.YELLOW, false, 5.0)
	y += 100; h.say("THE PUCK" if who == PUCK else NAMES[who], Vector2(x + 2, y + 6), 26, colour(who), -1); if who < 12: h.say(PLACES[who % 6], Vector2(b.end.x - 12, y + 6), 17, h.NAVY, 1)
	y += 28; var gray := Color("6c7890"); var here_ := at_(marks(who), frame()) >= 0
	if who == PUCK:
		var has: int = s().holder; btn(Rect2(x, y, full, 42), "%s HAS IT AT THE START" % NAMES[has] if has >= 0 else "IT LIES ON THE ICE AT THE START", "free", 0, h.YELLOW if has >= 0 else h.BLUE, 18); y += 50
		btn(Rect2(x, y, half, 42), "PLACE AT %d" % frame() if here_ else "ADD PLACE HERE", "place", 0, h.YELLOW if here_ else Color("1b8f5a"), 18); btn(Rect2(x + half + 6, y, half, 42), "DELETE PLACE", "unplace", 0, h.RED if here_ else gray, 18); y += 52
		var high: float = s().puck[at_(s().puck, frame())][3] if here_ else r().puck().origin.y; h.say("HEIGHT", Vector2(x + 2, y + 10), 18, h.NAVY, -1); h.say("%.2f M" % high, Vector2(b.end.x - 12, y + 10), 18, h.NAVY, 1); bar(Rect2(x, y + 24, full, 26), "high", 0, high / 3.0, 0.0); y += 66
		for t in ["TWO PLACES OR MORE: IT IS CARRIED", "FROM THE FIRST TO THE LAST, THEN IT", "FLIES ON BY ITSELF."]: h.say(t, Vector2(x + 2, y), 16, h.NAVY, -1); y += 20
	elif actor_out():
		h.say("IS NOT IN THIS SCENE.", Vector2(x + 2, y + 12), 19, h.NAVY, -1); btn(Rect2(x, y + 36, full, 48), "PUT HIM ON THE ICE", "in", 0, Color("1b8f5a"), 22)
	else:
		btn(Rect2(x, y, half, 40), "PLACE AT %d" % frame() if here_ else "ADD PLACE HERE", "place", 0, h.YELLOW if here_ else Color("1b8f5a"), 18); btn(Rect2(x + half + 6, y, half, 40), "DELETE PLACE", "unplace", 0, h.RED if here_ and marks(who).size() > 1 else gray, 18); y += 47
		var k := at_(marks(who), frame()); var a: Variant = marks(who)[k][3] if k >= 0 else null; btn(Rect2(x, y, full, 40), "LOOKS TO %d DEGREES" % roundi(a) if a != null else "LOOKS WHERE HE SKATES", "look", 0, h.YELLOW if a != null else h.BLUE, 18); y += 47
		var d := deed(); btn(Rect2(x, y, full, 44), "ACTION AT %d: NONE" % frame() if d.is_empty() else d[1], "deed", 0, h.RED if not d.is_empty() else Color("1b8f5a"), 21); y += 50
		if not d.is_empty() and what[d[1]].size() > 1: chooser(Rect2(x, y, full, 38), d[2], "how"); y += 44
		if not d.is_empty() and d[1] in THROWN: chooser(Rect2(x, y, full, 38), "THROWN: BY ITSELF" if d[3] == null else "THROWN: %d DEGREES" % roundi(d[3]), "way"); y += 44
		if d.is_empty(): btn(Rect2(x, y, full, 38), "HAS THE PUCK AT THE START" if s().holder == who else "GIVE HIM THE PUCK AT THE START", "has", 0, h.YELLOW if s().holder == who else h.NAVY, 18)
	if who < 12 and not actor_out(): btn(Rect2(x, b.end.y - 52, half, 40), "TAKE HIM OUT", "out", 0, h.RED, 18)
	btn(Rect2(x + half + 6, b.end.y - 52, half, 40), "MATCH FROM HERE", "go", 0, Color("1b8f5a"), 16)
func chooser(q: Rect2, t: String, id: String) -> void: btn(Rect2(q.position, Vector2(44, q.size.y)), "<", id, -1, h.NAVY, 24); h.draw_rect(Rect2(q.position.x + 48, q.position.y, q.size.x - 96, q.size.y), h.NAVY); h.say(t, q.get_center(), 19, h.YELLOW); btn(Rect2(q.end.x - 44, q.position.y, 44, q.size.y), ">", id, 1, h.NAVY, 24)
func deeds() -> void:
	h.draw_rect(Rect2(Vector2.ZERO, h.size), Color(0.03, 0.06, 0.16, 0.62)); hits.append([Rect2(Vector2.ZERO, h.size), "close", 0]); var b := Rect2(h.size.x / 2 - 440, h.size.y / 2 - 262, 880, 524); h.board(b, 12); hits.append([b, "", 0]); h.say("%s AT FRAME %d" % [NAMES[who], frame()], Vector2(h.size.x / 2, b.position.y + 44), 34, h.RED); var k := 0; var d := deed()
	for i in order.size():
		if order[i] == "SAVES" and who % 6 != 5: continue
		btn(Rect2(b.position.x + 24 + (k % 3) * 280, b.position.y + 78 + (k / 3) * 53, 272, 46), order[i], "do", i, h.YELLOW if not d.is_empty() and d[1] == order[i] else (h.RED if i > 10 and order[i] != "CELEBRATES" else h.BLUE), 20); k += 1
	btn(Rect2(b.position.x + 584, b.end.y - 64, 272, 46), "NOTHING", "do", -1, Color("6c7890"), 20)
func shelf() -> void:
	h.draw_rect(Rect2(Vector2.ZERO, h.size), Color(0.03, 0.06, 0.16, 0.62)); hits.append([Rect2(Vector2.ZERO, h.size), "close", 0]); var b := Rect2(h.size.x / 2 - 480, h.size.y / 2 - 290, 960, 580); h.board(b, 12); hits.append([b, "", 0]); h.say("SCENES", Vector2(b.position.x + 28, b.position.y + 44), 38, h.RED, -1); top = clampi(top, 0, maxi(0, all.size() - 9))
	for i in 9: var k := top + i; if k < all.size(): var q := Rect2(b.position.x + 24, b.position.y + 74 + i * 48, 560, 43); var men: int = all[k].men.filter(func(m): return not m.path.is_empty()).size(); btn(q, "", "pick", k, h.RED if k == n else h.BLUE); h.say(cut(all[k].name, 22, 370), Vector2(q.position.x + 14, q.get_center().y), 22, h.WHITE, -1); h.say("%d MEN, %.1f SEC" % [men, all[k].len / 60.0], Vector2(q.end.x - 12, q.get_center().y), 16, h.ICE, 1)
	btn(Rect2(b.position.x + 24, b.end.y - 66, 276, 44), "EARLIER", "more", -9, h.NAVY if top > 0 else Color("6c7890")); btn(Rect2(b.position.x + 308, b.end.y - 66, 276, 44), "MORE", "more", 9, h.NAVY if top + 9 < all.size() else Color("6c7890"))
	var y := b.position.y + 74; for q in [["NEW SCENE", "new", Color("1b8f5a")], ["COPY THIS ONE", "double", h.BLUE], ["FROM THE MATCH NOW", "match", h.BLUE], ["CHANGE ITS NAME", "name", h.BLUE], ["DELETE IT", "delete", h.RED], ["BACK", "close", h.NAVY]]: btn(Rect2(b.position.x + 608, y, 328, 56), q[0], q[1], 0, q[2], 23); y += 68
