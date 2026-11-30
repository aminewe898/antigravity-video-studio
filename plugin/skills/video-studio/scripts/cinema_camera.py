"""
Blender 5 Cinema Camera Rig & Motion-Control Choreography Library.
Implements real studio camera grammar (Apple, MKBHD Studio, Tendril, Buck, Imaginary Forces):
  - 180-degree cinema shutter motion blur
  - Hierarchical Dolly/Orbit/Aim rig with independent FocusTarget (for rack-focus pulls)
  - S-curve speed ramps & velocity-matched cuts (peak-velocity momentum continuity)
  - Laowa 24mm probe-lens surface-skim macro tracking
  - Subtle organic camera breathing (never rigid robotic stillness)
"""

import math
import bpy
from mathutils import Vector


def enable_cinema_shutter(scene, shutter: float = 0.5):
    """Enable 180-degree cinema motion blur (essential for velocity-matched cuts & whip pans)."""
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = shutter
    if scene.render.engine == "BLENDER_EEVEE":
        try:
            scene.eevee.motion_blur_steps = 4
        except Exception:
            pass


def create_cinema_rig(scene, name: str = "CinemaRig", lens: float = 50.0, fstop: float = 2.8, sensor_width: float = 36.0):
    """
    Create a 3-node studio camera rig:
      - target_empty: where the lens aims
      - focus_empty: independent DoF focus point (enables smooth rack-focus pulls!)
      - cam_obj: full-frame 36mm cinema camera tracked to target_empty
    """
    target_empty = bpy.data.objects.new(f"{name}_AimTarget", None)
    bpy.context.collection.objects.link(target_empty)

    focus_empty = bpy.data.objects.new(f"{name}_FocusPoint", None)
    bpy.context.collection.objects.link(focus_empty)

    cam_data = bpy.data.cameras.new(f"{name}_Cam")
    cam_data.sensor_width = sensor_width
    cam_data.lens = lens
    cam_data.dof.use_dof = True
    cam_data.dof.focus_object = focus_empty
    cam_data.dof.aperture_fstop = fstop
    cam_data.dof.aperture_blades = 7  # Cinematic 7-blade bokeh

    cam_obj = bpy.data.objects.new(f"{name}_Cam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    tr = cam_obj.constraints.new("TRACK_TO")
    tr.target = target_empty
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"

    return {
        "cam": cam_obj,
        "data": cam_data,
        "aim": target_empty,
        "focus": focus_empty,
    }


def _ease_speed_ramp(t: float, mode: str) -> float:
    """
    Mathematical time-remapping curves for cinema speed ramps:
      - 'whip_in_settle': enters at peak velocity (velocity-matched cut!), brakes smoothly into slow hover
      - 'hover_whip_out': starts slow & tactile, accelerates cleanly to peak velocity right at cut frame
      - 'whip_both': enters fast, slows dramatically in the middle (hero moment), whips out fast
      - 'smooth_dolly': classic Apple/MKBHD motorized slider ease-in/ease-out
    """
    t = max(0.0, min(1.0, t))
    if mode == "whip_in_settle":
        # Fast initial slope -> long silky deceleration
        return 1.0 - (1.0 - t) ** 3.2
    elif mode == "hover_whip_out":
        # Slow silky start -> fast exit momentum into cut
        return t ** 3.2
    elif mode == "whip_both":
        # Cubic S-inverse: fast entry (0..0.25), slow hero plateau (0.25..0.75), fast exit (0.75..1.0)
        if t < 0.5:
            u = t * 2.0
            return 0.5 * (1.0 - (1.0 - u) ** 2.6)
        else:
            u = (t - 0.5) * 2.0
            return 0.5 + 0.5 * (u ** 2.6)
    else:  # smooth_dolly
        return t * t * (3.0 - 2.0 * t)


def add_choreographed_shot(
    rig: dict,
    start_frame: int,
    end_frame: int,
    cam_start,
    cam_end,
    aim_start,
    aim_end,
    lens_start: float = 50.0,
    lens_end: float = 50.0,
    focus_start=None,
    focus_end=None,
    arc_height: float = 0.0,
    arc_lateral: float = 0.0,
    ramp: str = "smooth_dolly",
    breathing: float = 0.008,
    step: int = 1,
):
    """
    Bake a fluid, non-linear cinema camera shot with:
      - Curved orbital/crane path (never flat straight-line A->B!)
      - Speed-ramp timing ('whip_in_settle', 'hover_whip_out', 'whip_both', 'smooth_dolly')
      - Independent rack-focus pull (focus_start -> focus_end)
      - Subtle organic breathing micro-drift
    Sampling every 2 frames guarantees exact velocity curves & motion-blur continuity across cuts.
    """
    c0, c1 = Vector(cam_start), Vector(cam_end)
    a0, a1 = Vector(aim_start), Vector(aim_end)
    f0 = Vector(focus_start) if focus_start is not None else a0
    f1 = Vector(focus_end) if focus_end is not None else a1

    # Compute perpendicular lateral vector for graceful curved arc
    chord = c1 - c0
    lateral = chord.cross(Vector((0, 0, 1)))
    if lateral.length > 1e-4:
        lateral.normalize()
    else:
        lateral = Vector((1, 0, 0))

    span = max(1, end_frame - start_frame)
    frames = list(range(start_frame, end_frame + 1, step))
    if frames[-1] != end_frame:
        frames.append(end_frame)

    for f in frames:
        raw_t = (f - start_frame) / span
        t = _ease_speed_ramp(raw_t, ramp)
        arc_bell = math.sin(t * math.pi)

        # Curved position + subtle organic breathing
        pos = c0.lerp(c1, t) + Vector((0, 0, arc_height * arc_bell)) + lateral * (arc_lateral * arc_bell)
        if breathing > 0.0:
            pos += Vector((
                math.sin(f * 0.07) * breathing,
                math.cos(f * 0.05) * breathing * 0.6,
                math.sin(f * 0.09 + 1.2) * breathing * 0.8,
            ))

        aim = a0.lerp(a1, t)
        foc = f0.lerp(f1, t)
        lens = lens_start + (lens_end - lens_start) * t

        rig["cam"].location = pos
        rig["cam"].keyframe_insert(data_path="location", frame=f)
        rig["aim"].location = aim
        rig["aim"].keyframe_insert(data_path="location", frame=f)
        rig["focus"].location = foc
        rig["focus"].keyframe_insert(data_path="location", frame=f)
        rig["data"].lens = lens
        rig["data"].keyframe_insert(data_path="lens", frame=f)

    # Mark final frame of shot CONSTANT only if followed by a hard cut on end_frame + 1
    # (Caller can invoke mark_cut_boundary(rig, end_frame) explicitly between shots.)


def _iter_action_fcurves(action):
    """Yield all FCurves for both Blender 5.0 Slotted Actions and Blender 4.x legacy Actions."""
    if not action:
        return
    if hasattr(action, "fcurves"):
        for fc in action.fcurves:
            yield fc
        return
    # Blender 5.0+ Slotted Actions: action.layers -> strips -> channelbags -> fcurves
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            for cbag in getattr(strip, "channelbags", []):
                for fc in getattr(cbag, "fcurves", []):
                    yield fc


def mark_cut_boundary(rig: dict, cut_out_frame: int):
    """Set CONSTANT interpolation strictly on cut_out_frame so frame N->N+1 cuts cleanly with zero tween-flyback."""
    marked = 0
    for obj in (rig["cam"], rig["aim"], rig["focus"], rig["data"]):
        ad = obj.animation_data
        if ad and ad.action:
            for fc in _iter_action_fcurves(ad.action):
                for kp in fc.keyframe_points:
                    if int(round(kp.co.x)) == cut_out_frame:
                        kp.interpolation = "CONSTANT"
                        marked += 1
    return marked


# ---------------- MATH-LOCKED AUTO-FRAMING & ALL-SHOTS STYLE SHEET ----------------
def get_hierarchy_bounds(root_obj) -> dict:
    """
    Compute exact world-space bounding box of a mesh or parented empty hierarchy.
    Returns: {center: Vector, size: Vector, radius: float, max_dim: float}.
    """
    bpy.context.view_layer.update()
    objs = [root_obj] + list(root_obj.children_recursive)
    pts = []
    for o in objs:
        if o.type == "MESH" and o.bound_box:
            for corner in o.bound_box:
                pts.append(o.matrix_world @ Vector(corner))
    if not pts:
        c = root_obj.matrix_world.translation.copy()
        return {"center": c, "size": Vector((0.2, 0.2, 0.2)), "radius": 0.15, "max_dim": 0.2}

    min_v = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    max_v = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    center = (min_v + max_v) * 0.5
    size = max_v - min_v
    radius = (max_v - center).length
    return {"center": center, "size": size, "radius": max(radius, 0.01), "max_dim": max(size.x, size.y, size.z, 0.01)}


def compute_framing_distance(
    subject,
    lens: float = 50.0,
    fill_ratio: float = 0.45,
    sensor_width: float = 36.0,
    aspect: float = 16.0 / 9.0,
    allow_macro: bool = False,
) -> float:
    """
    Mathematically compute exact camera distance so `subject` (object/hierarchy or float diameter)
    fills `fill_ratio` of the limiting viewport dimension (handles both 16:9 and 9:16 cleanly).
      - fill_ratio=0.35 -> wide breathing-room establishing / title-safe hero
      - fill_ratio=0.48 -> balanced hero medium
      - fill_ratio=0.68 -> tight detail shot (never clips subject edges)
    Clamps fill_ratio <= 0.80 unless allow_macro=True so accidental microscope framing is impossible.
    """
    if isinstance(subject, (int, float)):
        diameter = float(subject)
    else:
        b = get_hierarchy_bounds(subject)
        diameter = max(b["max_dim"], b["radius"] * 1.8)

    fill = max(0.15, float(fill_ratio))
    if not allow_macro:
        fill = min(fill, 0.80)

    # Full-frame sensor limiting dimension for given aspect ratio
    sensor_h = sensor_width / aspect if aspect >= 1.0 else sensor_width
    sensor_w = sensor_width if aspect >= 1.0 else sensor_width * aspect
    limiting_sensor = min(sensor_w, sensor_h)

    # Perspective projection: visible_span = distance * (limiting_sensor / lens)
    # Solve for visible_span = diameter / fill -> distance = (diameter / fill) * (lens / limiting_sensor)
    distance = (diameter / fill) * (lens / limiting_sensor)
    return max(distance, diameter * 0.85)


def orbit_position(center, distance: float, azimuth_deg: float, elevation_deg: float) -> Vector:
    """
    Compute camera world position at exact `distance` from `center` using spherical angles:
      - azimuth_deg=0   -> directly in front (-Y axis)
      - azimuth_deg=35  -> 35 deg right of front
      - elevation_deg=22 -> 22 deg above horizon
    """
    c = Vector(center)
    az = math.radians(azimuth_deg)
    el = math.radians(elevation_deg)
    horiz = distance * math.cos(el)
    x = c.x + horiz * math.sin(az)
    y = c.y - horiz * math.cos(az)
    z = c.z + distance * math.sin(el)
    return Vector((x, y, z))


def render_all_shots_stylesheet(
    scene,
    shot_frames: list[int],
    out_png: str,
    scale_pct: int = 50,
) -> str:
    """
    Render 1 fast preview frame from EVERY shot in `shot_frames` and stitch them
    into a single contact sheet PNG via FFmpeg so every camera angle's framing
    is verified via `read_file` BEFORE committing to a full animation render.
    """
    import subprocess
    import tempfile
    from pathlib import Path

    out_path = Path(out_png)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prev_pct = scene.render.resolution_percentage
    prev_fmt = scene.render.image_settings.file_format
    scene.render.resolution_percentage = scale_pct
    scene.render.image_settings.file_format = "PNG"

    n = len(shot_frames)
    cols = min(n, 2 if n <= 4 else 3)
    rows = max(1, math.ceil(n / cols))

    with tempfile.TemporaryDirectory(prefix="vs_style_") as tmp:
        tmp_dir = Path(tmp)
        for idx, f in enumerate(shot_frames, start=1):
            scene.frame_set(int(f))
            scene.render.filepath = str(tmp_dir / f"shot_{idx:02d}.png")
            bpy.ops.render.render(write_still=True)

        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(tmp_dir / "shot_%02d.png"),
                "-vf", f"tile={cols}x{rows}",
                "-frames:v", "1",
                str(out_path),
            ],
            check=True,
        )

    scene.render.resolution_percentage = prev_pct
    scene.render.image_settings.file_format = prev_fmt
    print(f"[ALL_SHOTS_STYLESHEET_OK] {n} shots ({cols}x{rows}) -> {out_path}")
    return str(out_path)


# ---------------- 7-ARCHETYPE CINEMATOGRAPHY LIBRARY ----------------
# Eliminates repetitive dollies and sudden unmotivated cuts. Every archetype uses
# math-locked `compute_framing_distance` + `orbit_position` so framing never gets too close.

def _catmull_rom(p0: Vector, p1: Vector, p2: Vector, p3: Vector, t: float) -> Vector:
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )


def add_continuous_tour(
    rig: dict,
    subject,
    waypoints: list[dict],
    aspect: float = 16.0 / 9.0,
    breathing: float = 0.002,
):
    """
    Archetype 1 — ONE-TAKE BOLT MOTION-CONTROL SPLINE (Zero sudden cuts!).
    Smoothly glides through 3-5 math-locked camera waypoints with Catmull-Rom curvature
    and gentle S-curve speed ramps between beats.
    Each waypoint dict:
      {frame: int, azimuth_deg: float, elevation_deg: float, lens: float, fill_ratio: float,
       aim_offset?: (x,y,z), fstop?: float, allow_macro?: bool}
    """
    bounds = get_hierarchy_bounds(subject)
    center = bounds["center"]

    resolved = []
    for wp in waypoints:
        lens = float(wp.get("lens", 50.0))
        fill = float(wp.get("fill_ratio", 0.45))
        dist = compute_framing_distance(
            subject, lens=lens, fill_ratio=fill, aspect=aspect, allow_macro=bool(wp.get("allow_macro", False))
        )
        aim_off = Vector(wp.get("aim_offset", (0.0, 0.0, 0.0)))
        aim_pt = center + aim_off
        cam_pt = orbit_position(aim_pt, dist, float(wp["azimuth_deg"]), float(wp["elevation_deg"]))
        resolved.append({
            "frame": int(wp["frame"]),
            "cam": cam_pt,
            "aim": aim_pt,
            "lens": lens,
            "fstop": float(wp.get("fstop", 2.4)),
        })

    for seg in range(len(resolved) - 1):
        w0 = resolved[max(0, seg - 1)]
        w1 = resolved[seg]
        w2 = resolved[seg + 1]
        w3 = resolved[min(len(resolved) - 1, seg + 2)]
        f_start, f_end = w1["frame"], w2["frame"]
        span = max(1, f_end - f_start)

        for f in range(f_start, f_end + 1):
            u = (f - f_start) / span
            # Smooth ease-in-out S-curve so camera lingers subtly on hero poses & glides faster between them
            t = u * u * (3.0 - 2.0 * u)
            pos = _catmull_rom(w0["cam"], w1["cam"], w2["cam"], w3["cam"], t)
            aim = _catmull_rom(w0["aim"], w1["aim"], w2["aim"], w3["aim"], t)
            if breathing > 0.0:
                pos = pos + Vector((math.sin(f * 0.06) * breathing, 0.0, math.cos(f * 0.05) * breathing * 0.7))
            lens = w1["lens"] + (w2["lens"] - w1["lens"]) * t
            fstop = w1["fstop"] + (w2["fstop"] - w1["fstop"]) * t

            rig["cam"].location = pos
            rig["cam"].keyframe_insert(data_path="location", frame=f)
            rig["aim"].location = aim
            rig["aim"].keyframe_insert(data_path="location", frame=f)
            rig["focus"].location = aim
            rig["focus"].keyframe_insert(data_path="location", frame=f)
            rig["data"].lens = lens
            rig["data"].keyframe_insert(data_path="lens", frame=f)
            rig["data"].dof.aperture_fstop = fstop
            rig["data"].dof.keyframe_insert(data_path="aperture_fstop", frame=f)


def add_dolly_zoom_vertigo(
    rig: dict,
    subject,
    start_frame: int,
    end_frame: int,
    azimuth_deg: float = -12.0,
    elevation_deg: float = 16.0,
    lens_start: float = 85.0,
    lens_end: float = 35.0,
    fill_ratio: float = 0.45,
    aspect: float = 16.0 / 9.0,
):
    """
    Archetype 2 — HITCHCOCK VERTIGO DOLLY-ZOOM (Fern / Thriller Tension).
    Counter-moves camera distance as focal length widens so the subject stays
    locked at exact `fill_ratio` while the background warps dramatically.
    """
    center = get_hierarchy_bounds(subject)["center"]
    span = max(1, end_frame - start_frame)
    for f in range(start_frame, end_frame + 1):
        u = (f - start_frame) / span
        t = u * u * (3.0 - 2.0 * u)
        lens = lens_start + (lens_end - lens_start) * t
        dist = compute_framing_distance(subject, lens=lens, fill_ratio=fill_ratio, aspect=aspect)
        pos = orbit_position(center, dist, azimuth_deg, elevation_deg)
        rig["cam"].location = pos
        rig["cam"].keyframe_insert(data_path="location", frame=f)
        rig["aim"].location = center
        rig["aim"].keyframe_insert(data_path="location", frame=f)
        rig["focus"].location = center
        rig["focus"].keyframe_insert(data_path="location", frame=f)
        rig["data"].lens = lens
        rig["data"].keyframe_insert(data_path="lens", frame=f)


def add_static_rack_focus(
    rig: dict,
    subject,
    fg_focus_point,
    start_frame: int,
    end_frame: int,
    azimuth_deg: float = -22.0,
    elevation_deg: float = 18.0,
    lens: float = 65.0,
    fill_ratio: float = 0.45,
    fstop: float = 1.6,
    aspect: float = 16.0 / 9.0,
):
    """
    Archetype 3 — PRESTIGE LOCKED-TRIPOD RACK FOCUS (Zero fake wiggle!).
    Camera stays monumentally still while only the f/1.6 optical focus plane
    glides smoothly from `fg_focus_point` onto the hero subject.
    """
    center = get_hierarchy_bounds(subject)["center"]
    dist = compute_framing_distance(subject, lens=lens, fill_ratio=fill_ratio, aspect=aspect)
    pos = orbit_position(center, dist, azimuth_deg, elevation_deg)
    fg = Vector(fg_focus_point)
    span = max(1, end_frame - start_frame)

    for f in range(start_frame, end_frame + 1):
        u = (f - start_frame) / span
        t = u * u * (3.0 - 2.0 * u)
        foc = fg.lerp(center, t)
        rig["cam"].location = pos
        rig["cam"].keyframe_insert(data_path="location", frame=f)
        rig["aim"].location = center
        rig["aim"].keyframe_insert(data_path="location", frame=f)
        rig["focus"].location = foc
        rig["focus"].keyframe_insert(data_path="location", frame=f)
        rig["data"].lens = lens
        rig["data"].keyframe_insert(data_path="lens", frame=f)
        rig["data"].dof.aperture_fstop = fstop
        rig["data"].dof.keyframe_insert(data_path="aperture_fstop", frame=f)


def add_light_sweep_tableau(
    rig: dict,
    subject,
    light_obj,
    start_frame: int,
    end_frame: int,
    azimuth_deg: float = 0.0,
    elevation_deg: float = 14.0,
    lens: float = 55.0,
    fill_ratio: float = 0.42,
    light_az_start: float = -75.0,
    light_az_end: float = 75.0,
    light_radius: float = 0.75,
    light_height: float = 0.45,
    aspect: float = 16.0 / 9.0,
):
    """
    Archetype 4 — APPLE DARK-MODE LIGHT-SWEEP TABLEAU.
    Camera stays locked in sculptural symmetry while ONLY a sculpted key/rim
    light arcs cleanly across the hardware silhouette.
    """
    center = get_hierarchy_bounds(subject)["center"]
    dist = compute_framing_distance(subject, lens=lens, fill_ratio=fill_ratio, aspect=aspect)
    pos = orbit_position(center, dist, azimuth_deg, elevation_deg)
    span = max(1, end_frame - start_frame)

    for f in range(start_frame, end_frame + 1):
        u = (f - start_frame) / span
        t = u * u * (3.0 - 2.0 * u)
        laz = math.radians(light_az_start + (light_az_end - light_az_start) * t)
        lpos = Vector((center.x + light_radius * math.sin(laz), center.y + light_radius * math.cos(laz), center.z + light_height))
        light_obj.location = lpos
        light_obj.rotation_euler = (center - lpos).to_track_quat("-Z", "Y").to_euler()
        light_obj.keyframe_insert(data_path="location", frame=f)
        light_obj.keyframe_insert(data_path="rotation_euler", frame=f)

        if f in (start_frame, end_frame):
            rig["cam"].location = pos
            rig["cam"].keyframe_insert(data_path="location", frame=f)
            rig["aim"].location = center
            rig["aim"].keyframe_insert(data_path="location", frame=f)
            rig["focus"].location = center
            rig["focus"].keyframe_insert(data_path="location", frame=f)
            rig["data"].lens = lens
            rig["data"].keyframe_insert(data_path="lens", frame=f)


def add_top_down_twist(
    rig: dict,
    subject,
    start_frame: int,
    end_frame: int,
    lens: float = 50.0,
    fill_start: float = 0.58,
    fill_end: float = 0.40,
    twist_deg: float = 22.0,
    aspect: float = 16.0 / 9.0,
):
    """
    Archetype 5 — ARCHITECTURAL GOD'S-EYE OVERHEAD TWIST (Dieter Rams / Fincher).
    Clean zenith overhead symmetry slowly twisting & pulling back to reveal geometry.
    """
    center = get_hierarchy_bounds(subject)["center"]
    d0 = compute_framing_distance(subject, lens=lens, fill_ratio=fill_start, aspect=aspect)
    d1 = compute_framing_distance(subject, lens=lens, fill_ratio=fill_end, aspect=aspect)
    span = max(1, end_frame - start_frame)
    for f in range(start_frame, end_frame + 1):
        u = (f - start_frame) / span
        t = u * u * (3.0 - 2.0 * u)
        d = d0 + (d1 - d0) * t
        az = -twist_deg * 0.5 + twist_deg * t
        pos = orbit_position(center, d, az, 84.0)
        rig["cam"].location = pos
        rig["cam"].keyframe_insert(data_path="location", frame=f)
        rig["aim"].location = center
        rig["aim"].keyframe_insert(data_path="location", frame=f)
        rig["focus"].location = center
        rig["focus"].keyframe_insert(data_path="location", frame=f)
        rig["data"].lens = lens
        rig["data"].keyframe_insert(data_path="lens", frame=f)


def add_pendulum_parallax(
    rig: dict,
    subject,
    start_frame: int,
    end_frame: int,
    az_start: float = -38.0,
    az_end: float = 28.0,
    elevation_deg: float = 10.0,
    lens: float = 60.0,
    fill_ratio: float = 0.46,
    aspect: float = 16.0 / 9.0,
):
    """
    Archetype 6 — LOW-ANGLE PENDULUM PARALLAX GLIDE.
    Sweeps laterally along a low horizon arc so foreground & background slide in depth.
    """
    center = get_hierarchy_bounds(subject)["center"]
    dist = compute_framing_distance(subject, lens=lens, fill_ratio=fill_ratio, aspect=aspect)
    c0 = orbit_position(center, dist, az_start, elevation_deg)
    c1 = orbit_position(center, dist, az_end, elevation_deg + 4.0)
    add_choreographed_shot(
        rig, start_frame=start_frame, end_frame=end_frame,
        cam_start=c0, cam_end=c1, aim_start=center, aim_end=center,
        lens_start=lens, lens_end=lens, arc_height=0.0, arc_lateral=dist * 0.08,
        ramp="smooth_dolly", breathing=0.002,
    )


def add_whip_match_cut(
    rig: dict,
    subject,
    shot_a_start: int,
    cut_frame: int,
    shot_b_end: int,
    az_a: tuple[float, float] = (-40.0, 12.0),
    az_b: tuple[float, float] = (18.0, 58.0),
    el_a: float = 20.0,
    el_b: float = 34.0,
    lens: float = 55.0,
    fill_a: float = 0.56,
    fill_b: float = 0.42,
    aspect: float = 16.0 / 9.0,
):
    """
    Archetype 7 — VELOCITY-MATCHED WHIP CUT (Dopamine Reels / Commercials).
    Ramps OUT fast on Shot A (`hover_whip_out`) and ramps IN fast in the SAME
    rotational direction on Shot B (`whip_in_settle`) with 180-deg shutter blur
    so the cut feels physically motivated and seamless instead of abrupt.
    """
    center = get_hierarchy_bounds(subject)["center"]
    da = compute_framing_distance(subject, lens=lens, fill_ratio=fill_a, aspect=aspect)
    db = compute_framing_distance(subject, lens=lens, fill_ratio=fill_b, aspect=aspect)
    add_choreographed_shot(
        rig, start_frame=shot_a_start, end_frame=cut_frame,
        cam_start=orbit_position(center, da, az_a[0], el_a),
        cam_end=orbit_position(center, da, az_a[1], el_a),
        aim_start=center, aim_end=center, lens_start=lens, lens_end=lens,
        ramp="hover_whip_out", breathing=0.001,
    )
    mark_cut_boundary(rig, cut_frame)
    add_choreographed_shot(
        rig, start_frame=cut_frame + 1, end_frame=shot_b_end,
        cam_start=orbit_position(center, db, az_b[0], el_b),
        cam_end=orbit_position(center, db, az_b[1], el_b),
        aim_start=center, aim_end=center, lens_start=lens, lens_end=lens,
        ramp="whip_in_settle", breathing=0.002,
    )
