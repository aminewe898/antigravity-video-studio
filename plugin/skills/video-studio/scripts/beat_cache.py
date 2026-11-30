#!/usr/bin/env python3
"""
Video Studio v2.1 — Incremental Beat Cache & Creative Memory Ledger
1. Incremental Beat Cache (`diff` / `commit`):
   Content-hashes each beat in `director_blueprint.json` so targeted Creative Critic
   revisions re-render ONLY modified `beat_id`s instead of rebuilding the entire film.
2. Creative Memory (`remember` / `recall`):
   Persists user-approved palettes, lighting setups, camera archetypes, and Critic
   learnings in `~/video-studio-assets/creative_memory.json`.
"""

import argparse
import hashlib
import json
import os
import time
from pathlib import Path

MEMORY_PATH = Path(os.path.expanduser("~")) / "video-studio-assets" / "creative_memory.json"


def beat_hash(beat: dict) -> str:
    payload = {
        "start_ms": beat.get("start_ms"),
        "end_ms": beat.get("end_ms"),
        "medium": beat.get("medium"),
        "rhythm": beat.get("rhythm"),
        "on_screen_text": beat.get("on_screen_text"),
        "shot_plan": beat.get("shot_plan"),
        "audio_buses": beat.get("audio_buses"),
    }
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def cmd_diff(blueprint_path: Path, cache_path: Path):
    bp = json.loads(blueprint_path.read_text(encoding="utf-8"))
    old = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    dirty = []
    clean = []
    for b in bp.get("beats", []):
        bid = b["beat_id"]
        h = beat_hash(b)
        if old.get(bid) != h:
            dirty.append(bid)
        else:
            clean.append(bid)
    out = {"dirty_beats": dirty, "cached_beats": clean, "dirty_count": len(dirty), "total_beats": len(dirty) + len(clean)}
    print(json.dumps(out, indent=2))


def cmd_commit(blueprint_path: Path, cache_path: Path):
    bp = json.loads(blueprint_path.read_text(encoding="utf-8"))
    hashes = {b["beat_id"]: beat_hash(b) for b in bp.get("beats", [])}
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(hashes, indent=2), encoding="utf-8")
    print(f"CACHE_COMMIT_OK: {len(hashes)} beat hashes saved -> {cache_path}")


def cmd_remember(project_id: str, fmt: str, palette: str, archetypes: str, notes: str, score: float):
    MEMORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    entries = json.loads(MEMORY_PATH.read_text(encoding="utf-8")) if MEMORY_PATH.exists() else []
    entries.append({
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "project_id": project_id,
        "format": fmt,
        "palette": palette,
        "camera_archetypes": [a.strip() for a in archetypes.split(",") if a.strip()],
        "critic_score": score,
        "notes": notes,
    })
    MEMORY_PATH.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"MEMORY_SAVED: {project_id} ({len(entries)} total learnings) -> {MEMORY_PATH}")


def cmd_recall(limit: int):
    if not MEMORY_PATH.exists():
        print("[]")
        return
    entries = json.loads(MEMORY_PATH.read_text(encoding="utf-8"))
    print(json.dumps(entries[-limit:], indent=2, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description="Incremental Beat Cache & Creative Memory for Video Studio v2.1.")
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
    p_rem.add_argument("--score", type=float, default=9.0)

    p_rec = sub.add_parser("recall")
    p_rec.add_argument("--limit", type=int, default=6)

    args = p.parse_args()
    if args.cmd == "diff":
        cmd_diff(Path(args.blueprint), Path(args.cache))
    elif args.cmd == "commit":
        cmd_commit(Path(args.blueprint), Path(args.cache))
    elif args.cmd == "remember":
        cmd_remember(args.project, args.format, args.palette, args.archetypes, args.notes, args.score)
    elif args.cmd == "recall":
        cmd_recall(args.limit)


if __name__ == "__main__":
    main()
