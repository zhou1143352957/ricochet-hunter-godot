extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")


func _volley(level: Dictionary, state: Dictionary, angle: float, element: String) -> Dictionary:
	var next: Dictionary = Rules.launch_run(state, angle, element, 1.0).state
	while next.status == "shooting":
		next = Rules.step_run(level, next).state
	return next


func _initialize() -> void:
	var levels: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/levels.json"))
	var angle := -PI / 2.0
	for _step in range(14):
		angle -= 0.065
	var state := _volley(levels[0], Rules.create_run(levels[0]), angle, "fire")
	print("Keyboard first route: status=%s shots=%s hp=%s enemy_hp=%s" % [state.status, state.shots, state.hp, state.enemies.map(func(enemy: Dictionary): return enemy.hp)])
	angle = -PI / 2.0
	for _step in range(4):
		angle += 0.065
	state = _volley(levels[1], Rules.create_run(levels[1]), angle, "ice")
	for _step in range(7):
		angle -= 0.065
	state = _volley(levels[1], state, angle, "storm")
	print("Keyboard second route: status=%s shots=%s hp=%s enemy_hp=%s" % [state.status, state.shots, state.hp, state.enemies.map(func(enemy: Dictionary): return enemy.hp)])
	angle = -PI / 2.0 + 0.13
	state = _volley(levels[2], Rules.create_run(levels[2]), angle, "ice")
	for _step in range(16):
		angle += 0.065
	state = _volley(levels[2], state, angle, "ice")
	for _step in range(35):
		angle -= 0.065
	state = _volley(levels[2], state, angle, "ice")
	state = _volley(levels[2], state, angle, "fire")
	print("Keyboard boss route: status=%s shots=%s hp=%s enemy_hp=%s" % [state.status, state.shots, state.hp, state.enemies.map(func(enemy: Dictionary): return enemy.hp)])
	quit()
