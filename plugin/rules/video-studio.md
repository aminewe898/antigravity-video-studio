---
trigger: model_decision
description: Apply automatically whenever the user asks to edit video, create motion graphics, render 3D animation, add SFX/music/captions, or composite/export media.
---

# Video Studio v3.1 — Creative Accountability & Mechanical Enforcement (Global)

> **Non-Negotiable Standard:** Every production must pass mechanical style enforcement, pixel-level QA, and a **blinded** 20-point binary Creative Critic — without sacrificing one-shot autonomy.

## Production Modes
- **`AUTONOMOUS_MODE` (Default)**: One-line prompt → research/moodboard → `style_system.json` → voiceover/music → build & AST lint → render → QA + blinded Critic → revise if needed → final film.
- **`SUPERVISED_MODE` (Opt-in for high-stakes / client work)**: Same pipeline with a hard-stop human approval gate on the `style_board.png` (`renderStill` per beat) before full animation.

## Core Pipeline Rules
1. **No Default Aesthetic (`style_system.py` + `lint_tsx.mjs`)**:
   - Never fall back to a default dark/neon/grid look. Author or select a `style_system.json` pack matched to the brief + Are.na moodboard (`fetch_reference.py`), with `series_id` only for intentional multi-part continuity.
   - Generate typed `style.ts` via `style_system.py --gen-ts` and **pass the syntax-aware TypeScript AST linter** (`style_system.py --lint-tsx`) before rendering. Use bundled fonts only (`@remotion/google-fonts` or local `.ttf` — never Windows system fonts like `Segoe UI` / `Bahnschrift`).
2. **Optional Motion Tools (Never Forced Clichés)**:
   - `<SpatialStage>`, `<LightSweep>`, `<WhipPanCurtain>`, `<ControlledEase>`, `<SplitWipeCompare>`, and `<EndSlate>` are **optional tools** governed by `style_system.json.motion_personality` and `banned_components` — never mandated globally.
   - Keep comparisons scientifically fair (same source frame, crop, magnification, honest labels) and embed live `<OffthreadVideo>` instead of static contact sheets.
3. **Free Neural Voice (`voice_gen.py`), Curated Music (`music_bank.py`) & 5-Bus Audio (`audio_director.py`)**:
   - Use `voice_gen.py` (free Edge Neural TTS) or user-supplied voiceover (`extract_words.py`); never invoke disconnected local generative models (Kokoro/Piper/ComfyUI/Wan).
   - Target `-16 LUFS` / `<= -1.0 dBTP` (web/documentary) or `-14 LUFS` (short-form), `0` clipped samples, verified via `earshot.measure` + `earshot.timeline`.
4. **Pixel-Level QA (`qa_audit.py` v3.1) & Blinded 20-pt Binary Critic (`creative_critic.md` v3.1)**:
   - Run `qa_audit.py --cuts <declared_cuts> --style <style_system.json>` to verify per-beat median luma variety, accent-% budget (respecting `embedded_media_waivers`), `intentional_hold: true` beats, and declared-cut `transition_strip.png`.
   - **True Blinding**: When invoking `creative_critic`, pass ONLY the `.mp4`, `transition_strip.png`, `contact_sheet.png`, and brief/`style_system.json` — **withhold** `qa_feedback.json` and `earshot` PASS/FAIL status until after the Critic scores all 20 binary checks (`>= 17/20` and `>= 3/4` per axis to `PASS`).
   - Log approved learnings via `beat_cache.py remember` (actual score required) and rejected anti-patterns via `beat_cache.py reject`.
