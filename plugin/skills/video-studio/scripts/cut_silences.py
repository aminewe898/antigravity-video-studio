#!/usr/bin/env python3
"""
Automatic silence / dead-air cutter for real footage (talking head, screen recordings, demos).
Uses FFmpeg 9 silencedetect -> computes active speech segments with smooth padding -> concats cleanly.
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile


def detect_silences(video_path: str, noise_db: float, min_dur: float):
    cmd = [
        "ffmpeg", "-hide_banner", "-i", video_path,
        "-af", f"silencedetect=noise={noise_db}dB:d={min_dur}",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    starts = [float(m) for m in re.findall(r"silence_start:\s*([0-9.]+)", res.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end:\s*([0-9.]+)", res.stderr)]
    dur_m = re.search(r"Duration:\s*(\d+):(\d+):([0-9.]+)", res.stderr)
    total_dur = 0.0
    if dur_m:
        total_dur = int(dur_m.group(1)) * 3600 + int(dur_m.group(2)) * 60 + float(dur_m.group(3))
    return starts, ends, total_dur


def build_keep_segments(starts, ends, total_dur: float, pad: float):
    silences = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else total_dur
        silences.append((s, e))

    keeps = []
    cursor = 0.0
    for s, e in silences:
        seg_end = min(total_dur, s + pad)
        if seg_end - cursor > 0.12:
            keeps.append((max(0.0, cursor), seg_end))
        cursor = max(cursor, e - pad)
    if total_dur - cursor > 0.12:
        keeps.append((max(0.0, cursor), total_dur))
    return keeps


def main():
    p = argparse.ArgumentParser(description="Remove dead air / silence from video cleanly via FFmpeg 9.")
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--noise", type=float, default=-32.0, help="Silence threshold in dB (default -32)")
    p.add_argument("--min-dur", type=float, default=0.55, help="Minimum silence duration in seconds")
    p.add_argument("--pad", type=float, default=0.12, help="Padding kept around cuts in seconds")
    args = p.parse_args()

    starts, ends, total_dur = detect_silences(args.input, args.noise, args.min_dur)
    keeps = build_keep_segments(starts, ends, total_dur, args.pad)
    if not keeps:
        sys.exit("No active segments detected; try lowering --noise threshold.")

    print(f"[cut_silences] Total={total_dur:.2f}s -> Keeping {len(keeps)} segments")
    parts = []
    v_labels, a_labels = [], []
    for idx, (s, e) in enumerate(keeps):
        parts.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS[v{idx}];")
        parts.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS[a{idx}];")
        v_labels.append(f"[v{idx}]")
        a_labels.append(f"[a{idx}]")
    interleaved = "".join(f"{v}{a}" for v, a in zip(v_labels, a_labels))
    parts.append(f"{interleaved}concat=n={len(keeps)}:v=1:a=1[vout][aout]")

    graph_path = os.path.join(tempfile.gettempdir(), "cut_silences_graph.txt")
    with open(graph_path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-i", args.input,
        "-/filter_complex", graph_path,
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "19", "-b:v", "0",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", args.output,
    ]
    res = subprocess.run(cmd)
    if res.returncode != 0:
        sys.exit(res.returncode)
    print(f"[cut_silences] Saved {args.output}")


if __name__ == "__main__":
    main()
