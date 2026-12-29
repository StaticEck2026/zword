extends MeshInstance3D
# The icy fog of the debug mode: a pile of thin sheets over the ice. Nothing of it is there while it is off.
var m: ShaderMaterial
var t := 0.0
func _ready() -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for n in 24: for q in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1)]: st.set_uv2(Vector2(n / 24.0, 0)); st.add_vertex(Vector3(q.x * 30.48, 0.0, q.y * 12.95))
	mesh = st.commit(); custom_aabb = AABB(Vector3(-31, 0, -13.5), Vector3(62, 4.2, 27)); layers = 2
	var f := FastNoiseLite.new(); f.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; f.frequency = 0.017; f.fractal_octaves = 4; f.seed = 7; var i := f.get_seamless_image(256, 256, false, false, 0.25, true); i.generate_mipmaps()
	m = ShaderMaterial.new(); m.shader = load("res://fog.gdshader"); m.set_shader_parameter("noise", ImageTexture.create_from_image(i)); m.render_priority = 3; material_override = m
func use(v: Dictionary) -> void: for k in [["thick", "fogthick"], ["high", "foghigh"], ["patchy", "fogpatch"], ["light", "foglight"], ["cold", "fogcold"], ["sheets", "fogfine"]]: m.set_shader_parameter(k[0], v[k[1]])
func run(dt: float, v: Dictionary) -> void: t += dt * v.fogdrift; m.set_shader_parameter("now", t)
