class_name ArenaView
extends Node2D

const Geometry = preload("res://scripts/game_geometry.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const FONT = preload("res://assets/fonts/NotoSansSC-Semibold.ttf")
const STATE_SHADER = preload("res://assets/illustration/sprite_state.gdshader")
const RIVER_SHADER = preload("res://assets/illustration/river_flow.gdshader")
const WIND_SHADER = preload("res://assets/illustration/leaf_wind.gdshader")
const PAINT_SHADER = preload("res://assets/illustration/paint_tint.gdshader")
const ELEMENT_COLORS = {"fire": Color("d88852"), "ice": Color("649fae"), "storm": Color("9b83ba")}
const MAX_AIM_DOTS := 178
const RELEASE_DURATION := 0.36
const HIT_DURATION := 0.14
const DEATH_DURATION := 0.3

var _stage: Node2D
var _environment: Sprite2D
var _foreground: Sprite2D
var _river: Sprite2D
var _river_material: ShaderMaterial
var _bridge: Sprite2D
var _actors_root: Node2D
var _walls_root: Node2D
var _props_root: Node2D
var _props: Array[Sprite2D] = []
var _prop_textures: Dictionary = {}
var _wall_textures: Dictionary = {}
var _stone_material: ShaderMaterial
var _bridge_material: ShaderMaterial
var _ground_marks: Node2D
var _overlay: Node2D
var _leaf_texture: Texture2D
var _manifest: Dictionary
var _textures: Dictionary = {}
var _actors: Dictionary = {}
var _hunter: Dictionary
var _foliage: Array = []
var _aim_points := PackedVector2Array()
var _target: Dictionary = {}
var _element := "fire"
var _clock := 0.0
var _shoot_time := 0.0
var _shake_time := 0.0
var _current_level := -1
var _current_theme := ""
var _show_drifting_leaves := false


func get_stage() -> Node2D:
	return _stage


func setup(level: Dictionary, state: Dictionary) -> void:
	_manifest = JSON.parse_string(FileAccess.get_file_as_string("res://assets/illustration/manifest.json"))
	for kind: String in _manifest.characters:
		var frames: Dictionary = {}
		for action: String in _manifest.characters[kind].frames:
			frames[action] = load(_manifest.characters[kind].frames[action]) as Texture2D
		_textures[kind] = frames
	_leaf_texture = load(_manifest.leaf.path) as Texture2D
	_build_scene()
	_set_level(level, state)


func _empty_plate(node_name: String, depth: int) -> Sprite2D:
	var sprite := Sprite2D.new()
	sprite.name = node_name
	sprite.centered = false
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	sprite.z_index = depth
	_stage.add_child(sprite)
	return sprite


func _plate(path: String, node_name: String, depth: int, raster_scale: float) -> Sprite2D:
	var sprite := _empty_plate(node_name, depth)
	sprite.texture = load(path) as Texture2D
	sprite.scale = Vector2.ONE / raster_scale
	return sprite


func _paint_material() -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = PAINT_SHADER
	return material


func _build_scene() -> void:
	_stage = Node2D.new()
	_stage.name = "IllustratedStage"
	add_child(_stage)
	_environment = _empty_plate("PaintedChapterLandscape", -20)
	_build_river()
	_foreground = _empty_plate("PaintedChapterForeground", 6)
	_build_foliage()
	_build_props()
	_stone_material = _paint_material()
	for kind: String in _manifest.stones.parts:
		_wall_textures[kind] = load(_manifest.stones.parts[kind].path) as Texture2D
	_render_environment()
	_ground_marks = Node2D.new()
	_ground_marks.name = "ContactShadowsAndTarget"
	_ground_marks.z_index = -6
	_stage.add_child(_ground_marks)
	_ground_marks.draw.connect(_draw_ground)
	_actors_root = Node2D.new()
	_actors_root.name = "IllustratedActors"
	_actors_root.z_index = 1
	_stage.add_child(_actors_root)
	_walls_root = Node2D.new()
	_walls_root.name = "PaintedCollisionLandmarks"
	_walls_root.z_index = -4
	_stage.add_child(_walls_root)
	_overlay = Node2D.new()
	_overlay.name = "AimAndAmbientLeaves"
	_overlay.z_index = 8
	_stage.add_child(_overlay)
	_overlay.draw.connect(_draw_overlay)
	_hunter = _make_actor("hunter", "hunter", float(_manifest.characters.hunter.display_scale))
	_hunter.holder.position = Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y)
	_hunter.holder.z_index = 3


func _build_river() -> void:
	var spec: Dictionary = _manifest.environment.river
	_river = _plate(spec.path, "FlowingPaintedRiver", -19, float(spec.raster_scale))
	_river_material = ShaderMaterial.new()
	_river_material.shader = RIVER_SHADER
	_river_material.set_shader_parameter("flow_coordinates", load(spec.coordinates_path) as Texture2D)
	_river_material.set_shader_parameter("reflection_paint", load(spec.reflection_path) as Texture2D)
	_river_material.set_shader_parameter("flow_length", float(spec.flow_length))
	_river.material = _river_material
	var bridge: Dictionary = _manifest.environment.bridge
	_bridge = _plate(bridge.path, "FixedWoodenFootbridge", -18, float(bridge.raster_scale))
	_bridge.position = Vector2(bridge.origin[0], bridge.origin[1])
	_bridge_material = _paint_material()
	_bridge.material = _bridge_material


func _build_props() -> void:
	_props_root = Node2D.new()
	_props_root.name = "InstancedEnvironmentProps"
	_stage.add_child(_props_root)
	for kind: String in _manifest.environment.prop_assets:
		_prop_textures[kind] = load(_manifest.environment.prop_assets[kind].path) as Texture2D
	var capacity := 0
	for theme: Dictionary in _manifest.environment.themes.values():
		capacity = maxi(capacity, theme.props.size())
	for index in range(capacity):
		var sprite := Sprite2D.new()
		sprite.name = "EnvironmentProp_%d" % index
		sprite.centered = false
		sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		sprite.hide()
		_props_root.add_child(sprite)
		_props.append(sprite)


func _set_theme(theme_id: String) -> void:
	if theme_id == _current_theme:
		return
	var theme: Dictionary = _manifest.environment.themes[theme_id]
	_current_theme = theme_id
	_environment.texture = load(theme.background) as Texture2D
	_environment.scale = Vector2.ONE / float(theme.background_raster_scale)
	_foreground.texture = load(theme.foreground) as Texture2D
	_foreground.scale = Vector2.ONE / float(theme.foreground_raster_scale)
	_river_material.set_shader_parameter("water_color", Color(theme.palette.water))
	_bridge_material.set_shader_parameter("paint_color", Color(theme.palette.bridge))
	_stone_material.set_shader_parameter("paint_color", Color(theme.palette.stone))
	_show_drifting_leaves = "bough_left" in theme.foliage_kinds or "bough_right" in theme.foliage_kinds
	for plant: Dictionary in _foliage:
		plant.node.visible = plant.kind in theme.foliage_kinds
		plant.material.set_shader_parameter("foliage_color", Color(theme.palette.foliage))
	for index in range(_props.size()):
		var sprite := _props[index]
		sprite.visible = index < theme.props.size()
		if not sprite.visible:
			continue
		var placement: Dictionary = theme.props[index]
		var asset: Dictionary = _manifest.environment.prop_assets[placement.kind]
		sprite.texture = _prop_textures[placement.kind]
		sprite.offset = -Vector2(asset.pivot[0], asset.pivot[1]) * float(asset.raster_scale)
		sprite.scale = Vector2.ONE * float(placement.scale) / float(asset.raster_scale)
		sprite.position = Vector2(placement.position[0], placement.position[1])
		sprite.rotation = float(placement.rotation)
		sprite.z_index = int(placement.z_index)
		sprite.modulate = Color(placement.tint)
		sprite.set_meta("kind", placement.kind)


func _build_foliage() -> void:
	var textures: Dictionary = {}
	for kind: String in _manifest.environment.foliage_assets:
		var asset: Dictionary = _manifest.environment.foliage_assets[kind]
		textures[kind] = load(asset.path) as Texture2D
	for placement: Dictionary in _manifest.environment.foliage:
		var spec: Dictionary = _manifest.environment.foliage_assets[placement.kind]
		var holder := Node2D.new()
		holder.name = "Swaying_%s_%d" % [placement.kind, _foliage.size()]
		holder.position = Vector2(placement.position[0], placement.position[1])
		holder.z_index = int(placement.z_index)
		_stage.add_child(holder)
		var sprite := Sprite2D.new()
		sprite.texture = textures[placement.kind]
		sprite.centered = false
		sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		var size: float = placement.scale
		sprite.scale = Vector2.ONE * size / float(_manifest.raster_scale)
		sprite.position = -Vector2(spec.pivot[0], spec.pivot[1]) * size
		var wind := ShaderMaterial.new()
		wind.shader = WIND_SHADER
		wind.set_shader_parameter("wind_phase", float(placement.phase))
		wind.set_shader_parameter("source_size", Vector2(spec.canvas[0], spec.canvas[1]))
		wind.set_shader_parameter("root_uv", Vector2(spec.pivot[0], spec.pivot[1]) / Vector2(spec.canvas[0], spec.canvas[1]))
		sprite.material = wind
		holder.add_child(sprite)
		_foliage.append({"node": holder, "body": sprite, "material": wind, "kind": placement.kind,
			"base_rotation": float(placement.rotation), "sway": float(placement.sway), "phase": float(placement.phase)})


func _render_environment() -> void:
	_river_material.set_shader_parameter("motion_time", _clock)
	for plant: Dictionary in _foliage:
		var breeze := sin(_clock * 0.62 + plant.phase) * 0.74
		breeze += sin(_clock * 1.2 + plant.phase * 0.61) * 0.26
		plant.node.rotation = plant.base_rotation + breeze * plant.sway
		plant.material.set_shader_parameter("motion_time", _clock)


func _make_actor(id: String, kind: String, display_scale: float) -> Dictionary:
	var spec: Dictionary = _manifest.characters[kind]
	var holder := Node2D.new()
	holder.name = id.validate_node_name()
	_actors_root.add_child(holder)
	var model := Node2D.new()
	model.name = "Pose"
	holder.add_child(model)
	var body := Sprite2D.new()
	body.name = "PaintedBody"
	body.texture = _textures[kind].idle
	body.centered = false
	body.scale = Vector2.ONE * display_scale / float(_manifest.raster_scale)
	body.position = -Vector2(spec.pivot[0], spec.pivot[1]) * display_scale
	body.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	var material := ShaderMaterial.new()
	material.shader = STATE_SHADER
	body.material = material
	model.add_child(body)
	return {"holder": holder, "model": model, "body": body, "kind": kind,
		"material": material, "phase": _actors.size() * 2.31, "flash": 0.0, "death": 0.0,
		"action": "idle", "display_scale": display_scale}


func _set_pose(actor: Dictionary, action: String) -> void:
	if actor.action == action:
		return
	actor.body.texture = _textures[actor.kind][action]
	actor.action = action


func _set_level(level: Dictionary, state: Dictionary) -> void:
	for actor: Dictionary in _actors.values():
		actor.holder.free()
	_actors.clear()
	for child: Node in _walls_root.get_children():
		child.free()
	_current_level = int(level.id)
	_set_theme(level.theme)
	for wall: Dictionary in level.walls:
		var landmark := Node2D.new()
		landmark.name = wall.id.validate_node_name()
		landmark.position = Vector2(wall.x, wall.y)
		landmark.set_meta("collision_bounds", Rect2(landmark.position, Vector2(wall.width, wall.height)))
		_walls_root.add_child(landmark)
		_build_stone_column(landmark, Vector2(wall.width, wall.height))
	_sync_actors(state)


func _stone_piece(parent: Node2D, kind: String, rect: Rect2, mirror: bool) -> void:
	var sprite := Sprite2D.new()
	sprite.name = "%s_%d" % [kind, parent.get_child_count()]
	sprite.texture = _wall_textures[kind]
	sprite.centered = false
	sprite.position = rect.position
	sprite.scale = rect.size / sprite.texture.get_size()
	sprite.flip_h = mirror
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	sprite.material = _stone_material
	parent.add_child(sprite)


func _build_stone_column(landmark: Node2D, size: Vector2) -> void:
	var columns := maxi(1, ceili(size.x / 54.0))
	var width := size.x / float(columns)
	var cap_height := minf(14.0, size.y * 0.18)
	var base_height := minf(14.0, size.y * 0.18)
	var middle_height := size.y - cap_height - base_height
	var rows := maxi(1, ceili(middle_height / 18.0))
	var row_height := middle_height / float(rows)
	for column in range(columns):
		var x := float(column) * width
		_stone_piece(landmark, "cap", Rect2(x, 0, width, cap_height), column % 2 == 1)
		for row in range(rows):
			_stone_piece(landmark, "course", Rect2(x, cap_height + row * row_height, width, row_height), (row + column) % 2 == 1)
		_stone_piece(landmark, "base", Rect2(x, size.y - base_height, width, base_height), column % 2 == 0)


func _label(width: float, font_size: int, chip: bool) -> Label:
	var label := Label.new()
	label.size = Vector2(width, 20.0)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.add_theme_font_override("font", FONT)
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", Color("354f49"))
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if chip:
		var box := StyleBoxFlat.new()
		box.bg_color = Color(0.96, 0.94, 0.81, 0.94)
		box.border_color = Color(0.32, 0.45, 0.36, 0.28)
		box.set_border_width_all(1)
		box.set_corner_radius_all(7)
		label.add_theme_stylebox_override("normal", box)
	else:
		label.add_theme_color_override("font_outline_color", Color("fff4d7"))
		label.add_theme_constant_override("outline_size", 3)
	return label


func _sync_actors(state: Dictionary) -> void:
	for enemy: Dictionary in state.enemies:
		if enemy.hp <= 0.0 or _actors.has(enemy.id):
			continue
		var canvas_width: float = _manifest.characters[enemy.kind].canvas[0]
		var display_scale: float = float(enemy.radius) * (2.8 if enemy.kind == "boss" else 2.65) / canvas_width
		var actor := _make_actor(enemy.id, enemy.kind, display_scale)
		actor.hp_label = _label(28.0, 12, true)
		actor.status_label = _label(100.0, 11, false)
		actor.holder.add_child(actor.hp_label)
		actor.holder.add_child(actor.status_label)
		actor.radius = float(enemy.radius)
		actor.holder.position = Vector2(enemy.x, enemy.y)
		_actors[enemy.id] = actor


func reset_presentation() -> void:
	_shoot_time = 0.0
	_shake_time = 0.0
	_stage.position = Vector2.ZERO
	_aim_points.clear()
	_target = {}
	for actor: Dictionary in _actors.values():
		actor.holder.free()
	_actors.clear()
	_ground_marks.queue_redraw()
	_overlay.queue_redraw()


func play_events(events: Array) -> void:
	for event: Dictionary in events:
		match event.kind:
			"launch":
				_shoot_time = RELEASE_DURATION
			"hit":
				if _actors.has(event.id):
					_actors[event.id].flash = HIT_DURATION
			"kill":
				if _actors.has(event.id):
					_actors[event.id].death = DEATH_DURATION
			"hurt":
				_shake_time = 0.23
			"reaction":
				if event.reaction in ["explosion", "melt"]:
					_shake_time = 0.12


func render_state(level: Dictionary, state: Dictionary, angle: float, preview: bool, home_visible: bool, delta: float, power: float) -> void:
	if int(level.id) != _current_level:
		_set_level(level, state)
	_sync_actors(state)
	_clock += delta
	_shoot_time = maxf(0.0, _shoot_time - delta)
	_shake_time = maxf(0.0, _shake_time - delta)
	_stage.position = Vector2(sin(_clock * 83.0), cos(_clock * 69.0)) * _shake_time * 6.0
	_render_environment()
	_render_hunter(angle, preview, power, home_visible)
	var remove_ids: Array[String] = []
	for enemy: Dictionary in state.enemies:
		if not _actors.has(enemy.id):
			continue
		var actor: Dictionary = _actors[enemy.id]
		if enemy.hp <= 0.0:
			actor.hp_label.hide()
			actor.status_label.hide()
			actor.death -= delta
			var remaining: float = maxf(0.0, actor.death / DEATH_DURATION)
			actor.model.scale = Vector2.ONE * (0.65 + remaining * 0.35)
			actor.model.modulate.a = remaining
			actor.model.position.y -= delta * 24.0
			if actor.death <= 0.0:
				actor.holder.free()
				remove_ids.append(enemy.id)
			continue
		_render_enemy(enemy, actor, delta)
	for id: String in remove_ids:
		_actors.erase(id)
	_render_preview(level, state, angle, preview and not home_visible, power)
	_ground_marks.queue_redraw()
	_overlay.queue_redraw()


func _render_hunter(angle: float, preview: bool, power: float, home_visible: bool) -> void:
	var action := "idle"
	if not home_visible and _shoot_time > 0.0:
		action = "release"
	elif not home_visible and preview and power > 0.0:
		action = "draw" if power >= 0.58 else "draw_half"
	_set_pose(_hunter, action)
	_hunter.model.rotation = 0.0 if home_visible else clampf((angle + PI / 2.0) * 0.09, -0.10, 0.10)
	var breathe := sin(_clock * 2.1) * 0.008
	var pull := power * 0.035 if action in ["draw", "draw_half"] else 0.0
	var recoil := sin(_shoot_time / RELEASE_DURATION * PI) * 0.06
	_hunter.model.scale = Vector2(1.0 + breathe + recoil, 1.0 - breathe - pull - recoil)
	var spec: Dictionary = _manifest.characters.hunter
	var feet := (Vector2(spec.feet[0], spec.feet[1]) - Vector2(spec.pivot[0], spec.pivot[1])) * float(spec.display_scale)
	_hunter.model.position = feet - _hunter.model.transform.basis_xform(feet)


func _render_enemy(enemy: Dictionary, actor: Dictionary, delta: float) -> void:
	actor.flash = maxf(0.0, actor.flash - delta)
	var frozen: bool = enemy.frozen > 0
	var phase: float = _clock * (2.2 if enemy.kind == "slime" else 1.5) + actor.phase
	var breathe := 0.0 if frozen else sin(phase)
	var stretch := breathe * (0.035 if enemy.kind == "slime" else 0.012)
	var hit: float = sin(actor.flash / HIT_DURATION * PI) * 0.11
	actor.model.scale = Vector2(1.0 + stretch + hit, 1.0 - stretch - hit)
	actor.model.rotation = 0.0 if frozen else breathe * 0.017
	actor.model.position.y = 0.0 if frozen else breathe * (2.2 if enemy.kind == "boss" else 0.9)
	actor.holder.position = Vector2(enemy.x, enemy.y)
	var blink: bool = not frozen and enemy.kind != "barrel" and fmod(_clock + actor.phase, 4.6) > 4.43
	_set_pose(actor, "blink" if blink else "idle")
	actor.material.set_shader_parameter("frozen", 1.0 if frozen else 0.0)
	actor.material.set_shader_parameter("burning", 1.0 if enemy.burning > 0 else 0.0)
	actor.material.set_shader_parameter("hit_flash", actor.flash / HIT_DURATION)
	actor.material.set_shader_parameter("core_charge", float(enemy.charge) / 2.0 if enemy.kind == "boss" else 0.0)
	actor.hp_label.position = Vector2(-14.0, enemy.radius + 3.0)
	if enemy.y + enemy.radius > 590.0:
		actor.hp_label.position.y = -enemy.radius - 22.0
	actor.hp_label.text = str(int(enemy.hp))
	actor.hp_label.show()
	var status_text := ""
	var status_color := Color("795b36")
	if frozen:
		status_text = "冰封"
		status_color = Color("416f85")
	elif enemy.burning > 0:
		status_text = "灼烧"
		status_color = Color("a5563f")
	elif enemy.kind == "boss":
		status_text = "暴怒" if enemy.hp <= enemy.maxHp / 2.0 else "蓄力 %s/2" % int(enemy.charge)
	actor.status_label.position = Vector2(-50.0, -enemy.radius - 28.0)
	actor.status_label.text = status_text
	actor.status_label.add_theme_color_override("font_color", status_color)
	actor.status_label.visible = not status_text.is_empty()


func _render_preview(level: Dictionary, state: Dictionary, angle: float, visible_preview: bool, power: float) -> void:
	_aim_points.clear()
	_target = {}
	_element = state.element
	if not visible_preview or state.status != "aiming":
		return
	var preview_power := power if power > 0.0 else Tuning.MIN_LAUNCH_POWER
	var trajectory: Dictionary = Geometry.trace_aim(level, state, angle, Tuning.projectile_distance(preview_power))
	var points: Array[Vector2] = trajectory.points
	var along := 10.0
	for segment in range(points.size() - 1):
		var start := points[segment]
		var end := points[segment + 1]
		var length := start.distance_to(end)
		var direction := (end - start).normalized()
		while along < length and _aim_points.size() < MAX_AIM_DOTS:
			_aim_points.append(start + direction * along)
			along += 13.0
		along -= length
	if not trajectory.target_id.is_empty():
		for enemy: Dictionary in state.enemies:
			if enemy.id == trajectory.target_id:
				_target = {"point": Vector2(enemy.x, enemy.y), "radius": float(enemy.radius)}
				break


func _ellipse(canvas: Node2D, center: Vector2, size: Vector2, color: Color) -> void:
	canvas.draw_set_transform(center, 0.0, size)
	canvas.draw_circle(Vector2.ZERO, 1.0, color)
	canvas.draw_set_transform(Vector2.ZERO)


func _draw_ground() -> void:
	for actor: Dictionary in _actors.values():
		var radius: float = actor.radius
		_ellipse(_ground_marks, actor.holder.position + Vector2(2.0, radius * 0.72),
			Vector2(radius * 0.93, radius * 0.30), Color(0.25, 0.37, 0.29, 0.15 * actor.model.modulate.a))
	_ellipse(_ground_marks, Vector2(Tuning.LAUNCH_X + 2.0, Tuning.LAUNCH_Y + 35.0), Vector2(24, 6), Color(0.25, 0.37, 0.29, 0.18))
	if not _target.is_empty():
		var color: Color = ELEMENT_COLORS[_element]
		color.a = 0.85
		_ground_marks.draw_arc(_target.point, _target.radius + 6.0, 0.0, TAU, 48, color, 1.5, true)


func _draw_overlay() -> void:
	var color: Color = ELEMENT_COLORS[_element]
	for index in range(_aim_points.size()):
		color.a = 0.86 if index % 3 == 0 else 0.56
		_overlay.draw_circle(_aim_points[index], 2.05 if index % 3 == 0 else 1.45, color, true, -1.0, true)
	if not _show_drifting_leaves:
		return
	for index in range(5):
		var drift := fmod(_clock * (9.0 + index) + index * 139.0, 740.0)
		var side := 12.0 + index % 2 * 451.0
		var point := Vector2(side + sin(_clock * 0.6 + index) * 7.0, drift + 30.0)
		_overlay.draw_set_transform(point, sin(_clock + index) * 0.5 + 0.6)
		_overlay.draw_texture_rect(_leaf_texture, Rect2(-6, -4, 12, 8), false, Color(1, 1, 1, 0.76))
	_overlay.draw_set_transform(Vector2.ZERO)
