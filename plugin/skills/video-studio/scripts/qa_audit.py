#!/usr/bin/env python3
"""
Video Studio v2.1 — Closed-Loop Craft, Motion & Retention QA Auditor
Evaluates a rendered video against `qa_spec.json` (compiled from director_blueprint.json):
  1. Stream & resolution/fps integrity
  2. Adaptive-FPS Dead-Hold Detector:
     - `2 fps` (0.5s resolution) for SHORT_DOPAMINE Reels (0.8-1.8s beats)
     - `1 fps` for LONG_DOC / commercial
     - Respects `intentional_hold: true` beats; maps accidental holds to `beat_id`
  3. Motion-Spike / Unmotivated Hard-Cut Detector:
     - Flags sudden high-delta visual jumps (> 28 MAD) occurring mid-beat away
       from declared cut boundaries (catches accidental glitches, camera snaps, or clipping)
  4. Adaptive dense contact sheet (3x3 / 4x4 / 5x4) for multimodal Critic inspection
  5. Structured `qa_feedback.json` for targeted Creative Director / Critic loop
"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image
import numpy as np


def ffprobe_meta(video: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(video),
    ]
    return json.loads(subprocess.check_output(cmd, text=True))


def make_adaptive_contact_sheet(video: Path, duration: float, out_png: Path) -> tuple[int, int]:
    if duration <= 22:
        cols, rows = 3, 3
    elif duration <= 85:
        cols, rows = 4, 4
    else:
        cols, rows = 5, 4
    tiles = cols * rows
    fps_sample = round(tiles / max(0.5, duration), 5)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-i", str(video),
        "-vf", f"fps={fps_sample},scale=560:-1,tile={cols}x{rows}",
        "-frames:v", "1", str(out_png),
    ]
    subprocess.run(cmd, check=True)
    return cols, rows


def analyze_motion_and_holds(video: Path, duration: float, qa_spec: dict | None, sample_fps: int) -> tuple[list[dict], list[dict], list[dict]]:
    """
    Sample at `sample_fps` (2fps for SHORT_DOPAMINE, 1fps for LONG_DOC) and detect:
      - Accidental static dead holds (respecting `intentional_hold: true`)
      - Unexpected mid-beat motion spikes (sudden jumps away from declared cut boundaries)
    """
    max_static = float((qa_spec or {}).get("max_static_sec", 4.2))
    beats = (qa_spec or {}).get("beats", [])
    dt = 1.0 / float(sample_fps)

    def lookup_beat(sec: float) -> dict | None:
        for b in beats:
            if b["start_sec"] <= sec <= b["end_sec"]:
                return b
        return None

    def near_declared_cut(sec: float, tol: float = 0.65) -> bool:
        if not beats:
            return True  # No spec -> skip mid-beat cut check
        for b in beats:
            if abs(sec - b["start_sec"]) <= tol or abs(sec - b["end_sec"]) <= tol:
                return True
        return False

    with tempfile.TemporaryDirectory(prefix="vs_qa_") as tmp:
        pat = str(Path(tmp) / "s_%05d.png")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", f"fps={sample_fps},scale=160:-1", pat],
            check=True,
        )
        frames = sorted(Path(tmp).glob("s_*.png"))
        if len(frames) < 2:
            return [], [], []

        arrays = [np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) for f in frames]
        static_runs = []
        motion_spikes = []
        run_start = None

        for idx in range(len(arrays) - 1):
            t_sec = (idx + 1) * dt
            mad = float(np.mean(np.abs(arrays[idx + 1] - arrays[idx])))
            if mad < 1.35:
                if run_start is None:
                    run_start = idx * dt
            else:
                if run_start is not None:
                    static_runs.append((run_start, t_sec))
                    run_start = None

            if mad > 28.0 and not near_declared_cut(t_sec):
                beat = lookup_beat(t_sec)
                motion_spikes.append({
                    "beat_id": beat["beat_id"] if beat else f"TIME_{t_sec:.1f}s",
                    "at_sec": round(t_sec, 2),
                    "mad_delta": round(mad, 1),
                    "issue": f"Sudden mid-beat visual spike (MAD={mad:.1f}) away from declared cut boundary.",
                    "suggestion": "Check for unintended camera jump, unmotivated hard cut, or geometry glitch.",
                })

        if run_start is not None:
            static_runs.append((run_start, len(arrays) * dt))

    issues = []
    intentional_ok = []
    for s0, s1 in static_runs:
        span = round(s1 - s0, 2)
        if span <= max_static:
            continue
        mid = (s0 + s1) / 2.0
        beat = lookup_beat(mid)
        bid = beat["beat_id"] if beat else f"TIME_{s0:.1f}s_{s1:.1f}s"
        if beat and beat.get("intentional_hold", False):
            intentional_ok.append({"beat_id": bid, "start_sec": round(s0, 2), "end_sec": round(s1, 2), "span_sec": span})
        else:
            issues.append({
                "beat_id": bid,
                "start_sec": round(s0, 2),
                "end_sec": round(s1, 2),
                "stagnant_sec": span,
                "limit_sec": max_static,
                "issue": f"Visual composition remains nearly static for {span:.1f}s (limit {max_static:.1f}s).",
                "suggestion": "Add camera motion, cut to archival footage/photo, or mark intentional_hold=true if deliberate.",
            })
    return issues, intentional_ok, motion_spikes


def make_transition_strip(video: Path, duration: float, out_path: Path, max_cuts: int = 8) -> int:
    """Detect major scene cuts and render a 3-frame [t-0.12s | t | t+0.15s] filmstrip per cut."""
    import re
    from PIL import Image, ImageDraw
    proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(video),
            "-vf", "select='gt(scene,0.10)',showinfo", "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    times = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", proc.stderr)]
    # Deduplicate cuts within 0.8s
    cuts: list[float] = []
    for t in times:
        if t < 0.3 or t > duration - 0.3:
            continue
        if not cuts or (t - cuts[-1]) > 0.8:
            cuts.append(t)
        if len(cuts) >= max_cuts:
            break
    if not cuts:
        # Fallback to evenly spaced transition checkpoints across the video
        step = max(2.0, duration / 6.0)
        cuts = [round(step * i, 2) for i in range(1, 6) if step * i < duration - 0.3]
    if not cuts:
        return 0

    tmp_dir = out_path.parent / "_trans_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    tw, th = 420, 236
    sheet = Image.new("RGB", (tw * 3, th * len(cuts)), (12, 14, 18))
    draw = ImageDraw.Draw(sheet)

    for row, ct in enumerate(cuts):
        offsets = [max(0.0, ct - 0.12), ct, min(duration - 0.05, ct + 0.15)]
        labels = [f"{ct-0.12:.2f}s (PRE)", f"{ct:.2f}s (CUT)", f"{ct+0.15:.2f}s (POST)"]
        for col, (ts, lbl) in enumerate(zip(offsets, labels)):
            fp = tmp_dir / f"c{row}_{col}.png"
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(video),
                "-frames:v", "1", "-vf", f"scale={tw}:{th}:force_original_aspect_ratio=decrease,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2:color=0c0e12",
                str(fp),
            ], check=False)
            if fp.exists():
                im = Image.open(fp).convert("RGB")
                sheet.paste(im, (col * tw, row * th))
            draw.rectangle([col * tw + 6, row * th + 6, col * tw + 150, row * th + 28], fill=(0, 0, 0))
            draw.text((col * tw + 12, row * th + 10), lbl, fill=(245, 180, 65))
    sheet.save(out_path, optimize=True)
    for f in tmp_dir.glob("*.png"):
        f.unlink(missing_ok=True)
    tmp_dir.rmdir()
    return len(cuts)


def main():
    p = argparse.ArgumentParser(description="Closed-loop Craft, Motion & Retention QA Auditor (Video Studio v3.0).")
    p.add_argument("--video", required=True, help="Final rendered MP4")
    p.add_argument("--spec", default=None, help="Optional compiled qa_spec.json")
    p.add_argument("--out-dir", required=True, help="QA output directory")
    args = p.parse_args()

    video = Path(args.video)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    qa_spec = json.loads(Path(args.spec).read_text(encoding="utf-8")) if args.spec and Path(args.spec).exists() else None

    probe = ffprobe_meta(video)
    v_stream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v_stream:
        print("QA FAIL: No video stream.", file=sys.stderr)
        sys.exit(1)

    w = int(v_stream["width"])
    h = int(v_stream["height"])
    duration = float(probe["format"]["duration"])
    is_short = (qa_spec and qa_spec.get("format") == "SHORT_DOPAMINE") or (h > w)
    sample_fps = 2 if is_short else 1

    cols, rows = make_adaptive_contact_sheet(video, duration, out_dir / "contact_sheet.png")
    trans_count = make_transition_strip(video, duration, out_dir / "transition_strip.png")
    dead_issues, intentional_ok, motion_spikes = analyze_motion_and_holds(video, duration, qa_spec, sample_fps)

    feedback = {
        "video": str(video.resolve()),
        "duration_sec": round(duration, 3),
        "width": w,
        "height": h,
        "fps": v_stream.get("avg_frame_rate"),
        "pix_fmt": v_stream.get("pix_fmt"),
        "color_range": v_stream.get("color_range"),
        "has_audio": a_stream is not None,
        "qa_sample_fps": sample_fps,
        "contact_sheet": str((out_dir / "contact_sheet.png").resolve()),
        "contact_sheet_grid": f"{cols}x{rows}",
        "transition_strip": str((out_dir / "transition_strip.png").resolve()) if trans_count else None,
        "transitions_sampled": trans_count,
        "intentional_holds_respected": intentional_ok,
        "motion_spikes": motion_spikes,
        "issues": dead_issues,
        "status": "PASS" if (not dead_issues and not motion_spikes) else "NEEDS_DIRECTOR_REVISION",
    }

    fb_path = out_dir / "qa_feedback.json"
    fb_path.write_text(json.dumps(feedback, indent=2), encoding="utf-8")

    print(f"=== VIDEO STUDIO v3.0 CRAFT QA ({feedback['status']}) [sample={sample_fps}fps] ===")
    print(f"Stream        : {w}x{h} @ {feedback['fps']} fps, {feedback['pix_fmt']} ({feedback['duration_sec']}s)")
    print(f"Contact Sheet : {feedback['contact_sheet']} ({cols}x{rows})")
    if trans_count:
        print(f"Transitions   : {feedback['transition_strip']} ({trans_count} cuts)")
    if intentional_ok:
        print(f"Intentional   : {len(intentional_ok)} deliberate hold(s) respected")
    for iss in dead_issues:
        print(f"  [DEAD HOLD {iss['beat_id']}] {iss['start_sec']}s-{iss['end_sec']}s: {iss['issue']}")
    for sp in motion_spikes:
        print(f"  [MOTION SPIKE {sp['beat_id']}] t={sp['at_sec']}s: {sp['issue']}")
    print(f"Feedback JSON : {fb_path}")
    if dead_issues or motion_spikes:
        sys.exit(2)


if __name__ == "__main__":
    main()
