extends SceneTree

var _game: Node3D


func _initialize() -> void:
	call_deferred("_run")


func _capture(name: String) -> void:
	await create_timer(0.06).timeout
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	assert(frame.save_png("res://art/previews/low-poly-light-%s.png" % name) == OK)


func _run() -> void:
	root.size = Vector2i(480, 800)
	_game = load("res://scenes/main.tscn").instantiate()
	root.add_child(_game)
	await create_timer(0.5).timeout
	var sun := _game._arena.get_node("MeadowSun") as DirectionalLight3D
	var world: WorldEnvironment
	for child: Node in _game._arena.get_children():
		if child is WorldEnvironment:
			world = child
	await _capture("current")
	sun.shadow_enabled = false
	await _capture("no-shadow")
	sun.shadow_enabled = true
	sun.shadow_bias = 0.1
	sun.shadow_normal_bias = 1.0
	await _capture("default-bias")
	world.environment.ambient_light_energy = 0.32
	sun.light_energy = 0.5
	await _capture("balanced")
	world.environment.ambient_light_energy = 0.3
	sun.light_energy = 0.4
	await _capture("soft")
	sun.shadow_normal_bias = 0.3
	await _capture("soft-tight")
	sun.shadow_bias = 0.05
	await _capture("soft-half-bias")
	_game.queue_free()
	await process_frame
	quit()
