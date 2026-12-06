r"""
Generate 2-Sheet OpenCASCADE HLR Engineering Blueprints (PDF + 240-DPI PNGs)
for the 1.6 L Flat-4 Direct-Injection H2-ICE + On-Board Any-Water Al-H2O Reactor.

Sheet 1: Master Powertrain Assembly (Top Plan, Front Elevation, Right End View, Upright Iso HLR)
Sheet 2: Sub-Assembly Detail Views (Cutaway Cyl #1 & DI Injectors, Meyer US4389981A Plenum & Linear Valve,
         Al-H2O Reactor Vessel & Cartridge) + Thermodynamic/Stoichiometric Specs & Complete BOM.
"""

import os
import json
import math
import FreeCAD
import Part
import TechDraw

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages

V = FreeCAD.Vector

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
FCSTD_PATH = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Powertrain.FCStd")
SPECS_PATH = os.path.join(OUT_DIR, "H2_ICE_Engineering_Specs.json")
OUT_PDF = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Blueprints.pdf")
SHEET1_PNG = os.path.join(OUT_DIR, "H2_ICE_Blueprint_Sheet1_Master.png")
SHEET2_PNG = os.path.join(OUT_DIR, "H2_ICE_Blueprint_Sheet2_Details_BOM.png")

BG_PAPER = "#FAFBFC"
INK_MAIN = "#0F172A"
INK_SUB = "#334155"
INK_HIDDEN = "#94A3B8"
INK_DIM = "#B91C1C"
INK_BLUE = "#0369A1"
BORDER = "#1E293B"


def collect_compound(doc, group_names=None, exclude_names=None):
    exclude = set(exclude_names or [])
    shapes = []
    for obj in doc.Objects:
        if group_names is None:
            if obj.isDerivedFrom("Part::Feature") and not obj.Shape.isNull() and obj.Name not in exclude:
                shapes.append(obj.Shape.copy())
        else:
            if obj.Name in group_names and hasattr(obj, "Group"):
                for c in obj.Group:
                    if c.isDerivedFrom("Part::Feature") and not c.Shape.isNull() and c.Name not in exclude:
                        shapes.append(c.Shape.copy())
    return Part.makeCompound(shapes)


def orient_and_project(shape, view_kind):
    """Rotate copy of shape so desired orthographic/iso view faces +Z, then call TechDraw.projectEx(..., +Z)."""
    s = shape.copy()
    if view_kind == "TOP":
        pass
    elif view_kind == "FRONT":
        # Looking from -Y toward +Y -> X right, Z up
        s.rotate(V(0, 0, 0), V(1, 0, 0), -90.0)
    elif view_kind == "RIGHT":
        # Looking from +X toward -X -> Y right, Z up
        s.rotate(V(0, 0, 0), V(0, 0, 1), -90.0)
        s.rotate(V(0, 0, 0), V(1, 0, 0), -90.0)
    elif view_kind == "LEFT":
        # Looking from -X toward +X -> -Y right, Z up
        s.rotate(V(0, 0, 0), V(0, 0, 1), 90.0)
        s.rotate(V(0, 0, 0), V(1, 0, 0), -90.0)
    elif view_kind == "ISO":
        s.rotate(V(0, 0, 0), V(0, 0, 1), -32.0)
        s.rotate(V(0, 0, 0), V(1, 0, 0), -62.0)
    elif view_kind == "ISO_FRONT_RIGHT":
        s.rotate(V(0, 0, 0), V(0, 0, 1), -24.0)
        s.rotate(V(0, 0, 0), V(1, 0, 0), -68.0)

    proj = TechDraw.projectEx(s, V(0, 0, 1))
    vis_edges = []
    hid_edges = []
    for idx in (0, 1, 2, 3, 4):
        if proj[idx] and not proj[idx].isNull():
            vis_edges.extend(proj[idx].Edges)
    for idx in (5, 6, 7, 8, 9):
        if proj[idx] and not proj[idx].isNull():
            hid_edges.extend(proj[idx].Edges)
    return vis_edges, hid_edges


def draw_edges(ax, vis_edges, hid_edges, show_hidden=True, lw_vis=0.65, lw_hid=0.28):
    xs, ys = [], []

    def plot_set(edges, color, lw, ls, alpha, zorder):
        for e in edges:
            try:
                pts = e.discretize(Deflection=1.6)
                if len(pts) < 2:
                    continue
                px = [p.x for p in pts]
                py = [p.y for p in pts]
                ax.plot(px, py, color=color, linewidth=lw, linestyle=ls, alpha=alpha, zorder=zorder)
                xs.extend(px)
                ys.extend(py)
            except Exception:
                pass

    if show_hidden:
        plot_set(hid_edges, INK_HIDDEN, lw_hid, "--", 0.45, 1)
    plot_set(vis_edges, INK_MAIN, lw_vis, "-", 0.96, 2)

    if xs and ys:
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        dx = max(xmax - xmin, 10.0)
        dy = max(ymax - ymin, 10.0)
        ax.set_xlim(xmin - dx * 0.10, xmax + dx * 0.10)
        ax.set_ylim(ymin - dy * 0.12, ymax + dy * 0.14)
        ax.set_aspect("equal", adjustable="box")
        return xmin, xmax, ymin, ymax
    return 0, 100, 0, 100


def draw_dim_h(ax, x1, x2, y_line, y_ref1, y_ref2, label, offset_sign=1.0):
    ax.plot([x1, x1], [y_ref1, y_line], color=INK_DIM, lw=0.55, ls="-", alpha=0.8)
    ax.plot([x2, x2], [y_ref2, y_line], color=INK_DIM, lw=0.55, ls="-", alpha=0.8)
    ax.annotate("", xy=(x2, y_line), xytext=(x1, y_line),
                arrowprops=dict(arrowstyle="<->", color=INK_DIM, lw=0.75))
    ax.text((x1 + x2) * 0.5, y_line + offset_sign * 18.0, label,
            ha="center", va="bottom" if offset_sign > 0 else "top",
            fontsize=7.2, fontweight="bold", color=INK_DIM,
            bbox=dict(boxstyle="square,pad=0.12", fc=BG_PAPER, ec="none", alpha=0.88))


def draw_dim_v(ax, y1, y2, x_line, x_ref1, x_ref2, label, offset_sign=1.0):
    ax.plot([x_ref1, x_line], [y1, y1], color=INK_DIM, lw=0.55, ls="-", alpha=0.8)
    ax.plot([x_ref2, x_line], [y2, y2], color=INK_DIM, lw=0.55, ls="-", alpha=0.8)
    ax.annotate("", xy=(x_line, y2), xytext=(x_line, y1),
                arrowprops=dict(arrowstyle="<->", color=INK_DIM, lw=0.75))
    ax.text(x_line + offset_sign * 20.0, (y1 + y2) * 0.5, label,
            ha="left" if offset_sign > 0 else "right", va="center",
            fontsize=7.2, fontweight="bold", color=INK_DIM, rotation=90,
            bbox=dict(boxstyle="square,pad=0.12", fc=BG_PAPER, ec="none", alpha=0.88))


def draw_title_block(fig, sheet_num, total_sheets, sheet_title):
    ax_b = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=0)
    ax_b.set_xlim(0, 1)
    ax_b.set_ylim(0, 1)
    ax_b.axis("off")
    # Outer drawing border
    ax_b.add_patch(Rectangle((0.015, 0.022), 0.970, 0.956, fill=False, ec=BORDER, lw=1.6))
    ax_b.add_patch(Rectangle((0.020, 0.029), 0.960, 0.942, fill=False, ec=BORDER, lw=0.6))

    # Bottom-right ISO-style Title Block
    tb_x, tb_y, tb_w, tb_h = 0.625, 0.029, 0.355, 0.115
    ax_b.add_patch(Rectangle((tb_x, tb_y), tb_w, tb_h, fc="#F1F5F9", ec=BORDER, lw=1.1))
    ax_b.plot([tb_x, tb_x + tb_w], [tb_y + 0.068, tb_y + 0.068], color=BORDER, lw=0.7)
    ax_b.plot([tb_x, tb_x + tb_w], [tb_y + 0.033, tb_y + 0.033], color=BORDER, lw=0.7)
    ax_b.plot([tb_x + 0.18, tb_x + 0.18], [tb_y, tb_y + 0.033], color=BORDER, lw=0.7)
    ax_b.plot([tb_x + 0.275, tb_x + 0.275], [tb_y, tb_y + 0.033], color=BORDER, lw=0.7)

    ax_b.text(tb_x + 0.008, tb_y + 0.095,
              "1.6 L DIRECT-INJECTION H2-ICE + ANY-WATER Al-H2O REACTOR",
              fontsize=8.2, fontweight="bold", color=INK_MAIN, va="center")
    ax_b.text(tb_x + 0.008, tb_y + 0.077,
              "Flat-4 Boxer Engine  |  Meyer US4389981A EGR & Linear Valve  |  CA2067735A1 Water-Mist",
              fontsize=6.4, color=INK_SUB, va="center")
    ax_b.text(tb_x + 0.008, tb_y + 0.050,
              f"SHEET TITLE:  {sheet_title}",
              fontsize=7.3, fontweight="bold", color=INK_BLUE, va="center")
    ax_b.text(tb_x + 0.008, tb_y + 0.016, "UNITS: MILLIMETERS (ISO 3rd ANGLE)",
              fontsize=6.4, color=INK_SUB, va="center")
    ax_b.text(tb_x + 0.188, tb_y + 0.016, "CAD: FreeCAD 26.3",
              fontsize=6.4, color=INK_SUB, va="center")
    ax_b.text(tb_x + 0.283, tb_y + 0.016, f"SHEET {sheet_num} OF {total_sheets}",
              fontsize=6.9, fontweight="bold", color=INK_MAIN, va="center")


def style_view_ax(ax, title):
    ax.set_facecolor(BG_PAPER)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_edgecolor("#CBD5E1")
        sp.set_linewidth(0.8)
    ax.set_title(title, fontsize=8.8, fontweight="bold", color=INK_MAIN, loc="left", pad=5)


def main():
    doc = FreeCAD.openDocument(FCSTD_PATH)
    with open(SPECS_PATH, "r", encoding="utf-8") as fp:
        specs = json.load(fp)
    params = specs["params"]

    # Skip the 114-sphere Al pellet compound in OpenCASCADE HLR (O(N^2) silhouette cost);
    # represent the internal cartridge cleanly as a simple cylinder silhouette in HLR views!
    hlr_skip = {"Al_Pellet_Cartridge_Basket", "Flywheel_ToothedIron"}
    fw_simple = Part.makeCylinder(130.0, 24.0, V(16.0, 0.0, 250.0), V(1, 0, 0))
    cart_simple = Part.makeCylinder(76.0, 210.0, V(315.0, 145.0, 170.0), V(0, 0, 1))

    full_shape = Part.makeCompound([collect_compound(doc, exclude_names=hlr_skip), fw_simple, cart_simple])
    eng_shape = Part.makeCompound([collect_compound(doc, [
        "_02_Flat4_EngineBlock_And_Crankcase",
        "_03_Rotating_Assembly_Crank_Pistons",
        "_04_CylinderHeads_Valves_DI_Injectors",
    ], exclude_names=hlr_skip), fw_simple])
    meyer_shape = collect_compound(doc, ["_05_Meyer_MixingPlenum_EGR_LinearValve"])
    reactor_shape = Part.makeCompound([
        collect_compound(doc, ["_06_Al_H2O_AnyWater_Reactor_Module"], exclude_names=hlr_skip),
        cart_simple,
    ])

    with PdfPages(OUT_PDF) as pdf:
        # =====================================================================
        # SHEET 1: MASTER POWERTRAIN ORTHOGRAPHIC & ISOMETRIC ASSEMBLY
        # =====================================================================
        fig1 = plt.figure(figsize=(16.54, 11.69), facecolor=BG_PAPER)
        draw_title_block(fig1, 1, 2, "MASTER POWERTRAIN ASSEMBLY — ORTHOGRAPHIC & ISOMETRIC HLR")

        # 1A: FRONT ELEVATION (Top-Left, wide)
        ax_f = fig1.add_axes([0.04, 0.54, 0.56, 0.39])
        style_view_ax(ax_f, "VIEW A — FRONT ELEVATION (Looking +Y: Cutaway Cyl #1, Meyer Linear Valve, Any-Water Tank & Al-H2O Reactor)")
        vf, hf = orient_and_project(full_shape, "FRONT")
        x0, x1, y0, y1 = draw_edges(ax_f, vf, hf, show_hidden=False, lw_vis=0.62)
        draw_dim_h(ax_f, -620, 620, y1 + 118, y1, y1, "1240.0 mm OVERALL TEST-STAND LENGTH", +1.0)
        draw_dim_v(ax_f, 0, 538, x1 + 52, x1, x1, "538.0 mm MAX HEIGHT", +1.0)
        # Key callout annotations on Front Elevation (cleanly below the 1240 mm dimension line)
        ax_f.annotate("Cutaway Cyl #1\n(Ø85.5 x 69 mm)", xy=(-305, 250), xytext=(-545, 445),
                      fontsize=6.8, fontweight="bold", color=INK_BLUE,
                      arrowprops=dict(arrowstyle="->", color=INK_BLUE, lw=0.8))
        ax_f.annotate("Meyer US4389981A\nLinear H2 Valve + Arrestor", xy=(-55, 455), xytext=(-170, 565),
                      fontsize=6.8, fontweight="bold", color=INK_BLUE,
                      arrowprops=dict(arrowstyle="->", color=INK_BLUE, lw=0.8))
        ax_f.annotate("Al-H2O Reactor\n(6 bar, Ø210 mm)", xy=(315, 430), xytext=(395, 565),
                      fontsize=6.8, fontweight="bold", color=INK_BLUE,
                      arrowprops=dict(arrowstyle="->", color=INK_BLUE, lw=0.8))
        ax_f.set_ylim(y0 - 45, y1 + 180)
        ax_f.set_xlim(x0 - 55, x1 + 125)

        # 1B: TOP PLAN VIEW (Bottom-Left, wide)
        ax_t = fig1.add_axes([0.04, 0.06, 0.56, 0.43])
        style_view_ax(ax_t, "VIEW B — TOP PLAN (1.6 L Opposed Flat-4 Engine Left  |  Thermal Bulkhead  |  Al-H2O Reactor & Any-Water Tank Right)")
        vt, ht = orient_and_project(full_shape, "TOP")
        x0, x1, y0, y1 = draw_edges(ax_t, vt, ht, show_hidden=False, lw_vis=0.58)
        draw_dim_v(ax_t, -410, 410, x0 - 52, x0, x0, "820.0 mm FRAME WIDTH", -1.0)
        draw_dim_h(ax_t, -435, 46, y0 - 48, -339, -130, "481 mm ENGINE", -1.0)
        draw_dim_h(ax_t, 123, 555, y0 - 48, -339, -325, "432 mm REACTOR MODULE", -1.0)
        ax_t.set_xlim(x0 - 110, x1 + 40)
        ax_t.set_ylim(y0 - 105, y1 + 45)

        # 1C: RIGHT END VIEW (Top-Right)
        ax_r = fig1.add_axes([0.63, 0.56, 0.34, 0.37])
        style_view_ax(ax_r, "VIEW C — LEFT ENGINE END VIEW (Flat-4 Boxer Width & Crank Axis Z=250)")
        vr, hr = orient_and_project(eng_shape, "LEFT")
        x0, x1, y0, y1 = draw_edges(ax_r, vr, hr, show_hidden=False, lw_vis=0.65)
        draw_dim_h(ax_r, -339, 339, y1 + 36, y1, y1, "678.0 mm BOXER WIDTH", +1.0)
        ax_r.set_ylim(y0 - 30, y1 + 88)

        # 1D: UPRIGHT ISOMETRIC HLR (Middle-Right, above Title Block)
        ax_i = fig1.add_axes([0.63, 0.165, 0.34, 0.36])
        style_view_ax(ax_i, "VIEW D — UPRIGHT ISOMETRIC ASSEMBLY (HLR)")
        vi, hi = orient_and_project(full_shape, "ISO")
        draw_edges(ax_i, vi, hi, show_hidden=False, lw_vis=0.52)

        fig1.savefig(SHEET1_PNG, dpi=220, facecolor=BG_PAPER)
        pdf.savefig(fig1, facecolor=BG_PAPER)
        plt.close(fig1)

        # =====================================================================
        # SHEET 2: DETAIL HLR VIEWS + ENGINEERING THERMODYNAMICS + BOM
        # =====================================================================
        fig2 = plt.figure(figsize=(16.54, 11.69), facecolor=BG_PAPER)
        draw_title_block(fig2, 2, 2, "SUB-ASSEMBLY DETAILS, STOICHIOMETRIC SIZING & BILL OF MATERIALS")

        # 2A: Cutaway Engine Block + Pistons + DI Injectors Detail (Top-Left)
        ax_d1 = fig2.add_axes([0.04, 0.56, 0.30, 0.37])
        style_view_ax(ax_d1, "DETAIL 1 — FLAT-4 CUTAWAY CYL #1, PISTONS & DI RAILS")
        v1, h1 = orient_and_project(eng_shape, "ISO_FRONT_RIGHT")
        draw_edges(ax_d1, v1, h1, show_hidden=False, lw_vis=0.62)

        # 2B: Meyer US4389981A Mixing Plenum, Cooled EGR & Linear Valve (Top-Mid)
        ax_d2 = fig2.add_axes([0.36, 0.56, 0.29, 0.37])
        style_view_ax(ax_d2, "DETAIL 2 — MEYER US4389981A PLENUM, EGR & LINEAR VALVE")
        v2, h2 = orient_and_project(meyer_shape, "ISO")
        draw_edges(ax_d2, v2, h2, show_hidden=False, lw_vis=0.68)

        # 2C: Al-H2O Any-Water Reactor Vessel, Cartridge & Condenser (Top-Right)
        ax_d3 = fig2.add_axes([0.67, 0.56, 0.30, 0.37])
        style_view_ax(ax_d3, "DETAIL 3 — ANY-WATER Al-H2O REACTOR & CONDENSER")
        v3, h3 = orient_and_project(reactor_shape, "ISO")
        draw_edges(ax_d3, v3, h3, show_hidden=False, lw_vis=0.60)

        # 2D: Engineering Calculations & Reaction Chemistry Box (Bottom-Left)
        ax_calc = fig2.add_axes([0.04, 0.055, 0.44, 0.465])
        ax_calc.set_facecolor("#F8FAFC")
        ax_calc.set_xlim(0, 1)
        ax_calc.set_ylim(0, 1)
        ax_calc.set_xticks([])
        ax_calc.set_yticks([])
        for sp in ax_calc.spines.values():
            sp.set_edgecolor(BORDER)
            sp.set_linewidth(1.0)

        ax_calc.text(0.025, 0.945, "THERMODYNAMIC, MECHANICAL & REACTOR ENGINEERING SUMMARY",
                     fontsize=8.6, fontweight="bold", color=INK_MAIN)
        ax_calc.plot([0.02, 0.98], [0.915, 0.915], color=INK_BLUE, lw=1.1)

        spec_lines = [
            ("ENGINE CORE (1.6 L DIRECT-INJECTION H2-ICE)", True),
            (f"• Configuration: 4-Cyl Horizontally-Opposed (Flat-4 Boxer), 4-Stroke SI", False),
            (f"• Bore x Stroke: Ø{params['Bore_mm']:.1f} mm x {params['Stroke_mm']:.1f} mm  |  Displacement: {params['Displacement_cc']:.1f} cc (1.585 L)", False),
            (f"• Con-Rod Length: {params['ConRod_Length_mm']:.1f} mm (R/S = 1.97)  |  Compression Ratio: {params['Compression_Ratio']:.1f} : 1", False),
            (f"• Rated Output: {params['Rated_Power_kW']:.0f} kW (87 hp) @ {params['Rated_RPM']:.0f} RPM  |  Peak Torque: {params['Peak_Torque_Nm']:.0f} N·m @ 3200 RPM", False),
            (f"• Combustion Strategy: Post-IVC Direct H2 Injection ({params['DI_H2_Rail_Bar']:.0f} bar) + Ultra-Lean λ = {params['Lambda_LeanBurn']:.1f}", False),
            (f"• Flame-Speed & NOx Control: {params['Cooled_EGR_Pct']:.0f}% Cooled EGR (US4389981A) + {params['Water_to_H2_Mass']*100:.0f}% Direct Water-Mist (CA2067735A1)", False),
            (f"• Estimated Brake Thermal Efficiency: {params['Brake_Thermal_Eff']*100:.0f}%  |  Tailpipe: Water Vapor (H2O), Zero CO2", False),
            ("", False),
            ("ON-BOARD ANY-WATER + RECYCLABLE ALUMINUM (Al-H2O) REACTOR", True),
            ("• Verified Exothermic Reaction:  2 Al + 6 H2O  ->  2 Al(OH)3 + 3 H2 + 836 kJ", False),
            ("• Energy Balance: Activated Aluminum supplies chemical energy to strip O2 from water;", False),
            ("  ANY filtered water (tap, rain, brackish, seawater w/ 50 µm filter) supplies H2.", False),
            (f"• Stoichiometric Yield: 1.0 kg Al + 2.0 L H2O -> {params['H2_Yield_per_kgAl']:.3f} kg H2 (1.24 Nm³) + 2.89 kg Al(OH)3", False),
            (f"• Steady 15 kW Cruise Consumption: {params['Cruise_15kW_H2_kg_h']:.2f} kg H2/hr ({params['Cruise_15kW_Al_kg_h']:.1f} kg Al/hr + {params['Cruise_15kW_H2O_L_h']:.1f} L H2O/hr)", False),
            (f"• Vessel Rating: 316L SS Ø{params['Reactor_OD_mm']:.0f} mm x {params['Reactor_Wall_mm']:.0f} mm wall | Op: {params['Reactor_Press_Bar']:.1f} bar | ASME PRV: {params['Reactor_PRV_Bar']:.1f} bar", False),
            ("• Dual-Source Flexibility: 3-Way Valve & SAE J2600 Port also accepts 350-bar regulated H2 tank.", False),
            ("", False),
            ("MANDATORY SAFETY INTERLOCKS (US4389981A & ISO 19880)", True),
            ("• Dual Sintered-Bronze Flashback Arrestors (Main H2 + Cooled EGR), Vacuum Shutoff Solenoid,", False),
            ("  8 bar Reactor PRV + Plenum Rupture Disc, Stainless Thermal Bulkhead, Catalytic H2 Sensor.", False),
        ]
        yy = 0.87
        for txt, is_hdr in spec_lines:
            if not txt:
                yy -= 0.018
                continue
            if is_hdr:
                ax_calc.text(0.025, yy, txt, fontsize=7.2, fontweight="bold", color=INK_BLUE, va="top")
                yy -= 0.044
            else:
                ax_calc.text(0.032, yy, txt, fontsize=6.5, color=INK_MAIN, va="top")
                yy -= 0.040

        # 2E: Complete Bill of Materials Table (Bottom-Right, above Title Block)
        ax_bom = fig2.add_axes([0.50, 0.165, 0.47, 0.355])
        ax_bom.set_facecolor("#F8FAFC")
        ax_bom.set_xlim(0, 1)
        ax_bom.set_ylim(0, 1)
        ax_bom.set_xticks([])
        ax_bom.set_yticks([])
        for sp in ax_bom.spines.values():
            sp.set_edgecolor(BORDER)
            sp.set_linewidth(1.0)

        ax_bom.text(0.02, 0.935, "BILL OF MATERIALS (MASTER SUB-ASSEMBLIES)",
                    fontsize=8.4, fontweight="bold", color=INK_MAIN)
        cols = [0.02, 0.09, 0.49, 0.72, 0.88]
        hdrs = ["ITEM", "SUB-ASSEMBLY / COMPONENT", "MATERIAL / SPEC", "QTY", "KEY DIM (mm)"]
        ax_bom.add_patch(Rectangle((0.0, 0.825), 1.0, 0.075, fc="#E2E8F0", ec=BORDER, lw=0.6))
        for cx, h in zip(cols, hdrs):
            ax_bom.text(cx, 0.862, h, fontsize=6.6, fontweight="bold", color=INK_MAIN, va="center")

        bom_rows = [
            ("01", "Welded Engine Test-Stand Subframe + Bulkhead", "50x50 Steel + 316L SS", "1", "1240x820x370"),
            ("02", "Flat-4 Split Crankcase & 4 Finned Barrels", "Cast 356-T6 Alu / Nikasil", "1/4", "Ø85.5 Bore"),
            ("03", "Forged 4-Throw Crank, Flywheel & 4 Pistons", "4340 Steel / 4032 Alu", "1/4", "69.0 Stroke"),
            ("04", "Twin Cylinder Heads, Valves, DI H2 & Water Rails", "356-T6 Alu / 316L SS", "2/8", "15 bar DI"),
            ("05A", "Meyer US4389981A Upper-Trap Mixing Plenum", "6061-T6 Alu / Acrylic", "1", "Ø140 x 173"),
            ("05B", "Meyer Linear Tapered-Pin H2 Flow Control Valve", "316L SS / Brass Pin", "1", "34 mm Travel"),
            ("05C", "Cooled EGR Heat Exchanger & Dual Flame Arrestors", "316L SS / Sintered Bronze", "1/2", "Ø84 x 200"),
            ("06A", "Any-Water Tank, 50 µm Filter & Metering Pump", "HDPE / Polycarb / 12V", "1", "14 L Capacity"),
            ("06B", "Al-H2O Pressure Reactor + Al Pellet Cartridge", "316L SS ASME / Act-Al", "1", "Ø210, 8 bar PRV"),
            ("06C", "Moisture Condenser + Dual-Source H2 Quick-Port", "316L SS / SAE J2600", "1", "Ø124 x 330"),
            ("07", "Exhaust Headers, Muffler, H2 & Water-Mist Lines", "304/316L SS Tubing", "1 Set", "Ø14-Ø34 Tube"),
        ]
        y_row = 0.785
        for idx, r in enumerate(bom_rows):
            if idx % 2 == 1:
                ax_bom.add_patch(Rectangle((0.0, y_row - 0.032), 1.0, 0.068, fc="#F1F5F9", ec="none"))
            for cx, val in zip(cols, r):
                ax_bom.text(cx, y_row, val, fontsize=6.2, color=INK_MAIN, va="center")
            y_row -= 0.068

        fig2.savefig(SHEET2_PNG, dpi=220, facecolor=BG_PAPER)
        pdf.savefig(fig2, facecolor=BG_PAPER)
        plt.close(fig2)

    print(f"[Blueprints PDF] {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)", flush=True)
    print(f"[Sheet 1 PNG]    {SHEET1_PNG} ({os.path.getsize(SHEET1_PNG):,} bytes)", flush=True)
    print(f"[Sheet 2 PNG]    {SHEET2_PNG} ({os.path.getsize(SHEET2_PNG):,} bytes)", flush=True)


if __name__ in ("__main__", "generate_h2_ice_blueprints"):
    main()
