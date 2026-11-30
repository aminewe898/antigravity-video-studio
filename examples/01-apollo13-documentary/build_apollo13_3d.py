#!/usr/bin/env python3
"""
APOLLO 13 — Three Fern/Nolan-Caliber Blender 5 `cycles_crisp` 3D Reconstructions:
  1. Plate A (180f): Service Module Bay 4 Oxygen Tank #2 Rupture in dark cislunar void (`add_pendulum_parallax`)
  2. Plate B (180f): Free-Return Lunar Gravity Slingshot Orbital Reconstruction (`add_top_down_twist`)
  3. Plate C (150f): 25,000 MPH Ionized Plasma Atmospheric Re-Entry (`add_dolly_zoom_vertigo`)
Uses `materials_lib.py`, math-locked framing (`compute_framing_distance`), `cycles_crisp` (720p@48spp),
and mandatory `render_all_shots_stylesheet` verification before full render.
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
import materials_lib as ml


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_space_world(scene, bg_strength: float = 0.02):
    world = bpy.data.worlds.new("CislunarSpaceWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.0

    # Procedural fine starfield on warm deep charcoal-black space (#040406)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 190.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.95, 0.90, 0.82, 1.0)
    ramp.color_ramp.elements[1].position = 0.055
    ramp.color_ramp.elements[1].color = (0.004, 0.0038, 0.0042, 1.0)

    nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def encode_plate(frames_dir: Path, out_mp4: Path, fps: int = 30):
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "warning",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%04d.png"),
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "15", "-b:v", "0",
        "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
        "-movflags", "+faststart",
        str(out_mp4),
    ], check=True)


# ==================== PLATE A: BAY 4 RUPTURE ====================
def build_plate_bay4(_unused=None):
    clear_scene()
    scene = bpy.context.scene
    setup_space_world(scene)

    mat_ti = ml.get_material("natural_titanium", "CSM_Hull")
    mat_dark = ml.get_material("obsidian_titanium", "CSM_Engine")
    mat_gold = ml.get_material("champagne_bronze", "LM_Foil")
    mat_spark = ml.get_material("photon_core", "Bay4_RuptureGlow", strength=18.0, color=(1.0, 0.42, 0.08, 1.0))

    root = bpy.data.objects.new("APOLLO_SHIP", None)
    bpy.context.collection.objects.link(root)

    # Service Module Cylinder
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.18, depth=0.42, rotation=(0, math.radians(90), 0), location=(-0.18, 0, 0))
    sm = bpy.context.active_object
    sm.data.materials.append(mat_ti)
    bpy.ops.object.shade_smooth()
    sm.parent = root

    # SPS Engine Bell
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.14, radius2=0.05, depth=0.22, rotation=(0, math.radians(-90), 0), location=(-0.48, 0, 0))
    bell = bpy.context.active_object
    bell.data.materials.append(mat_dark)
    bpy.ops.object.shade_smooth()
    bell.parent = root

    # Command Module Cone (Odyssey)
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.18, radius2=0.045, depth=0.26, rotation=(0, math.radians(90), 0), location=(0.16, 0, 0))
    cm = bpy.context.active_object
    cm.data.materials.append(mat_ti)
    bpy.ops.object.shade_smooth()
    cm.parent = root

    # Docked Lunar Module (Aquarius — faceted warm gold foil!)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.15, location=(0.44, 0, 0))
    lm = bpy.context.active_object
    lm.data.materials.append(mat_gold)
    lm.parent = root

    # Bay 4 Rupture Glow Core + Detaching Hull Panel
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065, location=(-0.16, -0.15, 0.02))
    core = bpy.context.active_object
    core.data.materials.append(mat_spark)
    core.parent = root

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.16, -0.19, 0.02))
    panel = bpy.context.active_object
    panel.scale = (0.28, 0.012, 0.14)
    panel.data.materials.append(mat_ti)
    panel.parent = root

    # Animate Bay 4 Rupture at frame 68 -> panel rips outward, amber flash peaks then cools to venting glow
    bsdf = mat_spark.node_tree.nodes.get("Principled BSDF")
    em = bsdf.inputs["Emission Strength"]
    for f, val in [(1, 0.0), (62, 0.0), (69, 55.0), (95, 24.0), (180, 7.0)]:
        em.default_value = val
        em.keyframe_insert(data_path="default_value", frame=f)

    # Local Bay 4 amber rupture point light to illuminate ripped panel & hull
    bpy.ops.object.light_add(type="POINT", location=(-0.16, -0.24, 0.02))
    bay_pt = bpy.context.active_object
    bay_pt.data.color = (1.0, 0.45, 0.12)
    bay_pt.parent = root
    for f, pwr in [(1, 0.0), (62, 0.0), (69, 45.0), (95, 20.0), (180, 5.0)]:
        bay_pt.data.energy = pwr
        bay_pt.data.keyframe_insert(data_path="energy", frame=f)

    for f, loc, rot in [
        (1, (-0.16, -0.185, 0.02), (0, 0, 0)),
        (64, (-0.16, -0.185, 0.02), (0, 0, 0)),
        (180, (-0.28, -0.68, 0.24), (math.radians(48), math.radians(-35), math.radians(62))),
    ]:
        panel.location = loc
        panel.rotation_euler = rot
        panel.keyframe_insert(data_path="location", frame=f)
        panel.keyframe_insert(data_path="rotation_euler", frame=f)

    # Harsh Directional Solar Key (raking across brushed aluminum/titanium) + Warm Earth Rim
    bpy.ops.object.light_add(type="SUN", location=(2.0, -3.0, 2.5))
    sun = bpy.context.active_object
    sun.data.energy = 6.2
    sun.data.angle = math.radians(0.6)
    sun.data.color = (1.0, 0.96, 0.90)
    sun.rotation_euler = (Vector((0, 0, 0)) - sun.location).to_track_quat("-Z", "Y").to_euler()

    bpy.ops.object.light_add(type="AREA", location=(-1.2, 1.5, 0.6))
    rim = bpy.context.active_object
    rim.data.energy = 32.0
    rim.data.size = 1.4
    rim.data.color = (0.58, 0.76, 1.0)
    rim.rotation_euler = (Vector((0, 0, 0)) - rim.location).to_track_quat("-Z", "Y").to_euler()

    scene.frame_start = 1
    scene.frame_end = 180
    rig = cc.create_cinema_rig(scene, lens=52.0, fstop=2.8)
    cc.enable_cinema_shutter(scene, shutter=0.45)
    cc.add_pendulum_parallax(rig, root, 1, 180, az_start=-36.0, az_end=26.0, elevation_deg=12.0, lens=52.0, fill_ratio=0.64)
    return 95  # representative styleframe


# ==================== PLATE B: FREE-RETURN LUNAR SLINGSHOT ====================
def build_plate_slingshot(_unused=None):
    clear_scene()
    scene = bpy.context.scene
    setup_space_world(scene)

    root = bpy.data.objects.new("ORBITAL_SYSTEM", None)
    bpy.context.collection.objects.link(root)

    # Moon Sphere (cratered warm-gray stone)
    mat_moon = ml.get_material("warm_travertine", "MoonSurface")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.22, location=(0.55, 0.0, 0.0))
    moon = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    moon.data.materials.append(mat_moon)
    moon.parent = root

    # Earth Sphere (warm sapphire/amber backlit globe)
    mat_earth = bpy.data.materials.new("EarthGlobe")
    mat_earth.use_nodes = True
    eb = mat_earth.node_tree.nodes.get("Principled BSDF")
    eb.inputs["Base Color"].default_value = (0.14, 0.32, 0.56, 1.0)
    eb.inputs["Roughness"].default_value = 0.45
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.36, location=(-0.72, 0.0, 0.0))
    earth = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    earth.data.materials.append(mat_earth)
    earth.parent = root

    # Glowing Amber Figure-8 Free-Return Trajectory Curve
    mat_traj = ml.get_material("photon_core", "TrajectoryAmber", strength=10.0, color=(1.0, 0.58, 0.16, 1.0))
    curve_data = bpy.data.curves.new("FreeReturnCurve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.008
    spline = curve_data.splines.new("POLY")
    pts = []
    for i in range(65):
        t = (i / 64.0) * 2.0 * math.pi
        # Figure-8 lemniscate looping Earth (-0.72) and behind Moon (+0.55)
        x = -0.08 + 0.92 * math.cos(t)
        y = 0.42 * math.sin(2.0 * t)
        pts.append((x, y, 0.0, 1.0))
    spline.points.add(len(pts) - 1)
    for idx, co in enumerate(pts):
        spline.points[idx].co = co
    traj = bpy.data.objects.new("FreeReturnTrajectory", curve_data)
    bpy.context.collection.objects.link(traj)
    traj.data.materials.append(mat_traj)
    traj.parent = root

    # Animate trajectory drawing itself around the far side of the Moon!
    curve_data.bevel_factor_end = 0.0
    curve_data.keyframe_insert(data_path="bevel_factor_end", frame=1)
    curve_data.bevel_factor_end = 1.0
    curve_data.keyframe_insert(data_path="bevel_factor_end", frame=155)

    bpy.ops.object.light_add(type="SUN", location=(1.5, -2.5, 2.0))
    sun = bpy.context.active_object
    sun.data.energy = 3.8
    sun.data.color = (1.0, 0.94, 0.86)
    sun.rotation_euler = (Vector((0, 0, 0)) - sun.location).to_track_quat("-Z", "Y").to_euler()

    scene.frame_start = 1
    scene.frame_end = 180
    rig = cc.create_cinema_rig(scene, lens=42.0, fstop=4.0)
    cc.enable_cinema_shutter(scene, shutter=0.45)
    cc.add_top_down_twist(rig, root, 1, 180, lens=42.0, fill_start=0.68, fill_end=0.54, twist_deg=24.0)
    return 110


# ==================== PLATE C: 25,000 MPH PLASMA RE-ENTRY ====================
def build_plate_reentry(_unused=None):
    clear_scene()
    scene = bpy.context.scene
    setup_space_world(scene)

    mat_shield = ml.get_material("obsidian_titanium", "HeatShield")
    mat_plasma = ml.get_material("photon_core", "PlasmaFire", strength=16.0, color=(1.0, 0.28, 0.04, 1.0))

    root = bpy.data.objects.new("REENTRY_CAPSULE", None)
    bpy.context.collection.objects.link(root)

    # Command Module Cone
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.22, radius2=0.05, depth=0.30, rotation=(math.radians(65), 0, math.radians(-20)), location=(0, 0, 0))
    cm = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    cm.data.materials.append(mat_shield)
    cm.parent = root

    # Blazing Ionized Plasma Shockwave Bow Shell around heat shield
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.255, location=(0.04, -0.09, -0.05))
    shock = bpy.context.active_object
    shock.scale = (1.05, 0.45, 1.05)
    shock.rotation_euler = (math.radians(65), 0, math.radians(-20))
    bpy.ops.object.shade_smooth()
    shock.data.materials.append(mat_plasma)
    shock.parent = root

    # Dark Night-Side Earth Horizon with thin Fresnel atmospheric limb glow (Gravity / Apollo 13 look!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=3.5, location=(0.0, 3.4, -3.55))
    horizon = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    mat_h = bpy.data.materials.new("NightEarthLimb")
    mat_h.use_nodes = True
    nt = mat_h.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    dark_bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    dark_bsdf.inputs["Base Color"].default_value = (0.006, 0.012, 0.035, 1.0)
    dark_bsdf.inputs["Roughness"].default_value = 0.90
    limb_em = nt.nodes.new("ShaderNodeEmission")
    limb_em.inputs["Color"].default_value = (0.18, 0.48, 0.96, 1.0)
    limb_em.inputs["Strength"].default_value = 4.2
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.22
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.58
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.96
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(dark_bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(limb_em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    horizon.data.materials.append(mat_h)
    horizon.cycles.use_motion_blur = False

    # Subtle plasma flicker
    bsdf = mat_plasma.node_tree.nodes.get("Principled BSDF")
    em = bsdf.inputs["Emission Strength"]
    for f in range(1, 151, 10):
        em.default_value = 16.0 + 5.5 * math.sin(f * 0.45)
        em.keyframe_insert(data_path="default_value", frame=f)

    bpy.ops.object.light_add(type="POINT", location=(0.1, -0.35, -0.15))
    glow = bpy.context.active_object
    glow.data.energy = 38.0
    glow.data.color = (1.0, 0.36, 0.08)

    # Subtle cool atmospheric rim on the capsule cone top so its silhouette pops against deep space
    bpy.ops.object.light_add(type="AREA", location=(-0.5, 0.6, 0.8))
    cap_rim = bpy.context.active_object
    cap_rim.data.energy = 14.0
    cap_rim.data.size = 0.8
    cap_rim.data.color = (0.45, 0.72, 1.0)
    cap_rim.rotation_euler = (Vector((0, 0, 0)) - cap_rim.location).to_track_quat("-Z", "Y").to_euler()

    scene.frame_start = 1
    scene.frame_end = 150
    rig = cc.create_cinema_rig(scene, lens=70.0, fstop=2.8)
    cc.enable_cinema_shutter(scene, shutter=0.5)
    cc.add_dolly_zoom_vertigo(rig, root, 1, 150, azimuth_deg=-18.0, elevation_deg=8.0, lens_start=72.0, lens_end=38.0, fill_ratio=0.54)
    return 75


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["styleframe", "render"], default="styleframe")
    p.add_argument("--out", required=True)
    args = p.parse_args(argv)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    plates = [
        ("plate_bay4_rupture", build_plate_bay4),
        ("plate_lunar_slingshot", build_plate_slingshot),
        ("plate_reentry_plasma", build_plate_reentry),
    ]

    if args.mode == "styleframe":
        stills = []
        for name, builder in plates:
            scene = bpy.context.scene
            sample_f = builder(scene)
            scene = bpy.context.scene
            ba.configure_render_preset(scene, preset="cycles_crisp")
            ba.setup_cinematic_compositor(scene, glare_threshold=1.3)
            scene.render.resolution_percentage = 50
            scene.frame_set(sample_f)
            still_p = out_dir / f"style_{name}.png"
            scene.render.filepath = str(still_p)
            bpy.ops.render.render(write_still=True)
            stills.append(still_p)
        sheet = out_dir / "style_3d_plates.png"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(stills[0]), "-i", str(stills[1]), "-i", str(stills[2]),
            "-filter_complex", "[0:v][1:v][2:v]hstack=inputs=3[v]",
            "-map", "[v]", "-frames:v", "1", str(sheet),
        ], check=True)
        print(f"[APOLLO13_STYLESHEET_OK] -> {sheet}")
    else:
        for name, builder in plates:
            scene = bpy.context.scene
            builder(scene)
            scene = bpy.context.scene
            ba.configure_render_preset(scene, preset="cycles_crisp")
            scene.render.use_persistent_data = True
            ba.setup_cinematic_compositor(scene, glare_threshold=1.3)
            fdir = out_dir / f"frames_{name}"
            fdir.mkdir(parents=True, exist_ok=True)
            scene.render.filepath = str(fdir / "frame_")
            t0 = time.time()
            bpy.ops.render.render(animation=True)
            n = scene.frame_end - scene.frame_start + 1
            raw_720 = out_dir / f"{name}_720p.mp4"
            encode_plate(fdir, raw_720, fps=30)
            print(f"[PLATE_OK] {name}: {n}f in {time.time() - t0:.1f}s -> {raw_720}")


if __name__ == "__main__":
    main()
