extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")
const Effects = preload("res://scripts/combat_effects.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")

var _checks := 0
var _failures := 0


func _initialize() -> void:
	call_deferred("_run")


func _check(condition: bool, message: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		push_error(message)


func _flight_projectile(id: int, element: String, point: Vector2, velocity: Vector2) -> Dictionary:
	return {"id": id, "element": element, "x": point.x, "y": point.y,
		"vx": velocity.x, "vy": velocity.y}


func _test_flight_animations(effects: Node2D, levels: Array) -> void:
	var elements := ["fire", "ice", "storm"]
	var texture_instances: Dictionary = {}
	_check(effects._flight_textures.size() == 3, "All three elements retain one flight atlas each.")
	for element: String in elements:
		var animation: Dictionary = effects._flight_animations[element]
		var texture: Texture2D = effects._flight_textures[element]
		texture_instances[element] = texture.get_instance_id()
		_check(texture.resource_path == animation.path, "The flight atlas uses its declared production resource: " + element)
		_check(texture.get_size() == Vector2(1536, 720), "The imported atlas contains four columns and three rows at 3x resolution: " + element)
		_check(int(animation.frame_count) == 12 and int(animation.columns) == 4,
			"Each flight atlas declares twelve frames in four columns: " + element)
		_check(Vector2(animation.frame_size[0], animation.frame_size[1]) == Vector2(128, 80),
			"The logical animation frame preserves its fixed 128 x 80 canvas: " + element)
		_check(is_equal_approx(float(animation.fps), 18.0), "The flight animation plays at eighteen frames per second: " + element)
		_check(is_equal_approx(float(animation.raster_scale), 3.0) and is_equal_approx(float(animation.display_scale), 0.75),
			"The atlas declares a 96 x 60 base display size: " + element)
		_check(Vector2(animation.pivot[0], animation.pivot[1]) * float(animation.display_scale) == Vector2(72, 30),
			"Every frame keeps the projectile anchor at display coordinates 72, 30: " + element)

	var interval := 1.0 / 18.0
	var point := Vector2(240, 400)
	var velocity := Vector2(320, 0)
	for element: String in elements:
		effects.reset()
		var state: Dictionary = Rules.create_run(levels[0])
		state.enemies.clear()
		state.projectiles = [_flight_projectile(1, element, point, velocity),
			_flight_projectile(2, element, point + Vector2(0, 100), velocity)]
		effects.render_state(state, 0.0)
		_check(effects._projectiles[0].age == 0.0 and effects._trails[1].age == 0.0,
			"A newly observed projectile starts with zero animation age: " + element)
		_check(effects._projectiles[0].frame_index != effects._projectiles[1].frame_index,
			"Simultaneous projectiles of the same element have independent phases: " + element)
		effects.render_state(state, interval * 0.5)
		var first_index := int(effects._projectiles[0].frame_index)
		var frames: Array[int] = []
		for index in range(12):
			if index > 0:
				effects.render_state(state, interval)
			var projectile: Dictionary = effects._projectiles[0]
			frames.append(int(projectile.frame_index))
			_check(is_equal_approx(float(projectile.age), interval * (float(index) + 0.5)),
				"Presentation time advances the persistent projectile age: %s/%d" % [element, index])
			_check(int(projectile.frame_index) == (first_index + index) % 12,
				"A stationary projectile advances one authored frame per interval: %s/%d" % [element, index])
			_check(projectile.point == point, "Frame animation does not move the projectile: %s/%d" % [element, index])
		_check(frames.all(func(frame: int) -> bool: return frames.count(frame) == 1),
			"One animation cycle visits all twelve distinct frame indices: " + element)
		effects.render_state(state, interval)
		_check(int(effects._projectiles[0].frame_index) == first_index,
			"The thirteenth sample loops back to the first animation frame: " + element)

		var paused_projectiles: Array = effects._projectiles.duplicate(true)
		var paused_trails: Dictionary = effects._trails.duplicate(true)
		var paused_particles: Dictionary = effects._pools.duplicate(true)
		var paused_clock: float = effects._clock
		effects.render_state(state, 0.0)
		_check(effects._projectiles == paused_projectiles and effects._clock == paused_clock,
			"Pause preserves animation age, frame indices, direction and position: " + element)
		_check(effects._trails == paused_trails and effects._pools == paused_particles,
			"Pause preserves every retained trail point and particle: " + element)

		var before_bounce: Dictionary = effects._projectiles[0].duplicate(true)
		state.projectiles[0].vx = -velocity.x
		effects.play_events([{"kind": "bounce", "x": point.x, "y": point.y, "element": element}], state)
		effects.render_state(state, interval)
		var bounced: Dictionary = effects._projectiles[0]
		_check(is_equal_approx(absf(float(bounced.direction)), PI),
			"Reflection presentation turns the flight artwork with the current velocity: " + element)
		_check(is_equal_approx(float(bounced.age), float(before_bounce.age) + interval)
			and int(bounced.frame_index) == (int(before_bounce.frame_index) + 1) % 12,
			"Reflection preserves the projectile animation age and phase: " + element)

		state.projectiles.clear()
		effects.render_state(state, Effects.TRAIL_TIME + 0.01)
		_check(effects._trails.is_empty(), "Expired trails release their projectile animation ages: " + element)
		state.projectiles = [_flight_projectile(1, element, point, velocity)]
		effects.render_state(state, 0.08)
		effects.reset()
		_check(effects._projectiles.is_empty() and effects._trails.is_empty() and effects._state.is_empty(),
			"Restart clears the previous projectile age and presentation state: " + element)
		effects.render_state(state, 0.0)
		_check(effects._projectiles[0].age == 0.0,
			"A restarted run gives a reused projectile ID a new animation age: " + element)
		for cached_element: String in elements:
			_check(effects._flight_textures[cached_element].get_instance_id() == texture_instances[cached_element],
				"Animation playback and reset reuse the original atlas instance: %s/%s" % [element, cached_element])
	effects.reset()


func _run() -> void:
	var holder := Node2D.new()
	root.add_child(holder)
	var effects := Effects.new()
	holder.add_child(effects)
	effects.setup()
	var levels: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/levels.json"))
	var state: Dictionary = Rules.create_run(levels[1])
	state.enemies[0].frozen = 2
	state.enemies[1].burning = 2
	var events := [
		{"kind": "launch", "x": Tuning.LAUNCH_X, "y": Tuning.LAUNCH_Y, "element": "fire", "power": 1.0},
		{"kind": "bounce", "x": 350, "y": 320, "element": "storm"},
		{"kind": "hit", "x": 150, "y": 400, "id": "target", "damage": 2, "element": "fire"},
		{"kind": "hit", "x": 150, "y": 400, "id": "target", "damage": 4, "element": "fire"},
		{"kind": "chain", "from": {"x": 150, "y": 400}, "to": {"x": 274, "y": 400}, "element": "storm"},
		{"kind": "reaction", "x": 150, "y": 400, "reaction": "melt", "element": "fire"},
		{"kind": "reaction", "x": 274, "y": 400, "reaction": "shatter", "element": "storm"},
		{"kind": "reaction", "x": 230, "y": 330, "reaction": "explosion", "element": "fire"},
		{"kind": "kill", "x": 230, "y": 330, "id": "barrel", "enemyKind": "barrel", "element": "fire"},
		{"kind": "hurt", "hp": 2, "boss": false},
	]
	effects.play_events(events, state)
	effects.render_state(state, 1.0 / 60.0, true)
	_check(effects._frozen_facets.size() == 5, "One frozen enemy displays five facets.")
	_check(effects._labels[0].damage == 6, "Rapid damage aggregates on the same target.")
	_check(effects._strokes.any(func(stroke: Dictionary) -> bool: return stroke.kind == "impact"), "Real hit and reflection events display painted impact bursts.")
	for kind: String in ["fire", "ice", "spark", "impact"]:
		_check(effects._textures[kind] is Texture2D, "The persistent elemental artwork is imported: " + kind)
	var particle: Dictionary = effects._pools.ember.particles[0]
	var before_position: Vector2 = particle.position
	var before_life: float = particle.life
	var before_label_life: float = effects._labels[0].life
	var before_stroke_life: float = effects._strokes[0].life
	effects.render_state(state, 0.0, true)
	_check(particle.position == before_position and particle.life == before_life, "Pause freezes particle motion and lifetime.")
	_check(effects._labels[0].life == before_label_life, "Pause freezes combat text.")
	_check(effects._strokes[0].life == before_stroke_life, "Pause freezes lightning and shockwaves.")
	for _iteration in range(30):
		effects.play_events(events, state)
	for kind: String in Effects.PARTICLE_LIMITS:
		_check(effects._pools[kind].particles.size() <= Effects.PARTICLE_LIMITS[kind], "Particle budget remains bounded: " + kind)
	_check(effects._labels.size() <= Effects.MAX_LABELS, "Combat text remains bounded.")
	_check(effects._strokes.size() <= Effects.MAX_STROKES, "Reaction ribbons remain bounded.")
	state.enemies[0].frozen = 0
	state.enemies[1].burning = 0
	state.status = "shooting"
	state.projectiles = [{"id": 1, "x": Tuning.LAUNCH_X, "y": Tuning.LAUNCH_Y, "element": "ice", "vx": 0.0, "vy": -420.0}]
	effects.render_state(state, 1.0 / 60.0)
	_check(effects._projectiles.size() == 1 and effects._projectiles[0].element == "ice", "Projectile state drives the actual ice core.")
	_check(is_equal_approx(effects._projectiles[0].direction, -PI / 2.0), "The flight ribbon follows the actual projectile velocity.")
	state.projectiles[0].y -= 12.0
	effects.render_state(state, 1.0 / 60.0)
	_check(effects._trails[1].points.size() == 2, "Moving projectiles produce a continuous trail.")
	var before_trail: Array = effects._trails[1].points.duplicate(true)
	var before_clock: float = effects._clock
	effects.render_state(state, 0.0)
	_check(effects._clock == before_clock and effects._trails[1].points == before_trail, "Pausing freezes both flight animation and the retained trail.")
	for element: String in ["fire", "ice", "storm"]:
		var launched: Dictionary = Rules.launch_run(Rules.create_run(levels[0]), -1.1, element, 1.0).state
		effects.render_state(launched, 1.0 / 60.0)
		_check(effects._projectiles[0].element == element and is_equal_approx(effects._projectiles[0].direction, -1.1), "Every real launched element has its own velocity-aligned flight effect: " + element)
	for _frame in range(100):
		effects.render_state(state, 0.001)
	_check(effects._trails[1].points.size() <= Effects.MAX_TRAIL_POINTS, "Even high frame rates retain the explicit trail point budget.")
	state.projectiles.clear()
	for _frame in range(60):
		effects.render_state(state, 1.0 / 60.0)
	_check(effects._trails.is_empty(), "Returned projectile trails expire.")
	_check(effects._labels.is_empty() and effects._strokes.is_empty(), "Finished reactions release presentation state.")
	for kind: String in Effects.PARTICLE_LIMITS:
		_check(effects._pools[kind].particles.is_empty(), "Expired particle batches are empty: " + kind)
	effects.play_events(events, state)
	effects.reset()
	_check(effects._labels.is_empty() and effects._strokes.is_empty() and effects._trails.is_empty(), "Restart clears all old combat feedback.")
	_check(effects._frozen_facets.size() == 0 and effects._projectiles.is_empty(), "Restart clears persistent facets and projectile coronas.")
	_test_flight_animations(effects, levels)
	holder.queue_free()
	await process_frame
	print("Effects: %d checks, %d failures" % [_checks, _failures])
	quit(0 if _failures == 0 else 1)
