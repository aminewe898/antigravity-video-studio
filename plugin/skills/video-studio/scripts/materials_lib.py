#!/usr/bin/env python3
"""
Video Studio v2 — Global Photorealistic PBR Material Library (Blender 5)
Provides physically consistent, warm, tactile materials across all shots
of a production (Persistent Visual Identity):
  Metals  : obsidian_titanium, natural_titanium, champagne_bronze
  Optics  : sapphire_glass, matte_baffle, photon_core
  Surfaces: honed_basalt, warm_travertine, oiled_walnut, archival_paper
"""

import bpy


def _fresh_bsdf(name: str):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nt, bsdf, out


def get_material(preset: str, name: str | None = None, **kwargs) -> bpy.types.Material:
    builders = {
        "obsidian_titanium": make_obsidian_titanium,
        "natural_titanium": make_natural_titanium,
        "champagne_bronze": make_champagne_bronze,
        "sapphire_glass": make_sapphire_glass,
        "matte_baffle": make_matte_baffle,
        "photon_core": make_photon_core,
        "honed_basalt": make_honed_basalt,
        "warm_travertine": make_warm_travertine,
        "oiled_walnut": make_oiled_walnut,
        "archival_paper": make_archival_paper,
    }
    if preset not in builders:
        raise ValueError(f"Unknown material preset '{preset}'. Available: {sorted(builders)}")
    return builders[preset](name=name or f"VS_{preset}", **kwargs)


def make_obsidian_titanium(name="VS_obsidian_titanium"):
    mat, nt, bsdf, _ = _fresh_bsdf(name)
    bsdf.inputs["Base Color"].default_value = (0.042, 0.039, 0.037, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.96
    bsdf.inputs["Anisotropic"].default_value = 0.50
    bsdf.inputs["Coat Weight"].default_value = 0.18
    bsdf.inputs["Coat Roughness"].default_value = 0.14
    _attach_micro_grain(nt, bsdf, scale=(20.0, 20.0, 5.0), noise_scale=28.0, r_min=0.16, r_max=0.30, bump_str=0.025)
    return mat


def make_natural_titanium(name="VS_natural_titanium"):
    mat, nt, bsdf, _ = _fresh_bsdf(name)
    bsdf.inputs["Base Color"].default_value = (0.58, 0.55, 0.51, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.95
    bsdf.inputs["Anisotropic"].default_value = 0.55
    bsdf.inputs["Coat Weight"].default_value = 0.12
    _attach_micro_grain(nt, bsdf, scale=(24.0, 24.0, 6.0), noise_scale=30.0, r_min=0.18, r_max=0.32, bump_str=0.022)
    return mat


def make_champagne_bronze(name="VS_champagne_bronze"):
    mat, _, bsdf, _ = _fresh_bsdf(name)
    bsdf.inputs["Base Color"].default_value = (0.64, 0.43, 0.25, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.18
    return mat


def make_sapphire_glass(name="VS_sapphire_glass"):
    mat, _, bsdf, _ = _fresh_bsdf(name)
    bsdf.inputs["Base Color"].default_value = (0.90, 0.88, 0.86, 1.0)
    bsdf.inputs["Transmission Weight"].default_value = 0.96
    bsdf.inputs["IOR"].default_value = 1.76
    bsdf.inputs["Roughness"].default_value = 0.02
    bsdf.inputs["Coat Weight"].default_value = 0.25
    bsdf.inputs["Coat Roughness"].default_value = 0.02
    return mat


def make_matte_baffle(name="VS_matte_baffle"):
    mat, _, bsdf, _ = _fresh_bsdf(name)
    bsdf.inputs["Base Color"].default_value = (0.006, 0.0055, 0.005, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    return mat


def make_photon_core(name="VS_photon_core", strength: float = 9.0, color=(1.0, 0.46, 0.12, 1.0)):
    mat, _, bsdf, _ = _fresh_bsdf(name)
    bsdf.inputs["Base Color"].default_value = (0.02, 0.01, 0.005, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.10
    bsdf.inputs["Emission Color"].default_value = color
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def make_honed_basalt(name="VS_honed_basalt"):
    mat, nt, bsdf, _ = _fresh_bsdf(name)
    bsdf.inputs["Base Color"].default_value = (0.0045, 0.0042, 0.0038, 1.0)
    bsdf.inputs["Specular IOR Level"].default_value = 0.08
    _attach_micro_grain(nt, bsdf, scale=(1.0, 1.0, 1.0), noise_scale=28.0, r_min=0.55, r_max=0.78, bump_str=0.04)
    return mat


def make_warm_travertine(name="VS_warm_travertine"):
    mat, nt, bsdf, _ = _fresh_bsdf(name)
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
    ramp.color_ramp.elements[0].color = (0.048, 0.042, 0.036, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.095, 0.084, 0.072, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_oiled_walnut(name="VS_oiled_walnut"):
    mat, nt, bsdf, _ = _fresh_bsdf(name)
    bsdf.inputs["Specular IOR Level"].default_value = 0.32
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.5, 9.0, 1.5)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Distortion"].default_value = 1.4
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.045, 0.028, 0.018, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.115, 0.072, 0.044, 1.0)
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = 0.36
    rmap.inputs["To Max"].default_value = 0.62
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_archival_paper(name="VS_archival_paper", rgba=(0.88, 0.83, 0.75, 1.0)):
    mat, _, bsdf, _ = _fresh_bsdf(name)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.82
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    return mat


def _attach_micro_grain(nt, bsdf, scale, noise_scale, r_min, r_max, bump_str):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.65
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["From Min"].default_value = 0.25
    rmap.inputs["From Max"].default_value = 0.75
    rmap.inputs["To Min"].default_value = r_min
    rmap.inputs["To Max"].default_value = r_max
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.0015
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
