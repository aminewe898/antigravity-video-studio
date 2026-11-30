---
trigger: model_decision
description: Apply automatically whenever the user asks to edit video, create motion graphics, render 3D animation, add SFX/music/captions, or composite/export media.
---

# Video Studio v2 — Creative Director & "Human Cinema" (Global)

> **Non-Negotiable Standard:** Every video must feel like a **talented human documentary filmmaker** made it — warm, tactile, physically grounded, and emotionally paced. Never ship cold sterile colors, flat CSS slides, or robotic AI-assembled templates.

When the user asks for ANY video, documentary, Instagram Reel / YouTube Short, commercial, 3D animation, or edit:

1. **Central Creative Director First (Separate Creative Brain from Deterministic Execution)**:
   - Load `video-studio` skill and `references/creative_director.md`.
   - If a voiceover exists, run `extract_words.py` **first** to get exact millisecond per-word timestamps & natural pause pockets.
   - Author an authoritative `director_blueprint.json` with stable `beat_id`s (`ACT_01_BEAT_001`...), target `format` (`LONG_DOC` 16:9 or `SHORT_DOPAMINE` 9:16), bespoke warm `creative_bible`, `visual_intent`, `intentional_hold`, and 5-bus audio states.
   - Run `director_compile.py` to validate coherence and deterministically compile `asset_manifest.json`, `diorama_shots.json`, `audio_cues.json`, `timeline_props.json`, and `qa_spec.json`. Downstream workers never reinterpret the script.

2. **Visual Storytelling Intelligence & Human Tactility**:
   - **Never draw real people, historical hardware, or environments out of crude CSS boxes** when real archival photography (`wikimedia`), historical human video (`archive`), or 3D models (`sketchfab`) exist.
   - **Warm Filmic Color Science**: Ban sterile `#000000` / `#FFFFFF` / cold SaaS defaults. Use warm charcoal (`#161311`), archival paper (`#F1E9DC`), tungsten accents (`#D96B27`), 3 depth planes, and `<FilmFinish>` (35mm grain, warm halation, optical vignette).
   - **Blender 5 Quality, GPU Upscaling & Cinematography (`blender_assets.py` + `cinema_camera.py` + `upscale_gpu.py`)**:
     - For hero 3D renders, default to **`cycles_crisp`** (720p @ 48 OptiX samples + `RGB_ALBEDO_NORMAL` denoising) followed by **`upscale_gpu.py`** (FFmpeg 9 Vulkan `libplacebo` + `FSRCNNX` neural GLSL shader + FidelityFX `cas` -> crisp 1080p or 4K at 100+ FPS) instead of soft 12-sample renders.
     - **NEVER hand-guess 3D camera `(x,y,z)` distances** — always use `compute_framing_distance` + `orbit_position`, and ALWAYS verify EVERY shot via `render_all_shots_stylesheet` + `read_file` before full renders.
     - **NEVER make sudden unmotivated hard cuts from a stopped camera, and NEVER repeat the same generic dolly across videos.** Choose deliberately from the **7 Cinematography Archetypes** in `cinema_camera.py`: `add_continuous_tour` (one-take Bolt spline — default for product commercials), `add_dolly_zoom_vertigo`, `add_static_rack_focus`, `add_light_sweep_tableau`, `add_top_down_twist`, `add_pendulum_parallax`, and `add_whip_match_cut` (velocity-matched 180° shutter cut).
   - **Dual-Format Independence**: Compose `SHORT_DOPAMINE` (`1080×1920`, 9:16) independently with Instagram UI safe zones, `0.8–1.8s` pattern interrupts, `<DopamineCaption>`, and seamless loop-out. Default `LONG_DOC` (`1920×1080`, 16:9) to clean `.srt` CC (no distracting burned-in pills).

3. **5-Bus Silence-First Audio, Closed-Loop QA & Independent Creative Critic**:
   - Mix via `audio_director.py` (`VOICE`, `MUSIC`, `ROOM_TONE` at `-46/-48 dBFS`, auto-varied `FOLEY`, `AMBIENCE`) using true **Score Drops** (`MUSIC -> -∞ dB` while voice continues) and configurable loudness profiles (`youtube_doc` `-14 LUFS`, `ig_reel` `-13 LUFS`, `cinema_archive` `-16 LUFS`).
   - Use `materials_lib.py` for persistent photorealistic PBR identity across shots, and `beat_cache.py` (`diff`/`commit`) for incremental beat re-rendering plus `creative_memory.json` recall.
   - Run `qa_audit.py` (adaptive `2 fps` for Shorts / `1 fps` for Docs + Dead-Hold & Motion-Spike check), audit audio with `earshot.measure`, and for hero commercials/documentaries spawn an **independent read-only Creative Critic subagent** (`references/creative_critic.md`) with zero build history to score all 5 axes (`>= 7/10` required) before delivering.
