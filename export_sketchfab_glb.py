"""Export H2_ICE_WaterReactor_Infographic.blend (80 CAD parts only) to a clean,
Sketchfab-compatible uncompressed glTF 2.0 (.glb) with optimized vertex budget."""

import os
import bpy

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
BLEND_IN = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Infographic.blend")
GLB_OUT = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Powertrain.glb")

bpy.ops.wm.open_mainfile(filepath=BLEND_IN)

# Select only the 80 CAD powertrain meshes (exclude studio backdrop, lights, camera)
bpy.ops.object.select_all(action="DESELECT")
selected = 0
total_verts_before = 0
total_verts_after = 0

for obj in bpy.data.objects:
    if obj.type == "MESH" and obj.name != "Studio_Cyclorama":
        obj.hide_viewport = False
        obj.hide_render = False
        n_verts = len(obj.data.vertices)
        total_verts_before += n_verts

        # Remove EdgeSplit on high-poly meshes & optimize ultra-dense CAD tessellations
        # so Sketchfab's server-side processor handles the uncompressed GLB smoothly.
        if n_verts > 45000:
            for m in list(obj.modifiers):
                if m.type == "EDGE_SPLIT":
                    obj.modifiers.remove(m)
            ratio = max(0.10, min(0.40, 22000.0 / float(n_verts)))
            dec = obj.modifiers.new(name="SketchfabDecimate", type="DECIMATE")
            dec.decimate_type = "COLLAPSE"
            dec.ratio = ratio
            print(f"[Decimate] {obj.name}: {n_verts:,} verts -> ratio {ratio:.3f}", flush=True)

        obj.select_set(True)
        selected += 1
    else:
        obj.select_set(False)

# Make every material clean standard glTF 2.0 Principled BSDF (remove Cycles-only nodes)
for mat in bpy.data.materials:
    nt = mat.node_tree
    if not nt:
        continue
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if not bsdf or not out:
        continue

    # Remove bump/noise/lightpath links that can produce non-standard glTF shader graphs
    for lnk in list(nt.links):
        nt.links.remove(lnk)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Reset exotic Cycles-only inputs to safe glTF defaults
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

# Export standard uncompressed glTF 2.0 (.glb) — zero Draco extension for 100% Sketchfab compatibility
bpy.ops.export_scene.gltf(
    filepath=GLB_OUT,
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_normals=True,
    export_materials="EXPORT",
    export_draco_mesh_compression_enable=False,
)

deps = bpy.context.evaluated_depsgraph_get()
for obj in bpy.context.selected_objects:
    ev = obj.evaluated_get(deps)
    total_verts_after += len(ev.to_mesh().vertices)
    ev.to_mesh_clear()

print(
    f"[GLB Export] Exported {selected} meshes | verts: {total_verts_before:,} -> {total_verts_after:,} | "
    f"size: {os.path.getsize(GLB_OUT):,} bytes -> {GLB_OUT}",
    flush=True,
)
