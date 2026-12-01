# Video Studio v3.0 — Design Rules & Negative Prompts (Human-Grade Craft)

## 1. POSITIVE DESIGN RULES (Mandatory for Every Production)
1. **Reference-First Direction**: Before writing scene code, run `fetch_reference.py` (Are.na moodboard) and inspect `moodboard.png` via `read_file` to ground typography, spacing, and color in real human design.
2. **Voice-First Storytelling**:
   - Every documentary, explainer, or product launch MUST have a human-paced voiceover (`voice_gen.py` via free Edge Neural TTS or user-supplied MP3), pre-normalized to `-16 LUFS` with word-level `words.json` driving cuts.
   - Use **J-cuts / L-cuts** where audio leads or trails visual cuts by `2–5 frames` (`66–166ms`) so edits breathe like cinema, never like rigid PowerPoint blocks.
3. **Spatial Camera Choreography (Break Flat-Card Syndrome)**:
   - Wrap hero scenes in `<SpatialStage>` (`perspective(1400px)` + continuous slow `rotateX/rotateY` + Z-drift) so every shot lives in 3D space.
   - Layer at least **3 depth planes**: atmospheric background/grid → angled mid-ground media/device → sharp foreground kinetic typography + subtle `<LightSweep>` specular glint.
4. **Human Physics (Anticipation, Overshoot, Secondary Follow-Through)**:
   - Use damped spring physics (`SNAPPY`, `BOUNCY`, `ORGANIC_SPRING`) and staggered word/element delays (`3–5 frames` apart) — NEVER linear `interpolate` for UI entrances.
   - Connect scenes with `<WhipPanTransition>` or warm dip curtains (`transition_strip.png` verified).
5. **Deep `earshot` Audio Gate**:
   - Always run `earshot.measure` + `earshot.doctor` on the raw voiceover, music bed, and final muxed MP4.
   - Voice centroid (`~1.6–2.4 kHz`) must sit cleanly above the music bed (`~150–500 Hz`), with `-14.0 LUFS` (YouTube) / `-13.0 LUFS` (IG Reels), `<= -1.0 dBTP`, and `0` clipped samples.

---

## 2. NEGATIVE PROMPTS (Hard Anti-Slop Ban List)
- **NO static contact-sheet PNGs** pasted into product/launch videos — always embed the **actual playing `.mp4` video** via `<OffthreadVideo>`.
- **NO flat 2D slide-deck cuts** (centered card on flat solid `#000`/`#FFF` background cutting straight to another flat card).
- **NO unmotivated dead holds** (`> 3.0s` without camera drift, live telemetry, or explicit `intentional_hold=true` Score Drop).
- **NO buried voiceovers or gimmicky SFX** (never mix raw un-normalized VO under loud `-9 LUFS` stock music; never spam whooshes on every micro-element).
- **NO burned-in TikTok/CapCut subtitle pills** on YouTube documentaries (deliver clean `.srt` separately).
- **NO low-poly/plastic 3D primitives** mixed next to authentic 70mm/16mm archival photography (use dark-charcoal vector/telemetry schematics or photoreal PBR shaders).
- **NO generic system-UI boilerplate** or clipped `#FFFFFF` specular hotspots.
- **NO local generative media models** (ComfyUI, Wan 2.2, Z-Image, TRELLIS.2, Kokoro, Piper) — strictly disconnected.

---

## 3. QUANTITATIVE SPLICE, TYPOGRAPHY & SILENCE BENCHMARKS (From Expanded Craft KB)
- **Splice Continuity**: Velocity ratio `0.85–1.15` & direction difference `≤ 15°` over `±3f`; **Eye-Trace** landing within `0.08` image widths of the outgoing focal point.
- **J-Cut / L-Cut**: Bring incoming ambience `180–320 ms` early; carry outgoing voice `250–500 ms` over the incoming cut.
- **Caption & Active Word Timing**: `≥ 30f` per cue (`≤ 17 chars/sec`); stressed word pulses `1.00 → 1.04 → 1.00` (`mass: 0.7, stiffness: 220, damping: 25`) with **fixed line baseline** (never reflow).
- **1080×1920 Shared Vertical Safe Box (IG Reels + TikTok + YT Shorts)**: Critical copy inside `x=[144, 756), y=[312, 1224)` (`612×912 px`).
- **360px Phone Legibility Test**: Every graphic label (`≥ 36px` in 1080p, `≥ 44px` in 9:16) must remain readable when scaled down to `360px` wide with `≥ 4.5:1` contrast.
- **Two Meanings of Silence**:
  - *Score Drop*: `80 ms` ramp to `-∞ dB` on Music/Ambience while `ROOM_TONE` (`-47 dBFS`) stays alive (`600–1200 ms`).
  - *Full Silence Before Impact*: `12f / 400 ms` true `0` across all 5 buses right before a major impact.

