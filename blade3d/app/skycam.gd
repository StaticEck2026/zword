extends Node3D
# The sky camera: a small trolley with a camera under it on one long wire over the near boards. It runs along after the play,
# rather behind it so that one looks where they are going, overtakes when they turn round, leans into it and turns with them.
# One sees it from the other cameras too; while one looks through it, it is not there.
const WIRE := 14.0
var x := 0.0
var v := 0.0
var back := 7.0 # how far behind the play it wants to be, and on which side
var look := Vector3.ZERO
var lv := Vector3.ZERO
var lean := 0.0
var way := Vector3.ZERO
var t := 0.0
var fresh := true
var car: MeshInstance3D
var line: MeshInstance3D
static func high(x_: float) -> float: return 10.0 + 5.5 * (x_ / 50.0) * (x_ / 50.0)
func _ready() -> void:
	var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); var box := func(c: Vector3, h: Vector3, k: Color):
		for a in 3: for w in [-1.0, 1.0]:
			var n := Vector3.ZERO; n[a] = w; var p := Vector3.ZERO; p[(a + 1) % 3] = 1.0; var q := n.cross(p); var l := 0.62 + 0.38 * n.y * 0.5 + 0.12 * absf(n.z); s.set_color(Color(k.r * l, k.g * l, k.b * l)); for u in [[-1, -1], [1, 1], [1, -1], [-1, -1], [-1, 1], [1, 1]]: s.add_vertex(c + (n + p * u[0] + q * u[1]) * h)
	var dark := Color("2a3348"); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.vertex_color_use_as_albedo = true
	# the trolley, white and blue, and the camera that hangs from it
	box.call(Vector3(0, -0.07, 0), Vector3(0.34, 0.07, 0.10), Color("e8edf5")); box.call(Vector3(0, -0.15, 0), Vector3(0.24, 0.03, 0.11), Color("1c50b4")); for i in [-1, 1]: box.call(Vector3(0.24 * i, 0.03, 0), Vector3(0.055, 0.055, 0.03), dark)
	box.call(Vector3(0, -0.28, 0), Vector3(0.03, 0.12, 0.03), dark); box.call(Vector3(0, -0.47, 0), Vector3(0.12, 0.11, 0.19), Color("dfe5ee")); box.call(Vector3(0, -0.47, -0.24), Vector3(0.07, 0.07, 0.07), Color("10151f")); box.call(Vector3(0, -0.34, 0.08), Vector3(0.02, 0.02, 0.02), Color("ff2a2a")); s.set_material(m)
	car = MeshInstance3D.new(); car.mesh = s.commit(); add_child(car)
	s.begin(Mesh.PRIMITIVE_TRIANGLES); s.set_color(Color("3a4257")); s.set_material(m)
	for i in 50:
		var a := Vector3(i * 2.0 - 50.0, 0, WIRE); var b := a + Vector3(2, 0, 0); a.y = high(a.x); b.y = high(b.x); var r := [Vector3(0, 0.011, 0), Vector3(0, -0.008, 0.011), Vector3(0, -0.008, -0.011)]
		for k in 3: var p: Vector3 = r[k]; var q: Vector3 = r[(k + 1) % 3]; for u in [a + p, b + q, b + p, a + p, a + q, b + q]: s.add_vertex(u)
	line = MeshInstance3D.new(); line.mesh = s.commit(); add_child(line)
	for o in [car, line]: o.layers = 2
# where it is and where it looks: [place, aim, angle of view]
func run(dt: float, at: Vector3, speed: Vector3, still: bool, tune: Dictionary) -> Array:
	t += dt; var n := maxi(1, ceili(dt * 120.0)); var h := dt / n; var ahead: float = clampf(speed.x, -14.0, 14.0) * tune.ahead
	var want := 7.0 * sin(t * 0.33) if still else (-7.5 * signf(speed.x) if absf(speed.x) > 2.2 else back); back = move_toward(back, want, dt * (3.5 if still else 13.0))
	var to := clampf(at.x + ahead * 0.35 + back, -31.0, 31.0); var aim := at + Vector3(ahead * 0.34, 0.5, clampf(speed.z, -10.0, 10.0) * 0.12 * tune.ahead); aim.x = clampf(aim.x, -28.5, 28.5)
	if fresh: fresh = false; x = to; v = 0.0; look = aim; lv = Vector3.ZERO; lean = 0.0; way = Vector3.ZERO
	var q: float = 3.3 * tune.quick; var e: float = 7.0 * tune.quick
	for i in n: v = clampf(v + clampf((to - x) * q * q - v * 2.0 * q, -70.0, 70.0) * h, -24.0, 24.0); x += v * h; lv += ((aim - look) * e * e - lv * 2.0 * e) * h; look += lv * h
	var pos := Vector3(x, high(x) - 0.47 + 0.03 * sin(t * 7.0) * minf(absf(v) * 0.06, 1.0), WIRE); var f := (look - pos).normalized(); var far := pos.distance_to(look)
	if way != Vector3.ZERO: var by := way.angle_to(f); var most := 2.4 * dt; if by > most and by < 3.1: f = way.slerp(f, most / by)
	way = f; lean = lerpf(lean, clampf(-v * 0.0085, -0.15, 0.15), 1.0 - exp(-dt * 4.0))
	car.position = Vector3(x, high(x), WIRE); car.rotation = Vector3(0, atan2(-f.x, -f.z), atan(11.0 * x / 2500.0) * 0.5); return [pos, pos + f * far, clampf(rad_to_deg(2.0 * atan(6.6 / far)), 36.0, 56.0)]
