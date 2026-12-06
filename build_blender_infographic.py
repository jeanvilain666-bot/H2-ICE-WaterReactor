r"""Build a photorealistic Blender 5.0 Cycles studio scene + hero render for H2_ICE_WaterReactor.

Run via:
  "D:\United File\NEED\Blender Foundation\Blender 5.0\blender.exe" --background --python build_blender_infographic.py
"""

import json
import math
import os
import sys

import bpy
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
MANIFEST_PATH = os.path.join(OUT_DIR, "blender_export", "scene_manifest.json")
BLEND_OUT = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Infographic.blend")
HERO_PNG = os.path.join(OUT_DIR, "blender_export", "H2_ICE_Blender_Hero_Render.png")
ANCHORS_JSON = os.path.join(OUT_DIR, "blender_export", "callout_anchors_2d.json")


def set_in(node, name, val):
    if name in node.inputs:
        node.inputs[name].default_value = val


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_pbr_material(mkey: str, fallback_rgb):
    mat = bpy.data.materials.new(name=f"Mat_{mkey}")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)

    # Subtle procedural micro-roughness/bump helper
    def add_micro_bump(scale=120.0, strength=0.05):
        tc = nodes.new("ShaderNodeTexCoord")
        tc.location = (-680, -240)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.location = (-460, -240)
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 6.0
        bump = nodes.new("ShaderNodeBump")
        bump.location = (-220, -240)
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = 0.002
        links.new(tc.outputs["Object"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Material library tailored to H2_ICE_WaterReactor engineering materials
    is_glass = False
    glass_tint = (0.88, 0.95, 1.0, 1.0)

    if mkey == "stainless_316":
        set_in(bsdf, "Base Color", (0.76, 0.79, 0.83, 1.0))
        set_in(bsdf, "Metallic", 0.96)
        set_in(bsdf, "Roughness", 0.22)
        set_in(bsdf, "Anisotropic", 0.35)
        add_micro_bump(scale=260.0, strength=0.02)
    elif mkey == "machined_alu":
        set_in(bsdf, "Base Color", (0.80, 0.83, 0.87, 1.0))
        set_in(bsdf, "Metallic", 0.94)
        set_in(bsdf, "Roughness", 0.19)
        add_micro_bump(scale=220.0, strength=0.025)
    elif mkey == "cast_alu":
        set_in(bsdf, "Base Color", (0.64, 0.67, 0.71, 1.0))
        set_in(bsdf, "Metallic", 0.86)
        set_in(bsdf, "Roughness", 0.38)
        add_micro_bump(scale=420.0, strength=0.06)
    elif mkey == "al_pellets":
        set_in(bsdf, "Base Color", (0.72, 0.76, 0.80, 1.0))
        set_in(bsdf, "Metallic", 0.90)
        set_in(bsdf, "Roughness", 0.30)
        add_micro_bump(scale=300.0, strength=0.05)
    elif mkey == "forged_steel":
        set_in(bsdf, "Base Color", (0.42, 0.45, 0.49, 1.0))
        set_in(bsdf, "Metallic", 0.95)
        set_in(bsdf, "Roughness", 0.26)
    elif mkey == "cast_iron":
        set_in(bsdf, "Base Color", (0.20, 0.22, 0.25, 1.0))
        set_in(bsdf, "Metallic", 0.80)
        set_in(bsdf, "Roughness", 0.48)
        add_micro_bump(scale=480.0, strength=0.07)
    elif mkey == "frame_steel":
        set_in(bsdf, "Base Color", (0.032, 0.038, 0.048, 1.0))
        set_in(bsdf, "Metallic", 0.40)
        set_in(bsdf, "Roughness", 0.48)
        add_micro_bump(scale=350.0, strength=0.03)
    elif mkey in ("rubber", "coil_black"):
        set_in(bsdf, "Base Color", (0.04, 0.045, 0.05, 1.0))
        set_in(bsdf, "Metallic", 0.0)
        set_in(bsdf, "Roughness", 0.72 if mkey == "rubber" else 0.40)
    elif mkey == "brass":
        set_in(bsdf, "Base Color", (0.86, 0.66, 0.22, 1.0))
        set_in(bsdf, "Metallic", 0.98)
        set_in(bsdf, "Roughness", 0.17)
    elif mkey == "sintered_bronze":
        set_in(bsdf, "Base Color", (0.68, 0.40, 0.18, 1.0))
        set_in(bsdf, "Metallic", 0.85)
        set_in(bsdf, "Roughness", 0.52)
        add_micro_bump(scale=900.0, strength=0.14)
    elif mkey == "anodized_blue":
        set_in(bsdf, "Base Color", (0.05, 0.36, 0.78, 1.0))
        set_in(bsdf, "Metallic", 0.86)
        set_in(bsdf, "Roughness", 0.23)
        set_in(bsdf, "Coat Weight", 0.35)
    elif mkey == "anodized_red":
        set_in(bsdf, "Base Color", (0.72, 0.08, 0.10, 1.0))
        set_in(bsdf, "Metallic", 0.84)
        set_in(bsdf, "Roughness", 0.24)
        set_in(bsdf, "Coat Weight", 0.35)
    elif mkey == "anodized_green":
        set_in(bsdf, "Base Color", (0.05, 0.55, 0.28, 1.0))
        set_in(bsdf, "Metallic", 0.84)
        set_in(bsdf, "Roughness", 0.24)
        set_in(bsdf, "Coat Weight", 0.35)
    elif mkey == "exhaust_ss":
        set_in(bsdf, "Base Color", (0.66, 0.55, 0.43, 1.0))
        set_in(bsdf, "Metallic", 0.92)
        set_in(bsdf, "Roughness", 0.28)
        add_micro_bump(scale=200.0, strength=0.03)
    elif mkey == "ceramic_white":
        set_in(bsdf, "Base Color", (0.92, 0.93, 0.95, 1.0))
        set_in(bsdf, "Metallic", 0.0)
        set_in(bsdf, "Roughness", 0.14)
        set_in(bsdf, "Coat Weight", 0.5)
    elif mkey == "cutaway_red":
        set_in(bsdf, "Base Color", (0.85, 0.10, 0.12, 1.0))
        set_in(bsdf, "Metallic", 0.15)
        set_in(bsdf, "Roughness", 0.32)
    elif mkey in ("acrylic_clear", "glass_clear"):
        is_glass = True
        glass_tint = (0.90, 0.96, 1.0, 1.0)
        set_in(bsdf, "Base Color", glass_tint)
        set_in(bsdf, "Metallic", 0.0)
        set_in(bsdf, "Roughness", 0.04)
        set_in(bsdf, "IOR", 1.49)
        set_in(bsdf, "Transmission Weight", 0.94)
    elif mkey == "water_blue":
        is_glass = True
        glass_tint = (0.14, 0.62, 0.94, 1.0)
        set_in(bsdf, "Base Color", glass_tint)
        set_in(bsdf, "Metallic", 0.0)
        set_in(bsdf, "Roughness", 0.03)
        set_in(bsdf, "IOR", 1.333)
        set_in(bsdf, "Transmission Weight", 0.85)
    else:
        r, g, b = fallback_rgb
        set_in(bsdf, "Base Color", (r, g, b, 1.0))
        set_in(bsdf, "Metallic", 0.5)
        set_in(bsdf, "Roughness", 0.35)

    if is_glass:
        # Architectural glass trick: let shadow/diffuse rays pass cleanly so internals stay bright!
        lp = nodes.new("ShaderNodeLightPath")
        lp.location = (-220, 260)
        transp = nodes.new("ShaderNodeBsdfTransparent")
        transp.location = (0, 240)
        transp.inputs["Color"].default_value = glass_tint
        mix = nodes.new("ShaderNodeMixShader")
        mix.location = (300, 100)
        links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
        links.new(bsdf.outputs["BSDF"], mix.inputs[1])
        links.new(transp.outputs["BSDF"], mix.inputs[2])
        links.new(mix.outputs["Shader"], out.inputs["Surface"])
    else:
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    return mat


def create_studio_backdrop():
    """Create a dark-slate curved studio cyclorama + satin reflective floor."""
    col = bpy.data.collections.new("00_Studio_Environment")
    bpy.context.scene.collection.children.link(col)

    # Seamless cyclorama curve (from front floor Y=-2.2 to back Y=+2.4, curving smoothly up to Z=+2.4)
    mesh = bpy.data.meshes.new("Studio_Cyclorama")
    obj = bpy.data.objects.new("Studio_Cyclorama", mesh)
    col.objects.link(obj)

    width = 9.0
    xs = [-width * 0.5, width * 0.5]
    profile = [
        (-2.8, 0.0),
        (1.2, 0.0),
    ]
    # Smooth quarter-circle fillet R=1.2m from Y=1.2..2.4, Z=0..1.2
    for step in range(1, 17):
        ang = (step / 16.0) * (math.pi * 0.5)
        py = 1.2 + 1.2 * math.sin(ang)
        pz = 1.2 - 1.2 * math.cos(ang)
        profile.append((py, pz))
    profile.append((2.4, 3.2))

    verts = []
    faces = []
    for py, pz in profile:
        verts.append((xs[0], py, pz))
        verts.append((xs[1], py, pz))
    for i in range(len(profile) - 1):
        v0 = i * 2
        faces.append((v0, v0 + 1, v0 + 3, v0 + 2))

    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))

    mat = bpy.data.materials.new("Mat_Studio_Cyclorama")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    set_in(bsdf, "Base Color", (0.018, 0.026, 0.042, 1.0))
    set_in(bsdf, "Metallic", 0.12)
    set_in(bsdf, "Roughness", 0.24)
    set_in(bsdf, "Specular IOR Level", 0.50)
    obj.data.materials.append(mat)
    return col


def add_area_light(col, name, location, target, energy, size_x, size_y, color=(1.0, 1.0, 1.0)):
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.shape = "RECTANGLE"
    ldata.size = size_x
    ldata.size_y = size_y
    ldata.color = color
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    col.objects.link(lobj)
    lobj.location = Vector(location)
    direction = Vector(target) - lobj.location
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lobj


def setup_lighting_and_world(studio_col):
    # Subtle dark-navy studio gradient world
    world = bpy.data.worlds.new("StudioWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.015, 0.022, 0.038, 1.0)
    bg.inputs["Strength"].default_value = 0.45

    target = (0.02, 0.0, 0.25)
    # 1. Warm-white overhead softbox key sculpting metallic vessels & cooling fins
    add_area_light(studio_col, "Key_Overhead_Softbox", (-0.55, -1.35, 1.65), target,
                   energy=145.0, size_x=1.8, size_y=1.1, color=(1.0, 0.97, 0.92))
    # 2. Cool cyan-white right fill illuminating translucent water tanks & reactor glass
    add_area_light(studio_col, "Fill_Right_Cool", (1.65, -0.85, 0.85), (0.32, -0.10, 0.26),
                   energy=85.0, size_x=1.4, size_y=0.9, color=(0.72, 0.89, 1.0))
    # 3. Left cutaway detail fill illuminating Flat-4 piston, valves & intercooler
    add_area_light(studio_col, "Fill_Left_Cutaway", (-1.55, -0.95, 0.65), (-0.28, -0.18, 0.26),
                   energy=62.0, size_x=1.1, size_y=0.8, color=(0.94, 0.97, 1.0))
    # 4. Crisp warm-amber rim backlight separating chrome pipes & plenum dome from dark sweep
    add_area_light(studio_col, "Rim_Back_Warm", (0.15, 1.55, 1.15), target,
                   energy=170.0, size_x=2.4, size_y=0.65, color=(1.0, 0.88, 0.72))


def setup_camera(studio_col):
    cdata = bpy.data.cameras.new("HeroCamera")
    cdata.lens = 50.0
    cdata.sensor_width = 36.0
    cdata.clip_start = 0.05
    cdata.clip_end = 50.0
    cam = bpy.data.objects.new("HeroCamera", cdata)
    studio_col.objects.link(cam)
    # Slightly pulled-back front-3/4 hero angle leaving clean dark studio margins for infographic callouts
    cam.location = Vector((-0.26, -2.92, 1.24))
    target = Vector((0.02, -0.02, 0.26))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def configure_cycles():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = 2400
    scene.render.resolution_y = 1350
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    # Try GPU acceleration first, gracefully fall back to CPU
    used_device = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for dev_type in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = dev_type
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == dev_type]
                if gpus:
                    for d in prefs.devices:
                        d.use = (d.type == dev_type)
                    scene.cycles.device = "GPU"
                    used_device = f"GPU ({dev_type}: {gpus[0].name})"
                    break
            except Exception:
                continue
    except Exception:
        pass

    if used_device == "CPU":
        scene.cycles.device = "CPU"

    scene.cycles.samples = 72 if used_device.startswith("GPU") else 48
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 8

    # Filmic / AgX color management
    for vt in ("AgX", "Filmic"):
        try:
            scene.view_settings.view_transform = vt
            if vt == "AgX":
                try:
                    scene.view_settings.look = "AgX - Medium High Contrast"
                except Exception:
                    pass
            break
        except Exception:
            continue
    scene.view_settings.exposure = -0.08
    print(f"[Cycles] Configured device={used_device}, samples={scene.cycles.samples}", flush=True)


def main():
    clear_scene()
    manifest = json.load(open(MANIFEST_PATH, "r", encoding="utf-8"))

    studio_col = create_studio_backdrop()
    setup_lighting_and_world(studio_col)
    cam = setup_camera(studio_col)

    sub_cols = {}
    mat_cache = {}
    imported_count = 0

    for item in manifest["objects"]:
        name = item["name"]
        sub = item["subassembly"]
        # Skip FreeCAD origin datum planes
        if sub == "Root" or name.startswith(("XY_Plane", "XZ_Plane", "YZ_Plane")):
            continue

        if sub not in sub_cols:
            c = bpy.data.collections.new(sub)
            bpy.context.scene.collection.children.link(c)
            sub_cols[sub] = c
        target_col = sub_cols[sub]

        bpy.ops.wm.obj_import(
            filepath=item["mesh_file"],
            global_scale=0.001,
            forward_axis="Y",
            up_axis="Z",
        )
        new_objs = list(bpy.context.selected_objects)
        if not new_objs:
            continue

        mkey = item["material_key"]
        if mkey not in mat_cache:
            mat_cache[mkey] = make_pbr_material(mkey, item["rgb"])
        mat = mat_cache[mkey]

        for obj in new_objs:
            obj.name = name
            # Move into subassembly collection
            for c in list(obj.users_collection):
                c.objects.unlink(obj)
            target_col.objects.link(obj)

            if obj.type == "MESH":
                mesh = obj.data
                mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
                mesh.update()
                mod = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
                mod.split_angle = math.radians(32.0)
                mod.use_edge_angle = True
                obj.data.materials.clear()
                obj.data.materials.append(mat)
        imported_count += 1

    print(f"[Blender] Imported {imported_count} CAD parts across {len(sub_cols)} subassemblies.", flush=True)

    # Verify imported world bounds (sanity check orientation & meter scale)
    all_meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name != "Studio_Cyclorama"]
    xs, ys, zs = [], [], []
    for o in all_meshes:
        for corner in o.bound_box:
            wc = o.matrix_world @ Vector(corner)
            xs.append(wc.x); ys.append(wc.y); zs.append(wc.z)
    print(
        f"[Bounds m] X=[{min(xs):.3f}, {max(xs):.3f}] Y=[{min(ys):.3f}, {max(ys):.3f}] Z=[{min(zs):.3f}, {max(zs):.3f}]",
        flush=True,
    )

    configure_cycles()

    # Project exact 3D subsystem anchor coordinates (in meters) into camera 2D normalized image coords!
    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    anchor_defs = {
        "1_any_water_tank":       (0.465, -0.205, 0.290),
        "2_al_h2o_reactor":       (0.315,  0.145, 0.340),
        "3_condenser_selector":   (0.185, -0.170, 0.285),
        "4_buffer_booster":       (0.042, -0.245, 0.295),
        "5_arrestor_meyer_valve": (-0.040, -0.120, 0.455),
        "6_plenum_turbo_egr":     (-0.220,  0.020, 0.455),
        "7_cutaway_boxer_di":     (-0.295, -0.240, 0.265),
        "8_clean_mist_tank":      (0.285, -0.335, 0.170),
    }
    projected = {}
    for k, xyz in anchor_defs.items():
        co_2d = world_to_camera_view(scene, cam, Vector(xyz))
        # Image pixel coords (origin top-left for Pillow)
        px = co_2d.x * scene.render.resolution_x
        py = (1.0 - co_2d.y) * scene.render.resolution_y
        projected[k] = {"world_m": list(xyz), "u": round(co_2d.x, 4), "v": round(co_2d.y, 4), "px": round(px, 1), "py": round(py, 1)}

    with open(ANCHORS_JSON, "w", encoding="utf-8") as fp:
        json.dump({
            "resolution": [scene.render.resolution_x, scene.render.resolution_y],
            "anchors": projected,
        }, fp, indent=2)
    print(f"[Anchors] Saved 2D camera projections -> {ANCHORS_JSON}", flush=True)

    # Save native .blend file first so user has it regardless
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[Saved .blend] {BLEND_OUT} ({os.path.getsize(BLEND_OUT):,} bytes)", flush=True)

    # Render Cycles hero PNG
    scene.render.filepath = HERO_PNG
    bpy.ops.render.render(write_still=True)
    print(f"[Rendered Hero] {HERO_PNG} ({os.path.getsize(HERO_PNG):,} bytes)", flush=True)


main()
