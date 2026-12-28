extends Node3D
# The three skaters to choose from, on the centre spot; a second one upside down below is the reflection in the ice.
const KINDS := ["pro", "power", "retro"]
const NAMES := ["1  PRO", "2  POWER", "3  RETRO"]
const STANCES := ["READY", "SKATING", "SHOOTING", "GLIDING"]
var pairs := []
var now := 0
var stance := 0
var at := 0.0
var shadow: MeshInstance3D

func _ready() -> void:
	for k in KINDS:
		var pair := []
		for below in [false, true]:
			var s: Node3D = load("res://skater_%s.glb" % k).instantiate(); add_child(s)
			if below: s.scale = Vector3(1, -1, 1)
			for m in s.find_children("*", "MeshInstance3D"):
				m.extra_cull_margin = 1.0
				for i in m.mesh.get_surface_count():
					var q: BaseMaterial3D = m.mesh.surface_get_material(i)
					if q and q.metallic > 0.0: q = q.duplicate(); q.metallic = 0.0; m.set_surface_override_material(i, q)
			var p: AnimationPlayer = s.find_children("*", "AnimationPlayer")[0]; p.play(p.get_animation_list()[0]); p.pause(); pair.append([s, p])
		pairs.append(pair)
	for q in [[Vector3(-0.75, -0.62, 0), Color(1, 0.97, 0.92), 0.95], [Vector3(-0.35, 2.5, 0), Color(0.75, 0.85, 1), 0.45]]:
		var l := DirectionalLight3D.new(); l.rotation = q[0]; l.light_color = q[1]; l.light_energy = q[2]; add_child(l)
	shadow = MeshInstance3D.new(); shadow.mesh = PlaneMesh.new(); shadow.mesh.size = Vector2(1.9, 1.7); shadow.position = Vector3(0.05, 0.004, 0.05); var m := ShaderMaterial.new(); m.shader = Shader.new(); m.render_priority = 1
	m.shader.code = "shader_type spatial; render_mode unshaded; void fragment(){ ALBEDO = vec3(0.05, 0.09, 0.2); ALPHA = 0.34 * pow(clamp(1.0 - length(UV - 0.5) * 2.0, 0.0, 1.0), 1.3); }"; shadow.material_override = m; add_child(shadow); pick(0)

func pick(i: int) -> void:
	now = i
	for k in 3: for s in pairs[k]: s[0].visible = k == i

func strike(i: int) -> void:
	stance = i % 4; create_tween().set_trans(Tween.TRANS_SINE).tween_property(self, "at", stance * 10.0 / 24.0, 0.45 if stance else 0.7)

func _process(_d: float) -> void:
	for s in pairs[now]: s[1].seek(at, true)
