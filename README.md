# Antigravity Video Studio

**A pipeline I built with AI agents that makes documentaries and product ads on one laptop, with no paid media APIs.**

[![Watch the Apollo 13 documentary on YouTube](showcase/apollo13/thumb_A_dead_ship.png)](https://youtu.be/q-So6YUgu1U)

**▶ [Watch *Apollo 13: The Rescue That Should Have Been Impossible* (6.5 minutes)](https://youtu.be/q-So6YUgu1U)**

![Highlights: Apollo 13 animated schematics, the re-entry blackout clock, splashdown and a 3D phone ad](showcase/highlights.gif)

---

## The work

### Apollo 13 documentary

A 1080p documentary combining archival photography and film, animated technical schematics and a timed re-entry blackout sequence. [Source](examples/01-apollo13-documentary/)

| Oxygen tank rupture | Free-return trajectory | Re-entry corridor |
| :---: | :---: | :---: |
| ![Service module schematic](showcase/apollo13/schematic_bay4.png) | ![Free-return trajectory around the Moon](showcase/apollo13/schematic_slingshot.png) | ![Re-entry corridor](showcase/apollo13/schematic_reentry.png) |

![Mission Control blackout clock](showcase/apollo13/blackout_clock_frame.png)

### iPhone 15 Pro concept ad

A 4K product spot rendered in Blender Cycles and upscaled on the GPU. Unofficial concept work, not affiliated with or endorsed by Apple. 3D model by Apple Inc. on Sketchfab, CC Attribution ([credits](CREDITS.md)). [Source](examples/02-iphone15-pro-titanium-4k/)

![iPhone concept ad contact sheet](showcase/phone_4k/contact_sheet.png)

### *duolingo collateral™* parody reel

A 20-second vertical satire with custom UI animation and per-notification sound design. Unofficial parody, not affiliated with or endorsed by Duolingo, Inc. [Play the MP4](showcase/duolingo_reel/duolingo_collateral_ig_reel.mp4) · [Source](examples/05-duolingo-collateral-reel/)

<img src="showcase/duolingo_reel/contact_sheet_v3.png" alt="Parody reel contact sheet" width="420">

### Aether-01

A fictional hardware product, modeled and shaded procedurally. [Source](examples/03-aether-01-hardware-4k/)

![Aether-01 contact sheet](showcase/aether_4k/contact_sheet.png)

---

## How it works

```mermaid
flowchart LR
    A[Director blueprint] --> B[Compiler]
    B --> C[Blender 3D]
    B --> D[Archival media]
    B --> E[Audio mix]
    C --> F[Remotion composite]
    D --> F
    F --> G[Final render]
    E --> G
    G --> H[Automated QA + AI critic]
    H -- revise --> A
```

- **One plan drives everything.** A single blueprint compiles into the asset, 3D, audio, timeline and QA manifests.
- **Pacing is checked.** The compiler warns about monotonous shot lengths, and the QA pass flags accidental dead holds and sudden jumps.
- **Sound is part of the edit.** Voice, music, room tone, effects and ambience are mixed separately, with deliberate drops to silence.
- **A second AI reviews each cut** against a five-axis rubric. This is a self-check inside the pipeline, not an outside review.

**Stack:** Blender 5, Remotion (React), FFmpeg with Vulkan upscaling, Whisper word timing, Python.

More detail: [architecture](docs/architecture.md) · [craft bible](docs/craft-bible.md) · [plugin](plugin/) · [Remotion components](remotion-kit/src/studio/)

<details>
<summary>Timings on an RTX 5060 Laptop GPU</summary>

| Stage | Config | Time |
| :--- | :--- | :---: |
| Cycles OptiX render | 720p, 48 spp, denoised | ~0.28–1.06 s per frame |
| 12-second 3D sequence | 360 frames | ~3–6 min |
| 4K upscale | libplacebo + FSRCNNX + CAS | 15–25 s |
| Audio master | Five buses, two-pass loudness | 2.5–20 s |
| QA pass | Frame sampling and contact sheet | 3–25 s |

</details>

## About this repository

This is a showcase of the pipeline and its output. The example sources are included for reading. Their media files are not, so they do not render from a fresh clone.

## License and credits

Code is [MIT licensed](LICENSE). The license does not cover third-party footage, photographs, models, music, logos or trademarks shown in the videos and images. See [CREDITS.md](CREDITS.md).
