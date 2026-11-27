extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")
const Geometry = preload("res://scripts/game_geometry.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")


func _volley(level: Dictionary, state: Dictionary, point: Vector2, element: String) -> Dictionary:
	var angle: float = Geometry.aim_angle_for(point).angle
	var next: Dictionary = Rules.launch_run(state, angle, element, 1.0).state
	while next.status == "shooting":
		next = Rules.step_run(level, next).state
	return next


func _aim_point(offset: float) -> Vector2:
	var angle := -PI / 2.0 + offset
	return Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y) + Vector2(cos(angle), sin(angle)) * 200.0


func _initialize() -> void:
	var levels: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/levels.json"))
	var state := _volley(levels[0], Rules.create_run(levels[0]), Vector2(83, 556), "fire")
	state = _volley(levels[0], state, Vector2(368, 274), "fire")
	print("First pixel route: status=%s shots=%s hp=%s enemy_hp=%s" % [state.status, state.shots, state.hp, state.enemies.map(func(enemy: Dictionary): return enemy.hp)])
	state = _volley(levels[1], Rules.create_run(levels[1]), _aim_point(0.26), "ice")
	state = _volley(levels[1], state, _aim_point(-0.195), "storm")
	print("Second pixel route: status=%s shots=%s hp=%s enemy_hp=%s" % [state.status, state.shots, state.hp, state.enemies.map(func(enemy: Dictionary): return enemy.hp)])
	state = Rules.create_run(levels[2])
	for shot: Dictionary in [{"offset": 0.13, "element": "ice"}, {"offset": 1.17, "element": "ice"}, {"offset": -1.105, "element": "ice"}, {"offset": -1.105, "element": "fire"}]:
		state = _volley(levels[2], state, _aim_point(shot.offset), shot.element)
	print("Boss pixel route: status=%s shots=%s hp=%s enemy_hp=%s" % [state.status, state.shots, state.hp, state.enemies.map(func(enemy: Dictionary): return enemy.hp)])
	state = Rules.create_run(levels[2])
	for _turn in range(5):
		if state.status != "aiming":
			break
		state = _volley(levels[2], state, Vector2(433, 624), "fire")
	print("Failure pixel route: status=%s shots=%s hp=%s" % [state.status, state.shots, state.hp])
	quit()
