extends Node
# Everything that can be tried out in the debug mode: camera, lens, ice, skate lines, light. As text it can leave the
# tablet and come back; a file res://tuning.txt is the standard of the game, user://tuning.txt what was saved here.
# name: [page, label, least, most, standard, step]
const LIST := {
	"high": ["CAMERA", "HEIGHT", -11.0, 12.0, 0.0, 0.1], "far": ["CAMERA", "DISTANCE", 0.25, 2.5, 1.0, 0.01], "turn": ["CAMERA", "ANGLE ROUND THE PLAY", -180.0, 180.0, 0.0, 1.0], "tilt": ["CAMERA", "LOOK UP AND DOWN", -25.0, 25.0, 0.0, 0.5], "zoom": ["CAMERA", "ZOOM", 0.4, 3.0, 1.0, 0.01], "persp": ["CAMERA", "PERSPECTIVE", 0.35, 2.4, 1.0, 0.01], "ahead": ["CAMERA", "LOOKS AHEAD", 0.0, 3.0, 1.0, 0.05], "quick": ["CAMERA", "FOLLOWS HOW FAST", 0.2, 4.0, 1.0, 0.05],
	"dof": ["LENS", "DEPTH OF FIELD", 0.0, 1.0, 0.0, 0.01], "focus": ["LENS", "FOCUS NEARER - FURTHER", -15.0, 25.0, 0.0, 0.25], "sharp": ["LENS", "SHARP ZONE IN METRES", 0.5, 25.0, 6.0, 0.25], "edge": ["LENS", "DARK EDGES", 0.0, 1.0, 0.0, 0.01], "colour": ["LENS", "COLOUR", 0.0, 2.0, 1.0, 0.01], "contrast": ["LENS", "CONTRAST", 0.6, 1.5, 1.0, 0.01], "shake": ["LENS", "SHAKE ON HARD HITS", 0.0, 3.0, 1.0, 0.05],
	"mirror": ["ICE", "REFLECTION", 0.0, 3.0, 1.0, 0.02], "low": ["ICE", "REFLECTION SEEN FROM LOW", 0.0, 2.0, 1.0, 0.02], "sheen": ["ICE", "LAMPS IN THE ICE", 0.0, 3.0, 1.0, 0.02], "scratch": ["ICE", "ROUGHNESS", 0.0, 4.0, 1.0, 0.02], "wet": ["ICE", "WET ICE", 0.0, 1.0, 0.0, 0.01], "shadow": ["ICE", "SHADOWS", 0.0, 2.0, 1.0, 0.02], "bright": ["ICE", "BRIGHTNESS OF THE ICE", 0.6, 1.3, 1.0, 0.01], "only": ["ICE", "SHOW ONLY THE REFLECTION", 0.0, 1.0, 0.0, 1.0], "cuts": ["ICE", "HOW CLEARLY WEAR SHOWS", 0.0, 2.0, 1.0, 0.02], "cube": ["ICE", "JUMBOTRON IN THE ICE", 0.0, 2.0, 1.0, 0.02],
	"lines": ["LINES", "SKATE LINES", 0.0, 2.0, 1.0, 0.02], "wide": ["LINES", "WIDTH", 0.3, 3.0, 1.0, 0.02], "long": ["LINES", "HOW MANY STAY", 0.0, 1.0, 1.0, 0.01], "dark": ["LINES", "WHITE - DARK", 0.0, 1.0, 0.5, 0.01], "snow": ["LINES", "SNOW WHEN THEY STOP", 0.0, 2.0, 1.0, 0.05],
	"bounce": ["PUCK", "HOW HIGH IT BOUNCES", 0.0, 2.0, 1.0, 0.02], "wild": ["PUCK", "HOW WILD IT IS", 0.0, 2.0, 1.0, 0.02], "rebound": ["PUCK", "REBOUNDS OFF THE GOALKEEPER", 0.0, 2.0, 1.0, 0.02],
	"fog": ["FOG", "ICY FOG", 0.0, 1.0, 0.0, 1.0], "fogthick": ["FOG", "HOW THICK", 0.0, 3.0, 1.0, 0.02], "foghigh": ["FOG", "HOW HIGH, IN METRES", 0.2, 4.0, 1.0, 0.05], "fogpatch": ["FOG", "EVEN - IN SWATHES", 0.0, 1.0, 0.7, 0.01], "fogdrift": ["FOG", "HOW FAST IT DRIFTS", 0.0, 4.0, 1.0, 0.05], "foglight": ["FOG", "HOW MUCH LIGHT IT CATCHES", 0.0, 3.0, 1.0, 0.02], "fogcold": ["FOG", "WHITE - BLUE", 0.0, 1.0, 0.4, 0.01], "fogfine": ["FOG", "FINENESS, FEWER IS FASTER", 4.0, 24.0, 12.0, 1.0],
	"doll": ["RAGDOLL", "RAGDOLL FALLS", 0.0, 1.0, 1.0, 1.0], "dollhold": ["RAGDOLL", "LIMP - TENSE", 0.0, 3.0, 1.0, 0.02], "dollblow": ["RAGDOLL", "HOW HARD HITS THROW HIM", 0.0, 3.0, 1.0, 0.02], "dollslide": ["RAGDOLL", "HOW FAR HE SLIDES", 0.2, 4.0, 1.0, 0.02], "dollpull": ["RAGDOLL", "GRAVITY", 0.3, 2.0, 1.0, 0.02], "dollstiff": ["RAGDOLL", "LOOSE - STIFF JOINTS", 0.0, 3.0, 1.0, 0.02],
	"weight": ["PHYSICS", "HOW HARD CHECKS HIT", 0.0, 2.5, 1.0, 0.02], "give": ["PHYSICS", "HOW FAR BODIES GIVE WAY", 0.0, 2.5, 1.0, 0.02], "slips": ["PHYSICS", "HOW OFTEN AN EDGE IS LOST", 0.0, 10.0, 1.0, 0.1], "soft": ["PHYSICS", "HOW FAR STICKS BEND", 0.0, 2.5, 1.0, 0.02], "brittle": ["PHYSICS", "HOW OFTEN STICKS BREAK", 0.0, 30.0, 1.0, 0.5], "pegs": ["PHYSICS", "HOW EASILY THE NET COMES OFF", 0.0, 3.0, 1.0, 0.05], "pane": ["PHYSICS", "HOW FAR THE GLASS BENDS", 0.0, 3.0, 1.0, 0.05], "wearrate": ["PHYSICS", "HOW FAST THE ICE WEARS", 0.0, 5.0, 1.0, 0.05], "wearbase": ["PHYSICS", "WORN FROM THE START", 0.0, 1.0, 0.0, 0.01],
	"wit0": ["LOGIC", "TEAM SYSTEMS", 0.0, 1.0, 1.0, 1.0], "wit1": ["LOGIC", "OFF-PUCK MOVEMENT", 0.0, 1.0, 1.0, 1.0], "wit2": ["LOGIC", "SMARTER PASSING", 0.0, 1.0, 1.0, 1.0], "wit3": ["LOGIC", "PLAYER ROLES", 0.0, 1.0, 1.0, 1.0], "wit4": ["LOGIC", "TIRED LEGS, LINE CHANGES", 0.0, 1.0, 1.0, 1.0], "wit5": ["LOGIC", "GOALKEEPERS READ PLAY", 0.0, 1.0, 1.0, 1.0], "wit6": ["LOGIC", "HUMAN MISTAKES", 0.0, 1.0, 1.0, 1.0], "wit7": ["LOGIC", "RULES AND SPECIAL TEAMS", 0.0, 1.0, 1.0, 1.0], "wit8": ["LOGIC", "PUCK BATTLES", 0.0, 1.0, 1.0, 1.0], "wit9": ["LOGIC", "SCORE AND CLOCK TACTICS", 0.0, 1.0, 1.0, 1.0],
	"keen": ["GOALIES", "GOALKEEPER INTELLIGENCE", 0.0, 2.0, 1.0, 0.05],
	"x0": ["EXTRAS", "ARENA SOUND", 0.0, 1.0, 1.0, 1.0], "x1": ["EXTRAS", "INSTANT REPLAYS", 0.0, 1.0, 1.0, 1.0], "x2": ["EXTRAS", "TV GRAPHICS", 0.0, 1.0, 1.0, 1.0], "x3": ["EXTRAS", "GOAL CELEBRATIONS", 0.0, 1.0, 1.0, 1.0], "x4": ["EXTRAS", "PRE-GAME SHOW", 0.0, 1.0, 1.0, 1.0], "x5": ["EXTRAS", "LIVING ICE", 0.0, 1.0, 1.0, 1.0], "x6": ["EXTRAS", "JERSEYS, BREATH, VISORS", 0.0, 1.0, 1.0, 1.0], "x7": ["EXTRAS", "SHOOT-OUT", 0.0, 1.0, 1.0, 1.0], "x8": ["EXTRAS", "TABLET FEEL", 0.0, 1.0, 1.0, 1.0],
	"led": ["BOARDS", "LED BOARDS", 0.0, 1.0, 1.0, 1.0], "ledbright": ["BOARDS", "BRIGHTNESS", 0.3, 1.3, 1.0, 0.01], "ledspeed": ["BOARDS", "SPEED", 0.3, 3.0, 1.0, 0.05], "leddots": ["BOARDS", "SINGLE LAMPS FROM CLOSE BY", 0.0, 1.5, 1.0, 0.05], "ledlight": ["BOARDS", "THEIR LIGHT ON THE ICE", 0.0, 3.0, 1.0, 0.02],
	"house": ["LIGHT", "HALL", 0.3, 1.3, 1.0, 0.01], "show": ["LIGHT", "COLOURED LIGHTS AT A GOAL", 0.0, 2.0, 1.0, 0.02], "lamp": ["LIGHT", "RED LAMP AT A GOAL", 0.0, 2.0, 1.0, 0.02], "time": ["LIGHT", "SPEED OF THE GAME", 0.05, 1.5, 1.0, 0.05]}
const PAGES := ["CAMERA", "LENS", "ICE", "LINES", "PUCK", "FOG", "BOARDS", "LIGHT", "RAGDOLL", "PHYSICS", "LOGIC", "GOALIES", "EXTRAS", "FILE"]
const VIEWS := ["CLASSIC", "SIDE ON", "CLOSE UP", "CABLE", "HIS EYES", "GOALKEEPER", "REFEREE", "SKY CAM"]
const OWN := "user://tuning.txt"
var v := {}
var view := 0 # the one the text asks for, -1: it says nothing
var main: Node3D
var depth: SubViewport # how far everything is, only drawn while the lens is in use
var eye: Camera3D
var gauge: ShaderMaterial
var lens: ColorRect
var near := 20.0
var leds: Node3D # the LED boards; until they stand, their texts wait here
var early := []
var fog: MeshInstance3D
var folders := [] # for the tests

func _init() -> void: standard()
func standard() -> void: view = -1; for k in LIST: v[k] = LIST[k][4]
func round_(k: String, x: float) -> float: var q: Array = LIST[k]; return clampf(snappedf(x, q[5]), q[2], q[3])
func start(m: Node3D) -> void:
	main = m; for p in ["res://tuning.txt", OWN]: if FileAccess.file_exists(p): read(FileAccess.get_file_as_string(p))
	use()
func write(which: int) -> String:
	var t := "# RINK 3D, SETTINGS OF THE DEBUG MODE\n# Everything behind = can be changed. In the game: DEBUG MODE, FILE.\nview = %s\n" % VIEWS[which]; var page := ""
	for k in LIST:
		var q: Array = LIST[k]
		if q[0] != page: page = q[0]; t += "\n# %s\n" % page
		t += "%s = %s   # %s, %s to %s, standard %s\n" % [k, String.num(v[k], 3), q[1].to_lower(), String.num(q[2], 2), String.num(q[3], 2), String.num(q[4], 2)]
	if leds != null and not leds.ads.is_empty():
		t += "\n# TEXTS OF THE LED BOARDS: ON or OFF ; big text / small text ; animation ; colour ; picture ; seconds\n# animations: %s\n# colours: %s\n# pictures: %s\n" % [", ".join(leds.ANIMS), ", ".join(leds.COLOURS.keys()), ", ".join(leds.PICTURES)]
		for a in leds.ads: t += "board = %s\n" % leds.line(a)
	return t
# how many lines of the text were understood; anything else in it is left alone
func read(t: String) -> int:
	var n := 0; var texts := []
	for l in t.split("\n"):
		var q := l.split("#")[0].split("="); if q.size() != 2: continue
		var k := q[0].strip_edges().to_lower(); var x := q[1].strip_edges().replace(",", ".")
		if k == "view" and VIEWS.has(x.to_upper()): view = VIEWS.find(x.to_upper()); n += 1
		elif k == "board": texts.append(q[1])
		elif LIST.has(k) and x.is_valid_float() and is_finite(x.to_float()): v[k] = round_(k, x.to_float()); n += 1
	if not texts.is_empty(): if leds != null: n += leds.take(texts)
	else: early = texts
	return n
func save(which: int) -> bool:
	var f := FileAccess.open(OWN, FileAccess.WRITE); if f == null: return false
	f.store_string(write(which)); f.close(); return FileAccess.get_file_as_string(OWN) == write(which)
# into the folder of the downloads, under a name that is still free; what came of it, or "" when it did not work
func export_(which: int) -> String:
	for dir: String in folders if not folders.is_empty() else [OS.get_system_dir(OS.SYSTEM_DIR_DOWNLOADS), OS.get_system_dir(OS.SYSTEM_DIR_DOCUMENTS)]:
		if dir == "": continue
		var p := dir.path_join("rink3d-tuning-%s.txt" % Time.get_datetime_string_from_system().replace(":", "").replace("T", "-")); var f := FileAccess.open(p, FileAccess.WRITE)
		if f == null: continue
		f.store_string(write(which)); f.close(); if FileAccess.file_exists(p): return p
	return ""

# ---------------------------------------------------------------- into the picture
func use() -> void:
	if main == null: return
	var i: ShaderMaterial = main.material("ice"); for k in ["mirror", "low", "sheen", "scratch", "bright", "only", "cuts"]: i.set_shader_parameter(k, v[k])
	# 1.5 is how it used to be: the screens, their extra light in the ice and how far they stand out from the dim hall
	var cube: float = v.cube / 1.5; i.set_shader_parameter("cube", 0.17 * cube); if main.cube != null: main.cube.deep.visible = v.cube > 0.0; main.cube.skins[1].set_shader_parameter("clear", minf(pow(cube, 0.7), 1.15))
	if main.play and main.play.r: main.play.r.temper(v.bounce, v.wild, v.rebound); limp(); nature(); think(); if main.play.gala != null: main.play.gala.tell()
	mist()
	i.set_shader_parameter("damp", v.wet); RenderingServer.global_shader_parameter_set("shadow", v.shadow); RenderingServer.global_shader_parameter_set("house", v.house)
	var on: bool = v.dof > 0.0 or v.edge > 0.0 or v.colour != 1.0 or v.contrast != 1.0
	if on and lens == null: build()
	if lens:
		lens.visible = on; depth.render_target_update_mode = SubViewport.UPDATE_ALWAYS if v.dof > 0.0 else SubViewport.UPDATE_DISABLED
		for k in ["dof", "edge", "colour", "contrast"]: lens.material.set_shader_parameter(k, v[k])
func limp() -> void: main.play.r.limp(v.doll > 0.5, v.dollhold, v.dollblow, 1.0 / v.dollslide, v.dollpull, v.dollstiff)
# the ten parts of the new way of thinking, or none of them: the classic game
func wits() -> int:
	var n := 0; for k in 10: if v["wit%d" % k] > 0.5: n |= 1 << k
	return n
func think() -> void:
	main.play.r.keen(v.keen)
	var n := wits() if main.play.hud.set_.get("logic", true) else 0
	if main.play.r.wits() != n: main.play.r.think_with(n)
func nature() -> void: main.play.r.nature(v.wearrate, v.wearbase, v.pegs, v.weight, v.slips, v.brittle, v.soft, v.give)
func mist() -> void:
	if v.fog < 0.5: if fog != null: fog.visible = false
	if v.fog < 0.5: return
	if fog == null: fog = MeshInstance3D.new(); fog.set_script(load("res://fog.gd")); main.add_child(fog)
	fog.visible = true; fog.use(v)
func build() -> void:
	depth = SubViewport.new(); depth.size = Vector2i(640, 360); depth.positional_shadow_atlas_size = 0; depth.msaa_3d = Viewport.MSAA_DISABLED; add_child(depth); eye = Camera3D.new(); eye.cull_mask = 1 | 1 << 17; eye.near = 0.1; eye.far = 220.0; eye.environment = Environment.new(); eye.environment.background_mode = Environment.BG_COLOR; eye.environment.background_color = Color.WHITE; depth.add_child(eye); eye.make_current()
	gauge = ShaderMaterial.new(); gauge.shader = Shader.new(); gauge.render_priority = 127
	gauge.shader.code = "shader_type spatial; render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled; uniform sampler2D depth : hint_depth_texture, repeat_disable, filter_nearest; uniform float at; uniform float sharp; void vertex(){ POSITION = vec4(VERTEX.xy * 2.0, 0.0, 1.0); } void fragment(){ vec4 q = INV_PROJECTION_MATRIX * vec4(vec3(SCREEN_UV, texture(depth, SCREEN_UV).r) * 2.0 - 1.0, 1.0); float z = min(-q.z / q.w, 200.0); float h = sharp * 0.5; float b = z > at ? max(z - at - h, 0.0) / z * 1.6 : max(at - h - z, 0.0) / max(z, 0.5) * 0.8; b = clamp(b, 0.0, 1.0); vec3 c = vec3(b, z > at ? 1.0 : 0.0, 0.0); ALBEDO = mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); ALPHA = 1.0; }"
	var m := MeshInstance3D.new(); m.mesh = QuadMesh.new(); m.layers = 1 << 17; m.material_override = gauge; m.custom_aabb = AABB(Vector3(-500, -500, -500), Vector3(1000, 1000, 1000)); eye.add_child(m)
	var layer := CanvasLayer.new(); layer.layer = 0; add_child(layer); lens = ColorRect.new(); lens.set_anchors_preset(Control.PRESET_FULL_RECT); lens.mouse_filter = Control.MOUSE_FILTER_IGNORE; var s := ShaderMaterial.new(); s.shader = load("res://lens.gdshader"); s.set_shader_parameter("far", depth.get_texture()); lens.material = s; layer.add_child(lens)
# every frame, after the camera has moved; `at`: what it follows
func follow(cam: Camera3D, at: Vector3, dt: float) -> void:
	if lens == null or v.dof <= 0.0: return
	var win := main.get_viewport().get_visible_rect().size; var s := Vector2i(int(360.0 * win.x / win.y), 360); if depth.size != s: depth.size = s
	eye.global_transform = cam.global_transform; eye.fov = cam.fov; var d := (at - cam.global_position).dot(-cam.global_transform.basis.z); near = lerpf(near, d, 1.0 - exp(-dt * 6.0)); gauge.set_shader_parameter("at", maxf(1.0, near + v.focus)); gauge.set_shader_parameter("sharp", v.sharp)
