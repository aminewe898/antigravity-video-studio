#!/usr/bin/env python3
"""
Generates high-resolution (2048x2048) pierced Moroccan/Islamic arabesque & geometric
star-lattice alpha + relief height masks for Blender 5 hero metalwork.
White (255) = solid hammered/carved metal; Black (0) = pierced open cutout.
"""

import argparse
import math
import os
from PIL import Image, ImageDraw, ImageFilter


def draw_star_polygon(draw, cx, cy, r_outer, r_inner, points, fill, outline=None, width=1):
    pts = []
    for i in range(points * 2):
        ang = -math.pi / 2 + i * math.pi / points
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(pts, fill=fill, outline=outline)


def draw_ogee_arch_cutout(draw, cx, cy, w, h, fill=0):
    """Draw a classic Moorish/Moroccan pointed ogee arch cutout."""
    pts = []
    steps = 48
    # Left curve bottom -> pointed apex
    for i in range(steps + 1):
        t = i / steps
        # S-curve ogee profile
        x_off = (w * 0.5) * (1.0 - (t ** 1.35) + 0.16 * math.sin(t * math.pi * 2.0) * (1.0 - t))
        y = cy + h * 0.5 - t * h
        pts.append((cx - max(0.0, x_off), y))
    # Right curve apex -> bottom
    for i in range(steps, -1, -1):
        t = i / steps
        x_off = (w * 0.5) * (1.0 - (t ** 1.35) + 0.16 * math.sin(t * math.pi * 2.0) * (1.0 - t))
        y = cy + h * 0.5 - t * h
        pts.append((cx + max(0.0, x_off), y))
    draw.polygon(pts, fill=fill)


def generate_moroccan_panel_mask(out_alpha: str, out_height: str, size: int = 2048):
    """
    Create a single rich lantern-panel UV texture (tiled horizontally across facets):
    - Top band (dome): dense 8-fold Islamic geometric star & petal cutouts
    - Middle band (main body): tall Moorish ogee arch window framed by intricate filigree lace
    - Bottom band (base): pierced floral/star filigree band
    """
    img = Image.new("L", (size, size), 255)  # Solid brass everywhere by default
    draw = ImageDraw.Draw(img)

    # Solid structural horizontal trim bands (keeps the silhouette razor-clean)
    # UV v=0 is bottom, v=1 is top -> in PIL y=0 is top, y=size is bottom.
    # 1. TOP DOME FILIGREE (y: 0.08 .. 0.34)
    dome_y0, dome_y1 = int(size * 0.07), int(size * 0.34)
    rows = 3
    cols = 6
    cell_w = size / cols
    cell_h = (dome_y1 - dome_y0) / rows
    for r in range(rows):
        for c in range(cols):
            cx = (c + 0.5 + (0.5 if r % 2 == 1 else 0.0)) * cell_w
            cx = cx % size
            cy = dome_y0 + (r + 0.5) * cell_h
            # 8-point star cutout
            draw_star_polygon(draw, cx, cy, cell_w * 0.34, cell_w * 0.17, 8, fill=0)
            # Small diamond & teardrop accents around each star
            for k in range(8):
                ang = k * math.pi / 4.0 + math.pi / 8.0
                dx = cx + math.cos(ang) * cell_w * 0.42
                dy = cy + math.sin(ang) * cell_h * 0.40
                rr = cell_w * 0.075
                draw.ellipse((dx - rr, dy - rr, dx + rr, dy + rr), fill=0)
            # Tiny inner solid brass boss inside larger stars
            if r == 1:
                rb = cell_w * 0.09
                draw.ellipse((cx - rb, cy - rb, cx + rb, cy + rb), fill=255)

    # 2. MAIN BODY FACETS (y: 0.38 .. 0.78) — 4 repeating tall Moorish ogee arch panels across UV U
    body_y0, body_y1 = int(size * 0.39), int(size * 0.78)
    body_h = body_y1 - body_y0
    body_cy = (body_y0 + body_y1) * 0.5
    n_panels = 4
    pw = size / n_panels
    for p in range(n_panels):
        pcx = (p + 0.5) * pw
        # Outer gothic/Moorish lace border cutouts around the arch
        for s_idx in range(7):
            sy = body_y0 + (s_idx + 0.5) * (body_h / 7.0)
            for side in (-1, 1):
                sx = pcx + side * pw * 0.37
                draw_star_polygon(draw, sx, sy, pw * 0.075, pw * 0.036, 6, fill=0)
        # Upper spandrel arabesque stars above the arch shoulder
        for side in (-1, 1):
            draw_star_polygon(draw, pcx + side * pw * 0.25, body_y0 + body_h * 0.14, pw * 0.11, pw * 0.052, 8, fill=0)
            draw.ellipse(
                (pcx + side * pw * 0.25 - pw * 0.035, body_y0 + body_h * 0.14 - pw * 0.035,
                 pcx + side * pw * 0.25 + pw * 0.035, body_y0 + body_h * 0.14 + pw * 0.035),
                fill=255,
            )
        # Central pierced Moorish ogee window (leaving ornate lattice tracery inside!)
        draw_ogee_arch_cutout(draw, pcx, body_cy + body_h * 0.03, pw * 0.56, body_h * 0.74, fill=0)
        # Sculpted inner brass tracery ribs inside the ogee arch (like Image 1 & 2!)
        draw_ogee_arch_cutout(draw, pcx, body_cy + body_h * 0.06, pw * 0.44, body_h * 0.56, fill=255)
        draw_ogee_arch_cutout(draw, pcx, body_cy + body_h * 0.07, pw * 0.36, body_h * 0.46, fill=0)
        # Vertical mullion + rosette finial inside the arch
        draw.rectangle((pcx - pw * 0.022, body_cy - body_h * 0.12, pcx + pw * 0.022, body_y1 - body_h * 0.04), fill=255)
        draw.ellipse((pcx - pw * 0.11, body_cy - body_h * 0.18, pcx + pw * 0.11, body_cy - body_h * 0.18 + pw * 0.22), fill=255)
        draw_star_polygon(draw, pcx, body_cy - body_h * 0.18 + pw * 0.11, pw * 0.075, pw * 0.038, 8, fill=0)

    # 3. LOWER BASE FILIGREE BAND (y: 0.82 .. 0.94)
    base_y0, base_y1 = int(size * 0.82), int(size * 0.94)
    base_cy = (base_y0 + base_y1) * 0.5
    b_cols = 8
    bw = size / b_cols
    for c in range(b_cols):
        cx = (c + 0.5) * bw
        draw_star_polygon(draw, cx, base_cy, bw * 0.36, bw * 0.17, 8, fill=0)
        rb = bw * 0.09
        draw.ellipse((cx - rb, base_cy - rb, cx + rb, base_cy + rb), fill=255)
        # Tiny flanking petals
        for side in (-1, 1):
            px = cx + side * bw * 0.44
            draw.ellipse((px - bw * 0.06, base_cy - bw * 0.12, px + bw * 0.06, base_cy + bw * 0.12), fill=0)

    # Save razor-sharp alpha mask
    os.makedirs(os.path.dirname(os.path.abspath(out_alpha)), exist_ok=True)
    img.save(out_alpha)

    # Create beveled relief height map (slight blur gives realistic beveled metal edges in bump!)
    height = img.filter(ImageFilter.GaussianBlur(radius=3.5))
    height.save(out_height)
    print(f"[filigree] Saved {out_alpha} & {out_height} ({size}x{size})")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--alpha", required=True)
    p.add_argument("--height", required=True)
    p.add_argument("--size", type=int, default=2048)
    args = p.parse_args()
    generate_moroccan_panel_mask(args.alpha, args.height, args.size)
