class_name CombatRules
extends RefCounted

const Tuning = preload("res://scripts/combat_tuning.gd")
const RNG_MODULUS := 2147483647


static func create_run(seed_value: int = 1) -> Dictionary:
	var schedule: Array = []
	var start_time := Tuning.OPENING_DELAY
	for wave_index in range(Tuning.WAVES.size()):
		var wave: Dictionary = Tuning.WAVES[wave_index]
		for group: Dictionary in wave.groups:
			schedule.append({"time": start_time + float(group.at), "wave": wave_index + 1, "kinds": group.kinds})
		start_time += float(wave.duration)
	return {
		"seed": seed_value, "rng_state": posmod(seed_value, RNG_MODULUS - 1) + 1,
		"status": "ready", "time": 0.0, "camp_hp": Tuning.CAMP_MAX_HP,
		"camp_max_hp": Tuning.CAMP_MAX_HP, "chips": 8, "wave": 0, "kills": 0,
		"drawing": false, "draw_progress": 0.0, "draw_elapsed": 0.0,
		"reels": [{}, {}, {}], "hand": [{}, {}, {}, {}, {}, {}], "pending_draw": [],
		"actors": [], "projectiles": [], "schedule": schedule, "group_index": 0,
		"income_elapsed": 0.0, "next_actor_id": 1, "next_card_id": 1, "next_projectile_id": 1,
		"enemy_count": 0, "ally_count": 0, "peak_enemies": 0, "peak_allies": 0,
	}


static func _command(state: Dictionary, events: Array = [], error: String = "") -> Dictionary:
	return {"state": state, "events": events, "ok": error.is_empty(), "error": error}


static func start_run(state: Dictionary) -> Dictionary:
	if state.status != "ready":
		return _command(state, [], "只有待开始的战局可以开始。")
	state.status = "playing"
	return _command(state, [{"kind": "run_started"}])


static func pause_run(state: Dictionary) -> Dictionary:
	if state.status != "playing":
		return _command(state, [], "当前战局无法暂停。")
	state.status = "paused"
	return _command(state, [{"kind": "paused"}])


static func resume_run(state: Dictionary) -> Dictionary:
	if state.status != "paused":
		return _command(state, [], "当前战局没有暂停。")
	state.status = "playing"
	return _command(state, [{"kind": "resumed"}])


static func _random(state: Dictionary) -> float:
	state.rng_state = (int(state.rng_state) * 48271) % RNG_MODULUS
	return float(state.rng_state) / float(RNG_MODULUS)


static func _choose(state: Dictionary, choices: Array) -> String:
	return choices[int(_random(state) * choices.size())]


static func _make_card(state: Dictionary, kind: String) -> Dictionary:
	var card := {"uid": state.next_card_id, "kind": kind, "category": Tuning.CARDS[kind].category}
	state.next_card_id += 1
	return card


static func pull(state: Dictionary) -> Dictionary:
	if state.status != "playing":
		return _command(state, [], "开始战局后才能拉杆。")
	if state.drawing:
		return _command(state, [], "转轴还在转动。")
	var unsold := 0
	for card: Dictionary in state.reels:
		if not card.is_empty():
			unsold += 1
	var sale: int = unsold * Tuning.SALE_VALUE
	if int(state.chips) + sale < Tuning.PULL_COST:
		return _command(state, [], "筹码不足：每次拉杆需要 4 枚。")
	var events: Array = []
	state.chips += sale - Tuning.PULL_COST
	if sale > 0:
		events.append({"kind": "sale", "amount": sale})
	state.reels = [{}, {}, {}]
	var rewards: Array = [_make_card(state, _choose(state, Tuning.FIGHTERS))]
	for _slot in range(2):
		rewards.append(_make_card(state, _choose(state, Tuning.REWARD_POOL)))
	for index in range(2, 0, -1):
		var other := int(_random(state) * (index + 1))
		var current: Dictionary = rewards[index]
		rewards[index] = rewards[other]
		rewards[other] = current
	state.pending_draw = rewards
	state.drawing = true
	state.draw_elapsed = 0.0
	state.draw_progress = 0.0
	events.append({"kind": "draw_started"})
	return _command(state, events)


static func _read_card(state: Dictionary, source: String, index: int) -> Dictionary:
	if source not in ["reel", "hand"]:
		return {}
	var cards: Array = state.reels if source == "reel" else state.hand
	if index < 0 or index >= cards.size():
		return {}
	return cards[index]


static func _remove_card(state: Dictionary, source: String, index: int) -> void:
	var cards: Array = state.reels if source == "reel" else state.hand
	cards[index] = {}


static func store_card(state: Dictionary, reel_index: int) -> Dictionary:
	if state.status != "playing":
		return _command(state, [], "战局进行中才能储备卡片。")
	var card: Dictionary = _read_card(state, "reel", reel_index)
	if card.is_empty():
		return _command(state, [], "这个转轴没有可储备的奖励。")
	for index in range(state.hand.size()):
		if state.hand[index].is_empty():
			state.hand[index] = card
			_remove_card(state, "reel", reel_index)
			return _command(state, [{"kind": "stored", "hand_index": index, "card": card}])
	return _command(state, [], "六格储备已满，请先使用或出售一张。")


static func sell_card(state: Dictionary, source: String, index: int) -> Dictionary:
	if state.status != "playing":
		return _command(state, [], "战局进行中才能兑换卡片。")
	var card: Dictionary = _read_card(state, source, index)
	if card.is_empty():
		return _command(state, [], "这里没有可兑换的卡片。")
	_remove_card(state, source, index)
	state.chips += Tuning.SALE_VALUE
	return _command(state, [{"kind": "sale", "amount": Tuning.SALE_VALUE}])


static func use_card(state: Dictionary, source: String, index: int, point: Vector2) -> Dictionary:
	if state.status != "playing":
		return _command(state, [], "战局进行中才能使用卡片。")
	var card: Dictionary = _read_card(state, source, index)
	if card.is_empty():
		return _command(state, [], "这张卡片已经使用或移走。")
	if not is_finite(point.x) or not is_finite(point.y):
		return _command(state, [], "落点坐标无效。")
	var events: Array = []
	if card.category == "fighter":
		if not Tuning.SUMMON_AREA.has_point(point):
			return _command(state, [], "请将打手召唤在左侧青色区域。")
		var actor: Dictionary = spawn_actor(state, card.kind, "ally", point)
		events.append({"kind": "summon", "p": point, "actor_id": actor.id, "actor_kind": actor.kind, "side": "ally"})
	else:
		if not Tuning.FIELD.has_point(point):
			return _command(state, [], "请将技能释放在战场内。")
		_cast_spell(state, card.kind, point, events)
	_remove_card(state, source, index)
	return _command(state, events)


static func spawn_actor(state: Dictionary, kind: String, side: String, point: Vector2) -> Dictionary:
	assert(Tuning.ACTORS.has(kind) and side in ["ally", "enemy"])
	var spec: Dictionary = Tuning.ACTORS[kind]
	var actor := {
		"id": state.next_actor_id, "kind": kind, "side": side,
		"p": point, "v": Vector2.ZERO, "health": spec.health, "max_health": spec.health,
		"radius": spec.radius, "facing": 1.0 if side == "ally" else -1.0,
		"action": "idle", "action_age": 0.0, "hit_flash": 0.0,
		"shield": 0.0, "shield_until": 0.0, "frozen_until": 0.0, "slow_until": 0.0,
		"target_id": 0, "attack_target_id": 0, "swing_remaining": 0.0,
		"attack_timer": _random(state) * float(spec.period) * 0.5,
	}
	state.next_actor_id += 1
	state.actors.append(actor)
	if side == "ally":
		state.ally_count += 1
	else:
		state.enemy_count += 1
	return actor


static func _set_action(actor: Dictionary, action: String) -> void:
	if actor.action == action:
		return
	actor.action = action
	actor.action_age = 0.0


static func _inside_field(point: Vector2, radius: float) -> Vector2:
	return Vector2(clampf(point.x, Tuning.FIELD.position.x + radius, Tuning.FIELD.end.x - radius),
		clampf(point.y, Tuning.FIELD.position.y + radius, Tuning.FIELD.end.y - radius))


static func _cast_spell(state: Dictionary, spell: String, point: Vector2, events: Array) -> void:
	var radius: float = Tuning.CARDS[spell].radius
	events.append({"kind": "spell", "p": point, "spell": spell, "radius": radius})
	for actor: Dictionary in state.actors:
		if actor.health <= 0.0 or point.distance_to(actor.p) > radius:
			continue
		if spell in ["heal", "barrier"]:
			if actor.side != "ally":
				continue
			if spell == "heal":
				actor.health = minf(actor.max_health, float(actor.health) + Tuning.HEAL_AMOUNT)
			else:
				actor.shield = maxf(actor.shield, Tuning.SHIELD_AMOUNT)
				actor.shield_until = state.time + Tuning.SHIELD_DURATION
			continue
		if actor.side != "enemy":
			continue
		match spell:
			"ice":
				actor.frozen_until = state.time + Tuning.FREEZE_DURATION
				actor.swing_remaining = 0.0
				actor.v = Vector2.ZERO
				_set_action(actor, "idle")
			"lightning":
				_damage_actor(state, actor, Tuning.LIGHTNING_DAMAGE, "ally", false, events)
			"blast":
				_damage_actor(state, actor, Tuning.BLAST_DAMAGE, "ally", false, events)
				var outward: Vector2 = (actor.p - point).normalized()
				if outward.is_zero_approx():
					outward = Vector2.RIGHT
				actor.v += outward * 230.0
			"repel":
				var vertical := -1.0 if actor.p.y < point.y else 1.0
				actor.p = _inside_field(actor.p + Vector2(Tuning.REPEL_DISTANCE, 20.0 * vertical), actor.radius)
				actor.v = Vector2(180.0, 25.0 * vertical)
				actor.swing_remaining = 0.0
				_set_action(actor, "hurt")
	if spell == "heal" and point.distance_to(Tuning.CAMP_POSITION) <= radius:
		state.camp_hp = minf(state.camp_max_hp, float(state.camp_hp) + Tuning.HEAL_AMOUNT)


static func step(state: Dictionary, delta: float) -> Dictionary:
	assert(delta >= 0.0 and is_finite(delta))
	var events: Array = []
	if state.status != "playing" or delta == 0.0:
		return {"state": state, "events": events}
	state.time += delta
	state.income_elapsed += delta
	while state.income_elapsed >= Tuning.INCOME_INTERVAL:
		state.income_elapsed -= Tuning.INCOME_INTERVAL
		state.chips += Tuning.INCOME_AMOUNT
	if state.drawing:
		state.draw_elapsed += delta
		state.draw_progress = minf(1.0, float(state.draw_elapsed) / Tuning.DRAW_DURATION)
		if state.draw_progress >= 1.0:
			state.drawing = false
			state.reels = state.pending_draw
			state.pending_draw = []
			events.append({"kind": "draw_complete", "cards": state.reels})
	_spawn_groups(state, events)
	var by_id: Dictionary = {}
	var allies: Array = []
	var enemies: Array = []
	for actor: Dictionary in state.actors:
		by_id[actor.id] = actor
		if actor.health > 0.0:
			(allies if actor.side == "ally" else enemies).append(actor)
	for actor: Dictionary in state.actors:
		_update_actor(state, actor, by_id, allies, enemies, delta, events)
	_update_projectiles(state, by_id, delta, events)
	var remaining: Array = []
	state.enemy_count = 0
	state.ally_count = 0
	for actor: Dictionary in state.actors:
		if actor.health <= 0.0 and actor.action_age >= Tuning.DEATH_DURATION:
			continue
		remaining.append(actor)
		if actor.health > 0.0:
			if actor.side == "ally":
				state.ally_count += 1
			else:
				state.enemy_count += 1
	state.actors = remaining
	state.peak_enemies = maxi(state.peak_enemies, state.enemy_count)
	state.peak_allies = maxi(state.peak_allies, state.ally_count)
	if state.camp_hp <= 0.0:
		state.status = "lost"
		events.append({"kind": "defeat"})
	elif state.group_index == state.schedule.size() and state.enemy_count == 0:
		state.status = "won"
		events.append({"kind": "victory"})
	return {"state": state, "events": events}


static func _spawn_groups(state: Dictionary, events: Array) -> void:
	while state.group_index < state.schedule.size():
		var group: Dictionary = state.schedule[state.group_index]
		if float(group.time) > float(state.time):
			break
		if int(group.wave) != int(state.wave):
			state.wave = group.wave
			events.append({"kind": "wave", "number": group.wave})
		for kind: String in group.kinds:
			var point := Vector2(lerpf(Tuning.FIELD.end.x - 85.0, Tuning.FIELD.end.x - 44.0, _random(state)),
				lerpf(Tuning.FIELD.position.y + 48.0, Tuning.FIELD.end.y - 48.0, _random(state)))
			var actor: Dictionary = spawn_actor(state, kind, "enemy", point)
			events.append({"kind": "enemy_spawn", "p": point, "actor_id": actor.id, "actor_kind": kind, "side": "enemy"})
		state.group_index += 1


static func _nearest(point: Vector2, actors: Array, limit: float = INF, excluded: Array = []) -> Dictionary:
	var result: Dictionary = {}
	var best := limit * limit
	for actor: Dictionary in actors:
		if actor.health <= 0.0 or actor.id in excluded:
			continue
		var distance: float = point.distance_squared_to(actor.p)
		if distance < best or (distance == best and (result.is_empty() or int(actor.id) < int(result.id))):
			best = distance
			result = actor
	return result


static func _select_target(actor: Dictionary, by_id: Dictionary, allies: Array, enemies: Array) -> int:
	var current_id: int = actor.target_id
	var current: Dictionary = by_id.get(current_id, {})
	if actor.side == "ally":
		var threats: Array = []
		for enemy: Dictionary in enemies:
			if enemy.health > 0.0 and enemy.p.x < Tuning.CAMP_WARNING_X and actor.p.distance_to(enemy.p) <= Tuning.RECALL_RADIUS:
				threats.append(enemy)
		if not threats.is_empty() and (current.is_empty() or current.health <= 0.0 or current.p.x >= Tuning.CAMP_WARNING_X):
			return int(_nearest(actor.p, threats).id)
		if not current.is_empty() and current.health > 0.0:
			return current_id
		var target: Dictionary = _nearest(actor.p, enemies)
		return 0 if target.is_empty() else int(target.id)
	if not current.is_empty() and current.health > 0.0:
		return current_id
	var target: Dictionary = _nearest(actor.p, allies, Tuning.ACTORS[actor.kind].aggro)
	return -1 if target.is_empty() else int(target.id)


static func _target_point(target_id: int, by_id: Dictionary) -> Vector2:
	return Tuning.CAMP_POSITION if target_id == -1 else by_id[target_id].p


static func _update_actor(state: Dictionary, actor: Dictionary, by_id: Dictionary, allies: Array, enemies: Array, delta: float, events: Array) -> void:
	actor.hit_flash = maxf(0.0, float(actor.hit_flash) - delta)
	if actor.health <= 0.0:
		actor.action_age += delta
		return
	if actor.shield > 0.0 and state.time >= actor.shield_until:
		actor.shield = 0.0
	if state.time < actor.frozen_until:
		return
	actor.action_age += delta
	actor.attack_timer = maxf(0.0, float(actor.attack_timer) - delta)
	if actor.swing_remaining > 0.0:
		actor.swing_remaining -= delta
		if actor.swing_remaining <= 0.0:
			_resolve_attack(state, actor, by_id, events)
		if actor.health <= 0.0:
			return
	actor.target_id = _select_target(actor, by_id, allies, enemies)
	var spec: Dictionary = Tuning.ACTORS[actor.kind]
	var desired := Vector2.ZERO
	if actor.target_id != 0:
		var target_point: Vector2 = _target_point(actor.target_id, by_id)
		var difference: Vector2 = target_point - Vector2(actor.p)
		var target_radius: float = Tuning.CAMP_RADIUS if actor.target_id == -1 else by_id[actor.target_id].radius
		var gap: float = difference.length() - float(actor.radius) - target_radius
		if absf(difference.x) > 8.0:
			actor.facing = 1.0 if difference.x > 0.0 else -1.0
		if bool(spec.ranged) and gap < 66.0:
			desired = -difference.normalized()
		elif gap > float(spec.range):
			desired = difference.normalized()
		if gap <= float(spec.range) and actor.attack_timer <= 0.0 and actor.swing_remaining <= 0.0:
			actor.attack_target_id = actor.target_id
			actor.swing_remaining = Tuning.ATTACK_WINDUP
			actor.attack_timer = spec.period
			_set_action(actor, "attack")
			events.append({"kind": "attack", "p": actor.p, "actor_id": actor.id, "target_id": actor.target_id, "actor_kind": actor.kind, "side": actor.side})
	var locked: bool = (actor.action == "attack" and actor.action_age < Tuning.ATTACK_DURATION) or (actor.action == "hurt" and actor.action_age < Tuning.HURT_DURATION)
	if locked and not bool(spec.ranged):
		desired = Vector2.ZERO
	_move_actor(state, actor, desired, float(spec.speed), delta)
	if not locked:
		_set_action(actor, "run" if actor.v.length() > 12.0 else "idle")


static func _move_actor(state: Dictionary, actor: Dictionary, direction: Vector2, speed: float, delta: float) -> void:
	var separation := Vector2.ZERO
	for other: Dictionary in state.actors:
		if other.id == actor.id or other.health <= 0.0:
			continue
		var offset: Vector2 = actor.p - other.p
		var distance := offset.length()
		var spacing: float = float(actor.radius) + float(other.radius) + 5.0
		if distance >= spacing:
			continue
		if distance < 0.01:
			offset = Vector2.from_angle(float((int(actor.id) * 7 + int(other.id)) % 16) * TAU / 16.0)
			distance = 1.0
		separation += offset / distance * (1.0 - distance / spacing)
	var desired: Vector2 = direction * speed + separation.limit_length(1.4) * speed * 0.65
	if state.time < actor.slow_until:
		desired *= 0.52
	actor.v = Vector2(actor.v).move_toward(desired, speed * Tuning.STEERING_RESPONSE * delta)
	actor.p = _inside_field(actor.p + actor.v * delta, actor.radius)


static func _resolve_attack(state: Dictionary, actor: Dictionary, by_id: Dictionary, events: Array) -> void:
	var target_id: int = actor.attack_target_id
	if target_id == 0:
		return
	var target: Dictionary = by_id.get(target_id, {})
	if target_id != -1 and (target.is_empty() or target.health <= 0.0):
		return
	var point: Vector2 = _target_point(target_id, by_id)
	var spec: Dictionary = Tuning.ACTORS[actor.kind]
	var target_radius: float = Tuning.CAMP_RADIUS if target_id == -1 else target.radius
	if actor.p.distance_to(point) > float(spec.range) + float(actor.radius) + target_radius + 18.0:
		return
	if bool(spec.ranged):
		var projectile_kind: String = {"gunner": "bullet", "fox": "talisman", "bomber": "bomb", "shaman": "hex"}[actor.kind]
		var origin: Vector2 = actor.p + Vector2(12.0 * float(actor.facing), -25.0)
		state.projectiles.append({"id": state.next_projectile_id, "p": origin,
			"v": (point - origin).normalized() * Tuning.PROJECTILE_SPEED, "kind": projectile_kind,
			"side": actor.side, "target_id": target_id, "destination": point, "damage": spec.damage,
			"life": Tuning.PROJECTILE_LIFETIME, "bounces_left": 2 if projectile_kind == "bullet" else 0, "hit_ids": []})
		state.next_projectile_id += 1
		return
	if target_id == -1:
		_damage_camp(state, spec.damage, events)
	else:
		_damage_actor(state, target, spec.damage, actor.side, false, events)
	if actor.kind == "boss":
		for other: Dictionary in state.actors:
			if other.side == "ally" and other.id != target_id and other.health > 0.0 and other.p.distance_to(point) <= 78.0:
				_damage_actor(state, other, float(spec.damage) * 0.6, "enemy", false, events)
	if actor.kind == "sapper":
		for other: Dictionary in state.actors:
			if other.side == "ally" and other.id != target_id and other.health > 0.0 and other.p.distance_to(point) <= 62.0:
				_damage_actor(state, other, 12.0, "enemy", false, events)
		_die(state, actor, events)


static func _damage_camp(state: Dictionary, amount: float, events: Array) -> void:
	if state.camp_hp <= 0.0:
		return
	var dealt := minf(state.camp_hp, amount)
	state.camp_hp -= dealt
	events.append({"kind": "camp_hit", "p": Tuning.CAMP_POSITION, "amount": dealt})


static func _damage_actor(state: Dictionary, target: Dictionary, amount: float, side: String, blocked: bool, events: Array) -> void:
	if target.health <= 0.0:
		return
	var damage := maxf(1.0, amount - float(Tuning.ACTORS[target.kind].armor))
	var absorbed := minf(target.shield, damage)
	target.shield -= absorbed
	damage -= absorbed
	var dealt := minf(target.health, damage)
	target.health -= dealt
	target.hit_flash = 0.16
	if target.action != "attack":
		_set_action(target, "hurt")
	events.append({"kind": "hit", "p": target.p, "target_id": target.id, "amount": dealt, "side": side, "blocked": blocked or absorbed > 0.0})
	if target.health <= 0.0:
		_die(state, target, events)


static func _die(state: Dictionary, actor: Dictionary, events: Array) -> void:
	actor.health = 0.0
	actor.v = Vector2.ZERO
	actor.swing_remaining = 0.0
	_set_action(actor, "death")
	if actor.side == "enemy":
		state.kills += 1
		if int(state.kills) % Tuning.KILL_REWARD_INTERVAL == 0:
			state.chips += 1
	events.append({"kind": "death", "p": actor.p, "actor_id": actor.id, "actor_kind": actor.kind, "side": actor.side})


static func _update_projectiles(state: Dictionary, by_id: Dictionary, delta: float, events: Array) -> void:
	var survivors: Array = []
	for projectile: Dictionary in state.projectiles:
		projectile.life -= delta
		if projectile.life <= 0.0:
			continue
		var target: Dictionary = by_id.get(projectile.target_id, {})
		if projectile.target_id == -1:
			projectile.destination = Tuning.CAMP_POSITION
		elif not target.is_empty() and target.health > 0.0:
			projectile.destination = target.p
		var difference: Vector2 = projectile.destination - projectile.p
		projectile.v = difference.normalized() * Tuning.PROJECTILE_SPEED
		if difference.length() > Tuning.PROJECTILE_SPEED * delta + 6.0:
			projectile.p += projectile.v * delta
			survivors.append(projectile)
			continue
		projectile.p = projectile.destination
		events.append({"kind": "projectile_hit", "p": projectile.p, "projectile_kind": projectile.kind, "side": projectile.side})
		_impact_projectile(state, projectile, target, events)
		if projectile.kind == "bullet" and projectile.bounces_left > 0:
			var candidates: Array = []
			for actor: Dictionary in state.actors:
				if actor.side != projectile.side:
					candidates.append(actor)
			var next: Dictionary = _nearest(projectile.p, candidates, Tuning.BOUNCE_RADIUS, projectile.hit_ids)
			if not next.is_empty():
				projectile.target_id = next.id
				projectile.destination = next.p
				projectile.bounces_left -= 1
				survivors.append(projectile)
	state.projectiles = survivors


static func _impact_projectile(state: Dictionary, projectile: Dictionary, target: Dictionary, events: Array) -> void:
	if projectile.target_id == -1:
		_damage_camp(state, projectile.damage, events)
		return
	if projectile.kind == "bomb":
		for actor: Dictionary in state.actors:
			if actor.side != projectile.side and actor.health > 0.0 and actor.p.distance_to(projectile.p) <= 66.0:
				_damage_actor(state, actor, projectile.damage, projectile.side, false, events)
		return
	if target.is_empty() or target.health <= 0.0 or target.id in projectile.hit_ids:
		return
	projectile.hit_ids.append(target.id)
	var blocked: bool = projectile.kind == "bullet" and target.kind == "bulwark" and signf(projectile.v.x) != float(target.facing)
	var amount: float = float(projectile.damage) * (0.32 if blocked else 1.0)
	_damage_actor(state, target, amount, projectile.side, blocked, events)
	if projectile.kind == "talisman" and target.health > 0.0:
		target.slow_until = state.time + 2.0
