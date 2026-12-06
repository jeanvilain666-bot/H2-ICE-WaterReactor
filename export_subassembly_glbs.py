"""Export 3 standalone, origin-centered, Sketchfab-ready uncompressed GLB hero modules
from H2_ICE_WaterReactor_Infographic.blend so each orbits cleanly around its own center."""

import os
import struct
import json
import bpy
from mathutils import Vector

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
BLEND_IN = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Infographic.blend")
SUB_GLB_DIR = os.path.join(OUT_DIR, "glb_subassemblies")
os.makedirs(SUB_GLB_DIR, exist_ok=True)

MODULES = {
    "H2_ICE_Flat4_Boxer_Cutaway_Engine.glb": {
        "collections": {
            "_02_Flat4_EngineBlock_And_Crankcase",
            "_03_Rotating_Assembly_Crank_Pistons",
            "_04_CylinderHeads_Valves_DI_Injectors",
        },
    },
    "Meyer_Plenum_Turbo_EGR_FlowControl.glb": {
        "collections": {
            "_05_Meyer_MixingPlenum_EGR_LinearValve",
        },
    },
    "Al_H2O_6bar_Hydrogen_Reactor_Module.glb": {
        "collections": {
            "_06_Al_H2O_AnyWater_Reactor_Module",
        },
    },
}


def prep_scene_for_sketchfab():
    bpy.ops.wm.open_mainfile(filepath=BLEND_IN)
    # Strip Cycles-only shader links to pure glTF 2.0 Principled BSDF
    for mat in bpy.data.materials:
        nt = mat.node_tree
        if not nt:
            continue
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if not bsdf or not out:
            continue
        for lnk in list(nt.links):
            nt.links.remove(lnk)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        for k in ("Anisotropic", "Coat Weight", "Transmission Weight"):
            if k in bsdf.inputs:
                bsdf.inputs[k].default_value = 0.0
        if mat.name in ("Mat_acrylic_clear", "Mat_glass_clear"):
            if "Alpha" in bsdf.inputs:
                bsdf.inputs["Alpha"].default_value = 0.28
            if "Roughness" in bsdf.inputs:
                bsdf.inputs["Roughness"].default_value = 0.08
        elif mat.name == "Mat_water_blue":
            if "Alpha" in bsdf.inputs:
                bsdf.inputs["Alpha"].default_value = 0.45
            if "Roughness" in bsdf.inputs:
                bsdf.inputs["Roughness"].default_value = 0.06

    # Decimate ultra-dense meshes cleanly
    for obj in bpy.data.objects:
        if obj.type == "MESH" and len(obj.data.vertices) > 45000:
            for m in list(obj.modifiers):
                if m.type == "EDGE_SPLIT":
                    obj.modifiers.remove(m)
            ratio = max(0.10, min(0.40, 22000.0 / float(len(obj.data.vertices))))
            dec = obj.modifiers.new(name="SketchfabDecimate", type="DECIMATE")
            dec.decimate_type = "COLLAPSE"
            dec.ratio = ratio


for filename, cfg in MODULES.items():
    prep_scene_for_sketchfab()
    target_cols = cfg["collections"]
    bpy.ops.object.select_all(action="DESELECT")

    selected_objs = []
    for col in bpy.data.collections:
        if col.name in target_cols:
            for obj in col.objects:
                if obj.type == "MESH":
                    obj.hide_viewport = False
                    obj.hide_render = False
                    obj.select_set(True)
                    selected_objs.append(obj)

    # Center XY at origin and rest bottom cleanly on Z = 0 for Sketchfab orbit camera
    xs, ys, zs = [], [], []
    for obj in selected_objs:
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            xs.append(wc.x); ys.append(wc.y); zs.append(wc.z)
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    zmin = min(zs)
    shift = Vector((-cx, -cy, -zmin))
    for obj in selected_objs:
        obj.location += shift

    out_path = os.path.join(SUB_GLB_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_normals=True,
        export_materials="EXPORT",
        export_draco_mesh_compression_enable=False,
    )

    with open(out_path, "rb") as fp:
        magic, ver, length = struct.unpack("<4sII", fp.read(12))
        clen, _ctype = struct.unpack("<I4s", fp.read(8))
        j = json.loads(fp.read(clen).decode("utf-8"))
    print(
        f"[SubGLB] {filename}: {len(selected_objs)} meshes | {length:,} bytes | "
        f"extReq={j.get('extensionsRequired')}",
        flush=True,
    )
