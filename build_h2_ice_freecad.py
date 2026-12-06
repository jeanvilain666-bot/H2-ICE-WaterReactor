r"""
Real-World Parametric FreeCAD 26.3 CAD Builder:
1.6 L Horizontally-Opposed Flat-4 Direct-Injection Hydrogen ICE (H2-ICE)
+ Stanley Meyer US4389981A (Cooled EGR, Upper-Trap Plenum, Linear Tapered-Pin
  H2 Flow Valve, Dual Flame-Quenching Arrestors) & CA2067735A1 (Direct Water-Mist)
+ On-Board Any-Water + Recyclable Aluminum (Al-H2O) Hydrogen Reactor Module
+ Dual-Source Quick-Disconnect H2 Feed Port.

Outputs inside d:\Patented Work\H2_ICE_WaterReactor\:
  - H2_ICE_WaterReactor_Powertrain.FCStd   (parametric assembly + Parameters sheet)
  - H2_ICE_WaterReactor_Powertrain.step    (complete AP214 STEP assembly)
  - step_parts/*.step                      (per-subassembly AP214 STEP files)
  - H2_ICE_Engineering_Specs.json          (bounding-box audit + engineering specs)
  - Apply_H2_ICE_Colors.FCMacro            (material palette & visibility macro)
"""

import os
import sys
import math
import json
import FreeCAD
import Part
import Import

V = FreeCAD.Vector

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
STEP_PARTS_DIR = os.path.join(OUT_DIR, "step_parts")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(STEP_PARTS_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# REAL-WORLD ENGINEERING PARAMETERS (all lengths in mm)
# ---------------------------------------------------------------------------
PARAMS = {
    # Engine core (1.6 L Flat-4 Direct-Injection H2-ICE)
    "Bore_mm":              85.5,
    "Stroke_mm":            69.0,
    "ConRod_Length_mm":    136.0,
    "Displacement_cc":    1584.5,
    "Compression_Ratio":    12.0,
    "Rated_Power_kW":       88.0,
    "Rev1_NA_Power_kW":     65.0,
    "Rated_RPM":          4800.0,
    "Peak_Torque_Nm":      205.0,
    "Rev1_NA_Torque_Nm":   142.0,
    "Turbo_Boost_Bar":       0.6,
    "Brake_Thermal_Eff":     0.39,
    "Lambda_LeanBurn":       2.2,
    "Cooled_EGR_Pct":       15.0,
    "DI_H2_Rail_Bar":       15.0,
    "WaterMist_Rail_Bar":    8.0,
    "Water_to_H2_Mass":      0.20,
    # On-Board Any-Water Al-H2O Reactor (Rev 2.0 Liquid-Cooled + Buffer + Exhaust Recovery)
    "Reactor_Press_Bar":     6.0,
    "Reactor_PRV_Bar":       8.0,
    "Reactor_OD_mm":       210.0,
    "Reactor_Wall_mm":       6.0,
    "Reactor_Cooling_UA_WK": 650.0,
    "H2_Buffer_Liters":      1.5,
    "Clean_Mist_Tank_L":     2.0,
    "Exh_Water_Recovery_Lh": 9.5,
    "Preheater_Watts":     150.0,
    "Water_Tank_Liters":    14.0,
    "Al_Cartridge_kg":       4.5,
    "H2_Yield_per_kgAl":     0.111,   # kg H2 per kg Al (+ 2.0 L H2O)
    "Cruise_15kW_H2_kg_h":   1.18,
    "Cruise_15kW_Al_kg_h":  10.6,
    "Cruise_15kW_H2O_L_h":  21.2,
    # Layout coordinates
    "Crank_Center_Z_mm":   250.0,
    "Frame_Length_mm":    1240.0,
    "Frame_Width_mm":      820.0,
    "Frame_Top_Z_mm":       74.0,
}

# Material palette: key -> ((R, G, B), Transparency_0_to_100)
MAT_STYLES = {
    "frame_steel":     ((0.20, 0.23, 0.27), 0),
    "rubber":          ((0.10, 0.10, 0.11), 0),
    "cast_alu":        ((0.73, 0.76, 0.80), 0),
    "machined_alu":    ((0.84, 0.87, 0.90), 0),
    "forged_steel":    ((0.46, 0.50, 0.56), 0),
    "flywheel_iron":   ((0.30, 0.33, 0.37), 0),
    "stainless_316":   ((0.78, 0.82, 0.86), 0),
    "exhaust_ss":      ((0.68, 0.63, 0.56), 0),
    "brass":           ((0.83, 0.65, 0.24), 0),
    "sintered_bronze": ((0.72, 0.48, 0.24), 0),
    "copper":          ((0.82, 0.44, 0.24), 0),
    "anodized_blue":   ((0.12, 0.48, 0.84), 0),
    "anodized_red":    ((0.82, 0.16, 0.16), 0),
    "anodized_green":  ((0.14, 0.62, 0.36), 0),
    "ceramic_white":   ((0.94, 0.94, 0.92), 0),
    "coil_black":      ((0.15, 0.16, 0.18), 0),
    "acrylic_clear":   ((0.82, 0.92, 0.98), 72),
    "water_blue":      ((0.16, 0.62, 0.92), 45),
    "al_pellets":      ((0.86, 0.89, 0.93), 0),
    "cutaway_red":     ((0.78, 0.20, 0.18), 0),
    "h2_glow_cyan":    ((0.22, 0.86, 0.98), 42),
}

COLOR_LOG = {}


# ---------------------------------------------------------------------------
# GEOMETRY PRIMITIVES & SAFE TANGENT-ARC PIPE SWEEPER
# ---------------------------------------------------------------------------
def add_part(doc, parent, name, shape, mat_key):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    parent.addObject(obj)
    COLOR_LOG[obj.Name] = mat_key
    return obj


def cyl_axis(radius, length, base, direction):
    return Part.makeCylinder(radius, length, V(*base), V(*direction))


def tube_axis(r_out, r_in, length, base, direction):
    outer = Part.makeCylinder(r_out, length, V(*base), V(*direction))
    inner = Part.makeCylinder(r_in, length + 2.0,
                              V(*base) - V(*direction).normalize() * 1.0,
                              V(*direction))
    return outer.cut(inner)


def box_centered(lx, ly, lz, cx, cy, cz):
    return Part.makeBox(lx, ly, lz, V(cx - lx / 2.0, cy - ly / 2.0, cz - lz / 2.0))


def make_pipe_pts(pts, radius, bend_r=None):
    """Sweep a circular profile cleanly along straight segments joined by exact tangent circular arcs."""
    vecs = [V(p[0], p[1], p[2]) for p in pts]
    if bend_r is None:
        bend_r = max(radius * 2.2, 12.0)

    if len(vecs) == 2:
        edge = Part.makeLine(vecs[0], vecs[1])
        wire = Part.Wire([edge])
    else:
        edges = []
        curr = vecs[0]
        for i in range(1, len(vecs) - 1):
            p_prev = vecs[i - 1]
            p_curr = vecs[i]
            p_next = vecs[i + 1]
            v1 = p_prev - p_curr
            v2 = p_next - p_curr
            l1 = v1.Length
            l2 = v2.Length
            if l1 < 1e-3 or l2 < 1e-3:
                continue
            u1 = v1 * (1.0 / l1)
            u2 = v2 * (1.0 / l2)
            dot = max(-0.9999, min(0.9999, u1.dot(u2)))
            angle = math.acos(dot)
            if abs(angle - math.pi) < 1e-2 or angle < 1e-2:
                if (p_curr - curr).Length > 1e-3:
                    edges.append(Part.makeLine(curr, p_curr))
                curr = p_curr
                continue
            half_a = angle * 0.5
            lim1 = l1 * (0.85 if i == 1 else 0.46)
            lim2 = l2 * (0.85 if i == len(vecs) - 2 else 0.46)
            max_t = min(lim1, lim2)
            r_eff = min(bend_r, max_t * math.tan(half_a))
            t_dist = r_eff / math.tan(half_a)
            p_start = p_curr + u1 * t_dist
            p_end = p_curr + u2 * t_dist
            if (p_start - curr).Length > 1e-3:
                edges.append(Part.makeLine(curr, p_start))
            bis = (u1 + u2)
            bis.normalize()
            center = p_curr + bis * (r_eff / math.sin(half_a))
            mid_dir = p_curr - center
            mid_dir.normalize()
            p_mid = center + mid_dir * r_eff
            edges.append(Part.Arc(p_start, p_mid, p_end).toShape())
            curr = p_end
        if (vecs[-1] - curr).Length > 1e-3:
            edges.append(Part.makeLine(curr, vecs[-1]))
        wire = Part.Wire(edges)

    start_dir = vecs[1] - vecs[0]
    start_dir.normalize()
    circle = Part.Wire([Part.makeCircle(radius, vecs[0], start_dir)])
    try:
        return wire.makePipeShell([circle], True, True)
    except Exception:
        return wire.makePipe(Part.Face(circle))


def add_parameters_spreadsheet(doc):
    ss = doc.addObject("Spreadsheet::Sheet", "Parameters")
    ss.set("A1", "Parameter")
    ss.set("B1", "Value")
    ss.set("C1", "Engineering Note")
    notes = {
        "Bore_mm": "85.5 mm honed flat-4 cylinder bore",
        "Stroke_mm": "69.0 mm forged crankshaft stroke",
        "ConRod_Length_mm": "136.0 mm forged H-beam connecting rod",
        "Displacement_cc": "1.585 L 4-cylinder horizontally-opposed",
        "Compression_Ratio": "12.0:1 high-efficiency H2 direct injection",
        "Rated_Power_kW": "65 kW (87 hp) @ 4800 RPM",
        "Rated_RPM": "Peak power engine speed",
        "Peak_Torque_Nm": "142 Nm @ 3200 RPM",
        "Brake_Thermal_Eff": "39% lean-burn + cooled EGR + water mist",
        "Lambda_LeanBurn": "Ultra-lean air-fuel equivalence ratio",
        "Cooled_EGR_Pct": "US4389981A cooled EGR flame moderation",
        "DI_H2_Rail_Bar": "In-cylinder post-IVC H2 injection pressure",
        "WaterMist_Rail_Bar": "CA2067735A1 direct knock/NOx water cooling",
        "Water_to_H2_Mass": "Water-mist mass fraction for charge cooling",
        "Reactor_Press_Bar": "Nominal Al-H2O hydrogen generation pressure",
        "Reactor_PRV_Bar": "ASME pressure relief valve setpoint",
        "Reactor_OD_mm": "316L stainless pressure vessel OD",
        "Reactor_Wall_mm": "Pressure-rated 316L cylinder wall thickness",
        "Water_Tank_Liters": "Any-water onboard reservoir capacity",
        "Al_Cartridge_kg": "Replaceable activated-Al pellet cartridge",
        "H2_Yield_per_kgAl": "2Al + 6H2O -> 2Al(OH)3 + 3H2 stoichiometry",
        "Cruise_15kW_H2_kg_h": "Steady 15 kW cruise H2 consumption",
        "Cruise_15kW_Al_kg_h": "Stoichiometric Al consumption @ 15 kW",
        "Cruise_15kW_H2O_L_h": "Stoichiometric water input @ 15 kW",
        "Crank_Center_Z_mm": "Crankshaft axis elevation above Z=0 datum",
        "Frame_Length_mm": "Welded tubular steel test-stand length",
        "Frame_Width_mm": "Welded tubular steel test-stand width",
        "Frame_Top_Z_mm": "Top rail datum of test subframe",
    }
    row = 2
    for k, val in PARAMS.items():
        ss.set(f"A{row}", k)
        ss.set(f"B{row}", str(val))
        ss.set(f"C{row}", notes.get(k, ""))
        row += 1
    return ss


# ---------------------------------------------------------------------------
# 01. WELDED TUBULAR STEEL AUTOMOTIVE TEST-STAND / SUBFRAME
# ---------------------------------------------------------------------------
def build_subframe(doc):
    grp = doc.addObject("App::Part", "01_TestStand_Subframe")
    z_foot = 24.0
    t = 50.0  # 50x50 mm structural steel tubing
    z_top = z_foot + t  # 74.0 mm

    # 6 Heavy rubber anti-vibration isolation feet (Z = 0..24)
    feet = []
    for x in (-580.0, 0.0, 580.0):
        for y in (-375.0, 375.0):
            feet.append(cyl_axis(34.0, z_foot, (x, y, 0.0), (0, 0, 1)))
    add_part(doc, grp, "Subframe_RubberFeet", Part.makeCompound(feet), "rubber")

    # Welded perimeter & cross-member frame (X: -620..+620, Y: -410..+410, Z: 24..74)
    rails = [
        # Long side rails
        box_centered(1240.0, t, t, 0.0, -385.0, z_foot + t / 2.0),
        box_centered(1240.0, t, t, 0.0, +385.0, z_foot + t / 2.0),
        # Cross members
        box_centered(t, 720.0, t, -595.0, 0.0, z_foot + t / 2.0),
        box_centered(t, 720.0, t, -345.0, 0.0, z_foot + t / 2.0),
        box_centered(t, 720.0, t,  -45.0, 0.0, z_foot + t / 2.0),
        box_centered(t, 720.0, t, +145.0, 0.0, z_foot + t / 2.0),
        box_centered(t, 720.0, t, +595.0, 0.0, z_foot + t / 2.0),
        # Longitudinal sub-rails for engine mounts & reactor bed
        box_centered(420.0, 40.0, 40.0, -210.0, -135.0, z_foot + 25.0),
        box_centered(420.0, 40.0, 40.0, -210.0, +135.0, z_foot + 25.0),
        box_centered(440.0, 40.0, 40.0, +370.0, -200.0, z_foot + 25.0),
        box_centered(440.0, 40.0, 40.0, +370.0, +145.0, z_foot + 25.0),
    ]
    add_part(doc, grp, "Subframe_SteelChassis", Part.makeCompound(rails), "frame_steel")

    # Steel floor pans (engine drip pan + reactor stainless containment deck)
    pan_eng = box_centered(640.0, 680.0, 6.0, -260.0, 0.0, z_top + 3.0)
    pan_rx = box_centered(445.0, 710.0, 6.0, +372.0, 0.0, z_top + 3.0)
    add_part(doc, grp, "Subframe_EngineDeck", pan_eng, "frame_steel")
    add_part(doc, grp, "Subframe_ReactorDeck", pan_rx, "stainless_316")

    # 4 Elastomeric engine mounting pedestals supporting crankcase (Z = 80..172)
    mounts = []
    pads = []
    for mx in (-335.0, -65.0):
        for my in (-125.0, +125.0):
            mounts.append(box_centered(36.0, 36.0, 72.0, mx, my, 116.0))
            pads.append(cyl_axis(22.0, 22.0, (mx, my, 152.0), (0, 0, 1)))
    add_part(doc, grp, "Engine_MountBrackets", Part.makeCompound(mounts), "frame_steel")
    add_part(doc, grp, "Engine_RubberMounts", Part.makeCompound(pads), "rubber")

    # Rear safety divider bulkhead between hot engine flywheel and reactor module (X = +112)
    bulkhead = box_centered(8.0, 740.0, 290.0, +112.0, 0.0, z_top + 6.0 + 145.0)
    # Cut clean pass-through grommet holes for H2, isolated distilled water-mist, and rear exhaust lines
    bulkhead = bulkhead.cut(cyl_axis(22.0, 30.0, (+98.0, -104.0, 320.0), (1, 0, 0)))
    bulkhead = bulkhead.cut(cyl_axis(16.0, 30.0, (+98.0, -325.0, 290.0), (1, 0, 0)))
    bulkhead = bulkhead.cut(cyl_axis(24.0, 30.0, (+98.0, +340.0, 138.0), (1, 0, 0)))
    add_part(doc, grp, "Thermal_Safety_Bulkhead", bulkhead, "stainless_316")

    # Elastomer pass-through sealing grommets seated flush inside bulkhead openings
    grommets = Part.makeCompound([
        tube_axis(22.5, 9.0, 14.0, (+105.0, -104.0, 320.0), (1, 0, 0)),
        tube_axis(16.5, 6.5, 14.0, (+105.0, -325.0, 290.0), (1, 0, 0)),
        tube_axis(24.5, 19.5, 14.0, (+105.0, +340.0, 138.0), (1, 0, 0)),
    ])
    add_part(doc, grp, "Thermal_Bulkhead_Grommets", grommets, "rubber")

    return grp


# ---------------------------------------------------------------------------
# 02. 1.6 L FLAT-4 CRANKCASE & FINNED CYLINDER BARRELS (CYL 1 CUTAWAY!)
# ---------------------------------------------------------------------------
def build_engine_block(doc):
    grp = doc.addObject("App::Part", "02_Flat4_EngineBlock_And_Crankcase")
    zc = PARAMS["Crank_Center_Z_mm"]  # 250.0

    # Cast aluminum split flat-4 crankcase (X: -385..-5, Y: -105..+105, Z: 168..332)
    case = box_centered(380.0, 210.0, 164.0, -195.0, 0.0, zc)
    # Taper top & bottom chamfered shoulders
    case = case.fuse(cyl_axis(98.0, 380.0, (-385.0, 0.0, zc), (1, 0, 0)))
    # Hollow main crankshaft tunnel (R = 64 mm) so crank throws rotate visibly
    case = case.cut(cyl_axis(66.0, 410.0, (-400.0, 0.0, zc), (1, 0, 0)))
    # Front-right cutaway pocket on crankcase around Cyl 1 (X: -365..-245, Y: -115..-10, Z: 236..366)
    cut_case = Part.makeBox(122.0, 125.0, 136.0, V(-366.0, -120.0, zc - 14.0))
    case = case.cut(cut_case)
    # Rear bellhousing flange (X = -15..+8)
    bell = tube_axis(142.0, 118.0, 26.0, (-15.0, 0.0, zc), (1, 0, 0))
    # Cut top notch in bellhousing so flywheel teeth show nicely
    bell = bell.cut(Part.makeBox(40.0, 180.0, 110.0, V(-20.0, -90.0, zc + 55.0)))
    case = case.fuse(bell)
    # Crankcase center seam flange bolts
    ribs = []
    for bx in (-360.0, -295.0, -225.0, -155.0, -85.0, -25.0):
        ribs.append(box_centered(12.0, 224.0, 18.0, bx, 0.0, zc + 82.0))
        ribs.append(box_centered(12.0, 224.0, 18.0, bx, 0.0, zc - 82.0))
    case = case.fuse(Part.makeCompound(ribs))
    add_part(doc, grp, "Crankcase_CastAlu", case, "cast_alu")

    # Deep finned aluminum oil sump pan (Z = 114..168)
    sump = box_centered(350.0, 186.0, 54.0, -195.0, 0.0, 141.0)
    fin_list = [sump]
    for fx in range(-355, -30, 24):
        fin_list.append(box_centered(6.0, 198.0, 10.0, float(fx), 0.0, 118.0))
    add_part(doc, grp, "OilSump_FinnedAlu", Part.makeCompound(fin_list), "cast_alu")

    # 4 Opposed Cylinder Barrels: Ø85.5 mm bore (R=42.75), OD Ø104 mm (R=52), fins Ø128 mm (R=64)
    # Length along Y from |Y| = 105 to |Y| = 233 (128 mm)
    r_bore = PARAMS["Bore_mm"] / 2.0  # 42.75 mm
    r_wall = 52.0
    r_fin = 64.0
    cyl_len = 128.0

    def make_barrel(cx, side_sign, is_cutaway=False):
        y0 = side_sign * 105.0
        d_vec = (0, side_sign, 0)
        b = Part.makeCylinder(r_wall, cyl_len, V(cx, y0, zc), V(*d_vec))
        # 9 cooling fins along barrel
        for k in range(9):
            fy = y0 + side_sign * (12.0 + k * 12.8)
            b = b.fuse(Part.makeCylinder(r_fin, 3.6, V(cx, fy, zc), V(*d_vec)))
        # Bore out the exact Ø85.5 mm cylinder liner
        bore = Part.makeCylinder(r_bore, cyl_len + 24.0,
                                 V(cx, y0 - side_sign * 12.0, zc), V(*d_vec))
        b = b.cut(bore)
        if is_cutaway:
            # Cut away the upper-front quadrant so piston, rings, conrod & valves are crystal clear!
            # Cut X in [cx - 80, cx + 12], Z in [zc - 6, zc + 80] along entire barrel Y
            cut_box = Part.makeBox(92.0, cyl_len + 20.0, 86.0,
                                   V(cx - 80.0, y0 - cyl_len - 10.0, zc - 6.0))
            b = b.cut(cut_box)
        return b

    # Cyl 1 (Front-Right, -Y, CUTAWAY!)
    b1 = make_barrel(-305.0, -1, is_cutaway=True)
    # Paint a clean non-overlapping red cutaway-section highlight rim along Cyl 1 cut face
    rim1 = box_centered(5.0, 126.0, 10.0, -305.0 + 14.5, -169.0, zc + 49.0)
    b1 = b1.cut(rim1)
    add_part(doc, grp, "Cyl1_Barrel_Cutaway", b1, "machined_alu")
    add_part(doc, grp, "Cyl1_Cutaway_Highlight", rim1, "cutaway_red")

    # Cyl 2 (Rear-Right, -Y), Cyl 3 (Front-Left, +Y), Cyl 4 (Rear-Left, +Y)
    b2 = make_barrel(-155.0, -1, is_cutaway=False)
    b3 = make_barrel(-255.0, +1, is_cutaway=False)
    b4 = make_barrel(-105.0, +1, is_cutaway=False)
    add_part(doc, grp, "Cyl2_Barrel", b2, "machined_alu")
    add_part(doc, grp, "Cyl3_Barrel", b3, "machined_alu")
    add_part(doc, grp, "Cyl4_Barrel", b4, "machined_alu")

    return grp


# ---------------------------------------------------------------------------
# 03. ROTATING ASSEMBLY: CRANKSHAFT, FLYWHEEL, PULLEY, 4 PISTONS & CONRODS
# ---------------------------------------------------------------------------
def build_rotating_assembly(doc):
    grp = doc.addObject("App::Part", "03_Rotating_Assembly_Crank_Pistons")
    zc = PARAMS["Crank_Center_Z_mm"]   # 250.0
    r_crank = PARAMS["Stroke_mm"] / 2.0  # 34.5 mm
    r_piston = PARAMS["Bore_mm"] / 2.0 - 0.35  # 42.4 mm

    # --- A. Crankshaft + 4 Throws + Counterweights + Flywheel + Front Pulley (Rotates around X at Y=0, Z=250) ---
    crank_parts = []
    # Main journals along X from -435 to +45
    crank_parts.append(cyl_axis(22.0, 480.0, (-435.0, 0.0, zc), (1, 0, 0)))

    # 4 opposed crank throws (flat-4 boxer 180-deg phasing):
    # Cyl1 X=-305 (throw -Y), Cyl3 X=-255 (throw +Y), Cyl2 X=-155 (throw +Y), Cyl4 X=-105 (throw -Y)
    throws = [
        (-305.0, -1.0),
        (-255.0, +1.0),
        (-155.0, +1.0),
        (-105.0, -1.0),
    ]
    for tx, sign_y in throws:
        # Crank pin (Ø42 mm, length 26 mm)
        crank_parts.append(cyl_axis(20.0, 26.0, (tx - 13.0, sign_y * r_crank, zc), (1, 0, 0)))
        # Two forged webs + counterweights on opposite side
        for wx in (tx - 21.0, tx + 13.0):
            crank_parts.append(box_centered(8.0, 108.0, 54.0, wx + 4.0, 0.0, zc))
            # Counterweight lobe opposite throw
            crank_parts.append(cyl_axis(32.0, 8.0, (wx, -sign_y * 28.0, zc), (1, 0, 0)))

    # Rear Toothed Steel Flywheel (X = +16..+42, Ø260 mm) with starter teeth & lightening holes
    fw = cyl_axis(130.0, 24.0, (+16.0, 0.0, zc), (1, 0, 0))
    # Starter ring gear teeth (36 teeth)
    for i in range(36):
        ang = i * (2.0 * math.pi / 36.0)
        ty = 131.5 * math.cos(ang)
        tz = zc + 131.5 * math.sin(ang)
        tooth = box_centered(14.0, 8.0, 8.0, +28.0, ty, tz)
        tooth.rotate(V(+28.0, ty, tz), V(1, 0, 0), math.degrees(ang))
        fw = fw.fuse(tooth)
    # 6 symmetric lightening holes so rotation is super obvious visually!
    for i in range(6):
        ang = i * (2.0 * math.pi / 6.0)
        hy = 78.0 * math.cos(ang)
        hz = zc + 78.0 * math.sin(ang)
        fw = fw.cut(cyl_axis(22.0, 40.0, (+10.0, hy, hz), (1, 0, 0)))
    # Flywheel hub flange
    fw = fw.fuse(cyl_axis(46.0, 34.0, (+12.0, 0.0, zc), (1, 0, 0)))

    # Front Harmonic Balancer / Crank Pulley (X = -435..-398, Ø124 mm) with spokes/holes
    pulley = cyl_axis(62.0, 34.0, (-432.0, 0.0, zc), (1, 0, 0))
    pulley = pulley.cut(tube_axis(64.0, 54.0, 16.0, (-423.0, 0.0, zc), (1, 0, 0)))
    for i in range(4):
        ang = i * (math.pi / 2.0) + math.pi / 4.0
        pulley = pulley.cut(cyl_axis(13.0, 46.0, (-438.0, 34.0 * math.cos(ang), zc + 34.0 * math.sin(ang)), (1, 0, 0)))

    # Keep Crankshaft+Throws, Flywheel, and Pulley cleanly named so ShowcaseStudio rotates them together!
    add_part(doc, grp, "Crankshaft_ForgedSteel", Part.makeCompound(crank_parts), "forged_steel")
    add_part(doc, grp, "Flywheel_ToothedIron", fw, "flywheel_iron")
    add_part(doc, grp, "Front_CrankPulley", pulley, "anodized_blue")

    # --- B. 4 Forged Aluminum Pistons (with 3 ring grooves & wrist pin) + Connecting Rods ---
    def build_piston_and_rod(cx, side_sign, crank_sign, is_cyl1=False):
        # Crank pin Y = crank_sign * r_crank
        y_pin_crank = crank_sign * r_crank
        # Piston wrist pin sits along side_sign at distance L = 136 mm from crank pin
        y_wrist = y_pin_crank + side_sign * PARAMS["ConRod_Length_mm"]
        # Piston skirt extends from y_wrist - 22*side_sign to y_wrist + 30*side_sign (crown)
        crown_y = y_wrist + side_sign * 30.0
        skirt_y = y_wrist - side_sign * 22.0
        d_vec = (0, side_sign, 0)

        p = Part.makeCylinder(r_piston, 52.0, V(cx, skirt_y, zc), V(*d_vec))
        # High-compression 12.0:1 central combustion bowl on piston crown
        bowl = Part.makeCylinder(24.0, 8.0, V(cx, crown_y - side_sign * 6.0, zc), V(*d_vec))
        p = p.cut(bowl)
        # 3 piston ring grooves near crown
        for rg in (6.0, 11.5, 17.0):
            gy = crown_y - side_sign * rg
            ring_cut = tube_axis(r_piston + 2.0, r_piston - 3.0, 2.2, (cx, gy, zc), d_vec)
            p = p.cut(ring_cut)
        # Wrist pin (steel)
        wpin = cyl_axis(10.5, 64.0, (cx - 32.0, y_wrist, zc), (1, 0, 0))

        # Connecting rod (big end at crank pin -> H-beam shank -> small end at wrist pin)
        big_end = tube_axis(30.0, 20.2, 24.0, (cx - 12.0, y_pin_crank, zc), (1, 0, 0))
        small_end = tube_axis(16.0, 10.6, 22.0, (cx - 11.0, y_wrist, zc), (1, 0, 0))
        rod_mid_y = 0.5 * (y_pin_crank + y_wrist)
        shank = box_centered(14.0, abs(y_wrist - y_pin_crank) - 34.0, 18.0, cx, rod_mid_y, zc)
        rod = big_end.fuse(small_end).fuse(shank)

        if is_cyl1:
            # Separate high-contrast piston rings for Cyl 1 cutaway visual pop!
            rings = []
            for rg in (6.0, 11.5, 17.0):
                gy = crown_y - side_sign * rg
                rings.append(tube_axis(r_piston + 0.15, r_piston - 2.6, 1.8, (cx, gy, zc), d_vec))
            add_part(doc, grp, "Piston_Cyl1_Cutaway", p.fuse(wpin), "machined_alu")
            add_part(doc, grp, "PistonRings_Cyl1_Cutaway", Part.makeCompound(rings), "brass")
            add_part(doc, grp, "ConRod_Cyl1_Cutaway", rod, "forged_steel")
        else:
            return p.fuse(wpin), rod
        return None, None

    # Build Cyl 1 (separate animatable objects!)
    build_piston_and_rod(-305.0, -1.0, -1.0, is_cyl1=True)
    # Build Cyl 2, 3, 4
    other_pistons = []
    other_rods = []
    for cx, s_sign, c_sign in [(-155.0, -1.0, +1.0), (-255.0, +1.0, +1.0), (-105.0, +1.0, -1.0)]:
        pp, rr = build_piston_and_rod(cx, s_sign, c_sign, is_cyl1=False)
        other_pistons.append(pp)
        other_rods.append(rr)
    add_part(doc, grp, "Pistons_Cyl234", Part.makeCompound(other_pistons), "machined_alu")
    add_part(doc, grp, "ConRods_Cyl234", Part.makeCompound(other_rods), "forged_steel")

    return grp


# ---------------------------------------------------------------------------
# 04. CYLINDER HEADS, VALVES, DIRECT H2 INJECTORS & DIRECT WATER-MIST RAILS
# ---------------------------------------------------------------------------
def build_heads_and_injectors(doc):
    grp = doc.addObject("App::Part", "04_CylinderHeads_Valves_DI_Injectors")
    zc = PARAMS["Crank_Center_Z_mm"]  # 250.0

    # --- Right Cylinder Head (-Y side: Y = -305..-233, X = -375..-85, Z = 180..320) ---
    # Cut away the front upper section over Cyl 1 (X = -378..-292, Z = 244..330) to expose chamber, valves & injectors!
    head_r = box_centered(290.0, 72.0, 140.0, -230.0, -269.0, zc)
    # Combustion chambers hollowed on inner face (Y = -233..-250)
    for cx in (-305.0, -155.0):
        head_r = head_r.cut(cyl_axis(42.5, 20.0, (cx, -232.0, zc), (0, -1, 0)))
    # Cooling fin slots along outer face
    for kz in (-48.0, -24.0, 0.0, 24.0, 48.0):
        head_r = head_r.cut(box_centered(296.0, 12.0, 6.0, -230.0, -302.0, zc + kz))
    # Clean cutaway window on Cyl 1 head (exposes both Intake & Exhaust valves + chamber cleanly!)
    head_r = head_r.cut(Part.makeBox(120.0, 86.0, 120.0, V(-382.0, -312.0, zc - 38.0)))
    # Preserve machined Cyl 1 intake port flange collar above cutaway window so Intake_Runner_Cyl1 seats flush
    cyl1_port_flange = cyl_axis(21.0, 16.0, (-305.0, -238.0, 302.0), (0, 0, 1))
    add_part(doc, grp, "CylinderHead_Right_Cutaway", Part.makeCompound([head_r, cyl1_port_flange]), "cast_alu")

    # Right half-valve cover over Cyl 2 (leaves Cyl 1 exposed, with spark-plug bore)
    vc_r = box_centered(148.0, 34.0, 124.0, -158.0, -322.0, zc)
    vc_r = vc_r.cut(cyl_axis(8.5, 42.0, (-155.0, -301.0, zc), (0, -1, 0)))
    add_part(doc, grp, "ValveCover_Right_Cyl2", vc_r, "anodized_red")

    # --- Left Cylinder Head (+Y side: Y = +233..+305, X = -325..-35, Z = 180..320) ---
    head_l = box_centered(290.0, 72.0, 140.0, -180.0, +269.0, zc)
    for kz in (-48.0, -24.0, 0.0, 24.0, 48.0):
        head_l = head_l.cut(box_centered(296.0, 12.0, 6.0, -180.0, +302.0, zc + kz))
    add_part(doc, grp, "CylinderHead_Left", head_l, "cast_alu")

    vc_l = box_centered(286.0, 34.0, 124.0, -180.0, +322.0, zc)
    for cx_l in (-255.0, -105.0):
        vc_l = vc_l.cut(cyl_axis(8.5, 42.0, (cx_l, +301.0, zc), (0, +1, 0)))
    add_part(doc, grp, "ValveCover_Left", vc_l, "anodized_red")

    # --- Exposed Intake & Exhaust Valves + Springs in Cutaway Cylinder #1! ---
    def make_poppet_valve(vx, vz):
        # Valve head at Y = -248.5 facing +Y into bore, stem/retainer flush at Y = -302 (inside head plane)
        disc = cyl_axis(16.5, 4.5, (vx, -248.5, vz), (0, 1, 0))
        stem = cyl_axis(3.5, 54.0, (vx, -302.0, vz), (0, 1, 0))
        spring = tube_axis(11.5, 8.2, 34.0, (vx, -298.0, vz), (0, 1, 0))
        retainer = cyl_axis(12.5, 4.0, (vx, -302.0, vz), (0, 1, 0))
        return disc.fuse(stem).fuse(spring).fuse(retainer)

    add_part(doc, grp, "IntakeValve_Cyl1", make_poppet_valve(-275.0, zc + 12.0), "stainless_316")
    add_part(doc, grp, "ExhaustValve_Cyl1", make_poppet_valve(-332.0, zc - 20.0), "exhaust_ss")

    # --- Direct-Injection H2 Injectors (4x 316L Stainless), Direct Water-Mist Micro-Injectors (4x), & Spark Plugs ---
    h2_injs = []
    wm_injs = []
    plugs = []
    coils = []
    cyl_specs = [
        (-305.0, -1.0),
        (-155.0, -1.0),
        (-255.0, +1.0),
        (-105.0, +1.0),
    ]
    for cx, s in cyl_specs:
        # Direct H2 Injector (enters top-outer chamber at X=cx+14, |Y|=266 — clear of intake runners!)
        h2_body = cyl_axis(9.0, 56.0, (cx + 14.0, s * 266.0, zc + 52.0), (0, 0, 1))
        h2_tip = cyl_axis(4.2, 26.0, (cx + 14.0, s * 266.0, zc + 26.0), (0, 0, 1))
        h2_injs.append(h2_body.fuse(h2_tip))

        # Direct Water-Mist Micro-Injector (CA2067735A1, at X=cx-16, |Y|=286)
        wm_body = cyl_axis(7.5, 48.0, (cx - 16.0, s * 286.0, zc + 50.0), (0, 0, 1))
        wm_tip = cyl_axis(3.5, 24.0, (cx - 16.0, s * 286.0, zc + 26.0), (0, 0, 1))
        wm_injs.append(wm_body.fuse(wm_tip))

        # Cold-Range H2 Spark Plug + Outer Coil-on-Plug Boot (sits OUTSIDE valve cover at |Y|=348, zero valve clash!)
        p_hex = cyl_axis(7.5, 28.0, (cx, s * 246.0, zc), (0, s, 0))
        p_cer = cyl_axis(5.5, 65.0, (cx, s * 274.0, zc), (0, s, 0))
        plugs.append(p_hex.fuse(p_cer))
        c_pack = box_centered(24.0, 18.0, 24.0, cx, s * 348.0, zc)
        coils.append(c_pack)

    add_part(doc, grp, "Direct_H2_Injectors_316L", Part.makeCompound(h2_injs), "stainless_316")
    add_part(doc, grp, "Direct_WaterMist_Injectors", Part.makeCompound(wm_injs), "anodized_blue")
    add_part(doc, grp, "ColdRange_SparkPlugs", Part.makeCompound(plugs), "ceramic_white")
    add_part(doc, grp, "CoilOnPlug_Packs", Part.makeCompound(coils), "coil_black")

    # --- 316L Stainless Direct-Injection H2 Fuel Rails (Left & Right Banks) + End Plugs & Tee Blocks ---
    rail_h2_r = cyl_axis(11.0, 255.0, (-345.0, -266.0, zc + 114.0), (1, 0, 0))
    rail_h2_l = cyl_axis(11.0, 250.0, (-295.0, +266.0, zc + 114.0), (1, 0, 0))
    h2_caps = [
        cyl_axis(14.0, 10.0, (-353.0, -266.0, zc + 114.0), (1, 0, 0)),
        cyl_axis(14.0, 10.0, (-92.0,  -266.0, zc + 114.0), (1, 0, 0)),
        cyl_axis(14.0, 10.0, (-303.0, +266.0, zc + 114.0), (1, 0, 0)),
        cyl_axis(14.0, 10.0, (-47.0,  +266.0, zc + 114.0), (1, 0, 0)),
        box_centered(26.0, 26.0, 28.0, -110.0, -266.0, zc + 116.0),
        box_centered(26.0, 26.0, 28.0,  -65.0, +266.0, zc + 116.0),
    ]
    # Bosch-style H2 Rail Pressure Transducer (machined hex boss + stainless barrel + black 3-pin plug)
    sens_hex = cyl_axis(12.5, 9.0, (-322.0, -266.0, zc + 122.0), (0, 0, 1))
    sens_body = cyl_axis(9.5, 16.0, (-322.0, -266.0, zc + 131.0), (0, 0, 1))
    sens_plug = box_centered(16.0, 15.0, 14.0, -322.0, -266.0, zc + 154.0)
    add_part(doc, grp, "H2_DI_FuelRails_316L",
             Part.makeCompound([rail_h2_r, rail_h2_l] + h2_caps), "stainless_316")
    add_part(doc, grp, "H2_Rail_PressureSensor",
             Part.makeCompound([sens_hex, sens_body]), "stainless_316")
    add_part(doc, grp, "H2_Rail_Sensor_Connector", sens_plug, "coil_black")

    # --- Anodized-Blue Direct Water-Mist Rails (Left & Right Banks) + End Plugs & Tee Blocks ---
    rail_wm_r = cyl_axis(8.0, 255.0, (-345.0, -286.0, zc + 102.0), (1, 0, 0))
    rail_wm_l = cyl_axis(8.0, 250.0, (-295.0, +286.0, zc + 102.0), (1, 0, 0))
    wm_fittings = [
        cyl_axis(10.5, 9.0, (-352.0, -286.0, zc + 102.0), (1, 0, 0)),
        cyl_axis(10.5, 9.0, (-92.0,  -286.0, zc + 102.0), (1, 0, 0)),
        cyl_axis(10.5, 9.0, (-302.0, +286.0, zc + 102.0), (1, 0, 0)),
        cyl_axis(10.5, 9.0, (-47.0,  +286.0, zc + 102.0), (1, 0, 0)),
        box_centered(22.0, 22.0, 24.0, -105.0, -286.0, zc + 104.0),
        box_centered(22.0, 22.0, 24.0,  -65.0, +286.0, zc + 104.0),
    ]
    add_part(doc, grp, "WaterMist_DI_Rails",
             Part.makeCompound([rail_wm_r, rail_wm_l] + wm_fittings), "anodized_blue")

    return grp


# ---------------------------------------------------------------------------
# 05. MEYER US4389981A MIXING PLENUM, COOLED EGR, LINEAR VALVE & ARRESTORS
# ---------------------------------------------------------------------------
def build_meyer_plenum_and_valve(doc):
    grp = doc.addObject("App::Part", "05_Meyer_MixingPlenum_EGR_LinearValve")

    # --- A. Upper-Trap H2 / Cooled-EGR / Air Mixing Plenum (US4389981A Fig. 2) ---
    # Centered above crankcase at X = -205, Y = 0, Z = 365..485
    px, py = -205.0, 0.0
    plenum_base = cyl_axis(70.0, 34.0, (px, py, 365.0), (0, 0, 1))
    plenum_top = cyl_axis(70.0, 26.0, (px, py, 464.0), (0, 0, 1))
    # Upper H2 trap dome cap + pressure relief rupture valve on top
    dome = cyl_axis(46.0, 20.0, (px, py, 490.0), (0, 0, 1))
    prv_top = cyl_axis(12.0, 28.0, (px + 22.0, py, 510.0), (0, 0, 1))
    add_part(doc, grp, "Meyer_MixingPlenum_Housing", Part.makeCompound([plenum_base, plenum_top, dome]), "machined_alu")
    add_part(doc, grp, "Plenum_PressureReliefValve", prv_top, "brass")

    # Translucent inspection collar on mixing plenum showing internal H2 diffuser cone!
    plenum_glass = tube_axis(66.0, 60.0, 66.0, (px, py, 399.0), (0, 0, 1))
    plenum_glass = plenum_glass.cut(cyl_axis(32.0, 24.0, (-280.0, 0.0, 435.0), (1, 0, 0)))
    add_part(doc, grp, "Meyer_Plenum_SightCollar", plenum_glass, "acrylic_clear")
    # Internal upper H2 downward-deflecting trap baffle cone (US4389981A Claim 7-8)
    baffle = Part.makeCone(14.0, 44.0, 38.0, V(px, py, 424.0), V(0, 0, 1))
    add_part(doc, grp, "Meyer_UpperTrap_DiffuserCone", baffle, "brass")

    # High-flow pleated air intake filter cone + Rev 2.0 Turbocharger (0.6 bar) & Air-to-Air Intercooler
    air_neck = cyl_axis(32.0, 40.0, (-312.0, 0.0, 435.0), (1, 0, 0))
    # Intercooler core at X=-398..-332, Y=-85..+85, Z=391..479 + cast end tanks!
    ic_core = box_centered(66.0, 170.0, 88.0, -365.0, 0.0, 435.0)
    ic_tank_in = Part.makeCone(24.0, 46.0, 26.0, V(-424.0, 0.0, 435.0), V(1, 0, 0))
    ic_tank_out = Part.makeCone(46.0, 32.0, 26.0, V(-332.0, 0.0, 435.0), V(1, 0, 0))
    ic_fins = [ic_core, ic_tank_in, ic_tank_out]
    for iz in range(398, 476, 12):
        ic_fins.append(box_centered(72.0, 176.0, 3.0, -365.0, 0.0, float(iz)))
    add_part(doc, grp, "Turbo_ChargeAir_Intercooler", Part.makeCompound(ic_fins), "machined_alu")

    # Compact 0.6 bar Turbocharger (X=-465, Y=+125, Z=365) + Intake Filter Cone + Silicone Coupler
    t_comp = cyl_axis(36.0, 34.0, (-480.0, +125.0, 365.0), (1, 0, 0))
    t_coupler = cyl_axis(33.0, 18.0, (-490.0, +125.0, 365.0), (1, 0, 0))
    t_shaft = cyl_axis(16.0, 34.0, (-446.0, +125.0, 365.0), (1, 0, 0))
    t_turb = cyl_axis(34.0, 34.0, (-412.0, +125.0, 365.0), (1, 0, 0))
    t_pipe = make_pipe_pts([
        (-463.0, +125.0, 396.0), (-463.0, +125.0, 435.0),
        (-463.0,    0.0, 435.0), (-418.0,    0.0, 435.0),
    ], 22.0, 24.0)
    add_part(doc, grp, "Turbocharger_Compressor_Assy", Part.makeCompound([t_comp, t_coupler, t_pipe]), "machined_alu")
    add_part(doc, grp, "Turbocharger_Turbine_Hot", t_shaft.fuse(t_turb), "exhaust_ss")

    air_cone = Part.makeCone(44.0, 30.0, 74.0, V(-555.0, +125.0, 365.0), V(1, 0, 0))
    add_part(doc, grp, "AirFilter_IntakeCone", air_cone, "anodized_red")
    add_part(doc, grp, "AirIntake_ThrottleBody", air_neck, "machined_alu")

    # 4 Swept Aluminum Intake Runners from Mixing Plenum down to Cylinder Heads (clear of EGR & H2 injectors!)
    runners = []
    for cx, sy in [(-305.0, -1.0), (-155.0, -1.0), (-255.0, +1.0), (-105.0, +1.0)]:
        pts = [
            (px, sy * 58.0, 376.0),
            (cx, sy * 155.0, 376.0),
            (cx, sy * 238.0, 372.0),
            (cx, sy * 238.0, 304.0),
        ]
        runners.append(make_pipe_pts(pts, 16.5, bend_r=40.0))
    add_part(doc, grp, "Intake_Runners_Alu", Part.makeCompound(runners), "cast_alu")

    # --- B. Fine Linear Tapered-Pin H2 Flow Control Valve (US4389981A Fig. 3, Claims 3-5) ---
    # Prominently mounted on viewer-facing -Y side: X = -120..-20, Y = -120, Z = 455
    vx, vy, vz = -72.0, -120.0, 455.0
    # Machined stainless valve body with front cutaway window so tapered brass pin is clearly visible!
    v_body = box_centered(96.0, 46.0, 48.0, vx, vy, vz)
    v_body = v_body.cut(cyl_axis(16.0, 102.0, (vx - 51.0, vy, vz), (1, 0, 0)))
    # Cutaway window facing -Y
    v_body = v_body.cut(box_centered(56.0, 30.0, 26.0, vx, vy - 18.0, vz))
    # End caps, bottom DI takeoff port collar & vacuum shutoff solenoid actuator
    cap_l = cyl_axis(22.0, 14.0, (vx - 62.0, vy, vz), (1, 0, 0))
    cap_r = cyl_axis(22.0, 14.0, (vx + 48.0, vy, vz), (1, 0, 0))
    di_boss = cyl_axis(14.0, 14.0, (vx - 38.0, vy, vz - 32.0), (0, 0, 1))
    solenoid = cyl_axis(20.0, 46.0, (vx - 22.0, vy, vz + 24.0), (0, 0, 1))
    add_part(doc, grp, "Meyer_LinearValve_Body", Part.makeCompound([v_body, cap_l, cap_r, di_boss]), "stainless_316")
    add_part(doc, grp, "Vacuum_Shutoff_Solenoid", solenoid, "coil_black")

    # Animated Tapered Brass Metering Pin (73) + Pushrod (71) + Idle-Stop Knurled Nuts (63, 67)
    pin_cone = Part.makeCone(2.5, 11.5, 36.0, V(vx - 30.0, vy, vz), V(1, 0, 0))
    pin_rod = cyl_axis(4.5, 86.0, (vx - 68.0, vy, vz), (1, 0, 0))
    nut1 = cyl_axis(12.0, 7.0, (vx - 66.0, vy, vz), (1, 0, 0))
    nut2 = cyl_axis(12.0, 7.0, (vx + 10.0, vy, vz), (1, 0, 0))
    add_part(doc, grp, "LinearValve_TaperedPin_Assy",
             Part.makeCompound([pin_cone, pin_rod, nut1, nut2]), "brass")

    # --- C. Sintered-Bronze Flame Quenching / Flashback Arrestor #1 (Main H2 Line) ---
    # Inline right upstream of Linear Valve: X = +12..+74, Y = -120, Z = 455
    arr1_hex = cyl_axis(21.0, 18.0, (+10.0, vy, vz), (1, 0, 0)).fuse(
               cyl_axis(21.0, 18.0, (+60.0, vy, vz), (1, 0, 0)))
    arr1_core = cyl_axis(17.5, 36.0, (+26.0, vy, vz), (1, 0, 0))
    add_part(doc, grp, "H2_FlameArrestor_Housing", arr1_hex, "stainless_316")
    add_part(doc, grp, "H2_FlameArrestor_SinteredBronze", arr1_core, "sintered_bronze")

    # --- D. Cooled EGR Heat Exchanger & EGR Flashback Arrestor #2 (US4389981A Claims 1, 9, 17) ---
    # Mounted along +Y upper side: X = -240..-40, Y = +135, Z = 448 (clears all intake runners!)
    ey, ez = +135.0, 448.0
    egr_shell = cyl_axis(30.0, 200.0, (-240.0, ey, ez), (1, 0, 0))
    fins = [egr_shell]
    for fx in range(-230, -45, 14):
        fins.append(cyl_axis(42.0, 3.0, (float(fx), ey, ez), (1, 0, 0)))
    add_part(doc, grp, "Cooled_EGR_HeatExchanger", Part.makeCompound(fins), "stainless_316")

    # EGR Sintered-Bronze Quenching Arrestor coaxially inline at cooler exit + orthogonal return into Mixing Plenum
    egr_arr = cyl_axis(16.0, 36.0, (-276.0, ey, ez), (1, 0, 0))
    egr_pipe = make_pipe_pts([(-274.0, ey, ez), (-310.0, ey, ez), (-310.0, +48.0, ez), (-248.0, +48.0, ez)], 12.0, 30.0)
    add_part(doc, grp, "EGR_FlameArrestor_Bronze", egr_arr, "sintered_bronze")
    add_part(doc, grp, "EGR_Return_Tube", egr_pipe, "exhaust_ss")

    return grp


# ---------------------------------------------------------------------------
# 06. ON-BOARD ANY-WATER + RECYCLABLE ALUMINUM (Al-H2O) HYDROGEN REACTOR MODULE
# ---------------------------------------------------------------------------
def build_al_h2o_reactor_module(doc):
    grp = doc.addObject("App::Part", "06_Al_H2O_AnyWater_Reactor_Module")
    z_deck = 80.0

    # --- A. Translucent Any-Water Reservoir Tank (X: +375..+555, Y: -325..-85, Z: 80..395) ---
    tx, ty = +465.0, -205.0
    tank_outer = box_centered(180.0, 240.0, 310.0, tx, ty, z_deck + 155.0)
    tank_inner = box_centered(166.0, 226.0, 294.0, tx, ty, z_deck + 157.0)
    tank_shell = tank_outer.cut(tank_inner)
    # Top quick-fill neck + cap
    fill_neck = tube_axis(28.0, 22.0, 26.0, (tx, ty, z_deck + 310.0), (0, 0, 1))
    fill_cap = cyl_axis(32.0, 18.0, (tx, ty, z_deck + 332.0), (0, 0, 1))
    add_part(doc, grp, "AnyWater_Tank_Shell", tank_shell.fuse(fill_neck), "acrylic_clear")
    add_part(doc, grp, "AnyWater_FillCap", fill_cap, "anodized_blue")

    # Visible blue water volume inside tank (78% full!)
    water_vol = box_centered(162.0, 222.0, 232.0, tx, ty, z_deck + 124.0)
    add_part(doc, grp, "AnyWater_LiquidVolume", water_vol, "water_blue")

    # 50-micron Inline Particulate/Sea-Water Filter + 12V Diaphragm Metering Pump
    filt = cyl_axis(24.0, 96.0, (+320.0, -235.0, z_deck + 12.0), (0, 0, 1))
    filt_cap = cyl_axis(28.0, 16.0, (+320.0, -235.0, z_deck + 108.0), (0, 0, 1))
    pump_m = cyl_axis(32.0, 92.0, (+270.0, -135.0, z_deck + 42.0), (1, 0, 0))
    pump_h = box_centered(42.0, 58.0, 58.0, +252.0, -135.0, z_deck + 42.0)
    add_part(doc, grp, "Water_50um_InlineFilter", filt, "acrylic_clear")
    add_part(doc, grp, "Water_FilterCap_Pump", Part.makeCompound([filt_cap, pump_m, pump_h]), "anodized_blue")

    # --- B. 316L Stainless Pressure-Rated Al-H2O Reactor Vessel (X=+315, Y=+145, Z=80..470) ---
    rx, ry = +315.0, +145.0
    r_od = PARAMS["Reactor_OD_mm"] / 2.0   # 105.0 mm
    r_id = r_od - PARAMS["Reactor_Wall_mm"] # 99.0 mm
    z_bot = 132.0
    h_cyl = 278.0
    z_flange = z_bot + h_cyl  # 410.0

    # 4 welded stainless support legs + bottom dished Al(OH)3 recyclable slurry cone & drain valve
    legs = []
    for ang in (45, 135, 225, 315):
        rad = math.radians(ang)
        legs.append(cyl_axis(12.0, 62.0, (rx + 88.0 * math.cos(rad), ry + 88.0 * math.sin(rad), z_deck), (0, 0, 1)))
    slurry_cone = Part.makeCone(24.0, r_od, 34.0, V(rx, ry, z_bot - 34.0), V(0, 0, 1))
    drain_valve = cyl_axis(16.0, 26.0, (rx, ry, z_bot - 52.0), (0, 0, 1))
    drain_handle = box_centered(52.0, 10.0, 8.0, rx + 26.0, ry, z_bot - 42.0)

    # Main pressure vessel shell with Rev 2.0 316L Liquid Cooling Jacket & wide -Y sight slot!
    vessel = tube_axis(r_od, r_id, h_cyl, (rx, ry, z_bot), (0, 0, 1))
    # Top ASME bolted flange
    flange_top = tube_axis(r_od + 22.0, r_id, 18.0, (rx, ry, z_flange - 18.0), (0, 0, 1))
    # Rev 2.0 Outer 316L Liquid-Cooling Jacket (R_in=106, R_out=118, Z=150..385) around vessel
    jacket = tube_axis(r_od + 13.0, r_od + 1.0, 235.0, (rx, ry, z_bot + 18.0), (0, 0, 1))
    vessel = vessel.fuse(flange_top).fuse(slurry_cone).fuse(Part.makeCompound(legs)).fuse(jacket)
    # Cut a clean 74 mm wide inspection window facing -Y (so Al cartridge + reaction water are visible!)
    win_cut = box_centered(76.0, 80.0, 200.0, rx, ry - r_od, z_bot + 135.0)
    vessel = vessel.cut(win_cut)
    add_part(doc, grp, "Al_H2O_Reactor_Vessel_316L", vessel, "stainless_316")
    add_part(doc, grp, "AlOH3_Slurry_DrainValve", drain_valve.fuse(drain_handle), "brass")

    # Rev 2.0 12V 150W Thermostatic Reactor Sump Pre-Heater (-10 C Cold-Start Fix)
    preheater_probe = cyl_axis(10.0, 48.0, (rx, ry - 52.0, z_bot - 14.0), (0, 1, 0))
    preheater_cap = cyl_axis(16.0, 24.0, (rx, ry - 76.0, z_bot - 14.0), (0, 1, 0))
    add_part(doc, grp, "Reactor_12V_PreHeater", preheater_probe.fuse(preheater_cap), "anodized_red")

    # Rev 2.0 Reactor Liquid-Cooling Radiator + Shroud + Circulation Pump (UA >= 650 W/K)
    rad_core = box_centered(64.0, 196.0, 230.0, +515.0, +165.0, z_deck + 128.0)
    rad_fins = [rad_core]
    for rz in range(104, 316, 16):
        rad_fins.append(box_centered(70.0, 202.0, 4.0, +515.0, +165.0, float(rz)))
    rad_shroud = box_centered(22.0, 176.0, 180.0, +464.0, +165.0, z_deck + 128.0)
    rad_fan = cyl_axis(76.0, 12.0, (+440.0, +165.0, z_deck + 128.0), (1, 0, 0))
    rad_hoses = [
        make_pipe_pts([(rx + 84.0, ry + 78.0, 355.0), (rx + 84.0, +285.0, 355.0), (+515.0, +285.0, 355.0), (+515.0, +285.0, 305.0), (+515.0, +260.0, 305.0)], 8.5, 18.0),
        make_pipe_pts([(rx + 84.0, ry + 78.0, 170.0), (rx + 84.0, +285.0, 170.0), (+515.0, +285.0, 170.0), (+515.0, +285.0, 120.0), (+515.0, +260.0, 120.0)], 8.5, 18.0),
    ]
    add_part(doc, grp, "Reactor_LiquidCool_Radiator", Part.makeCompound(rad_fins + rad_hoses), "machined_alu")
    add_part(doc, grp, "Reactor_Cooling_FanShroud", rad_shroud.fuse(rad_fan), "coil_black")

    # Thick bolted borosilicate sight-window pane covering the reactor cutout
    sight_pane = box_centered(76.0, 8.0, 204.0, rx, ry - r_od + 2.0, z_bot + 135.0)
    add_part(doc, grp, "Reactor_SightWindow_Glass", sight_pane, "acrylic_clear")

    # Internal Removable Activated-Al Pellet Cartridge Basket (Animatable lift-out in ShowcaseStudio!)
    bask_wall = tube_axis(76.0, 71.0, 210.0, (rx, ry, z_bot + 38.0), (0, 0, 1))
    # Perforation holes on basket wall
    for kz in range(0, 5):
        for ka in range(0, 8):
            ang = math.radians(ka * 45.0)
            bask_wall = bask_wall.cut(
                cyl_axis(10.0, 24.0,
                         (rx + 64.0 * math.cos(ang), ry + 64.0 * math.sin(ang), z_bot + 62.0 + kz * 38.0),
                         (math.cos(ang), math.sin(ang), 0))
            )
    bask_bot = cyl_axis(76.0, 6.0, (rx, ry, z_bot + 38.0), (0, 0, 1))
    bask_handle = make_pipe_pts([(rx - 52.0, ry, z_bot + 248.0), (rx - 52.0, ry, z_bot + 276.0),
                                 (rx + 52.0, ry, z_bot + 276.0), (rx + 52.0, ry, z_bot + 248.0)], 5.0, 10.0)
    # Metallic activated-Aluminum pellet charge packed inside the basket
    pellets = []
    for lz in range(6):
        z_p = z_bot + 54.0 + lz * 28.0
        for ring_r, cnt in [(0.0, 1), (26.0, 6), (52.0, 12)]:
            for idx in range(cnt):
                ang = (idx / max(cnt, 1)) * 2.0 * math.pi + lz * 0.4
                px_p = rx + ring_r * math.cos(ang)
                py_p = ry + ring_r * math.sin(ang)
                pellets.append(Part.makeSphere(11.5, V(px_p, py_p, z_p)))
    add_part(doc, grp, "Al_Pellet_Cartridge_Basket",
             Part.makeCompound([bask_wall, bask_bot, bask_handle] + pellets), "al_pellets")

    # Quick-Clamp Bolted Top Dome Lid + 8 bar ASME PRV + Pressure Gauge (Animatable lift-out!)
    lid_flange = cyl_axis(r_od + 22.0, 16.0, (rx, ry, z_flange), (0, 0, 1))
    lid_dome = Part.makeCone(r_od - 8.0, 56.0, 32.0, V(rx, ry, z_flange + 16.0), V(0, 0, 1))
    lid_bolts = []
    for k in range(12):
        ang = math.radians(k * 30.0)
        lid_bolts.append(cyl_axis(6.5, 28.0, (rx + (r_od + 11.0) * math.cos(ang),
                                              ry + (r_od + 11.0) * math.sin(ang), z_flange - 6.0), (0, 0, 1)))
    prv_rx = cyl_axis(13.0, 42.0, (rx + 36.0, ry + 26.0, z_flange + 36.0), (0, 0, 1))
    gauge_stem = cyl_axis(7.0, 26.0, (rx - 32.0, ry - 28.0, z_flange + 36.0), (0, 0, 1))
    gauge_dial = cyl_axis(24.0, 16.0, (rx - 32.0, ry - 36.0, z_flange + 76.0), (0, 1, 0))
    add_part(doc, grp, "Reactor_TopLid_Assy",
             Part.makeCompound([lid_flange, lid_dome] + lid_bolts), "stainless_316")
    add_part(doc, grp, "Reactor_PRV_And_Gauge",
             Part.makeCompound([prv_rx, gauge_stem, gauge_dial]), "brass")

    # --- C. Vertical Finned Moisture Condenser / H2 Dryer Column (X=+185, Y=-45, Z=80..394) + Port Collars ---
    cx_c, cy_c = +185.0, -45.0
    cond = cyl_axis(48.0, 290.0, (cx_c, cy_c, z_deck + 24.0), (0, 0, 1))
    cond_base = cyl_axis(60.0, 24.0, (cx_c, cy_c, z_deck), (0, 0, 1))
    cond_in_gland = cyl_axis(14.0, 18.0, (cx_c, cy_c, z_deck + 312.0), (0, 0, 1))
    cond_out_gland = cyl_axis(13.0, 24.0, (cx_c, cy_c - 45.0, 345.0), (0, -1, 0))
    c_fins = [cond, cond_base, cond_in_gland, cond_out_gland]
    for fz in range(135, 370, 20):
        c_fins.append(cyl_axis(62.0, 3.0, (cx_c, cy_c, float(fz)), (0, 0, 1)))
    add_part(doc, grp, "H2_MoistureCondenser_Column", Part.makeCompound(c_fins), "stainless_316")

    # --- D. Dual-Source 3-Way H2 Selector Block + External Tank Quick-Disconnect + DI Booster ---
    # Positioned at X=+185, Y=-255, Z=230..310 (accepts Al-H2O Reactor OR External 350-bar Regulated H2 Tank!)
    sel_blk = box_centered(64.0, 72.0, 64.0, +185.0, -255.0, 255.0)
    sel_top_gland = cyl_axis(13.0, 14.0, (+185.0, -255.0, 285.0), (0, 0, 1))
    qd_port = cyl_axis(16.0, 48.0, (+185.0, -291.0, 255.0), (0, -1, 0))
    sel_handle = box_centered(14.0, 46.0, 10.0, +185.0, -255.0, 294.0)
    booster = cyl_axis(34.0, 96.0, (+136.0, -150.0, 255.0), (1, 0, 0))
    booster_collar = cyl_axis(15.0, 18.0, (+142.0, -150.0, 276.0), (0, 0, 1))
    add_part(doc, grp, "DualSource_H2_SelectorBlock", Part.makeCompound([sel_blk, sel_top_gland]), "machined_alu")
    add_part(doc, grp, "External_H2_QuickDisconnect", qd_port.fuse(sel_handle), "anodized_red")
    add_part(doc, grp, "H2_DI_Booster_Regulator", booster.fuse(booster_collar), "anodized_green")

    # --- E. Rev 2.0 1.5 L 15-bar H2 Buffer Accumulator + Machined Top Tee Block + Isolated 2.0 L Mist Tank ---
    buf_cyl = cyl_axis(54.0, 150.0, (+42.0, -245.0, 136.0), (0, 0, 1))
    buf_top = Part.makeSphere(54.0, V(+42.0, -245.0, 286.0))
    buf_bot = Part.makeSphere(54.0, V(+42.0, -245.0, 136.0))
    buf_stand = cyl_axis(40.0, 25.0, (+42.0, -245.0, z_deck), (0, 0, 1))
    buf_neck = cyl_axis(14.0, 26.0, (+42.0, -245.0, 332.0), (0, 0, 1))
    buf_tee = box_centered(32.0, 32.0, 30.0, +42.0, -245.0, 368.0)
    add_part(doc, grp, "H2_15bar_Buffer_Accumulator",
             Part.makeCompound([buf_cyl, buf_top, buf_bot, buf_stand, buf_neck, buf_tee]), "stainless_316")

    # Isolated 2.0 L Distilled Water-Mist Tank (X=+285, Y=-335, Z=80..255) — completely clear of Selector Block!
    mt_outer = box_centered(110.0, 96.0, 175.0, +285.0, -335.0, z_deck + 87.5)
    mt_inner = box_centered(98.0, 84.0, 162.0, +285.0, -335.0, z_deck + 89.0)
    mt_cap = cyl_axis(22.0, 14.0, (+285.0, -335.0, z_deck + 175.0), (0, 0, 1))
    mt_water = box_centered(94.0, 80.0, 128.0, +285.0, -335.0, z_deck + 72.0)
    add_part(doc, grp, "Clean_WaterMist_2L_Tank", mt_outer.cut(mt_inner), "acrylic_clear")
    add_part(doc, grp, "Clean_WaterMist_Liquid", mt_water, "water_blue")
    add_part(doc, grp, "Clean_WaterMist_Cap", mt_cap, "anodized_blue")

    return grp


# ---------------------------------------------------------------------------
# 07. EXHAUST HEADERS, MUFFLER & EXACT TANGENT-ARC H2 / WATER PIPING
# ---------------------------------------------------------------------------
def build_exhaust_and_piping(doc):
    grp = doc.addObject("App::Part", "07_Exhaust_And_Piping_Manifolds")
    zc = PARAMS["Crank_Center_Z_mm"]

    # --- A. Stainless Exhaust Headers (exiting underside of both heads) + Rear Muffler ---
    exh_pipes = []
    # Right bank (-Y) headers (Cyl 1 & Cyl 2) -> sweep cleanly behind bellhousing & mounts (X=+30, Z=97.5) and clear Buffer
    exh_pipes.append(make_pipe_pts([
        (-305.0, -260.0, 182.0), (-305.0, -260.0, 100.0),
        (-155.0, -220.0, 100.0), (-50.0, -172.0, 97.5),
        (+30.0,  -172.0, 97.5), (+30.0, +175.0, 97.5), (+22.0, +210.0, 138.0),
    ], 17.0, 26.0))
    exh_pipes.append(make_pipe_pts([
        (-155.0, -260.0, 182.0), (-155.0, -260.0, 100.0),
        (-155.0, -220.0, 100.0),
    ], 17.0, 24.0))
    # Left bank (+Y) headers (Cyl 3 & Cyl 4) -> merge into rear muffler
    exh_pipes.append(make_pipe_pts([
        (-255.0, +260.0, 182.0), (-255.0, +260.0, 128.0),
        (-45.0,  +260.0, 128.0), (+22.0, +260.0, 138.0),
    ], 17.0, 30.0))
    exh_pipes.append(make_pipe_pts([
        (-105.0, +260.0, 182.0), (-105.0, +260.0, 128.0),
        (-45.0,  +260.0, 128.0),
    ], 17.0, 26.0))

    # Rear Stainless Muffler + Rev 2.0 Exhaust-Water Recovery Condenser + Turbo Up-Pipe
    muffler = cyl_axis(46.0, 170.0, (+22.0, +185.0, 138.0), (0, 1, 0))
    tailpipe = make_pipe_pts([(+22.0, +340.0, 138.0), (+135.0, +340.0, 138.0), (+135.0, +310.0, 185.0)], 19.0, 24.0)
    # Rev 2.0 Exhaust Water Recovery Condenser (X=+195, Y=+310, Z=86..265) -> recovers ~9.5 L/hr pure H2O!
    ex_cond = box_centered(120.0, 96.0, 175.0, +195.0, +310.0, 173.5)
    ex_fins = [ex_cond]
    for ez in range(100, 255, 18):
        ex_fins.append(box_centered(130.0, 106.0, 3.5, +195.0, +310.0, float(ez)))
    ex_vent = cyl_axis(20.0, 48.0, (+195.0, +310.0, 261.0), (0, 0, 1))
    # Turbocharger exhaust up-pipe from front-left header collector cleanly into turbine bottom inlet
    turbo_up = make_pipe_pts([
        (-255.0, +260.0, 128.0), (-395.0, +260.0, 128.0),
        (-395.0, +260.0, 285.0), (-395.0, +125.0, 285.0), (-395.0, +125.0, 336.0),
    ], 16.0, 24.0)
    # EGR Takeoff Line behind Left Cylinder Head (X=+22) up into Cooled EGR Heat Exchanger (Z=448)!
    egr_tap = make_pipe_pts([
        (+22.0, +225.0, 175.0), (+22.0, +225.0, 448.0), (+22.0, +135.0, 448.0), (-45.0, +135.0, 448.0)
    ], 12.0, 24.0)

    add_part(doc, grp, "Exhaust_Headers_Muffler_SS",
             Part.makeCompound(exh_pipes + [muffler, tailpipe, turbo_up, egr_tap] + ex_fins + [ex_vent]), "exhaust_ss")

    # --- B. High-Purity 316L Stainless Hydrogen Supply Piping (Orthogonal Mandrel-Bent Runs + Tee Fittings) ---
    h2_fittings = [
        cyl_axis(14.0, 16.0, (315.0, +145.0, 456.0), (0, 0, 1)),  # Reactor outlet gland
        box_centered(28.0, 28.0, 28.0, -110.0, -266.0, 392.0),    # H2 DI Tee splitter block
    ]
    h2_lines = [
        # Reactor Top Outlet -> Orthogonal mandrel bends above gauge (Z=518) -> Condenser Column Top Gland
        make_pipe_pts([(315.0, +145.0, 464.0), (315.0, +145.0, 518.0),
                       (185.0, +145.0, 518.0), (185.0, -45.0, 518.0), (185.0, -45.0, 396.0)], 9.0, 28.0),
        # Condenser Side Gland -> Selector Block Top Gland
        make_pipe_pts([(185.0, -110.0, 345.0), (185.0, -255.0, 345.0),
                       (185.0, -255.0, 287.0)], 8.5, 26.0),
        # Selector Block -> DI Booster Regulator Inlet
        make_pipe_pts([(185.0, -220.0, 255.0), (272.0, -220.0, 255.0),
                       (272.0, -150.0, 255.0), (228.0, -150.0, 255.0)], 8.5, 26.0),
        # Booster Top Gland -> Bulkhead Grommet (+112,-104,320) -> Clear Above Buffer Dome -> Buffer Top Tee (+42,-245,368)
        make_pipe_pts([(142.0, -150.0, 276.0), (142.0, -150.0, 320.0), (142.0, -104.0, 320.0),
                       (92.0, -104.0, 320.0), (92.0, -104.0, 368.0),
                       (92.0, -245.0, 368.0), (54.0, -245.0, 368.0)], 8.5, 20.5),
        # Buffer Tee Vertical Outlet -> Orthogonal Alignment Coaxially into Flame Arrestor #1 Hex Collar
        make_pipe_pts([(42.0, -245.0, 378.0), (42.0, -245.0, 455.0),
                       (104.0, -245.0, 455.0), (104.0, -120.0, 455.0), (74.0, -120.0, 455.0)], 8.5, 22.0),
        # Flame Arrestor #1 -> Meyer Linear Flow Valve
        make_pipe_pts([(12.0, -120.0, 455.0), (-20.0, -120.0, 455.0)], 8.5, 18.0),
        # Meyer Linear Valve Outlet -> Upper-Trap Mixing Plenum Dome (enters at Z=498 above brass diffuser cone!)
        make_pipe_pts([(-124.0, -120.0, 455.0), (-205.0, -120.0, 455.0),
                       (-205.0, -120.0, 498.0), (-205.0, -36.0, 498.0)], 7.5, 19.5),
        # Meyer Valve Bottom DI Boss (-110,-120,425) -> Tee Splitter (-110,-266,392) -> Right & Left 316L Rails
        make_pipe_pts([(-110.0, -120.0, 428.0), (-110.0, -266.0, 428.0),
                       (-110.0, -266.0, 364.0)], 7.0, 22.0),
        make_pipe_pts([(-102.0, -266.0, 392.0), (-65.0, -266.0, 392.0),
                       (-65.0, +266.0, 392.0), (-65.0, +266.0, zc + 116.0)], 7.0, 21.0),
    ]
    add_part(doc, grp, "H2_Stainless_SupplyPiping", Part.makeCompound(h2_lines + h2_fittings), "stainless_316")

    # --- C. Blue Water Supply (Raw Tank -> Reactor) & Isolated Distilled Water-Mist Piping ---
    w_fittings = [
        cyl_axis(11.0, 12.0, (370.0, -235.0, 118.0), (1, 0, 0)),   # Raw tank bulkhead gland
        cyl_axis(11.0, 14.0, (194.0, +145.0, 365.0), (1, 0, 0)),   # Reactor jacket water inlet gland
        box_centered(24.0, 24.0, 24.0, -105.0, -286.0, 378.0),     # Water-Mist splitter tee block
    ]
    water_lines = [
        # Raw Any-Water Tank -> Inline 50um Filter
        make_pipe_pts([(375.0, -235.0, 118.0), (320.0, -235.0, 118.0)], 7.0, 16.0),
        # Filter Top Outlet (seated at Z=186) -> Overhead into 12V Diaphragm Pump Head (clears motor body!)
        make_pipe_pts([(320.0, -235.0, 186.0), (320.0, -235.0, 226.0),
                       (252.0, -235.0, 226.0), (252.0, -135.0, 226.0), (252.0, -135.0, 150.0)], 6.5, 19.0),
        # Pump Head Outlet -> Orthogonal Feed into Reactor Cooling Jacket Inlet Gland
        make_pipe_pts([(252.0, -106.0, 122.0), (252.0, +45.0, 122.0), (182.0, +45.0, 122.0),
                       (182.0, +145.0, 122.0), (182.0, +145.0, 365.0), (204.0, +145.0, 365.0)], 6.5, 18.0),
        # Exhaust Condenser Distilled Drain (flush at X=+254, zero gap!) -> Perimeter -> 2L Clean Mist Tank
        make_pipe_pts([(254.0, +310.0, 96.0), (572.0, +310.0, 96.0),
                       (572.0, -345.0, 96.0), (340.0, -345.0, 96.0)], 5.5, 18.0),
        # Isolated 2L Mist Tank -> Bulkhead Grommet (Y=-325, Z=290) -> Water-Mist Tee Block (-105,-286,378) -> Right Rail
        make_pipe_pts([(236.0, -325.0, 145.0), (214.0, -325.0, 145.0), (214.0, -325.0, 290.0),
                       (-65.0, -325.0, 290.0), (-65.0, -362.0, 290.0), (-65.0, -362.0, 378.0),
                       (-105.0, -362.0, 378.0), (-105.0, -286.0, 378.0), (-105.0, -286.0, zc + 102.0)], 6.0, 16.5),
        # Water-Mist Tee Splitter -> Crossover over Crankcase (X=-30, Z=378) -> Left Water-Mist Rail
        make_pipe_pts([(-96.0, -286.0, 378.0), (-30.0, -286.0, 378.0),
                       (-30.0, +286.0, 378.0), (-65.0, +286.0, 378.0), (-65.0, +286.0, zc + 102.0)], 6.0, 16.0),
    ]
    add_part(doc, grp, "Water_And_WaterMist_Piping", Part.makeCompound(water_lines + w_fittings), "anodized_blue")

    return grp


# ---------------------------------------------------------------------------
# MAIN BUILD & AUDIT
# ---------------------------------------------------------------------------
def main():
    doc = FreeCAD.newDocument("H2_ICE_WaterReactor_Powertrain")
    add_parameters_spreadsheet(doc)

    g1 = build_subframe(doc)
    g2 = build_engine_block(doc)
    g3 = build_rotating_assembly(doc)
    g4 = build_heads_and_injectors(doc)
    g5 = build_meyer_plenum_and_valve(doc)
    g6 = build_al_h2o_reactor_module(doc)
    g7 = build_exhaust_and_piping(doc)

    doc.recompute()

    # Save .FCStd
    fcstd_path = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Powertrain.FCStd")
    doc.saveAs(fcstd_path)
    print(f"[Saved] {fcstd_path}", flush=True)

    # Export complete AP214 STEP + individual subassembly STEP files
    sub_groups = [g1, g2, g3, g4, g5, g6, g7]
    step_full = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Powertrain.step")
    Import.export(sub_groups, step_full)
    print(f"[STEP Full] {step_full} ({os.path.getsize(step_full):,} bytes)", flush=True)

    audit = {"params": PARAMS, "subassemblies": {}, "overall_bbox_mm": {}}
    ox0 = oy0 = oz0 = 1e9
    ox1 = oy1 = oz1 = -1e9
    for g in sub_groups:
        sp = os.path.join(STEP_PARTS_DIR, f"{g.Name}.step")
        Import.export([g], sp)
        # Compute clean aggregate bounding box
        bx0 = by0 = bz0 = 1e9
        bx1 = by1 = bz1 = -1e9
        n_parts = 0
        for child in g.Group:
            if hasattr(child, "Shape") and not child.Shape.isNull():
                bb = child.Shape.BoundBox
                bx0, bx1 = min(bx0, bb.XMin), max(bx1, bb.XMax)
                by0, by1 = min(by0, bb.YMin), max(by1, bb.YMax)
                bz0, bz1 = min(bz0, bb.ZMin), max(bz1, bb.ZMax)
                n_parts += 1
        ox0, ox1 = min(ox0, bx0), max(ox1, bx1)
        oy0, oy1 = min(oy0, by0), max(oy1, by1)
        oz0, oz1 = min(oz0, bz0), max(oz1, bz1)
        audit["subassemblies"][g.Name] = {
            "parts": n_parts,
            "step_bytes": os.path.getsize(sp),
            "X": [round(bx0, 1), round(bx1, 1)],
            "Y": [round(by0, 1), round(by1, 1)],
            "Z": [round(bz0, 1), round(bz1, 1)],
        }
        print(f"  {g.Name:<42} parts={n_parts:2d}  X=[{bx0:6.1f},{bx1:6.1f}]  Y=[{by0:6.1f},{by1:6.1f}]  Z=[{bz0:5.1f},{bz1:5.1f}]", flush=True)

    audit["overall_bbox_mm"] = {
        "X": [round(ox0, 1), round(ox1, 1)],
        "Y": [round(oy0, 1), round(oy1, 1)],
        "Z": [round(oz0, 1), round(oz1, 1)],
        "LxWxH_mm": [round(ox1 - ox0, 1), round(oy1 - oy0, 1), round(oz1 - oz0, 1)],
    }
    specs_path = os.path.join(OUT_DIR, "H2_ICE_Engineering_Specs.json")
    with open(specs_path, "w", encoding="utf-8") as fp:
        json.dump(audit, fp, indent=2)
    print(f"[Overall BBox] LxWxH = {audit['overall_bbox_mm']['LxWxH_mm']} mm  (Zmin={oz0:.1f}, Zmax={oz1:.1f})", flush=True)

    # Write reusable color & visibility FreeCAD macro
    macro_path = os.path.join(OUT_DIR, "Apply_H2_ICE_Colors.FCMacro")
    with open(macro_path, "w", encoding="utf-8") as fp:
        fp.write("# Auto-generated FreeCAD Material Color & Visibility Macro for H2-ICE Powertrain\n")
        fp.write("import FreeCAD\n")
        fp.write(f"MAT_STYLES = {repr(MAT_STYLES)}\n")
        fp.write(f"COLOR_LOG = {repr(COLOR_LOG)}\n")
        fp.write("doc = FreeCAD.ActiveDocument\n")
        fp.write("if doc:\n")
        fp.write("    for o in doc.Objects:\n")
        fp.write("        if o.TypeId in ('App::Origin','App::Plane','App::Line') and getattr(o,'ViewObject',None):\n")
        fp.write("            o.ViewObject.Visibility = False\n")
        fp.write("    for n, mk in COLOR_LOG.items():\n")
        fp.write("        o = doc.getObject(n)\n")
        fp.write("        if o and getattr(o,'ViewObject',None):\n")
        fp.write("            rgb, tr = MAT_STYLES[mk]\n")
        fp.write("            o.ViewObject.ShapeColor = rgb\n")
        fp.write("            o.ViewObject.Transparency = tr\n")
    print(f"[Macro] {macro_path}", flush=True)


if __name__ in ("__main__", "build_h2_ice_freecad"):
    main()
