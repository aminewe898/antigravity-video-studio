# Video Studio v3.1 — Complete Architecture & Creative Accountability Reference

> **Evolution:** `v1.0` Production infrastructure → `v2.0` Creative intelligence → `v3.0` Human-like craftsmanship (neural voice, music bank, Are.na moodboards, transition strips) → **`v3.1` Creative accountability** (`style_system.json` → `style.ts` + syntax-aware TypeScript AST TSX lint, pixel-level per-beat luma & accent-% QA with `embedded_media_waivers`, genuinely blinded 20-pt binary Creative Critic, `AUTONOMOUS_MODE` vs `SUPERVISED_MODE`, and `pytest` gate suite).

> **Local-First, Zero-Cost Autonomous Film, Documentary & Commercial Studio**
> Engineered around one non-negotiable standard: **films people genuinely want to keep watching**, indistinguishable from a talented human filmmaker — backed by an **Independent Multimodal Creative Critic**, a **Master Craft Bible**, **4K RTX Vulkan neural upscaling**, **5-bus silence-first linear mastering**, and **independent 16:9 & 9:16 production engines**.

---

## 1. End-to-End Closed-Loop System Architecture

Creative intelligence, deterministic compilation, GPU production workers, technical QA, and independent artistic criticism are cleanly separated:

```mermaid
flowchart TD
    IN["Brief / Script / Voiceover + Format<br/>(LONG_DOC 16:9 | SHORT_DOPAMINE 9:16 | COMMERCIAL)"] --> TIM["1. Word-Level Timing Extractor<br/>(extract_words.py · FFmpeg 9 GPU Whisper JSON + Pauses)"]
    MEM["Creative Memory & Craft Bible<br/>(master_craft_bible.md · director_presets.json · creative_memory.json)"] --> PLAN
    TIM --> PLAN["2. CENTRAL CREATIVE DIRECTOR (LLM Planner)<br/>Truth-Weighted Medium Selection · Emotional Arc · Silence Map"]
    PLAN --> BP["director_blueprint.json<br/>(Authoritative Source of Truth with stable beat_ids)"]
    BP --> COMP["3. Deterministic Compiler & Beat Cache<br/>(director_compile.py + beat_cache.py)<br/>Preset resolution · Anti-AI-Slop CV check · Incremental beat hashing"]

    COMP -->|"asset_manifest.json"| M1["Human & Archival Fetcher (fetch_asset.py)<br/>Wikimedia · Internet Archive Clips · Openverse · Sketchfab · Poly Haven"]
    COMP -->|"diorama_shots.json"| M2["Blender 5 Cinema Engine<br/>cycles_crisp (720p@48spp OptiX) · materials_lib.py · Math-Locked 7 Camera Archetypes"]
    M2 --> UP["RTX Vulkan GPU Upscaler (upscale_gpu.py)<br/>FFmpeg 9 libplacebo + FSRCNNX GLSL + FidelityFX CAS -> 1080p / 4K"]
    COMP -->|"audio_cues.json"| M3["5-Bus Silence-First Audio Director (audio_director.py)<br/>VOICE · MUSIC (Score Drops) · ROOM_TONE · Pitch-Varied FOLEY · 2-Pass Linear Loudnorm"]
    COMP -->|"timeline_props.json"| M4["Remotion Human Cinema & Dopamine Kit<br/>ArchivalPrint · HumanFootage · SplitCompare · FilmFinish · DopamineCaption"]

    M1 --> M2
    M1 --> M4
    UP --> M4
    M4 --> MUX["FFmpeg 9 NVENC Master Mux<br/>BT.709 TV-Range · Delivery Profile Loudness"]
    M3 --> MUX
    COMP -->|"qa_spec.json"| QA["4. Technical & Motion QA (qa_audit.py v2.1 + Earshot)<br/>Adaptive 2fps/1fps Dead-Hold & Motion-Spike Check · Contact Sheet · LUFS/LRA"]
    MUX --> QA
    QA --> CRIT["5. INDEPENDENT MULTIMODAL CREATIVE CRITIC<br/>(Separate Read-Only Subagent · Zero Build History)<br/>5-Axis Artistic Rubric (>= 7/10 required on all axes)"]
    CRIT -->|"REVISE (exact beat_ids -> incremental re-render)"| PLAN
    CRIT -->|"PASS -> log learnings to creative_memory.json"| OUT["Final 1080p / 4K Master + ATTRIBUTION_LEDGER.json"]
```

---

## 2. Installed Global Plugin Tree

Location: `~/.gemini/config/plugins/video-studio/`

```text
video-studio/
├── plugin.json
├── rules/
│   └── video-studio.md                      # Global v2.2 auto-trigger engineering & taste rules
└── skills/video-studio/
    ├── SKILL.md                             # Master v2.2 pipeline runbook
    ├── references/
    │   ├── master_craft_bible.md            # Synthesized craft bible (Nolan, Fincher, Deakins, Fern, HTX, MKBHD, Apple, Vox)
    │   ├── director_presets.json            # Machine-readable JSON taxonomy (cameras, lights, transitions, silence, springs, safe zones)
    │   ├── creative_director.md             # Visual Storytelling Intelligence & Human Cinema rules
    │   ├── creative_critic.md               # Independent 5-axis adversarial Critic rubric
    │   ├── creative_direction.md            # Multi-material look-dev, weathering, chiaroscuro
    │   └── cinematography.md                # Camera grammar, breathing room, J-cuts
    ├── resources/remotion-starter/src/studio/
    │   ├── palette.ts                       # Warm Kodak/Darkroom palettes + verified 2026 9:16 safe zones
    │   ├── FilmFinish.tsx                   # Temporal 35mm grain, warm halation, optical vignette
    │   ├── ArchivalPrint.tsx                # 3-plane physical darkroom print + hand-drawn SVG callouts
    │   ├── HumanFootage.tsx                 # Real archival video clips with 16mm/35mm warm grade
    │   ├── SplitCompare.tsx                 # Tactile side-by-side (16:9) / stacked (9:16) comparison
    │   └── DopamineCaption.tsx              # Instagram/TikTok/Shorts-safe active-word spring captions
    └── scripts/
        ├── extract_words.py                 # FFmpeg 9 GPU Whisper word-level JSON + pause detector
        ├── director_compile.py              # Deterministic blueprint validator (incl. shot-length CV check) & 5-manifest compiler
        ├── beat_cache.py                    # Incremental beat content-hash cache + creative_memory.json ledger
        ├── fetch_asset.py                   # Wikimedia, Internet Archive clips, Sketchfab, Poly Haven, ambientCG, Openverse
        ├── materials_lib.py                 # 10 consistent photorealistic Blender 5 PBR shaders (Persistent Visual Identity)
        ├── blender_assets.py                # cycles_crisp (720p@48spp), cycles_turbo, cycles_hero, PBR & compositor
        ├── blender_diorama.py               # Fern-style warm tungsten 3D desk dioramas with 3D-mounted prints
        ├── cinema_camera.py                 # Math-locked framing, 7 cinematography archetypes, 4-pose all-shots stylesheet
        ├── upscale_gpu.py                   # RTX Vulkan libplacebo + FSRCNNX GLSL + FidelityFX CAS -> 1080p / 4K
        ├── audio_director.py                # 5-bus silence-first FFmpeg 9 mixer with 2-pass linear=true loudnorm
        ├── qa_audit.py                      # Adaptive 2fps/1fps Dead-Hold & Motion-Spike detector + beat_id feedback
        └── qa_verify.ps1 / cut_silences.py / auto_captions.ps1 / audio_master.ps1
```

---

## 3. Core Engineering Pillars

### 1. Separation of Creative Brain, Deterministic Compiler & Independent Critic
- **Creative Planner (LLM)**: Guided by `master_craft_bible.md` and `creative_memory.json`, selects truth-weighted mediums (`1–5` evidence hierarchy) and authors `director_blueprint.json` with stable `beat_id`s.
- **Deterministic Compiler (`director_compile.py` + `beat_cache.py`)**: Validates schema, flags anti-AI-slop monotony (`CV < 0.18`), hashes each beat so revisions only re-render dirty beats, and compiles all 5 worker manifests.
- **Independent Multimodal Creative Critic (`creative_critic` subagent)**: Spawned as a separate read-only agent with **zero build memory**. Inspects `contact_sheet.png`, `qa_feedback.json`, and `earshot.measure` across 5 axes (**Narrative Truth, Material/Lighting Realism, Camera Intentionality, Transition/Pacing Flow, Emotional/Sonic Impact**). Blocks release (`REVISE`) if any axis scores `< 7/10`, returning exact `beat_id` fixes.

### 2. Persistent Visual Identity & Math-Locked Cinematography
- **Global PBR Material Library (`materials_lib.py`)**: 10 verified physically calibrated shaders (`obsidian_titanium`, `natural_titanium`, `champagne_bronze`, `sapphire_glass`, `honed_basalt`, `warm_travertine`, `oiled_walnut`, `archival_paper`, `matte_baffle`, `photon_core`).
- **Math-Locked Framing (`cinema_camera.py`)**: `compute_framing_distance(subject, lens, fill_ratio, aspect)` + `orbit_position` prevents microscope/too-close framing; `render_all_shots_stylesheet` renders all key poses into a 2×2 PNG in `~6s` for visual sign-off before animation renders.
- **7 Cinematography Archetypes**: `add_continuous_tour` (one-take Bolt spline, zero sudden cuts), `add_dolly_zoom_vertigo`, `add_static_rack_focus`, `add_light_sweep_tableau`, `add_top_down_twist`, `add_pendulum_parallax`, and `add_whip_match_cut`.

### 3. `cycles_crisp` + RTX Vulkan Neural GPU Upscaling
- Renders at **720p (`67%`) @ 48 OptiX samples + `RGB_ALBEDO_NORMAL` denoising** (4× cleaner reflections/metal in 25% less time than 1080p@12spp), then upscales on the RTX 5060 via **`upscale_gpu.py`** (FFmpeg 9 Vulkan `libplacebo` + `FSRCNNX_x2_16-0-4-1.glsl` + FidelityFX `CAS`) to **1080p** or **4K (`3840×2160`)**.

### 4. 5-Bus Silence-First Audio with Two-Pass Linear Mastering
- 5 independent FFmpeg 9 buses (`VOICE`, `MUSIC`, `ROOM_TONE` at `-46/-48 dBFS`, pitch-varied `FOLEY`, `AMBIENCE`) distinguishing **Score Drops** from **Full Silence Beats**.
- **Two-Pass `linear=true` `loudnorm`** measures integrated loudness/LRA/true peak first and applies pure linear gain so Score Drops and silence pockets are never compressed or pumped back up.

### 5. Dual-Format Engines & Adaptive Craft QA
- **`LONG_DOC` (`1920×1080`)**: Clean `.srt` CC, `1 fps` Dead-Hold scan (`≤ 4.2s`, respecting `intentional_hold: true`), `youtube_doc` `-14` to `-16 LUFS`.
- **`SHORT_DOPAMINE` (`1080×1920`)**: Independent vertical staging, verified 2026 universal safe box (`x=[144,756), y=[312,1224)`), `<DopamineCaption>`, **`2 fps` (0.5s)** Dead-Hold & Motion-Spike scan (`≤ 1.8s`), `ig_reel` `-13.5 LUFS`.

---

## 4. Verified Local Hardware Benchmarks (RTX 5060 Laptop GPU)

| Stage | Verified Performance |
| :--- | :--- |
| **FFmpeg 9 GPU Whisper (`extract_words.py`)** | `347` words + pause detection on 133s VO in **~6s** |
| **Wikimedia + Internet Archive Batch Fetch** | `6/6` high-res photos + 7s Steve Jobs archival clip in **~20s** |
| **4-Pose All-Shots Stylesheet (`cycles_crisp`)** | 4 Cycles camera poses stitched into 2×2 PNG in **5.4–8.4s** |
| **Blender 5 `cycles_crisp` (720p @ 48spp OptiX)** | **1.06s/f** (sculpted monolith) · **1.75s/f** (128K-face GLB) |
| **RTX Vulkan `libplacebo` + `FSRCNNX` + `CAS` 4K** | 12s 1080p → **4K (`3840×2160`)** in **~15–25s** |
| **5-Bus Audio Director (2-Pass Linear Loudnorm)** | Full multi-bus mix + Score Drops in **~2.5s** |
| **Closed-Loop Craft QA (`qa_audit.py` v2.1)** | Adaptive `2fps`/`1fps` Dead-Hold & Spike scan + contact sheet in **~4.5s** |
