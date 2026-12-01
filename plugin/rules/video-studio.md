---
trigger: model_decision
description: Apply automatically whenever the user asks to edit video, create motion graphics, render 3D animation, add SFX/music/captions, or composite/export media.
---

# Video Studio v3.0 — Human-Grade Craft, Free Neural Voice & Closed-Loop Critic (Global)

> **Non-Negotiable Standard:** Every video must feel like a **talented human filmmaker / motion studio** made it — spatial, voice-driven, rhythmically edited, and emotionally paced. Never ship flat slide-decks, static contact-sheet dumps, buried voiceovers, or AI slop.

When the user asks for ANY video, documentary, Instagram Reel / YouTube Short, commercial, 3D animation, or edit:

1. **Reference-First Direction, Free Neural Voice & Curated Music**:
   - Load `video-studio` skill, `references/creative_director.md`, and `references/design_rules_and_negatives.md`.
   - Run `fetch_reference.py` (Are.na moodboard) and inspect `moodboard.png` via `read_file` BEFORE designing scenes.
   - **Voiceover**: If no user VO is provided, generate a crisp, zero-cost human-paced voiceover with exact word timestamps using `voice_gen.py` (free Edge Neural TTS — never invoke local Kokoro/Piper). If user VO exists, run `extract_words.py`.
   - **Music**: Pull mood-matched, pre-verified royalty-free tracks from `music_bank.py` (`documentary_dark`, `tech_launch`, `cinematic_tension`, `minimal_editorial`) or `fetch_asset.py`.

2. **Spatial Motion Craft & Anti-Slop Negative Rules**:
   - Wrap 2D/UI/video scenes in `<SpatialStage>` (`MotionCraft.tsx`) with 3D perspective, continuous subtle camera drift, `<KineticWords>`, `<LightSweep>`, and `<WhipPanCurtain>` / J-cut audio lead-ins (`2–5f`) so no frame ever feels like a flat PowerPoint slide.
   - **NEVER paste static `contact_sheet.png` grids into showcase/launch videos** — embed real playing `<OffthreadVideo>` clips.
   - **Warm Filmic Color Science & 3D**: Use warm charcoal/obsidian palettes, `<FilmFinish>`, `cycles_crisp` + `upscale_gpu.py`, `materials_lib.py`, and the 7 `cinema_camera.py` archetypes verified via `render_all_shots_stylesheet`.

3. **5-Bus Audio + Deep `earshot` + Full-Video Critic Inspection**:
   - Mix via `audio_director.py` (auto pre-normalizes Voice to `-16 LUFS` and Music to `-20 LUFS` + `-5 dB` vocal-pocket EQ + responsive sidechain + 2-pass `linear=true` loudnorm).
   - Audit with `earshot.measure` + `earshot.doctor` (verify `-14 LUFS` YT / `-13 LUFS` IG, `<= -1.0 dBTP`, `0` clips, voice centroid `~1.8 kHz` above music).
   - Run `qa_audit.py` v3.0 (generates `contact_sheet.png` AND `transition_strip.png` before/cut/after filmstrips).
   - Spawn `creative_critic` (`references/creative_critic.md` v3.0) to inspect **`contact_sheet.png`**, **`transition_strip.png`**, AND **the actual `.mp4` video** via `read_file` + `earshot` metrics before delivering.
