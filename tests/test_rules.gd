extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const STEP := 1.0 / 60.0

var _checks := 0
var _failures: Array[String] = []
var _case := ""


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	_log_tuning()
	_test_lifecycle()
	_test_deterministic_draws()
	_test_draw_economy()
	_test_sale_credit_boundary()
	_test_card_ownership()
	_test_full_hand()
	_test_diagonal_pursuit()
	_test_attack_range()
	_test_target_reselection()
	_test_ranged_retreat()
	_test_spells()
	_test_camp_damage_and_defeat()
	_test_pause()
	_test_first_wave()
	if _failures.is_empty():
		print("PASS rules: %d checks" % _checks)
		quit(0)
		return
	print("FAIL rules: %d of %d checks failed" % [_failures.size(), _checks])
	quit(1)


func _log_tuning() -> void:
	var wave_groups: Array = []
	var total_enemies := 0
	for wave: Dictionary in Tuning.WAVES:
		var groups: Array[int] = []
		for group: Dictionary in wave.groups:
			groups.append(group.kinds.size())
			total_enemies += group.kinds.size()
		wave_groups.append(groups)
	print("CONFIG rules: income=%d/%.1fs kill_reward_interval=%d wave_groups=%s total_enemies=%d" %
		[Tuning.INCOME_AMOUNT, Tuning.INCOME_INTERVAL, Tuning.KILL_REWARD_INTERVAL, wave_groups, total_enemies])


func _begin(name: String) -> void:
	_case = name
	print("CASE rules: " + name)


func _check(condition: bool, message: String) -> bool:
	_checks += 1
	if not condition:
		var failure := "%s: %s" % [_case, message]
		_failures.append(failure)
		push_error("FAIL " + failure)
	return condition


func _success(result: Dictionary, message: String) -> bool:
	return _check(result.ok and result.error == "", message + " succeeds")


func _rejected(result: Dictionary, state: Dictionary, before: Dictionary, message: String) -> void:
	_check(not result.ok and not String(result.error).is_empty(), message + " reports an error")
	_check(state == before and result.state == before, message + " preserves the complete run")
	_check(result.events.is_empty(), message + " emits no successful action")


func _playing(seed_value: int) -> Dictionary:
	var state: Dictionary = Rules.create_run(seed_value)
	var result: Dictionary = Rules.start_run(state)
	_success(result, "start")
	return result.state


func _advance(state: Dictionary, seconds: float) -> Array:
	var events: Array = []
	for _frame in range(ceili(seconds / STEP)):
		var result: Dictionary = Rules.step(state, STEP)
		events.append_array(result.events)
	return events


func _finish_draw(state: Dictionary) -> Array:
	var events: Array = []
	for _frame in range(240):
		if not state.drawing:
			break
		var result: Dictionary = Rules.step(state, STEP)
		events.append_array(result.events)
	_check(not state.drawing, "draw completes within four seconds")
	_check(_has_event(events, "draw_complete"), "completed draw emits its event")
	return events


func _has_event(events: Array, kind: String, target_id: int = -1) -> bool:
	for event: Dictionary in events:
		if event.kind != kind:
			continue
		if target_id == -1 or (event.has("target_id") and int(event.target_id) == target_id):
			return true
	return false


func _first_card(cards: Array, category: String = "") -> int:
	for index in range(cards.size()):
		var card: Dictionary = cards[index]
		if not card.is_empty() and (category.is_empty() or card.category == category):
			return index
	return -1


func _card_count(cards: Array) -> int:
	var count := 0
	for card: Dictionary in cards:
		if not card.is_empty():
			count += 1
	return count


func _card_kinds(cards: Array) -> Array[String]:
	var kinds: Array[String] = []
	for card: Dictionary in cards:
		kinds.append(String(card.kind))
	return kinds


func _test_lifecycle() -> void:
	_begin("run lifecycle")
	var state: Dictionary = Rules.create_run(1201)
	_check(state.status == "ready" and state.time == 0.0, "new run is ready at time zero")
	_check(state.reels.size() == 3 and _card_count(state.reels) == 0, "new run has three empty reels")
	_check(state.hand.size() == 6 and _card_count(state.hand) == 0, "new run has six empty hand slots")
	_check(state.actors.is_empty() and state.projectiles.is_empty(), "new run has no combatants")
	_check(state.camp_hp == state.camp_max_hp, "new camp starts at full health")
	var before: Dictionary = state.duplicate(true)
	_rejected(Rules.pull(state), state, before, "pull before starting")
	_rejected(Rules.pause_run(state), state, before, "pause before starting")
	_success(Rules.start_run(state), "start ready run")
	_check(state.status == "playing", "start enters playing")
	before = state.duplicate(true)
	_rejected(Rules.start_run(state), state, before, "start an active run twice")


func _test_deterministic_draws() -> void:
	_begin("run-local deterministic randomness")
	var first := _playing(8843)
	var second := _playing(8843)
	var noise := _playing(9919)
	for round_index in range(2):
		_success(Rules.pull(first), "first replay pull %d" % round_index)
		var first_events := _finish_draw(first)
		_success(Rules.pull(noise), "unrelated run pull %d" % round_index)
		_finish_draw(noise)
		seed(7019 + round_index)
		for _sample in range(19):
			randf()
		_success(Rules.pull(second), "second replay pull %d" % round_index)
		var second_events := _finish_draw(second)
		_check(first == second, "interleaved replay states are identical")
		_check(first_events == second_events, "interleaved replay events are identical")
	var patterns: Array = []
	for seed_value in range(1, 13):
		var state := _playing(seed_value)
		_success(Rules.pull(state), "seed variation pull")
		_finish_draw(state)
		var kinds := _card_kinds(state.reels)
		if not patterns.has(kinds):
			patterns.append(kinds)
	_check(patterns.size() > 1, "different seeds produce different reward sequences")


func _test_draw_economy() -> void:
	_begin("draw cost and unclaimed rewards")
	var state := _playing(37)
	var initial_chips: int = state.chips
	var result: Dictionary = Rules.pull(state)
	_success(result, "first pull")
	_check(state.chips == initial_chips - Tuning.PULL_COST, "pull charges its cost once")
	_check(state.drawing and _has_event(result.events, "draw_started"), "pull starts a visible draw")
	var before: Dictionary = state.duplicate(true)
	_rejected(Rules.pull(state), state, before, "pull during an active draw")
	_finish_draw(state)
	_check(_card_count(state.reels) == 3, "draw creates three rewards")
	_check(_first_card(state.reels, "fighter") >= 0, "every draw includes a fighter")
	var identifiers: Array[int] = []
	for card: Dictionary in state.reels:
		_check(not identifiers.has(int(card.uid)), "reward has a unique card identifier")
		identifiers.append(int(card.uid))
		_check(Tuning.CARDS.has(card.kind), "reward kind belongs to the shared catalog")
	var manual: Dictionary = state.duplicate(true)
	var automatic: Dictionary = state.duplicate(true)
	var chips_before_sale: int = manual.chips
	for index in range(3):
		_success(Rules.sell_card(manual, "reel", index), "manual reward sale")
	_check(manual.chips - chips_before_sale < Tuning.PULL_COST, "selling all rewards cannot fund an infinite pull loop")
	_success(Rules.pull(manual), "pull after explicit sales")
	_success(Rules.pull(automatic), "pull with unclaimed rewards")
	_check(automatic == manual, "unclaimed rewards settle like explicit sales before the next pull")


func _test_sale_credit_boundary() -> void:
	_begin("unclaimed reward credit at the affordability boundary")
	var state := _playing(371)
	_success(Rules.pull(state), "first boundary draw")
	_finish_draw(state)
	for index in range(3):
		_success(Rules.use_card(state, "reel", index, Tuning.SUMMON_AREA.get_center()), "spend the first reward without sale income")
	_success(Rules.pull(state), "second boundary draw")
	_finish_draw(state)
	var sale_credit: int = _card_count(state.reels) * Tuning.SALE_VALUE
	_check(state.chips + sale_credit < Tuning.PULL_COST, "actual two-draw balance is insufficient even with all unclaimed rewards")
	var before: Dictionary = state.duplicate(true)
	_rejected(Rules.pull(state), state, before, "pull below the combined cash and reward credit requirement")
	_advance(state, Tuning.INCOME_INTERVAL)
	_check(state.chips < Tuning.PULL_COST and state.chips + sale_credit == Tuning.PULL_COST,
		"normal income makes cash and unclaimed rewards exactly sufficient")
	var result: Dictionary = Rules.pull(state)
	_success(result, "pull using the exact combined balance")
	_check(state.chips == 0 and _card_count(state.reels) == 0 and state.drawing,
		"credit-funded pull sells rewards once and spends the complete draw cost")
	_check(_has_event(result.events, "sale") and _has_event(result.events, "draw_started"),
		"credit-funded pull emits its real sale and draw events")
	before = state.duplicate(true)
	_rejected(Rules.pull(state), state, before, "duplicate pull after consuming the reward credit")
	_finish_draw(state)


func _test_card_ownership() -> void:
	_begin("card ownership and free placement")
	var state := _playing(181)
	_success(Rules.pull(state), "ownership draw")
	_finish_draw(state)
	var fighter_index := _first_card(state.reels, "fighter")
	if not _check(fighter_index >= 0, "ownership fixture includes a real fighter reward"):
		return
	var before: Dictionary = state.duplicate(true)
	_rejected(Rules.use_card(state, "reel", fighter_index, Vector2(1300, 320)), state, before, "summon outside the allied area")
	var summon_point := Vector2(315.25, 275.75)
	var actor_count: int = state.actors.size()
	var used: Dictionary = Rules.use_card(state, "reel", fighter_index, summon_point)
	_success(used, "free-position summon")
	_check(state.reels[fighter_index].is_empty(), "summon consumes the source card")
	_check(state.actors.size() == actor_count + 1, "summon creates exactly one fighter")
	_check(state.actors.back().p == summon_point, "summon preserves the precise point without a deployment grid")
	_check(_has_event(used.events, "summon"), "summon emits its presentation event")
	before = state.duplicate(true)
	_rejected(Rules.use_card(state, "reel", fighter_index, summon_point), state, before, "reuse a consumed fighter")
	var store_index := _first_card(state.reels)
	var stored_card: Dictionary = state.reels[store_index].duplicate(true)
	_success(Rules.store_card(state, store_index), "store a real reward")
	_check(state.reels[store_index].is_empty(), "store empties the original reel")
	_check(_card_count(state.hand) == 1 and state.hand[0] == stored_card, "store preserves the complete card in one hand slot")
	before = state.duplicate(true)
	_rejected(Rules.store_card(state, store_index), state, before, "store an empty reel twice")
	_success(Rules.use_card(state, "hand", 0, Vector2(415.5, 360.25)), "use a stored card")
	_check(state.hand[0].is_empty(), "using a hand card consumes its slot")
	before = state.duplicate(true)
	_rejected(Rules.use_card(state, "hand", 0, Vector2(415.5, 360.25)), state, before, "reuse an empty hand slot")
	var sale_index := _first_card(state.reels)
	var chips_before: int = state.chips
	var sold: Dictionary = Rules.sell_card(state, "reel", sale_index)
	_success(sold, "sell remaining reward")
	_check(state.reels[sale_index].is_empty() and state.chips > chips_before, "sale consumes its card and grants chips")
	_check(_has_event(sold.events, "sale"), "sale emits its event")
	before = state.duplicate(true)
	_rejected(Rules.sell_card(state, "reel", sale_index), state, before, "sell a consumed reward twice")


func _test_full_hand() -> void:
	_begin("full hand preserves reel actions")
	var state := _playing(915)
	# Isolate card capacity from wave balance with actual production combat actors.
	Rules.spawn_actor(state, "guard", "ally", Vector2(510, 250))
	Rules.spawn_actor(state, "guard", "ally", Vector2(510, 500))
	Rules.spawn_actor(state, "gunner", "ally", Vector2(420, 385))
	for _round in range(2):
		_success(Rules.pull(state), "hand-filling pull")
		_finish_draw(state)
		for index in range(3):
			_success(Rules.store_card(state, index), "fill a hand slot")
	_check(_card_count(state.hand) == 6, "two real draws fill all six slots")
	var required_income: int = maxi(0, Tuning.PULL_COST - int(state.chips))
	var intervals: int = ceili(float(required_income) / float(Tuning.INCOME_AMOUNT))
	var waiting_frames: int = ceili((intervals + 1) * Tuning.INCOME_INTERVAL / STEP)
	for _frame in range(waiting_frames):
		if state.chips >= Tuning.PULL_COST or state.status != "playing":
			break
		Rules.step(state, STEP)
	if not _check(state.status == "playing" and state.chips >= Tuning.PULL_COST, "normal income funds a third draw before the camp falls"):
		return
	_success(Rules.pull(state), "pull with a full hand")
	_finish_draw(state)
	var fighter_index := _first_card(state.reels, "fighter")
	if not _check(fighter_index >= 0, "full-hand draw contains a fighter"):
		return
	var before: Dictionary = state.duplicate(true)
	_rejected(Rules.store_card(state, fighter_index), state, before, "store into a full hand")
	_success(Rules.use_card(state, "reel", fighter_index, Vector2(412.25, 441.5)), "use a reel fighter while the hand is full")
	_check(_card_count(state.hand) == 6 and state.reels[fighter_index].is_empty(), "full hand remains intact after direct reel use")


func _test_diagonal_pursuit() -> void:
	_begin("open two-dimensional pursuit")
	var state := _playing(41)
	var ally: Dictionary = Rules.spawn_actor(state, "guard", "ally", Vector2(460, 240))
	var enemy: Dictionary = Rules.spawn_actor(state, "brute", "enemy", Vector2(720, 430))
	enemy.frozen_until = 20.0
	var origin: Vector2 = ally.p
	var gap: float = origin.distance_to(enemy.p)
	_advance(state, 1.0)
	_check(ally.p.x > origin.x + 5.0 and ally.p.y > origin.y + 5.0, "fighter travels across both axes toward a diagonal enemy")
	_check(ally.p.distance_to(enemy.p) < gap - 10.0, "fighter closes the target distance")
	_check(ally.v.length() > 1.0 and ally.target_id == enemy.id, "fighter owns a live target and active steering velocity")
	_check(Tuning.FIELD.has_point(ally.p), "steering stays within the playfield")


func _test_attack_range() -> void:
	_begin("attacks require actual range")
	var far_state := _playing(51)
	Rules.spawn_actor(far_state, "guard", "ally", Vector2(400, 300))
	var far_enemy: Dictionary = Rules.spawn_actor(far_state, "bulwark", "enemy", Vector2(760, 300))
	far_enemy.frozen_until = 20.0
	var health: float = far_enemy.health
	var far_events := _advance(far_state, 0.25)
	_check(far_enemy.health == health and not _has_event(far_events, "hit", far_enemy.id), "distant melee targets take no premature damage")
	var near_state := _playing(52)
	Rules.spawn_actor(near_state, "guard", "ally", Vector2(430, 300))
	var near_enemy: Dictionary = Rules.spawn_actor(near_state, "brute", "enemy", Vector2(465, 300))
	near_enemy.frozen_until = 20.0
	health = near_enemy.health
	var near_events := _advance(near_state, 2.0)
	_check(near_enemy.health < health, "nearby melee targets take damage after an attack windup")
	_check(_has_event(near_events, "attack") and _has_event(near_events, "hit", near_enemy.id), "attack and actual target hit are both observable")


func _test_target_reselection() -> void:
	_begin("death and target reselection")
	var state := _playing(61)
	var ally: Dictionary = Rules.spawn_actor(state, "guard", "ally", Vector2(460, 300))
	var first: Dictionary = Rules.spawn_actor(state, "imp", "enemy", Vector2(495, 300))
	var second: Dictionary = Rules.spawn_actor(state, "brute", "enemy", Vector2(535, 320))
	first.health = 1.0
	first.frozen_until = 20.0
	second.frozen_until = 20.0
	var second_health: float = second.health
	var events := _advance(state, 2.5)
	_check(first.health <= 0.0 and _has_event(events, "death"), "first target dies through real combat")
	_check(ally.target_id != first.id, "fighter releases its dead target")
	_check(second.health < second_health and _has_event(events, "hit", second.id), "fighter pursues and attacks the next living enemy")
	_check(state.kills == 1, "a single enemy death increments kills once")


func _test_ranged_retreat() -> void:
	_begin("ranged fighters create distance")
	var state := _playing(71)
	var ally: Dictionary = Rules.spawn_actor(state, "gunner", "ally", Vector2(460, 350))
	var enemy: Dictionary = Rules.spawn_actor(state, "brute", "enemy", Vector2(480, 350))
	enemy.frozen_until = 20.0
	var origin: Vector2 = ally.p
	var initial_gap: float = ally.p.distance_to(enemy.p)
	_advance(state, 0.6)
	_check(ally.p.x < origin.x - 5.0, "gunner moves away from an enemy on its east side")
	_check(ally.p.distance_to(enemy.p) > initial_gap + 10.0, "gunner gains room instead of remaining in melee")
	_check(ally.target_id == enemy.id, "retreat retains the live firing target")


func _find_spell_rewards() -> Dictionary:
	var rewards: Dictionary = {}
	for seed_value in range(1, 161):
		var state := _playing(seed_value)
		_success(Rules.pull(state), "real spell search draw")
		_finish_draw(state)
		for index in range(state.reels.size()):
			var card: Dictionary = state.reels[index]
			if card.category == "spell" and not rewards.has(card.kind):
				rewards[card.kind] = {"seed": seed_value, "index": index}
		if rewards.size() == Tuning.SPELLS.size():
			break
	return rewards


func _test_spells() -> void:
	_begin("real spell reward coverage")
	var rewards := _find_spell_rewards()
	if not _check(rewards.size() == Tuning.SPELLS.size(), "finite real draws expose all six spell kinds"):
		return
	for kind: String in Tuning.SPELLS:
		_begin("area spell " + kind)
		var reward: Dictionary = rewards[kind]
		var state := _playing(int(reward.seed))
		_success(Rules.pull(state), "spell fixture pull")
		_finish_draw(state)
		_check(state.reels[int(reward.index)].kind == kind, "fixture replays its actual spell card")
		var before: Dictionary = state.duplicate(true)
		_rejected(Rules.use_card(state, "reel", int(reward.index), Vector2(120, 60)), state, before, "spell outside the field")
		var center := Vector2(600, 350)
		if kind == "heal":
			center = Vector2(250, 385)
			state.camp_hp = state.camp_max_hp - 20.0
		var near_enemy: Dictionary = Rules.spawn_actor(state, "brute", "enemy", center + Vector2(20, 0))
		var far_enemy: Dictionary = Rules.spawn_actor(state, "brute", "enemy", Vector2(1200, 560))
		var near_ally: Dictionary = Rules.spawn_actor(state, "guard", "ally", center + Vector2(10, 10))
		var far_ally: Dictionary = Rules.spawn_actor(state, "guard", "ally", Vector2(1100, 560))
		near_ally.health -= 17.0
		far_ally.health -= 17.0
		if kind != "ice":
			near_enemy.frozen_until = state.time + 30.0
			far_enemy.frozen_until = state.time + 30.0
		if kind == "barrier":
			near_ally.shield = 20.0
		var near_health: float = near_enemy.health
		var far_health: float = far_enemy.health
		var ally_health: float = near_ally.health
		var far_ally_health: float = far_ally.health
		var enemy_origin: Vector2 = near_enemy.p
		var far_origin: Vector2 = far_enemy.p
		var used: Dictionary = Rules.use_card(state, "reel", int(reward.index), center)
		_success(used, "cast " + kind)
		_check(state.reels[int(reward.index)].is_empty(), "spell consumes the real source card")
		var found_spell_event := false
		for event: Dictionary in used.events:
			if event.kind == "spell":
				found_spell_event = event.spell == kind and event.p == center and event.radius == Tuning.CARDS[kind].radius
		_check(found_spell_event, "spell event describes the actual center and authored radius")
		match kind:
			"ice":
				_check(near_enemy.frozen_until > state.time and far_enemy.frozen_until <= state.time, "freeze affects only enemies inside its circle")
				_advance(state, Tuning.FREEZE_DURATION + 0.1)
				_check(near_enemy.frozen_until <= state.time, "freeze expires after its authored duration")
			"lightning", "blast":
				_check(near_enemy.health < near_health and far_enemy.health == far_health, "damage stays within the enemy area")
				_check(near_ally.health == ally_health and far_ally.health == far_ally_health, "offensive spell does not damage allies")
				if kind == "blast":
					_check(near_enemy.v.x > 0.0 or near_enemy.p.x > enemy_origin.x, "blast applies an outward impulse")
			"heal":
				_check(near_ally.health == near_ally.max_health and far_ally.health == far_ally_health, "heal caps nearby allies at full health and leaves distant allies unchanged")
				_check(state.camp_hp == state.camp_max_hp, "heal caps a camp inside its circle at full health")
				_check(near_enemy.health == near_health and far_enemy.health == far_health, "heal does not alter enemy health")
			"barrier":
				_check(near_ally.shield == Tuning.SHIELD_AMOUNT and far_ally.shield == 0.0, "barrier refreshes to its fixed amount without stacking or reaching distant allies")
				_check(near_enemy.shield == 0.0, "barrier does not protect an enemy")
				_advance(state, Tuning.SHIELD_DURATION + 0.1)
				_check(near_ally.shield == 0.0, "barrier expires through normal simulation")
			"repel":
				_check(near_enemy.p.x > enemy_origin.x + 100.0 and far_enemy.p == far_origin, "repel moves nearby enemies east and leaves distant enemies in place")
				_check(near_enemy.health == near_health and far_enemy.health == far_health, "repel deals no damage")
				_check(near_enemy.v.x > 0.0 and near_enemy.action != "attack", "repel gives eastward velocity and interrupts attacks")
		before = state.duplicate(true)
		_rejected(Rules.use_card(state, "reel", int(reward.index), center), state, before, "cast a consumed spell again")


func _test_camp_damage_and_defeat() -> void:
	_begin("camp damage and terminal defeat")
	var state := _playing(81)
	Rules.spawn_actor(state, "raider", "enemy", Tuning.CAMP_POSITION + Vector2(45, 0))
	var health: float = state.camp_hp
	var events := _advance(state, 2.0)
	_check(state.camp_hp < health and _has_event(events, "camp_hit"), "an enemy reaching camp causes actual camp damage")
	var doomed := _playing(82)
	doomed.camp_hp = 1.0
	Rules.spawn_actor(doomed, "raider", "enemy", Tuning.CAMP_POSITION + Vector2(45, 0))
	events = _advance(doomed, 2.0)
	_check(doomed.status == "lost" and doomed.camp_hp == 0.0, "real camp damage reaches the lost state")
	_check(_has_event(events, "defeat"), "defeat emits its terminal event")
	var before: Dictionary = doomed.duplicate(true)
	var later_events := _advance(doomed, 2.0)
	_check(doomed == before and later_events.is_empty(), "terminal defeat freezes the run and does not settle twice")
	_rejected(Rules.pull(doomed), doomed, before, "pull after defeat")


func _test_pause() -> void:
	_begin("complete simulation pause")
	var state := _playing(91)
	_success(Rules.pull(state), "draw before pause")
	Rules.spawn_actor(state, "guard", "ally", Vector2(460, 240))
	var enemy: Dictionary = Rules.spawn_actor(state, "brute", "enemy", Vector2(720, 430))
	enemy.frozen_until = 30.0
	_advance(state, 0.25)
	_success(Rules.pause_run(state), "pause active draw and fight")
	_check(state.status == "paused", "pause enters paused status")
	var before: Dictionary = state.duplicate(true)
	var events := _advance(state, 2.0)
	_check(state == before and events.is_empty(), "pause freezes clocks, draw, actors, projectiles and RNG")
	_rejected(Rules.pull(state), state, before, "pull while paused")
	_success(Rules.resume_run(state), "resume")
	_check(state.status == "playing", "resume restores playing")
	var old_time: float = state.time
	var old_progress: float = state.draw_progress
	_advance(state, 0.2)
	_check(state.time > old_time and state.draw_progress > old_progress, "resume advances both simulation and the interrupted draw")
	before = state.duplicate(true)
	_rejected(Rules.resume_run(state), state, before, "resume a run that is already playing")


func _test_first_wave() -> void:
	_begin("normal wave entry")
	var state := _playing(101)
	_advance(state, Tuning.OPENING_DELAY - 0.1)
	_check(state.wave == 0 and state.actors.is_empty(), "opening delay leaves room to draw and deploy")
	var events := _advance(state, 0.2)
	_check(state.wave == 1 and _has_event(events, "wave"), "first authored wave enters through the production timer")
	_check(not state.actors.is_empty(), "first wave introduces actual enemy actors")
	for actor: Dictionary in state.actors:
		_check(actor.side == "enemy" and Tuning.ACTORS.has(actor.kind), "wave actors belong to the enemy roster")
