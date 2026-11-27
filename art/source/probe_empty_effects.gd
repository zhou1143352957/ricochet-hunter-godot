extends SceneTree

const Effects = preload("res://scripts/combat_effects.gd")
const Rules = preload("res://scripts/combat_rules.gd")


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var holder := Node3D.new()
	root.add_child(holder)
	var camera := Camera3D.new()
	holder.add_child(camera)
	camera.position = Vector3(0.0, 14.0, 12.0)
	camera.look_at(Vector3.ZERO)
	var effects := Effects.new()
	holder.add_child(effects)
	effects.setup(camera)
	effects.reset()
	var levels: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/levels.json"))
	var state := Rules.create_run(levels[0])
	for _frame in range(20):
		effects.render_state(state, 1.0 / 60.0)
		await process_frame
	holder.queue_free()
	await process_frame
	print("Empty effects setup/reset completed.")
	quit()
