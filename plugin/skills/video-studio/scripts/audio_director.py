#!/usr/bin/env python3
"""
Video Studio v2 — 5-Bus Silence-First Audio Director
Compiles `audio_cues.json` (from director_compile.py) into an FFmpeg 9
`-/filter_complex` graph with 5 independent buses:
  1. VOICE      (clean narration + sidechain key)
  2. MUSIC      (multi-act crossfades + sidechain duck + true Score Drops to -inf dB)
  3. ROOM_TONE  (warm analog -48 dBFS studio floor so Score Drops feel human)
  4. FOLEY      (auto pitch-varied +/-3.5% organic SFX locked to trigger_word_ms)
  5. AMBIENCE   (optional act ambience that also drops cleanly on Score Drops)
Masters to the active delivery profile (youtube_doc / ig_reel / cinema_archive).
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def build_drop_volume_expr(drops: list[dict]) -> str:
    """Build an FFmpeg volume= expression that smoothly ramps to 0 during Score Drops."""
    if not drops:
        return "1.0"
    terms = []
    for d in drops:
        s = d["start_ms"] / 1000.0
        e = d["end_ms"] / 1000.0
        fo = max(0.05, d.get("fade_out_ms", 350) / 1000.0)
        fi = max(0.05, d.get("fade_in_ms", 600) / 1000.0)
        # Smooth ramp out [s-fo, s], true 0 during [s, e], smooth ramp in [e, e+fi]
        s0 = max(0.0, s - fo)
        e1 = e + fi
        expr = (
            f"if(between(t,{s:.3f},{e:.3f}),0,"
            f"if(between(t,{s0:.3f},{s:.3f}),1-(t-{s0:.3f})/{fo:.3f},"
            f"if(between(t,{e:.3f},{e1:.3f}),(t-{e:.3f})/{fi:.3f},1)))"
        )
        terms.append(f"({expr})")
    return "*".join(terms)


def render_audio_master(cues_path: Path, out_wav: Path, sfx_dir: Path | None = None):
    cues = json.loads(cues_path.read_text(encoding="utf-8"))
    dur_sec = cues["duration_ms"] / 1000.0
    loud = cues.get("loudness", {"lufs": -14.0, "tp": -1.0, "lra_target": 8.0})
    buses = cues["buses"]

    # Relative paths in the cues file are resolved against its own folder
    def resolve(ref: str | None) -> str | None:
        if ref and not Path(ref).exists() and (cues_path.parent / ref).exists():
            return str(cues_path.parent / ref)
        return ref

    buses["voice"] = resolve(buses.get("voice"))
    for item in buses.get("music_acts", []) + buses.get("ambience", []):
        item["path"] = resolve(item.get("path"))
    for event in buses.get("foley", []):
        event["sfx"] = resolve(event["sfx"])

    inputs: list[str] = []
    lines: list[str] = []
    mix_labels: list[str] = []

    def add_input(path: str) -> int:
        idx = len(inputs)
        inputs.append(path)
        return idx

    # --- BUS 1: VOICE (Always pre-normalized to -16 LUFS so quiet voiceovers NEVER get buried!) ---
    voice_path = buses.get("voice")
    has_voice = bool(voice_path and Path(voice_path).exists())
    music_acts = [m for m in buses.get("music_acts", []) if m.get("path") and Path(m["path"]).exists()]
    if has_voice:
        vi = add_input(str(Path(voice_path).resolve()))
        vo_chain = (
            f"[{vi}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"highpass=f=75,loudnorm=I=-16.0:TP=-1.5:LRA=8.0,"
            f"apad=whole_dur={dur_sec:.3f},atrim=0:{dur_sec:.3f}"
        )
        if music_acts:
            lines.append(f"{vo_chain},asplit=2[vo_sc][vo_mix];")
        else:
            lines.append(f"{vo_chain}[vo_mix];")
        mix_labels.append("[vo_mix]")

    # --- BUS 2: MUSIC (Pre-normalized -20 LUFS + vocal-pocket EQ + responsive sidechain + Score Drops) ---
    score_drops = buses.get("score_drops", [])
    if music_acts:
        act_labels = []
        for ai, act in enumerate(music_acts):
            mi = add_input(str(Path(act["path"]).resolve()))
            a_dur = (act["end_ms"] - act["start_ms"]) / 1000.0
            vol = float(act.get("gain", 0.16))
            lbl = f"m_act_{ai}"
            lines.append(
                f"[{mi}:a]aloop=loop=-1:size=2e+09,atrim=0:{a_dur + 1.5:.3f},"
                f"aformat=sample_rates=48000:channel_layouts=stereo,"
                f"loudnorm=I=-20.0:TP=-2.0:LRA=11.0,"
                f"equalizer=f=1800:t=q:w=1.1:g=-5.0,lowpass=f=8500,"
                f"volume={vol:.3f}[{lbl}];"
            )
            act_labels.append(lbl)

        if len(act_labels) == 1:
            lines.append(f"[{act_labels[0]}]atrim=0:{dur_sec:.3f}[mus_seq];")
        else:
            cur = act_labels[0]
            for ai in range(1, len(act_labels)):
                nxt = f"mus_xf_{ai}"
                lines.append(f"[{cur}][{act_labels[ai]}]acrossfade=d=1.2:c1=tri:c2=tri[{nxt}];")
                cur = nxt
            lines.append(f"[{cur}]atrim=0:{dur_sec:.3f}[mus_seq];")

        drop_expr = build_drop_volume_expr(score_drops)
        fade_in = "afade=t=in:st=0:d=1.6"
        fade_out = f"afade=t=out:st={max(0.0, dur_sec - 1.8):.3f}:d=1.8"
        lines.append(f"[mus_seq]{fade_in},{fade_out},volume='{drop_expr}':eval=frame[mus_dropped];")

        if has_voice:
            lines.append(
                "[mus_dropped][vo_sc]sidechaincompress=threshold=0.014:ratio=6.0:attack=12:release=420:makeup=1[mus_bus];"
            )
        else:
            lines.append("[mus_dropped]anull[mus_bus];")
        mix_labels.append("[mus_bus]")

    # --- BUS 3: ROOM_TONE (Warm Analog Floor at -48 dBFS) ---
    rt = buses.get("room_tone", {"enabled": True, "level_db": -48.0})
    if rt.get("enabled", True):
        lvl_db = float(rt.get("level_db", -48.0))
        lines.append(
            f"anoisesrc=color=pink:sample_rate=48000:duration={dur_sec:.3f}:amplitude=0.1,"
            f"aformat=sample_rates=48000:channel_layouts=stereo,"
            f"highpass=f=60,lowpass=f=380,volume={lvl_db:.1f}dB[room_bus];"
        )
        mix_labels.append("[room_bus]")

    # --- BUS 4: FOLEY (Auto Pitch-Varied +/-3.5% Organic SFX) ---
    foley_events = buses.get("foley", [])
    sfx_counts: dict[str, int] = {}
    foley_labels: list[str] = []
    pitch_steps = [1.0, 0.965, 1.035, 0.98, 1.02]

    for fi, ev in enumerate(foley_events):
        sfx_ref = ev["sfx"]
        sfx_path = Path(sfx_ref)
        if not sfx_path.exists() and sfx_dir:
            cand = sfx_dir / sfx_ref
            if not cand.exists() and not sfx_ref.endswith(".wav"):
                cand = sfx_dir / f"{sfx_ref}.wav"
            sfx_path = cand
        if not sfx_path.exists():
            print(f"[audio_director WARN] Missing foley file: {sfx_ref}", file=sys.stderr)
            continue

        occ = sfx_counts.get(str(sfx_path), 0)
        sfx_counts[str(sfx_path)] = occ + 1
        ratio = pitch_steps[occ % len(pitch_steps)] if ev.get("vary_pitch", True) else 1.0

        inp_idx = add_input(str(sfx_path.resolve()))
        at_ms = max(0, int(ev["at_ms"]))
        gain = float(ev.get("gain", 0.42))
        flbl = f"fl_{fi}"
        rate_mod = f"asetrate={int(round(48000 * ratio))},aresample=48000," if abs(ratio - 1.0) > 0.001 else ""
        lines.append(
            f"[{inp_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"{rate_mod}adelay={at_ms}|{at_ms},volume={gain:.3f}[{flbl}];"
        )
        foley_labels.append(f"[{flbl}]")

    if foley_labels:
        if len(foley_labels) == 1:
            lines.append(f"{foley_labels[0]}apad=whole_dur={dur_sec:.3f},atrim=0:{dur_sec:.3f}[foley_bus];")
        else:
            lines.append(
                f"{''.join(foley_labels)}amix=inputs={len(foley_labels)}:duration=longest:normalize=0,"
                f"apad=whole_dur={dur_sec:.3f},atrim=0:{dur_sec:.3f}[foley_bus];"
            )
        mix_labels.append("[foley_bus]")

    # --- BUS 5: AMBIENCE ---
    amb_items = [a for a in buses.get("ambience", []) if a.get("path") and Path(a["path"]).exists()]
    if amb_items:
        amb_drop = build_drop_volume_expr([d for d in score_drops if d.get("drop_ambience", True)])
        amb_labels = []
        for ai, amb in enumerate(amb_items):
            inp_idx = add_input(str(Path(amb["path"]).resolve()))
            at_ms = max(0, int(amb.get("start_ms", 0)))
            a_dur = max(0.5, (amb.get("end_ms", cues["duration_ms"]) - at_ms) / 1000.0)
            vol = float(amb.get("gain", 0.14))
            lbl = f"amb_{ai}"
            lines.append(
                f"[{inp_idx}:a]aloop=loop=-1:size=2e+09,atrim=0:{a_dur:.3f},"
                f"aformat=sample_rates=48000:channel_layouts=stereo,"
                f"afade=t=in:st=0:d=0.6,afade=t=out:st={max(0.0, a_dur - 0.6):.3f}:d=0.6,"
                f"adelay={at_ms}|{at_ms},volume={vol:.3f}[{lbl}];"
            )
            amb_labels.append(f"[{lbl}]")
        lines.append(
            f"{''.join(amb_labels)}amix=inputs={len(amb_labels)}:duration=longest:normalize=0,"
            f"apad=whole_dur={dur_sec:.3f},atrim=0:{dur_sec:.3f},"
            f"volume='{amb_drop}':eval=frame[amb_bus];"
        )
        mix_labels.append("[amb_bus]")

    if not mix_labels:
        raise RuntimeError("No valid audio buses to mix.")

    # Master Summing (Pre-Master WAV -> Two-Pass linear=true loudnorm so Score Drops NEVER get pumped/compressed!)
    lufs = float(loud.get("lufs", -14.0))
    tp = float(loud.get("tp", -1.0))
    lra = float(loud.get("lra_target", 9.0))
    lines.append(
        f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=longest:normalize=0,"
        f"atrim=0:{dur_sec:.3f}[aout]"
    )

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    premaster_wav = out_wav.with_suffix(".premaster.wav")
    graph_path = out_wav.with_suffix(".graph.txt")
    graph_path.write_text("\n".join(lines), encoding="utf-8")

    cmd = ["ffmpeg", "-y", "-v", "warning"]
    for p in inputs:
        cmd.extend(["-i", p])
    cmd.extend([
        "-/filter_complex", str(graph_path),
        "-map", "[aout]",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(premaster_wav),
    ])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg 5-bus premaster mix failed:\n{proc.stderr}")

    # Pass 1: Measure exact integrated loudness, true peak, LRA, threshold, offset
    import re
    p1 = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(premaster_wav),
            "-af", f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    if m:
        stats = json.loads(m.group(0))
        # loudnorm silently switches to dynamic mode if the target LRA is below the source LRA
        lra = min(50.0, max(lra, float(stats["input_lra"]) + 0.1))
        ln_filter = (
            f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:linear=true:"
            f"measured_I={stats['input_i']}:measured_LRA={stats['input_lra']}:"
            f"measured_TP={stats['input_tp']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}"
        )
    else:
        ln_filter = f"loudnorm=I={lufs}:TP={tp}:LRA={lra}"

    # Pass 2: Apply linear gain preserving exact Score Drop silence dynamics
    p2 = subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-nostats",
            "-i", str(premaster_wav),
            "-af", f"{ln_filter}:print_format=json",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
            str(out_wav),
        ],
        capture_output=True, text=True,
    )
    if p2.returncode != 0:
        raise RuntimeError(f"FFmpeg 2-pass loudnorm failed:\n{p2.stderr}")
    # Report the mode FFmpeg actually used (a true-peak limit can still force dynamic mode)
    used = re.search(r'"normalization_type"\s*:\s*"(\w+)"', p2.stderr)
    mode = used.group(1) if used else "unknown"
    mode_tag = f"{'2-pass' if m else '1-pass fallback'} {mode}"
    if mode != "linear":
        print(
            "[audio_director WARN] loudnorm did not run in linear mode; Score Drop dynamics may be altered.",
            file=sys.stderr,
        )
    try:
        premaster_wav.unlink()
    except OSError:
        pass

    print(
        f"AUDIO_MASTER_OK ({mode_tag}): {len(mix_labels)} buses, {len(score_drops)} score drop(s), "
        f"{len(foley_labels)} foley cue(s), target={lufs} LUFS -> {out_wav}"
    )


def main():
    p = argparse.ArgumentParser(description="5-Bus Silence-First Audio Director for Video Studio v2.")
    p.add_argument("--cues", required=True, help="Compiled audio_cues.json path")
    p.add_argument("--out", required=True, help="Output mastered WAV path")
    p.add_argument("--sfx-dir", default=None, help="Directory to resolve relative SFX filenames")
    args = p.parse_args()
    render_audio_master(Path(args.cues), Path(args.out), Path(args.sfx_dir) if args.sfx_dir else None)


if __name__ == "__main__":
    main()
