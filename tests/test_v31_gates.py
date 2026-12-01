"""
Video Studio v3.1 — Mechanical Gate Unit Tests (pytest)
Covers:
  1. beat_cache.beat_hash invalidation on visual_intent, spoken_line, creative_bible
  2. style_system.py schema validation, adaptive series continuity, and AST TSX linting
  3. qa_audit.py v3.1 per-beat luma monotony + accent-% pixel enforcement with waivers
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SCRIPTS = Path(r"C:\Users\amine\.gemini\config\plugins\video-studio\skills\video-studio\scripts")
PACKS = Path(r"C:\Users\amine\.gemini\config\plugins\video-studio\skills\video-studio\references\packs")
sys.path.insert(0, str(SCRIPTS))

import beat_cache
import qa_audit
import style_system


def test_beat_hash_invalidates_on_art_direction_and_copy():
    base = {
        "beat_id": "B01",
        "start_ms": 0,
        "end_ms": 3000,
        "medium": "remotion",
        "visual_intent": "dark product close-up",
        "emotion": "calm",
        "spoken_line": "Hello world.",
        "trigger_word_ms": 200,
    }
    bible_a = {"palette": "kodak_archive"}
    bible_b = {"palette": "render_lab_specimen"}

    h0 = beat_cache.beat_hash(base, bible_a)
    assert h0 != beat_cache.beat_hash({**base, "visual_intent": "warm paper specimen"}, bible_a)
    assert h0 != beat_cache.beat_hash({**base, "spoken_line": "Different line."}, bible_a)
    assert h0 != beat_cache.beat_hash({**base, "trigger_word_ms": 450}, bible_a)
    assert h0 != beat_cache.beat_hash(base, bible_b)


def test_adaptive_style_reuse_allows_series_continuity(tmp_path):
    mem_file = tmp_path / "creative_memory.json"
    mem_file.write_text(json.dumps([{"project": "ep1", "palette": "render_lab_specimen"}]), encoding="utf-8")

    spec_unrelated = {"pack_id": "render_lab_specimen"}
    spec_series = {"pack_id": "render_lab_specimen", "series_id": "doc-series-01"}

    assert style_system.check_unjustified_reuse(spec_unrelated, mem_file) is not None
    assert style_system.check_unjustified_reuse(spec_series, mem_file) is None


def test_ast_tsx_linter_catches_banned_color_font_and_component(tmp_path):
    style_path = PACKS / "render_lab_specimen.json"
    bad_tsx = tmp_path / "BadComp.tsx"
    bad_tsx.write_text(
        """
        import React from 'react';
        export const BadComp = () => (
          <SpatialStage durationFrames={30}>
            <div style={{ color: '#00E5FF', backgroundColor: 'rgba(0,0,0,0.5)', fontFamily: 'Segoe UI' }}>
              Hi
            </div>
          </SpatialStage>
        );
        """,
        encoding="utf-8",
    )
    code, rep = style_system.run_ast_lint(style_path, bad_tsx)
    assert code == 1
    rules = {v["rule"] for v in rep["violations"]}
    assert "BANNED_COMPONENT" in rules
    assert "OFF_TOKEN_HEX" in rules
    assert "OFF_TOKEN_FUNC_COLOR" in rules
    assert "BANNED_FONT" in rules

    good_tsx = tmp_path / "GoodComp.tsx"
    good_tsx.write_text(
        """
        import React from 'react';
        import { PALETTE, TYPOGRAPHY } from './style';
        export const GoodComp = () => (
          <div style={{ color: PALETTE.ink, backgroundColor: PALETTE.paper, fontFamily: TYPOGRAPHY.display }}>
            Clean
          </div>
        );
        """,
        encoding="utf-8",
    )
    code2, rep2 = style_system.run_ast_lint(style_path, good_tsx)
    assert code2 == 0
    assert rep2["violation_count"] == 0


def test_qa_pixel_metrics_detect_monotony_and_respect_waivers(tmp_path):
    # Create a 6-second synthetic dark video with a 20% orange box in the center
    frames_dir = tmp_path / "f"
    frames_dir.mkdir()
    img = np.full((180, 320, 3), (10, 10, 10), dtype=np.uint8)
    img[45:135, 80:240] = (230, 90, 47)  # #E65A2F covers 25% of frame
    p_img = tmp_path / "frame.png"
    Image.fromarray(img).save(p_img)
    vid = tmp_path / "test_dark_orange.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", "6", "-i", str(p_img), "-r", "10", "-pix_fmt", "yuv420p", str(vid)],
        check=True,
    )

    # Without waiver -> accent_violations fires (>3%)
    spec_no_waiver = {"accent_hex": "#E65A2F", "accent_max_pct": 3.0, "embedded_media_waivers": []}
    m1 = qa_audit.analyze_variety_and_accent(vid, 6.0, [2.0, 4.0], spec_no_waiver)
    assert m1["monotony_issue"] is not None
    assert len(m1["accent_violations"]) >= 1

    # With waiver covering [0.24, 0.24, 0.52, 0.52] -> 0 accent violations
    spec_waived = {
        "accent_hex": "#E65A2F",
        "accent_max_pct": 3.0,
        "embedded_media_waivers": [{"start_sec": 0.0, "end_sec": 6.0, "region_norm": [0.24, 0.24, 0.52, 0.52]}],
    }
    m2 = qa_audit.analyze_variety_and_accent(vid, 6.0, [2.0, 4.0], spec_waived)
    assert len(m2["accent_violations"]) == 0
