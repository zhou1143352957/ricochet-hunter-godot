class_name GameAudio
extends Node

const AMBIENCE = preload("res://assets/audio/forest_loop.wav")
const CLIPS := {
	"fire_launch": preload("res://assets/audio/fire_launch.wav"),
	"fire_hit": preload("res://assets/audio/fire_hit.wav"),
	"ice_launch": preload("res://assets/audio/ice_launch.wav"),
	"ice_hit": preload("res://assets/audio/ice_hit.wav"),
	"storm_launch": preload("res://assets/audio/storm_launch.wav"),
	"storm_hit": preload("res://assets/audio/storm_hit.wav"),
	"shatter": preload("res://assets/audio/shatter.wav"),
	"melt": preload("res://assets/audio/melt.wav"),
	"explosion": preload("res://assets/audio/explosion.wav"),
	"hurt": preload("res://assets/audio/hurt.wav"),
	"victory": preload("res://assets/audio/victory.wav"),
	"bounce": preload("res://assets/audio/bounce.wav"),
}
const VOICE_COUNT := 3
const AMBIENCE_VOLUME_DB := -27.0
const COOLDOWN_MS := {"launch": 110, "impact": 145, "reaction": 230, "state": 450, "victory": 1000}
const REACTION_PRIORITY := {"explosion": 85, "shatter": 80, "melt": 75}

var _ambience: AudioStreamPlayer
var _voices: Array[AudioStreamPlayer] = []
var _priorities: Array[int] = []
var _started_at: Array[int] = []
var _last_at: Dictionary = {}
var _muted := false
var _paused := false

func setup(muted: bool) -> void:
	_ambience = AudioStreamPlayer.new()
	_ambience.name = "ForestAmbience"
	var loop: AudioStreamWAV = AMBIENCE.duplicate()
	loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
	loop.loop_begin = 0
	loop.loop_end = roundi(loop.get_length() * loop.mix_rate)
	_ambience.stream = loop
	_ambience.volume_db = AMBIENCE_VOLUME_DB
	add_child(_ambience)
	for index in range(VOICE_COUNT):
		var voice := AudioStreamPlayer.new()
		voice.name = "EffectVoice" + str(index + 1)
		add_child(voice)
		_voices.append(voice)
		_priorities.append(0)
		_started_at.append(0)
	reset()
	_ambience.play()
	set_muted(muted)

func reset() -> void:
	for index in range(_voices.size()):
		_voices[index].stop()
		_priorities[index] = 0
		_started_at[index] = 0
	for group: String in COOLDOWN_MS:
		_last_at[group] = -COOLDOWN_MS[group]

func _exit_tree() -> void:
	_ambience.stop()
	_ambience.stream = null
	for voice: AudioStreamPlayer in _voices:
		voice.stop()
		voice.stream = null

func set_muted(muted: bool) -> void:
	_muted = muted
	_ambience.stream_paused = _paused or _muted
	for voice: AudioStreamPlayer in _voices:
		if muted:
			voice.stop()
		voice.stream_paused = _paused or _muted

func set_paused(paused: bool) -> void:
	_paused = paused
	_ambience.stream_paused = _paused or _muted
	for voice: AudioStreamPlayer in _voices:
		voice.stream_paused = _paused or _muted

func _sound_for(event: Dictionary) -> Dictionary:
	match event.kind:
		"complete":
			return {"clip": "victory", "priority": 100, "group": "victory", "volume": -11.0}
		"hurt":
			return {"clip": "hurt", "priority": 90, "group": "state", "volume": -9.0}
		"reaction":
			return {"clip": event.reaction, "priority": REACTION_PRIORITY[event.reaction], "group": "reaction", "volume": -9.0}
		"launch":
			return {"clip": event.element + "_launch", "priority": 50, "group": "launch", "volume": -9.0}
		"chain":
			return {"clip": "storm_hit", "priority": 35, "group": "impact", "volume": -13.0}
		"hit":
			return {"clip": event.element + "_hit", "priority": 30, "group": "impact", "volume": -12.0}
		"bounce":
			return {"clip": "bounce", "priority": 10, "group": "impact", "volume": -18.0}
	return {}

func play_events(events: Array) -> void:
	if _muted or _paused:
		return
	var selected: Dictionary = {}
	for event: Dictionary in events:
		var sound: Dictionary = _sound_for(event)
		if not sound.is_empty() and (selected.is_empty() or sound.priority > selected.priority):
			selected = sound
	if selected.is_empty():
		return
	var now := Time.get_ticks_msec()
	if now - _last_at[selected.group] < COOLDOWN_MS[selected.group]:
		return
	# One cue represents a physics batch; chains cannot multiply the impact sound.
	if _play_clip(selected, now):
		_last_at[selected.group] = now

func _play_clip(sound: Dictionary, now: int) -> bool:
	var selected := -1
	for index in range(_voices.size()):
		if not _voices[index].playing:
			selected = index
			break
		if selected == -1 or _priorities[index] < _priorities[selected] or (_priorities[index] == _priorities[selected] and _started_at[index] < _started_at[selected]):
			selected = index
	if _voices[selected].playing and _priorities[selected] > sound.priority:
		return false
	var voice: AudioStreamPlayer = _voices[selected]
	voice.stop()
	voice.stream = CLIPS[sound.clip]
	voice.volume_db = sound.volume
	voice.pitch_scale = 1.0
	voice.play()
	_priorities[selected] = sound.priority
	_started_at[selected] = now
	return true
