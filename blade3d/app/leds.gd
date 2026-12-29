extends Node3D
# The LED boards round the rink. One small picture holds what every section shows; what stands on them is a list the
# player can change (signs.gd), and at a goal they do something else for a while.
const WIDE := 1328.0
const HIGH := 48.0
const HALF := Vector2(21.95, 4.42) # where the corners begin
const ROUND := 8.53
const ANIMS := ["SLIDE", "ROLL", "ICE MACHINE", "PUCK", "SKATER", "SLAPSHOT", "TYPE", "SCRAMBLE", "FLIP", "DROP", "WAVE", "ZOOM", "GATES", "BLINDS", "CHEQUER", "SNOW", "CRACKED ICE", "STRIPES", "SPIN", "RUN"]
const MASK := [1, 2, 3, 3, 3, 10, 3, 12, 10, 2, 11, 12, 4, 5, 6, 7, 8, 9, 11, 1] # the transition that goes with it
const LONG := [0.9, 0.7, 2.6, 0.9, 2.2, 0.5, 0.35, 0.5, 0.4, 0.5, 0.7, 0.5, 0.9, 0.8, 1.0, 1.0, 0.9, 0.8, 0.7, 0.9]
# name: ground, big letters, small letters, accent
const COLOURS := {"WHITE-BLUE": ["f6f9ff", "1540b8", "33415f", "f5b800"], "WHITE-RED": ["fff8f7", "cf1226", "4a2a33", "1c4fb8"], "WHITE-GREEN": ["f5fff8", "067a3c", "2b4a39", "f08a00"], "WHITE-ORANGE": ["fffaf2", "e65c00", "4b3626", "1c4fb8"], "WHITE-PURPLE": ["fbf7ff", "6a1fb0", "3c2f55", "00a7b5"], "WHITE-BLACK": ["f7f8fa", "141824", "56607a", "d3142a"], "BLUE": ["0d3bb0", "ffffff", "ffe27a", "49b6ff"], "RED": ["c00f24", "ffffff", "ffe27a", "ff7a5c"], "YELLOW": ["ffc91a", "10204a", "8a1220", "ffffff"], "ICE BLUE": ["c9ecff", "0a3a78", "145a9a", "ffffff"]}
const PICTURES := ["NONE", "PUCK", "STICKS", "CUP", "DOUGHNUT", "TOOTH", "STAR", "SNOWFLAKE", "FLAME", "BOLT", "HAT", "SOCK", "SKATE", "TROPHY"]
# every firm is made up
const FIRST := """ON ; PUCKY COLA / SO COLD IT CHECKS BACK ; ICE MACHINE ; RED ; CUP ; 7
ON ; FIVE HOLE DOUGHNUTS / STRAIGHT THROUGH THE MIDDLE ; ZOOM ; WHITE-ORANGE ; DOUGHNUT ; 6
ON ; SLAP THAT STICK! ; SLAPSHOT ; WHITE-BLUE ; STICKS ; 5
ON ; OLD GAP DENTAL / WE FIND YOUR TOOTH ; DROP ; WHITE-GREEN ; TOOTH ; 6
ON ; THIN ICE INSURANCE / COVERED. MOSTLY. ; CRACKED ICE ; ICE BLUE ; SNOWFLAKE ; 7
ON ; MULLET + SONS / SHORT IN FRONT. OVERTIME AT THE BACK. ; FLIP ; WHITE-PURPLE ; NONE ; 7
ON ; COLD FEET SOCKS / NEVER GET THEM AGAIN ; SNOW ; WHITE-BLUE ; SOCK ; 6
ON ; POWER PLAY BATTERIES / ONE MORE THAN THE OTHERS ; SCRAMBLE ; YELLOW ; BOLT ; 6
ON ; PUCK THAT PUCK! ; PUCK ; WHITE-RED ; PUCK ; 5
ON ; BISCUIT BROTHERS / IN THE BASKET SINCE 1921 ; ROLL ; WHITE-ORANGE ; NONE ; 6
ON ; HAT TRICK HATS / THROW ONE. BUY TWO. ; SPIN ; WHITE-BLACK ; HAT ; 6
ON ; GLOVES OFF MITTENS / YOU WILL WANT THEM LATER ; GATES ; BLUE ; FLAME ; 6
ON ; BENCH WARMER BLANKETS / SIT. STAY. SNUGGLE. ; BLINDS ; WHITE-PURPLE ; NONE ; 6
ON ; SHARP EDGES SKATE SHOP / WE CUT CORNERS ; SKATER ; WHITE-BLUE ; SKATE ; 7
ON ; TOP SHELF PANTRY / WHERE GRANDMA HIDES THE COOKIES ; STRIPES ; WHITE-GREEN ; TROPHY ; 7
ON ; ICING CAKES / TOO MUCH IS NEVER CALLED ; CHEQUER ; WHITE-RED ; NONE ; 6
ON ; MAKE SOME NOISE! ; WAVE ; YELLOW ; STAR ; 5
ON ; HAVE YOU SEEN MY TOOTH? / SECTION 12, ROW 4 ; TYPE ; WHITE-BLACK ; TOOTH ; 6
ON ; HOT CHOCOLATE AT GATE 4 - COLD HANDS AT EVERY SEAT - PLEASE DO NOT FEED THE REFEREE ; RUN ; WHITE-BLUE ; NONE ; 12
ON ; ZERO DEGREES FREEZERS / OUR OFFICE IS IN HERE ; SLIDE ; ICE BLUE ; SNOWFLAKE ; 6"""
const OWN := "user://boards.txt"
const MOST := 60 # as many texts as it takes
var ads := [] # dictionaries: on text small anim col pic sec
var hud: Control
var tune: Node
var big: FontFile
var small: FontFile
var box := SubViewport.new()
var rows := [] # ten painters
var turn := [] # for each of the four sections: which text, since when, how long
var look := [] # the material above, the one in the ice
var show_ := [] # what is shown to all for a while instead
var shown := -1.0
var clock := 0.0
var last := -1.0
var try_ := -1 # which text the editor has open
var try_t := 0.0
var dirty := false

# ---------------------------------------------------------------- the list
func clean(t: String, most := 90) -> String:
	var o := ""
	for c in t.to_upper().replace("Ä", "AE").replace("Ö", "OE").replace("Ü", "UE").replace("ß", "SS").replace("’", "'").replace("–", "-"): o += c if c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -.:!'+%<>,?&" else ""
	return o.replace("  ", " ").strip_edges().left(most)
func line(a: Dictionary) -> String: return "%s ; %s ; %s ; %s ; %s ; %d" % ["ON" if a.on else "OFF", a.text + (" / " + a.small if a.small != "" else ""), ANIMS[a.anim], a.col, a.pic, roundi(a.sec)]
func parse(l: String) -> Dictionary: # {} when it is not one
	var q := l.split(";"); if q.size() < 2: return {}
	for i in q.size(): q[i] = q[i].strip_edges()
	var w := q[1].split("/", true, 1); var a := {"on": q[0].to_upper() != "OFF", "text": clean(w[0]), "small": clean(w[1]) if w.size() > 1 else "", "anim": 0, "col": "WHITE-BLUE", "pic": "NONE", "sec": 6.0}
	if a.text == "" and a.small == "": return {}
	if q.size() > 2: a.anim = maxi(0, ANIMS.find(q[2].to_upper()))
	if q.size() > 3 and COLOURS.has(q[3].to_upper()): a.col = q[3].to_upper()
	if q.size() > 4 and PICTURES.has(q[4].to_upper()): a.pic = q[4].to_upper()
	if q.size() > 5 and q[5].is_valid_float(): a.sec = clampf(q[5].to_float(), 2.0, 30.0)
	return a
func take(lines: Array) -> int:
	var n := []; for l in lines: var a := parse(l); if not a.is_empty() and n.size() < MOST: n.append(a)
	if not n.is_empty(): ads = n; restart()
	return n.size()
func keep() -> bool:
	var f := FileAccess.open(OWN, FileAccess.WRITE); if f == null: return false
	for a in ads: f.store_line(line(a))
	f.close(); return true
func first() -> void: take(FIRST.split("\n"))
func live() -> Array:
	var o := []
	for i in ads.size(): if ads[i].on: o.append(i)
	return o
func restart() -> void: turn = []; shown = -1.0; show_ = []

# ---------------------------------------------------------------- the wall
class Row extends Control:
	var up: Node3D
	var now := {} # what it paints
	var t := 0.0
	var no := 0
	func _draw() -> void: up.paint(self, now, t, no)
func way(s: float) -> Array: # a point s metres on from the middle of the near side, and which way is in; to the right as seen from the ice
	var a := HALF.x; var b := HALF.y; var q := ROUND * PI / 2; var all := 4 * a + 4 * b + 4 * q; s = fposmod(s, all)
	for k in [[Vector2(0, 12.95), Vector2(-1, 0), a], [Vector2(-a, b), 90.0, q], [Vector2(-30.48, b), Vector2(0, -1), 2 * b], [Vector2(-a, -b), 180.0, q], [Vector2(-a, -12.95), Vector2(1, 0), 2 * a], [Vector2(a, -b), 270.0, q], [Vector2(30.48, -b), Vector2(0, 1), 2 * b], [Vector2(a, b), 0.0, q], [Vector2(a, 12.95), Vector2(-1, 0), a]]:
		if s <= k[2]:
			if k[1] is Vector2: var d: Vector2 = k[1]; return [k[0] + d * s, Vector2(-d.y, d.x)]
			var g := deg_to_rad(k[1]) + s / ROUND; var n := Vector2(cos(g), sin(g)); return [k[0] + n * ROUND, -n]
		s -= k[2]
	return [Vector2(0, 12.95), Vector2(0, -1)]
func all_round() -> float: return 4 * HALF.x + 4 * HALF.y + TAU * ROUND
func wall() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 272; var all := all_round(); var p := []
	for i in n + 1: var w := way(all * i / n); var at: Vector2 = w[0] + w[1] * 0.018; p.append([Vector3(at.x, 0, at.y), Vector3(w[1].x, 0, w[1].y), i * 8.0 / n + 0.5])
	for i in n:
		for q in [[0, 0], [0, 1], [1, 1], [0, 0], [1, 1], [1, 0]]: var a: Array = p[i + q[0]]; st.set_normal(a[1]); st.set_uv(Vector2(a[2], q[1])); st.add_vertex(a[0] + Vector3(0, 0.235 + 0.725 * q[1], 0))
	return st.commit()
func start(main: Node3D, h: Control) -> void:
	hud = h; tune = main.tune; big = h.big; small = h.small; box.size = Vector2i(int(WIDE), int(HIGH) * 10); box.disable_3d = true; box.transparent_bg = false; box.render_target_update_mode = SubViewport.UPDATE_ONCE; add_child(box)
	for i in 10: var c := Row.new(); c.up = self; c.no = i; c.position = Vector2(0, HIGH * i); c.size = Vector2(WIDE, HIGH); c.clip_contents = true; c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; box.add_child(c); rows.append(c)
	var mesh := wall()
	for under in [false, true]:
		var o := MeshInstance3D.new(); o.mesh = mesh; var m: ShaderMaterial = main.shader("led"); m.set_shader_parameter("tex", box.get_texture()); m.set_shader_parameter("below", under); if under: o.scale.y = -1.0; o.position.y = -0.004; o.layers = 2; m.render_priority = -3
		o.material_override = m; add_child(o); look.append(m)
	if ads.is_empty(): first()
func door(open: bool) -> void: for m in look: m.set_shader_parameter("door", open)

# ---------------------------------------------------------------- what comes when
func other(a: Dictionary) -> Dictionary: return {"text": a.text, "small": a.small, "anim": a.anim, "col": a.col, "pic": a.pic, "sec": a.sec, "fx": a.get("fx", ""), "many": a.get("many", false), "team": a.get("team", 0)}
# all sections together; each: text small anim col pic sec, fx: what goes on behind it, many: side by side as often as it fits
func tell(list: Array) -> void: show_ = list; shown = 0.0; turn = []
func goal(team: int, name_: String, nth: int, help: String, score: String, hat: bool) -> void:
	var c: String = ["BLUE", "RED"][team]; var fx: String = ["STRIPES", "FLAMES", "FIREWORKS", "CONFETTI", "PUCKS", "LAMPS"].pick_random(); var l := []
	l.append({"text": "GOAL!", "small": "", "anim": [3, 11, 5, 16].pick_random(), "col": c, "pic": "PUCK", "sec": 2.6, "fx": fx, "many": true, "team": team})
	if hat: l.append({"text": "HAT TRICK!", "small": "", "anim": 18, "col": "YELLOW", "pic": "HAT", "sec": 2.4, "fx": "CONFETTI", "many": true, "team": team})
	l.append({"text": name_, "small": "", "anim": [5, 8, 9, 18].pick_random(), "col": c, "pic": "STAR", "sec": 2.6, "fx": fx, "many": true, "team": team})
	l.append({"text": name_, "small": "%s GOAL TONIGHT" % (["1ST", "2ND", "3RD"][nth - 1] if nth < 4 else "%dTH" % nth) + ("   HELP: " + help if help != "" else ""), "anim": 0, "col": "WHITE-" + c, "pic": "STAR", "sec": 4.0, "fx": "SIDES", "team": team})
	l.append({"text": score, "small": "", "anim": [1, 13, 14].pick_random(), "col": "WHITE-" + c, "pic": "TROPHY", "sec": 3.0, "fx": "SIDES", "many": true, "team": team}); tell(l)
func say(t: String, s: String, col: String, sec := 4.0, anim := 1, pic := "NONE", many := true) -> void: tell([{"text": t, "small": s, "anim": anim, "col": col, "pic": pic, "sec": sec, "many": many, "fx": "SIDES"}])
func next(k: int) -> void:
	var c: Array = turn[k]; rows[k].now = rows[4 + k].now; rows[k].t = c[1] if c[0] != -9 else 9.0
	if shown >= 0.0: # everybody the same; one section a moment after the other
		c[0] = c[3]; c[3] += 1
		if c[0] < show_.size(): c[1] = 0.0; c[2] = show_[c[0]].sec; rows[4 + k].now = show_[c[0]]; return
		c[3] = -1
	var l := live(); if l.is_empty(): rows[4 + k].now = {}; c[1] = 0.0; c[2] = 3.0; return
	c[0] = posmod(c[4], l.size()); c[4] += 1; c[1] = 0.0; var a: Dictionary = other(ads[l[c[0]]]); rows[4 + k].now = a; c[2] = maxf(a.sec, LONG[a.anim] + 1.5)
func run(dt: float) -> void:
	visible = tune.v.led > 0.5; if not visible or box.get_parent() == null: glow(); return
	dt *= tune.v.ledspeed; clock += dt
	if turn.is_empty():
		var n := maxi(live().size(), 1); for k in 4: turn.append([-9, 0.0, -0.13 * k if shown < 0.0 else 0.12 * k, 0, clock_place(n, k)])
	for k in 4:
		var c: Array = turn[k]; c[1] += dt; if c[1] >= c[2]: next(k)
		rows[4 + k].t = c[1]; rows[k].t += dt
	if shown >= 0.0 and turn.all(func(c): return c[3] < 0): shown = -1.0
	try_t += dt
	if try_ >= 0 and try_ < ads.size():
		var a: Dictionary = other(ads[try_]); if rows[9].now.is_empty() or rows[9].now.hash() != a.hash(): if rows[9].now.get("anim", -1) != a.anim: try_t = 0.0
		if try_t > maxf(a.sec, LONG[a.anim] + 1.5): try_t = 0.0
		rows[9].now = a; rows[9].t = try_t
		rows[8].now = {}
	if clock - last < 0.030 and dt < 0.030: return # thirty pictures a second are enough
	last = clock; for i in 10: if i < 8 or try_ >= 0: rows[i].queue_redraw()
	box.render_target_update_mode = SubViewport.UPDATE_ONCE; var kinds := PackedInt32Array(); var ps := PackedFloat32Array()
	for k in 4: var p := part(rows[4 + k].now, rows[4 + k].t); kinds.append(p[0]); ps.append(p[1])
	for m in look: m.set_shader_parameter("kinds", kinds); m.set_shader_parameter("ps", ps); m.set_shader_parameter("power", tune.v.ledbright); m.set_shader_parameter("dots", tune.v.leddots)
	glow()
var place_ := 0
func clock_place(n: int, k: int) -> int:
	if k == 0: place_ += 1
	return place_ + k * maxi(1, n / 4)
func part(a: Dictionary, t: float) -> Array: return [0, 1.0] if a.is_empty() else [MASK[a.anim], clampf(t / LONG[a.anim], 0.0, 1.0)]
# their colour lies on the ice and in the fog before them
func glow() -> void:
	var c := Vector3.ZERO; if visible: for k in 4: var a: Dictionary = rows[4 + k].now; if not a.is_empty(): var g := Color(COLOURS[a.col][0]).lerp(Color(COLOURS[a.col][1]), 0.25).srgb_to_linear(); c += Vector3(g.r, g.g, g.b) * 0.25
	RenderingServer.global_shader_parameter_set("ledglow", Vector4(c.x, c.y, c.z, tune.v.ledlight * tune.v.ledbright if visible else 0.0))

# ---------------------------------------------------------------- painting a row
var laid := {} # where every letter stands
func lay(a: Dictionary) -> Dictionary:
	var key: String = a.text + "|" + a.small + "|" + a.pic + ("|M" if a.get("many", false) else "") + ("|R" if a.anim == 19 else ""); if laid.has(key): return laid[key]
	if laid.size() > 150: laid = {}
	var l := []; var x := 0.0; var pics := []; var many: bool = a.get("many", false); var pic := 58.0 if a.pic != "NONE" else 0.0; var wide := func(f: FontFile, t: String, px: int) -> float: return f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var w1: float = wide.call(big, a.text, 40) if a.text != "" else 0.0; var w2: float = wide.call(small, a.small, 29) if a.small != "" else 0.0; var one: float = pic + w1 + (36.0 if w1 > 0.0 and w2 > 0.0 else 0.0) + w2 + (pic if not many and w2 > 0.0 else 0.0)
	var room := WIDE - 150.0; var k := minf(1.0, room / maxf(one, 1.0)) if a.anim != 19 else 1.0; var n := clampi(int((WIDE + 40.0) / (one + 90.0)), 1, 9) if many else 1; var gap := WIDE / n
	for j in n:
		x = gap * (j + 0.5) - one * k * 0.5; if a.anim == 19 and not many: x = 0.0
		if pic > 0.0: pics.append(x + 24.0 * k); x += pic * k
		for part_ in [[a.text, big, 40, 1], [a.small, small, 29, 2]]:
			var t: String = part_[0]; if t == "": continue
			if part_[3] == 2 and w1 > 0.0: x += 36.0 * k
			var px := maxi(10, int(part_[2] * k)); var was := 0.0
			for i in t.length():
				var to: float = wide.call(part_[1], t.left(i + 1), px); if t[i] != " ": l.append([t[i], part_[1], px, x + (was + to) * 0.5, part_[3], to - was])
				was = to
			x += was
		if not many and w2 > 0.0 and pic > 0.0: pics.append(x + pic * k - 24.0 * k)
	laid[key] = {"l": l, "pics": pics, "k": k, "long": one * k, "n": n}; return laid[key]
func back_out(u: float) -> float: u = clampf(u, 0.0, 1.0); var c := 1.9; return 1.0 + (c + 1.0) * pow(u - 1.0, 3) + c * pow(u - 1.0, 2)
func drop(u: float) -> float: # falls and hops
	u = clampf(u, 0.0, 1.0); if u < 0.5: return 1.0 - 4.0 * u * u
	if u < 0.8: var q := (u - 0.65) / 0.15; return 0.16 * (1.0 - q * q)
	var q := (u - 0.9) / 0.1; return 0.04 * (1.0 - q * q)
func paint(c: Control, a: Dictionary, t: float, no: int) -> void:
	var z := Vector2(WIDE, HIGH)
	if a.is_empty(): c.draw_rect(Rect2(Vector2.ZERO, z), Color("f6f9ff")); return
	var cs := []; for q in COLOURS[a.col]: cs.append(Color(q))
	c.draw_rect(Rect2(Vector2.ZERO, z), cs[0]); behind(c, a, t, cs, no % 4); var y := lay(a); var l: Array = y.l; var n := l.size(); var an: int = a.anim; var sweep: float = clampf(t / LONG[an], 0.0, 1.0) * (WIDE + 160.0); var tail := -INF
	match an:
		2: tail = sweep - 150.0
		3: tail = sweep - 40.0
		4: tail = sweep - 120.0
	var shift := 0.0; if an == 19: var way_: float = y.long + WIDE; shift = WIDE - fposmod(maxf(0.0, t - 0.5) * 170.0 + 300.0, way_)
	for i in n:
		var q: Array = l[i]; var at := Vector2(q[3], 24.0); var s := Vector2.ONE; var turn_ := 0.0; var ch: String = q[0]; var col: Color = cs[q[4]]; var u: float = t - LONG[an] * 0.55 - i * (0.75 / maxf(n, 8)) # its own beginning
		match an:
			2, 3, 4: if t < LONG[an] and q[3] > tail: continue
			5: # each is shot in from the right
				if u < 0.0: continue
				var e := 1.0 - pow(1.0 - clampf(u / 0.28, 0.0, 1.0), 3); at.x += (1.0 - e) * 900.0; s = Vector2(1.0 + (1.0 - e) * 1.6, 1.0); if u > 0.28 and u < 0.6: at.x += sin((u - 0.28) * 40.0) * 5.0 * (0.6 - u) / 0.32
			6:
				u = t - 0.4 - i * minf(0.07, 1.8 / n); if u < 0.0: continue
			7:
				u = t - 0.35 - i * (1.1 / n); if u < 0.0: ch = "ABCDEFGHKLMNPRSTUVXYZ0123456789"[int(led_noise(i + floorf(t * 16.0) * 31.0) * 31.0) % 31]; col = col.lerp(cs[3], 0.55); if u < -0.8: continue
			8: if u < 0.0: continue
			9: if u < 0.0: continue
			10: at.y += sin(t * 5.0 - i * 0.42) * 5.5 * minf(1.0, t); s *= 0.92
			11: var e := clampf(u / 0.32, 0.0, 1.0); if u < 0.0: continue
			18: if u < 0.0: continue
		match an:
			8: s.y = maxf(0.04, absf(back_out(u / 0.35))) if u < 0.35 else 1.0; if u < 0.14: col = col.lerp(cs[3], 0.6)
			9: at.y -= drop(u / 0.8) * 52.0
			11: s = Vector2.ONE * (1.0 + 3.6 * pow(1.0 - clampf(u / 0.32, 0.0, 1.0), 2.0)); col.a = clampf(u / 0.2, 0.0, 1.0)
			18: turn_ = (1.0 - back_out(u / 0.55)) * PI * 1.5; s = Vector2.ONE * clampf(u / 0.30, 0.05, 1.0)
			19: at.x += shift; if at.x < -60.0 or at.x > WIDE + 60.0: continue
		c.draw_set_transform(at, turn_, s); c.draw_string(q[1], Vector2(-q[5] * 0.5, q[2] * 0.38), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, q[2], col)
	for i in y.pics.size():
		var x: float = y.pics[i] + (shift if an == 19 else 0.0); if tail > -INF and t < LONG[an] and x > tail: continue
		var p := back_out((t - 0.35 - i * 0.12) / 0.4) if tail == -INF else 1.0; if p > 0.02: c.draw_set_transform(Vector2(x, 24.0 + sin(t * 3.0 + i) * 1.6), 0.10 * sin(t * 2.2 + i * 2.0), Vector2.ONE * p * maxf(y.k, 0.7)); picture(c, a.pic, cs, t)
	c.draw_set_transform(Vector2.ZERO)
	if an == 6 and n > 0: var i := clampi(int((t - 0.4) / minf(0.07, 1.8 / n)), 0, n); if i < n or fmod(t, 0.7) < 0.35: var x: float = l[i][3] - l[i][5] * 0.5 if i < n else l[n - 1][3] + l[n - 1][5] * 0.5 + 6.0; c.draw_rect(Rect2(x, 8, 12, 32), cs[3])
	if t < LONG[an]:
		match an:
			2: machine(c, sweep - 150.0, cs)
			3: puck(c, Vector2(sweep - 24.0, 25.0), 17.0, t * 9.0); for i in 5: c.draw_rect(Rect2(sweep - 60.0 - i * 50.0, 12 + (i * 7) % 24, 44, 3), Color(cs[3], 0.8 - i * 0.14))
			4: skater(c, sweep - 60.0, t, cs[1], cs[3])
	if an == 15 or a.pic == "SNOWFLAKE" or an == 16:
		for i in 26: var s := led_noise(i * 7.1); var yy := fposmod(s * 60.0 + t * (9.0 + 9.0 * s), 56.0) - 4.0; var x := led_noise(i * 3.7 + 1.0) * WIDE + sin(t + i) * 7.0; c.draw_rect(Rect2(x, yy, 3, 3), cs[3].lerp(Color("8cc8ff"), 0.6))
func led_noise(x: float) -> float: return fposmod(sin(x * 12.9898) * 43758.5453, 1.0)
# what moves behind the letters
func behind(c: Control, a: Dictionary, t: float, cs: Array, sec: int) -> void:
	var fx: String = a.get("fx", ""); var g := WIDE * sec # the same thing goes on from section to section
	match fx:
		"STRIPES": for i in 18: var x := fposmod(i * 78.0 + t * 210.0, 18 * 78.0) - 70.0; c.draw_colored_polygon(PackedVector2Array([Vector2(x + 22, 0), Vector2(x + 60, 0), Vector2(x + 38, 48), Vector2(x, 48)]), cs[0].darkened(0.24))
		"FLAMES":
			for i in 84: var x := i * 16.0; var h := 13.0 + 13.0 * sin(i * 0.9 + t * 9.0) * sin(i * 0.37 - t * 5.0) + 9.0 * led_noise(i + floorf(t * 14.0) * 3.0); c.draw_rect(Rect2(x, 48 - h, 16, h), Color("ff5a00")); c.draw_rect(Rect2(x, 48 - h * 0.55, 16, h * 0.55), Color("ffc400"))
		"FIREWORKS":
			for i in 9:
				var life := fposmod(t * 0.9 + led_noise(i * 5.0), 1.0); var k := floorf(t * 0.9 + led_noise(i * 5.0)); var o := Vector2(led_noise(i * 3.0 + k * 7.0) * WIDE, 14 + 20 * led_noise(i + k * 3.0)); var col: Color = [Color("ffe27a"), Color.WHITE, cs[3], Color("ffb000")][i % 4]
				for j in 14: var d := Vector2.from_angle(j * TAU / 14 + i) * 62.0 * (1.0 - pow(1.0 - life, 2.5)); var q := Vector2(3, 3) * (1.6 - life); c.draw_rect(Rect2(o + d * Vector2(1.25, 0.6) + Vector2(0, 9 * life * life) - q / 2, q), Color(col, 1.0 - life))
		"CONFETTI": for i in 90: var s := led_noise(i * 7.1); var y := fposmod(s * 60.0 + t * (22.0 + 24.0 * s), 58.0) - 5.0; var x := led_noise(i * 3.7) * WIDE + sin(t * 2.0 + i) * 9.0; c.draw_rect(Rect2(x, y, 7, 2.0 + 4.0 * absf(sin(t * 5.0 + i))), [Color("ffd21a"), Color.WHITE, Color("49b6ff"), Color("ff5a6e"), Color("57d98a")][i % 5])
		"PUCKS": # they race round the whole rink
			for i in 7: var x := fposmod(i * WIDE * 4.0 / 7.0 + t * (1500.0 + 90.0 * (i % 3)), WIDE * 4.0) - g; for j in 7: c.draw_rect(Rect2(x - 30.0 - j * 24.0, 8 + (i * 13) % 26, 22, 6), Color(cs[3], 0.75 - j * 0.1)); if j == 0: puck(c, Vector2(x, 11 + (i * 13) % 26), 13.0, t * 9.0 + i)
		"LAMPS":
			for i in 7: var x := (i + 0.5) * WIDE / 7.0; var s := pow(maxf(0.0, cos(t * 6.4 + i * 0.4)), 3.0); for j in 6: var w := 150.0 * (1.0 - j / 6.0); c.draw_rect(Rect2(x - w / 2, 0, w, 48), Color(Color("ff7a5c") if a.team == 1 else Color("49b6ff"), 0.13 * s + 0.02))
		_: # arrows that run towards the middle from both ends
			for e in 2: for i in 4: var u := fposmod(t * 0.7 - i * 0.25 if e == 0 else t * 0.7 - i * 0.25, 1.0); var x := (10.0 + i * 15.0) if e == 0 else WIDE - 10.0 - i * 15.0; var d := 1.0 if e == 0 else -1.0; var col := Color(cs[3], 0.35 + 0.65 * pow(1.0 - u, 2.0)); c.draw_colored_polygon(PackedVector2Array([Vector2(x, 6), Vector2(x + 7 * d, 6), Vector2(x + 18 * d, 24), Vector2(x + 7 * d, 42), Vector2(x, 42), Vector2(x + 11 * d, 24)]), col)
	if fx == "SIDES": c.draw_rect(Rect2(0, 0, WIDE, 3), cs[1]); c.draw_rect(Rect2(0, 45, WIDE, 3), cs[1])
func puck(c: Control, at: Vector2, r: float, a: float) -> void:
	c.draw_set_transform(at, 0.0, Vector2(1.0, 0.45)); c.draw_circle(Vector2(0, 14), r, Color("05070c")); c.draw_rect(Rect2(-r, 0, r * 2, 14), Color("05070c")); c.draw_circle(Vector2.ZERO, r, Color("262c3a")); c.draw_arc(Vector2.ZERO, r * 0.62, a, a + 4.6, 14, Color("5d6880"), 2.5); c.draw_set_transform(Vector2.ZERO)
func machine(c: Control, x: float, cs: Array) -> void: # the front is on the right
	var n := Color("141c34"); c.draw_rect(Rect2(x + 12, 14, 84, 22), Color("1c4fb8")); c.draw_rect(Rect2(x + 12, 28, 84, 4), Color("ffd21a")); c.draw_rect(Rect2(x + 96, 20, 34, 16), Color("d3142a")); c.draw_rect(Rect2(x + 26, 4, 5, 10), n); c.draw_circle(Vector2(x + 28, 5), 5, Color("f1c39a")); c.draw_rect(Rect2(x + 20, 9, 17, 9), Color("d3142a")); c.draw_line(Vector2(x + 38, 14), Vector2(x + 48, 6), n, 3); c.draw_rect(Rect2(x - 4, 34, 22, 8), n)
	for q in [34, 112]: c.draw_circle(Vector2(x + q, 38), 9, n); c.draw_circle(Vector2(x + q, 38), 4, Color("aab4c8"))
	for i in 6: c.draw_rect(Rect2(x - 12 - i * 13, 44 - (i * 5) % 9, 6, 3), Color("7cc4ff"))
func skater(c: Control, x: float, t: float, shirt: Color, mark: Color) -> void:
	var s := sin(t * 11.0); var n := Color("141c34"); var hip := Vector2(x, 27)
	for k in [s, -s]: var knee := hip + Vector2(6 + 7 * k, 8); var foot := knee + Vector2(-9 + 9 * k, 9); c.draw_line(hip, knee, n, 7); c.draw_line(knee, foot, shirt.darkened(0.2), 6); c.draw_line(foot + Vector2(-6, 2), foot + Vector2(8, 2), n, 3)
	c.draw_line(hip, hip + Vector2(13, -13), shirt, 13); c.draw_line(hip + Vector2(3, -6), hip + Vector2(9, -1), mark, 3); c.draw_circle(hip + Vector2(20, -19), 6.5, shirt.lightened(0.15)); c.draw_rect(Rect2(hip + Vector2(21, -19), Vector2(5, 5)), Color("f1c39a"))
	var h := hip + Vector2(24, -4 + 2 * s); c.draw_line(hip + Vector2(11, -11), h, shirt.lightened(0.1), 6); c.draw_line(h - Vector2(8, 8), h + Vector2(24, 21), Color("7a4a22"), 3); c.draw_line(h + Vector2(24, 21), h + Vector2(35, 21), n, 4); c.draw_rect(Rect2(h + Vector2(36, 19), Vector2(9, 4)), n)
func picture(c: Control, n: String, cs: Array, t: float) -> void: # about 40 lamps high round the middle
	var a: Color = cs[1]; var b: Color = cs[3]; var k := Color("141c34"); var poly := func(p: Array, col: Color): c.draw_colored_polygon(points(p), col)
	match n:
		"PUCK": c.draw_circle(Vector2(0, 4), 17, k); c.draw_circle(Vector2(0, -2), 17, Color("2c3446")); c.draw_arc(Vector2(0, -2), 11, 0, TAU, 24, Color("7c88a4"), 2.5)
		"STICKS": for s in [-1.0, 1.0]: c.draw_line(Vector2(-14 * s, -19), Vector2(11 * s, 15), Color("b0702c"), 5); c.draw_line(Vector2(10 * s, 16), Vector2(21 * s, 16), k, 7)
		"CUP": poly.call([-13, -10, 13, -10, 9, 20, -9, 20], Color.WHITE); poly.call([-12, -3, 12, -3, 10, 12, -10, 12], Color("d3142a")); c.draw_rect(Rect2(-15, -14, 30, 5), k); c.draw_line(Vector2(3, -14), Vector2(9, -23), Color("ffd21a"), 4); for i in 3: c.draw_circle(Vector2(-6 + i * 6, 8 - fposmod(t * 14 + i * 5, 12)), 1.7, Color.WHITE)
		"DOUGHNUT": c.draw_circle(Vector2.ZERO, 19, Color("c07a35")); c.draw_circle(Vector2(0, -1), 16, Color("ff7fb0")); c.draw_circle(Vector2.ZERO, 6, cs[0]); for i in 9: var d := Vector2.from_angle(i * 2.4) * (9.0 + i % 3 * 2.0); c.draw_line(d, d + Vector2.from_angle(i * 1.7) * 4, [Color("fff36b"), Color.WHITE, Color("49b6ff")][i % 3], 2.5)
		"TOOTH": poly.call([-14, -16, -5, -19, 0, -16, 5, -19, 14, -16, 15, -3, 10, 19, 5, 19, 1, 6, -1, 6, -5, 19, -10, 19, -15, -3], k); poly.call([-11, -13, -5, -16, 0, -13, 5, -16, 11, -13, 12, -4, 8, 14, 6, 14, 2, 3, -2, 3, -6, 14, -8, 14, -12, -4], Color.WHITE)
		"STAR":
			var p := []
			for i in 10: var d := Vector2.from_angle(-PI / 2 + i * PI / 5) * (21.0 if i % 2 == 0 else 9.0); p.append(d.x); p.append(d.y)
			poly.call(p, Color("ffc400") if cs[0].get_luminance() < 0.75 or a.b > a.r else b)
		"SNOWFLAKE": for i in 6: var d := Vector2.from_angle(i * PI / 3 + PI / 6); c.draw_line(Vector2.ZERO, d * 19, a, 3.5); for s in [-1.0, 1.0]: c.draw_line(d * 11, d * 11 + d.rotated(0.9 * s) * 7, a, 3)
		"FLAME": var w := 2.0 * sin(t * 9.0); poly.call([-13, 8, -11, -4, -5 + w, -10, 0 + w, -22, 6, -9, 12, -3, 13, 8, 7, 19, -7, 19], Color("ff5a00")); poly.call([-7, 10, -3, 0, w * 0.6, -8, 5, 2, 7, 10, 4, 18, -4, 18], Color("ffd21a"))
		"BOLT": poly.call([4, -22, -13, 4, -2, 4, -6, 22, 13, -6, 2, -6], a if fmod(t, 1.3) > 0.12 else b)
		"HAT": poly.call([-13, 8, -11, -17, 11, -17, 13, 8], k); c.draw_rect(Rect2(-12, 0, 24, 6), b); c.draw_rect(Rect2(-21, 8, 42, 6), k)
		"SOCK": poly.call([-8, -20, 7, -20, 7, 5, 18, 12, 17, 20, -2, 20, -8, 12], a); c.draw_rect(Rect2(-8, -14, 15, 4), b); c.draw_rect(Rect2(-8, -6, 15, 4), b)
		"SKATE": poly.call([-13, -20, 1, -20, 3, -4, 16, 0, 17, 9, -13, 9], a); c.draw_line(Vector2(-15, 16), Vector2(20, 16), k, 4); for x in [-9, 11]: c.draw_line(Vector2(x, 9), Vector2(x, 16), k, 3); for i in 3: c.draw_line(Vector2(-3, -15 + i * 5), Vector2(4, -13 + i * 5), Color.WHITE, 2)
		"TROPHY": var g := Color("e0a010"); poly.call([-12, -20, 12, -20, 9, -4, 3, 3, -3, 3, -9, -4], g); c.draw_rect(Rect2(-3, 3, 6, 8), g); c.draw_rect(Rect2(-10, 11, 20, 8), k); c.draw_arc(Vector2(-12, -13), 6, PI / 2, PI * 1.5, 10, g, 3); c.draw_arc(Vector2(12, -13), 6, -PI / 2, PI / 2, 10, g, 3)
func points(p: Array) -> PackedVector2Array:
	var q := PackedVector2Array(); for i in range(0, p.size(), 2): q.append(Vector2(p[i], p[i + 1]))
	return q
