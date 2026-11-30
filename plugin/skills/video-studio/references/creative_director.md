# Creative Director Guide — Human Cinema & Dual-Format Storytelling

> **Standard:** Every film must feel like a talented human documentary filmmaker crafted it — never an AI slideshow.
> Warm, tactile color science. Physical depth. Real human faces and archival footage. Mastery of score drops and silence.

---

## 1. Visual Storytelling Intelligence (Medium Selection)

Before assigning a medium to any beat in `director_blueprint.json`, answer one question:
**"What is the most truthful, human way to make the viewer *feel* this exact sentence?"**

Never default to Blender just because Blender is available, and NEVER draw real-world people, historical hardware, or environments out of flat CSS rectangles.

| Narrative Moment | Best Visual Medium | Why |
| :--- | :--- | :--- |
| **Abstract concepts, systems, metaphors, hidden rooms** | `BLENDER_DIORAMA` | Warm tungsten-lit 3D space (Fern style) with volumetric light, shallow DOF, physical objects/prints in 3D space, and 3–5 multi-angle micro-cuts from one set. |
| **Historical events, real people, human energy** | `ARCHIVAL_FOOTAGE` | Genuine historical video clips (Steve Jobs on stage, vintage 1950s commercials, real hands sketching/building via Internet Archive & Wikimedia). A 4-second real clip beats 30s of generic CGI. |
| **Portraits, iconic artifacts, side-by-side proof** | `ARCHIVAL_PHOTO` | High-res real photos mounted as tactile darkroom prints (`<ArchivalPrint>`) or tactile comparisons (`<SplitCompare>`) with depth, soft shadows, and hand-drawn SVG callouts. |
| **Shocking numbers, dates, pivotal quotes** | `SPATIAL_TYPOGRAPHY` | Sparse 1–4 word editorial anchors paired with a **Score Drop** and an intentional visual breath (`intentional_hold: true`). Never repeat the voiceover as a paragraph. |

---

## 2. Warm, Tactile Color Science (Anti-Cold / Anti-Flat)

- **BANNED defaults:** Pure `#000000`, pure `#FFFFFF`, sterile tech-slop `#0B0C0E`, neon SaaS cyan cards, flat boxes on solid hex backgrounds.
- **REQUIRED warm organic palettes:** Inspired by Kodak Portra, warm darkroom prints, tungsten lamps, and archival linen:
  - Warm Espresso Charcoal: `#151210` / `#1C1815`
  - Warm Archival Paper: `#F1E9DC` / `#E6DCCB`
  - Tungsten Amber / Terracotta Accent: `#D96B27` / `#C85A17`
  - Muted Warm Ink / Sepia Gray: `#6F665C` / `#A89F91`
- **Mandatory 3 Depth Planes:** Every frame needs (1) a textured/lit background surface, (2) a midground subject with soft contact shadows and depth-of-field separation, and (3) a subtle optical finish layer (35mm grain, warm halation, soft lens vignette).

---

## 3. Mastery of Silence & Score Drops (5-Bus Audio)

Distinguish clearly between a **Score Drop** and a **Full Silence Beat**:
- **`SCORE_DROP`**: `MUSIC -> -∞ dB` and `AMBIENCE -> -∞ dB` (`0.25–0.6s` decay) while `VOICE` continues untouched and `ROOM_TONE` stays at `-48 dBFS`. Use right before a plot twist, a human quote, or an intimate realization.
- **`FULL_SILENCE`**: Voice pauses + music drops (0.4–1.2s of pure room tone or a single camera shutter click) to let a shocking image sink in.
- **`ACCELERATE`**: Tight micro-cuts + rising percussive/foley rhythm during montages or lists.
- **`BREATHE`**: Slow dolly or quiet portrait hold (`intentional_hold: true` if > 4s in a documentary).

---

## 4. Dual-Format Rules (`LONG_DOC` vs `SHORT_DOPAMINE`)

- **`LONG_DOC` (`1920×1080`, 16:9 — Fern / Human Documentary)**:
  - Investigative thriller arc: start mid-paradox, plant open loops, micro-cliffhangers every 30–60s.
  - Visual beat cadence: **2.5–4.5s** (longer allowed when `intentional_hold: true`).
  - Burned-in captions: **OFF by default** (deliver clean `.srt` CC + sparse 1–4 word on-screen anchors).
  - Loudness profile: `youtube_doc` (`-14 LUFS`, `-1.0 dBTP`, dynamic `LRA 5–10 LU`).
- **`SHORT_DOPAMINE` (`1080×1920`, 9:16 — Instagram Reels / YouTube Shorts)**:
  - **Independent vertical composition** — never center-crop a 16:9 layout.
  - Visual hook within **0.3s**; pattern-interrupt cadence **0.8–1.8s**; 1 sharp `SCORE_DROP` (`0.25–0.45s`) before the twist; **seamless loop-out** back into `t=0`.
  - Strict Instagram UI safe zones (keep captions & focal points above `bottom: 280px` and left of `right: 140px`).
  - Active-word `<DopamineCaption>` (2–4 words per beat, warm accent highlight, spring pop).
  - Loudness profile: `ig_reel` (`-13 LUFS`, `-1.0 dBTP`).
