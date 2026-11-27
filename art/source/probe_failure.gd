extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")


func _initialize() -> void:
	var levels: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/levels.json"))
	for offset: float in [1.3, -1.3, 0.0, 0.65, -0.65]:
		var state: Dictionary = Rules.create_run(levels[2])
		for _turn in range(12):
			if state.status != "aiming":
				break
			state = Rules.launch_run(state, -PI / 2.0 + offset, "fire", 1.0).state
			while state.status == "shooting":
				state = Rules.step_run(levels[2], state).state
		print("Failure probe: offset=%s status=%s shots=%s hp=%s boss_hp=%s" % [offset, state.status, state.shots, state.hp, state.enemies[0].hp])
	quit()
