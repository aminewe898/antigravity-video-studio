#!/usr/bin/env python3
"""
Video Studio v3.0 — Curated High-Quality Royalty-Free Music Bank (`music_bank.py`)
Maintains a local categorized library (`C:/Users/amine/video-studio-assets/music_bank/`)
of verified high-quality, license-safe tracks (CC0 / CC-BY) so every production has
instant, reliable, mood-matched music without hunting random search results.
"""

import argparse
import json
import subprocess
import urllib.request
from pathlib import Path

BANK_DIR = Path(r"C:\Users\amine\video-studio-assets\music_bank")
INDEX_PATH = BANK_DIR / "index.json"

CURATED_CATALOG = {
    "documentary_dark": {
        "title": "Deep (Dark Ambient Background)",
        "creator": "Alex-Productions",
        "license": "CC BY 4.0",
        "url": "https://upload.wikimedia.org/wikipedia/commons/3/3e/Alex-Productions_-_Deep_%28Dark_Ambient_Background_music%29.oga",
        "ext": "ogg",
        "notes": "Warm 150Hz sub-ambient pad, zero mid-range vocal clash, ideal for historical/science docs.",
    },
    "tech_launch": {
        "title": "Spy Prelude / Electronic Pop *Synth Crystals",
        "creator": "Michal Jalochowski",
        "license": "CC BY-SA",
        "url": "https://prod-1.storage.jamendo.com/?trackid=2230432&format=mp32",
        "ext": "mp3",
        "notes": "Clean modern electronic synth groove, ideal for SaaS, AI, and LinkedIn product launches.",
    },
    "cinematic_tension": {
        "title": "Industrial Cinematic (ISRC USUAN1600047)",
        "creator": "Kevin MacLeod",
        "license": "CC BY 4.0",
        "url": "https://upload.wikimedia.org/wikipedia/commons/0/00/Industrial_Cinematic_%28ISRC_USUAN1600047%29.mp3",
        "ext": "mp3",
        "notes": "Driving percussive cinematic tension for investigations, tech thrillers, and reveals.",
    },
    "minimal_editorial": {
        "title": "Cinematic",
        "creator": "Jahzzar",
        "license": "CC BY-SA",
        "url": "https://prod-1.storage.jamendo.com/?trackid=918921&format=mp32",
        "ext": "mp3",
        "notes": "Warm organic instrumental underscore for design/editorial stories.",
    },
}


def ensure_track(mood: str, out_dir: Path | None = None) -> Path:
    if mood not in CURATED_CATALOG:
        raise SystemExit(f"Unknown mood '{mood}'. Available: {', '.join(CURATED_CATALOG.keys())}")
    meta = CURATED_CATALOG[mood]
    BANK_DIR.mkdir(parents=True, exist_ok=True)
    cached = BANK_DIR / f"{mood}.{meta['ext']}"
    if not cached.exists() or cached.stat().st_size < 50_000:
        req = urllib.request.Request(meta["url"], headers={"User-Agent": "VideoStudio/3.0 (local)"})
        with urllib.request.urlopen(req, timeout=45) as resp:
            cached.write_bytes(resp.read())

    # Update index
    idx = json.loads(INDEX_PATH.read_text(encoding="utf-8")) if INDEX_PATH.exists() else {}
    idx[mood] = {**meta, "path": str(cached), "bytes": cached.stat().st_size}
    INDEX_PATH.write_text(json.dumps(idx, indent=2), encoding="utf-8")

    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = out_dir / cached.name
        if dest != cached:
            dest.write_bytes(cached.read_bytes())
        return dest
    return cached


def main():
    p = argparse.ArgumentParser(description="Video Studio v3.0 Curated Music Bank")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sub.add_parser("sync-all")
    g = sub.add_parser("get")
    g.add_argument("--mood", required=True, choices=list(CURATED_CATALOG.keys()))
    g.add_argument("--out-dir", help="Optional project directory to copy track into")
    args = p.parse_args()

    if args.cmd == "list":
        for k, v in CURATED_CATALOG.items():
            print(f"{k:20s} | {v['license']:9s} | {v['title']} — {v['creator']}")
    elif args.cmd == "sync-all":
        for k in CURATED_CATALOG:
            p_out = ensure_track(k)
            print(f"SYNCED: {k} -> {p_out} ({p_out.stat().st_size // 1024} KB)")
    elif args.cmd == "get":
        p_out = ensure_track(args.mood, Path(args.out_dir) if args.out_dir else None)
        print(f"MUSIC_READY: {p_out}")


if __name__ == "__main__":
    main()
