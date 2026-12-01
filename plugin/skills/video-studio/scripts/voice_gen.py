#!/usr/bin/env python3
"""
Video Studio v3.0 — Free, Zero-API-Key Neural Voiceover Generator (`edge-tts`)
Generates natural human-paced narration MP3 + exact word-level `words.json` + `.srt`
directly from Microsoft Edge Neural TTS WordBoundary events (no local Kokoro/Piper, $0 cost).
"""

import argparse
import asyncio
import json
import re
import subprocess
from pathlib import Path

import edge_tts

VOICE_PRESETS = {
    "doc_male": ("en-US-AndrewMultilingualNeural", "-4%", "-2Hz"),
    "doc_british": ("en-GB-RyanNeural", "-5%", "-2Hz"),
    "tech_male": ("en-US-BrianMultilingualNeural", "+0%", "+0Hz"),
    "tech_female": ("en-US-EmmaMultilingualNeural", "+0%", "+0Hz"),
    "energetic": ("en-US-GuyNeural", "+6%", "+2Hz"),
    "warm_female": ("en-US-AvaMultilingualNeural", "-2%", "+0Hz"),
}


def ms_to_srt(ms: int) -> str:
    h = ms // 3_600_000
    m = (ms % 3_600_000) // 60_000
    s = (ms % 60_000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


async def synth_async(
    text: str,
    out_mp3: Path,
    voice: str,
    rate: str,
    pitch: str,
) -> tuple[list[dict], list[dict]]:
    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    words: list[dict] = []
    sentences: list[dict] = []
    out_mp3.parent.mkdir(parents=True, exist_ok=True)

    with open(out_mp3, "wb") as f:
        async for chunk in communicate.stream():
            ctype = chunk["type"]
            if ctype == "audio":
                f.write(chunk["data"])
            elif ctype == "WordBoundary":
                start_ms = int(chunk["offset"] / 10_000)
                dur_ms = int(chunk["duration"] / 10_000)
                words.append({
                    "word": chunk["text"],
                    "start_ms": start_ms,
                    "end_ms": start_ms + dur_ms,
                })
            elif ctype == "SentenceBoundary":
                start_ms = int(chunk["offset"] / 10_000)
                dur_ms = int(chunk["duration"] / 10_000)
                sentences.append({
                    "id": len(sentences),
                    "start_ms": start_ms,
                    "end_ms": start_ms + dur_ms,
                    "text": chunk["text"],
                })
    return words, sentences


def build_sentences_from_words(text: str, words: list[dict]) -> list[dict]:
    """Fallback sentence grouping if Edge only emits WordBoundary events."""
    if not words:
        return []
    sents = []
    cur_words = []
    for w in words:
        cur_words.append(w)
        if re.search(r"[.!?]$", w["word"].strip()):
            sents.append({
                "id": len(sents),
                "start_ms": cur_words[0]["start_ms"],
                "end_ms": cur_words[-1]["end_ms"],
                "text": " ".join(x["word"] for x in cur_words),
            })
            cur_words = []
    if cur_words:
        sents.append({
            "id": len(sents),
            "start_ms": cur_words[0]["start_ms"],
            "end_ms": cur_words[-1]["end_ms"],
            "text": " ".join(x["word"] for x in cur_words),
        })
    return sents


def write_srt(words: list[dict], srt_path: Path, max_words: int = 7):
    lines = []
    idx = 1
    for i in range(0, len(words), max_words):
        chunk = words[i : i + max_words]
        if not chunk:
            continue
        lines.append(str(idx))
        lines.append(f"{ms_to_srt(chunk[0]['start_ms'])} --> {ms_to_srt(chunk[-1]['end_ms'])}")
        lines.append(" ".join(w["word"] for w in chunk))
        lines.append("")
        idx += 1
    srt_path.write_text("\n".join(lines), encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description="Free neural TTS voiceover + exact word timestamps")
    p.add_argument("--text", help="Direct narration text")
    p.add_argument("--text-file", help="Path to UTF-8 script text file")
    p.add_argument("--preset", choices=list(VOICE_PRESETS.keys()), default="tech_male")
    p.add_argument("--voice", help="Explicit Edge neural voice name (overrides preset)")
    p.add_argument("--rate", help="Rate adjustment e.g. -4%% or +5%%")
    p.add_argument("--pitch", help="Pitch adjustment e.g. -2Hz or +2Hz")
    p.add_argument("--out", required=True, help="Output MP3 path")
    p.add_argument("--words-out", help="Output words.json path (default: alongside MP3)")
    p.add_argument("--srt-out", help="Output .srt path (default: alongside MP3)")
    args = p.parse_args()

    if args.text_file:
        text = Path(args.text_file).read_text(encoding="utf-8").strip()
    elif args.text:
        text = args.text.strip()
    else:
        raise SystemExit("Provide --text or --text-file")

    v_name, v_rate, v_pitch = VOICE_PRESETS[args.preset]
    voice = args.voice or v_name
    rate = args.rate or v_rate
    pitch = args.pitch or v_pitch

    out_mp3 = Path(args.out)
    words, sentences = asyncio.run(synth_async(text, out_mp3, voice, rate, pitch))
    if not sentences:
        sentences = build_sentences_from_words(text, words)

    # Probe exact duration via ffprobe
    dur_res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(out_mp3)],
        capture_output=True, text=True, check=True,
    )
    dur_ms = int(round(float(dur_res.stdout.strip()) * 1000))

    words_path = Path(args.words_out) if args.words_out else out_mp3.with_name("words.json")
    srt_path = Path(args.srt_out) if args.srt_out else out_mp3.with_suffix(".srt")

    payload = {
        "source_media": str(out_mp3),
        "voice": voice,
        "duration_ms": dur_ms,
        "word_count": len(words),
        "sentence_count": len(sentences),
        "sentences": sentences,
        "words": words,
    }
    words_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_srt(words, srt_path)
    print(f"VOICE_OK ({voice}): {dur_ms/1000:.2f}s, {len(words)} words -> {out_mp3}")


if __name__ == "__main__":
    main()
