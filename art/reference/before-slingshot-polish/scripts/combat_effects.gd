class_name CombatEffects
extends Node3D

const Arena = preload("res://scripts/arena_view.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const FONT = preload("res://assets/fonts/NotoSansSC-Semibold.ttf")
const COLORS := {
	"fire": Color("f59b56"),
	"ice": Color("7dcedd"),
	"storm": Color("a99bdd"),
	"dust": Color("b9b59b"),
}
const MAX_PROJECTILES := 8
const MAX_STROKES := 40
const MAX_LABELS := 18
const TRAIL_TIME := 0.16
const PARTICLE_LIMITS := {"ember": 144, "crystal": 128, "spark": 96, "dust": 64}
const FLAME_SHADER = preload("res://assets/shaders/cartoon_flame.gdshader")
const BOLT_SHADER = preload("res://assets/shaders/cartoon_bolt.gdshader")
const FLAME_PAINT = preload("res://assets/effects/flame.svg")
const BOLT_PAINT = preload("res://assets/effects/bolt.svg")
const GLOW_SHADER := """shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float d = length(p);
	float halo = pow(max(0.0, 1.0 - d), 2.4);
	ALBEDO = COLOR.rgb;
	ALPHA = halo * COLOR.a;
}
"""
const SPARK_SHADER := """shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never;
void fragment() {
	vec2 p = abs(UV * 2.0 - 1.0);
	float shape = min(p.x + p.y * 3.5, p.y + p.x * 3.5);
	float fill = 1.0 - smoothstep(0.38, 0.62, shape);
	float core = 1.0 - smoothstep(0.08, 0.28, length(p));
	ALBEDO = mix(COLOR.rgb, vec3(1.0, 0.97, 1.0), core);
	ALPHA = max(fill * 0.7, core) * COLOR.a;
}
"""
const DUST_SHADER := """shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float body = 1.0 - smoothstep(0.35, 1.0, length(p));
	ALBEDO = COLOR.rgb;
	ALPHA = body * COLOR.a * 0.3;
}
"""

var _camera: Camera3D
var _rng := RandomNumberGenerator.new()
var _pools: Dictionary = {}
var _projectile_meshes: Dictionary = {}
var _projectile_halos: MultiMeshInstance3D
var _frozen_crystals: MultiMeshInstance3D
var _ribbons: MeshInstance3D
var _ribbon_mesh := ImmediateMesh.new()
var _strokes: Array = []
var _trails: Dictionary = {}
var _labels: Array = []
var _burn_timers: Dictionary = {}
var _state: Dictionary = {}
var _clock := 0.0
var _charge_clock := 0.0
var _label_serial := 0


func setup(camera: Camera3D) -> void:
	_camera = camera
	_rng.seed = 1847
	var glow := _shader(GLOW_SHADER)
	var spark := _shader(SPARK_SHADER)
	var dust := _shader(DUST_SHADER)
	var flame := ShaderMaterial.new()
	flame.shader = FLAME_SHADER
	flame.set_shader_parameter("painted_map", FLAME_PAINT)
	var bolt := ShaderMaterial.new()
	bolt.shader = BOLT_SHADER
	bolt.set_shader_parameter("painted_map", BOLT_PAINT)
	var crystal := _crystal_mesh()
	crystal.surface_set_material(0, _colored_material(true))
	_make_pool("ember", _quad(1.0, flame))
	_make_pool("crystal", crystal)
	_make_pool("spark", _quad(1.0, spark))
	_make_pool("dust", _quad(1.0, dust))
	_projectile_meshes.fire = _instances("FireCores", _quad(0.44, flame), MAX_PROJECTILES)
	_projectile_meshes.ice = _instances("IceCores", crystal, MAX_PROJECTILES)
	_projectile_meshes.storm = _instances("StormCores", _quad(0.46, bolt), MAX_PROJECTILES)
	_projectile_halos = _instances("ElementCoronas", _quad(0.7, glow), MAX_PROJECTILES)
	_frozen_crystals = _instances("PersistentIceFacets", crystal, 64)
	_ribbons = MeshInstance3D.new()
	_ribbons.name = "BatchedTrailsAndReactions"
	_ribbons.mesh = _ribbon_mesh
	_ribbons.material_override = _colored_material(false)
	_ribbons.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ribbons)


func _shader(source: String) -> ShaderMaterial:
	var shader := Shader.new()
	shader.code = source
	var material := ShaderMaterial.new()
	material.shader = shader
	return material


func _colored_material(shaded: bool) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.vertex_color_use_as_albedo = true
	material.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL if shaded else BaseMaterial3D.SHADING_MODE_UNSHADED
	material.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT
	material.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	material.roughness = 0.9
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	return material


func _quad(size: float, material: Material) -> QuadMesh:
	var mesh := QuadMesh.new()
	mesh.size = Vector2.ONE * size
	mesh.material = material
	return mesh


func _crystal_mesh() -> ArrayMesh:
	var tip := Vector3(0.0, 0.31, 0.0)
	var bottom := Vector3(0.0, -0.24, 0.0)
	var upper: Array[Vector3] = []
	var lower: Array[Vector3] = []
	for index in range(6):
		var angle := float(index) / 6.0 * TAU
		upper.append(Vector3(cos(angle) * 0.13, 0.07, sin(angle) * 0.13))
		lower.append(Vector3(cos(angle) * 0.085, -0.13, sin(angle) * 0.085))
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for index in range(6):
		var next := (index + 1) % 6
		var facet := 0.72 + float(index % 3) * 0.12
		for vertex: Vector3 in [tip, upper[next], upper[index], upper[index], upper[next], lower[next],
			upper[index], lower[next], lower[index], bottom, lower[index], lower[next]]:
			surface.set_color(Color(facet, 0.88 + float(index % 2) * 0.12, 1.0))
			surface.add_vertex(vertex)
	surface.generate_normals()
	return surface.commit()


func _instances(node_name: String, mesh: Mesh, count: int) -> MultiMeshInstance3D:
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = mesh
	multimesh.instance_count = count
	multimesh.visible_instance_count = 0
	var instance := MultiMeshInstance3D.new()
	instance.name = node_name
	instance.multimesh = multimesh
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(instance)
	return instance


func _make_pool(kind: String, mesh: Mesh) -> void:
	_pools[kind] = {"instance": _instances(kind.capitalize() + "Particles", mesh, PARTICLE_LIMITS[kind]), "particles": []}


func reset() -> void:
	for pool: Dictionary in _pools.values():
		pool.particles.clear()
		pool.instance.multimesh.visible_instance_count = 0
	for instance: MultiMeshInstance3D in _projectile_meshes.values():
		instance.multimesh.visible_instance_count = 0
	_projectile_halos.multimesh.visible_instance_count = 0
	_frozen_crystals.multimesh.visible_instance_count = 0
	for item: Dictionary in _labels:
		item.node.queue_free()
	_labels.clear()
	_trails.clear()
	_strokes.clear()
	_burn_timers.clear()
	_ribbon_mesh.clear_surfaces()
	_charge_clock = 0.0
	_state = {}


func play_events(events: Array, state: Dictionary) -> void:
	_state = state
	for event: Dictionary in events:
		match event.kind:
			"launch":
				var point := Vector2(event.x, event.y)
				_emit(point, event.element, 15, 1.6)
				_pulse(point, event.element, 22.0, 0.25, 0.06)
			"bounce":
				var point := Vector2(event.x, event.y)
				_emit(point, event.element, 5, 1.1)
			"hit":
				var point := Vector2(event.x, event.y)
				_emit(point, event.element, 7, 1.8)
				_pulse(point, event.element, 22.0, 0.24, 0.04)
				_damage_label(event)
			"chain":
				_lightning(Vector2(event.from.x, event.from.y), Vector2(event.to.x, event.to.y))
			"reaction":
				_reaction(event)
			"kill":
				var point := Vector2(event.x, event.y)
				_emit(point, event.element, 12, 2.2)
				_dust(point, 8, 1.4)
				_pulse(point, event.element, 32.0, 0.36, 0.06)
			"hurt":
				_hurt(bool(event.boss))
			"complete":
				var point := Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y)
				_emit(point, "storm", 25, 2.1)
				_pulse(point, "storm", 45.0, 0.6, 0.07)


func _emit(point: Vector2, element: String, count: int, speed: float) -> void:
	var kind: String = {"fire": "ember", "ice": "crystal", "storm": "spark"}[element]
	var pool: Dictionary = _pools[kind]
	for _index in range(mini(count, PARTICLE_LIMITS[kind] - pool.particles.size())):
		var angle := _rng.randf_range(0.0, TAU)
		var outward := _rng.randf_range(speed * 0.25, speed)
		var lifetime := _rng.randf_range(0.2, 0.55)
		var size := _rng.randf_range(0.055, 0.15) if element != "ice" else _rng.randf_range(0.35, 0.8)
		var color: Color = COLORS[element]
		if element == "fire":
			color = Color("ffcc78").lerp(Color("f76d45"), _rng.randf())
		pool.particles.append({"position": Arena.game_to_world(point, 0.55),
			"velocity": Vector3(cos(angle) * outward, _rng.randf_range(0.5, 2.5), sin(angle) * outward),
			"life": lifetime, "max_life": lifetime, "size": size, "color": color,
			"rotation": Vector3(_rng.randf_range(0, TAU), _rng.randf_range(0, TAU), _rng.randf_range(0, TAU)),
			"spin": _rng.randf_range(-6.0, 6.0)})


func _dust(point: Vector2, count: int, speed: float) -> void:
	var pool: Dictionary = _pools.dust
	for _index in range(mini(count, PARTICLE_LIMITS.dust - pool.particles.size())):
		var angle := _rng.randf_range(0.0, TAU)
		var lifetime := _rng.randf_range(0.3, 0.65)
		pool.particles.append({"position": Arena.game_to_world(point, 0.16),
			"velocity": Vector3(cos(angle) * speed, 0.3, sin(angle) * speed),
			"life": lifetime, "max_life": lifetime, "size": _rng.randf_range(0.25, 0.55),
			"color": COLORS.dust, "rotation": Vector3.ZERO, "spin": 0.0})


func _store_stroke(stroke: Dictionary) -> void:
	# Decorative effects share a fixed draw budget; newer impacts take priority.
	if _strokes.size() == MAX_STROKES:
		_strokes.pop_front()
	_strokes.append(stroke)


func _pulse(point: Vector2, element: String, radius: float, duration: float, width: float) -> void:
	_store_stroke({"kind": "ring", "point": point, "radius": radius, "color": COLORS[element],
		"life": duration, "max_life": duration, "width": width})


func _lightning(start: Vector2, end: Vector2) -> void:
	var direction := end - start
	var perpendicular := Vector2(-direction.y, direction.x).normalized()
	var points: Array[Vector3] = []
	for index in range(9):
		var t := float(index) / 8.0
		var jitter := _rng.randf_range(-7.0, 7.0) * sin(t * PI)
		points.append(Arena.game_to_world(start.lerp(end, t) + perpendicular * jitter, 0.65))
	_store_stroke({"kind": "line", "points": points, "color": COLORS.storm,
		"life": 0.2, "max_life": 0.2, "width": 0.065})
	for index in [3, 5]:
		var branch_end := points[index] + Vector3(perpendicular.x, 0.05, perpendicular.y / Arena.SIN_PITCH) * 0.32
		_store_stroke({"kind": "line", "points": [points[index], branch_end], "color": COLORS.storm,
			"life": 0.12, "max_life": 0.12, "width": 0.023})


func _reaction(event: Dictionary) -> void:
	var point := Vector2(event.x, event.y)
	match event.reaction:
		"melt":
			_emit(point, "fire", 24, 2.5)
			_emit(point, "ice", 12, 2.0)
			_pulse(point, "fire", Tuning.FIRE_RADIUS, 0.46, 0.08)
			_float_label("融爆", point, Color("ffd098"), event.id if event.has("id") else "", 30)
		"shatter":
			_emit(point, "ice", 26, 3.0)
			_emit(point, "storm", 9, 1.6)
			_pulse(point, "ice", 43.0, 0.34, 0.065)
			_float_label("碎冰", point, Color("d5f9ff"), "", 30)
		"explosion":
			_emit(point, "fire", 36, 3.0)
			_dust(point, 16, 2.0)
			_pulse(point, "fire", Tuning.BARREL_RADIUS, 0.5, 0.1)
			_float_label("引爆", point, Color("ffd098"), "", 31)


func _hurt(boss: bool) -> void:
	var player := Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y)
	_pulse(player, "fire", 38.0, 0.35, 0.09)
	_dust(player, 10, 1.6)
	_float_label("−1", player + Vector2(28.0, 0.0), Color("ffad8c"), "hunter", 34)
	if not boss or _state.is_empty():
		return
	for enemy: Dictionary in _state.enemies:
		if enemy.kind == "boss" and enemy.hp > 0:
			var start := Vector2(enemy.x, enemy.y)
			_lightning(start, player)
			_pulse(start, "fire", 50.0, 0.32, 0.08)
			break


func _damage_label(event: Dictionary) -> void:
	for item: Dictionary in _labels:
		if item.id == event.id and item.element == event.element and item.damage > 0 and item.life > 0.43:
			item.damage += int(event.damage)
			item.node.text = "−%d" % int(item.damage)
			return
	var item := _float_label("−%d" % int(event.damage), Vector2(event.x, event.y), COLORS[event.element], event.id, 29)
	item.damage = int(event.damage)
	item.element = event.element


func _float_label(text: String, point: Vector2, color: Color, id: String, font_size: int) -> Dictionary:
	if _labels.size() == MAX_LABELS:
		var oldest: Dictionary = _labels.pop_front()
		oldest.node.queue_free()
	_label_serial += 1
	var label := Label3D.new()
	label.name = "CombatText"
	label.font = FONT
	label.font_size = font_size
	label.pixel_size = 0.014
	label.outline_size = 3
	label.outline_modulate = Color("304b54")
	label.modulate = color
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.no_depth_test = true
	label.shaded = false
	label.text = text
	add_child(label)
	var item := {"node": label, "point": point + Vector2((_label_serial % 3 - 1) * 11.0, -29.0),
		"life": 0.65, "max_life": 0.65, "color": color, "id": id, "damage": 0, "element": ""}
	label.position = Arena.game_to_world(item.point, 1.8)
	_labels.append(item)
	return item


func render_state(state: Dictionary, delta: float, charging: bool = false) -> void:
	_state = state
	_clock += delta
	_sync_projectiles(state, delta)
	_status_effects(state, delta)
	if charging:
		_charge_clock -= delta
		if _charge_clock <= 0.0 and delta > 0.0:
			_charge_clock = 0.07
			var around := Vector2(cos(_clock * 5.0), sin(_clock * 5.0)) * 14.0
			_emit(Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y) + around, state.element, 1, 0.1)
	_update_particles(delta)
	_update_labels(delta)
	_update_ribbons(delta)


func _billboard_basis(size: float, rotation: float = 0.0) -> Basis:
	return _camera.global_basis.rotated(_camera.global_basis.z, rotation).scaled(Vector3.ONE * size)


func _sync_projectiles(state: Dictionary, delta: float) -> void:
	var counts := {"fire": 0, "ice": 0, "storm": 0}
	var halo_count := 0
	var live_ids: Array = []
	for projectile: Dictionary in state.projectiles:
		var point := Vector2(projectile.x, projectile.y)
		var world := Arena.game_to_world(point, 0.55)
		var color: Color = COLORS[projectile.element]
		var instance: MultiMeshInstance3D = _projectile_meshes[projectile.element]
		var basis := _billboard_basis(1.0, -0.18)
		if projectile.element == "ice":
			basis = Basis.from_euler(Vector3(_clock * 3.0, float(projectile.id), _clock * 5.0)).scaled(Vector3.ONE * 0.8)
		elif projectile.element == "storm":
			basis = _billboard_basis(1.0, 0.14 + sin(_clock * 8.0) * 0.06)
		instance.multimesh.set_instance_transform(counts[projectile.element], Transform3D(basis, world))
		instance.multimesh.set_instance_color(counts[projectile.element], color)
		counts[projectile.element] += 1
		_projectile_halos.multimesh.set_instance_transform(halo_count, Transform3D(_billboard_basis(1.0), world))
		_projectile_halos.multimesh.set_instance_color(halo_count, Color(color.r, color.g, color.b, 0.35))
		halo_count += 1
		live_ids.append(projectile.id)
		if not _trails.has(projectile.id):
			_trails[projectile.id] = {"points": [], "element": projectile.element, "emit": 0.0}
		var trail: Dictionary = _trails[projectile.id]
		if delta > 0.0:
			trail.points.append({"point": world, "life": TRAIL_TIME})
			trail.emit -= delta
			if trail.emit <= 0.0:
				trail.emit = 0.036
				_emit(point, projectile.element, 1, 0.1)
	for element: String in _projectile_meshes:
		_projectile_meshes[element].multimesh.visible_instance_count = counts[element]
	_projectile_halos.multimesh.visible_instance_count = halo_count
	for id: Variant in _trails.keys():
		var trail: Dictionary = _trails[id]
		for item: Dictionary in trail.points:
			item.life -= delta
		trail.points = trail.points.filter(func(item: Dictionary) -> bool: return item.life > 0.0)
		if id not in live_ids and trail.points.is_empty():
			_trails.erase(id)


func _status_effects(state: Dictionary, delta: float) -> void:
	var crystal_count := 0
	var living_ids: Array = []
	for enemy: Dictionary in state.enemies:
		if enemy.hp <= 0:
			continue
		living_ids.append(enemy.id)
		var point := Vector2(enemy.x, enemy.y)
		if enemy.burning > 0:
			var timer: float = _burn_timers.get(enemy.id, 0.0) - delta
			if timer <= 0.0 and delta > 0.0:
				_emit(point + Vector2(_rng.randf_range(-enemy.radius * 0.5, enemy.radius * 0.5), 7.0), "fire", 2, 0.25)
				timer = 0.2
			_burn_timers[enemy.id] = timer
		if enemy.frozen <= 0:
			continue
		for index in range(5):
			var angle := float(index) / 5.0 * TAU + 0.3
			var around := Vector2(cos(angle), sin(angle)) * float(enemy.radius) * 0.78
			var height := 0.32 + (0.1 if index % 2 == 0 else 0.0)
			var size: float = float(enemy.radius) / 25.0 * (0.95 if index % 2 == 0 else 0.7)
			var basis := Basis.from_euler(Vector3(sin(angle) * 0.25, angle, cos(angle) * 0.25)).scaled(Vector3.ONE * size)
			_frozen_crystals.multimesh.set_instance_transform(crystal_count, Transform3D(basis, Arena.game_to_world(point + around, height)))
			_frozen_crystals.multimesh.set_instance_color(crystal_count, Color(0.5, 0.88, 1.0, 0.88))
			crystal_count += 1
	_frozen_crystals.multimesh.visible_instance_count = crystal_count
	for id: Variant in _burn_timers.keys():
		if id not in living_ids:
			_burn_timers.erase(id)


func _update_particles(delta: float) -> void:
	for kind: String in _pools:
		var pool: Dictionary = _pools[kind]
		for particle: Dictionary in pool.particles:
			particle.life -= delta
			particle.velocity.y -= delta * (6.0 if kind == "crystal" else 0.45)
			particle.position += particle.velocity * delta
			particle.rotation.z += particle.spin * delta
		pool.particles = pool.particles.filter(func(particle: Dictionary) -> bool: return particle.life > 0.0)
		var mesh: MultiMesh = pool.instance.multimesh
		for index in range(pool.particles.size()):
			var particle: Dictionary = pool.particles[index]
			var remaining: float = particle.life / particle.max_life
			var size: float = particle.size * (0.35 + remaining * 0.65)
			if kind == "dust":
				size = particle.size * (1.6 - remaining * 0.6)
			var basis := Basis.from_euler(particle.rotation).scaled(Vector3.ONE * size) if kind == "crystal" else _billboard_basis(size, particle.rotation.z)
			mesh.set_instance_transform(index, Transform3D(basis, particle.position))
			var color: Color = particle.color
			color.a = minf(1.0, remaining * 2.0)
			mesh.set_instance_color(index, color)
		mesh.visible_instance_count = pool.particles.size()


func _update_labels(delta: float) -> void:
	for item: Dictionary in _labels:
		item.life -= delta
		var elapsed: float = 1.0 - item.life / item.max_life
		item.node.position = Arena.game_to_world(item.point + Vector2(0.0, -elapsed * 23.0), 1.8)
		item.node.modulate = Color(item.color.r, item.color.g, item.color.b, clampf(item.life / 0.2, 0.0, 1.0))
		item.node.scale = Vector3.ONE * (1.0 + sin(minf(elapsed * 5.0, 1.0) * PI) * 0.15)
		if item.life <= 0.0:
			item.node.queue_free()
	_labels = _labels.filter(func(item: Dictionary) -> bool: return item.life > 0.0)


func _update_ribbons(delta: float) -> void:
	for stroke: Dictionary in _strokes:
		stroke.life -= delta
	_strokes = _strokes.filter(func(stroke: Dictionary) -> bool: return stroke.life > 0.0)
	_ribbon_mesh.clear_surfaces()
	var has_trail := _trails.values().any(func(trail: Dictionary) -> bool: return trail.points.size() > 1)
	if _strokes.is_empty() and not has_trail:
		return
	_ribbon_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for trail: Dictionary in _trails.values():
		for index in range(trail.points.size() - 1):
			var item: Dictionary = trail.points[index]
			var color: Color = COLORS[trail.element]
			color.a = item.life / TRAIL_TIME * 0.78
			_segment(item.point, trail.points[index + 1].point, 0.05 * item.life / TRAIL_TIME, color)
			_segment(item.point, trail.points[index + 1].point, 0.017 * item.life / TRAIL_TIME,
				Color(1.0, 0.96, 0.88, color.a))
	for stroke: Dictionary in _strokes:
		var remaining: float = stroke.life / stroke.max_life
		var color: Color = stroke.color
		color.a = remaining * 0.85
		if stroke.kind == "line":
			for index in range(stroke.points.size() - 1):
				_segment(stroke.points[index], stroke.points[index + 1], stroke.width * (0.4 + remaining * 0.6), color)
				_segment(stroke.points[index], stroke.points[index + 1], stroke.width * 0.3 * remaining,
					Color(1.0, 0.94, 1.0, color.a))
		else:
			var radius: float = lerpf(6.0, stroke.radius, 1.0 - pow(remaining, 3.0))
			for index in range(40):
				var angle := float(index) / 40.0 * TAU
				var next := float(index + 1) / 40.0 * TAU
				var a: Vector3 = Arena.game_to_world(stroke.point + Vector2(cos(angle), sin(angle)) * radius, 0.08)
				var b: Vector3 = Arena.game_to_world(stroke.point + Vector2(cos(next), sin(next)) * radius, 0.08)
				_segment(a, b, stroke.width * remaining, color)
	_ribbon_mesh.surface_end()


func _segment(start: Vector3, end: Vector3, width: float, color: Color) -> void:
	var along := end - start
	if along.length_squared() < 0.0000001:
		return
	var side := along.cross(_camera.global_basis.z).normalized() * width
	for vertex: Vector3 in [start - side, start + side, end + side, start - side, end + side, end - side]:
		_ribbon_mesh.surface_set_color(color)
		_ribbon_mesh.surface_add_vertex(vertex)
