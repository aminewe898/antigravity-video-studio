# Studio Cinematography, Camera Grammar & Editing Playbook

Distilled from top commercial & title-sequence studios (**Apple**, **MKBHD Studio**, **Tendril**, **Buck**, **Imaginary Forces**). Use this whenever designing camera choreography, transitions, and pacing so cuts never feel sudden and angles never feel basic.

---

## 1. Why Cuts Feel Sudden (And How Studios Make Them Invisible)

Never hard-cut between two static or opposite-direction shots with motion blur off. Use **motivated transitions**:

1. **Velocity-Matched Cuts (Apple / Tendril Signature)**:
   - Enable 180° cinema shutter motion blur (`cinema_camera.enable_cinema_shutter(scene, 0.5)`).
   - Shot A uses `ramp="hover_whip_out"` (accelerates in direction **V** right into the cut frame).
   - Shot B uses `ramp="whip_in_settle"` (enters already moving in the **same direction V**, then decelerates smoothly into a slow hover).
   - Because the cut lands at peak velocity with real motion blur, the eye glides across the seam effortlessly.
2. **Foreground Wipe / Pass-Through Cuts (MKBHD Studio Signature)**:
   - Track the camera closely behind an out-of-focus foreground pillar, brass edge, or dark shadow for 2–4 frames → cut cleanly during the occluded frames → emerge seamlessly on the next angle.
3. **Graphic Match Cuts (Apple Signature)**:
   - Align a strong geometric anchor in the exact same screen position across the cut (e.g., a circular watch dial → circular stone arch; a vertical rib → vertical typography stem).
4. **Audio J-Cuts & Pre-Laps (The Secret to Smooth Pacing)**:
   - Start the incoming shot's whoosh, swell, or rhythmic hit **150–300ms BEFORE the visual cut** (`adelay` precedes the cut timestamp!). When the ear hears the momentum building first, the visual cut feels inevitable instead of abrupt.

---

## 2. Studio Camera Grammar (Never Park at Boring Eye-Level — And Give Subjects Room to Breathe)

- **Framing Distance Rule**: Do NOT crowd the hero subject across the whole film. Keep wide/establishing and hero reveal shots pulled back enough (`30%–55%` of frame height) so the full silhouette, architectural set, and negative space breathe. Reserve tight macro (`75mm–90mm`) strictly for brief `0.6s–1.2s` texture beats—never for the opening or closing hero shots.

Use `cinema_camera.py` (`create_cinema_rig` + `add_choreographed_shot`) to choreograph 5 signature cinema shots:

| Shot Archetype | Lens | Motion & Framing | When to Use |
| :--- | :--- | :--- | :--- |
| **Laowa Probe Surface Skim** *(MKBHD)* | `24mm–28mm` | Skims 3–6 cm above sand, stone, or metal bezel; massive foreground-to-background parallax | Opening tactile hook, micro-texture scale |
| **Bolt / Cinebot Speed-Ramp Arc** *(Apple / Tendril)* | `50mm–75mm` | Curved orbit (`arc_lateral` + `arc_height`) with `whip_both` ramp—fast entry, weightless slow-mo hover on hero detail, fast exit | Feature reveals, luxury craft details |
| **Rack-Focus Storytelling** | `75mm–90mm`, `f/2.2–2.8` | Animate `focus_start` (foreground stone edge/pillar) → `focus_end` (hero centerpiece) | Building mystery & depth |
| **Heroic Low-Angle Crane** | `35mm–50mm` | Camera below subject looking up + rising `arc_height`, framing hero against architectural vault | Monumental reveal, title-sequence climax |
| **Focal-Length Compression (Subtle Dolly-Zoom)** | `48mm → 72mm` | Pull camera slightly back while zooming in (`lens_start < lens_end`) | Dramatic hero lock-off before title |

---

## 3. Musical Acceleration-Curve Pacing (Not Equal-Length Acts)

Follow the **Apple / Title-Sequence Breath Curve**:
- **Act I — Atmospheric Immersion (`~30%` of runtime)**: Deliberate, tactile macro or probe skim (`smooth_dolly` + rack focus). Let the viewer feel texture and world.
- **Act II — Velocity Ramp (`~35%` of runtime)**: Progressively shorter shots (`1.4s → 0.9s → 0.65s`) linked by **velocity-matched cuts** (`hover_whip_out` → `whip_in_settle`) and J-cut percussive sound design.
- **Act III — Weightless Climax & Breath (`~35%` of runtime)**: Snap back into a lingering, serene hero reveal (`whip_in_settle` into near-still breathing drift) with a 150ms audio breath before the signature chime and title lockup.
