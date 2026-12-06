r"""
Apply permanent realistic materials to H2_ICE_WaterReactor_Powertrain.FCStd,
capture 5 crisp FreeCAD 26.3 GUI screenshots (including full UI with ShowcaseStudio),
AND record a 384-frame (16s @ 24fps, 1280x720) working animated showcase MP4 video
using our installed ShowcaseStudio FreeCAD Workbench addon!
"""

import os
import math
import threading
import traceback
import FreeCAD
import FreeCADGui
import Part
from PySide6 import QtCore, QtWidgets

# Safety watchdog (generous for 384 high-res frames + screenshots)
threading.Timer(360.0, lambda: os._exit(2)).start()

V = FreeCAD.Vector

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
FCSTD_PATH = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Powertrain.FCStd")
MACRO_PATH = os.path.join(OUT_DIR, "Apply_H2_ICE_Colors.FCMacro")
SHOT_DIR = os.path.join(OUT_DIR, "freecad_screenshots")
OUT_MP4 = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Showcase.mp4")
os.makedirs(SHOT_DIR, exist_ok=True)


def run_all():
    try:
        for w in QtWidgets.QApplication.topLevelWidgets():
            if isinstance(w, QtWidgets.QDialog) and w.isVisible():
                w.reject()
        QtCore.QCoreApplication.processEvents()

        mw = FreeCADGui.getMainWindow()
        if mw:
            mw.resize(1600, 960)

        doc = FreeCAD.openDocument(FCSTD_PATH)
        FreeCAD.setActiveDocument(doc.Name)
        FreeCADGui.ActiveDocument = FreeCADGui.getDocument(doc.Name)
        view = FreeCADGui.ActiveDocument.ActiveView

        # 1. Apply material colors & transparency permanently via our generated macro!
        ns = {}
        with open(MACRO_PATH, "r", encoding="utf-8") as fp:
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

        # 2. Add subtle visual physics FX (H2 reaction micro-bubbles & Cyl #1 H2/water-mist flame cloud)
        fx_grp = doc.getObject("_08_Working_Physics_FX")
        if fx_grp is None:
            fx_grp = doc.addObject("App::Part", "_08_Working_Physics_FX")
            # A. Rising H2 micro-bubbles inside Al-H2O Reactor sight window (X=+315, Y=+56..+90, Z=170..320)
            b_rx = []
            for k in range(22):
                ang = k * 1.7
                r = 12.0 + (k % 4) * 14.0
                z = 165.0 + (k * 6.5) % 130.0
                bx = 315.0 + r * math.cos(ang) * 0.55
                by = 70.0 + (k % 3) * 9.0
                b_rx.append(Part.makeSphere(2.8 + (k % 3) * 0.8, V(bx, by, z)))
            ob_b = doc.addObject("Part::Feature", "FX_Reactor_H2_Bubbles")
            ob_b.Shape = Part.makeCompound(b_rx)
            fx_grp.addObject(ob_b)
            ob_b.ViewObject.ShapeColor = (0.65, 0.95, 1.0)
            ob_b.ViewObject.Transparency = 20
            ob_b.ViewObject.DisplayMode = "Shaded"

            # B. Direct H2 + Water-Mist Combustion Cloud inside Cutaway Cylinder #1 chamber (X=-305, Y=-225, Z=250)
            flame = Part.makeSphere(28.0, V(-305.0, -222.0, 250.0))
            ob_f = doc.addObject("Part::Feature", "FX_Combustion_Pulse_Cyl1")
            ob_f.Shape = flame
            fx_grp.addObject(ob_f)
            ob_f.ViewObject.ShapeColor = (0.20, 0.84, 1.0)
            ob_f.ViewObject.Transparency = 48
            ob_f.ViewObject.DisplayMode = "Shaded"

        doc.recompute()

        # 3. Activate ShowcaseStudio Workbench & import camera/exporter APIs
        FreeCADGui.activateWorkbench("ShowcaseStudioWorkbench")
        from showcase_studio import model, camera_utils, exporter, panel

        # Hide combustion cloud for crisp static mechanical CAD screenshots
        ob_f = doc.getObject("FX_Combustion_Pulse_Cyl1")
        if ob_f and getattr(ob_f, "ViewObject", None):
            ob_f.ViewObject.Visibility = False

        # Capture 4 crisp FreeCAD 3D Viewport Screenshots (White Studio BG, 1600x900)
        view.setCameraType("Perspective")
        shots = [
            ("freecad_01_iso_hero.png",         [ -120, -1480,  760], [  30,   20,  255], 36.0),
            ("freecad_02_cutaway_cylinder.png", [ -520,  -560,  365], [-290, -210,  250], 35.0),
            ("freecad_03_meyer_egr_valve.png",  [ -100,  -620,  575], [-115,  -45,  440], 35.0),
            ("freecad_04_al_h2o_reactor.png",   [  360,  -780,  460], [ 315,  -40,  265], 36.0),
        ]
        for fn, eye, tgt, fov in shots:
            camera_utils.set_view_camera(view, eye, tgt, fov, up=V(0, 0, 1))
            for _ in range(3):
                FreeCADGui.updateGui()
                QtCore.QCoreApplication.processEvents()
            out_p = os.path.join(SHOT_DIR, fn)
            view.saveImage(out_p, 1600, 900, "White")
            print(f"[Screenshot] {fn} ({os.path.getsize(out_p):,} bytes)", flush=True)

        # Also save clean cropped isometric cover hero without NaviCube
        v_param = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/View")
        prev_nc = v_param.GetBool("ShowNaviCube", True)
        v_param.SetBool("ShowNaviCube", False)
        camera_utils.set_view_camera(view, [-120, -1480, 760], [30, 20, 255], 36.0, up=V(0, 0, 1))
        for _ in range(4):
            FreeCADGui.updateGui()
            QtCore.QCoreApplication.processEvents()
        cover_tmp = os.path.join(OUT_DIR, "manual_figures", "cover_hero_clean.png")
        os.makedirs(os.path.dirname(cover_tmp), exist_ok=True)
        view.saveImage(cover_tmp, 1600, 900, "White")
        v_param.SetBool("ShowNaviCube", prev_nc)
        try:
            from PIL import Image, ImageChops
            im = Image.open(cover_tmp).convert("RGB")
            bg = Image.new("RGB", im.size, (255, 255, 255))
            diff = ImageChops.difference(im, bg)
            bbox = diff.getbbox()
            if bbox:
                pad = 24
                crop_box = (max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                            min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad))
                im.crop(crop_box).save(cover_tmp, "PNG")
            print(f"[Cover Hero Clean] {cover_tmp} ({Image.open(cover_tmp).size})", flush=True)
        except Exception as exc_pil:
            print(f"[Cover Hero Clean] saved raw ({exc_pil})", flush=True)

        # Re-enable combustion FX for video timeline control
        if ob_f and getattr(ob_f, "ViewObject", None):
            ob_f.ViewObject.Visibility = True

        # 4. Build the 5-Chapter 384-Frame (16s @ 24fps) ShowcaseStudio Project!
        proj = model.ShowcaseProject(
            title="1.6 L Direct-Injection H2-ICE + Any-Water Al-H2O Reactor",
            subtitle="Flat-4 Boxer Engine  •  Meyer US4389981A EGR & Linear Valve  •  FreeCAD ShowcaseStudio",
            total_frames=384,
            fps=24,
            width=1280,
            height=720,
            bg_theme="dark_studio",
            hide_navicube=True,
        )

        # Smooth 5-chapter cinematic camera path
        proj.camera_keys = [
            # Ch 1: Hero Overview Orbit
            model.CameraKeyframe(  1, [-260, -1520, 780], [  30,   20, 255], 36.0, "Hero Start", "smooth"),
            model.CameraKeyframe( 74, [ 160, -1480, 740], [  40,   20, 255], 36.0, "Hero Sweep", "smooth"),
            # Ch 2: On-Board Any-Water Al-H2O Reactor & Cartridge Lift Reveal
            model.CameraKeyframe( 98, [ 360,  -860, 520], [ 320,  -15, 295], 36.0, "Reactor Focus", "smooth"),
            model.CameraKeyframe(162, [ 460,  -810, 560], [ 325,   15, 325], 35.0, "Cartridge Lift", "smooth"),
            # Ch 3: Meyer US4389981A Cooled EGR, Flame Arrestor & Live Linear Valve
            model.CameraKeyframe(186, [ -60,  -640, 595], [-105,  -40, 445], 35.0, "Meyer Valve", "smooth"),
            model.CameraKeyframe(242, [-170,  -610, 585], [-125,  -30, 445], 35.0, "Plenum & EGR", "smooth"),
            # Ch 4: Cutaway Cylinder #1 Macro (Live Spinning Crank, Piston, DI H2 + Water-Mist)
            model.CameraKeyframe(264, [-540,  -550, 365], [-285, -200, 252], 34.0, "Cutaway Cyl 1", "smooth"),
            model.CameraKeyframe(322, [-480,  -510, 345], [-275, -195, 252], 34.0, "DI Combustion", "smooth"),
            # Ch 5: Full Powertrain Pull-Back + Exploded Architecture Showcase
            model.CameraKeyframe(346, [-140, -1560, 820], [  25,   20, 295], 37.0, "Explode Pullback", "smooth"),
            model.CameraKeyframe(384, [  90, -1520, 780], [  25,   20, 275], 36.0, "Finale", "smooth"),
        ]

        # --- WORKING MECHANICAL & THERMO-FLUID MOTION TRACKS ---
        # 1. Continuous smooth rotation of Forged Crankshaft, Toothed Flywheel & Front Crank Pulley (6 full revs!)
        proj.motion_tracks.append(model.MotionTrack(
            name="Crankshaft & Flywheel Rotation",
            object_names=["Crankshaft_ForgedSteel", "Flywheel_ToothedIron", "Front_CrankPulley"],
            track_type="rotate",
            start_frame=1, end_frame=340,
            axis=[1.0, 0.0, 0.0],
            pivot=[0.0, 0.0, 250.0],
            angle_deg=2160.0,
            easing="linear",
        ))

        # 2. Reciprocating Forged Piston #1 + Brass Rings + ConRod inside Cutaway Cylinder #1 (6 crisp strokes!)
        stroke_cycles = [
            (1, 56), (57, 113), (114, 170), (171, 227), (228, 284), (285, 340)
        ]
        for idx, (sf, ef) in enumerate(stroke_cycles):
            proj.motion_tracks.append(model.MotionTrack(
                name=f"Piston Cyl1 Reciprocate #{idx+1}",
                object_names=["Piston_Cyl1_Cutaway", "PistonRings_Cyl1_Cutaway", "ConRod_Cyl1_Cutaway"],
                track_type="translate",
                start_frame=sf, end_frame=ef,
                delta=[0.0, 62.0, 0.0],
                return_back=True,
                easing="smooth",
            ))

        # 3. Cutaway Cylinder #1 Poppet Valves (Intake & Exhaust lift synchronized during macro chapter!)
        proj.motion_tracks.append(model.MotionTrack(
            name="Cyl1 Intake Valve Lift",
            object_names=["IntakeValve_Cyl1"],
            track_type="translate",
            start_frame=245, end_frame=282,
            delta=[0.0, 11.0, 0.0], return_back=True, easing="smooth",
        ))
        proj.motion_tracks.append(model.MotionTrack(
            name="Cyl1 Exhaust Valve Lift",
            object_names=["ExhaustValve_Cyl1"],
            track_type="translate",
            start_frame=290, end_frame=328,
            delta=[0.0, 11.0, 0.0], return_back=True, easing="smooth",
        ))

        # 4. Pulsing H2 + Water-Mist Combustion Cloud inside Cutaway Cylinder #1!
        proj.motion_tracks.append(model.MotionTrack(
            name="Cyl1 Combustion Visibility",
            object_names=["FX_Combustion_Pulse_Cyl1"],
            track_type="visibility",
            start_frame=256, end_frame=318,
            visible_during=True,
        ))
        proj.motion_tracks.append(model.MotionTrack(
            name="Cyl1 Combustion Flash Fade",
            object_names=["FX_Combustion_Pulse_Cyl1"],
            track_type="fade",
            start_frame=256, end_frame=286,
            start_transp=92, end_transp=28, easing="smooth",
        ))
        proj.motion_tracks.append(model.MotionTrack(
            name="Cyl1 Combustion Fade Out",
            object_names=["FX_Combustion_Pulse_Cyl1"],
            track_type="fade",
            start_frame=287, end_frame=318,
            start_transp=28, end_transp=95, easing="smooth",
        ))

        # 5. Al-H2O Reactor: Rising H2 Micro-Bubbles inside Sight Glass!
        proj.motion_tracks.append(model.MotionTrack(
            name="Reactor H2 Micro-Bubbles Rise",
            object_names=["FX_Reactor_H2_Bubbles"],
            track_type="translate",
            start_frame=1, end_frame=340,
            delta=[0.0, 0.0, 75.0], return_back=False, easing="linear",
        ))

        # 6. Al-H2O Reactor: Quick-Clamp Top Lid & Activated-Aluminum Pellet Cartridge Lift Reveal (Ch 2)!
        proj.motion_tracks.append(model.MotionTrack(
            name="Reactor Lid Lift Reveal",
            object_names=["Reactor_TopLid_Assy", "Reactor_PRV_And_Gauge"],
            track_type="translate",
            start_frame=96, end_frame=164,
            delta=[0.0, 0.0, 235.0], return_back=True, easing="smooth",
        ))
        proj.motion_tracks.append(model.MotionTrack(
            name="Al Pellet Cartridge Lift Reveal",
            object_names=["Al_Pellet_Cartridge_Basket"],
            track_type="translate",
            start_frame=104, end_frame=158,
            delta=[0.0, 0.0, 155.0], return_back=True, easing="smooth",
        ))

        # 7. Meyer US4389981A Linear Tapered-Pin H2 Flow Control Valve Axial Throttle Stroke (Ch 3)!
        proj.motion_tracks.append(model.MotionTrack(
            name="Meyer Linear Valve Tapered Pin Sweep",
            object_names=["LinearValve_TaperedPin_Assy"],
            track_type="translate",
            start_frame=176, end_frame=240,
            delta=[26.0, 0.0, 0.0], return_back=True, easing="smooth",
        ))

        # 8. Finale Exploded Architecture Showcase (Ch 5, frames 336..382)!
        proj.motion_tracks.append(model.MotionTrack(
            name="Explode Meyer Plenum & EGR",
            object_names=["_05_Meyer_MixingPlenum_EGR_LinearValve"],
            track_type="translate",
            start_frame=336, end_frame=382,
            delta=[0.0, 0.0, 130.0], return_back=True, easing="smooth",
        ))
        proj.motion_tracks.append(model.MotionTrack(
            name="Explode Valve Covers & DI Rails",
            object_names=["ValveCover_Right_Cyl2", "ValveCover_Left",
                          "H2_DI_FuelRails_316L", "WaterMist_DI_Rails"],
            track_type="translate",
            start_frame=336, end_frame=382,
            delta=[0.0, 0.0, 85.0], return_back=True, easing="smooth",
        ))
        proj.motion_tracks.append(model.MotionTrack(
            name="Explode Reactor Lid",
            object_names=["Reactor_TopLid_Assy", "Reactor_PRV_And_Gauge", "Al_Pellet_Cartridge_Basket"],
            track_type="translate",
            start_frame=336, end_frame=382,
            delta=[0.0, 0.0, 110.0], return_back=True, easing="smooth",
        ))

        # --- DYNAMIC 3D-TRACKED ENGINEERING CALLOUTS ---
        proj.callouts = [
            model.CalloutItem(
                badge="OVERVIEW • 1.6 L H2-ICE",
                title="Direct-Injection Hydrogen Boxer + Any-Water Reactor",
                body="1585 cc Flat-4 (65 kW / 12:1 CR) paired with an on-board Al-H2O any-water hydrogen reactor & dual-source quick-disconnect H2 port.",
                start_frame=6, end_frame=74,
                anchor_3d=[-205.0, 0.0, 360.0],
                position="top_left", accent="cyan",
            ),
            model.CalloutItem(
                badge="ON-BOARD ANY-WATER FUEL",
                title="Al-H2O Reactor & Recyclable Aluminum Cartridge",
                body="2Al + 6H2O -> 2Al(OH)3 + 3H2 + heat. Pour tap, rain, or filtered seawater into the 14 L tank; activated Al pellets supply the chemical energy to strip O2.",
                start_frame=92, end_frame=162,
                anchor_object="Al_Pellet_Cartridge_Basket",
                position="top_left", accent="emerald",
            ),
            model.CalloutItem(
                badge="MEYER US4389981A • FLOW & EGR",
                title="Linear Tapered-Pin Valve, Arrestor & Cooled EGR",
                body="15% cooled EGR moderates H2 flame speed & slashes NOx; tapered brass needle (73) meters H2 flow downstream of sintered-bronze flashback arrestors.",
                start_frame=178, end_frame=242,
                anchor_object="LinearValve_TaperedPin_Assy",
                position="top_right", accent="brass",
            ),
            model.CalloutItem(
                badge="CUTAWAY CYLINDER #1 • 15 BAR DI",
                title="Direct In-Cylinder H2 + Water-Mist Cooling",
                body="Post-IVC direct H2 injection eliminates intake backfire, while CA2067735A1 direct water-mist cools the 12:1 chamber for zero-knock, zero-CO2 combustion.",
                start_frame=256, end_frame=322,
                anchor_object="Piston_Cyl1_Cutaway",
                position="top_left", accent="cyan",
            ),
            model.CalloutItem(
                badge="MODULAR ARCHITECTURE",
                title="Serviceable Sub-Assemblies & Safety Interlocks",
                body="Stainless thermal bulkhead, 8 bar ASME PRV, vacuum shutoff solenoid, and SAE J2600 port for optional 350-bar external H2 tanks.",
                start_frame=338, end_frame=380,
                anchor_object="_05_Meyer_MixingPlenum_EGR_LinearValve",
                position="bottom_left", accent="amber",
            ),
        ]

        # Persist storyboard inside H2_ICE_WaterReactor_Powertrain.FCStd!
        model.save_to_document(doc, proj)
        doc.recompute()
        doc.save()
        print(f"[Saved .FCStd with colors + ShowcaseStudio storyboard] {FCSTD_PATH}", flush=True)

        # Open the ShowcaseStudio Dock Panel & grab Full FreeCAD 26.3 UI screenshot!
        if ob_f and getattr(ob_f, "ViewObject", None):
            ob_f.ViewObject.Visibility = False
        dock = panel.open_studio_dock()
        dock.project = proj
        dock._refresh_all_ui()
        camera_utils.set_view_camera(view, [-140, -1480, 760], [30, 20, 255], 36.0)
        for _ in range(5):
            FreeCADGui.updateGui()
            QtCore.QCoreApplication.processEvents()
        if mw:
            ui_shot = os.path.join(SHOT_DIR, "freecad_00_full_ui.png")
            mw.grab().save(ui_shot, "PNG")
            print(f"[Full UI Screenshot] {ui_shot} ({os.path.getsize(ui_shot):,} bytes)", flush=True)
        if ob_f and getattr(ob_f, "ViewObject", None):
            ob_f.ViewObject.Visibility = True

        # 5. Export the 384-frame (16s @ 24fps, 1280x720) MP4 via ShowcaseStudio!
        def on_prog(cur, tot, msg):
            if cur % 48 == 0 or cur == tot:
                print(f"[ShowcaseStudio] {cur:3d}/{tot}  {msg}", flush=True)

        exporter.export_video(doc, view, proj, OUT_MP4, fmt="mp4", progress_cb=on_prog)
        print(f"[SUCCESS MP4] {OUT_MP4} ({os.path.getsize(OUT_MP4):,} bytes)", flush=True)

    except Exception:
        traceback.print_exc()
        os._exit(1)

    os._exit(0)


def main():
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    QtCore.QTimer.singleShot(1200, run_all)
    FreeCADGui.showMainWindow()
    app.exec()


if __name__ in ("__main__", "capture_and_record_h2_ice"):
    main()
