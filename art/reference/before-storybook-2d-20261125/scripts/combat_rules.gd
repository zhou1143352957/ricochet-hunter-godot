class_name CombatRules
extends RefCounted

const Tuning = preload("res://scripts/combat_tuning.gd")
const Geometry = preload("res://scripts/game_geometry.gd")

static func create_run(level: Dictionary) -> Dictionary:
	var enemies: Array = []
	for spec: Dictionary in level.enemies:
		var enemy: Dictionary = spec.duplicate(true)
		enemy.merge({"maxHp": spec.hp, "frozen": 0, "burning": 0, "charge": 0}, true)
		enemies.append(enemy)
	return {"levelId": level.id, "status": "aiming", "resumeStatus": "aiming", "enemies": enemies,
		"projectiles": [], "element": "fire", "shots": 0, "hp": Tuning.PLAYER_HP,
		"combo": 0, "bestCombo": 0, "kills": 0, "pending": 0, "spawnClock": 0.0,
		"launchAngle": -PI / 2.0, "launchPower": 1.0, "nextProjectile": 1, "elapsed": 0.0, "continues": 0}

static func living_enemies(state: Dictionary) -> Array:
	return state.enemies.filter(func(enemy: Dictionary) -> bool: return enemy.hp > 0 and enemy.kind != "barrel")

static func _spawn_projectile(state: Dictionary) -> Dictionary:
	var speed := Tuning.projectile_speed(state.launchPower)
	var projectile: Dictionary = {"id": state.nextProjectile, "x": Tuning.LAUNCH_X, "y": Tuning.LAUNCH_Y,
		"vx": cos(state.launchAngle) * speed,
		"vy": sin(state.launchAngle) * speed,
		"life": Tuning.projectile_lifetime(state.launchPower), "element": state.element}
	state.nextProjectile += 1
	return projectile

static func launch_run(state: Dictionary, angle: float, element: String, power: float) -> Dictionary:
	if state.status != "aiming":
		return {"error": "A volley can only launch while aiming."}
	if not is_finite(angle) or absf(angle + PI / 2.0) > Tuning.AIM_LIMIT + 0.000001:
		return {"error": "The launch angle is outside the aiming arc."}
	if element not in ["fire", "ice", "storm"]:
		return {"error": "The projectile element is invalid."}
	if not is_finite(power) or power < Tuning.MIN_LAUNCH_POWER or power > 1.0:
		return {"error": "The launch power is outside the charge range."}
	var next: Dictionary = state.duplicate(true)
	next.merge({"status": "shooting", "resumeStatus": "shooting", "element": element,
		"launchAngle": angle, "launchPower": power, "shots": state.shots + 1, "combo": 0,
		"pending": Tuning.VOLLEY_SIZE - 1, "spawnClock": Tuning.VOLLEY_INTERVAL, "projectiles": []}, true)
	next.projectiles.append(_spawn_projectile(next))
	return {"state": next, "events": [{"kind": "launch", "x": Tuning.LAUNCH_X, "y": Tuning.LAUNCH_Y, "element": element, "power": power}]}

static func _damage(state: Dictionary, enemy: Dictionary, amount: int, element: String, events: Array) -> void:
	if enemy.hp <= 0:
		return
	var dealt: int = mini(int(enemy.hp), amount)
	enemy.hp -= dealt
	state.combo += 1
	state.bestCombo = maxi(int(state.bestCombo), int(state.combo))
	events.append({"kind": "hit", "x": enemy.x, "y": enemy.y, "id": enemy.id, "damage": dealt, "element": element})
	if enemy.hp > 0:
		return
	events.append({"kind": "kill", "x": enemy.x, "y": enemy.y, "id": enemy.id, "enemyKind": enemy.kind, "element": element})
	if enemy.kind != "barrel":
		state.kills += 1
		return
	events.append({"kind": "reaction", "x": enemy.x, "y": enemy.y, "reaction": "explosion", "element": "fire"})
	for neighbor: Dictionary in state.enemies:
		if neighbor.hp > 0 and Geometry.distance(neighbor, enemy) <= Tuning.BARREL_RADIUS:
			_damage(state, neighbor, 6, "fire", events)

static func _splash(state: Dictionary, center: Dictionary, amount: int, element: String, events: Array) -> void:
	for enemy: Dictionary in state.enemies:
		if enemy.id != center.id and enemy.hp > 0 and Geometry.distance(enemy, center) <= Tuning.FIRE_RADIUS:
			_damage(state, enemy, amount, element, events)

static func _storm_hit(state: Dictionary, enemy: Dictionary, events: Array) -> bool:
	var frozen: bool = enemy.frozen > 0
	if frozen:
		enemy.frozen = 0
		events.append({"kind": "reaction", "x": enemy.x, "y": enemy.y, "reaction": "shatter", "element": "storm"})
	_damage(state, enemy, 4 if frozen else 1, "storm", events)
	return frozen

static func _hit_enemy(state: Dictionary, enemy: Dictionary, element: String, events: Array) -> void:
	if element == "ice":
		_damage(state, enemy, 1, element, events)
		if enemy.hp > 0:
			enemy.frozen = 2
		return
	if element == "fire":
		var frozen: bool = enemy.frozen > 0
		if frozen:
			enemy.frozen = 0
			events.append({"kind": "reaction", "x": enemy.x, "y": enemy.y, "reaction": "melt", "element": element})
		_damage(state, enemy, 4 if frozen else 2, element, events)
		if enemy.hp > 0:
			enemy.burning = 2
		_splash(state, enemy, 2 if frozen else 1, element, events)
		return
	if _storm_hit(state, enemy, events):
		_splash(state, enemy, 1, element, events)
	var visited: Array[String] = [enemy.id]
	var previous: Dictionary = enemy
	for _link in range(3):
		var candidates: Array = []
		for index in range(state.enemies.size()):
			var candidate: Dictionary = state.enemies[index]
			var gap: float = Geometry.distance(candidate, previous)
			if candidate.hp > 0 and candidate.id not in visited and gap <= Tuning.CHAIN_RADIUS:
				candidates.append({"enemy": candidate, "distance": gap, "index": index})
		if candidates.is_empty():
			break
		# Preserve authored enemy order for equal distances across both engines.
		candidates.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
			return a.index < b.index if a.distance == b.distance else a.distance < b.distance)
		var target: Dictionary = candidates[0].enemy
		events.append({"kind": "chain", "from": Geometry.point(previous.x, previous.y), "to": Geometry.point(target.x, target.y), "element": element})
		visited.append(target.id)
		_storm_hit(state, target, events)
		previous = target

static func _move_projectile(level: Dictionary, state: Dictionary, projectile: Dictionary, dt: float, events: Array) -> bool:
	var speed: float = sqrt(projectile.vx * projectile.vx + projectile.vy * projectile.vy)
	var remaining: float = speed * minf(dt, projectile.life)
	var impacts := 0
	while remaining > 0.00001:
		var direction: Dictionary = Geometry.point(projectile.vx / speed, projectile.vy / speed)
		var hit: Dictionary = Geometry.raycast(level, state, projectile, direction, remaining)
		if hit.is_empty():
			projectile.x += direction.x * remaining
			projectile.y += direction.y * remaining
			break
		impacts += 1
		if impacts > Tuning.MAX_IMPACTS_PER_STEP:
			return false
		projectile.x = hit.point.x
		projectile.y = hit.point.y
		remaining -= hit.distance
		if hit.kind == "return":
			projectile.life = 0.0
			break
		if hit.kind == "enemy":
			for enemy: Dictionary in state.enemies:
				if enemy.id == hit.id:
					_hit_enemy(state, enemy, projectile.element, events)
					break
		else:
			events.append({"kind": "bounce", "x": hit.point.x, "y": hit.point.y, "element": projectile.element})
		for normal: Dictionary in hit.normals:
			direction = Geometry.reflect(direction, normal)
			projectile.x += normal.x * Tuning.SEPARATION
			projectile.y += normal.y * Tuning.SEPARATION
		projectile.vx = direction.x * speed
		projectile.vy = direction.y * speed
	projectile.life -= dt
	return true

static func _complete(state: Dictionary, events: Array) -> void:
	state.status = "complete"
	state.projectiles = []
	state.pending = 0
	events.append({"kind": "complete"})

static func _finish_volley(level: Dictionary, state: Dictionary, events: Array) -> void:
	for enemy: Dictionary in state.enemies:
		if enemy.hp > 0 and enemy.burning > 0:
			enemy.burning -= 1
			_damage(state, enemy, 1, "fire", events)
	if living_enemies(state).is_empty():
		_complete(state, events)
		return
	for enemy: Dictionary in state.enemies:
		if enemy.hp <= 0 or enemy.kind == "barrel":
			continue
		if enemy.frozen > 0:
			enemy.frozen -= 1
			continue
		if enemy.kind == "boss":
			var enraged: bool = enemy.hp <= enemy.maxHp / 2.0
			enemy.charge += 1
			enemy.x = Tuning.LAUNCH_X + (24.0 if int(state.shots) % 2 == 1 else -24.0)
			if enemy.charge >= (1 if enraged else 2):
				enemy.charge = 0
				state.hp = maxi(0, state.hp - 1)
				events.append({"kind": "hurt", "hp": state.hp, "boss": true})
			continue
		enemy.y = minf(Tuning.DANGER_Y - enemy.radius, enemy.y + level.advance)
		if enemy.y + enemy.radius >= Tuning.DANGER_Y:
			state.hp = maxi(0, state.hp - 1)
			events.append({"kind": "hurt", "hp": state.hp, "boss": false})
	state.status = "failed" if state.hp == 0 else "aiming"
	state.resumeStatus = "aiming"
	events.append({"kind": "failed" if state.hp == 0 else "turn"})

static func step_run(level: Dictionary, state: Dictionary, dt: float = Tuning.FIXED_STEP) -> Dictionary:
	if state.status != "shooting":
		return {"state": state, "events": []}
	var next: Dictionary = state.duplicate(true)
	next.elapsed += dt
	var events: Array = []
	next.spawnClock -= dt
	while next.pending > 0 and next.spawnClock <= 0.0:
		next.projectiles.append(_spawn_projectile(next))
		next.pending -= 1
		next.spawnClock += Tuning.VOLLEY_INTERVAL
	for projectile: Dictionary in next.projectiles:
		if not _move_projectile(level, next, projectile, dt, events):
			return {"error": "Projectile geometry exceeded its collision budget."}
	next.projectiles = next.projectiles.filter(func(projectile: Dictionary) -> bool: return projectile.life > 0.0)
	if living_enemies(next).is_empty():
		_complete(next, events)
	elif next.pending == 0 and next.projectiles.is_empty():
		_finish_volley(level, next, events)
	return {"state": next, "events": events}

static func pause_run(state: Dictionary) -> Dictionary:
	if state.status not in ["aiming", "shooting"]:
		return state
	var next: Dictionary = state.duplicate(true)
	next.resumeStatus = state.status
	next.status = "paused"
	return next

static func resume_run(state: Dictionary) -> Dictionary:
	if state.status != "paused":
		return state
	var next: Dictionary = state.duplicate(true)
	next.status = state.resumeStatus
	return next

static func continue_run(state: Dictionary) -> Dictionary:
	if state.status != "failed" or state.continues != 0:
		return {"error": "This fight cannot continue again."}
	var next: Dictionary = state.duplicate(true)
	next.merge({"status": "aiming", "resumeStatus": "aiming", "hp": 2, "continues": 1, "projectiles": [], "pending": 0}, true)
	for enemy: Dictionary in next.enemies:
		enemy.charge = 0
		enemy.y = minf(enemy.y, Tuning.DANGER_Y - enemy.radius - 50.0)
	return {"state": next, "events": []}

static func stars_for(level: Dictionary, state: Dictionary) -> int:
	if state.status != "complete":
		return 0
	if state.continues > 0:
		return 1
	if state.shots <= level.parShots and state.hp >= 2:
		return 3
	return 2 if state.hp >= 2 else 1
