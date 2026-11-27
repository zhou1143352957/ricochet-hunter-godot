class_name GameAudio
extends Node

const MUSIC = preload("res://assets/nightmarket/audio/nightmarket_loop.wav")
const CLIPS := {
	"lever": preload("res://assets/nightmarket/audio/lever.wav"),
	"reward": preload("res://assets/nightmarket/audio/reward.wav"),
	"summon": preload("res://assets/nightmarket/audio/summon.wav"),
	"spell": preload("res://assets/nightmarket/audio/spell.wav"),
	"hit": preload("res://assets/nightmarket/audio/hit.wav"),
	"camp": preload("res://assets/nightmarket/audio/camp.wav"),
	"victory": preload("res://assets/nightmarket/audio/victory.wav"),
	"defeat": preload("res://assets/nightmarket/audio/defeat.wav"),
}
const EVENT_CLIPS := {
	"draw_started": "lever", "draw_complete": "reward", "summon": "summon",
	"spell": "spell", "hit": "hit", "camp_hit": "camp",
	"victory": "victory", "defeat": "defeat", "sale": "reward", "stored": "reward",
}
const COOLDOWN_MS := {"lever": 500, "reward": 110, "summon": 110, "spell": 160,
	"hit": 95, "camp": 240, "victory": 1500, "defeat": 1500}
const VOICE_COUNT := 8

var _music: AudioStreamPlayer
var _voices: Array[AudioStreamPlayer] = []
var _last_at: Dictionary = {}
var _voice_index := 0


func setup() -> void:
	_music = AudioStreamPlayer.new()
	_music.name = "NightmarketMusic"
	var loop := MUSIC.duplicate() as AudioStreamWAV
	loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
	loop.loop_begin = 0
	loop.loop_end = roundi(loop.get_length() * loop.mix_rate)
	_music.stream = loop
	_music.volume_db = -19.0
	add_child(_music)
	for index in range(VOICE_COUNT):
		var voice := AudioStreamPlayer.new()
		voice.name = "Voice" + str(index)
		voice.volume_db = -11.0
		add_child(voice)
		_voices.append(voice)
	reset()
	_music.play()


func reset() -> void:
	for voice: AudioStreamPlayer in _voices:
		voice.stop()
	for clip: String in CLIPS:
		_last_at[clip] = -int(COOLDOWN_MS[clip])
	_voice_index = 0


func set_muted(muted: bool) -> void:
	AudioServer.set_bus_mute(0, muted)


func set_paused(paused: bool) -> void:
	_music.stream_paused = paused
	for voice: AudioStreamPlayer in _voices:
		voice.stream_paused = paused


func _exit_tree() -> void:
	_music.stop()
	_music.stream = null
	for voice: AudioStreamPlayer in _voices:
		voice.stop()
		voice.stream = null
	_voices.clear()


func play_events(events: Array) -> void:
	var now := Time.get_ticks_msec()
	for event: Dictionary in events:
		if not EVENT_CLIPS.has(event.kind):
			continue
		var clip: String = EVENT_CLIPS[event.kind]
		if now - int(_last_at[clip]) < int(COOLDOWN_MS[clip]):
			continue
		_last_at[clip] = now
		var voice: AudioStreamPlayer = _voices[_voice_index]
		_voice_index = (_voice_index + 1) % VOICE_COUNT
		voice.stream = CLIPS[clip]
		voice.volume_db = -17.0 if clip == "hit" else -11.0
		voice.play()
