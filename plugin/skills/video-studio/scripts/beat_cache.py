#!/usr/bin/env python3
"""
Video Studio v3.1 — Incremental Beat Cache & Creative Memory Ledger
1. Incremental Beat Cache (`diff` / `commit`):
   Content-hashes each beat + global `creative_bible` in `director_blueprint.json`
   so any art-direction or text change invalidates affected beats.
2. Creative Memory (`remember` / `reject` / `recall`):
   Persists both approved patterns AND rejected anti-patterns in
   `~/video-studio-assets/creative_memory.json` (no inflated default scores).
"""

import argparse
import hashlib
import json
import os
import time
from pathlib import Path

MEMORY_PATH = Path(os.path.expanduser("~")) / "video-studio-assets" / "creative_memory.json"


def beat_hash(beat: dict, creative_bible: dict | None = None) -> str:
    payload = {
        "start_ms": beat.get("start_ms"),
        "end_ms": beat.get("end_ms"),
        "medium": beat.get("medium"),
        "rhythm": beat.get("rhythm"),
        "visual_intent": beat.get("visual_intent"),
        "emotion": beat.get("emotion"),
        "spoken_line": beat.get("spoken_line"),
        "trigger_word_ms": beat.get("trigger_word_ms"),
        "intentional_hold": beat.get("intentional_hold", False),
        "on_screen_text": beat.get("on_screen_text"),
        "shot_plan": beat.get("shot_plan"),
        "audio_buses": beat.get("audio_buses"),
        "creative_bible": creative_bible,
    }
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def cmd_diff(blueprint_path: Path, cache_path: Path):
    bp = json.loads(blueprint_path.read_text(encoding="utf-8"))
    bible = bp.get("creative_bible")
    old = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    dirty = []
    clean = []
    for b in bp.get("beats", []):
        bid = b["beat_id"]
        h = beat_hash(b, bible)
        if old.get(bid) != h:
            dirty.append(bid)
        else:
            clean.append(bid)
    out = {"dirty_beats": dirty, "cached_beats": clean, "dirty_count": len(dirty), "total_beats": len(dirty) + len(clean)}
    print(json.dumps(out, indent=2))


def cmd_commit(blueprint_path: Path, cache_path: Path):
    bp = json.loads(blueprint_path.read_text(encoding="utf-8"))
    bible = bp.get("creative_bible")
    hashes = {b["beat_id"]: beat_hash(b, bible) for b in bp.get("beats", [])}
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(hashes, indent=2), encoding="utf-8")
    print(f"CACHE_COMMIT_OK: {len(hashes)} beat hashes saved -> {cache_path}")


def _load_memory(mem_path: Path) -> list[dict]:
    if not mem_path.exists():
        return []
    data = json.loads(mem_path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else data.get("productions", [])


def cmd_remember(project_id: str, fmt: str, palette: str, archetypes: str, notes: str, score: float | None, series_id: str | None = None, mem_path: Path = MEMORY_PATH):
    mem_path.parent.mkdir(parents=True, exist_ok=True)
    entries = _load_memory(mem_path)
    entries.append({
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "verdict": "APPROVED",
        "project_id": project_id,
        "series_id": series_id,
        "format": fmt,
        "palette": palette,
        "camera_archetypes": [a.strip() for a in archetypes.split(",") if a.strip()],
        "critic_score": score,
        "notes": notes,
    })
    mem_path.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"MEMORY_SAVED: {project_id} ({len(entries)} total entries) -> {mem_path}")


def cmd_reject(project_id: str, patterns: str, reason: str, score: float | None, mem_path: Path = MEMORY_PATH):
    mem_path.parent.mkdir(parents=True, exist_ok=True)
    entries = _load_memory(mem_path)
    entries.append({
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "verdict": "REJECTED",
        "project_id": project_id,
        "rejected_patterns": [p.strip() for p in patterns.split(",") if p.strip()],
        "critic_score": score,
        "reason": reason,
    })
    mem_path.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"REJECTION_LOGGED: {project_id} ({len(entries)} total entries) -> {mem_path}")


def cmd_recall(limit: int, mem_path: Path = MEMORY_PATH):
    entries = _load_memory(mem_path)
    print(json.dumps(entries[-limit:], indent=2, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="Incremental Beat Cache & Creative Memory for Video Studio v3.1.")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_diff = sub.add_parser("diff")
    p_diff.add_argument("--blueprint", required=True)
    p_diff.add_argument("--cache", required=True)

    p_commit = sub.add_parser("commit")
    p_commit.add_argument("--blueprint", required=True)
    p_commit.add_argument("--cache", required=True)

    p_rem = sub.add_parser("remember")
    p_rem.add_argument("--project", required=True)
    p_rem.add_argument("--format", default="COMMERCIAL")
    p_rem.add_argument("--palette", default="")
    p_rem.add_argument("--archetypes", default="")
    p_rem.add_argument("--notes", default="")
    p_rem.add_argument("--series-id", default=None)
    p_rem.add_argument("--score", type=float, default=None, help="Actual verified critic score (no default)")

    p_rej = sub.add_parser("reject")
    p_rej.add_argument("--project", required=True)
    p_rej.add_argument("--patterns", required=True, help="Comma-separated rejected tropes/patterns")
    p_rej.add_argument("--reason", required=True)
    p_rej.add_argument("--score", type=float, default=None)

    p_rec = sub.add_parser("recall")
    p_rec.add_argument("--limit", type=int, default=8)

    args = p.parse_args()
    if args.cmd == "diff":
        cmd_diff(Path(args.blueprint), Path(args.cache))
    elif args.cmd == "commit":
        cmd_commit(Path(args.blueprint), Path(args.cache))
    elif args.cmd == "remember":
        cmd_remember(args.project, args.format, args.palette, args.archetypes, args.notes, args.score, args.series_id)
    elif args.cmd == "reject":
        cmd_reject(args.project, args.patterns, args.reason, args.score)
    elif args.cmd == "recall":
        cmd_recall(args.limit)


if __name__ == "__main__":
    main()
