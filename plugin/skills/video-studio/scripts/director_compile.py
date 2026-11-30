#!/usr/bin/env python3
"""
Video Studio v2 — Deterministic Director Blueprint Compiler
Reads the LLM-authored authoritative `director_blueprint.json`,
runs soft filmmaking coherence checks (respecting intentional overrides),
and deterministically compiles all 5 downstream worker manifests:
  1. asset_manifest.json   -> fetch_asset.py --batch
  2. diorama_shots.json    -> blender_diorama.py
  3. audio_cues.json       -> audio_director.py (5-bus mixer)
  4. timeline_props.json   -> Remotion Human Cinema / Dopamine Kit
  5. qa_spec.json          -> qa_audit.py / qa_verify.ps1
"""

import argparse
import json
import math
import sys
from pathlib import Path

PRESETS_PATH = Path(__file__).resolve().parent.parent / "references" / "director_presets.json"


def load_director_presets() -> dict:
    if PRESETS_PATH.exists():
        return json.loads(PRESETS_PATH.read_text(encoding="utf-8"))
    return {}

STERILE_HEX_BLOCKLIST = {"#000000", "#ffffff", "#0b0c0e", "#000", "#fff"}

DELIVERY_PROFILES = {
    "youtube_doc": {"lufs": -14.0, "tp": -1.0, "lra_min": 4.0, "lra_target": 8.0},
    "ig_reel": {"lufs": -13.0, "tp": -1.0, "lra_min": 3.0, "lra_target": 6.0},
    "cinema_archive": {"lufs": -16.0, "tp": -1.0, "lra_min": 6.0, "lra_target": 11.0},
}

FORMAT_DEFAULTS = {
    "LONG_DOC": {"width": 1920, "height": 1080, "fps": 30, "max_static_sec": 4.2, "delivery_profile": "youtube_doc"},
    "SHORT_DOPAMINE": {"width": 1080, "height": 1920, "fps": 30, "max_static_sec": 1.8, "delivery_profile": "ig_reel"},
}

VALID_MEDIUMS = {"BLENDER_DIORAMA", "ARCHIVAL_FOOTAGE", "ARCHIVAL_PHOTO", "SPLIT_COMPARE", "SPATIAL_TYPOGRAPHY"}
VALID_RHYTHMS = {"ACCELERATE", "CRUISE", "BREATHE", "SCORE_DROP", "FULL_SILENCE"}


def validate_blueprint(bp: dict) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    fmt = bp.get("format", "LONG_DOC")
    if fmt not in FORMAT_DEFAULTS:
        errors.append(f"Invalid format '{fmt}'. Expected one of {sorted(FORMAT_DEFAULTS)}.")
        return errors, warnings

    fmt_cfg = FORMAT_DEFAULTS[fmt]
    bible = bp.get("creative_bible", {})
    palette = bible.get("palette", {})
    for k, v in palette.items():
        if isinstance(v, str) and v.strip().lower() in STERILE_HEX_BLOCKLIST:
            warnings.append(
                f"Palette color '{k}: {v}' is pure cold/sterile hex. Prefer warm charcoal (#161311) or archival paper (#F1E9DC)."
            )

    beats = bp.get("beats", [])
    if not beats:
        errors.append("Blueprint has zero beats.")
        return errors, warnings

    seen_ids = set()
    score_drops = 0
    text_streak = 0
    prev_end = 0

    for idx, b in enumerate(beats):
        bid = b.get("beat_id")
        if not bid:
            errors.append(f"Beat index {idx} missing 'beat_id'.")
            continue
        if bid in seen_ids:
            errors.append(f"Duplicate beat_id '{bid}'.")
        seen_ids.add(bid)

        start_ms = b.get("start_ms")
        end_ms = b.get("end_ms")
        if start_ms is None or end_ms is None or end_ms <= start_ms:
            errors.append(f"{bid}: invalid timing start_ms={start_ms}, end_ms={end_ms}.")
            continue
        if start_ms < prev_end - 50:
            warnings.append(f"{bid}: overlaps previous beat ({start_ms}ms < {prev_end}ms).")
        prev_end = max(prev_end, end_ms)

        dur_sec = (end_ms - start_ms) / 1000.0
        medium = b.get("medium")
        rhythm = b.get("rhythm", "CRUISE")
        intentional_hold = bool(b.get("intentional_hold", False))

        if medium not in VALID_MEDIUMS:
            errors.append(f"{bid}: invalid medium '{medium}'. Must be in {sorted(VALID_MEDIUMS)}.")
        if rhythm not in VALID_RHYTHMS:
            errors.append(f"{bid}: invalid rhythm '{rhythm}'. Must be in {sorted(VALID_RHYTHMS)}.")

        if not b.get("visual_intent"):
            warnings.append(f"{bid}: missing 'visual_intent' explanation.")

        if dur_sec > fmt_cfg["max_static_sec"] and not intentional_hold:
            warnings.append(
                f"{bid}: duration {dur_sec:.2f}s exceeds {fmt} guideline ({fmt_cfg['max_static_sec']}s) "
                f"without intentional_hold=true. Add internal camera evolution or split into micro-beats."
            )

        if rhythm in {"SCORE_DROP", "FULL_SILENCE"}:
            score_drops += 1

        if medium == "SPATIAL_TYPOGRAPHY":
            text_streak += 1
            if text_streak >= 3 and not b.get("override_reason"):
                warnings.append(
                    f"{bid}: {text_streak} consecutive SPATIAL_TYPOGRAPHY beats without override_reason. "
                    f"Consider grounding with archival footage, photography, or a 3D diorama."
                )
        else:
            text_streak = 0

    min_drops = 2 if fmt == "LONG_DOC" else 1
    if score_drops < min_drops:
        warnings.append(
            f"Blueprint has {score_drops} silence/score-drop beat(s); {fmt} recommends at least {min_drops} for emotional contrast."
        )

    # Anti-AI-slop shot-length monotony check (coefficient of variation >= 0.25 recommended)
    durs = [(b["end_ms"] - b["start_ms"]) / 1000.0 for b in beats if b.get("end_ms", 0) > b.get("start_ms", 0)]
    if len(durs) >= 5:
        mean_d = sum(durs) / len(durs)
        std_d = math.sqrt(sum((d - mean_d) ** 2 for d in durs) / len(durs))
        cv = (std_d / mean_d) if mean_d > 0 else 0.0
        if cv < 0.18:
            warnings.append(
                f"Metronomic pacing detected (shot-length CV={cv:.2f} < 0.18). Vary beat lengths on narrative meaning."
            )

    return errors, warnings


def compile_manifests(bp: dict, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    fmt = bp.get("format", "LONG_DOC")
    fmt_cfg = FORMAT_DEFAULTS[fmt]
    fps = int(bp.get("fps", fmt_cfg["fps"]))
    width = int(bp.get("width", fmt_cfg["width"]))
    height = int(bp.get("height", fmt_cfg["height"]))
    profile_name = bp.get("delivery_profile", fmt_cfg["delivery_profile"])
    profile = DELIVERY_PROFILES.get(profile_name, DELIVERY_PROFILES["youtube_doc"])

    beats = bp["beats"]
    total_ms = int(bp.get("duration_ms", max(b["end_ms"] for b in beats)))
    total_frames = max(1, int(round((total_ms / 1000.0) * fps)))

    # 1. asset_manifest.json
    asset_manifest = {
        "project_id": bp.get("project_id", "untitled"),
        "assets": bp.get("assets", []),
    }

    # 2. diorama_shots.json
    diorama_shots = {
        "project_id": bp.get("project_id", "untitled"),
        "width": width,
        "height": height,
        "fps": fps,
        "palette": bp.get("creative_bible", {}).get("palette", {}),
        "scenes": bp.get("diorama_scenes", []),
        "shots": [
            {
                "beat_id": b["beat_id"],
                "start_ms": b["start_ms"],
                "end_ms": b["end_ms"],
                "duration_frames": max(1, int(round(((b["end_ms"] - b["start_ms"]) / 1000.0) * fps))),
                "emotion": b.get("emotion", "neutral"),
                "shot_plan": b.get("shot_plan", {}),
            }
            for b in beats
            if b.get("medium") == "BLENDER_DIORAMA"
        ],
    }

    # 3. audio_cues.json (5-bus architecture)
    score_drops = []
    foley_events = []
    for b in beats:
        ab = b.get("audio_buses", {})
        if b.get("rhythm") in {"SCORE_DROP", "FULL_SILENCE"} or ab.get("music") == "DROP_TO_SILENCE":
            score_drops.append({
                "beat_id": b["beat_id"],
                "start_ms": b["start_ms"],
                "end_ms": b["end_ms"],
                "fade_out_ms": int(ab.get("fade_out_ms", 350)),
                "fade_in_ms": int(ab.get("fade_in_ms", 600)),
                "drop_ambience": ab.get("ambience", "DROP_TO_SILENCE") == "DROP_TO_SILENCE",
            })
        for f_ev in ab.get("foley", []):
            foley_events.append({
                "beat_id": b["beat_id"],
                "sfx": f_ev["sfx"],
                "at_ms": int(f_ev.get("at_ms", b["start_ms"])),
                "gain": float(f_ev.get("gain", 0.42)),
                "vary_pitch": bool(f_ev.get("vary_pitch", True)),
            })

    audio_cues = {
        "project_id": bp.get("project_id", "untitled"),
        "duration_ms": total_ms,
        "delivery_profile": profile_name,
        "loudness": profile,
        "buses": {
            "voice": bp.get("audio", {}).get("voice"),
            "music_acts": bp.get("audio", {}).get("music_acts", []),
            "room_tone": bp.get("audio", {}).get("room_tone", {"enabled": True, "level_db": -48.0}),
            "ambience": bp.get("audio", {}).get("ambience", []),
            "score_drops": score_drops,
            "foley": foley_events,
        },
    }

    # 4. timeline_props.json (for Remotion Human Cinema / Dopamine Kit)
    remotion_beats = []
    for b in beats:
        s_frame = int(round((b["start_ms"] / 1000.0) * fps))
        e_frame = int(round((b["end_ms"] / 1000.0) * fps))
        trig_ms = b.get("trigger_word_ms", b["start_ms"])
        remotion_beats.append({
            "beat_id": b["beat_id"],
            "start_frame": s_frame,
            "end_frame": max(s_frame + 1, e_frame),
            "trigger_frame": int(round((trig_ms / 1000.0) * fps)),
            "start_ms": b["start_ms"],
            "end_ms": b["end_ms"],
            "spoken_line": b.get("spoken_line", ""),
            "on_screen_text": b.get("on_screen_text", ""),
            "on_screen_sub": b.get("on_screen_sub", ""),
            "emotion": b.get("emotion", "neutral"),
            "medium": b["medium"],
            "rhythm": b.get("rhythm", "CRUISE"),
            "visual_intent": b.get("visual_intent", ""),
            "shot_plan": b.get("shot_plan", {}),
        })

    timeline_props = {
        "project_id": bp.get("project_id", "untitled"),
        "title": bp.get("title", "Untitled Film"),
        "format": fmt,
        "width": width,
        "height": height,
        "fps": fps,
        "duration_in_frames": total_frames,
        "creative_bible": bp.get("creative_bible", {}),
        "words_path": bp.get("words_path"),
        "beats": remotion_beats,
    }

    # 5. qa_spec.json (closed-loop QA)
    qa_spec = {
        "project_id": bp.get("project_id", "untitled"),
        "format": fmt,
        "delivery_profile": profile_name,
        "expected_width": width,
        "expected_height": height,
        "expected_fps": fps,
        "expected_duration_sec": round(total_ms / 1000.0, 3),
        "max_static_sec": fmt_cfg["max_static_sec"],
        "loudness": profile,
        "beats": [
            {
                "beat_id": b["beat_id"],
                "start_sec": round(b["start_ms"] / 1000.0, 3),
                "end_sec": round(b["end_ms"] / 1000.0, 3),
                "medium": b["medium"],
                "intentional_hold": bool(b.get("intentional_hold", False)),
            }
            for b in beats
        ],
    }

    written = {}
    for fname, payload in [
        ("asset_manifest.json", asset_manifest),
        ("diorama_shots.json", diorama_shots),
        ("audio_cues.json", audio_cues),
        ("timeline_props.json", timeline_props),
        ("qa_spec.json", qa_spec),
    ]:
        p = out_dir / fname
        p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        written[fname] = str(p)

    return written


def main():
    parser = argparse.ArgumentParser(description="Validate director_blueprint.json and compile all 5 production manifests.")
    parser.add_argument("--blueprint", required=True, help="Path to director_blueprint.json")
    parser.add_argument("--out-dir", required=True, help="Directory for compiled manifests")
    parser.add_argument("--strict", action="store_true", help="Treat craft warnings as non-zero exit")
    args = parser.parse_args()

    bp_path = Path(args.blueprint)
    if not bp_path.exists():
        print(f"ERROR: Blueprint not found: {bp_path}", file=sys.stderr)
        sys.exit(1)

    bp = json.loads(bp_path.read_text(encoding="utf-8"))
    errors, warnings = validate_blueprint(bp)

    for w in warnings:
        print(f"[CRAFT WARN] {w}", file=sys.stderr)
    for e in errors:
        print(f"[SCHEMA ERR] {e}", file=sys.stderr)

    if errors or (args.strict and warnings):
        sys.exit(2)

    written = compile_manifests(bp, Path(args.out_dir))
    print(f"COMPILE_OK: {len(bp['beats'])} beats compiled -> {args.out_dir}")
    for k, v in written.items():
        print(f"  - {k}: {v}")


if __name__ == "__main__":
    main()
