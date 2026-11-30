#!/usr/bin/env python3
"""
TITANIUM (Flagship Phone Commercial) — Built with Video Studio v2:
  - Real 128K-face Natural Titanium iPhone 15 Pro Max GLB (Sketchfab CC-BY)
  - Warm Architectural Concrete / Golden-Hour Gallery lighting (distinct from AETHER 01)
  - Distinct Cinematography Archetypes (ZERO repeated AETHER 01 moves):
      Shot 1 (f1..115)   : Archetype 4 — `add_light_sweep_tableau` (locked silhouette + sweeping golden sunbeam)
      Shot 2 (f116..235) : Archetype 6 — `add_pendulum_parallax` (low-angle sweeping parallax around triple lenses)
      Shot 3 (f236..360) : Archetype 2 — `add_dolly_zoom_vertigo` -> Hero Architectural Reveal (subtle focal warp)
  - `cycles_crisp` (720p @ 48 OptiX samples + RGB_ALBEDO_NORMAL) -> pair with `upscale_gpu.py` (Vulkan FSRCNNX)
"""

import argparse
import math
import subprocess
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "plugin" / "skills" / "video-studio" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import blender_assets as ba
import cinema_camera as cc

# Download the model first (see CREDITS.md), or set PHONE_GLB_PATH to your copy.
GLB_PATH = Path(
    os.environ.get("PHONE_GLB_PATH")
    or Path(__file__).resolve().parent / "assets" / "98895eae0d5c421dbc7fc834a61b947a.glb"
)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_and_normalize_phone(target_height: float = 0.160):
    """Import Sketchfab GLB, normalize to 160mm tall upright, centered at PHONE_ROOT."""
    bpy.ops.import_scene.gltf(filepath=str(GLB_PATH))
    imported = [o for o in bpy.context.scene.objects if o.parent is None]

    root = bpy.data.objects.new("PHONE_ROOT", None)
    bpy.context.collection.objects.link(root)

    for obj in imported:
        obj.parent = root

    bpy.context.view_layer.update()
    bounds = cc.get_hierarchy_bounds(root)
    sz = bounds["size"]
    print(f"[phone_import] Raw GLB size: ({sz.x:.4f}, {sz.y:.4f}, {sz.z:.4f})")

    # If the model came in lying flat (Y or X longest instead of Z), stand it upright
    if sz.y > sz.z and sz.y >= sz.x:
        root.rotation_euler = (math.radians(90), 0.0, 0.0)
        bpy.context.view_layer.update()
        bounds = cc.get_hierarchy_bounds(root)
        sz = bounds["size"]

    longest = max(sz.x, sz.y, sz.z, 0.0001)
    scale_factor = target_height / longest
    root.scale = (scale_factor, scale_factor, scale_factor)
    bpy.context.view_layer.update()

    # Re-center so bottom of phone rests cleanly at z = 0.018m (subtle floating architectural poise)
    bounds = cc.get_hierarchy_bounds(root)
    center = bounds["center"]
    min_z = center.z - bounds["size"].z * 0.5
    root.location = (-center.x, -center.y, 0.022 - min_z)
    bpy.context.view_layer.update()

    # Disable motion blur on dense static-interior meshes if needed, keep clean shading
    for o in root.children_recursive:
        if o.type == "MESH":
            o.cycles.use_motion_blur = True

    final_b = cc.get_hierarchy_bounds(root)
    print(f"[phone_import] Normalized size: ({final_b['size'].x:.4f}, {final_b['size'].y:.4f}, {final_b['size'].z:.4f}), center={final_b['center']}")
    return root


def make_warm_travertine_material(name="WarmTravertine"):
    """Warm honed architectural limestone/concrete gallery material (matte, tactile, zero sterile black)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.78
    bsdf.inputs["Specular IOR Level"].default_value = 0.12

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (4.0, 4.0, 4.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.048, 0.042, 0.036, 1.0)  # warm charcoal-limestone shadow
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.095, 0.084, 0.072, 1.0)  # honed warm travertine

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.002

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_architectural_gallery(scene):
    """Warm golden-hour concrete/travertine architectural gallery."""
    world = bpy.data.worlds.new("WarmGalleryWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.015, 0.013, 0.011, 1.0)
        bg.inputs["Strength"].default_value = 0.14

    mat_stone = make_warm_travertine_material()

    # Architectural floor plinth
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.05))
    floor = bpy.context.active_object
    floor.name = "TravertinePlinth"
    floor.scale = (2.8, 2.8, 0.10)
    floor.data.materials.append(mat_stone)
    floor.cycles.use_motion_blur = False

    # Distant matte warm concrete cyclorama wall for rich bokeh depth
    bpy.ops.mesh.primitive_plane_add(size=4.0, location=(0.0, 0.85, 0.9), rotation=(math.radians(90), 0.0, 0.0))
    wall = bpy.context.active_object
    wall.name = "TravertineBackWall"
    wall.data.materials.append(mat_stone)
    wall.cycles.use_motion_blur = False

    # 1. Sweeping Golden-Hour Key Spotlight (animated in Shot 1!)
    bpy.ops.object.light_add(type="SPOT", location=(-0.55, -0.35, 0.52))
    key = bpy.context.active_object
    key.name = "GoldenHourKey"
    key.data.energy = 38.0
    key.data.spot_size = math.radians(46)
    key.data.spot_blend = 0.82
    key.data.shadow_soft_size = 0.12
    key.data.color = (1.0, 0.86, 0.70)
    key.rotation_euler = (Vector((0.0, 0.0, 0.10)) - key.location).to_track_quat("-Z", "Y").to_euler()

    # 2. Cool-Neutral Sky Rim (carves Natural Titanium brushed chamfer cleanly!)
    bpy.ops.object.light_add(type="SPOT", location=(0.52, 0.42, 0.36))
    rim = bpy.context.active_object
    rim.name = "TitaniumEdgeRim"
    rim.data.energy = 32.0
    rim.data.spot_size = math.radians(44)
    rim.data.spot_blend = 0.85
    rim.data.shadow_soft_size = 0.10
    rim.data.color = (0.94, 0.96, 1.0)
    rim.rotation_euler = (Vector((0.0, 0.0, 0.10)) - rim.location).to_track_quat("-Z", "Y").to_euler()

    # 3. Soft Warm Fill (keeps dark glass & matte ceramic readable without flattening)
    bpy.ops.object.light_add(type="AREA", location=(-0.38, -0.68, 0.22))
    fill = bpy.context.active_object
    fill.name = "WarmGalleryFill"
    fill.data.size = 0.48
    fill.data.energy = 5.0
    fill.data.color = (1.0, 0.92, 0.82)
    fill.rotation_euler = (Vector((0.0, 0.0, 0.10)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    return key, rim


def animate_phone_commercial(scene, root, key_light):
    """
    12s Flagship Phone Commercial (360f @ 30fps) using 3 DISTINCT Cinematography Archetypes:
      Shot 1 (f1..115)   : Archetype 4 (`add_light_sweep_tableau`) — Locked sculptural profile while golden sunbeam sweeps!
      Shot 2 (f116..235) : Archetype 6 (`add_pendulum_parallax`)   — Low-angle lateral glide across triple-lens & titanium edge!
      Shot 3 (f236..360) : Archetype 2 (`add_dolly_zoom_vertigo`)  — Subtle Hitchcock focal push-pull into Hero Architectural Reveal!
    """
    scene.frame_start = 1
    scene.frame_end = 360

    # Gentle sculptural phone rotation across the 3 acts (shows back triple-lenses -> side titanium -> 3/4 hero!)
    base_z = root.location.z
    for f, rot_z_deg, z_off in [
        (1, 155.0, 0.0),      # Shot 1: dramatic 3/4 back catching sweeping golden-hour sunbeam
        (115, 170.0, 0.004),
        (116, -22.0, 0.005),  # Shot 2: smooth front OLED display -> titanium edge -> back lens sweep!
        (235, 145.0, 0.009),
        (236, 198.0, 0.008),  # Shot 3: iconic dual-phone hero poise balanced right for left negative space
        (360, 174.0, 0.005),
    ]:
        root.location = (root.location.x, root.location.y, base_z + z_off)
        root.rotation_euler = (root.rotation_euler.x, root.rotation_euler.y, math.radians(rot_z_deg))
        root.keyframe_insert(data_path="location", frame=f)
        root.keyframe_insert(data_path="rotation_euler", frame=f)
    # Mark hard rotation snaps CONSTANT on cut boundaries (115 & 235)
    for cut_f in (115, 235):
        if root.animation_data and root.animation_data.action:
            for fc in cc._iter_action_fcurves(root.animation_data.action):
                for kp in fc.keyframe_points:
                    if int(round(kp.co.x)) == cut_f:
                        kp.interpolation = "CONSTANT"

    rig = cc.create_cinema_rig(scene, lens=60.0, fstop=2.8)
    cc.enable_cinema_shutter(scene, shutter=0.45)

    # Shot 1 (1..115): Archetype 4 — Locked Camera + Golden-Hour Light Sweep Tableau
    cc.add_light_sweep_tableau(
        rig, subject=root, light_obj=key_light,
        start_frame=1, end_frame=115,
        azimuth_deg=-22.0, elevation_deg=8.0,
        lens=65.0, fill_ratio=0.58,
        light_az_start=-85.0, light_az_end=45.0,
        light_radius=0.68, light_height=0.42,
    )
    cc.mark_cut_boundary(rig, 115)

    # Shot 2 (116..235): Archetype 6 — Low-Angle Pendulum Parallax Glide
    cc.add_pendulum_parallax(
        rig, subject=root,
        start_frame=116, end_frame=235,
        az_start=-34.0, az_end=32.0,
        elevation_deg=14.0, lens=58.0, fill_ratio=0.62,
    )
    cc.mark_cut_boundary(rig, 235)

    # Shot 3 (236..360): Archetype 2 — Subtle Hitchcock Dolly-Zoom Hero Reveal (phone framed right!)
    center = cc.get_hierarchy_bounds(root)["center"]
    aim_hero = center + Vector((-0.055, 0.0, 0.0))
    span = 360 - 236
    for f in range(236, 361):
        u = (f - 236) / span
        t = u * u * (3.0 - 2.0 * u)
        lens = 78.0 - 32.0 * t  # 78mm -> 46mm subtle architectural perspective bloom!
        dist = cc.compute_framing_distance(root, lens=lens, fill_ratio=0.56, aspect=16.0 / 9.0)
        pos = cc.orbit_position(aim_hero, dist, -14.0 - 8.0 * t, 12.0 + 4.0 * t)
        rig["cam"].location = pos
        rig["cam"].keyframe_insert(data_path="location", frame=f)
        rig["aim"].location = aim_hero
        rig["aim"].keyframe_insert(data_path="location", frame=f)
        rig["focus"].location = center
        rig["focus"].keyframe_insert(data_path="location", frame=f)
        rig["data"].lens = lens
        rig["data"].keyframe_insert(data_path="lens", frame=f)

    return rig


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["styleframe", "render"], default="styleframe")
    p.add_argument("--out", required=True)
    args = p.parse_args(argv)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    clear_scene()
    scene = bpy.context.scene
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.fps = 30

    root = import_and_normalize_phone(target_height=0.160)
    key_light, _ = build_architectural_gallery(scene)
    animate_phone_commercial(scene, root, key_light)

    if args.mode == "styleframe":
        ba.configure_render_preset(scene, preset="cycles_crisp")
        ba.setup_cinematic_compositor(scene, glare_threshold=1.55)
        cc.render_all_shots_stylesheet(
            scene,
            shot_frames=[30, 95, 175, 310],
            out_png=str(out_dir / "style_all_shots.png"),
            scale_pct=50,
        )
    else:
        ba.configure_render_preset(scene, preset="cycles_crisp")
        scene.render.use_persistent_data = True
        ba.setup_cinematic_compositor(scene, glare_threshold=1.55)
        frames_dir = out_dir / "frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(frames_dir / "frame_")
        t0 = time.time()
        bpy.ops.render.render(animation=True)
        elapsed = time.time() - t0
        raw_720 = out_dir / "phone_720p_48spp.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-v", "warning",
            "-framerate", "30",
            "-i", str(frames_dir / "frame_%04d.png"),
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "15", "-b:v", "0",
            "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
            "-movflags", "+faststart",
            str(raw_720),
        ], check=True)
        print(f"[PHONE_3D_OK] 360f cycles_crisp in {elapsed:.1f}s ({elapsed/360:.2f}s/f) -> {raw_720}")


if __name__ == "__main__":
    main()
