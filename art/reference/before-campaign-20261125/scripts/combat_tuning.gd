class_name CombatTuning
extends RefCounted

const VIEW_SIZE := Vector2(480.0, 800.0)
const FIXED_STEP := 1.0 / 120.0
const LEFT := 36.0
const RIGHT := 444.0
const TOP := 156.0
const DANGER_Y := 624.0
const LAUNCH_X := 240.0
const LAUNCH_Y := 678.0
const RETURN_Y := 700.0
const PROJECTILE_RADIUS := 7.0
const MIN_LAUNCH_POWER := 0.25
const CHARGE_DURATION := 0.9
const MIN_PROJECTILE_SPEED := 260.0
const MAX_PROJECTILE_SPEED := 420.0
const MIN_PROJECTILE_DISTANCE := 900.0
const MAX_PROJECTILE_DISTANCE := 2304.0
const MAX_PROJECTILE_LIFE := MAX_PROJECTILE_DISTANCE / MAX_PROJECTILE_SPEED
const VOLLEY_SIZE := 5
const VOLLEY_INTERVAL := 0.105
const AIM_LIMIT := 1.3
const AIM_STEP := 0.065
const PREVIEW_BOUNCES := 3
const SEPARATION := 0.02
const MAX_IMPACTS_PER_STEP := 8
const FIRE_RADIUS := 65.0
const CHAIN_RADIUS := 128.0
const BARREL_RADIUS := 126.0
const PLAYER_HP := 3


static func projectile_speed(power: float) -> float:
	return lerpf(MIN_PROJECTILE_SPEED, MAX_PROJECTILE_SPEED, (power - MIN_LAUNCH_POWER) / (1.0 - MIN_LAUNCH_POWER))


static func projectile_distance(power: float) -> float:
	return lerpf(MIN_PROJECTILE_DISTANCE, MAX_PROJECTILE_DISTANCE, (power - MIN_LAUNCH_POWER) / (1.0 - MIN_LAUNCH_POWER))


static func projectile_lifetime(power: float) -> float:
	return projectile_distance(power) / projectile_speed(power)

