# 🎬 Antigravity Video Studio v2.2

**A local-first, zero-API-spend AI filmmaking, 3D CGI commercial, historical documentary, and viral motion-design studio.**

Built on **Blender 5 (Cycles OptiX)**, **Remotion (React)**, **FFmpeg 9 + Vulkan `libplacebo` (`FSRCNNX` + FidelityFX `CAS`)**, **GPU Whisper word-timing**, **5-bus silence-first audio mastering**, and a **closed-loop Independent Multimodal Creative Critic**.

> **Zero cloud GPU rentals. Zero paid media APIs. Zero generative video slop.**  
> Every production runs locally on a single laptop GPU (benchmarked on an **RTX 5060 Laptop GPU**) using deterministic 3D raytracing, authentic public-domain/CC0 archival footage & photography, custom React/SVG motion graphics, and broadcast-verified audio mastering.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    A[Creative Director<br/>Spec & Craft Bible] --> B[Deterministic Compiler<br/>director_compile.py]
    B --> C1[Blender 5 Cycles OptiX<br/>720p @ 48spp + 10 PBR Shaders]
    B --> C2[Archival Fetcher<br/>Wikimedia & Internet Archive]
    B --> C3[GPU Whisper<br/>Word-Level Timing & SRT]
    C1 --> D1[RTX Vulkan Upscaler<br/>libplacebo + FSRCNNX + CAS -> 4K/1080p]
    C2 --> E[Remotion 2D/UI Compositor<br/>Human Cinema Kit + Schematics]
    C3 --> E
    D1 --> E
    B --> F[5-Bus Silence-First Audio Director<br/>2-Pass Linear Loudnorm + Score Drops]
    E --> G[FFmpeg 9 NVENC Master<br/>BT.709 TV-Range MP4]
    F --> G
    G --> H[Adaptive Craft QA + Earshot<br/>2fps/1fps + Motion-Spike + LUFS/dBTP]
    H --> I{Independent Multimodal<br/>Creative Critic Subagent}
    I -- REVISE (< 7/10) --> A
    I -- PASS --> J[Creative Memory<br/>beat_cache.py]
```

- Full Architecture Reference: [`docs/architecture.md`](docs/architecture.md)
- Filmmaking & Motion Craft Bible: [`docs/craft-bible.md`](docs/craft-bible.md)
- Installable Antigravity Plugin: [`plugin/`](plugin/)
- Reusable Remotion Human Cinema Kit: [`remotion-kit/src/studio/`](remotion-kit/src/studio/)

---

## 🎥 Real Production Showcase

### 1. *Apollo 13 — The Rescue That Should Have Been Impossible* (`6m 28s` Historical Documentary)
- **Watch Live on YouTube**: **[https://youtu.be/q-So6YUgu1U](https://youtu.be/q-So6YUgu1U)**
- **Specs**: `1920×1080 @ 30fps` (`11,640 frames`), 14 authentic NASA photographs, 4 real 1972 NASA 16mm archival clips, 3 animated NASA telemetry schematics, 5-bus silence-first audio master (`-14.2 LUFS`, `-1.1 dBTP`, `0` clips, 5 intentional Score Drops), clean `.srt` captions.
- **Closed-Loop Creative Critic Proof**: On `v1`, the independent critic flagged low-poly 3D cohesion issues and dead holds (`6.7/10 REVISE`). After swapping in dark-charcoal NASA technical schematics, promoting `AS13-59-8500` to full-bleed 16:9, and animating the CO₂ & S-band blackout carrier gauges, `v2` jumped to **`8.4/10 PASS`**.
- **Source**: [`examples/01-apollo13-documentary/`](examples/01-apollo13-documentary/)

| Final `v2` Contact Sheet (`8.4/10 PASS`) | Live 4m 27s Mission Control Blackout Clock |
| :---: | :---: |
| ![Apollo 13 v2 Contact Sheet](showcase/apollo13/contact_sheet_v2_pass.png) | ![Mission Control Blackout Clock](showcase/apollo13/blackout_clock_frame.png) |

| Bay 4 Rupture Schematic | Free-Return Orbital Plotboard | 25,000 MPH Entry Corridor |
| :---: | :---: | :---: |
| ![Bay 4 Schematic](showcase/apollo13/schematic_bay4.png) | ![Lunar Slingshot](showcase/apollo13/schematic_slingshot.png) | ![Reentry Corridor](showcase/apollo13/schematic_reentry.png) |

#### YouTube A/B Test Thumbnails (`1280×720`)
| Variant A — `DEAD SHIP.` | Variant B — `04:27 NO SIGNAL` | Variant C — `IMPOSSIBLE RESCUE` |
| :---: | :---: | :---: |
| ![Thumb A](showcase/apollo13/thumb_A_dead_ship.png) | ![Thumb B](showcase/apollo13/thumb_B_blackout.png) | ![Thumb C](showcase/apollo13/thumb_C_impossible_rescue.png) |

---

### 2. *iPhone 15 Pro — Grade 5 Titanium* (`4K` CGI Hardware Commercial)
- **Specs**: `3840×2160 @ 30fps`, Cycles OptiX `cycles_crisp` (`720p @ 48 spp` + `RGB_ALBEDO_NORMAL` denoiser) → RTX Vulkan `libplacebo` + `FSRCNNX` + FidelityFX `CAS` 4K upscale (`15–25s` for 360 frames).
- **Source**: [`examples/02-iphone15-pro-titanium-4k/`](examples/02-iphone15-pro-titanium-4k/)

| Multi-Shot Styleframe Verification | Final 4K Commercial Contact Sheet |
| :---: | :---: |
| ![iPhone Styleframes](showcase/phone_4k/style_all_shots.png) | ![iPhone Contact Sheet](showcase/phone_4k/contact_sheet.png) |

---

### 3. *Aether-01 — Procedural Hardware CGI* (`4K` Commercial)
- **Specs**: `3840×2160 @ 30fps`, 10-shader procedural PBR Material Library (`materials_lib.py`), math-locked camera framing (`compute_framing_distance` + 7 cinema camera archetypes).
- **Source**: [`examples/03-aether-01-hardware-4k/`](examples/03-aether-01-hardware-4k/)

| Multi-Shot Styleframe Verification | Final 4K Commercial Contact Sheet |
| :---: | :---: |
| ![Aether Styleframes](showcase/aether_4k/style_all_shots.png) | ![Aether Contact Sheet](showcase/aether_4k/contact_sheet.png) |

---

### 4. *Dieter Rams / Braun* (Dual-Format `16:9` YouTube Doc + `9:16` IG Reel)
- **Specs**: Independent `16:9` and `9:16` visual compositions (zero center-cropping), archival darkroom prints, split-screen comparisons, and unified 35mm optical `<FilmFinish>`.
- **Source**: [`examples/04-braun-dieter-rams-doc/`](examples/04-braun-dieter-rams-doc/)

| 16:9 YouTube Documentary | 9:16 Instagram Reel |
| :---: | :---: |
| ![Braun 16x9](showcase/braun_doc/contact_sheet_16x9.png) | ![Braun 9x16](showcase/braun_doc/contact_sheet_9x16.png) |

---

### 5. *`duolingo collateral™`* (`20.8s` `9:16` Satirical Parody Instagram Reel)
- **Specs**: `1080×1920 @ 30fps`, strict Instagram Reels safe zones, `-13.2 LUFS` / `-2.3 dBTP` / `0` clips, 11:59 PM deadpan Score Drop, distinctive per-notification sound design, 3 rapid-fire satirical reviews, and clear `UNOFFICIAL PARODY` disclosure.
- **Playable Sample MP4**: [`showcase/duolingo_reel/duolingo_collateral_ig_reel.mp4`](showcase/duolingo_reel/duolingo_collateral_ig_reel.mp4)
- **Source**: [`examples/05-duolingo-collateral-reel/`](examples/05-duolingo-collateral-reel/)

![Duolingo Collateral Contact Sheet](showcase/duolingo_reel/contact_sheet_v3.png)

---

## ⚡ Verified Benchmarks (RTX 5060 Laptop GPU)

| Stage | Config | Measured Time |
| :--- | :--- | :---: |
| Cycles OptiX `cycles_crisp` | `720p`, `48 spp`, `RGB_ALBEDO_NORMAL`, persistent data | `~0.28–1.06s / frame` |
| 12-Second CGI Sequence (360f) | Full raytraced commercial plates | `~3–6 min` |
| RTX Vulkan 4K Upscaling | `libplacebo` + `FSRCNNX` + FidelityFX `CAS` | `15–25s` |
| 5-Bus Audio Mastering | Voice pre-norm `-16 LUFS`, vocal-pocket EQ, sidechain, 2-pass `linear=true` loudnorm | `2.5–20s` |
| Adaptive Craft QA Audit | `2fps` (short-form) / `1fps` (long-form) + contact sheet + dead-hold & motion-spike scan | `3–25s` |

---

## 🚀 Quickstart (Installing the Plugin)

1. Copy [`plugin/`](plugin/) into your Antigravity plugins directory (`~/.gemini/config/plugins/video-studio/`).
2. Ensure local FOSS prerequisites are on `PATH`:
   - **Blender 5.x** (Cycles OptiX / CUDA / Metal)
   - **FFmpeg 8/9+** (with `libplacebo` Vulkan + NVENC/libx264)
   - **Node.js 20+ & Remotion 4.x**
   - **Python 3.11+** (`faster-whisper`, `Pillow`)
3. Copy [`remotion-kit/src/studio/`](remotion-kit/src/studio/) into your Remotion project's `src/studio/`.

---

## 📜 License & Attribution
- Code, architecture, and plugin scripts are licensed under the **MIT License** ([`LICENSE`](LICENSE)).
- Apollo 13 archival photographs & 16mm footage are **NASA Public Domain** (via Wikimedia Commons & Internet Archive).
- *`duolingo collateral™`* is an **unofficial satirical parody**, not affiliated with or endorsed by Duolingo, Inc.
