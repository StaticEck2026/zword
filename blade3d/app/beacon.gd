extends Node3D
# The red light behind each goal: a lamp in a housing on top of the glass. After a goal the one at that end turns.
const X := 30.62
var lamps := []
var t := 0.0 # how long it still turns
var end := 1.0
var angle := 0.0
func cone(m: Material) -> MeshInstance3D:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 12: # a flat fan of light, open at the far end
		for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
			var a: float = (i + q[1]) * TAU / 12; var r: float = 0.07 + 0.95 * q[0]; st.set_uv(Vector2(float(q[0]), 0.0)); st.set_normal(Vector3(0, cos(a), sin(a))); st.add_vertex(Vector3(4.6 * q[0], cos(a) * r * 0.55, sin(a) * r))
	var o := MeshInstance3D.new(); o.mesh = st.commit(); o.material_override = m; return o
func _ready() -> void:
	for e in [-1.0, 1.0]:
		var n := Node3D.new(); n.position = Vector3(X * e, get_parent().TOP, 0); add_child(n); var foot := MeshInstance3D.new(); foot.mesh = CylinderMesh.new(); foot.mesh.top_radius = 0.23; foot.mesh.bottom_radius = 0.26; foot.mesh.height = 0.12; foot.mesh.radial_segments = 20; foot.position.y = 0.06; foot.material_override = get_parent().get_parent().material("shell"); n.add_child(foot)
		var pole := MeshInstance3D.new(); pole.mesh = BoxMesh.new(); pole.mesh.size = Vector3(0.05, get_parent().TOP - 1.0, 0.09); pole.position = Vector3(0.03 * e, -(get_parent().TOP - 1.0) / 2, 0); pole.material_override = get_parent().get_parent().material("post"); n.add_child(pole)
		var red := ShaderMaterial.new(); red.shader = Shader.new(); red.shader.code = "shader_type spatial; render_mode unshaded; uniform float on; uniform float a; varying vec3 q; void vertex(){ q = VERTEX; } void fragment(){ float f = 1.0 - abs(dot(NORMAL, VIEW)); float s = pow(max(0.0, cos(atan(q.z, q.x) + a)), 5.0) + pow(max(0.0, -cos(atan(q.z, q.x) + a)), 5.0); vec3 c = mix(vec3(0.36, 0.015, 0.02), vec3(0.75, 0.10, 0.10), f * f) + smoothstep(0.35, 0.5, NORMAL.y) * 0.05; ALBEDO = mix(c, vec3(1.0, 0.10, 0.06) + vec3(0.0, 0.75, 0.6) * s, on); }"
		var dome := MeshInstance3D.new(); dome.mesh = CapsuleMesh.new(); dome.mesh.radius = 0.20; dome.mesh.height = 0.60; dome.mesh.radial_segments = 24; dome.mesh.rings = 6; dome.position.y = 0.26; dome.material_override = red; n.add_child(dome)
		var light := ShaderMaterial.new(); light.shader = Shader.new(); light.shader.code = "shader_type spatial; render_mode unshaded, blend_add, cull_disabled, depth_draw_never; uniform float on; void fragment(){ ALBEDO = vec3(1.0, 0.12, 0.08); ALPHA = on * pow(1.0 - UV.x, 1.7) * 0.75 * pow(abs(dot(NORMAL, VIEW)), 1.3); }"; light.render_priority = 5
		var turn := Node3D.new(); turn.position.y = 0.36; n.add_child(turn); for k in 2: var c := cone(light); c.rotation.y = PI * k; turn.add_child(c)
		var glow := MeshInstance3D.new(); glow.mesh = QuadMesh.new(); glow.mesh.size = Vector2(4.4, 4.4); glow.position.y = 0.36; var g := ShaderMaterial.new(); g.shader = Shader.new(); g.shader.code = "shader_type spatial; render_mode unshaded, blend_add, depth_draw_never; uniform float on; void vertex(){ MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); } void fragment(){ float d = length(UV - 0.5) * 2.0; ALBEDO = vec3(1.0, 0.14, 0.10); ALPHA = on * (0.75 * pow(max(0.0, 1.0 - d), 3.0)); }"; g.render_priority = 5; glow.material_override = g; n.add_child(glow)
		turn.visible = false; glow.visible = false; lamps.append([turn, glow, red, light, g])
func fire(x: float) -> void: t = 4.6; end = signf(x); angle = 0.0
func off() -> void: t = 0.0; run(0.0)
func run(dt: float) -> void:
	t = maxf(0.0, t - dt); angle += dt * 6.4; var k := smoothstep(0.0, 0.5, t) * smoothstep(4.6, 4.45, t)
	for i in 2:
		var on := k if (end > 0.0) == (i == 1) else 0.0; var l: Array = lamps[i]; l[0].visible = on > 0.0; l[1].visible = on > 0.0; l[0].rotation.y = -angle; l[2].set_shader_parameter("on", on); l[2].set_shader_parameter("a", -angle); l[3].set_shader_parameter("on", on); l[4].set_shader_parameter("on", on * (0.55 + 0.45 * absf(sin(angle))))
	RenderingServer.global_shader_parameter_set("alarm", Vector4(X * end, k * get_parent().tune.v.lamp, angle, 0.0))
