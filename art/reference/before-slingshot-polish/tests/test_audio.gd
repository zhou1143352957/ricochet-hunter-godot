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
func _initialize() -> void:
	_run.call_deferred()
func _run() -> void:
	var audio = Audio.new()
	root.add_child(audio)
	check(audio.is_inside_tree(), "Audio setup follows scene-tree entry")
	audio.setup(false)
	var voices: Array = audio.get("_voices")
	var ambient: AudioStreamPlayer = audio.get("_ambience")
	var loop_ref = weakref(ambient.stream)
	var playback_ref = weakref(ambient.get_stream_playback())
	check(voices.size() == 3, "There are exactly three effect voices")
	check(ambient.playing and not ambient.stream_paused, "The ambience starts quietly")
	check(ambient.stream.loop_mode == AudioStreamWAV.LOOP_FORWARD and ambient.stream.loop_end == 352800, "The full sixteen-second WAV loops")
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
	audio.set_muted(true)
	check(active(voices) == 0 and ambient.stream_paused, "Mute stops effects and freezes ambience")
	audio.play_events([{"kind": "launch", "element": "ice"}])
	check(active(voices) == 0, "Muted events cannot start a new cue")
	audio.set_muted(false)
	check(not ambient.stream_paused, "Unmute resumes the same ambience")
	audio.set_paused(true)
	audio.play_events([{"kind": "launch", "element": "ice"}])
	check(active(voices) == 0 and ambient.stream_paused, "Paused events cannot start a new cue")
	audio.reset()
	check(audio.get("_priorities") == [0, 0, 0] and audio.get("_started_at") == [0, 0, 0], "Reset clears effect ownership")
	check(ambient.stream_paused, "Reset does not change the ambience pause state")
	check(audio.get("_last_at").values().all(func(value: int) -> bool: return value < 0), "Reset clears each cooldown")
	audio.set_paused(false)
	audio.play_events(events)
	check(active(voices) == 1, "A fresh run can play its first impact immediately after reset")
	audio.reset()
	check(active(voices) == 0 and ambient.playing and not ambient.stream_paused, "Reset discards old effects while leaving ambience running")
	audio.play_events([{"kind": "hurt"}, {"kind": "complete"}, {"kind": "reaction", "reaction": "explosion"}])
	check(active(voices) == 1 and has_clip(voices, "res://assets/audio/victory.wav"), "Same-batch completion outranks hurt and explosion")
	audio.set_paused(true)
	audio.queue_free()
	await process_frame
	await process_frame
	check(not is_instance_valid(audio), "Queued audio node has exited and freed")
	# AudioServer retires stopped playback on its next mix, independent of render frames.
	await create_timer(0.12).timeout
	check(loop_ref.get_ref() == null, "Exiting releases the private looping WAV")
	check(playback_ref.get_ref() == null, "Exiting releases its paused playback")
	print("AUDIO TESTS: ", assertions - failures, "/", assertions, " assertions passed")
	quit(1 if failures else 0)

