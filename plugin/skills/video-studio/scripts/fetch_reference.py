#!/usr/bin/env python3
"""
Video Studio v3.0 — Visual Reference & Moodboard Fetcher (`fetch_reference.py`)
Pulls real human-curated design, typography, UI, and cinematography references
from Are.na public channels (keyless v2 API) + builds a `moodboard.png` grid
so the Creative Director studies real human references before composing frames.
"""

import argparse
import json
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

HEADERS = {"User-Agent": "VideoStudio/3.0 (design-reference-lookup)"}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def search_arena_images(query: str, limit: int = 6) -> list[dict]:
    q = urllib.parse.quote(query)
    ch_data = fetch_json(f"https://api.are.na/v2/search/channels?q={q}&per=8")
    items: list[dict] = []
    for ch in ch_data.get("channels", []):
        slug = ch.get("slug")
        if not slug:
            continue
        try:
            full = fetch_json(f"https://api.are.na/v2/channels/{slug}?per=12")
        except Exception:
            continue
        for blk in full.get("contents", []):
            img = blk.get("image")
            if not img:
                continue
            disp = (img.get("display") or {}).get("url") or (img.get("large") or {}).get("url")
            if disp:
                items.append({
                    "title": (blk.get("title") or ch.get("title") or "reference")[:60],
                    "channel": ch.get("title", ""),
                    "url": disp,
                    "source": f"https://www.are.na/block/{blk.get('id', '')}",
                })
                if len(items) >= limit:
                    return items
    return items


def build_moodboard(img_paths: list[Path], out_png: Path):
    if not img_paths:
        return
    cols = min(3, len(img_paths))
    rows = (len(img_paths) + cols - 1) // cols
    cw, ch = 480, 320
    board = Image.new("RGB", (cols * cw, rows * ch), (14, 16, 20))
    for i, p in enumerate(img_paths):
        try:
            im = Image.open(p).convert("RGB")
            fitted = ImageOps.fit(im, (cw - 16, ch - 16), Image.Resampling.LANCZOS)
            r, c = divmod(i, cols)
            board.paste(fitted, (c * cw + 8, r * ch + 8))
        except Exception:
            continue
    board.save(out_png, optimize=True)


def main():
    p = argparse.ArgumentParser(description="Fetch curated visual references & build moodboard")
    p.add_argument("--query", required=True, help="Visual style / layout / cinematography query")
    p.add_argument("--out", required=True, help="Output directory for references & moodboard.png")
    p.add_argument("--limit", type=int, default=6)
    args = p.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    refs = search_arena_images(args.query, limit=args.limit)

    downloaded: list[Path] = []
    manifest = []
    for i, item in enumerate(refs):
        ext = ".png" if ".png" in item["url"].lower() else ".jpg"
        dest = out_dir / f"ref_{i+1:02d}{ext}"
        try:
            req = urllib.request.Request(item["url"], headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                dest.write_bytes(resp.read())
            downloaded.append(dest)
            manifest.append({**item, "local_path": str(dest)})
        except Exception as e:
            print(f"[WARN] Failed {item['url']}: {e}")

    (out_dir / "references.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    board_path = out_dir / "moodboard.png"
    build_moodboard(downloaded, board_path)
    print(f"REFERENCES_OK: {len(downloaded)} image(s) -> {board_path}")


if __name__ == "__main__":
    main()
