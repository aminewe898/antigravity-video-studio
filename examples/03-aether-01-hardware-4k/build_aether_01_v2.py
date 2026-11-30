#!/usr/bin/env python3
"""
AETHER 01 v2 (2099) — Remade with Full Video Studio v2 Architecture:
  - Math-locked framing (`compute_framing_distance` + `orbit_position`, zero too-close shots)
  - One-take Bolt Motion-Control `add_continuous_tour` spline (zero sudden cuts!)
  - Controlled dark minimalist Apple lighting (no blown-out glass glare)
  - `cycles_crisp` (720p @ 48 OptiX samples + RGB_ALBEDO_NORMAL) -> pair with `upscale_gpu.py` (Vulkan FSRCNNX + CAS)
  - Mandatory 4-pose `render_all_shots_stylesheet` verification before full render
"""

import argparse
import math
import subprocess
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPTS_DIR = Path(r"C:\Users\amine\.gemini\config\plugins\video-studio\skills\video-studio\scripts")
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import blender_assets as ba
import cinema_camera as cc


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_obsidian_titanium(name="ObsidianTitaniumV2"):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.042, 0.039, 0.037, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.96
    bsdf.inputs["Roughness"].default_value = 0.23
    bsdf.inputs["Anisotropic"].default_value = 0.50
    bsdf.inputs["Coat Weight"].default_value = 0.18
    bsdf.inputs["Coat Roughness"].default_value = 0.14

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (20.0, 20.0, 5.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.65

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.25
    rmap.inputs["From Max"].default_value = 0.75
    rmap.inputs["To Min"].default_value = 0.16
    rmap.inputs["To Max"].default_value = 0.30

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.025
    bump.inputs["Distance"].default_value = 0.001

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_warm_bronze_titanium(name="WarmBronzeRingV2"):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.64, 0.43, 0.25, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.18
    return mat


def make_sapphire_glass(name="SapphireLensV2"):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.90, 0.88, 0.86, 1.0)
    bsdf.inputs["Transmission Weight"].default_value = 0.96
    bsdf.inputs["IOR"].default_value = 1.76
    bsdf.inputs["Roughness"].default_value = 0.02
    bsdf.inputs["Coat Weight"].default_value = 0.25
    bsdf.inputs["Coat Roughness"].default_value = 0.02
    return mat


def make_photon_core_emission(name="PhotonCoreV2"):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.01, 0.005, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.10
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.46, 0.12, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 9.0
    return mat


def make_basalt_plinth(name="HonedBasaltV2"):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.0045, 0.0042, 0.0038, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.65
    bsdf.inputs["Specular IOR Level"].default_value = 0.08

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28.0
    noise.inputs["Detail"].default_value = 9.0
    noise.inputs["Roughness"].default_value = 0.68

    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.2
    rmap.inputs["From Max"].default_value = 0.8
    rmap.inputs["To Min"].default_value = 0.55
    rmap.inputs["To Max"].default_value = 0.78

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.002

    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_aether_01_device():
    root = bpy.data.objects.new("AETHER_ROOT", None)
    bpy.context.collection.objects.link(root)
    root.location = (0.0, 0.0, 0.019)

    mat_ti = make_obsidian_titanium()
    mat_bronze = make_warm_bronze_titanium()
    mat_glass = make_sapphire_glass()
    mat_core = make_photon_core_emission()

    mat_matte_black = bpy.data.materials.new("MatteOpticalBaffleV2")
    mat_matte_black.use_nodes = True
    b_bsdf = mat_matte_black.node_tree.nodes.get("Principled BSDF")
    b_bsdf.inputs["Base Color"].default_value = (0.006, 0.0055, 0.005, 1.0)
    b_bsdf.inputs["Roughness"].default_value = 0.90

    # 1. Main Machined Obsidian-Titanium Unibody Disc
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.145, depth=0.034, location=(0.0, 0.0, 0.0))
    body = bpy.context.active_object
    body.name = "Aether_Body"
    bev = body.modifiers.new("Chamfer", "BEVEL")
    bev.width = 0.0075
    bev.segments = 6
    bev.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth()
    body.data.materials.append(mat_ti)
    body.parent = root

    # 2. Outer Bronze Bezel & Equatorial Groove
    for name, rad, minor, z in [
        ("Aether_OuterBronzeBezel", 0.136, 0.0030, 0.0172),
        ("Aether_EquatorialRing", 0.1458, 0.0014, 0.0),
    ]:
        bpy.ops.mesh.primitive_torus_add(
            major_segments=128, minor_segments=32,
            major_radius=rad, minor_radius=minor,
            location=(0.0, 0.0, z),
        )
        obj = bpy.context.active_object
        obj.name = name
        bpy.ops.object.shade_smooth()
        obj.data.materials.append(mat_bronze)
        obj.parent = root

    # 3. Deep Optical Well Baffle
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.092, depth=0.012, location=(0.0, 0.0, 0.0125))
    well = bpy.context.active_object
    well.name = "Aether_OpticalWell"
    bpy.ops.object.shade_smooth()
    well.data.materials.append(mat_matte_black)
    well.parent = root

    # 4. Three Concentric Precision Lens Retaining Rings
    for idx, (rad, z_off, minor, mat) in enumerate([
        (0.092, 0.0185, 0.0036, mat_ti),
        (0.072, 0.0195, 0.0020, mat_bronze),
        (0.048, 0.0200, 0.0015, mat_ti),
    ]):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=112, minor_segments=28,
            major_radius=rad, minor_radius=minor,
            location=(0.0, 0.0, z_off),
        )
        r_obj = bpy.context.active_object
        r_obj.name = f"Aether_ApertureRing_{idx}"
        bpy.ops.object.shade_smooth()
        r_obj.data.materials.append(mat)
        r_obj.parent = root

    # 5. Warm Amber Photon Iris + Micro-Orb
    bpy.ops.mesh.primitive_torus_add(
        major_segments=96, minor_segments=24,
        major_radius=0.036, minor_radius=0.0022,
        location=(0.0, 0.0, 0.0192),
    )
    iris = bpy.context.active_object
    iris.name = "Aether_PhotonIris"
    bpy.ops.object.shade_smooth()
    iris.data.materials.append(mat_core)
    iris.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.013, location=(0.0, 0.0, 0.0175))
    orb = bpy.context.active_object
    orb.name = "Aether_PhotonOrb"
    orb.scale = (1.0, 1.0, 0.45)
    bpy.ops.object.shade_smooth()
    orb.data.materials.append(mat_core)
    orb.parent = root

    # 6. Domed Sapphire Crystal Lens Cover
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=0.089, location=(0.0, 0.0, 0.004))
    dome = bpy.context.active_object
    dome.name = "Aether_SapphireDome"
    dome.scale = (1.0, 1.0, 0.24)
    bpy.ops.object.shade_smooth()
    dome.data.materials.append(mat_glass)
    dome.parent = root

    # 7. 36 Flush Acoustic Pores
    for i in range(36):
        ang = (2.0 * math.pi * i) / 36.0
        r = 0.114
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16, radius=0.0022, depth=0.0008,
            location=(r * math.cos(ang), r * math.sin(ang), 0.0169),
        )
        dot = bpy.context.active_object
        dot.name = f"Aether_Perf_{i:02d}"
        dot.data.materials.append(mat_matte_black)
        dot.parent = root

    # 8. Levitation Under-Glow Filament
    bpy.ops.mesh.primitive_torus_add(
        major_segments=96, minor_segments=20,
        major_radius=0.088, minor_radius=0.0018,
        location=(0.0, 0.0, -0.0168),
    )
    hover_ring = bpy.context.active_object
    hover_ring.name = "Aether_HoverFilament"
    bpy.ops.object.shade_smooth()
    hover_ring.data.materials.append(mat_core)
    hover_ring.parent = root

    return root, mat_core


def build_dark_minimalist_studio(scene):
    """True Apple dark-mode chiaroscuro: tight beam-spread rim strips, zero blown-out floor."""
    world = bpy.data.worlds.new("AetherStudioWorldV2")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.003, 0.0028, 0.0025, 1.0)
        bg.inputs["Strength"].default_value = 0.03

    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=2.6, depth=0.1, location=(0.0, 0.0, -0.05))
    floor = bpy.context.active_object
    floor.name = "BasaltStudioFloor"
    floor.data.materials.append(make_basalt_plinth())
    floor.cycles.use_motion_blur = False

    # 1. Soft Feathered Tungsten Key Spotlight (zero hard rectangular floor hotspot!)
    bpy.ops.object.light_add(type="SPOT", location=(-0.62, 0.32, 0.58))
    key = bpy.context.active_object
    key.name = "AppleKeySpot"
    key.data.energy = 26.0
    key.data.spot_size = math.radians(48)
    key.data.spot_blend = 0.88
    key.data.shadow_soft_size = 0.14
    key.data.color = (1.0, 0.88, 0.74)
    key.rotation_euler = (Vector((0.0, 0.0, 0.02)) - key.location).to_track_quat("-Z", "Y").to_euler()

    # 2. Warm Amber Rim Spotlight (carves crisp titanium bevel out of obsidian darkness)
    bpy.ops.object.light_add(type="SPOT", location=(0.58, 0.64, 0.26))
    rim = bpy.context.active_object
    rim.name = "WarmAmberRim"
    rim.data.energy = 34.0
    rim.data.spot_size = math.radians(44)
    rim.data.spot_blend = 0.85
    rim.data.shadow_soft_size = 0.12
    rim.data.color = (1.0, 0.64, 0.32)
    rim.rotation_euler = (Vector((0.0, 0.0, 0.02)) - rim.location).to_track_quat("-Z", "Y").to_euler()

    # 3. Subtle Front Titanium Edge Catcher
    bpy.ops.object.light_add(type="SPOT", location=(-0.48, -0.78, 0.32))
    fill = bpy.context.active_object
    fill.name = "SubtleFill"
    fill.data.energy = 6.5
    fill.data.spot_size = math.radians(52)
    fill.data.spot_blend = 0.90
    fill.data.shadow_soft_size = 0.18
    fill.data.color = (0.90, 0.86, 0.82)
    fill.rotation_euler = (Vector((0.0, 0.0, 0.02)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    return key, rim


def animate_continuous_bolt_commercial(scene, root, mat_core, key_light):
    """
    ONE-TAKE BOLT MOTION-CONTROL CONTINUOUS TOUR (360f @ 30fps = 12.0s)
    Zero sudden hard cuts! Math-locked breathing room on every single pose!
    """
    scene.frame_start = 1
    scene.frame_end = 360

    # Photon Core wakes softly -> pulses warm on levitation -> settles into calm glow
    bsdf = mat_core.node_tree.nodes.get("Principled BSDF")
    em = bsdf.inputs["Emission Strength"]
    for f, val in [(1, 1.8), (65, 7.5), (175, 8.5), (205, 16.0), (245, 10.5), (360, 11.5)]:
        em.default_value = val
        em.keyframe_insert(data_path="default_value", frame=f)

    # Device stays grounded until Score Drop (f180), then silently levitates +28mm
    for f, z_val, rot_z in [
        (1, 0.019, 0.0),
        (175, 0.019, math.radians(16)),
        (218, 0.048, math.radians(30)),   # Smooth levitation during Score Drop!
        (290, 0.052, math.radians(46)),
        (360, 0.049, math.radians(60)),
    ]:
        root.location = (0.0, 0.0, z_val)
        root.rotation_euler = (0.0, 0.0, rot_z)
        root.keyframe_insert(data_path="location", frame=f)
        root.keyframe_insert(data_path="rotation_euler", frame=f)

    # Gentle sculpted light sweep across the obsidian bevel
    for f, loc in [
        (1, (-0.70, 0.20, 0.38)),
        (105, (-0.42, 0.48, 0.48)),
        (205, (-0.62, 0.30, 0.36)),
        (360, (-0.36, 0.44, 0.44)),
    ]:
        key_light.location = loc
        key_light.rotation_euler = (Vector((0.0, 0.0, 0.03)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        key_light.keyframe_insert(data_path="location", frame=f)
        key_light.keyframe_insert(data_path="rotation_euler", frame=f)

    rig = cc.create_cinema_rig(scene, lens=55.0, fstop=2.8)
    cc.enable_cinema_shutter(scene, shutter=0.45)

    # Math-locked ONE-TAKE continuous spline across 5 distinct sculptural poses (sweet-spot fill 0.64-0.78)!
    cc.add_continuous_tour(
        rig,
        subject=root,
        waypoints=[
            # Pose 1 (0.0s): Low sculpted obsidian horizon profile
            {"frame": 1, "azimuth_deg": -48.0, "elevation_deg": 13.0, "lens": 62.0, "fill_ratio": 0.72, "fstop": 2.4},
            # Pose 2 (3.5s): Architectural zenith overhead reveal of sapphire dome & 36 acoustic pores
            {"frame": 105, "azimuth_deg": -8.0, "elevation_deg": 66.0, "lens": 52.0, "fill_ratio": 0.70, "fstop": 3.2},
            # Pose 3 (6.5s): SCORE DROP — Low sweeping horizon angle capturing silent levitation under-glow
            {"frame": 195, "azimuth_deg": 24.0, "elevation_deg": 10.0, "lens": 68.0, "fill_ratio": 0.74, "aim_offset": (0.0, 0.0, 0.02), "fstop": 2.4},
            # Pose 4 (8.7s): Sweeping pull-back into Apple three-quarter hero composition (device offset right!)
            {"frame": 260, "azimuth_deg": -18.0, "elevation_deg": 22.0, "lens": 50.0, "fill_ratio": 0.68, "aim_offset": (-0.09, 0.0, 0.02), "fstop": 2.8},
            # Pose 5 (12.0s): Calm, monumental breathing-room hold & gentle pull-back
            {"frame": 360, "azimuth_deg": -28.0, "elevation_deg": 25.0, "lens": 48.0, "fill_ratio": 0.62, "aim_offset": (-0.10, 0.0, 0.02), "fstop": 3.2},
        ],
        aspect=16.0 / 9.0,
        breathing=0.002,
    )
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

    root, mat_core = build_aether_01_device()
    key_light, _ = build_dark_minimalist_studio(scene)
    animate_continuous_bolt_commercial(scene, root, mat_core, key_light)

    if args.mode == "styleframe":
        ba.configure_render_preset(scene, preset="cycles_crisp")
        ba.setup_cinematic_compositor(scene, glare_threshold=1.35)
        # Render ALL 4 key poses into one 2x2 verification sheet before committing!
        cc.render_all_shots_stylesheet(
            scene,
            shot_frames=[15, 105, 200, 300],
            out_png=str(out_dir / "style_all_shots.png"),
            scale_pct=50,
        )
    else:
        ba.configure_render_preset(scene, preset="cycles_crisp")
        scene.render.use_persistent_data = True
        ba.setup_cinematic_compositor(scene, glare_threshold=1.35)
        frames_dir = out_dir / "frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(frames_dir / "frame_")
        t0 = time.time()
        bpy.ops.render.render(animation=True)
        elapsed = time.time() - t0
        raw_720 = out_dir / "aether01_v2_720p_48spp.mp4"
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
        print(f"[AETHER_V2_3D_OK] 360f cycles_crisp in {elapsed:.1f}s ({elapsed/360:.2f}s/f) -> {raw_720}")


if __name__ == "__main__":
    main()
