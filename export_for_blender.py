"""Export H2_ICE_WaterReactor_Powertrain.FCStd into clean high-res OBJ meshes + material manifest for Blender 5.0."""

import json
import os
import FreeCAD
import MeshPart

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
FCSTD_PATH = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Powertrain.FCStd")
MACRO_PATH = os.path.join(OUT_DIR, "Apply_H2_ICE_Colors.FCMacro")
MESH_DIR = os.path.join(OUT_DIR, "blender_export", "meshes")
MANIFEST_PATH = os.path.join(OUT_DIR, "blender_export", "scene_manifest.json")

os.makedirs(MESH_DIR, exist_ok=True)


def load_macro_styles(macro_file):
    ns = {}
    with open(macro_file, "r", encoding="utf-8") as fp:
        for line in fp.read().splitlines():
            if line.startswith("MAT_STYLES = ") or line.startswith("COLOR_LOG = "):
                exec(line, ns)
    return ns.get("MAT_STYLES", {}), ns.get("COLOR_LOG", {})


def export_all():
    mat_styles, color_log = load_macro_styles(MACRO_PATH)
    doc = FreeCAD.openDocument(FCSTD_PATH)

    # Map objects to subassembly group names
    sub_map = {}
    for obj in doc.Objects:
        if obj.TypeId == "App::Part":
            for ch in getattr(obj, "Group", []):
                sub_map[ch.Name] = obj.Label or obj.Name

    # Clean stale meshes
    for fn in os.listdir(MESH_DIR):
        if fn.lower().endswith(".obj"):
            os.remove(os.path.join(MESH_DIR, fn))

    exported = []
    for obj in doc.Objects:
        if obj.TypeId in ("App::Part", "App::DocumentObjectGroup", "Spreadsheet::Sheet"):
            continue
        if not hasattr(obj, "Shape") or obj.Shape is None or obj.Shape.isNull():
            continue
        if len(obj.Shape.Faces) == 0:
            continue

        shape = obj.Shape.copy()
        gpl = obj.getGlobalPlacement() if hasattr(obj, "getGlobalPlacement") else obj.Placement
        rel = gpl * obj.Placement.inverse()
        if not rel.isIdentity():
            shape.transformShape(rel.toMatrix())

        bb = shape.BoundBox
        diag = max(10.0, bb.DiagonalLength)
        lin_defl = max(0.06, min(0.35, diag * 0.0012))

        mesh = MeshPart.meshFromShape(
            Shape=shape,
            LinearDeflection=lin_defl,
            AngularDeflection=0.22,
            Relative=False,
        )
        obj_file = os.path.join(MESH_DIR, f"{obj.Name}.obj")
        mesh.write(obj_file)

        mkey = color_log.get(obj.Name, "cast_alu")
        rgb, transp = mat_styles.get(mkey, ((0.65, 0.70, 0.75), 0))
        exported.append({
            "name": obj.Name,
            "label": obj.Label,
            "subassembly": sub_map.get(obj.Name, "Root"),
            "material_key": mkey,
            "rgb": list(rgb),
            "transparency": int(transp),
            "mesh_file": obj_file,
            "bbox_mm": [
                round(bb.XMin, 2), round(bb.YMin, 2), round(bb.ZMin, 2),
                round(bb.XMax, 2), round(bb.YMax, 2), round(bb.ZMax, 2),
            ],
            "center_mm": [round(bb.Center.x, 2), round(bb.Center.y, 2), round(bb.Center.z, 2)],
            "facets": int(mesh.CountFacets),
        })

    with open(MANIFEST_PATH, "w", encoding="utf-8") as fp:
        json.dump({"units": "mm", "object_count": len(exported), "objects": exported}, fp, indent=2)

    print(f"[Blender Export] Exported {len(exported)} high-res OBJ meshes -> {MESH_DIR}", flush=True)
    print(f"[Manifest]       {MANIFEST_PATH}", flush=True)
    FreeCAD.closeDocument(doc.Name)


export_all()
