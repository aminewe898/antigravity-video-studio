#!/usr/bin/env python3
"""
Video Studio v2 — Word-Level Timing & Natural Pause Extractor
Uses FFmpeg 9 native GPU-accelerated whisper.cpp (format=json, max_len=1)
to produce exact millisecond per-word timestamps, sentence groupings,
natural breath/pause pockets (for Score Drops), and optional YouTube .srt.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path


def ensure_model(model_name: str = "ggml-base.bin") -> Path:
    model_dir = Path(os.path.expanduser("~")) / "video-studio-assets" / "whisper"
    model_dir.mkdir(parents=True, exist_ok=True)
    model_path = model_dir / model_name
    if not model_path.exists():
        url = f"https://huggingface.co/ggerganov/whisper.cpp/resolve/main/{model_name}"
        print(f"[extract_words] Downloading {model_name} (~142 MB) to {model_path}...", file=sys.stderr)
        urllib.request.urlretrieve(url, str(model_path))
    return model_path


def escape_ffmpeg_path(p: Path) -> str:
    s = str(p.resolve()).replace("\\", "/")
    # Escape drive colon on Windows (C:/... -> C\:/...)
    if len(s) >= 2 and s[1] == ":":
        s = s[0] + "\\:" + s[2:]
    return s


def probe_duration_ms(media_path: Path) -> int:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return int(round(float(out) * 1000.0))


def format_srt_ts(ms: int) -> str:
    ms = max(0, int(ms))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def extract_words(
    input_media: Path,
    out_json: Path,
    out_srt: Path | None = None,
    model_name: str = "ggml-base.bin",
    language: str = "en",
    pause_threshold_ms: int = 320,
) -> dict:
    model_path = ensure_model(model_name)
    duration_ms = probe_duration_ms(input_media)

    with tempfile.TemporaryDirectory(prefix="vs_words_") as tmp:
        raw_jsonl = Path(tmp) / "raw_words.jsonl"
        esc_model = escape_ffmpeg_path(model_path)
        esc_out = escape_ffmpeg_path(raw_jsonl)
        af = (
            f"whisper=model='{esc_model}':destination='{esc_out}'"
            f":format=json:max_len=1:queue=8:language={language}"
        )
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(input_media), "-vn",
            "-af", af,
            "-f", "null", "-",
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg whisper failed:\n{proc.stderr}")

        raw_tokens = []
        for line in raw_jsonl.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            txt = str(obj.get("text", "")).strip()
            if not txt or txt.startswith("[") and txt.endswith("]"):
                continue
            raw_tokens.append({
                "start_ms": max(0, int(obj.get("start", 0))),
                "end_ms": max(0, int(obj.get("end", 0))),
                "text": txt,
            })

    # Merge stray punctuation tokens onto the previous word and enforce monotonic timing
    words = []
    for tok in raw_tokens:
        if words and re.fullmatch(r"[.,!?;:—–\-'\"]+", tok["text"]):
            words[-1]["text"] += tok["text"]
            words[-1]["end_ms"] = max(words[-1]["end_ms"], tok["end_ms"])
            continue
        start_ms = tok["start_ms"]
        end_ms = max(start_ms + 40, tok["end_ms"])
        if words and start_ms < words[-1]["start_ms"]:
            start_ms = words[-1]["end_ms"]
            end_ms = max(start_ms + 40, end_ms)
        words.append({
            "i": len(words),
            "start_ms": start_ms,
            "end_ms": min(duration_ms, end_ms),
            "text": tok["text"],
        })

    # Group into sentences (punctuation boundary or long pause >= 650ms)
    sentences = []
    cur = []
    for idx, w in enumerate(words):
        if cur:
            gap = w["start_ms"] - cur[-1]["end_ms"]
            if gap >= 650 or re.search(r"[.!?]$", cur[-1]["text"]):
                sentences.append({
                    "id": len(sentences),
                    "start_ms": cur[0]["start_ms"],
                    "end_ms": cur[-1]["end_ms"],
                    "text": " ".join(x["text"] for x in cur),
                    "word_start_i": cur[0]["i"],
                    "word_end_i": cur[-1]["i"],
                })
                cur = []
        cur.append(w)
    if cur:
        sentences.append({
            "id": len(sentences),
            "start_ms": cur[0]["start_ms"],
            "end_ms": cur[-1]["end_ms"],
            "text": " ".join(x["text"] for x in cur),
            "word_start_i": cur[0]["i"],
            "word_end_i": cur[-1]["i"],
        })

    # Detect natural breath / silence pockets for Score Drops & Cuts
    pauses = []
    for idx in range(len(words) - 1):
        gap = words[idx + 1]["start_ms"] - words[idx]["end_ms"]
        if gap >= pause_threshold_ms:
            pauses.append({
                "start_ms": words[idx]["end_ms"],
                "end_ms": words[idx + 1]["start_ms"],
                "duration_ms": gap,
                "after_word": words[idx]["text"],
                "before_word": words[idx + 1]["text"],
            })

    result = {
        "source_media": str(input_media.resolve()),
        "duration_ms": duration_ms,
        "word_count": len(words),
        "sentence_count": len(sentences),
        "pause_count": len(pauses),
        "pauses": pauses,
        "sentences": sentences,
        "words": words,
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    # Optional crisp editorial .srt (max 8 words or 44 chars per cue)
    if out_srt is not None:
        out_srt.parent.mkdir(parents=True, exist_ok=True)
        cues = []
        buf = []
        for w in words:
            buf.append(w)
            joined = " ".join(x["text"] for x in buf)
            is_end_punct = bool(re.search(r"[.!?]$", w["text"]))
            if len(buf) >= 7 or len(joined) >= 42 or is_end_punct:
                cues.append((buf[0]["start_ms"], buf[-1]["end_ms"], joined))
                buf = []
        if buf:
            cues.append((buf[0]["start_ms"], buf[-1]["end_ms"], " ".join(x["text"] for x in buf)))

        srt_lines = []
        for ci, (s_ms, e_ms, text) in enumerate(cues, start=1):
            srt_lines.append(f"{ci}\n{format_srt_ts(s_ms)} --> {format_srt_ts(e_ms)}\n{text}\n")
        out_srt.write_text("\n".join(srt_lines), encoding="utf-8")

    return result


def main():
    parser = argparse.ArgumentParser(description="Extract word-level timestamps & natural pauses via FFmpeg 9 Whisper.")
    parser.add_argument("--input", required=True, help="Input audio/video file")
    parser.add_argument("--out", required=True, help="Output words.json path")
    parser.add_argument("--srt", default=None, help="Optional clean editorial .srt output path")
    parser.add_argument("--model", default="ggml-base.bin", help="Whisper ggml model filename")
    parser.add_argument("--language", default="en", help="Language code (default: en)")
    parser.add_argument("--pause-ms", type=int, default=320, help="Min gap (ms) to log as natural pause")
    args = parser.parse_args()

    res = extract_words(
        input_media=Path(args.input),
        out_json=Path(args.out),
        out_srt=Path(args.srt) if args.srt else None,
        model_name=args.model,
        language=args.language,
        pause_threshold_ms=args.pause_ms,
    )
    print(
        f"WORDS_OK: {res['word_count']} words, {res['sentence_count']} sentences, "
        f"{res['pause_count']} pauses ({res['duration_ms']/1000:.2f}s) -> {args.out}"
    )


if __name__ == "__main__":
    main()
