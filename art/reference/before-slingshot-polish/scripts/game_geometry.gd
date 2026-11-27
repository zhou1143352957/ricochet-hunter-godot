class_name GameGeometry
extends RefCounted

const Tuning = preload("res://scripts/combat_tuning.gd")

# Simulation coordinates stay in double-precision dictionaries. Vector2 is
# reserved for presentation so a renderer cannot change a ricochet route.
static func point(x: float, y: float) -> Dictionary:
	return {"x": x, "y": y}

static func distance(a: Dictionary, b: Dictionary) -> float:
	var dx: float = a.x - b.x
	var dy: float = a.y - b.y
	return sqrt(dx * dx + dy * dy)

static func reflect(direction: Dictionary, normal: Dictionary) -> Dictionary:
	var dot: float = direction.x * normal.x + direction.y * normal.y
	return point(direction.x - 2.0 * dot * normal.x, direction.y - 2.0 * dot * normal.y)

static func aim_angle_for(position: Vector2) -> Dictionary:
	if position.y > Tuning.LAUNCH_Y - 24.0:
		return {"valid": false}
	var angle: float = atan2(position.y - Tuning.LAUNCH_Y, position.x - Tuning.LAUNCH_X)
	return {"valid": true, "angle": clampf(angle, -PI / 2.0 - Tuning.AIM_LIMIT, -PI / 2.0 + Tuning.AIM_LIMIT)}

static func _circle_hit(start: Dictionary, direction: Dictionary, center: Dictionary, radius: float) -> Dictionary:
	var dx: float = start.x - center.x
	var dy: float = start.y - center.y
	var b: float = dx * direction.x + dy * direction.y
	var discriminant: float = b * b - (dx * dx + dy * dy - radius * radius)
	if discriminant < 0.0:
		return {}
	var travel: float = -b - sqrt(discriminant)
	if travel <= 0.00001:
		return {}
	var contact: Dictionary = point(start.x + direction.x * travel, start.y + direction.y * travel)
	return {"distance": travel, "point": contact, "normals": [point((contact.x - center.x) / radius, (contact.y - center.y) / radius)]}

static func _rectangle_hit(start: Dictionary, direction: Dictionary, wall: Dictionary) -> Dictionary:
	var enter := -INF
	var exit_distance := INF
	var normals: Array = []
	for axis: String in ["x", "y"]:
		var minimum: float = wall[axis] - Tuning.PROJECTILE_RADIUS
		var maximum: float = wall[axis] + wall["width" if axis == "x" else "height"] + Tuning.PROJECTILE_RADIUS
		if absf(direction[axis]) < 0.000001:
			if start[axis] < minimum or start[axis] > maximum:
				return {}
			continue
		var a: float = (minimum - start[axis]) / direction[axis]
		var b: float = (maximum - start[axis]) / direction[axis]
		var near: float = minf(a, b)
		var normal: Dictionary = point(-1.0 if direction.x > 0.0 else 1.0, 0.0) if axis == "x" else point(0.0, -1.0 if direction.y > 0.0 else 1.0)
		if near > enter + 0.00001:
			enter = near
			normals = [normal]
		elif absf(near - enter) <= 0.00001:
			normals.append(normal)
		exit_distance = minf(exit_distance, maxf(a, b))
	if exit_distance < enter or enter <= 0.00001:
		return {}
	return {"distance": enter, "point": point(start.x + direction.x * enter, start.y + direction.y * enter), "normals": normals}

static func _offer(nearest: Dictionary, hit: Dictionary, maximum: float) -> Dictionary:
	if hit.is_empty() or hit.distance <= 0.00001 or hit.distance > maximum:
		return nearest
	if not nearest.is_empty() and absf(hit.distance - nearest.distance) <= 0.00001 and nearest.kind == "wall" and hit.kind == "wall":
		for normal: Dictionary in hit.normals:
			if not nearest.normals.has(normal):
				nearest.normals.append(normal)
		return nearest
	return hit if nearest.is_empty() or hit.distance < nearest.distance else nearest

static func raycast(level: Dictionary, state: Dictionary, start: Dictionary, direction: Dictionary, maximum: float) -> Dictionary:
	var nearest: Dictionary = {}
	var travel: float
	if direction.x < -0.000001:
		travel = (Tuning.LEFT + Tuning.PROJECTILE_RADIUS - start.x) / direction.x
		nearest = _offer(nearest, {"kind": "wall", "id": "left", "distance": travel, "point": point(Tuning.LEFT + Tuning.PROJECTILE_RADIUS, start.y + direction.y * travel), "normals": [point(1.0, 0.0)]}, maximum)
	if direction.x > 0.000001:
		travel = (Tuning.RIGHT - Tuning.PROJECTILE_RADIUS - start.x) / direction.x
		nearest = _offer(nearest, {"kind": "wall", "id": "right", "distance": travel, "point": point(Tuning.RIGHT - Tuning.PROJECTILE_RADIUS, start.y + direction.y * travel), "normals": [point(-1.0, 0.0)]}, maximum)
	if direction.y < -0.000001:
		travel = (Tuning.TOP + Tuning.PROJECTILE_RADIUS - start.y) / direction.y
		nearest = _offer(nearest, {"kind": "wall", "id": "top", "distance": travel, "point": point(start.x + direction.x * travel, Tuning.TOP + Tuning.PROJECTILE_RADIUS), "normals": [point(0.0, 1.0)]}, maximum)
	if direction.y > 0.000001:
		travel = (Tuning.RETURN_Y - start.y) / direction.y
		nearest = _offer(nearest, {"kind": "return", "distance": travel, "point": point(start.x + direction.x * travel, Tuning.RETURN_Y), "normals": [point(0.0, -1.0)]}, maximum)
	for wall: Dictionary in level.walls:
		var hit: Dictionary = _rectangle_hit(start, direction, wall)
		if not hit.is_empty():
			hit.kind = "wall"
			hit.id = wall.id
			nearest = _offer(nearest, hit, maximum)
	for enemy: Dictionary in state.enemies:
		if enemy.hp <= 0:
			continue
		var hit: Dictionary = _circle_hit(start, direction, enemy, enemy.radius + Tuning.PROJECTILE_RADIUS)
		if not hit.is_empty():
			hit.kind = "enemy"
			hit.id = enemy.id
			nearest = _offer(nearest, hit, maximum)
	return nearest

static func trace_aim(level: Dictionary, state: Dictionary, angle: float) -> Dictionary:
	var start: Dictionary = point(Tuning.LAUNCH_X, Tuning.LAUNCH_Y)
	var direction: Dictionary = point(cos(angle), sin(angle))
	var remaining: float = Tuning.PREVIEW_DISTANCE
	var points: Array[Vector2] = [Vector2(start.x, start.y)]
	var target_id := ""
	for _bounce in range(Tuning.PREVIEW_BOUNCES + 1):
		var hit: Dictionary = raycast(level, state, start, direction, remaining)
		if hit.is_empty():
			points.append(Vector2(start.x + direction.x * remaining, start.y + direction.y * remaining))
			break
		points.append(Vector2(hit.point.x, hit.point.y))
		if hit.kind == "enemy":
			target_id = hit.id
			break
		if hit.kind == "return":
			break
		remaining -= hit.distance
		start = hit.point.duplicate()
		for normal: Dictionary in hit.normals:
			direction = reflect(direction, normal)
			start.x += normal.x * Tuning.SEPARATION
			start.y += normal.y * Tuning.SEPARATION
	return {"points": points, "target_id": target_id}
