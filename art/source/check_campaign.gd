extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")
const Geometry = preload("res://scripts/game_geometry.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const SOLUTIONS_PATH := "res://art/previews/campaign-solutions.json"
const ELEMENTS := ["fire", "ice", "storm"]
const MAX_SHOTS := 24
const ANGLE_PRECISION := 1000000.0
const POINTER_DISTANCE := 200.0
const ANGLE_JSON_TOLERANCE := 0.000000000000001

var candidate_limit := 15
var beam_width := 2
var volley_count := 0
var replay_volley_count := 0
var simulation_steps := 0
var failed := false


func _initialize() -> void:
	var arguments := OS.get_cmdline_user_args()
	var limit := 100
	for argument: String in arguments:
		if argument.begins_with("--limit="):
			limit = int(argument.trim_prefix("--limit="))
		elif argument.begins_with("--candidates="):
			candidate_limit = int(argument.trim_prefix("--candidates="))
		elif argument.begins_with("--beam="):
			beam_width = int(argument.trim_prefix("--beam="))
	var levels: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/levels.json"))
	if levels.size() != 100 or limit < 1 or limit > 100 or candidate_limit < 1 or beam_width < 1:
		_fail("The campaign checker requires 100 authored levels and valid search limits.")
		quit(1)
		return
	if arguments.has("--solve"):
		_solve_campaign(levels, limit)
	else:
		_replay_campaign(levels, limit)
	quit(1 if failed else 0)


func _fail(message: String) -> void:
	failed = true
	printerr("CAMPAIGN FAIL: ", message)


func _volley(level: Dictionary, state: Dictionary, shot: Dictionary) -> Dictionary:
	volley_count += 1
	var pointer := Vector2(shot.pointer.x, shot.pointer.y)
	var aim: Dictionary = Geometry.aim_angle_for(pointer)
	# Pointer coordinates are the input. JSON angle text is descriptive metadata;
	# Godot's decimal parser can round that double by one ULP.
	if not aim.valid or absf(aim.angle - shot.angle) > ANGLE_JSON_TOLERANCE:
		_fail("Level %d: the saved pointer does not reproduce its exact launch angle: saved=%.17f, actual=%.17f, pointer=%s." % [level.id, shot.angle, aim.angle, str(shot.pointer)])
		return {}
	var launched: Dictionary = Rules.launch_run(state, aim.angle, shot.element, shot.power)
	if launched.has("error"):
		_fail(str(launched.error))
		return {}
	var next: Dictionary = launched.state
	var reactions := {"melt": 0, "shatter": 0, "explosion": 0, "chain": 0}
	var steps := ceili((Tuning.projectile_lifetime(shot.power) + Tuning.VOLLEY_INTERVAL * (Tuning.VOLLEY_SIZE - 1)) / Tuning.FIXED_STEP) + 3
	for _step in range(steps):
		if next.status != "shooting":
			break
		var result: Dictionary = Rules.step_run(level, next, Tuning.FIXED_STEP)
		simulation_steps += 1
		if result.has("error"):
			_fail("Level %d: %s" % [level.id, result.error])
			return {}
		next = result.state
		for event: Dictionary in result.events:
			if event.kind == "chain":
				reactions.chain += 1
			elif event.kind == "reaction":
				reactions[event.reaction] += 1
	if next.status == "shooting":
		_fail("Level %d: a legal volley exceeded its real travel budget." % level.id)
		return {}
	return {"state": next, "reactions": reactions}


func _priority(level: Dictionary, enemy: Dictionary) -> float:
	if enemy.kind == "barrel":
		return 3.0
	if enemy.kind == "boss":
		return 4.0 + (2.0 if enemy.charge > 0 else 0.0)
	var turns: float = (Tuning.DANGER_Y - enemy.y - enemy.radius) / float(level.advance)
	return 1.0 + 5.0 / maxf(turns, 1.0)


func _pointer_aim(angle: float) -> Dictionary:
	var pointer := Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y) + Vector2(cos(angle), sin(angle)) * POINTER_DISTANCE
	var aim: Dictionary = Geometry.aim_angle_for(pointer)
	return {"angle": aim.angle, "pointer": {"x": pointer.x, "y": pointer.y}}


func _angles(level: Dictionary, state: Dictionary) -> Array[Dictionary]:
	var angles: Array[float] = []
	var native_angles: Array[float] = []
	var entries: Array = []
	var left: float = Tuning.LEFT + Tuning.PROJECTILE_RADIUS
	var right: float = Tuning.RIGHT - Tuning.PROJECTILE_RADIUS
	var top: float = Tuning.TOP + Tuning.PROJECTILE_RADIUS
	var width := right - left
	for enemy: Dictionary in state.enemies:
		if enemy.hp <= 0:
			continue
		var images_x: Array = [enemy.x, 2.0 * left - enemy.x, 2.0 * right - enemy.x, enemy.x - 2.0 * width, enemy.x + 2.0 * width]
		for image_x: float in images_x:
			for image_y: float in [enemy.y, 2.0 * top - enemy.y]:
				var dx := image_x - Tuning.LAUNCH_X
				var dy := image_y - Tuning.LAUNCH_Y
				var distance := sqrt(dx * dx + dy * dy)
				var center := atan2(dy, dx)
				var edge := asin(minf(1.0, (enemy.radius + Tuning.PROJECTILE_RADIUS) / distance)) * 0.56
				for offset: float in [0.0, -edge, edge]:
					var angle := roundf((center + offset) * ANGLE_PRECISION) / ANGLE_PRECISION
					if absf(angle + PI / 2.0) <= Tuning.AIM_LIMIT and not angles.has(angle):
						angles.append(angle)
	for index in range(81):
		var angle := roundf((-PI / 2.0 - Tuning.AIM_LIMIT + index * Tuning.AIM_LIMIT / 40.0) * ANGLE_PRECISION) / ANGLE_PRECISION
		if not angles.has(angle):
			angles.append(angle)
	for angle: float in angles:
		var aim := _pointer_aim(angle)
		if native_angles.has(aim.angle):
			continue
		native_angles.append(aim.angle)
		var trace: Dictionary = Geometry.trace_aim(level, state, aim.angle, Tuning.projectile_distance(1.0))
		if trace.target_id.is_empty():
			continue
		for enemy: Dictionary in state.enemies:
			if enemy.id != trace.target_id:
				continue
			var score := _priority(level, enemy) + minf(0.9, (trace.points.size() - 2) * 0.15)
			entries.append({"angle": aim.angle, "pointer": aim.pointer, "target": enemy.id, "score": score})
			break
	entries.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return a.angle < b.angle if a.score == b.score else a.score > b.score)
	var selected: Array[Dictionary] = []
	var target_counts := {}
	for pass_index in range(3):
		for entry: Dictionary in entries:
			if selected.size() >= candidate_limit:
				return selected
			if target_counts.get(entry.target, 0) > pass_index or selected.any(func(aim: Dictionary) -> bool: return aim.angle == entry.angle):
				continue
			selected.append({"angle": entry.angle, "pointer": entry.pointer})
			target_counts[entry.target] = target_counts.get(entry.target, 0) + 1
	return selected


func _score(level: Dictionary, state: Dictionary) -> float:
	if state.status == "failed":
		return -100000.0
	if state.status == "complete":
		return 100000.0 + state.hp * 200.0 - state.shots
	var score: float = state.hp * 200.0
	for enemy: Dictionary in state.enemies:
		if enemy.hp <= 0:
			continue
		if enemy.kind == "barrel":
			continue
		score -= 7.0 + enemy.hp * (1.45 if enemy.kind == "boss" else 1.0)
		if enemy.kind == "boss":
			score -= enemy.charge * 10.0
			score += 10.0 if enemy.frozen > 0 else 0.0
		else:
			var turns: float = (Tuning.DANGER_Y - enemy.y - enemy.radius) / float(level.advance)
			turns += 1.0 if enemy.frozen > 0 else 0.0
			score -= 20.0 / maxf(turns, 0.5)
			score += 1.0 if enemy.frozen > 0 else 0.0
		score += minf(enemy.burning, enemy.hp) * 0.6
	return score


func _same_encounter(a: Dictionary, b: Dictionary) -> bool:
	return a.hp == b.hp and a.enemies == b.enemies


func _solve_level(level: Dictionary) -> Dictionary:
	var frontier: Array = [{"state": Rules.create_run(level), "shots": [], "reactions": {"melt": 0, "shatter": 0, "explosion": 0, "chain": 0}}]
	for depth in range(MAX_SHOTS):
		var successors: Array = []
		for node: Dictionary in frontier:
			for aim: Dictionary in _angles(level, node.state):
				for element: String in ELEMENTS:
					var shot := {"angle": aim.angle, "pointer": aim.pointer, "element": element, "power": 1.0}
					var result := _volley(level, node.state, shot)
					if failed:
						return {}
					if result.state.status == "failed":
						continue
					var route: Array = node.shots.duplicate()
					route.append(shot)
					var reactions: Dictionary = node.reactions.duplicate()
					for reaction: String in reactions:
						reactions[reaction] += result.reactions[reaction]
					var successor := {"state": result.state, "shots": route, "reactions": reactions, "score": _score(level, result.state)}
					if result.state.status == "complete":
						return successor
					successors.append(successor)
		if successors.is_empty():
			_fail("Level %d has no surviving branch at shot %d." % [level.id, depth + 1])
			return {}
		successors.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.score > b.score)
		frontier = []
		for successor: Dictionary in successors:
			if frontier.any(func(node: Dictionary) -> bool: return _same_encounter(node.state, successor.state)):
				continue
			frontier.append(successor)
			if frontier.size() == beam_width:
				break
		if depth > 0 and (depth + 1) % 4 == 0:
			print("SEARCH level %d: shot %d, best HP %d, remaining %d" % [level.id, depth + 1, frontier[0].state.hp, Rules.living_enemies(frontier[0].state).size()])
	_fail("Level %d did not complete within %d authored shots." % [level.id, MAX_SHOTS])
	return {}


func _save_solutions(solutions: Array, status: String) -> void:
	var document := {"status": status, "input": "viewport-pointer", "pointer_distance": POINTER_DISTANCE,
		"fixed_step": Tuning.FIXED_STEP,
		"max_projectile_distance": Tuning.MAX_PROJECTILE_DISTANCE, "levels": solutions,
		"stats": {"search_volleys": volley_count - replay_volley_count,
			"replay_volleys": replay_volley_count, "fixed_steps": simulation_steps,
			"beam_width": beam_width, "candidates": candidate_limit}}
	_write_document(document)


func _write_document(document: Dictionary) -> void:
	var file := FileAccess.open(SOLUTIONS_PATH, FileAccess.WRITE)
	if file == null:
		_fail("Could not write the campaign replay evidence: %s" % error_string(FileAccess.get_open_error()))
		return
	file.store_string(JSON.stringify(document, "\t", true, true) + "\n")


func _solve_campaign(levels: Array, limit: int) -> void:
	var solutions: Array = []
	for index in range(limit):
		var started := Time.get_ticks_msec()
		var level: Dictionary = levels[index]
		var solved := _solve_level(level)
		if failed:
			_save_solutions(solutions, "failed")
			return
		var state: Dictionary = solved.state
		solutions.append({"id": level.id, "theme": level.theme, "shots": solved.shots,
			"hp": state.hp, "stars": Rules.stars_for(level, state), "continues": state.continues,
			"reactions": solved.reactions})
		_save_solutions(solutions, "partial")
		if failed:
			return
		print("SOLVED %d/%d: %d shots, %d HP, %d stars, %.2f sec" % [level.id, limit, state.shots, state.hp, Rules.stars_for(level, state), (Time.get_ticks_msec() - started) / 1000.0])
	_replay_campaign(levels, limit)
	_save_solutions(solutions, "failed" if failed else ("verified" if limit == 100 else "partial"))


func _replay_campaign(levels: Array, limit: int) -> void:
	var initial_volleys := volley_count
	var initial_steps := simulation_steps
	var document: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SOLUTIONS_PATH))
	if document.get("input") != "viewport-pointer" or document.pointer_distance != POINTER_DISTANCE or document.levels.size() < limit or absf(document.fixed_step - Tuning.FIXED_STEP) > 0.000000000001 or document.max_projectile_distance != Tuning.MAX_PROJECTILE_DISTANCE:
		_fail("The saved routes do not cover the requested campaign or current combat tuning.")
		return
	for index in range(limit):
		var level: Dictionary = levels[index]
		var route: Dictionary = document.levels[index]
		if route.id != level.id or route.theme != level.theme:
			_fail("The replay route does not match the authored stage identity.")
			return
		var state: Dictionary = Rules.create_run(level)
		var reactions := {"melt": 0, "shatter": 0, "explosion": 0, "chain": 0}
		for shot: Dictionary in route.shots:
			replay_volley_count += 1
			var result := _volley(level, state, shot)
			if failed:
				return
			state = result.state
			for reaction: String in reactions:
				reactions[reaction] += result.reactions[reaction]
		var reactions_match := true
		for reaction: String in reactions:
			reactions_match = reactions_match and reactions[reaction] == route.reactions[reaction]
		if state.status != "complete" or not Rules.living_enemies(state).is_empty() or state.hp != route.hp or state.continues != 0 or state.shots != route.shots.size() or Rules.stars_for(level, state) != route.stars or not reactions_match:
			_fail("Level %d did not reproduce its saved completion, score and real reactions: status=%s, HP=%d/%d, shots=%d/%d, stars=%d/%d, reactions=%s/%s." % [level.id, state.status, state.hp, route.hp, state.shots, route.shots.size(), Rules.stars_for(level, state), route.stars, str(reactions), str(route.reactions)])
			return
	print("CAMPAIGN REPLAY: %d/%d stages complete through real input and %s fixed steps; no continuations." % [limit, limit, str(Tuning.FIXED_STEP)])
	if limit == 100:
		document.status = "verified"
		document.stats.replay_volleys += volley_count - initial_volleys
		document.stats.fixed_steps += simulation_steps - initial_steps
		_write_document(document)
