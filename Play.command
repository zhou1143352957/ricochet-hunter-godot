#!/bin/zsh
set -e

TASK_PROJECT_DIR="${0:A:h}"
exec /Applications/Godot.app/Contents/MacOS/Godot --path "$TASK_PROJECT_DIR"
