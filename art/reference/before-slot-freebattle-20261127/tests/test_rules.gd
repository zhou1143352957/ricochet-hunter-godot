extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")
const Geometry = preload("res://scripts/game_geometry.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const COLLISION_TEST_SPEED := 720.0

var assertions := 0
var failures := 0

func check(condition: bool, message: String) -> void:
	assertions += 1
	if not condition:
		failures += 1
		printerr("FAIL: ", message)

func enemy(id: String, x: float, y: float, hp: int = 100) -> Dictionary:
	return {"id": id, "x": x, "y": y, "hp": hp, "radius": 18.0, "kind": "golem"}

func arena(enemies: Array = [], walls: Array = []) -> Dictionary:
	return {"id": 1, "name": "Test arena", "description": "", "hint": "", "parShots": 2, "advance": 20.0,
		"enemies": [enemy("sentinel", 80.0, 220.0, 1000)] if enemies.is_empty() else enemies, "walls": walls}

func projectile_run(level: Dictionary, position: Dictionary, direction: Dictionary, element: String = "ice", speed: float = COLLISION_TEST_SPEED) -> Dictionary:
	var state: Dictionary = Rules.create_run(level)
	state.merge({"status": "shooting", "resumeStatus": "shooting", "pending": 0, "nextProjectile": 2}, true)
	state.projectiles = [{"id": 1, "x": position.x, "y": position.y, "vx": direction.x * speed,
		"vy": direction.y * speed, "life": Tuning.MAX_PROJECTILE_LIFE, "element": element}]
	return state

func finish_shot(level: Dictionary, initial: Dictionary) -> Dictionary:
	var state: Dictionary = initial
	var events: Array = []
	for _frame in range(ceili((Tuning.MAX_PROJECTILE_LIFE + Tuning.VOLLEY_INTERVAL * (Tuning.VOLLEY_SIZE - 1)) / Tuning.FIXED_STEP) + 2):
		if state.status != "shooting":
			break
		var result: Dictionary = Rules.step_run(level, state)
		if result.has("error"):
			check(false, result.error)
			return result
		state = result.state
		events.append_array(result.events)
	check(state.status != "shooting", "A volley settles within its authored lifetime")
	return {"state": state, "events": events}

func has_event(events: Array, kind: String, detail: String = "") -> bool:
	return events.any(func(event: Dictionary) -> bool:
		return event.kind == kind and (detail.is_empty() or event.get("reaction", "") == detail))

func _initialize() -> void:
	_test_lifecycle()
	_test_power()
	_test_collision()
	_test_elements()
	_test_turns_and_continuation()
	_test_routes()
	print("RULE TESTS: ", assertions - failures, "/", assertions, " assertions passed")
	quit(1 if failures > 0 else 0)

func _test_lifecycle() -> void:
	var level: Dictionary = arena()
	var initial: Dictionary = Rules.create_run(level)
	var untouched: Dictionary = initial.duplicate(true)
	for _frame in range(120):
		var result: Dictionary = Rules.step_run(level, initial)
		initial = result.state
	check(initial == untouched, "Aiming does not mutate the simulation")
	var launched: Dictionary = Rules.launch_run(initial, -PI / 2.0, "storm", 1.0)
	check(launched.state.shots == 1 and launched.state.projectiles.size() == 1, "A real input launches the first projectile")
	check(launched.state.pending == 4, "A volley has four staggered projectiles pending")
	check(initial.shots == 0 and initial.projectiles.is_empty(), "Launch returns a new state")
	check(Rules.launch_run(launched.state, -PI / 2.0, "fire", 1.0).has("error"), "A shooting state rejects another launch")
	check(Rules.launch_run(initial, NAN, "fire", 1.0).has("error"), "Non-finite aim is rejected")
	check(Rules.launch_run(initial, PI / 2.0, "fire", 1.0).has("error"), "Downward aim is rejected")
	check(Rules.launch_run(initial, -PI / 2.0, "unknown", 1.0).has("error"), "Unknown elements are rejected")
	var state: Dictionary = launched.state
	for _frame in range(ceili(Tuning.VOLLEY_INTERVAL * (Tuning.VOLLEY_SIZE - 1) / Tuning.FIXED_STEP) + 1):
		state = Rules.step_run(level, state).state
	check(state.projectiles.size() == 5 and state.pending == 0, "Five projectiles are staggered into flight")
	check(state.enemies[0].y == 220.0, "Enemies do not advance during a volley")
	var ended: Dictionary = finish_shot(level, state)
	check(ended.state.enemies[0].y == 240.0, "Enemies advance exactly once after settlement")
	check(ended.events.filter(func(event: Dictionary) -> bool: return event.kind == "turn").size() == 1, "Settlement emits one turn event")
	var gap: Dictionary = Rules.launch_run(initial, -PI / 2.0, "ice", 1.0).state
	gap.projectiles = []
	gap.pending = 1
	gap.spawnClock = Tuning.VOLLEY_INTERVAL
	var gap_result: Dictionary = Rules.step_run(level, gap)
	check(gap_result.state.status == "shooting" and gap_result.state.enemies[0].y == 220.0, "An empty-flight gap cannot settle a pending volley")
	var paused: Dictionary = Rules.pause_run(state)
	check(paused.status == "paused" and Rules.step_run(level, paused).state == paused, "Pause freezes both flight and turn state")
	check(Rules.resume_run(paused).status == "shooting", "Resume restores the in-flight state")

func _test_power() -> void:
	var level := arena()
	var initial := Rules.create_run(level)
	for power: float in [Tuning.MIN_LAUNCH_POWER, 0.6, 1.0]:
		var launched := Rules.launch_run(initial, -PI / 2.0, "ice", power)
		var state: Dictionary = launched.state
		var projectile: Dictionary = state.projectiles[0]
		var speed: float = sqrt(projectile.vx * projectile.vx + projectile.vy * projectile.vy)
		check(absf(speed - Tuning.projectile_speed(power)) < 0.000001, "The released power determines actual launch speed")
		check(absf(speed * projectile.life - Tuning.projectile_distance(power)) < 0.000001, "Power determines the total travel budget")
		check(launched.events[0].power == power and state.launchPower == power, "Presentation and simulation receive the same released power")
		for _frame in range(ceili(Tuning.VOLLEY_INTERVAL * (Tuning.VOLLEY_SIZE - 1) / Tuning.FIXED_STEP) + 1):
			state = Rules.step_run(level, state).state
		check(state.projectiles.size() == Tuning.VOLLEY_SIZE and state.pending == 0, "All five charged projectiles join one volley")
		for shot: Dictionary in state.projectiles:
			check(absf(sqrt(shot.vx * shot.vx + shot.vy * shot.vy) - speed) < 0.000001, "Every projectile keeps its volley power")
		var corner := Rules.step_run(level, projectile_run(level, Geometry.point(39.0, 113.0), Geometry.point(-sqrt(0.5), -sqrt(0.5)), "ice", speed), 0.08)
		var reflected: Dictionary = corner.state.projectiles[0]
		check(reflected.vx > 0.0 and reflected.vy > 0.0, "Charged projectiles reflect from both sides of a corner")
		check(absf(sqrt(reflected.vx * reflected.vx + reflected.vy * reflected.vy) - speed) < 0.000001, "Reflection preserves the released speed")
	check(Tuning.projectile_speed(Tuning.MIN_LAUNCH_POWER) == 260.0 and Tuning.projectile_speed(1.0) == 420.0, "Low and full power use the tuned slower speeds")
	check(Tuning.projectile_distance(Tuning.MIN_LAUNCH_POWER) == 900.0 and Tuning.projectile_distance(1.0) == 2304.0, "Full power preserves the established ricochet route distance")
	for invalid: float in [NAN, INF, 0.0, Tuning.MIN_LAUNCH_POWER - 0.01, 1.01]:
		check(Rules.launch_run(initial, -PI / 2.0, "fire", invalid).has("error"), "Invalid release power is rejected visibly")
	var expiry_level := arena([enemy("beyond-range", 240.0, 230.0, 20)])
	var expires := projectile_run(expiry_level, Geometry.point(240.0, 200.0), Geometry.point(0.0, 1.0), "ice", 260.0)
	expires.projectiles[0].life = 0.004
	var expired := Rules.step_run(expiry_level, expires, 0.06)
	check(expired.state.enemies[0].hp == 20 and not has_event(expired.events, "hit"), "A final partial frame cannot hit beyond the remaining travel budget")
	check(expired.state.projectiles.is_empty() and expired.state.status == "aiming", "An expired charged projectile settles normally")

func _test_collision() -> void:
	var level: Dictionary = arena()
	for row: Dictionary in [{"x": 430.0, "dx": 1.0, "expected": 414.38}, {"x": 50.0, "dx": -1.0, "expected": 65.62}]:
		var initial: Dictionary = projectile_run(level, Geometry.point(row.x, 420.0), Geometry.point(row.dx, 0.0))
		var result: Dictionary = Rules.step_run(level, initial, 0.08)
		check(absf(result.state.projectiles[0].x - row.expected) < 0.00001, "Wall contact preserves the remaining distance")
		check(signf(result.state.projectiles[0].vx) == -row.dx, "A side wall reverses horizontal velocity")
		check(initial.projectiles[0].x == row.x, "Collision cannot mutate the input state")
	var pillar: Dictionary = arena([], [{"id": "thin", "x": 230.0, "y": 300.0, "width": 20.0, "height": 18.0}])
	var swept: Dictionary = Rules.step_run(pillar, projectile_run(pillar, Geometry.point(240.0, 360.0), Geometry.point(0.0, -1.0)), 0.15)
	check(swept.state.projectiles[0].vy > 0.0 and absf(swept.state.projectiles[0].y - 398.02) < 0.00001, "A fast projectile cannot tunnel through a thin pillar")
	var circle_level: Dictionary = arena([enemy("target", 240.0, 300.0, 20)])
	var circle: Dictionary = Rules.step_run(circle_level, projectile_run(circle_level, Geometry.point(240.0, 380.0), Geometry.point(0.0, -1.0)), 0.2)
	check(circle.state.enemies[0].hp == 19 and circle.state.enemies[0].frozen == 2, "A swept enemy receives exactly one ice hit")
	check(circle.state.projectiles[0].vy > 0.0, "A circular enemy reflects the projectile")
	var corner: Dictionary = Rules.step_run(level, projectile_run(level, Geometry.point(39.0, 113.0), Geometry.point(-sqrt(0.5), -sqrt(0.5))), 0.04)
	var ball: Dictionary = corner.state.projectiles[0]
	check(ball.vx > 0.0 and ball.vy > 0.0, "An exact corner reflects both wall normals")
	check(ball.x >= 29.0 and ball.y >= 103.0, "An exact corner cannot escape the arena")
	check(absf(sqrt(ball.vx * ball.vx + ball.vy * ball.vy) - 720.0) < 0.000001, "Corner reflection preserves speed")
	var preview: Dictionary = Geometry.trace_aim(pillar, Rules.create_run(pillar), -PI / 2.0, Tuning.projectile_distance(1.0))
	var real: Dictionary = finish_shot(pillar, Rules.launch_run(Rules.create_run(pillar), -PI / 2.0, "fire", 1.0).state)
	var first_bounce: Dictionary = real.events.filter(func(event: Dictionary) -> bool: return event.kind == "bounce")[0]
	check(Vector2(first_bounce.x, first_bounce.y).distance_to(preview.points[1]) < 0.00001, "Preview and simulation share the same first collision")
	var corridor: Dictionary = arena([enemy("sentinel", 200.0, 200.0, 1000)], [{"id": "tight", "x": 38.0, "y": 180.0, "width": 20.0, "height": 300.0}])
	var budget: Dictionary = Rules.step_run(corridor, projectile_run(corridor, Geometry.point(30.0, 300.0), Geometry.point(1.0, 0.0)), 0.06)
	check(budget.has("error"), "An impossible collision budget fails visibly instead of discarding motion")
	check(not Geometry.aim_angle_for(Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y + 2.0)).valid, "Aim below the hunter is not a launch")

func _test_elements() -> void:
	var level: Dictionary = arena([enemy("target", 240.0, 300.0)])
	for row: Dictionary in [{"element": "fire", "damage": 2, "frozen": 0, "burning": 2}, {"element": "ice", "damage": 1, "frozen": 2, "burning": 0}, {"element": "storm", "damage": 1, "frozen": 0, "burning": 0}]:
		var result: Dictionary = Rules.step_run(level, projectile_run(level, Geometry.point(240.0, 360.0), Geometry.point(0.0, -1.0), row.element), 0.06)
		var target: Dictionary = result.state.enemies[0]
		check(target.hp == 100 - row.damage and target.frozen == row.frozen and target.burning == row.burning, "Each element has distinct direct-hit behavior: " + row.element)
	var splash_level: Dictionary = arena([enemy("target", 240.0, 300.0), enemy("neighbor", 285.0, 300.0)])
	var splash: Dictionary = Rules.step_run(splash_level, projectile_run(splash_level, Geometry.point(240.0, 360.0), Geometry.point(0.0, -1.0), "fire"), 0.06)
	check(splash.state.enemies[1].hp == 99, "Fire damages a nearby target outside the projectile path")
	for row: Dictionary in [{"element": "fire", "reaction": "melt"}, {"element": "storm", "reaction": "shatter"}]:
		var iced: Dictionary = finish_shot(level, Rules.launch_run(Rules.create_run(level), -PI / 2.0, "ice", 1.0).state).state
		check(iced.enemies[0].frozen == 1 and iced.enemies[0].y == 300.0, "Ice survives settlement and prevents an advance")
		var reacted: Dictionary = finish_shot(level, Rules.launch_run(iced, -PI / 2.0, row.element, 1.0).state)
		check(has_event(reacted.events, "reaction", row.reaction), "The next element triggers " + row.reaction)
		check(reacted.state.enemies[0].frozen == 0, "An elemental reaction consumes the freeze")
	var chain_level: Dictionary = arena([enemy("a", 240.0, 300.0), enemy("b", 310.0, 300.0), enemy("c", 310.0, 375.0), enemy("d", 385.0, 375.0)])
	var chain: Dictionary = Rules.step_run(chain_level, projectile_run(chain_level, Geometry.point(240.0, 360.0), Geometry.point(0.0, -1.0), "storm"), 0.06)
	check(chain.events.filter(func(event: Dictionary) -> bool: return event.kind == "chain").size() == 3, "Lightning chains through three distinct neighbors")
	check(chain.state.enemies.all(func(target: Dictionary) -> bool: return target.hp == 99), "A lightning chain cannot hit a visited enemy twice")
	var barrel_a: Dictionary = enemy("barrel-a", 240.0, 300.0, 1)
	var barrel_b: Dictionary = enemy("barrel-b", 285.0, 300.0, 4)
	barrel_a.kind = "barrel"
	barrel_b.kind = "barrel"
	var barrel_level: Dictionary = arena([barrel_a, barrel_b, enemy("target", 360.0, 300.0, 5)])
	var explosion: Dictionary = Rules.step_run(barrel_level, projectile_run(barrel_level, Geometry.point(240.0, 360.0), Geometry.point(0.0, -1.0), "fire"), 0.06)
	check(explosion.state.enemies.all(func(target: Dictionary) -> bool: return target.hp == 0), "Connected barrels cause real area damage")
	check(explosion.state.kills == 1, "Barrels do not count as monsters killed")

func _test_turns_and_continuation() -> void:
	var boss: Dictionary = enemy("boss", 240.0, 228.0, 100)
	boss.kind = "boss"
	var level: Dictionary = arena([boss])
	var state: Dictionary = Rules.create_run(level)
	state = finish_shot(level, Rules.launch_run(state, -PI / 2.0 + 1.3, "fire", 1.0).state).state
	check(state.hp == 3 and state.enemies[0].charge == 1, "A healthy boss telegraphs one turn before attacking")
	state = finish_shot(level, Rules.launch_run(state, -PI / 2.0 + 1.3, "fire", 1.0).state).state
	check(state.hp == 2 and state.enemies[0].charge == 0, "A healthy boss attacks after two unblocked turns")
	state.enemies[0].frozen = 2
	state.enemies[0].charge = 1
	var boss_x: float = state.enemies[0].x
	state = finish_shot(level, Rules.launch_run(state, -PI / 2.0 + 1.3, "ice", 1.0).state).state
	check(state.enemies[0].charge == 1 and state.enemies[0].x == boss_x, "Freezing stops both boss charge and movement")
	var failed: Dictionary = Rules.create_run(arena())
	failed.status = "failed"
	failed.hp = 0
	failed.enemies[0].y = 626.0
	failed.enemies[0].hp = 40
	var continued: Dictionary = Rules.continue_run(failed)
	check(continued.state.hp == 2 and continued.state.continues == 1, "Continuation restores exactly two life points once")
	check(continued.state.enemies[0].hp == 40 and continued.state.enemies[0].y == 576.0, "Continuation preserves damage and clears the danger line")
	continued.state.status = "failed"
	check(Rules.continue_run(continued.state).has("error"), "A second continuation is unavailable")
	continued.state.status = "complete"
	check(Rules.stars_for(arena(), continued.state) == 1, "A continued completion cannot exceed one star")
	var clean: Dictionary = Rules.create_run(arena())
	clean.status = "complete"
	clean.shots = 2
	check(Rules.stars_for(arena(), clean) == 3, "A clean completion earns three stars")

func _test_routes() -> void:
	var levels: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/levels.json"))
	var solutions: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/previews/campaign-solutions.json"))
	check(levels.size() == 100 and solutions.status == "verified" and solutions.levels.size() == 100, "The complete campaign has 100 independently verified routes")
	for index in [0, 9, 10, 19, 20, 39, 49, 59, 69, 79, 89, 99]:
		var level: Dictionary = levels[index]
		var route: Dictionary = solutions.levels[index]
		var reference: Dictionary = {}
		for repeat in range(2):
			var state: Dictionary = Rules.create_run(level)
			var events: Array = []
			for shot: Dictionary in route.shots:
				var aim: Dictionary = Geometry.aim_angle_for(Vector2(shot.pointer.x, shot.pointer.y))
				check(aim.valid, "The campaign route uses a real valid pointer position")
				var launch: Dictionary = Rules.launch_run(state, aim.angle, shot.element, shot.power)
				check(not launch.has("error"), "The recorded campaign input is legal")
				var result: Dictionary = finish_shot(level, launch.state)
				state = result.state
				events.append_array(result.events)
			check(state.status == "complete" and Rules.living_enemies(state).is_empty(), "Legal input clears level %d repeat %d" % [level.id, repeat])
			check(state.hp == route.hp and state.continues == 0 and state.shots == route.shots.size(), "The campaign route reproduces its actual score")
			check(Rules.stars_for(level, state) == route.stars, "Recorded campaign stars agree with the runtime")
			if repeat == 0:
				reference = state
			else:
				check(state == reference, "Repeated legal inputs produce identical simulation state")
