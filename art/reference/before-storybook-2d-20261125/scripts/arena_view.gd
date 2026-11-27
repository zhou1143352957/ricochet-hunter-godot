class_name ArenaView
extends Node3D

const Geometry = preload("res://scripts/game_geometry.gd")
const Materials = preload("res://scripts/art_materials.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const WATER_SHADER = preload("res://assets/shaders/forest_water.gdshader")
const LIGHT_SHADER = preload("res://assets/shaders/forest_slant_light.gdshader")
const CAMERA_ORIGIN = Vector3(0.0, 14.0, 12.0)
const PITCH_LENGTH = 18.439088914585774
const SIN_PITCH = 14.0 / PITCH_LENGTH
const COS_PITCH = 12.0 / PITCH_LENGTH
const PIXELS_PER_METRE = 50.0
const MAX_AIM_DOTS = 178
const RELEASE_DURATION = 0.4
const RELEASE_DRAW_DURATION = 4.0 / 30.0
const FONT_PATH = "res://assets/fonts/NotoSansSC-Regular.ttf"
const ELEMENT_COLORS = {"fire": Color("#f59b56"), "ice": Color("#7dcedd"), "storm": Color("#a99bdd")}

var _camera: Camera3D
var _environment: Node3D
var _actors_root: Node3D
var _walls_root: Node3D
var _models: Dictionary = {}
var _metadata: Dictionary = {}
var _actors: Dictionary = {}
var _font: Font
var _hunter: Dictionary
var _aim_dots: MultiMeshInstance3D
var _aim_material: StandardMaterial3D
var _target_ring: MeshInstance3D
var _target_material: StandardMaterial3D
var _wind: Array = []
var _forest_materials: Array[ShaderMaterial] = []
var _clock := 0.0
var _shoot_time := 0.0
var _release_start := 0.0
var _shake_time := 0.0
var _current_level := -1


static func game_to_world(point: Vector2, height: float = 0.0) -> Vector3:
	return Vector3((point.x - 240.0) / PIXELS_PER_METRE, height,
		(point.y - 400.0) / (PIXELS_PER_METRE * SIN_PITCH) + height * COS_PITCH / SIN_PITCH)


func get_camera() -> Camera3D:
	return _camera


func setup(level: Dictionary, state: Dictionary) -> void:
	_font = load(FONT_PATH) as Font
	var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/manifest.json"))
	for asset: Dictionary in manifest.assets:
		_metadata[asset.asset] = asset
		_models[asset.asset] = load(asset.path) as PackedScene
	_build_scene()
	_set_level(level, state)


func _build_scene() -> void:
	var scene_pack := load("res://assets/models/environment.glb") as PackedScene
	_environment = scene_pack.instantiate() as Node3D
	add_child(_environment)
	Materials.prepare_environment(_environment)
	_build_forest_motion()
	for node: Node in _environment.find_children("Wind_*", "Node3D", true, false):
		var branch := node as Node3D
		_wind.append({"node": branch, "position": branch.position, "rotation": branch.rotation, "phase": _wind.size() * 2.1})
	_actors_root = Node3D.new()
	_actors_root.name = "BattleActors"
	add_child(_actors_root)
	_walls_root = Node3D.new()
	_walls_root.name = "CollisionLandmarks"
	add_child(_walls_root)
	_camera = Camera3D.new()
	_camera.name = "PortraitArenaCamera"
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_camera.keep_aspect = Camera3D.KEEP_HEIGHT
	_camera.size = 16.0
	_camera.near = 0.1
	_camera.far = 50.0
	_camera.position = CAMERA_ORIGIN
	add_child(_camera)
	_camera.look_at(Vector3.ZERO, Vector3.UP)
	_camera.current = true
	var world := WorldEnvironment.new()
	var light_environment := Environment.new()
	light_environment.background_mode = Environment.BG_COLOR
	light_environment.background_color = Color("#3e765b")
	light_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	light_environment.ambient_light_color = Color("#c6dad0")
	light_environment.ambient_light_energy = 0.3
	light_environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	world.environment = light_environment
	add_child(world)
	var sunlight := DirectionalLight3D.new()
	sunlight.name = "MeadowSun"
	sunlight.light_color = Color("#ffebcb")
	sunlight.light_energy = 0.44
	sunlight.rotation_degrees = Vector3(-48.0, -42.0, 0.0)
	sunlight.shadow_enabled = true
	sunlight.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sunlight.directional_shadow_max_distance = 34.0
	sunlight.shadow_opacity = 0.44
	sunlight.shadow_bias = 0.1
	sunlight.shadow_normal_bias = 1.0
	add_child(sunlight)
	_build_aim_preview()
	_hunter = _make_actor("hunter", "hunter", 0.95)
	_hunter.holder.position = game_to_world(Vector2(240.0, 678.0))
	_hunter.holder.position.z += _hunter.center_height * COS_PITCH / SIN_PITCH


func _build_forest_motion() -> void:
	var water := _environment.find_child("ForestSideWater", true, false) as MeshInstance3D
	var water_source := water.mesh.surface_get_material(0) as StandardMaterial3D
	var water_pigment := ShaderMaterial.new()
	water_pigment.shader = WATER_SHADER
	water_pigment.set_shader_parameter("albedo_map", water_source.albedo_texture)
	water.material_override = water_pigment
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_forest_materials.append(water_pigment)
	var ray := _environment.find_child("ForestSlantLight", true, false) as MeshInstance3D
	var light_pigment := ShaderMaterial.new()
	light_pigment.shader = LIGHT_SHADER
	ray.material_override = light_pigment
	ray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_forest_materials.append(light_pigment)
	var overhead := _environment.find_child("OverheadCanopyShadowLeaves", true, false) as MeshInstance3D
	overhead.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	var distant := _environment.find_child("DistantForestPainting", true, false) as MeshInstance3D
	var forest_source := distant.mesh.surface_get_material(0) as StandardMaterial3D
	var forest_pigment := StandardMaterial3D.new()
	forest_pigment.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	# The atlas carries baked light in the authored emission slot.
	forest_pigment.albedo_texture = forest_source.emission_texture
	distant.material_override = forest_pigment
	distant.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _build_aim_preview() -> void:
	var bead := SphereMesh.new()
	bead.radius = 0.032
	bead.height = 0.064
	bead.radial_segments = 6
	bead.rings = 3
	_aim_material = StandardMaterial3D.new()
	_aim_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_aim_material.albedo_color = ELEMENT_COLORS.fire
	_aim_material.vertex_color_use_as_albedo = true
	_aim_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	bead.material = _aim_material
	var instances := MultiMesh.new()
	instances.transform_format = MultiMesh.TRANSFORM_3D
	instances.use_colors = true
	instances.mesh = bead
	instances.instance_count = MAX_AIM_DOTS
	instances.visible_instance_count = 0
	_aim_dots = MultiMeshInstance3D.new()
	_aim_dots.name = "ComputedRicochetPreview"
	_aim_dots.multimesh = instances
	_aim_dots.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_aim_dots)
	var ring := TorusMesh.new()
	ring.inner_radius = 0.47
	ring.outer_radius = 0.495
	ring.rings = 40
	ring.ring_segments = 6
	_target_material = StandardMaterial3D.new()
	_target_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_target_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_target_material.albedo_color = Color(1.0, 0.92, 0.63, 0.8)
	ring.material = _target_material
	_target_ring = MeshInstance3D.new()
	_target_ring.name = "FirstContactTargetRing"
	_target_ring.mesh = ring
	_target_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_target_ring.visible = false
	add_child(_target_ring)


func _make_actor(id: String, kind: String, model_scale: float) -> Dictionary:
	var holder := Node3D.new()
	holder.name = id
	_actors_root.add_child(holder)
	var packed: PackedScene = _models[kind]
	var model := packed.instantiate() as Node3D
	holder.add_child(model)
	model.scale = Vector3.ONE * model_scale
	var parts: Dictionary = {}
	for part_name: String in _metadata[kind].parts:
		var part := model.find_child(part_name, true, false) as Node3D
		parts[part_name] = {"node": part, "position": part.position, "rotation": part.rotation}
	var actor := {"holder": holder, "model": model, "kind": kind, "scale": model_scale,
		"center_height": float(_metadata[kind].center_y) * model_scale,
		"parts": parts, "materials": Materials.prepare_actor(model), "flash": 0.0,
		"death": -1.0, "phase": _actors.size() * 1.7}
	if kind == "hunter":
		var animation := model.find_child("AnimationPlayer", true, false) as AnimationPlayer
		animation.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		actor.animation = animation
	return actor


func _make_hp_label() -> Label3D:
	var label := Label3D.new()
	label.font = _font
	label.font_size = 28
	label.pixel_size = 0.011
	label.modulate = Color("#35454d")
	label.outline_size = 3
	label.outline_modulate = Color("#fff7e8")
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.no_depth_test = true
	label.fixed_size = false
	label.shaded = false
	add_child(label)
	return label


func _make_status_label() -> Label3D:
	var label := _make_hp_label()
	label.font_size = 24
	label.pixel_size = 0.01
	label.outline_size = 3
	return label


func _set_level(level: Dictionary, state: Dictionary) -> void:
	for actor: Dictionary in _actors.values():
		_free_actor(actor)
	_actors.clear()
	for child in _walls_root.get_children():
		child.queue_free()
	_current_level = int(level.id)
	for wall: Dictionary in level.walls:
		var pillar: Node3D = _models.pillar.instantiate()
		_walls_root.add_child(pillar)
		pillar.scale = Vector3(float(wall.width) / PIXELS_PER_METRE, 0.65,
			float(wall.height) / (PIXELS_PER_METRE * SIN_PITCH))
		var center := Vector2(wall.x + wall.width / 2.0, wall.y + wall.height / 2.0)
		pillar.position = game_to_world(center)
		pillar.position.z += float(_metadata.pillar.height) * pillar.scale.y * COS_PITCH / SIN_PITCH
		Materials.prepare_actor(pillar)
	_sync_actors(state)


func _sync_actors(state: Dictionary) -> void:
	for enemy: Dictionary in state.enemies:
		if enemy.hp <= 0.0 or _actors.has(enemy.id):
			continue
		var actor := _make_actor(enemy.id, enemy.kind, float(enemy.radius) * 2.0 / PIXELS_PER_METRE)
		actor.hp_label = _make_hp_label()
		actor.status_label = _make_status_label()
		_actors[enemy.id] = actor


func _free_actor(actor: Dictionary) -> void:
	# Retire render instances while the caller still owns their material records.
	actor.holder.free()
	actor.hp_label.queue_free()
	actor.status_label.queue_free()


func reset_presentation() -> void:
	for actor: Dictionary in _actors.values():
		_free_actor(actor)
	_actors.clear()
	_current_level = -1
	_shoot_time = 0.0
	_release_start = 0.0
	_shake_time = 0.0
	_aim_dots.multimesh.visible_instance_count = 0
	_target_ring.visible = false
	_camera.position = CAMERA_ORIGIN


func play_events(events: Array) -> void:
	for event: Dictionary in events:
		match event.kind:
			"launch":
				_release_start = (1.0 - float(event.power)) * RELEASE_DRAW_DURATION
				_shoot_time = RELEASE_DURATION - _release_start
				_hunter.animation.play("release")
				_hunter.animation.seek(_release_start, true)
			"hit":
				if _actors.has(event.id):
					_actors[event.id].flash = 0.13
			"kill":
				if _actors.has(event.id):
					_actors[event.id].death = 0.25
			"hurt":
				_shake_time = 0.23
			"reaction":
				if event.reaction == "explosion" or event.reaction == "melt":
					_shake_time = 0.12


func render_state(level: Dictionary, state: Dictionary, angle: float, preview: bool, home_visible: bool, delta: float, power: float) -> void:
	if int(level.id) != _current_level:
		_set_level(level, state)
	_sync_actors(state)
	_clock += delta
	_shoot_time = maxf(0.0, _shoot_time - delta)
	_shake_time = maxf(0.0, _shake_time - delta)
	_camera.position = CAMERA_ORIGIN + Vector3(sin(_clock * 83.0), 0.0, cos(_clock * 69.0)) * _shake_time * 0.19
	for pigment: ShaderMaterial in _forest_materials:
		pigment.set_shader_parameter("flow_clock", _clock)
	for item: Dictionary in _wind:
		var branch: Node3D = item.node
		branch.position = item.position + Vector3(sin(_clock * 0.72 + item.phase) * 0.032, 0.0,
			cos(_clock * 0.49 + item.phase) * 0.014)
		branch.rotation = item.rotation + Vector3(0.0, sin(_clock * 0.6 + item.phase) * 0.0035, 0.0)
	_render_hunter(angle, preview, power, home_visible)
	var remove_ids: Array[String] = []
	for enemy: Dictionary in state.enemies:
		if not _actors.has(enemy.id):
			continue
		var actor: Dictionary = _actors[enemy.id]
		if enemy.hp <= 0.0:
			actor.hp_label.visible = false
			actor.status_label.visible = false
			actor.death -= delta
			var fade: float = maxf(0.0, actor.death / 0.25)
			actor.model.scale = Vector3.ONE * actor.scale * fade
			actor.model.rotation.y += delta * 4.0
			if actor.death <= 0.0:
				_free_actor(actor)
				remove_ids.append(enemy.id)
			continue
		_render_enemy(enemy, actor, delta)
	for id: String in remove_ids:
		_actors.erase(id)
	_render_preview(level, state, angle, preview and not home_visible, power)


func _render_hunter(angle: float, preview: bool, power: float, home_visible: bool) -> void:
	var model: Node3D = _hunter.model
	model.position = Vector3.ZERO
	model.rotation.y = 0.0 if home_visible else clampf(-(angle + PI / 2.0) * 0.28, -0.34, 0.34)
	var animation: AnimationPlayer = _hunter.animation
	var action := "idle"
	var time := fmod(_clock, 2.0)
	if not home_visible and _shoot_time > 0.0:
		action = "release"
		time = RELEASE_DURATION - _shoot_time
	elif not home_visible and preview and power > 0.0:
		action = "draw"
		time = power
	if animation.current_animation != action:
		animation.play(action)
	animation.seek(time, true)


func _render_enemy(enemy: Dictionary, actor: Dictionary, delta: float) -> void:
	actor.flash = maxf(0.0, actor.flash - delta)
	var frozen: bool = enemy.frozen > 0
	var phase: float = _clock * (2.4 if enemy.kind == "slime" else 1.6) + actor.phase
	var breathe := 0.0 if frozen else sin(phase)
	var model: Node3D = actor.model
	var stretch := breathe * (0.033 if enemy.kind == "slime" else 0.009)
	var hit_squash: float = sin(actor.flash / 0.13 * PI) * 0.085
	model.scale = Vector3(1.0 + stretch + hit_squash, 1.0 - stretch - hit_squash, 1.0 + stretch) * actor.scale
	model.rotation.z = 0.0 if frozen else breathe * 0.008
	model.position.y = 0.0 if frozen else (0.03 + breathe * 0.026 if enemy.kind == "boss" else breathe * 0.012)
	actor.holder.position = game_to_world(Vector2(enemy.x, enemy.y))
	actor.holder.position.z += actor.center_height * COS_PITCH / SIN_PITCH
	for part_name: String in actor.parts:
		var part: Dictionary = actor.parts[part_name]
		var node: Node3D = part.node
		node.position = part.position
		node.rotation = part.rotation
		if frozen:
			continue
		if part_name == "Head":
			node.rotation.y += breathe * 0.025
		elif "Shoulder" in part_name:
			node.position.y += breathe * 0.023 + (0.018 * enemy.charge if enemy.kind == "boss" else 0.0)
		elif part_name == "Crown":
			node.rotation.z += sin(phase * 0.74) * 0.03
	Materials.pose(actor.materials, frozen, enemy.burning > 0, actor.flash, int(enemy.charge))
	var label_point := Vector2(enemy.x, enemy.y + enemy.radius + 15.0)
	if enemy.y + enemy.radius > 574.0:
		label_point.y = enemy.y - enemy.radius - 13.0
	actor.hp_label.position = game_to_world(label_point, 0.9)
	actor.hp_label.text = str(int(enemy.hp))
	actor.hp_label.visible = true
	var status_text := ""
	var status_color := Color("#815325")
	if frozen:
		status_text = "冰封"
		status_color = Color("#245f7b")
	elif enemy.burning > 0:
		status_text = "灼烧"
		status_color = Color("#9a4935")
	elif enemy.kind == "boss":
		status_text = "暴怒" if enemy.hp <= enemy.maxHp / 2.0 else "蓄力 %s/2" % int(enemy.charge)
	actor.status_label.position = game_to_world(Vector2(enemy.x, enemy.y - enemy.radius - 16.0), 1.0)
	actor.status_label.text = status_text
	actor.status_label.modulate = status_color
	actor.status_label.visible = not status_text.is_empty()


func _render_preview(level: Dictionary, state: Dictionary, angle: float, visible_preview: bool, power: float) -> void:
	if not visible_preview or state.status != "aiming":
		_aim_dots.multimesh.visible_instance_count = 0
		_target_ring.visible = false
		return
	var preview_power := power if power > 0.0 else Tuning.MIN_LAUNCH_POWER
	var trajectory: Dictionary = Geometry.trace_aim(level, state, angle, Tuning.projectile_distance(preview_power))
	var points: Array[Vector2] = trajectory.points
	var count := 0
	var along := 10.0
	var color: Color = ELEMENT_COLORS[state.element]
	_aim_material.albedo_color = color
	for segment in range(points.size() - 1):
		var start := points[segment]
		var end := points[segment + 1]
		var length := start.distance_to(end)
		var direction := (end - start).normalized()
		while along < length and count < MAX_AIM_DOTS:
			var point := start + direction * along
			_aim_dots.multimesh.set_instance_transform(count, Transform3D(Basis.IDENTITY, game_to_world(point, 0.24)))
			_aim_dots.multimesh.set_instance_color(count, Color(1.0, 1.0, 1.0, 0.88))
			count += 1
			along += 13.0
		along -= length
	_aim_dots.multimesh.visible_instance_count = count
	_target_ring.visible = false
	if not trajectory.target_id.is_empty():
		for enemy: Dictionary in state.enemies:
			if enemy.id != trajectory.target_id:
				continue
			_target_ring.position = game_to_world(Vector2(enemy.x, enemy.y), 0.025)
			var size := float(enemy.radius) / 25.0 * (1.0 + sin(_clock * 3.0) * 0.026)
			_target_ring.scale = Vector3(size, 1.0, size / SIN_PITCH)
			_target_material.albedo_color = Color(color.r, color.g, color.b, 0.83)
			_target_ring.visible = true
			break
