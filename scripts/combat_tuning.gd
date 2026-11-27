class_name CombatTuning
extends RefCounted

const CANVAS_SIZE := Vector2(1600, 900)
# Reserve space above actor feet for the tallest painted rig and the top HUD.
const FIELD := Rect2(210, 200, 1340, 460)
const SUMMON_AREA := Rect2(250, 230, 520, 390)
const CAMP_POSITION := Vector2(185, 385)
const CAMP_RADIUS := 34.0
const CAMP_MAX_HP := 100.0
const CAMP_WARNING_X := 450.0
const RECALL_RADIUS := 430.0
const PULL_COST := 4
const SALE_VALUE := 1
const DRAW_DURATION := 1.05
const INCOME_INTERVAL := 4.0
const INCOME_AMOUNT := 1
const KILL_REWARD_INTERVAL := 6
const MAX_WAVES := 6
const OPENING_DELAY := 6.0
const STEERING_RESPONSE := 7.0
const DEATH_DURATION := 0.55
const ATTACK_WINDUP := 0.14
const ATTACK_DURATION := 0.40
const HURT_DURATION := 0.24
const PROJECTILE_SPEED := 570.0
const PROJECTILE_LIFETIME := 3.0
const BOUNCE_RADIUS := 190.0
const SHIELD_DURATION := 6.0
const SHIELD_AMOUNT := 48.0
const HEAL_AMOUNT := 45.0
const FREEZE_DURATION := 2.3
const BLAST_DAMAGE := 44.0
const LIGHTNING_DAMAGE := 62.0
const REPEL_DISTANCE := 118.0

const FIGHTERS := ["guard", "spear", "gunner", "fox", "bomber"]
const SPELLS := ["ice", "lightning", "blast", "heal", "barrier", "repel"]
const REWARD_POOL := ["guard", "spear", "gunner", "fox", "bomber", "ice", "lightning", "blast", "heal", "barrier", "repel"]

const CARDS := {
	"guard": {"name": "铜甲卫", "category": "fighter", "description": "持盾迎敌，保护后排", "radius": 23.0},
	"spear": {"name": "红缨枪", "category": "fighter", "description": "主动追击，快速刺杀", "radius": 18.0},
	"gunner": {"name": "火铳客", "category": "fighter", "description": "远程射击，弹丸回弹两次", "radius": 18.0},
	"fox": {"name": "狐符师", "category": "fighter", "description": "符咒减速，拉开交战距离", "radius": 17.0},
	"bomber": {"name": "爆竹匠", "category": "fighter", "description": "范围爆破，压制密集怪群", "radius": 20.0},
	"ice": {"name": "霜封", "category": "spell", "description": "冻结范围内敌人 2.3 秒", "radius": 110.0},
	"lightning": {"name": "天雷", "category": "spell", "description": "落雷重创范围内敌人", "radius": 105.0},
	"blast": {"name": "烈焰", "category": "spell", "description": "范围爆炸并击退敌人", "radius": 118.0},
	"heal": {"name": "回春", "category": "spell", "description": "治疗范围内友军与营地", "radius": 132.0},
	"barrier": {"name": "护符", "category": "spell", "description": "友军获得 48 点护盾，持续 6 秒", "radius": 145.0},
	"repel": {"name": "逐邪", "category": "spell", "description": "将范围内敌人推离营地", "radius": 155.0},
}

const ACTORS := {
	"guard": {"health": 165.0, "speed": 99.0, "range": 35.0, "damage": 12.0, "period": 0.82, "radius": 23.0, "armor": 2.0, "ranged": false},
	"spear": {"health": 96.0, "speed": 133.0, "range": 49.0, "damage": 19.0, "period": 0.67, "radius": 18.0, "armor": 0.0, "ranged": false},
	"gunner": {"health": 76.0, "speed": 115.0, "range": 215.0, "damage": 14.0, "period": 0.96, "radius": 18.0, "armor": 0.0, "ranged": true},
	"fox": {"health": 70.0, "speed": 109.0, "range": 183.0, "damage": 9.0, "period": 1.05, "radius": 17.0, "armor": 0.0, "ranged": true},
	"bomber": {"health": 84.0, "speed": 106.0, "range": 171.0, "damage": 25.0, "period": 1.42, "radius": 20.0, "armor": 0.0, "ranged": true},
	"raider": {"health": 52.0, "speed": 68.0, "range": 27.0, "damage": 7.0, "period": 1.05, "radius": 17.0, "armor": 0.0, "ranged": false, "aggro": 235.0},
	"imp": {"health": 34.0, "speed": 119.0, "range": 23.0, "damage": 5.0, "period": 0.76, "radius": 13.0, "armor": 0.0, "ranged": false, "aggro": 145.0},
	"brute": {"health": 205.0, "speed": 53.0, "range": 39.0, "damage": 20.0, "period": 1.38, "radius": 29.0, "armor": 2.0, "ranged": false, "aggro": 255.0},
	"shaman": {"health": 85.0, "speed": 55.0, "range": 188.0, "damage": 10.0, "period": 1.42, "radius": 19.0, "armor": 0.0, "ranged": true, "aggro": 340.0},
	"bulwark": {"health": 145.0, "speed": 62.0, "range": 30.0, "damage": 9.0, "period": 1.16, "radius": 21.0, "armor": 2.0, "ranged": false, "aggro": 225.0},
	"sapper": {"health": 42.0, "speed": 101.0, "range": 24.0, "damage": 18.0, "period": 1.0, "radius": 15.0, "armor": 0.0, "ranged": false, "aggro": 180.0},
	"boss": {"health": 980.0, "speed": 45.0, "range": 56.0, "damage": 30.0, "period": 1.65, "radius": 43.0, "armor": 3.0, "ranged": false, "aggro": 360.0},
}

const WAVES := [
	{"duration": 26.0, "groups": [
		{"at": 0.0, "kinds": [
			"raider", "raider", "raider", "imp"]},
		{"at": 8.0, "kinds": [
			"raider", "raider", "imp", "imp"]},
		{"at": 16.0, "kinds": [
			"raider", "raider", "raider", "imp"]},
	]},
	{"duration": 28.0, "groups": [
		{"at": 0.0, "kinds": [
			"raider", "raider", "raider", "imp", "imp", "bulwark"]},
		{"at": 7.0, "kinds": [
			"raider", "raider", "imp", "imp", "bulwark", "shaman"]},
		{"at": 15.0, "kinds": [
			"raider", "raider", "raider", "imp", "sapper", "brute"]},
	]},
	{"duration": 30.0, "groups": [
		{"at": 0.0, "kinds": [
			"raider", "raider", "raider", "imp", "imp", "brute", "bulwark", "shaman", "raider", "raider", "imp", "imp",
			"sapper", "sapper", "bulwark", "shaman", "raider", "raider", "raider", "imp", "imp", "brute", "bulwark", "shaman"]},
	]},
	{"duration": 32.0, "groups": [
		{"at": 0.0, "kinds": [
			"raider", "raider", "raider", "raider", "raider", "imp", "imp", "imp", "imp", "brute", "brute", "bulwark",
			"bulwark", "shaman", "shaman", "sapper", "raider", "raider", "raider", "raider", "raider", "imp", "imp", "imp",
			"imp", "brute", "brute", "bulwark", "bulwark", "shaman", "sapper", "sapper"]},
	]},
	{"duration": 34.0, "groups": [
		{"at": 0.0, "kinds": [
			"raider", "raider", "raider", "raider", "raider", "imp", "imp", "imp", "imp", "imp", "brute", "brute", "brute",
			"bulwark", "bulwark", "shaman", "shaman", "sapper", "sapper", "raider", "raider", "raider", "raider", "raider",
			"imp", "imp", "imp", "imp", "imp", "brute", "brute", "bulwark", "bulwark", "bulwark", "shaman", "shaman", "sapper",
			"sapper"]},
	]},
	{"duration": 42.0, "groups": [
		{"at": 0.0, "kinds": [
			"boss", "raider", "raider", "raider", "raider", "imp", "imp", "imp", "imp", "imp", "brute", "brute", "brute",
			"bulwark", "bulwark", "shaman", "shaman", "sapper", "sapper", "raider", "raider", "raider", "raider", "raider",
			"raider", "imp", "imp", "imp", "imp", "imp", "brute", "brute", "brute", "bulwark", "bulwark", "shaman", "shaman",
			"sapper", "sapper", "imp"]},
		{"at": 20.0, "kinds": [
			"imp", "imp", "imp", "raider", "brute", "shaman", "sapper"]},
	]},
]
