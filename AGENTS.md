# Project instructions

Read [STYLE_GUIDE.md](STYLE_GUIDE.md) before creating or changing any scene, character, model, animation, effect, card, or interface asset.

The approved overall direction is `art/direction/slot-redesign-20261127/concepts/open-battle-v4.png`. The slot machine must preserve the bronze, worn red lacquer, jade, carving, and parchment finish in `slot-machine-v1.png` from the same folder. These references and the existing cast define one shared art direction for this project.

Reuse the accepted character masters in `assets/nightmarket/masters/` and their Blender rigs when adding animations. Match new assets to the full cast, materials, proportions, palette, lighting, foot anchor, and actual in-game size before integration. Keep the runtime art and rig manifests as the asset contracts.

Character presentation uses the authored Blender UV meshes through Godot `Skeleton2D` and `Polygon2D`. Verify the complete authored motion at 60 Hz and inspect real game screenshots for joints, rigid weapons, transparent contours, readable silhouettes, and consistent paint colors.

Keep source prompts, actual generation model and returned dimensions, source images, Blender scenes, and QA reports in `art/source/nightmarket/`. Record only generation inputs and verification that actually occurred.

The gameplay is slot-machine summons and aimed spells in an open, moving battle. Preserve free positioning, autonomous pursuit, monster waves, and camp defense when extending it.

This folder is a Git repository. Check `git status` before editing, preserve unrelated workspace edits and existing user saves, and stage only task-related files. Do not calculate, verify, compare, generate, or cache file hashes.
