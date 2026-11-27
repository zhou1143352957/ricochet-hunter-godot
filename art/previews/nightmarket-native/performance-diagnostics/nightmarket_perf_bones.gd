extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const Arena = preload("res://scripts/arena_view.gd")
const Interface = preload("res://scripts/game_ui.gd")
var arena: ArenaView
var ui: GameUI
var state: Dictionary
var host: Node2D
var records: Array = []

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	root.size = Vector2i(1600,900)
	root.content_scale_size = Vector2i(1600,900)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	Engine.max_fps = 60
	host = Node2D.new()
	root.add_child(host)
	arena = Arena.new()
	host.add_child(arena)
	arena.setup()
	ui = Interface.new()
	host.add_child(ui)
	state = Rules.create_run(27112026)
	Rules.start_run(state)
	state.schedule = []
	state.wave = 6
	var enemy_kinds: Array = ["raider","imp","brute","shaman","bulwark","sapper","boss"]
	for index in range(32):
		var ally := Rules.spawn_actor(state,Tuning.FIGHTERS[index % 5],"ally",Vector2(650 + index % 8 * 35,180 + index / 8 * 100))
		ally.action = "run"
		var enemy := Rules.spawn_actor(state,enemy_kinds[index % 7],"enemy",Vector2(1120 + index % 8 * 35,180 + index / 8 * 100))
		enemy.action = "run"
	arena.present(state,{},Vector2.ZERO)
	ui.present(state,{})
	print("CanvasItem instance_uniform method: ", ClassDB.class_has_method("CanvasItem", "set_instance_shader_parameter"))
	await _stage("baseline_no_present",false,false,false,false,true)
	await _stage("skeleton_static",false,false,false,true,true)
	await _stage("skeleton_animated",true,false,false,true,true)
	await _stage("rotations_static",false,false,false,true,true)
	await _stage("rotations_animated",true,false,false,true,true)
	await _stage("one_rotation_static",false,false,false,true,true)
	await _stage("one_rotation_animated",true,false,false,true,true)
	var output := FileAccess.open("/tmp/nightmarket-perf-bones.json",FileAccess.WRITE)
	output.store_string(JSON.stringify(records,"\t"))
	output.close()
	host.queue_free()
	await process_frame
	await process_frame
	quit()

func _stage(label: String, animate: bool, hidden_actors: bool, hidden_effects: bool, present: bool, present_ui: bool, simulate: bool = false) -> void:
	arena.get("_actors_root").visible = not hidden_actors
	arena.get("_ground").visible = not hidden_effects
	arena.get("_overlay").visible = not hidden_effects
	var totals := {"rules_us":0.0,"present_us":0.0,"ui_us":0.0,"advance_us":0.0,"events_us":0.0}
	var intervals: Array = []
	var previous := Time.get_ticks_usec()
	for index in range(180):
		await process_frame
		var tick := Time.get_ticks_usec()
		if index >= 60:
			intervals.append(float(tick-previous)/1000.0)
		previous = tick
		var events: Array = []
		var start := Time.get_ticks_usec()
		if simulate:
			var result := Rules.step(state,1.0/60.0)
			events = result.events
		elif animate:
			for actor: Dictionary in state.actors:
				actor.action_age += 1.0/60.0
		if index >= 60:
			totals.rules_us += Time.get_ticks_usec()-start
		start = Time.get_ticks_usec()
		if present:
			if label in ["uniform_only", "uniform_flash"]:
				for view: Dictionary in arena.get("_actors").values():
					view.material.set_shader_parameter("hit_flash", 0.0 if label == "uniform_only" else float(index % 20) / 20.0)
					view.material.set_shader_parameter("frozen", 0.0)
			elif label == "alpha_only":
				for view: Dictionary in arena.get("_actors").values():
					view.mesh.modulate.a = 1.0
			elif label == "placement_only":
				for actor: Dictionary in state.actors:
					var view: Dictionary = arena.get("_actors")[actor.id]
					view.holder.position = actor.p
					view.model.scale = Vector2(view.scale * actor.facing,view.scale)
			elif label in ["skeleton_static", "skeleton_animated"]:
				for actor: Dictionary in state.actors:
					var view: Dictionary = arena.get("_actors")[actor.id]
					view.skeleton.position = Vector2.ZERO if label == "skeleton_static" else Vector2(0.0, sin(actor.action_age * 5.0) * 3.0)
			elif label in ["rotations_static", "rotations_animated", "one_rotation_static", "one_rotation_animated"]:
				for actor: Dictionary in state.actors:
					var view: Dictionary = arena.get("_actors")[actor.id]
					var clip: Dictionary = view.rig.clips.run
					var count: int = 1 if label.begins_with("one_rotation") else view.rig.bones.size()
					for bone_index in range(count):
						var bone: Bone2D = view.bones[view.rig.bones[bone_index].name]
						bone.rotation = float(clip.keys[0].angles[bone_index]) + (sin(actor.action_age * 5.0) * 0.08 if label.ends_with("animated") else 0.0)
			else:
				arena.present(state,{},Vector2.ZERO)
		if index >= 60:
			totals.present_us += Time.get_ticks_usec()-start
		start = Time.get_ticks_usec()
		if present_ui:
			ui.present(state,{})
		if index >= 60:
			totals.ui_us += Time.get_ticks_usec()-start
		start = Time.get_ticks_usec()
		arena.advance_visual(1.0/60.0)
		if index >= 60:
			totals.advance_us += Time.get_ticks_usec()-start
		start = Time.get_ticks_usec()
		arena.play_events(events)
		if index >= 60:
			totals.events_us += Time.get_ticks_usec()-start
	var mean := 0.0
	for interval: float in intervals:
		mean += interval
	mean /= intervals.size()
	for name: String in totals:
		totals[name] /= 120.0
	var record := {"stage":label,"actors":state.actors.size(),"wall_mean_ms":mean,"cpu_mean_us":totals,"fps":Engine.get_frames_per_second(),"draw_calls":Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),"primitives":Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)}
	records.append(record)
	print(JSON.stringify(record))
