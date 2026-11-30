# Video Studio v2.2 — Master Craft Bible (Synthesized Research Reference)

> Synthesized from dual deep-research studies of **Nolan, Villeneuve, Fincher, Deakins, HTX Studio, Fern, MKBHD Studio, Apple, Vox, Johnny Harris, LEMMiNO, Every Frame a Painting, Tendril, BUCK, Imaginary Forces, Daniel Schiffer, and Gawx**.
> Machine-readable companion: [director_presets.json](./director_presets.json)

---

## 1. Visual Storytelling & Anti-AI-Slop Rules

### Truth-Weighted Medium Selection
Pick the highest-truth medium that answers the viewer's exact question; never let a low-truth medium carry the pivotal claim alone:

| Viewer's Question | Medium | Truth Weight | Execution Spec (30 fps) |
| :--- | :--- | :---: | :--- |
| **Did this happen?** | Real archival video | **5** | Enter 12f before decisive gesture; keep native cadence (deinterlace with `bwdif`, never motion-interpolate); preserve 4:3 inside physical frame/card. |
| **What can I inspect?** | Physical photography / macro | **5** | Hold unannotated 30f, slow 2–4% push or highlight over 12f, keep source/date visible. |
| **Where / how much?** | Custom map / kinetic diagram | **4** | Fixed origin/scale across comparisons; draw route/bars 18–45f, hold ≥ 54–60f. |
| **Could they see/fit/reach?** | Fern-style 3D diorama | **3** | Establish wide geography 60–120f before inserts; reuse 1 set for 3–5 angles; label **"Reconstruction"**. |
| **Make an abstraction felt** | HTX tactile physical metaphor | **3** | Show literal checkable unit first (1–2s), then full physical mass. |
| **Which exact words/number?** | Restrained typography | **3** | 4–10 words max on ≤ 2 lines; hold ≥ 36f (≈ 15–17 chars/s reading time). Never repeat VO verbatim. |
| **Let revelation land** | Negative space / held face | — | Face 15–25% frame height; hold 18–45f after line before introducing a new object. |

### Quantitative Anti-AI-Slop Laws
- **No Metronomic Cuts:** Vary shot lengths with coefficient of variation **≥ 0.35** (cut on meaning/stressed syllable, never a fixed 3.0s timer).
- **No Ken-Burns / Turntable Monotony:** Max **30%** push-ins, min **25%** locked-off shots, **zero 360° product turntables** (cap product orbits at `18°–90°`).
- **Dual-Format Rhythm:**
  - **`LONG_DOC` (16:9):** 3–6s B-roll, 6–10s diorama/map, 4–12s breather every 2–4 min, re-hook every 60–90s, payoff at 70–85%.
  - **`SHORT_DOPAMINE` (9:16):** **Already in motion at frame 0** (no fade-in/logo), visual hook by **9f (0.3s)**, hook text by **15f (0.5s)**, first cut **≤ 30f (1.0s)**, pattern interrupt every **24–54f (0.8–1.8s)**, seamless **loop-out** (final clause completes into frame 0, last/first frame SSIM ≥ 0.6).

---

## 2. Cinematography, Continuity & Motivated Cuts

- **Gate & Shutter:** 36mm horizontal gate (16:9), 24mm horizontal / 36mm vertical gate (9:16). `180°` shutter (`0.5` in Cycles = 16.67ms @ 30fps) for normal motion; `144°` (`0.4`) for crisp mechanical detail; `270°` (`0.75`) for whip-pan blur.
- **15+ Named Archetypes** live in [director_presets.json](./director_presets.json) (`robot_spline`, `rush_and_settle`, `dolly_zoom`, `object_lock`, `rack_focus`, `silhouette_sweep`, `overhead_twist`, `parallax_wipe`, `whip_pan`, `probe_skim`, `shape_match`, `threshold_push`, `ground_rush`, `hand_match`, `reflection_arc`, `lateral_truck`, `locked_tableau`).
- **Splice Continuity Math (Zero Sudden Cuts):**
  - **Velocity Match:** Outgoing/incoming screen speed ratio `0.85–1.15`, vector angle diff `≤ 15°–30°`.
  - **Eye-Trace Continuity:** Place incoming point of interest within **`0.08–0.15` image widths** of outgoing POI.
  - **Match-on-Action:** Cut 1f before contact (or 1/3 into action), show contact ONCE (1–3f overlap hides the splice).
  - **J-Cut / L-Cut:** Offset audio on **≥ 50%** of scene changes (J-cut lead `180–500ms`, L-cut tail `250–1200ms`).
  - **Warm Dip-to-Dark (Time Passage Only):** Fade 6–10f → hold 2–4f on warm charcoal `#120D0A` / `#181311` (never `#000000`) → open 8–14f with room tone/ambience continuing.

---

## 3. Warm Color Science, Lighting & 3-Plane Physical Depth

- **Tonal Floors & Ceilings (Never Pure `#000000` / `#FFFFFF`):**
  - Deepest warm shadow: `#0C0A09` – `#161311` (`RGB 12–22`)
  - Diffuse paper/ivory: `#E8E0CF` – `#F1E9DC` (`RGB 215–232`)
  - Text cap over video: `≤ #E8E2D6` (or `≤ #D0D6DE` when additive sheens pass over)
- **Kelvin Separation:** Maintain **≥ 1500 K** temperature contrast between planes you want to separate (e.g., `2800 K` tungsten key `#FFB16E` vs. `5600 K` soft fill `#FFF1E7`).
- **Product Lighting & Hotspot Control:**
  - Brushed titanium (`Roughness 0.22–0.35`, `Anisotropic 0.55–0.85`): orient strip lights **perpendicular** to brush axis; place a black negative-fill card in the bevel to separate edges.
  - Eliminate rectangular floor hotspots via **feathered `SPOT` lights (`spot_blend 0.85`)**, higher floor roughness (`0.55–0.78`), or light-linking product-only strips.
- **3-Plane Depth (3D & Remotion 2.5D):** Foreground (`1.4–1.8×` speed, soft blur `8–25px`, −1 to −2 stops), Midground (`1.0×`, sharp), Background (`0.2–0.5×` speed, `4–15px` blur, −20% contrast, −15% saturation).

---

## 4. Motion UI, Safe Zones & Typography

- **Free Font Pairings (Zero License Issues — Never SF Pro):**
  - *Investigative (Fern/LEMMiNO)*: `IBM Plex Sans Condensed` + `IBM Plex Sans` + `IBM Plex Mono`
  - *Editorial/Archival (Vox/Harris)*: `Instrument Serif` / `Fraunces` + `Inter` + `JetBrains Mono`
  - *Tech Product (Apple/MKBHD)*: `Space Grotesk` / `Inter` + `JetBrains Mono`
- **Remotion Springs & Easings (Text Overshoot ≤ 6%):**
  - `settle`: `{mass:1, damping:200, stiffness:100}` (0% overshoot, UI/labels)
  - `softPop`: `{mass:0.8, damping:14, stiffness:180}` (3–6% overshoot, cards/loupes)
  - `snap`: `{mass:0.6, damping:20, stiffness:400}` (2–4% overshoot, active-word captions/pins)
  - `expoOut`: `(0.16, 1, 0.3, 1)` · `quintOut`: `(0.22, 1, 0.36, 1)` · `cubicInOut`: `(0.65, 0, 0.35, 1)`
- **Legibility Over Moving Video:** Target **≥ 7:1 contrast** against the brightest underlying frame (WCAG ≥ 4.5:1 floor); never place light text over a lit floor pool — use dark negative space or a warm `#120D0A` scrim (`45–60%` opacity).
- **Verified 2026 Vertical `1080×1920` Universal Safe Box** (clears Instagram Reels, TikTok LTR, and YouTube Shorts UI chrome):
  - **Shared Safe Box for Critical Copy:** `x=[144, 756)`, `y=[312, 1224)` (place active-word captions around `y=1050–1160`, growing upward; `1–3` words per card, active word `#F2B544` scaled `1.04–1.06×`, leading audio by `1f`).

---

## 5. Optical Finish & Archival Blending

- **Apply in Order:** Normalize black/white floors → Unified look LUT → Halation (threshold `> 0.85`, red-orange `#FF5A2A`, `5–15%` screen) → Bloom → Optical Vignette (`0.2–0.5` stops) → Temporal Film Grain (luma `2–4%`, chroma `≤ 25%` of luma, regenerated every frame) → Clean Editorial Type → Encode.
- **Blending Low-Res Archival with Crisp 4K:** Use **frame-in-frame justification** (physical darkroom print, CRT, desk photo), keep native cadence (`bwdif` deinterlace, never 60fps AI interpolation), never face-restore historical people, and unify with one shared temporal grain + vignette pass.

---

## 6. Silence Mastery & 5-Bus Audio Architecture

- **Score Drop vs. Full Silence Beat:**
  - **Score Drop:** Cut `MUSIC` & `AMBIENCE` to `-∞ dB` (`10–80ms` anti-click fade), keep `VOICE` untouched + `ROOM_TONE` at **`-46` to `-48 dBFS` RMS** (`2–8s` in docs, `0.6–2s` in Reels). Verify short-term dip **≥ 8 LU** below surrounding section!
  - **Full Silence Beat:** All 5 buses + reverb returns to zero (`5–10ms` fade) for **`0.25–1.5s`** (docs) or **`≤ 0.4s`** (Reels) right before impact or after a revelation.
- **Two-Pass `linear=true` Loudnorm (Critical):** Always run FFmpeg `loudnorm` in **two-pass linear mode** (`linear=true` with measured JSON stats) so mastering NEVER pumps/compresses Score Drops back up!
- **Delivery Targets:** `youtube_doc`: `-14` to `-16 LUFS`, `≤ -1.0 dBTP`, `LRA 6–11 LU` · `ig_reel`: `-13` to `-14 LUFS`, `≤ -1.0 dBTP`, `LRA 4–7 LU` · `foley`: ±35–150 cents pitch variation across ≥ 3 variants, synced within ±10ms (`±1f`).
