class_name CombatEffects
extends Node2D

const Tuning = preload("res://scripts/combat_tuning.gd")
const FONT = preload("res://assets/fonts/NotoSansSC-Semibold.ttf")
const COLORS := {"fire": Color("de9456"), "ice": Color("71aebc"), "storm": Color("a38ac3"), "dust": Color("a9b49a")}
const MAX_PROJECTILES := 8
const MAX_STROKES := 40
const MAX_LABELS := 18
const MAX_FROZEN_FACETS := 64
const TRAIL_TIME := 0.30
const MAX_TRAIL_POINTS := 36
const FLIGHT_PHASE_STEP := 5
const PARTICLE_LIMITS := {"ember": 96, "crystal": 80, "spark": 64, "dust": 48}

var _textures: Dictionary = {}
var _flight_animations: Dictionary = {}
var _flight_textures: Dictionary = {}
var _rng := RandomNumberGenerator.new()
var _pools: Dictionary = {}
var _projectiles: Array = []
var _frozen_facets: Array = []
var _strokes: Array = []
var _trails: Dictionary = {}
var _labels: Array = []
var _burn_timers: Dictionary = {}
var _state: Dictionary = {}
var _clock := 0.0
var _charge_clock := 0.0
var _label_serial := 0


func setup() -> void:
	_rng.seed = 1847
	for element: String in ["fire", "ice", "spark", "impact"]:
		_textures[element] = load("res://assets/illustration/fx_%s.png" % element) as Texture2D
	var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/illustration/manifest.json"))
	_flight_animations = manifest.flight_animations
	for element: String in _flight_animations:
		_flight_textures[element] = load(_flight_animations[element].path) as Texture2D
	for kind: String in PARTICLE_LIMITS:
		_pools[kind] = {"particles": []}
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


func reset() -> void:
	for pool: Dictionary in _pools.values():
		pool.particles.clear()
	for item: Dictionary in _labels:
		item.node.free()
	_labels.clear()
	_projectiles.clear()
	_frozen_facets.clear()
	_trails.clear()
	_strokes.clear()
	_burn_timers.clear()
	_charge_clock = 0.0
	_state = {}
	queue_redraw()


func play_events(events: Array, state: Dictionary) -> void:
	_state = state
	for event: Dictionary in events:
		match event.kind:
			"launch":
				var point := Vector2(event.x, event.y)
				_emit(point, event.element, 15, 1.6)
				_pulse(point, event.element, 22.0, 0.25, 1.9)
			"bounce":
				var point := Vector2(event.x, event.y)
				_emit(point, event.element, 8, 1.4)
				_impact(point, event.element, 31.0, 0.24)
			"hit":
				var point := Vector2(event.x, event.y)
				_emit(point, event.element, 7, 1.8)
				_pulse(point, event.element, 22.0, 0.24, 1.5)
				_impact(point, event.element, 49.0, 0.31)
				_damage_label(event)
			"chain":
				_lightning(Vector2(event.from.x, event.from.y), Vector2(event.to.x, event.to.y))
			"reaction":
				_reaction(event)
			"kill":
				var point := Vector2(event.x, event.y)
				_emit(point, event.element, 12, 2.2)
				_dust(point, 8, 1.4)
				_pulse(point, event.element, 32.0, 0.36, 2.0)
			"hurt":
				_hurt(bool(event.boss))
			"complete":
				var point := Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y)
				_emit(point, "storm", 25, 2.1)
				_pulse(point, "storm", 45.0, 0.6, 2.2)


func _emit(point: Vector2, element: String, count: int, speed: float, flow: Vector2 = Vector2.ZERO) -> void:
	var kind: String = {"fire": "ember", "ice": "crystal", "storm": "spark"}[element]
	var pool: Dictionary = _pools[kind]
	for _index in range(mini(count, PARTICLE_LIMITS[kind] - pool.particles.size())):
		var angle := _rng.randf_range(0.0, TAU)
		var outward := _rng.randf_range(speed * 8.0, speed * 34.0)
		var lifetime := _rng.randf_range(0.22, 0.52)
		pool.particles.append({"position": point - flow.normalized() * 8.0,
			"velocity": Vector2(cos(angle), sin(angle)) * outward - flow * 0.14,
			"life": lifetime, "max_life": lifetime, "size": _rng.randf_range(5.0, 12.0),
			"rotation": _rng.randf_range(-PI, PI), "spin": _rng.randf_range(-4.0, 4.0)})


func _dust(point: Vector2, count: int, speed: float) -> void:
	var pool: Dictionary = _pools.dust
	for _index in range(mini(count, PARTICLE_LIMITS.dust - pool.particles.size())):
		var angle := _rng.randf_range(0.0, TAU)
		var lifetime := _rng.randf_range(0.3, 0.65)
		pool.particles.append({"position": point, "velocity": Vector2(cos(angle), sin(angle)) * speed * 26.0,
			"life": lifetime, "max_life": lifetime, "size": _rng.randf_range(4.0, 9.0),
			"rotation": 0.0, "spin": 0.0})


func _store_stroke(stroke: Dictionary) -> void:
	if _strokes.size() == MAX_STROKES:
		_strokes.pop_front()
	_strokes.append(stroke)


func _pulse(point: Vector2, element: String, radius: float, duration: float, width: float) -> void:
	_store_stroke({"kind": "ring", "point": point, "radius": radius, "color": COLORS[element],
		"life": duration, "max_life": duration, "width": width})


func _impact(point: Vector2, element: String, size: float, duration: float) -> void:
	_store_stroke({"kind": "impact", "point": point, "size": size, "color": COLORS[element],
		"life": duration, "max_life": duration, "rotation": _rng.randf_range(-PI, PI)})


func _lightning(start: Vector2, end: Vector2) -> void:
	var perpendicular := (end - start).orthogonal().normalized()
	var points := PackedVector2Array()
	for index in range(9):
		var t := float(index) / 8.0
		points.append(start.lerp(end, t) + perpendicular * _rng.randf_range(-7.0, 7.0) * sin(t * PI))
	_store_stroke({"kind": "line", "points": points, "color": COLORS.storm,
		"life": 0.22, "max_life": 0.22, "width": 2.7})
	for index in [3, 5]:
		_store_stroke({"kind": "line", "points": PackedVector2Array([points[index], points[index] + perpendicular * 14.0]),
			"color": COLORS.storm, "life": 0.15, "max_life": 0.15, "width": 1.2})


func _reaction(event: Dictionary) -> void:
	var point := Vector2(event.x, event.y)
	match event.reaction:
		"melt":
			_emit(point, "fire", 24, 2.5)
			_emit(point, "ice", 12, 2.0)
			_pulse(point, "fire", Tuning.FIRE_RADIUS, 0.46, 2.2)
			_float_label("融爆", point, Color("a75f37"), "", 19)
		"shatter":
			_emit(point, "ice", 26, 3.0)
			_emit(point, "storm", 9, 1.6)
			_pulse(point, "ice", 43.0, 0.34, 1.8)
			_float_label("碎冰", point, Color("4c8ca3"), "", 19)
		"explosion":
			_emit(point, "fire", 36, 3.0)
			_dust(point, 16, 2.0)
			_pulse(point, "fire", Tuning.BARREL_RADIUS, 0.5, 2.4)
			_float_label("引爆", point, Color("a75f37"), "", 19)


func _hurt(boss: bool) -> void:
	var player := Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y)
	_pulse(player, "fire", 38.0, 0.35, 2.0)
	_dust(player, 10, 1.6)
	_float_label("−1", player + Vector2(28.0, 0.0), Color("b35744"), "hunter", 22)
	if not boss:
		return
	for enemy: Dictionary in _state.enemies:
		if enemy.kind == "boss" and enemy.hp > 0:
			_lightning(Vector2(enemy.x, enemy.y), player)
			break


func _damage_label(event: Dictionary) -> void:
	for item: Dictionary in _labels:
		if item.id == event.id and item.element == event.element and item.damage > 0 and item.life > 0.43:
			item.damage += int(event.damage)
			item.node.text = "−%d" % int(item.damage)
			return
	var item := _float_label("−%d" % int(event.damage), Vector2(event.x, event.y), COLORS[event.element].darkened(0.24), event.id, 17)
	item.damage = int(event.damage)
	item.element = event.element


func _float_label(text: String, point: Vector2, color: Color, id: String, font_size: int) -> Dictionary:
	if _labels.size() == MAX_LABELS:
		_labels.pop_front().node.free()
	_label_serial += 1
	var label := Label.new()
	label.name = "CombatText"
	label.text = text
	label.size = Vector2(110, 32)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_override("font", FONT)
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", color)
	label.add_theme_color_override("font_outline_color", Color("fff4d7"))
	label.add_theme_constant_override("outline_size", 3)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.z_index = 20
	add_child(label)
	var item := {"node": label, "point": point + Vector2((_label_serial % 3 - 1) * 8.0, -42.0),
		"life": 0.65, "max_life": 0.65, "id": id, "damage": 0, "element": ""}
	label.position = item.point - Vector2(55, 0)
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
	for stroke: Dictionary in _strokes:
		stroke.life -= delta
	_strokes = _strokes.filter(func(stroke: Dictionary) -> bool: return stroke.life > 0.0)
	queue_redraw()


func _sync_projectiles(state: Dictionary, delta: float) -> void:
	_projectiles.clear()
	var live_ids: Array = []
	for projectile: Dictionary in state.projectiles.slice(0, MAX_PROJECTILES):
		var point := Vector2(projectile.x, projectile.y)
		var velocity := Vector2(projectile.vx, projectile.vy)
		live_ids.append(projectile.id)
		if not _trails.has(projectile.id):
			_trails[projectile.id] = {"points": [], "element": projectile.element, "emit": 0.0, "age": 0.0}
		var trail: Dictionary = _trails[projectile.id]
		trail.age += delta
		var animation: Dictionary = _flight_animations[projectile.element]
		var frame_index := (floori(float(trail.age) * float(animation.fps)) + int(projectile.id) * FLIGHT_PHASE_STEP) % int(animation.frame_count)
		_projectiles.append({"point": point, "element": projectile.element, "id": projectile.id,
			"direction": velocity.angle(), "speed": velocity.length(), "age": trail.age, "frame_index": frame_index})
		if delta > 0.0:
			if trail.points.size() == MAX_TRAIL_POINTS:
				trail.points.pop_front()
			trail.points.append({"point": point, "life": TRAIL_TIME})
			trail.emit -= delta
			if trail.emit <= 0.0:
				trail.emit = 0.055
				_emit(point, projectile.element, 2, 0.25, velocity)
	for id: Variant in _trails.keys():
		var trail: Dictionary = _trails[id]
		for item: Dictionary in trail.points:
			item.life -= delta
		trail.points = trail.points.filter(func(item: Dictionary) -> bool: return item.life > 0.0)
		if id not in live_ids and trail.points.is_empty():
			_trails.erase(id)


func _status_effects(state: Dictionary, delta: float) -> void:
	_frozen_facets.clear()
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
			if _frozen_facets.size() == MAX_FROZEN_FACETS:
				break
			var angle := float(index) / 5.0 * TAU + 0.3
			_frozen_facets.append({"point": point + Vector2(cos(angle), sin(angle)) * float(enemy.radius) * 0.83,
				"size": float(enemy.radius) * (0.56 if index % 2 == 0 else 0.43), "angle": angle * 0.35})
	for id: Variant in _burn_timers.keys():
		if id not in living_ids:
			_burn_timers.erase(id)


func _update_particles(delta: float) -> void:
	for kind: String in _pools:
		var pool: Dictionary = _pools[kind]
		for particle: Dictionary in pool.particles:
			particle.life -= delta
			particle.velocity.y -= delta * (18.0 if kind != "dust" else 4.0)
			particle.position += particle.velocity * delta
			particle.rotation += particle.spin * delta
		pool.particles = pool.particles.filter(func(particle: Dictionary) -> bool: return particle.life > 0.0)


func _update_labels(delta: float) -> void:
	for item: Dictionary in _labels:
		item.life -= delta
		var elapsed: float = 1.0 - item.life / item.max_life
		item.node.position = item.point - Vector2(55, elapsed * 23.0)
		item.node.modulate.a = clampf(item.life / 0.2, 0.0, 1.0)
		item.node.scale = Vector2.ONE * (1.0 + sin(minf(elapsed * 5.0, 1.0) * PI) * 0.1)
		if item.life <= 0.0:
			item.node.free()
	_labels = _labels.filter(func(item: Dictionary) -> bool: return item.life > 0.0)


func _paint(element: String, point: Vector2, size: float, angle: float, alpha: float, tint: Color = Color.WHITE) -> void:
	draw_set_transform(point, angle)
	tint.a = alpha
	draw_texture_rect(_textures[element], Rect2(-Vector2.ONE * size * 0.5, Vector2.ONE * size), false, tint)
	draw_set_transform(Vector2.ZERO)


func _draw_projectile(projectile: Dictionary) -> void:
	var animation: Dictionary = _flight_animations[projectile.element]
	var frame_size := Vector2(animation.frame_size[0], animation.frame_size[1]) * float(animation.raster_scale)
	var columns := int(animation.columns)
	var index := int(projectile.frame_index)
	var origin := Vector2(index % columns, floori(float(index) / columns)) * frame_size
	var scale_factor := float(animation.display_scale) / float(animation.raster_scale)
	var pivot := Vector2(animation.pivot[0], animation.pivot[1]) * float(animation.raster_scale)
	var speed_blend := clampf((float(projectile.speed) - Tuning.MIN_PROJECTILE_SPEED) / (Tuning.MAX_PROJECTILE_SPEED - Tuning.MIN_PROJECTILE_SPEED), 0.0, 1.0)
	var flow_scale := Vector2(lerpf(0.94, 1.08, speed_blend), 1.0)
	draw_set_transform(projectile.point, projectile.direction, flow_scale)
	draw_texture_rect_region(_flight_textures[projectile.element], Rect2(-pivot * scale_factor, frame_size * scale_factor), Rect2(origin, frame_size))
	draw_set_transform(Vector2.ZERO)


func _draw() -> void:
	for trail: Dictionary in _trails.values():
		if trail.points.size() < 2:
			continue
		var points := PackedVector2Array()
		var colors := PackedColorArray()
		for item: Dictionary in trail.points:
			points.append(item.point)
			var color: Color = COLORS[trail.element]
			color.a = item.life / TRAIL_TIME * 0.62
			colors.append(color)
		draw_polyline_colors(points, colors, 6.5, true)
		for index in range(colors.size()):
			colors[index] = colors[index].lightened(0.52)
		draw_polyline_colors(points, colors, 2.0, true)
	for stroke: Dictionary in _strokes:
		var remaining: float = stroke.life / stroke.max_life
		var color: Color = stroke.color
		color.a = remaining * 0.8
		if stroke.kind == "line":
			draw_polyline(stroke.points, color, stroke.width * (0.4 + remaining * 0.6), true)
			draw_polyline(stroke.points, Color(1.0, 0.96, 0.86, remaining), stroke.width * 0.3, true)
		elif stroke.kind == "impact":
			var size: float = stroke.size * lerpf(0.38, 1.0, 1.0 - pow(remaining, 2.0))
			_paint("impact", stroke.point, size, stroke.rotation, remaining, color.lightened(0.45))
		else:
			var radius: float = lerpf(6.0, stroke.radius, 1.0 - pow(remaining, 3.0))
			draw_arc(stroke.point, radius, 0.0, TAU, 40, color, stroke.width * remaining, true)
	for kind: String in _pools:
		for particle: Dictionary in _pools[kind].particles:
			var remaining: float = particle.life / particle.max_life
			var size: float = particle.size * (0.4 + remaining * 0.6)
			if kind == "dust":
				draw_circle(particle.position, size * (1.4 - remaining * 0.4), Color(0.67, 0.71, 0.60, remaining * 0.16), true, -1.0, true)
			else:
				var element: String = {"ember": "fire", "crystal": "ice", "spark": "spark"}[kind]
				_paint(element, particle.position, size, particle.rotation, minf(1.0, remaining * 2.0))
	for facet: Dictionary in _frozen_facets:
		_paint("ice", facet.point, facet.size, facet.angle, 0.75)
	for projectile: Dictionary in _projectiles:
		_draw_projectile(projectile)
