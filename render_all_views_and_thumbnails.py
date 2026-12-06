r"""
Run via freecadcmd.exe + FreeCADGui.showMainWindow():
1) Re-render freecad_01_iso_hero..freecad_04_al_h2o_reactor + cover_hero_clean.png
2) Re-render freecad_05_exploded_parts.png
3) Render isolated, auto-cropped shaded CAD thumbnail PNGs (part_thumbnails/P-001.png..P-147.png)
   for EVERY single separated part in separated_parts_catalog.json!
"""

import os
import json
import threading
import traceback
import FreeCAD
import FreeCADGui
from PySide6 import QtCore, QtWidgets
from PIL import Image, ImageChops

threading.Timer(240.0, lambda: os._exit(2)).start()

V = FreeCAD.Vector
OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
FCSTD_PATH = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Powertrain.FCStd")
MACRO_PATH = os.path.join(OUT_DIR, "Apply_H2_ICE_Colors.FCMacro")
EXP_PATH = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Exploded.FCStd")
EXP_MACRO = os.path.join(OUT_DIR, "Apply_Exploded_Colors.FCMacro")
CAT_JSON = os.path.join(OUT_DIR, "separated_parts_catalog.json")
SHOT_DIR = os.path.join(OUT_DIR, "freecad_screenshots")
THUMB_DIR = os.path.join(OUT_DIR, "part_thumbnails")
os.makedirs(SHOT_DIR, exist_ok=True)
os.makedirs(THUMB_DIR, exist_ok=True)


def apply_colors(doc, macro_file):
    ns = {}
    with open(macro_file, "r", encoding="utf-8") as fp:
        for line in fp.read().splitlines():
            if line.startswith("MAT_STYLES = ") or line.startswith("COLOR_LOG = "):
                exec(line, ns)
    for obj in doc.Objects:
        if obj.TypeId in ("App::Origin", "App::Plane", "App::Line") and getattr(obj, "ViewObject", None):
            obj.ViewObject.Visibility = False
    for name, mkey in ns["COLOR_LOG"].items():
        obj = doc.getObject(name)
        if obj is not None and getattr(obj, "ViewObject", None) is not None:
            rgb, transp = ns["MAT_STYLES"][mkey]
            obj.ViewObject.ShapeColor = rgb
            obj.ViewObject.Transparency = transp
            try:
                obj.ViewObject.DisplayMode = "Flat Lines"
                obj.ViewObject.LineWidth = 1.0
                obj.ViewObject.LineColor = (0.14, 0.16, 0.20)
            except Exception:
                pass


def pump(n=3):
    for _ in range(n):
        FreeCADGui.updateGui()
        QtCore.QCoreApplication.processEvents()


def crop_to_thumb(src_path, out_path, target_w=144, target_h=108):
    im = Image.open(src_path).convert("RGB")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg)
    bbox = diff.getbbox()
    if bbox:
        pad = 10
        crop_box = (
            max(0, bbox[0] - pad), max(0, bbox[1] - pad),
            min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad),
        )
        im = im.crop(crop_box)
    im.thumbnail((target_w - 8, target_h - 8), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (target_w, target_h), (255, 255, 255))
    canvas.paste(im, ((target_w - im.width) // 2, (target_h - im.height) // 2))
    canvas.save(out_path, "PNG")


def run_all():
    try:
        for w in QtWidgets.QApplication.topLevelWidgets():
            if isinstance(w, QtWidgets.QDialog) and w.isVisible():
                w.reject()
        pump(3)

        v_param = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/View")
        prev_nc = v_param.GetBool("ShowNaviCube", True)

        # --- PART 1: Re-capture Main Assembly Hero & Detail Screenshots ---
        doc = FreeCAD.openDocument(FCSTD_PATH)
        FreeCAD.setActiveDocument(doc.Name)
        FreeCADGui.ActiveDocument = FreeCADGui.getDocument(doc.Name)
        apply_colors(doc, MACRO_PATH)
        FreeCADGui.activateWorkbench("ShowcaseStudioWorkbench")
        from showcase_studio import camera_utils
        view = FreeCADGui.ActiveDocument.ActiveView
        view.setCameraType("Perspective")
        v_param.SetBool("ShowNaviCube", True)

        shots = [
            ("freecad_01_iso_hero.png",         [ -120, -1480,  760], [  30,   20,  255], 36.0),
            ("freecad_02_cutaway_cylinder.png", [ -520,  -560,  365], [-290, -210,  250], 35.0),
            ("freecad_03_meyer_egr_valve.png",  [ -100,  -620,  575], [-115,  -45,  440], 35.0),
            ("freecad_04_al_h2o_reactor.png",   [  360,  -780,  460], [ 315,  -40,  265], 36.0),
        ]
        for fn, eye, tgt, fov in shots:
            camera_utils.set_view_camera(view, eye, tgt, fov, up=V(0, 0, 1))
            pump(3)
            out_p = os.path.join(SHOT_DIR, fn)
            view.saveImage(out_p, 1600, 900, "White")
            print(f"[Shot] {fn} ({os.path.getsize(out_p):,} bytes)", flush=True)

        v_param.SetBool("ShowNaviCube", False)
        camera_utils.set_view_camera(view, [-120, -1480, 760], [30, 20, 255], 36.0, up=V(0, 0, 1))
        pump(3)
        cover_tmp = os.path.join(OUT_DIR, "manual_figures", "cover_hero_clean.png")
        os.makedirs(os.path.dirname(cover_tmp), exist_ok=True)
        view.saveImage(cover_tmp, 1600, 900, "White")
        im = Image.open(cover_tmp).convert("RGB")
        diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255)))
        bbox = diff.getbbox()
        if bbox:
            pad = 24
            im.crop((max(0, bbox[0]-pad), max(0, bbox[1]-pad), min(im.width, bbox[2]+pad), min(im.height, bbox[3]+pad))).save(cover_tmp, "PNG")
        print(f"[Cover] {cover_tmp}", flush=True)
        FreeCAD.closeDocument(doc.Name)

        # --- PART 2: Re-capture Exploded View & All Per-Part Thumbnails ---
        exp_doc = FreeCAD.openDocument(EXP_PATH)
        FreeCAD.setActiveDocument(exp_doc.Name)
        FreeCADGui.ActiveDocument = FreeCADGui.getDocument(exp_doc.Name)
        apply_colors(exp_doc, EXP_MACRO)
        view = FreeCADGui.ActiveDocument.ActiveView
        view.setCameraType("Perspective")
        camera_utils.set_view_camera(view, [-240, -2450, 1260], [20, 20, 270], 38.0, up=V(0, 0, 1))
        pump(4)
        exp_png = os.path.join(SHOT_DIR, "freecad_05_exploded_parts.png")
        view.saveImage(exp_png, 1600, 900, "White")
        im_e = Image.open(exp_png).convert("RGB")
        diff_e = ImageChops.difference(im_e, Image.new("RGB", im_e.size, (255, 255, 255)))
        bb_e = diff_e.getbbox()
        if bb_e:
            pad = 24
            im_e.crop((max(0, bb_e[0]-pad), max(0, bb_e[1]-pad), min(im_e.width, bb_e[2]+pad), min(im_e.height, bb_e[3]+pad))).save(exp_png, "PNG")
        print(f"[Exploded] {exp_png} ({os.path.getsize(exp_png):,} bytes)", flush=True)

        # Clean old thumbnails
        for old_fn in os.listdir(THUMB_DIR):
            if old_fn.lower().endswith(".png"):
                os.remove(os.path.join(THUMB_DIR, old_fn))

        with open(CAT_JSON, "r", encoding="utf-8") as fp:
            cat = json.load(fp)

        # Hide every leaf Part::Feature, keep App::Part groups visible
        for obj in exp_doc.Objects:
            if obj.TypeId == "Part::Feature" and getattr(obj, "ViewObject", None):
                obj.ViewObject.Visibility = False
            elif obj.TypeId == "App::Part" and getattr(obj, "ViewObject", None):
                obj.ViewObject.Visibility = True

        view.setCameraType("Orthographic")
        tmp_raw = os.path.join(THUMB_DIR, "_tmp_raw.png")

        rendered = 0
        for part in cat["parts"]:
            pid = part["id"]
            pname = part["name"]
            obj = exp_doc.getObject(pname)
            if obj is None or getattr(obj, "ViewObject", None) is None:
                print(f"[WARN] Missing ViewObject for {pid} {pname}", flush=True)
                continue
            obj.ViewObject.Visibility = True
            view.viewIsometric()
            view.fitAll()
            pump(2)
            view.saveImage(tmp_raw, 360, 270, "White")
            thumb_rel = f"part_thumbnails/{pid}.png"
            thumb_abs = os.path.join(OUT_DIR, thumb_rel)
            crop_to_thumb(tmp_raw, thumb_abs, target_w=144, target_h=108)
            part["thumbnail"] = thumb_rel
            obj.ViewObject.Visibility = False
            rendered += 1

        if os.path.exists(tmp_raw):
            os.remove(tmp_raw)

        with open(CAT_JSON, "w", encoding="utf-8") as fp:
            json.dump(cat, fp, indent=2)

        v_param.SetBool("ShowNaviCube", prev_nc)
        print(f"[Thumbnails] Rendered {rendered}/{len(cat['parts'])} part thumbnails into {THUMB_DIR}", flush=True)
        os._exit(0)
    except Exception:
        traceback.print_exc()
        os._exit(1)


app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
QtCore.QTimer.singleShot(1000, run_all)
FreeCADGui.showMainWindow()
app.exec()
