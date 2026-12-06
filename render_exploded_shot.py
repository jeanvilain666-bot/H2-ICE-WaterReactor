import os
import threading
import FreeCAD
import FreeCADGui
from PySide6 import QtCore, QtWidgets

threading.Timer(90.0, lambda: os._exit(2)).start()

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
EXP_FCSTD = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Exploded.FCStd")
MACRO_EXP = os.path.join(OUT_DIR, "Apply_Exploded_Colors.FCMacro")
OUT_PNG = os.path.join(OUT_DIR, "freecad_screenshots", "freecad_05_exploded_parts.png")


def run_shot():
    doc = FreeCAD.openDocument(EXP_FCSTD)
    FreeCAD.setActiveDocument(doc.Name)
    FreeCADGui.ActiveDocument = FreeCADGui.getDocument(doc.Name)
    view = FreeCADGui.ActiveDocument.ActiveView

    ns = {}
    with open(MACRO_EXP, "r", encoding="utf-8") as fp:
        exec(fp.read(), ns)
    for o in doc.Objects:
        if o.TypeId in ("App::Origin", "App::Plane", "App::Line") and getattr(o, "ViewObject", None):
            o.ViewObject.Visibility = False
    for name, mk in ns["COLOR_LOG"].items():
        o = doc.getObject(name)
        if o and getattr(o, "ViewObject", None):
            rgb, tr = ns["MAT_STYLES"][mk]
            o.ViewObject.ShapeColor = rgb
            o.ViewObject.Transparency = tr
            try:
                o.ViewObject.DisplayMode = "Flat Lines"
                o.ViewObject.LineWidth = 1.0
                o.ViewObject.LineColor = (0.14, 0.16, 0.20)
            except Exception:
                pass

    FreeCADGui.activateWorkbench("ShowcaseStudioWorkbench")
    from showcase_studio import camera_utils
    v_param = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/View")
    prev_nc = v_param.GetBool("ShowNaviCube", True)
    v_param.SetBool("ShowNaviCube", False)

    view.setCameraType("Perspective")
    camera_utils.set_view_camera(view, [-240, -2450, 1260], [20, 20, 270], 38.0, up=FreeCAD.Vector(0, 0, 1))
    for _ in range(4):
        FreeCADGui.updateGui()
        QtCore.QCoreApplication.processEvents()
    view.saveImage(OUT_PNG, 1600, 900, "White")
    v_param.SetBool("ShowNaviCube", prev_nc)

    try:
        from PIL import Image, ImageChops
        im = Image.open(OUT_PNG).convert("RGB")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        diff = ImageChops.difference(im, bg)
        bbox = diff.getbbox()
        if bbox:
            pad = 24
            im.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                     min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad))).save(OUT_PNG, "PNG")
    except Exception:
        pass
    print(f"[Exploded Shot] {OUT_PNG} ({os.path.getsize(OUT_PNG):,} bytes)", flush=True)
    os._exit(0)


app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
QtCore.QTimer.singleShot(1000, run_shot)
FreeCADGui.showMainWindow()
app.exec()
