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
	for kind: String in ["fire_trail", "ice_trail", "storm_arc", "impact"]:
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
	holder.queue_free()
	await process_frame
	print("Effects: %d checks, %d failures" % [_checks, _failures])
	quit(0 if _failures == 0 else 1)
