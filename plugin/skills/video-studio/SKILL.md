---
name: video-studio
description: >-
  End-to-end local-first video editing, 2D motion graphics, headless Blender 5 3D cinema,
  CC0/CC-BY archival photo & video sourcing, Earshot audio/beat-sync, Whisper word timing,
  5-bus silence-first mixing, and closed-loop craft QA. Use automatically for any video,
  documentary, Instagram Reel/Short, motion, 3D animation, commercial, or title-sequence request.
---

# Video Studio v2 — Master Runbook

> Always read [references/creative_director.md](./references/creative_director.md) and [references/master_craft_bible.md](./references/master_craft_bible.md) (plus machine-readable [references/director_presets.json](./references/director_presets.json)) before planning any film. For complex 3D look-dev or camera choreography, also read [references/creative_direction.md](./references/creative_direction.md) and [references/cinematography.md](./references/cinematography.md).

## 1. One-Shot v2 Pipeline & Tool Map

Scripts root: `C:\Users\amine\.gemini\config\plugins\video-studio\skills\video-studio\scripts\`

| Stage | Tool / Script | Responsibility |
| :--- | :--- | :--- |
| **1. Word Timing** | `extract_words.py` | FFmpeg 9 GPU Whisper (`format=json:max_len=1`) -> exact ms `words.json`, natural pause pockets, & clean `.srt` |
| **2. Director Compiler** | `director_compile.py` | Validates `director_blueprint.json` (soft craft warnings + deliberate overrides) and compiles all 5 worker manifests |
| **3. Human & Archival Media** | `fetch_asset.py` | `--source wikimedia\|archive\|openverse\|sketchfab\|polyhaven\|ambientcg` + `batch --manifest` with fallbacks & `ATTRIBUTION_LEDGER.json` |
| **4. Warm 3D Dioramas** | `blender_diorama.py` | Single-process Blender 5 warm tungsten 3D sets, 3D-mounted archival prints, multi-angle coverage at native fps (`use_persistent_data=True`) |
| **4b. Hero 3D Look-Dev & Camera** | `blender_assets.py` + `cinema_camera.py` | `cycles_crisp` (720p@48spp OptiX + Albedo/Normal), math-locked framing (`compute_framing_distance`), **7 Cinematography Archetypes** (`add_continuous_tour`, `add_dolly_zoom_vertigo`, `add_static_rack_focus`, `add_light_sweep_tableau`, `add_top_down_twist`, `add_pendulum_parallax`, `add_whip_match_cut`), `render_all_shots_stylesheet` |
| **4c. Vulkan GPU Upscaler** | `upscale_gpu.py` | FFmpeg 9 Vulkan `libplacebo` + `FSRCNNX` neural GLSL shader + FidelityFX `cas` -> crisp `1080p` / `4k` at 100+ FPS on RTX GPU |
| **4d. Material Library & Beat Cache** | `materials_lib.py` + `beat_cache.py` | 10 consistent photorealistic PBR shaders (titanium, bronze, sapphire, basalt, travertine, walnut) + incremental beat hash cache & `creative_memory.json` |
| **5. Remotion Studio Kit** | [resources/remotion-starter/src/studio/](./resources/remotion-starter/src/studio/) | `<ArchivalPrint>`, `<HumanFootage>`, `<SplitCompare>`, `<FilmFinish>`, `<DopamineCaption>` (independent 16:9 & 9:16) |
| **6. 5-Bus Audio Director** | `audio_director.py` + Earshot MCP | `VOICE`, `MUSIC` (multi-act crossfade + Score Drops to `-∞ dB`), `ROOM_TONE` (`-48 dBFS`), pitch-varied `FOLEY`, `AMBIENCE` + delivery-profile `loudnorm` |
| **7. Closed-Loop QA & Critic** | `qa_audit.py` + [creative_critic.md](./references/creative_critic.md) | Adaptive `2fps`/`1fps` Dead-Hold & Motion-Spike detector, adaptive contact sheet, `earshot.measure`, + independent read-only Creative Critic subagent |

---

## 2. Verified Windows & Version Rules

- **FFmpeg 9.0.2**: Use `-/filter_complex <file>` (`-filter_complex_script` was removed). Finalize video with `scale=out_color_matrix=bt709:out_range=tv,format=yuv420p` and `-c:v h264_nvenc -preset p6 -rc vbr -cq 17 -b:v 0 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart`.
- **Blender 5.0.1**: Launch `blender --background --factory-startup --python <script.py> -- ...`. Use `cycles_hero` for 1-frame style verification and `cycles_turbo` (`use_persistent_data=True`) for multi-angle diorama animations. Never stretch 3D plates with `playbackRate < 0.85` in Remotion.
- **PowerShell 5.1**: Wrap native `2>&1` stderr captures with `$ErrorActionPreference = "Continue"`.

---

## 3. Mandatory Closed-Loop QA Gate

Before reporting any render complete:
1. Run `qa_audit.py --video <mp4> --spec <qa_spec.json> --out-dir <qa_dir>` (must return `PASS`; if `NEEDS_DIRECTOR_REVISION`, inspect `qa_feedback.json` and fix the flagged `beat_id`s).
2. Visually inspect `contact_sheet.png` via `read_file` (verify warm color science, physical depth, real archival framing, typography clearance, and safe zones).
3. Run `earshot.measure` on the final `.mp4` (verify loudness matches delivery profile, true peak `<= -1.0 dBTP`, zero clipping, and healthy dynamic contrast).
