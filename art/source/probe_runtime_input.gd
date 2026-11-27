extends SceneTree


func _initialize() -> void:
	call_deferred("_run")


func _pointer(point: Vector2, pressed: bool) -> void:
	var event := InputEventMouseButton.new()
	event.position = point
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = pressed
	root.push_input(event, true)


func _run() -> void:
	root.size = Vector2i(480, 800)
	var game = load("res://scenes/main.tscn").instantiate()
	game.progress_path = "user://qa/input-probe-%d.json" % Time.get_ticks_usec()
	root.add_child(game)
	await process_frame
	_pointer(Vector2(240.0, 565.0), true)
	_pointer(Vector2(240.0, 565.0), false)
	print("Runtime input probe: mode=%s root_rect=%s field_rect=%s" % [game._ui.current_mode, root.get_visible_rect(), game._ui._field.get_global_rect()])
	var angle := -PI / 2.0 - 0.91
	var point := Vector2(240.0, 678.0) + Vector2(cos(angle), sin(angle)) * 200.0
	_pointer(point, true)
	print("Runtime input probe: aim=%.12f intended=%.12f point=%s" % [game._aim.angle, angle, point])
	_pointer(point, false)
	var frames := 0
	while game._state.status == "shooting" and frames < 500:
		game._physics_process(1.0 / 120.0)
		frames += 1
	print("Runtime input probe: state=%s angle=%.12f shots=%s hp=%s enemy_hp=%s" % [game._state.status, game._state.launchAngle, game._state.shots, game._state.hp, game._state.enemies.map(func(enemy: Dictionary): return enemy.hp)])
	game.queue_free()
	await create_timer(0.15).timeout
	quit()
