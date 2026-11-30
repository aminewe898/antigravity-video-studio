# Creative Direction, Look-Dev & Pacing Playbook

Use this playbook before building any ambitious commercial, title sequence, or experimental piece so the result feels like a studio production—never a generic AI demo.

---

## 1. Anti-Boring Creative Direction (Commit to a Visual World)

Before writing code, define 4 concrete pillars:
1. **Visual Reference Anchor**: Name a real visual aesthetic (e.g., *Assassin's Creed Mirage* golden-hour carved brass + desert dust rays + teal-obsidian shadows; *Apple/Braun* stark monochrome studio macro + razor rim light; *Spider-Verse / kinetic zine* hard-cut graphic typography + halftone texture).
2. **Hero Silhouette & Micro-Detail**: Never leave bare flat primitives on camera.
   - Prefer **real CC0 `.gltf` hero/prop models** (`fetch_asset.py --source polyhaven --type model`) or heavily detailed multi-layered assemblies with bevels, Subdivision Surface, and micro-fasteners/engravings.
3. **Surface Imperfection & Multi-Material Assembly Story** (Kills the "plastic/uniform CG" look):
   - **Never coat an entire hero asset in one uniform material.** Real crafted objects are built from distinct parts—break every hero into at least **3 contrasting material/finish zones** (e.g., dark forged wrought-iron/oxidized-bronze structural frame + hammered aged-brass filigree body + burnished copper spires/rivets + smoked glass or carved stone).
   - Every visible surface needs **real 2K PBR maps** (`load_pbr_material`) OR `make_cinematic_metal` (AO crevice darkening + anisotropic micro-scratches + dual-scale roughness breakup + micro-bump).
   - Always light with a **real Poly Haven HDRI** (`set_hdri_world`) + directional hero rim/key lights so curved bevels catch rich, believable specular highlights.
   - Add **volumetric haze** (`add_volumetric_haze`) for light shafts and **Blender 5 Compositor Fog Glow** (`setup_cinematic_compositor`) so gold/emissive highlights actually bloom.
   - Use **`AgX - High Contrast`** + a subtle FFmpeg filmic color grade so shadows stay rich and colors pop instead of looking washed/muted.

---

## 2. Dynamic Pacing (Kill Equal-Length Robotic Acts)

Never split a 10–15s film into equal 3.5s/3.5s/3.5s blocks. Use **asymmetric cinema rhythm**:

| Beat | Duration | Energy | Camera & Audio |
| :--- | :--- | :--- | :--- |
| **1. Atmospheric Tension** | `2.2s–3.0s` | Slow, moody macro | Slow creep through dust/shadow; low sub-drone + distant ambience |
| **2. Kinetic Impact Montage** | `3–4 cuts × 0.45s–0.75s` | Sharp, rhythmic snap | Rapid detail cuts (rim glint, engraving, silhouette, light sweep) locked to percussive Earshot hits/whooshes |
| **3. Hero Reveal (Speed-Ramp)** | `2.5s–3.5s` | Majestic slow-mo | Whip-pullback into slow orbit + rack-focus; full orchestral/harmonic swell |
| **4. Silence + Signature Lockup** | `2.0s–2.8s` | Clean breath | Brief 150ms drop before resonant chime + crisp editorial title reveal |

---

## 3. Fast Iteration Strategy

- Use **`configure_render_preset(scene, "eevee_fast")`** (raytraced EEVEE 5 + volumetric shadows + compositor bloom) for fast 10–15s experimental pieces (~0.25–0.45s/frame = 1–2 min total!).
- Use **`cycles_fast`** (16 samples OptiX) or **`cycles_hero`** (36 samples OptiX) when true glass refraction or path-traced caustics are the hero.
- Always spot-render 3–4 keyframes (`--frames ...`) and visually critique lighting, contrast, and silhouettes via `read_file` before committing to the full sequence.
