#!/usr/bin/env python3
"""
Video Studio v2 — Blender 5 Fern-Style Warm 3D Diorama Toolkit
Builds moody, tactile, warm tungsten-lit 3D physical spaces where real archival
photographs, props, and spatial typography sit physically in 3D space with real
shadows and shallow depth of field. Renders multiple camera cuts inside a SINGLE
Blender process with `use_persistent_data = True` (fast VRAM reuse, native fps).
"""

import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import blender_assets as ba
import cinema_camera as cc


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_warm_wood_material(name: str = "WarmWalnutDesk") -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.48
    bsdf.inputs["Specular IOR Level"].default_value = 0.35

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.5, 9.0, 1.5)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    noise.inputs["Distortion"].default_value = 1.4

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.045, 0.028, 0.018, 1.0)  # deep walnut espresso
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.115, 0.072, 0.044, 1.0)  # warm oiled walnut grain

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.004

    rough_ramp = nt.nodes.new("ShaderNodeMapRange")
    rough_ramp.inputs["From Min"].default_value = 0.2
    rough_ramp.inputs["From Max"].default_value = 0.8
    rough_ramp.inputs["To Min"].default_value = 0.36
    rough_ramp.inputs["To Max"].default_value = 0.62

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rough_ramp.inputs["Value"])
    nt.links.new(rough_ramp.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_matte_paper_material(name: str = "ArchivalMatPaper", rgba=(0.88, 0.83, 0.75, 1.0)) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.82
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    return mat


def build_warm_desk_diorama(scene: bpy.types.Scene):
    """Build a Fern-style moody warm tungsten archival drafting table."""
    # Warm dark espresso studio world (never sterile #000000)
    world = bpy.data.worlds.new("WarmStudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.018, 0.014, 0.011, 1.0)
        bg.inputs["Strength"].default_value = 0.45

    # Desk tabletop
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.04))
    desk = bpy.context.active_object
    desk.name = "WarmWalnutDesk"
    desk.scale = (6.0, 4.0, 0.08)
    desk.data.materials.append(make_warm_wood_material())
    desk.cycles.use_motion_blur = False

    # Subtle architectural dark plaster back wall for depth bokeh
    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0.0, 2.2, 1.8), rotation=(math.radians(90), 0.0, 0.0))
    wall = bpy.context.active_object
    wall.name = "WarmPlasterWall"
    wall_mat = make_matte_paper_material("WarmPlasterMat", rgba=(0.055, 0.046, 0.039, 1.0))
    wall.data.materials.append(wall_mat)
    wall.cycles.use_motion_blur = False

    # 1. Practical Warm Tungsten Desk Lamp (Key Spotlight — 2800K Amber Pool)
    bpy.ops.object.light_add(type="SPOT", location=(-0.95, -0.45, 1.45))
    key = bpy.context.active_object
    key.name = "TungstenDeskKey"
    key.data.energy = 165.0
    key.data.color = (1.0, 0.78, 0.54)
    key.data.spot_size = math.radians(52)
    key.data.spot_blend = 0.58
    key.data.shadow_soft_size = 0.14
    direction = Vector((0.0, 0.05, 0.0)) - key.location
    key.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    # 2. Soft Warm Edge Rim Light (separates paper & metallic edges)
    bpy.ops.object.light_add(type="AREA", location=(1.35, 0.85, 0.85))
    rim = bpy.context.active_object
    rim.name = "WarmBackRim"
    rim.data.energy = 42.0
    rim.data.color = (1.0, 0.86, 0.68)
    rim.data.size = 0.9
    direction_rim = Vector((0.0, 0.0, 0.02)) - rim.location
    rim.rotation_euler = direction_rim.to_track_quat("-Z", "Y").to_euler()

    # 3. Subtle Cool-Neutral Ambient Fill (preserves shadow richness without crushing)
    bpy.ops.object.light_add(type="AREA", location=(0.8, -1.6, 1.2))
    fill = bpy.context.active_object
    fill.name = "SoftFill"
    fill.data.energy = 14.0
    fill.data.color = (0.78, 0.82, 0.88)
    fill.data.size = 1.6
    direction_fill = Vector((0.0, 0.0, 0.0)) - fill.location
    fill.rotation_euler = direction_fill.to_track_quat("-Z", "Y").to_euler()

    return desk


def place_archival_print_3d(
    image_path: str,
    name: str = "ArchivalPrint",
    location=(0.0, 0.0, 0.004),
    rotation_deg=(0.0, 0.0, 0.0),
    width: float = 0.52,
    border: float = 0.032,
):
    """Mount a real photograph as a physical matte paper print with border & thickness."""
    img = bpy.data.images.load(str(Path(image_path).resolve()), check_existing=True)
    iw, ih = img.size[0], img.size[1]
    aspect = (ih / iw) if iw > 0 else 0.75
    height = width * aspect

    # Backing mat card (physical thickness -> casts crisp contact shadow on desk)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    card = bpy.context.active_object
    card.name = f"{name}_Mat"
    card.scale = (width + border * 2.0, height + border * 2.4, 0.005)
    card.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    card.data.materials.append(make_matte_paper_material(f"{name}_MatPaper"))
    card.cycles.use_motion_blur = False

    # Photo emulsion plane slightly proud of mat
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 0.0, 0.0032))
    photo = bpy.context.active_object
    photo.name = f"{name}_Photo"
    photo.scale = (width, height, 1.0)
    photo.parent = card
    # Undo parent scale inheritance cleanly by applying unscaled child dimensions
    photo.scale = (width / card.scale.x, height / card.scale.y, 1.0)
    photo.location = (0.0, 0.02, 0.56)

    mat = bpy.data.materials.new(name=f"{name}_PhotoMat")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Specular IOR Level"].default_value = 0.25

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    photo.data.materials.append(mat)
    photo.cycles.use_motion_blur = False
    return card


def place_spatial_title_3d(
    text: str,
    name: str = "SpatialTitle",
    location=(0.0, 0.35, 0.14),
    rotation_deg=(72.0, 0.0, 0.0),
    size: float = 0.14,
    color=(0.94, 0.89, 0.81, 1.0),
):
    """Fern-style physical 3D typography standing inside the lit diorama."""
    bpy.ops.object.text_add(location=location, rotation=tuple(math.radians(a) for a in rotation_deg))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.body = text
    obj.data.size = size
    obj.data.extrude = 0.008
    obj.data.bevel_depth = 0.0015
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"

    mat = bpy.data.materials.new(name=f"{name}_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = 0.32
    bsdf.inputs["Emission Color"].default_value = color
    bsdf.inputs["Emission Strength"].default_value = 0.12
    obj.data.materials.append(mat)
    obj.cycles.use_motion_blur = False
    return obj


def encode_png_sequence(frames_dir: Path, out_mp4: Path, fps: int):
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%04d.png"),
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "18", "-b:v", "0",
        "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def render_diorama_manifest(manifest_path: str, out_dir: str, preset: str = "cycles_turbo"):
    """
    Build the diorama ONCE in a single Blender process, keep GPU VRAM persistent,
    and render all requested camera cuts at native fps.
    """
    cfg = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    out_root = Path(out_dir)
    out_root.mkdir(parents=True, exist_ok=True)

    width = int(cfg.get("width", 1920))
    height = int(cfg.get("height", 1080))
    fps = int(cfg.get("fps", 30))

    clear_scene()
    scene = bpy.context.scene
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.fps = fps
    scene.render.image_settings.file_format = "PNG"

    ba.configure_render_preset(scene, preset=preset)
    scene.render.use_persistent_data = True
    ba.setup_cinematic_compositor(scene, glare_threshold=1.35)

    build_warm_desk_diorama(scene)

    # Place prints & 3D text from diorama_scenes
    for sc_def in cfg.get("scenes", []):
        for p in sc_def.get("prints", []):
            if Path(p["image"]).exists():
                place_archival_print_3d(
                    image_path=p["image"],
                    name=p.get("name", "Print"),
                    location=tuple(p.get("location", [0.0, 0.0, 0.004])),
                    rotation_deg=tuple(p.get("rotation_deg", [0.0, 0.0, 0.0])),
                    width=float(p.get("width", 0.52)),
                )
        for t in sc_def.get("titles", []):
            place_spatial_title_3d(
                text=t["text"],
                name=t.get("name", "Title3D"),
                location=tuple(t.get("location", [0.0, 0.38, 0.16])),
                rotation_deg=tuple(t.get("rotation_deg", [72.0, 0.0, 0.0])),
                size=float(t.get("size", 0.12)),
            )

    rig = cc.create_cinema_rig(scene, lens=50.0, fstop=2.2)
    cc.enable_cinema_shutter(scene, shutter=0.45)

    benchmarks = []
    for shot in cfg.get("shots", []):
        bid = shot["beat_id"]
        n_frames = int(shot.get("duration_frames", 90))
        sp = shot.get("shot_plan", {})
        cam_start = tuple(sp.get("cam_start", [0.0, -0.85, 0.58]))
        cam_end = tuple(sp.get("cam_end", [0.08, -0.62, 0.44]))
        tgt_start = tuple(sp.get("target_start", [0.0, 0.0, 0.02]))
        tgt_end = tuple(sp.get("target_end", [0.0, 0.02, 0.02]))
        lens = float(sp.get("lens", 52.0))
        fstop = float(sp.get("fstop", 2.0))

        rig["data"].lens = lens
        rig["data"].dof.aperture_fstop = fstop
        scene.frame_start = 1
        scene.frame_end = n_frames

        # Clear previous shot animation data cleanly
        for obj in (rig["cam"], rig["aim"], rig["focus"]):
            obj.animation_data_clear()

        cc.add_choreographed_shot(
            rig,
            start_frame=1,
            end_frame=n_frames,
            cam_start=cam_start,
            cam_end=cam_end,
            aim_start=tgt_start,
            aim_end=tgt_end,
            lens_start=lens,
            lens_end=lens,
            arc_height=float(sp.get("arc_height", 0.03)),
            arc_lateral=float(sp.get("arc_lateral", 0.04)),
            breathing=float(sp.get("breathing_amp", 0.004)),
        )

        frames_dir = out_root / f"frames_{bid}"
        frames_dir.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(frames_dir / "frame_")

        t0 = time.time()
        bpy.ops.render.render(animation=True)
        elapsed = time.time() - t0
        out_mp4 = out_root / f"{bid}.mp4"
        encode_png_sequence(frames_dir, out_mp4, fps)
        benchmarks.append({
            "beat_id": bid,
            "frames": n_frames,
            "elapsed_sec": round(elapsed, 2),
            "sec_per_frame": round(elapsed / max(1, n_frames), 3),
            "mp4": str(out_mp4),
        })
        print(f"[DIORAMA_OK] {bid}: {n_frames}f in {elapsed:.1f}s ({elapsed/max(1,n_frames):.2f}s/f) -> {out_mp4}")

    bench_path = out_root / "diorama_benchmarks.json"
    bench_path.write_text(json.dumps(benchmarks, indent=2), encoding="utf-8")


if __name__ == "__main__":
    # Invoked via: blender --background --factory-startup --python blender_diorama.py -- --manifest ... --out ...
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--preset", default="cycles_turbo")
    args = p.parse_args(argv)
    render_diorama_manifest(args.manifest, args.out, preset=args.preset)
