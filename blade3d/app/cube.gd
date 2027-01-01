extends Node3D
# The jumbotron over the middle of the ice: four screens, a ring of light above and one below them, and a fifth screen that
# looks straight down. Once more upside down below the ice, which is where one sees it most of the time.
const LOW := 13.0 # the cameras of the game fly under it
const DEEP_ := 6.0 # in the ice it hangs less deep than it ought to: so the camera of the game sees it round the middle
const SIDE := 4.3
const CUT := 0.9
const SHOW := 7.0
var main: Node3D
var hall: MeshInstance3D
var deep: MeshInstance3D
var skins := []
var papers := [] # the four screens, the ring, the one below
var ports := []
var told := ["", "", ""]
var show_t := 0.0
var show_s := 0
var who := ""
var nth := ""
var score_ := ""
var hat := false
var t := 0.0
var tick := 0
var v_ := PackedVector3Array()
var n_ := PackedVector3Array()
var u_ := PackedVector2Array()
var c_ := PackedColorArray()
var i_ := PackedInt32Array()

func outline(r: float, cut: float) -> Array: return [Vector2(-r + cut, -r), Vector2(r - cut, -r), Vector2(r, -r + cut), Vector2(r, r - cut), Vector2(r - cut, r), Vector2(-r + cut, r), Vector2(-r, r - cut), Vector2(-r, -r + cut)]
# kind: 0 plain, 1 screens, 2 ring, 3 the one below, 4 a line of white light
func quad(p: Array, kind: int, c := Color("18203a"), uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]) -> void:
	var n: Vector3 = (p[1] - p[0]).cross(p[2] - p[0]).normalized(); var k := v_.size()
	for i in 4: v_.append(p[i]); n_.append(n); u_.append(uv[i]); c_.append(Color(c.r, c.g, c.b, kind / 8.0))
	i_.append_array([k, k + 2, k + 1, k, k + 3, k + 2])
func wall_(a: Array, b: Array, y0: float, y1: float, kind: int, c := Color("18203a"), only := [0, 1, 2, 3, 4, 5, 6, 7], run := false) -> void:
	for i in only:
		var j: int = (i + 1) % 8; var u0: float = i / 8.0; var u1: float = (i + 1) / 8.0
		quad([Vector3(a[j].x, y0, a[j].y), Vector3(a[i].x, y0, a[i].y), Vector3(b[i].x, y1, b[i].y), Vector3(b[j].x, y1, b[j].y)], kind, c, [Vector2(1.0 - u1, 1), Vector2(1.0 - u0, 1), Vector2(1.0 - u0, 0), Vector2(1.0 - u1, 0)] if run else [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)])
func lid(a: Array, y: float, up: bool, c := Color("18203a")) -> void:
	for k in [[0, 1, 2, 3], [0, 3, 4, 7], [7, 4, 5, 6]]: var p: Array = k.map(func(i): return Vector3(a[i].x, y, a[i].y)); if up: p.reverse(); quad(p, 0, c)
func inner(a: Vector3, b: Vector3, c: Vector3, d: Vector3, side: float, end: float, out: float) -> Array: # a frame stays round a screen
	var m := (a + b + c + d) * 0.25; var n := (b - a).cross(c - a).normalized(); return [a, b, c, d].map(func(p): var x: Vector3 = p - m; var h := (b - a).normalized(); var w := (d - a).normalized(); return m + h * x.dot(h) * side + w * x.dot(w) * end + n * out)
func rope(a: Vector3, b: Vector3, r: float, c: Color) -> void:
	var d := (b - a).normalized(); var s := d.cross(Vector3.RIGHT if absf(d.x) < 0.9 else Vector3.UP).normalized() * r; var w := s.cross(d).normalized() * r; var k := [s, w, -s, -w]
	for i in 4: var p: Vector3 = k[i]; var q: Vector3 = k[(i + 1) % 4]; quad([a + q, a + p, b + p, b + q], 0, c)
func build() -> ArrayMesh:
	var S := Color("1b2442"); var D := Color("0d1428"); var W := Color("dfe6f2"); var B := Color("1c50b4"); var o := outline(SIDE, CUT); var w := outline(SIDE + 0.38, CUT + 0.10)
	# below: the screen that looks down, in a white frame
	var q := outline(3.75, 0.9); wall_(outline(3.55, 0.85), q, LOW - 0.10, LOW + 0.12, 4); lid(q, LOW + 0.02, false, W); var e := 3.05
	quad([Vector3(-e, LOW, -e), Vector3(e, LOW, -e), Vector3(e, LOW, e), Vector3(-e, LOW, e)], 3, S, [Vector2(0, 1), Vector2(0, 0), Vector2(1, 0), Vector2(1, 1)]) # so that it reads the right way round in the ice
	# the lower ring
	var r0 := outline(3.95, 0.95); var r1 := outline(4.15, 0.98); lid(r0, LOW + 0.14, false, D); wall_(r0, r1, LOW + 0.14, LOW + 0.86, 2, S, [0, 1, 2, 3, 4, 5, 6, 7], true); lid(r1, LOW + 0.86, true, D); wall_(outline(3.7, 0.9), outline(3.7, 0.9), LOW + 0.86, LOW + 1.06, 0, D)
	# the four screens lean out at the top, so that one looks straight at them
	var y0 := LOW + 1.06; var y1 := LOW + 5.06; lid(o, y0, false, D); wall_(o, w, y0, y1, 0, W); lid(w, y1, true, D)
	for i in [0, 2, 4, 6]: var j: int = (i + 1) % 8; quad(inner(Vector3(o[j].x, y0, o[j].y), Vector3(o[i].x, y0, o[i].y), Vector3(w[i].x, y1, w[i].y), Vector3(w[j].x, y1, w[j].y), 0.965, 0.945, 0.03), 1)
	for i in [1, 3, 5, 7]: var j: int = (i + 1) % 8; var f := [Vector3(o[j].x, y0, o[j].y), Vector3(o[i].x, y0, o[i].y), Vector3(w[i].x, y1, w[i].y), Vector3(w[j].x, y1, w[j].y)]; quad(inner(f[0], f[1], f[2], f[3], 0.62, 0.92, 0.02), 0, B); quad(inner(f[0], f[1], f[2], f[3], 0.16, 0.86, 0.04), 4)
	# the upper ring, and what it hangs from
	var h0 := outline(4.75, 1.10); var h1 := outline(4.95, 1.14); var y2 := y1 + 0.16; wall_(outline(4.0, 1.0), outline(4.0, 1.0), y1, y2, 0, D); lid(h0, y2, false, D); wall_(h0, h1, y2, y2 + 0.95, 2, S, [0, 1, 2, 3, 4, 5, 6, 7], true); wall_(h1, h1, y2 + 0.95, y2 + 1.03, 4); lid(h1, y2 + 1.03, true, D)
	for a in [-1.0, 1.0]: for b in [-1.0, 1.0]: rope(Vector3(a * 3.2, y2 + 1.0, b * 3.2), Vector3(a * 3.8, 22.7, b * 3.8), 0.045, Color("59647c")); rope(Vector3(a * 1.2, y2 + 1.0, b * 1.2), Vector3(a * 3.0, 22.7, b * 0.6), 0.03, Color("59647c"))
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v_; a[Mesh.ARRAY_NORMAL] = n_; a[Mesh.ARRAY_TEX_UV] = u_; a[Mesh.ARRAY_COLOR] = c_; a[Mesh.ARRAY_INDEX] = i_; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
func _ready() -> void:
	var m := build(); var what := ["paint_wall", "paint_ring", "paint_floor"]
	for i in 3:
		var s := SubViewport.new(); s.size = [Vector2i(768, 448), Vector2i(1536, 64), Vector2i(512, 512)][i]; s.disable_3d = true; s.render_target_update_mode = SubViewport.UPDATE_ONCE; s.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR; add_child(s); var p := Control.new(); p.size = s.size; p.draw.connect(Callable(self, what[i]).bind(p)); s.add_child(p); ports.append(s); papers.append(p)
	for below in [false, true]:
		var k := ShaderMaterial.new(); k.shader = load("res://cube.gdshader"); k.set_shader_parameter("below", below); for i in 3: k.set_shader_parameter(["wall", "ring", "floor_"][i], ports[i].get_texture())
		if below: k.render_priority = -3
		skins.append(k); var o := MeshInstance3D.new(); o.mesh = m; o.material_override = k; add_child(o)
		if below: o.scale.y = -1.0; o.position.y = LOW - DEEP_; o.layers = 2; deep = o
		else: hall = o
func goal(side_: int, name_: String, n: int, score: String, hat_: bool) -> void: show_t = SHOW; show_s = side_; who = name_; nth = "" if n < 2 else "HIS %d%s" % [n, ["ND", "RD"][n - 2] if n < 4 else "TH"]; score_ = score; hat = hat_

func _process(dt: float) -> void:
	var play: Node = main.play; if play == null or play.r == null or not visible: return
	if not play.paused: show_t = maxf(show_t - dt, 0.0); t += dt
	# never between a camera and the play, nor a camera inside it
	var c: Vector3 = main.cam.position; hall.visible = not (absf(c.x) < 6.6 and absf(c.z) < 6.6 and c.y > LOW - 0.7) and not (c.y > LOW - 0.2 and not main.looking and AABB(Vector3(-5, LOW - 0.2, -5), Vector3(10, 7, 10)).intersects_segment(c, play.r.puck().origin) != null)
	tick += 1; if tick % 4 != 0: return # fifteen pictures a second are plenty
	var r: Object = play.r; var s := "%d %d %d" % [r.score(0), r.score(1), r.period()]; var g := str(int(show_t * 12.0)) if show_t > 0.0 else ""; var still: bool = r.paused() and r.stage() == 0
	var now := [s + str(int(ceilf(r.clock())) if r.clock() >= 10.0 else int(r.clock() * 10.0)) + g + str(still) + (str(int(t * 8.0)) if still and loud() else "") + str(r.serving()), s + ("g%d" % show_s if g != "" else ""), s + g]
	for i in 3: if now[i] != told[i]: told[i] = now[i]; papers[i].queue_redraw(); ports[i].render_target_update_mode = SubViewport.UPDATE_ONCE
	for k in skins: k.set_shader_parameter("run", fposmod(t * (0.16 if show_t > 0.0 else 0.022), 1.0))
func loud() -> bool: return fmod(t, 24.0) > 15.0

const SIDES := [Color("1550d8"), Color("d01c30")]
const DEEP := [Color("0b2f8c"), Color("8a0f1e")]
const GOLD := Color("ffc81e")
func say(p: Control, s: String, at: Vector2, px: float, c: Color, most := 9999.0) -> void:
	var hud: Control = main.play.hud; var f: FontFile = hud.big if px > 44.0 else hud.small; var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px)).x; if w > most: px *= most / w; w = most
	p.draw_string(f, at - Vector2(w * 0.5, -px * 0.38), s, HORIZONTAL_ALIGNMENT_LEFT, -1, int(px), c)
func crest(p: Control, side_: int, at: Vector2, d: float) -> void: p.draw_circle(at, d * 0.56, Color.WHITE); p.draw_texture_rect_region(main.play.hud.crests, Rect2(at.x - d / 2, at.y - d / 2, d, d), Rect2(side_ * 512 + 18, 18, 476, 476))
# slanting bands that run while there is something to cheer about
func bands(p: Control, a: Color, b: Color, slide: float, step: float) -> void:
	var z := p.size; p.draw_rect(Rect2(Vector2.ZERO, z), a); var x := -z.y - step * 2.0 + fposmod(slide, step * 2.0)
	while x < z.x: p.draw_colored_polygon(PackedVector2Array([Vector2(x + z.y, 0), Vector2(x + z.y + step, 0), Vector2(x + step, z.y), Vector2(x, z.y)]), b); x += step * 2.0
func paint_wall(p: Control) -> void:
	var r: Object = main.play.r; if r == null: return
	var hud: Control = main.play.hud; var z := p.size; var mid := z.x / 2
	if show_t > 0.0:
		var k := SHOW - show_t; bands(p, SIDES[show_s], DEEP[show_s], k * 260.0, 64.0)
		if k < 2.6: say(p, "HAT TRICK!" if hat else "GOAL!", z / 2, lerpf(90.0, 250.0, minf(k * 3.0, 1.0)) * (1.0 + 0.05 * sin(k * 18.0)), Color.WHITE if int(k * 7.0) % 2 == 0 else GOLD, z.x * 0.94); return
		crest(p, show_s, Vector2(mid, 130), 200); p.draw_rect(Rect2(0, 250, z.x, 104), Color.WHITE); say(p, who, Vector2(mid, 302), 84, DEEP[show_s], z.x * 0.92); say(p, nth if nth != "" and int(k * 1.2) % 2 == 0 else score_, Vector2(mid, 398), 62, GOLD, z.x * 0.9); return
	if r.paused() and r.stage() == 0 and loud():
		p.draw_rect(Rect2(Vector2.ZERO, z), Color("f2f6fc")); say(p, "MAKE SOME", Vector2(mid, 96), 104, SIDES[0]); say(p, "NOISE!", Vector2(mid, 214), 130, SIDES[1])
		for i in 24: var h := 30.0 + 105.0 * absf(sin(t * 5.0 + i * 1.7) * cos(t * 3.1 + i * 0.6)); p.draw_rect(Rect2(i * 32 + 5, z.y - h, 22, h), SIDES[0].lerp(SIDES[1], i / 23.0))
		return
	# the score: each side in its colour, the clock between them on white
	for q in 2:
		var x := z.x * (0.175 if q == 0 else 0.825); p.draw_rect(Rect2(z.x * 0.65 * q, 0, z.x * 0.35, z.y), SIDES[q]); p.draw_rect(Rect2(z.x * 0.65 * q, z.y - 84, z.x * 0.35, 84), DEEP[q]); crest(p, q, Vector2(x, 88), 132); say(p, str(r.score(q)), Vector2(x, 262), 220, Color.WHITE); say(p, ["BLUE", "RED"][q], Vector2(x, z.y - 42), 62, GOLD)
	p.draw_rect(Rect2(z.x * 0.35, 0, z.x * 0.30, z.y), Color("f2f6fc")); var c: float = r.clock(); var navy := Color("0c1a44")
	say(p, ["", "1ST", "2ND", "3RD", "OT"][clampi(r.period(), 1, 4)], Vector2(mid, 74), 76, navy); if c >= 0.0: say(p, hud.clock_text() if c >= 10.0 else "%.1f" % c, Vector2(mid, 190), 100, SIDES[1] if c < 60.0 else navy, z.x * 0.27)
	say(p, "SHOTS", Vector2(mid, 312), 40, Color("5a6a8c")); var n: PackedInt32Array = r.stats(0); var o: PackedInt32Array = r.stats(1); say(p, "%d - %d" % [n[0], o[0]], Vector2(mid, 366), 66, navy)
func paint_ring(p: Control) -> void:
	var r: Object = main.play.r; if r == null: return
	var z := p.size
	if show_t > 0.0: p.draw_rect(Rect2(Vector2.ZERO, z), SIDES[show_s]); for i in 6: say(p, "GOAL!", Vector2(z.x * (i + 0.5) / 6, 33), 62, Color.WHITE if i % 2 == 0 else GOLD)
	else:
		p.draw_rect(Rect2(Vector2.ZERO, z), Color("f2f6fc")); for i in 2: var x := z.x * (0.25 + 0.5 * i); say(p, "BLUE %d" % r.score(0), Vector2(x - 210, 33), 56, SIDES[0]); say(p, "RED %d" % r.score(1), Vector2(x + 200, 33), 56, SIDES[1]); p.draw_rect(Rect2(x - 46, 12, 92, 40), Color("0c1a44")); say(p, ["", "1ST", "2ND", "3RD", "OT"][clampi(r.period(), 1, 4)], Vector2(x, 33), 36, Color.WHITE)
func paint_floor(p: Control) -> void:
	var r: Object = main.play.r; if r == null: return
	var z := p.size; var m := z / 2
	if show_t > 0.0: var k := SHOW - show_t; bands(p, SIDES[show_s], DEEP[show_s], k * 200.0, 64.0); say(p, "GOAL!", Vector2(m.x, 150), 150, GOLD if int(k * 6.0) % 2 == 0 else Color.WHITE); crest(p, show_s, Vector2(m.x, 350), 230); return
	for q in 2: p.draw_rect(Rect2(m.x * q, 0, m.x, z.y), SIDES[q]); crest(p, q, Vector2(m.x * (0.5 + q), 120), 150); say(p, str(r.score(q)), Vector2(m.x * (0.5 + q), 350), 290, Color.WHITE)
	p.draw_rect(Rect2(m.x - 7, 0, 14, z.y), Color("f2f6fc"))
