"""Export H2_ICE_WaterReactor_Infographic.blend (80 CAD parts only, no studio backdrop) to a single Sketchfab-ready .glb."""

import os
import bpy

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
BLEND_IN = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Infographic.blend")
GLB_OUT = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Powertrain.glb")

bpy.ops.wm.open_mainfile(filepath=BLEND_IN)

# Hide & deselect studio cyclorama, lights, and camera; select only the 80 CAD powertrain meshes
bpy.ops.object.select_all(action="DESELECT")
selected = 0
for obj in bpy.data.objects:
    if obj.type == "MESH" and obj.name != "Studio_Cyclorama":
        obj.hide_viewport = False
        obj.hide_render = False
        obj.select_set(True)
        selected += 1
    else:
        obj.select_set(False)

# Simplify transparent glass materials slightly for glTF 2.0 KHR_materials_transmission + Alpha blend compatibility
for mat in bpy.data.materials:
    if mat.name in ("Mat_acrylic_clear", "Mat_glass_clear", "Mat_water_blue"):
        nt = mat.node_tree
        if not nt:
            continue
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if bsdf and out:
            # Direct BSDF -> Output so glTF exporter reads Metallic/Roughness/Transmission/Alpha cleanly
            for lnk in list(nt.links):
                if lnk.to_node == out and lnk.to_socket.name == "Surface":
                    nt.links.remove(lnk)
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
            if "Alpha" in bsdf.inputs:
                bsdf.inputs["Alpha"].default_value = 0.32 if "water" not in mat.name else 0.48

bpy.ops.export_scene.gltf(
    filepath=GLB_OUT,
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_normals=True,
    export_materials="EXPORT",
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=6,
)
print(f"[GLB Export] Exported {selected} meshes -> {GLB_OUT} ({os.path.getsize(GLB_OUT):,} bytes)", flush=True)
