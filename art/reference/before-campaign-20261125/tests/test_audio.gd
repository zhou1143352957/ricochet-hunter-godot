extends SceneTree

const Audio = preload("res://scripts/game_audio.gd")
var assertions := 0
var failures := 0

func check(value: bool, label: String) -> void:
	assertions += 1
	if not value:
		failures += 1
		printerr("FAIL: ", label)

func active(voices: Array) -> int:
	return voices.filter(func(voice: AudioStreamPlayer) -> bool: return voice.playing).size()

func has_clip(voices: Array, path: String) -> bool:
	return voices.any(func(voice: AudioStreamPlayer) -> bool: return voice.playing and voice.stream.resource_path == path)

func bus_volume(index: int) -> float:
	return db_to_linear(AudioServer.get_bus_volume_db(index))

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var audio = Audio.new()
	root.add_child(audio)
	check(audio.is_inside_tree(), "Audio setup follows scene-tree entry")
	audio.setup(0.55, 0.8)
	var voices: Array = audio.get("_voices")
	var music: AudioStreamPlayer = audio.get("_music")
	var ambient: AudioStreamPlayer = audio.get("_ambience")
	var music_bus := AudioServer.get_bus_index("Music")
	var sound_bus := AudioServer.get_bus_index("SFX")
	var loop_ref = weakref(ambient.stream)
	var playback_ref = weakref(ambient.get_stream_playback())
	var music_loop_ref = weakref(music.stream)
	var music_playback_ref = weakref(music.get_stream_playback())
	check(music_bus > 0 and sound_bus > 0 and music_bus != sound_bus, "Music and SFX have distinct authored mixer buses")
	check(voices.size() == 3, "There are exactly three effect voices")
	check(music.playing and not music.stream_paused, "The melody starts on the home screen")
	check(ambient.playing and not ambient.stream_paused, "The forest ambience accompanies the music")
	check(music.stream.loop_mode == AudioStreamWAV.LOOP_FORWARD and music.stream.loop_end == 1058400, "The full forty-eight-second melody loops")
	check(ambient.stream.loop_mode == AudioStreamWAV.LOOP_FORWARD and ambient.stream.loop_end == 352800, "The full sixteen-second ambience loops")
	check(music.bus == &"Music" and ambient.bus == &"Music", "Music and atmosphere share the background music control")
	check(voices.all(func(voice: AudioStreamPlayer) -> bool: return voice.bus == &"SFX"), "Every bounded effect voice uses the game sound control")
	check(audio.music_volume == 0.55 and audio.sound_volume == 0.8, "Audio starts from the supplied independent preferences")
	check(is_equal_approx(bus_volume(music_bus), 0.55) and is_equal_approx(bus_volume(sound_bus), 0.8), "Initial slider values reach the actual mixer")
	var events: Array = []
	for repeat in range(20):
		events.append({"kind": "hit", "element": "fire"})
		events.append({"kind": "bounce", "element": "ice"})
	audio.play_events(events)
	check(active(voices) == 1 and has_clip(voices, "res://assets/audio/fire_hit.wav"), "A crowded batch produces one impact cue")
	audio.play_events(events)
	check(active(voices) == 1, "Immediate impacts share their cooldown")
	audio.play_events([{"kind": "chain", "element": "storm"}, {"kind": "reaction", "reaction": "shatter"}])
	check(active(voices) == 2 and has_clip(voices, "res://assets/audio/shatter.wav"), "A reaction outranks a chain in its batch")
	audio.play_events([{"kind": "hurt"}])
	check(active(voices) == 3 and has_clip(voices, "res://assets/audio/hurt.wav"), "A hurt cue can use the third voice")
	audio.play_events([{"kind": "complete"}])
	check(active(voices) == 3 and has_clip(voices, "res://assets/audio/victory.wav"), "Victory bypasses the preceding hurt cooldown and takes a lower priority voice")
	audio.set_music_volume(0.0)
	check(AudioServer.is_bus_mute(music_bus) and not AudioServer.is_bus_mute(sound_bus), "Music zero is complete silence without muting game sounds")
	check(music.playing and not music.stream_paused and active(voices) == 3, "Muting music retains its timeline and active game cues")
	for value: float in [0.17, 0.41, 0.72, 1.0]:
		audio.set_music_volume(value)
		check(is_equal_approx(bus_volume(music_bus), value) and not AudioServer.is_bus_mute(music_bus), "Music dragging updates the actual mixer immediately")
		check(is_equal_approx(bus_volume(sound_bus), 0.8), "Music dragging leaves game sound volume unchanged")
	audio.set_sound_volume(0.0)
	check(active(voices) == 0 and AudioServer.is_bus_mute(sound_bus), "Game sound zero stops existing voices and mutes its bus")
	audio.play_events([{"kind": "launch", "element": "ice"}])
	check(active(voices) == 0, "Silent game sounds cannot queue a later cue")
	check(music.playing and not AudioServer.is_bus_mute(music_bus), "Game sound zero leaves the background melody playing")
	audio.set_sound_volume(0.32)
	check(is_equal_approx(bus_volume(sound_bus), 0.32) and is_equal_approx(bus_volume(music_bus), 1.0), "Sound dragging updates only the sound mixer")
	audio.play_events([{"kind": "launch", "element": "ice"}])
	check(active(voices) == 1, "Restoring game sound allows a fresh cue")
	var running_voices: Array = voices.filter(func(voice: AudioStreamPlayer) -> bool: return voice.playing)
	var effect_start_times: Array = audio.get("_started_at").duplicate()
	var cooldowns: Dictionary = audio.get("_last_at").duplicate()
	var effect_playback: AudioStreamPlayback = running_voices[0].get_stream_playback()
	audio.set_paused(true)
	# Godot reports paused playback as not playing; idle voices have no paused stream.
	check(active(voices) == 0 and running_voices.all(func(voice: AudioStreamPlayer) -> bool: return voice.stream_paused), "Pause freezes existing battle playback without starting idle voices")
	check(music.playing and not music.stream_paused and ambient.playing and not ambient.stream_paused, "Pause and menus retain background music and atmosphere")
	audio.play_events([{"kind": "launch", "element": "fire"}])
	check(active(voices) == 0 and audio.get("_started_at") == effect_start_times and audio.get("_last_at") == cooldowns, "Paused events cannot start a game cue or consume a cooldown")
	check(running_voices[0].get_stream_playback() == effect_playback and running_voices[0].stream_paused, "Pause retains the existing effect playback for resumption")
	audio.set_paused(false)
	check(active(voices) == 1 and running_voices[0].get_stream_playback() == effect_playback and not running_voices[0].stream_paused, "Returning from a panel resumes the same battle cue")
	audio.set_paused(true)
	audio.set_music_volume(0.63)
	check(is_equal_approx(bus_volume(music_bus), 0.63) and not music.stream_paused, "The volume panel can adjust audible music during pause")
	audio.reset()
	check(audio.get("_priorities") == [0, 0, 0] and audio.get("_started_at") == [0, 0, 0], "Reset clears effect ownership")
	check(music.playing and not music.stream_paused and ambient.playing, "Reset keeps both background loops running")
	check(audio.get("_last_at").values().all(func(value: int) -> bool: return value < 0), "Reset clears each cooldown")
	check(audio.music_volume == 0.63 and audio.sound_volume == 0.32, "Restart retains the chosen independent levels")
	audio.set_paused(false)
	audio.play_events(events)
	check(active(voices) == 1, "A fresh run can play its first impact immediately after reset")
	audio.reset()
	check(active(voices) == 0 and music.playing and ambient.playing, "Reset discards old effects while leaving the score running")
	audio.play_events([{"kind": "hurt"}, {"kind": "complete"}, {"kind": "reaction", "reaction": "explosion"}])
	check(active(voices) == 1 and has_clip(voices, "res://assets/audio/victory.wav"), "Same-batch completion outranks hurt and explosion")
	audio.set_paused(true)
	audio.queue_free()
	await process_frame
	await process_frame
	check(not is_instance_valid(audio), "Queued audio node has exited and freed")
	# AudioServer retires stopped playback on its next mix, independent of render frames.
	await create_timer(0.12).timeout
	check(loop_ref.get_ref() == null and music_loop_ref.get_ref() == null, "Exiting releases the private looping WAV resources")
	check(playback_ref.get_ref() == null and music_playback_ref.get_ref() == null, "Exiting releases both background playback instances")
	print("AUDIO TESTS: ", assertions - failures, "/", assertions, " assertions passed")
	quit(1 if failures else 0)

