r"""
Decomposes H2_ICE_WaterReactor_Powertrain.FCStd into EVERY individual discrete
physical component, exports per-part AP214 STEP files into step_parts_individual/,
computes exact FreeCAD bounding boxes, solid volumes, and material masses into
separated_parts_catalog.json, and builds an exploded 3D FreeCAD assembly
H2_ICE_WaterReactor_Exploded.FCStd.
"""

import os
import json
import FreeCAD
import Part
import Import

V = FreeCAD.Vector

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
FCSTD_IN = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Powertrain.FCStd")
MACRO_IN = os.path.join(OUT_DIR, "Apply_H2_ICE_Colors.FCMacro")
EXP_FCSTD = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Exploded.FCStd")
IND_STEP_DIR = os.path.join(OUT_DIR, "step_parts_individual")
CAT_JSON = os.path.join(OUT_DIR, "separated_parts_catalog.json")
os.makedirs(IND_STEP_DIR, exist_ok=True)

# Real engineering densities (g/cm3)
DENSITY_G_CM3 = {
    "frame_steel":     7.85,
    "rubber":          1.20,
    "cast_alu":        2.68,
    "machined_alu":    2.70,
    "forged_steel":    7.85,
    "flywheel_iron":   7.10,
    "stainless_316":   7.99,
    "exhaust_ss":      7.90,
    "brass":           8.50,
    "sintered_bronze": 6.40,  # ~20% porous sintered bronze
    "copper":          8.96,
    "anodized_blue":   2.70,
    "anodized_red":    2.70,
    "anodized_green":  2.70,
    "ceramic_white":   3.90,  # Alumina ceramic
    "coil_black":      1.65,  # Potted epoxy / silicon steel composite
    "acrylic_clear":   1.19,
    "water_blue":      1.00,
    "al_pellets":      2.30,  # 316L basket + packed Al alloy pellets
    "cutaway_red":     2.70,
}

MAT_LABELS = {
    "frame_steel":     "ASTM A36 Structural Steel",
    "rubber":          "Neoprene / Shore 60A Elastomer",
    "cast_alu":        "356-T6 Cast Aluminum",
    "machined_alu":    "6061-T6 / 4032-T6 Billet Alu",
    "forged_steel":    "4340 Forged Chromoly Steel",
    "flywheel_iron":   "GGG-50 Nodular Ductile Iron",
    "stainless_316":   "316L Austenitic Stainless Steel",
    "exhaust_ss":      "304L / 316L Heat-Resistant SS",
    "brass":           "C36000 Free-Machining Brass",
    "sintered_bronze": "20 um Porous Sintered Bronze",
    "copper":          "C11000 Copper",
    "anodized_blue":   "6061-T6 Anodized Alu (Mist/H2O)",
    "anodized_red":    "6061-T6 Anodized Alu (Cover/QD)",
    "anodized_green":  "6061-T6 / 316L Booster Assy",
    "ceramic_white":   "Alumina Ceramic + Ni Electrode",
    "coil_black":      "Epoxy-Potted Silicon Steel",
    "acrylic_clear":   "Borosilicate Glass / Polycarb",
    "water_blue":      "Process Distilled / Feed Water",
    "al_pellets":      "316L Basket + Activated Al Charge",
    "cutaway_red":     "Section Highlight Coating",
}

# Rich functional specs keyed by separated part name (fallback uses subassembly/role)
PART_SPECS = {
    "Subframe_SteelChassis": "50x50x3 mm welded perimeter + 5 cross-members + 4 sub-rails; datum rail Z=74 mm.",
    "Subframe_EngineDeck": "6 mm laser-cut drip containment plate beneath engine bay (640x680 mm).",
    "Subframe_ReactorDeck": "6 mm 316L stainless spill/slurry containment deck (445x710 mm).",
    "Thermal_Safety_Bulkhead": "8 mm 316L firewall plate separating hot engine bay from reactor; H2/mist/exhaust grommets.",
    "H2_Rail_PressureSensor": "0-25 bar 316L Bosch-style hex-body fuel-rail pressure transducer (feeds ECU closed-loop trim).",
    "H2_Rail_Sensor_Connector": "3-pin epoxy-potted Deutsch/Bosch waterproof electrical harness socket on H2 rail sensor.",
    "Crankcase_CastAlu": "Horizontally-split 1.585 L flat-4 case, O132 main tunnel, O284 bellhousing, 12 seam flange bosses.",
    "OilSump_FinnedAlu": "Deep wet-sump pan + 14 bottom cooling fins (~3.8 L oil capacity, 15W-50 H2-ICE synthetic).",
    "Cyl1_Barrel_Cutaway": "O85.50 mm Nikasil bore x O104 OD x 128 mm L, 9 radial fins; front-upper cutaway.",
    "Cyl1_Cutaway_Highlight": "Section-plane reference trim rim along Cyl 1 upper cut face.",
    "Cyl2_Barrel": "O85.50 mm Nikasil bore x 128 mm L finned barrel (Rear-Right bank, X=-155).",
    "Cyl3_Barrel": "O85.50 mm Nikasil bore x 128 mm L finned barrel (Front-Left bank, X=-255).",
    "Cyl4_Barrel": "O85.50 mm Nikasil bore x 128 mm L finned barrel (Rear-Left bank, X=-105).",
    "Crankshaft_ForgedSteel": "180-deg flat-4 4-throw crank (34.5 mm throw = 69 mm stroke), O44 mains, O40 pins, 8 webs.",
    "Flywheel_ToothedIron": "O260 x 24 mm inertia flywheel, 36 starter ring teeth, 6 lightening bores.",
    "Front_CrankPulley": "O124 x 34 mm front harmonic balancer & accessory drive pulley.",
    "Piston_Cyl1_Cutaway": "O84.8 mm forged 4032-T6 piston, 12.0:1 bowl, O21x64 mm steel wrist pin (live cutaway).",
    "PistonRing_Cyl1_Top": "Top nitrided compression ring (O85.5 mm bore, 0.35 mm installed end gap).",
    "PistonRing_Cyl1_Second": "Second scraper compression ring (0.45 mm end gap, 120-deg staggered).",
    "PistonRing_Cyl1_Oil": "Bottom oil-control ring regulating cylinder wall film (zero oil knock).",
    "ConRod_Cyl1_Cutaway": "136.0 mm center-to-center forged 4340 H-beam rod (R/S ratio = 1.97).",
    "CylinderHead_Right_Cutaway": "Right-bank 2-cyl pent-roof head (Cyl 1 cutaway pocket exposing valves & DI ports).",
    "ValveCover_Right_Cyl2": "Anodized Cyl 2 rocker cover w/ O17 mm spark-plug well bore.",
    "CylinderHead_Left": "Left-bank 2-cyl pent-roof head (Cyl 3 & 4) w/ cooling fin slots.",
    "ValveCover_Left": "Full left-bank rocker cover w/ 2x O17 mm spark-plug well bores.",
    "IntakeValve_Cyl1": "O33 mm Inconel/316L intake valve, O7 mm stem, concentric spring & retainer (0-215 deg CAD).",
    "ExhaustValve_Cyl1": "O33 mm Inconel 751 exhaust valve, O7 mm stem, spring & retainer (515-720 deg CAD).",
    "H2_DI_FuelRail_Right": "O22 x 240 mm 316L seamless manifold feeding 15 bar H2 injectors (Cyl 1 & 2).",
    "H2_DI_FuelRail_Left": "O22 x 240 mm 316L seamless manifold feeding 15 bar H2 injectors (Cyl 3 & 4).",
    "H2_Rail_PressureTransducer": "0-25 bar piezo/strain H2 rail pressure sensor feeding ECU closed-loop trim.",
    "WaterMist_DI_Rail_Right": "O16 x 240 mm anodized 8 bar distilled water-mist manifold (Cyl 1 & 2).",
    "WaterMist_DI_Rail_Left": "O16 x 240 mm anodized 8 bar distilled water-mist manifold (Cyl 3 & 4).",
    "Meyer_MixingPlenum_Housing": "O140 x 173 mm US4389981A upper-trap mixing chamber (O2.2 lean air + 15% EGR + trim H2).",
    "Plenum_PressureReliefValve": "Brass/316L emergency top rupture relief valve on plenum dome (Z=510..538 mm).",
    "Meyer_Plenum_SightCollar": "O132 OD x 66 mm H polycarbonate inspection band w/ O64 mm throttle inlet.",
    "Meyer_UpperTrap_DiffuserCone": "C36000 brass downward-deflecting H2 baffle cone (US4389981A Claims 7-8).",
    "Turbo_ChargeAir_Intercooler": "Rev 2.0 66x170x88 mm air-to-air bar-and-plate intercooler w/ 7 cooling fins.",
    "Turbocharger_Compressor_Assy": "Rev 2.0 0.6 bar centrifugal compressor housing & compressed charge ducting.",
    "Turbocharger_Turbine_Hot": "304/316L turbine volute & shaft cartridge driven by left-bank exhaust.",
    "AirFilter_IntakeCone": "O96->O72 mm pleated high-flow intake air filter cone.",
    "AirIntake_ThrottleBody": "O64 mm CNC throttle neck feeding mixing plenum inlet.",
    "Meyer_LinearValve_Body": "Machined 316L US4389981A Fig. 3 cutaway housing w/ O32 bore & end caps.",
    "Vacuum_Shutoff_Solenoid": "12V failsafe normally-closed diaphragm/solenoid interlock (<200 ms H2 trip shutoff).",
    "LinearValve_TaperedPin_Assy": "C36000 tapered metering pin (O5->O23 mm), O9x86 mm pushrod & 2x knurled idle nuts.",
    "H2_FlameArrestor_Housing": "316L hex retaining fittings housing main H2 quenching core #1.",
    "H2_FlameArrestor_SinteredBronze": "20 um sintered porous bronze core (<0.64 mm H2 quenching distance).",
    "Cooled_EGR_HeatExchanger": "O60 x 200 mm 316L shell + 14x O84 mm fins cooling 15% recirculated exhaust.",
    "EGR_FlameArrestor_Bronze": "Secondary O32 x 38 mm sintered bronze arrestor protecting EGR plenum entry.",
    "EGR_Return_Tube": "O24 mm OD 316L return bend from EGR cooler into arrestor #2.",
    "AnyWater_Tank_Shell": "14.0 L translucent HDPE/PC raw water reservoir (tap, rain, brackish, or seawater).",
    "AnyWater_FillCap": "O64 mm vented Viton-sealed quick-fill neck cap.",
    "AnyWater_LiquidVolume": "Nominal 78% raw feed-water reserve (~10.9 L shown; 14.0 L full capacity).",
    "Water_50um_InlineFilter": "O48 x 96 mm 316L mesh particulate & sediment strainer bowl.",
    "Water_Filter_TopCap": "O56 x 16 mm anodized filter head cap w/ Viton seal.",
    "Water_MeteringPump_Motor": "12V DC brushed/BLDC PWM-controlled metering pump motor (O64 x 92 mm).",
    "Water_MeteringPump_Head": "8+ bar positive-displacement diaphragm pump head regulating reactor pressure.",
    "Al_H2O_Reactor_Vessel_316L": "ASME SA-240 O210x6 mm wall 316L reactor (6.0 bar nom, 32+ bar burst) + 316L cooling jacket.",
    "AlOH3_Slurry_DrainValve": "C36000 bottom cone drain ball valve recovering benign Al(OH)3 byproduct slurry.",
    "Reactor_12V_PreHeater": "Rev 2.0 12V 150W thermostatic sump cartridge eliminating -10 C cold-start delay.",
    "Reactor_LiquidCool_Radiator": "Rev 2.0 UA >= 650 W/K liquid cooling radiator + upper/lower circulation hoses.",
    "Reactor_Cooling_Shroud": "Compact ducted fan shroud directing airflow through cooling radiator core.",
    "Reactor_Cooling_Fan": "O152 mm 12V axial radiator cooling fan rejecting 45.5 kW peak Al-H2O reaction heat.",
    "Reactor_SightWindow_Glass": "76 x 204 x 8 mm tempered borosilicate viewport bolted over Viton/PTFE gaskets.",
    "Al_Pellet_Cartridge_Basket": "Perforated 316L lift-out basket loaded w/ 4.5 kg Ga-In-Sn/Bi-Sn activated Al pellets.",
    "Reactor_TopLid_Assy": "O254 x 16 mm 316L dished closure flange + 12x M12 star-torqued bolts (45 N.m).",
    "Reactor_8bar_ASME_PRV": "Calibrated 8.0 bar (116 psi) ASME Sec. VIII spring safety relief valve.",
    "Reactor_PressureGauge": "0-16 bar glycerin-damped stainless/brass local vessel pressure gauge.",
    "H2_MoistureCondenser_Column": "O96 x 290 mm 316L vertical column w/ 12x O124 fins drying warm wet reactor H2.",
    "DualSource_H2_SelectorBlock": "64 x 72 x 64 mm 6061-T6 3-way L-port selector (On-Board Reactor vs. External Tank).",
    "External_H2_QuickDisconnect": "Red SAE J2600 quick-disconnect port for optional 350 bar regulated external H2 tank.",
    "Selector_Manual_Handle": "3-way selector valve manual/indexed changeover lever.",
    "H2_DI_Booster_Regulator": "6 bar -> 15 bar H2 pneumatic/electric booster-regulator feeding DI fuel rails.",
    "H2_15bar_Buffer_Accumulator": "Rev 2.0 1.5 L 316L dome accumulator preventing transient sag (<2.2 bar) on step loads.",
    "Clean_WaterMist_2L_Tank": "Rev 2.0 isolated 2.0 L distilled water-mist reservoir (0.0 g NaCl into mist injectors).",
    "Clean_WaterMist_Liquid": "Ultra-pure distilled exhaust-condensate water reserve supplying 8 bar mist rails.",
    "Clean_WaterMist_Cap": "Anodized sealed cap protecting clean water-mist circuit from contamination.",
}


def compute_mass_kg(vol_mm3, mat_key):
    rho = DENSITY_G_CM3.get(mat_key, 2.70)
    return (vol_mm3 / 1000.0) * rho / 1000.0


def decompose_object(obj, mat_key):
    """Return list of (sep_name, subassembly_guess, shape, spec_str)."""
    name = obj.Name
    solids = obj.Shape.Solids
    n = len(solids)

    # Keep monolithic fused / finned assemblies intact cleanly as single logical parts
    monolithic = {
        "Subframe_SteelChassis", "Subframe_EngineDeck", "Subframe_ReactorDeck",
        "Thermal_Safety_Bulkhead", "H2_Rail_PressureSensor", "H2_Rail_Sensor_Connector",
        "Crankcase_CastAlu", "OilSump_FinnedAlu",
        "Cyl1_Barrel_Cutaway", "Cyl1_Cutaway_Highlight", "Cyl2_Barrel", "Cyl3_Barrel", "Cyl4_Barrel",
        "Crankshaft_ForgedSteel", "Flywheel_ToothedIron", "Front_CrankPulley",
        "Piston_Cyl1_Cutaway", "CylinderHead_Right_Cutaway", "ValveCover_Right_Cyl2",
        "CylinderHead_Left", "ValveCover_Left", "IntakeValve_Cyl1", "ExhaustValve_Cyl1",
        "Meyer_MixingPlenum_Housing", "Plenum_PressureReliefValve", "Meyer_Plenum_SightCollar",
        "Meyer_UpperTrap_DiffuserCone", "Turbo_ChargeAir_Intercooler",
        "Turbocharger_Compressor_Assy", "Turbocharger_Turbine_Hot", "AirFilter_IntakeCone",
        "AirIntake_ThrottleBody", "Meyer_LinearValve_Body", "Vacuum_Shutoff_Solenoid",
        "LinearValve_TaperedPin_Assy", "H2_FlameArrestor_Housing", "H2_FlameArrestor_SinteredBronze",
        "Cooled_EGR_HeatExchanger", "EGR_FlameArrestor_Bronze", "EGR_Return_Tube",
        "AnyWater_Tank_Shell", "AnyWater_FillCap", "AnyWater_LiquidVolume",
        "Water_50um_InlineFilter", "Al_H2O_Reactor_Vessel_316L", "AlOH3_Slurry_DrainValve",
        "Reactor_12V_PreHeater", "Reactor_LiquidCool_Radiator", "Reactor_SightWindow_Glass",
        "Al_Pellet_Cartridge_Basket", "Reactor_TopLid_Assy", "H2_MoistureCondenser_Column",
        "DualSource_H2_SelectorBlock", "H2_DI_Booster_Regulator",
        "H2_15bar_Buffer_Accumulator", "Clean_WaterMist_2L_Tank",
        "Clean_WaterMist_Liquid", "Clean_WaterMist_Cap",
    }

    if name in monolithic or n <= 1:
        spec = PART_SPECS.get(name, f"Machined/fabricated component in powertrain assembly.")
        return [(name, obj.Shape, spec)]

    out = []
    if name == "Subframe_RubberFeet":
        pos_names = ["FrontRight", "FrontLeft", "MidRight", "MidLeft", "RearRight", "RearLeft"]
        for i, s in enumerate(solids):
            lbl = pos_names[i] if i < len(pos_names) else f"{i+1}"
            out.append((f"Subframe_RubberFoot_{lbl}", s, "O68 x 24 mm 60A elastomer anti-vibration foot."))
    elif name == "Engine_MountBrackets":
        pos_names = ["FrontRight", "FrontLeft", "RearRight", "RearLeft"]
        for i, s in enumerate(solids):
            out.append((f"Engine_MountBracket_{pos_names[i]}", s, "36x36x72 mm ASTM A36 steel mounting pedestal."))
    elif name == "Engine_RubberMounts":
        pos_names = ["FrontRight", "FrontLeft", "RearRight", "RearLeft"]
        for i, s in enumerate(solids):
            out.append((f"Engine_RubberMount_{pos_names[i]}", s, "O44 x 22 mm neoprene vibration-isolating mount bushing."))
    elif name == "PistonRings_Cyl1_Cutaway":
        r_names = ["PistonRing_Cyl1_Top", "PistonRing_Cyl1_Second", "PistonRing_Cyl1_Oil"]
        for i, s in enumerate(solids):
            rn = r_names[i]
            out.append((rn, s, PART_SPECS[rn]))
    elif name == "ConRod_Cyl1_Cutaway":
        out.append(("ConRod_Cyl1_Cutaway", Part.makeCompound(solids), PART_SPECS["ConRod_Cyl1_Cutaway"]))
    elif name == "Pistons_Cyl234":
        cyl_ids = ["Cyl2", "Cyl3", "Cyl4"]
        for i, s in enumerate(solids):
            out.append((f"Piston_{cyl_ids[i]}", s, f"O84.8 mm 4032-T6 forged high-CR (12:1) piston & steel wrist pin ({cyl_ids[i]})."))
    elif name == "ConRods_Cyl234":
        cyl_ids = ["Cyl2", "Cyl3", "Cyl4"]
        for i in range(0, len(solids), 2):
            cid = cyl_ids[i // 2]
            pair = Part.makeCompound(solids[i:i + 2])
            out.append((f"ConRod_{cid}", pair, f"136.0 mm forged 4340 H-beam connecting rod ({cid})."))
    elif name == "Direct_H2_Injectors_316L":
        for i, s in enumerate(solids):
            out.append((f"Direct_H2_Injector_Cyl{i+1}", s, f"15 bar post-IVC outward-opening 316L H2 injector (Cyl {i+1}, SOI 225 CAD)."))
    elif name == "Direct_WaterMist_Injectors":
        for i, s in enumerate(solids):
            out.append((f"Direct_WaterMist_Injector_Cyl{i+1}", s, f"CA2067735A1 8 bar water-mist micro-injector (Cyl {i+1}, 20% H2O/H2)."))
    elif name == "ColdRange_SparkPlugs":
        for i, s in enumerate(solids):
            out.append((f"ColdRange_SparkPlug_Cyl{i+1}", s, f"M14 heat-range 8-9 non-platinum cold spark plug (Cyl {i+1}, 22 N.m)."))
    elif name == "CoilOnPlug_Packs":
        for i, s in enumerate(solids):
            out.append((f"CoilOnPlug_Pack_Cyl{i+1}", s, f"Exterior valve-cover inductive ignition coil pack (Cyl {i+1}, |Y|=348 mm)."))
    elif name == "Thermal_Bulkhead_Grommets":
        g_names = [
            ("Thermal_Grommet_H2_Line", "OD 45 mm / ID 18 mm elastomer sealing grommet for H2 Booster-to-Buffer line."),
            ("Thermal_Grommet_WaterMist", "OD 33 mm / ID 13 mm elastomer sealing grommet for isolated distilled mist line."),
            ("Thermal_Grommet_Exhaust", "OD 49 mm / ID 39 mm high-temp elastomer collar around rear exhaust tailpipe."),
        ]
        for i, s in enumerate(solids):
            gn, gs = g_names[i]
            out.append((gn, s, gs))
    elif name == "H2_DI_FuelRails_316L":
        r_right = Part.makeCompound([solids[0], solids[2], solids[3], solids[6]])
        r_left = Part.makeCompound([solids[1], solids[4], solids[5], solids[7]])
        out.append(("H2_DI_FuelRail_Right", r_right, PART_SPECS["H2_DI_FuelRail_Right"] + " Incl. hex end-plugs & feed tee."))
        out.append(("H2_DI_FuelRail_Left", r_left, PART_SPECS["H2_DI_FuelRail_Left"] + " Incl. hex end-plugs & feed tee."))
    elif name == "WaterMist_DI_Rails":
        w_right = Part.makeCompound([solids[0], solids[2], solids[3], solids[6]])
        w_left = Part.makeCompound([solids[1], solids[4], solids[5], solids[7]])
        out.append(("WaterMist_DI_Rail_Right", w_right, PART_SPECS["WaterMist_DI_Rail_Right"] + " Incl. hex end-plugs & feed tee."))
        out.append(("WaterMist_DI_Rail_Left", w_left, PART_SPECS["WaterMist_DI_Rail_Left"] + " Incl. hex end-plugs & feed tee."))
    elif name == "Intake_Runners_Alu":
        for i, s in enumerate(solids):
            out.append((f"Intake_Runner_Cyl{i+1}", s, f"O33 mm OD 356-T6 cast aluminum intake runner (Plenum -> Cyl {i+1})."))
    elif name == "Water_FilterCap_Pump":
        p_names = ["Water_Filter_TopCap", "Water_MeteringPump_Motor", "Water_MeteringPump_Head"]
        for i, s in enumerate(solids):
            out.append((p_names[i], s, PART_SPECS[p_names[i]]))
    elif name == "Reactor_Cooling_FanShroud":
        f_names = ["Reactor_Cooling_Shroud", "Reactor_Cooling_Fan"]
        for i, s in enumerate(solids):
            out.append((f_names[i], s, PART_SPECS[f_names[i]]))
    elif name == "Reactor_PRV_And_Gauge":
        out.append(("Reactor_8bar_ASME_PRV", solids[0], PART_SPECS["Reactor_8bar_ASME_PRV"]))
        out.append(("Reactor_PressureGauge", Part.makeCompound(solids[1:3]), PART_SPECS["Reactor_PressureGauge"]))
    elif name == "External_H2_QuickDisconnect":
        out.append(("External_H2_QuickDisconnect", solids[0], PART_SPECS["External_H2_QuickDisconnect"]))
        out.append(("Selector_Manual_Handle", solids[1], PART_SPECS["Selector_Manual_Handle"]))
    elif name == "Exhaust_Headers_Muffler_SS":
        e_map = [
            (0, "Exhaust_Header_Cyl1_Crossover", "O34 mm 304/316L right-bank Cyl 1 primary & under-sump crossover to rear collector."),
            (1, "Exhaust_Header_Cyl2_Stub", "O34 mm 304/316L Cyl 2 primary joining right-bank exhaust collector."),
            (2, "Exhaust_Header_Cyl3_Collector", "O34 mm 304/316L left-bank Cyl 3 primary & rear collector to muffler."),
            (3, "Exhaust_Header_Cyl4_Stub", "O34 mm 304/316L Cyl 4 primary merging into left exhaust collector."),
            (4, "Exhaust_Muffler_316L", "O92 x 170 mm 316L stainless acoustic absorption muffler."),
            (5, "Exhaust_Tailpipe_SS", "O38 mm OD rear exhaust duct passing through bulkhead grommet to condenser."),
            (6, "Turbo_Exhaust_UpPipe", "O32 mm OD 316L insulated up-pipe feeding turbocharger hot turbine."),
            (7, "Cooled_EGR_TakeoffLine", "O24 mm OD EGR tap line feeding 15% exhaust up to heat exchanger (Z=448)."),
        ]
        for idx, ename, espec in e_map:
            out.append((ename, solids[idx], espec))
        out.append(("Exhaust_WaterRecovery_Condenser", Part.makeCompound(solids[8:]), "Rev 2.0 finned exhaust steam condenser recovering ~9.5 L/hr distilled H2O."))
    elif name == "H2_Stainless_SupplyPiping":
        h_names = [
            ("H2_Tube_Reactor_To_Condenser", "O18 mm 316L arch routing wet reactor H2 above PRV gauge into condenser top."),
            ("H2_Tube_Condenser_To_Selector", "O17 mm 316L dry H2 line from moisture condenser into 3-way selector block."),
            ("H2_Tube_Selector_To_Booster", "O17 mm 316L feed line from 3-way selector into DI booster inlet."),
            ("H2_Tube_Booster_To_Buffer", "O17 mm 316L high-pressure feed crossing thermal bulkhead to buffer top apex."),
            ("H2_Tube_Buffer_To_Arrestor", "O17 mm 316L line from 15 bar buffer accumulator into flame arrestor #1."),
            ("H2_Tube_Arrestor_To_MeyerValve", "O17 mm 316L coupling tube from flame arrestor #1 to Meyer linear valve."),
            ("H2_Tube_MeyerValve_To_Plenum", "O15 mm 316L metered pilot/trim line into upper-trap mixing plenum dome."),
            ("H2_Tube_DI_Distribution_Riser", "O14 mm 316L high-pressure distribution feed to right-bank DI fuel rail."),
            ("H2_Tube_LeftRail_Crossover", "O14 mm 316L overhead H2 rail bridge linking right & left DI rails."),
            ("H2_Reactor_Outlet_Gland", "O28 mm 316L compression outlet gland on reactor dome apex (Z=456..472 mm)."),
            ("H2_DI_Splitter_Tee_Block", "28x28x28 mm 316L high-pressure distribution tee splitting H2 to right & left rails."),
        ]
        for i, s in enumerate(solids):
            hn, hs = h_names[i]
            out.append((hn, s, hs))
    elif name == "Water_And_WaterMist_Piping":
        w_names = [
            ("Water_Tube_Tank_To_Filter", "O14 mm suction line from 14 L Any-Water tank to 50 um particulate bowl."),
            ("Water_Tube_Filter_To_Pump", "O13 mm overhead filtered line into diaphragm pump head (clears motor)."),
            ("Water_Tube_Pump_To_Reactor", "O13 mm orthogonal dosing feed around condenser into reactor inlet gland."),
            ("Water_Tube_Condenser_To_MistTank", "O11 mm flush distilled condensate drain along deck perimeter to 2 L tank."),
            ("Water_Tube_MistTank_To_RightRail", "O12 mm isolated clean mist feed thru bulkhead grommet to right DI mist tee."),
            ("Water_Tube_LeftMist_Crossover", "O12 mm overhead mist crossover at Z=376 mm to left-bank DI mist tee."),
            ("Water_Tank_Outlet_Gland", "O22 mm anodized bulkhead tank fitting on 14 L raw Any-Water suction port."),
            ("Reactor_Water_Inlet_Gland", "O22 mm 316L bulkhead feed fitting entering reactor cooling jacket (Z=365 mm)."),
            ("WaterMist_Splitter_Tee_Block", "24x24x24 mm 6061-T6 anodized tee block feeding right & left water-mist rails."),
        ]
        for i, s in enumerate(solids):
            wn, ws = w_names[i]
            out.append((wn, s, ws))
    else:
        for i, s in enumerate(solids):
            out.append((f"{name}_{i+1:02d}", s, f"Separated element #{i+1} of {name}."))
    return out


def main():
    for fn in os.listdir(IND_STEP_DIR):
        if fn.lower().endswith(".step"):
            try:
                os.remove(os.path.join(IND_STEP_DIR, fn))
            except OSError:
                pass
    doc_in = FreeCAD.openDocument(FCSTD_IN)
    ns = {}
    with open(MACRO_IN, "r", encoding="utf-8") as fp:
        for line in fp.read().splitlines():
            if line.startswith("MAT_STYLES = ") or line.startswith("COLOR_LOG = "):
                exec(line, ns)
    color_log = ns["COLOR_LOG"]

    # Map each App::Part parent group
    subgroups = [o for o in doc_in.Objects if o.TypeId == "App::Part" and not o.Name.startswith("_08")]

    exp_doc = FreeCAD.newDocument("H2_ICE_WaterReactor_Exploded")
    # Subassembly explosion shift vectors (radially spread out cleanly for exploded diagram!)
    sub_shift = {
        "_01_TestStand_Subframe":               V(0.0,    0.0,  -220.0),
        "_02_Flat4_EngineBlock_And_Crankcase":  V(-90.0,  0.0,     0.0),
        "_03_Rotating_Assembly_Crank_Pistons":  V(-240.0, 0.0,   -30.0),
        "_04_CylinderHeads_Valves_DI_Injectors":V(-90.0,  0.0,    40.0),
        "_05_Meyer_MixingPlenum_EGR_LinearValve":V(-90.0, 0.0,   240.0),
        "_06_Al_H2O_AnyWater_Reactor_Module":   V(+260.0, 0.0,    40.0),
        "_07_Exhaust_And_Piping_Manifolds":     V(+20.0,  0.0,  -120.0),
    }

    catalog = []
    exp_color_map = {}
    idx = 0
    total_mass_kg = 0.0

    for g in subgroups:
        g_exp = exp_doc.addObject("App::Part", f"{g.Name}_Exploded")
        g_shift = sub_shift.get(g.Name, V(0, 0, 0))
        sub_center = V(0, 0, 0)
        valid_children = [c for c in g.Group if hasattr(c, "Shape") and not c.Shape.isNull()]
        if valid_children:
            pts = [c.Shape.BoundBox.Center for c in valid_children]
            sub_center = sum(pts, V(0, 0, 0)) * (1.0 / len(pts))

        for child in valid_children:
            mat_key = color_log.get(child.Name, "machined_alu")
            mat_label = MAT_LABELS.get(mat_key, mat_key)
            pieces = decompose_object(child, mat_key)
            for sep_name, shape, spec_str in pieces:
                idx += 1
                pid = f"P-{idx:03d}"
                bb = shape.BoundBox
                vol_mm3 = max(0.1, shape.Volume)
                mass_kg = compute_mass_kg(vol_mm3, mat_key)
                total_mass_kg += mass_kg

                # Export individual STEP file
                sp = os.path.join(IND_STEP_DIR, f"{pid}_{sep_name}.step")
                pf_tmp = exp_doc.addObject("Part::Feature", sep_name)
                pf_tmp.Shape = shape

                # Apply clean radial + axial exploded offset around subassembly centroid
                delta = bb.Center - sub_center
                # Fan out radially along Y and Z gently so nothing overlaps in exploded view
                exp_vec = g_shift + V(delta.x * 0.45, delta.y * 0.65, delta.z * 0.55)
                sh_exp = shape.copy()
                sh_exp.translate(exp_vec)
                pf_tmp.Shape = sh_exp
                g_exp.addObject(pf_tmp)
                exp_color_map[pf_tmp.Name] = mat_key

                # Export unshifted original part geometry cleanly as individual STEP
                tmp_doc_part = FreeCAD.newDocument("tmp_export")
                tmp_obj = tmp_doc_part.addObject("Part::Feature", sep_name)
                tmp_obj.Shape = shape
                Import.export([tmp_obj], sp)
                FreeCAD.closeDocument("tmp_export")

                catalog.append({
                    "id": pid,
                    "name": sep_name,
                    "source_object": child.Name,
                    "subassembly": g.Name,
                    "material_key": mat_key,
                    "material": mat_label,
                    "size_mm": [round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)],
                    "bbox_center_mm": [round(bb.Center.x, 1), round(bb.Center.y, 1), round(bb.Center.z, 1)],
                    "volume_cm3": round(vol_mm3 / 1000.0, 2),
                    "mass_kg": round(mass_kg, 3),
                    "step_file": os.path.basename(sp),
                    "spec": spec_str,
                })

    exp_doc.recompute()
    exp_doc.saveAs(EXP_FCSTD)

    with open(CAT_JSON, "w", encoding="utf-8") as fp:
        json.dump({
            "total_separated_parts": len(catalog),
            "total_estimated_solid_mass_kg": round(total_mass_kg, 2),
            "parts": catalog,
        }, fp, indent=2)

    macro_exp = os.path.join(OUT_DIR, "Apply_Exploded_Colors.FCMacro")
    with open(macro_exp, "w", encoding="utf-8") as fp:
        fp.write(f"MAT_STYLES = {repr(ns['MAT_STYLES'])}\n")
        fp.write(f"COLOR_LOG = {repr(exp_color_map)}\n")

    print(f"[Separated Parts] {len(catalog)} individual components cataloged | Est. Solid Mass = {total_mass_kg:.2f} kg", flush=True)
    print(f"[Exploded FCStd]  {EXP_FCSTD}", flush=True)
    print(f"[Catalog JSON]    {CAT_JSON}", flush=True)
    print(f"[Individual STEP] {IND_STEP_DIR}", flush=True)


if __name__ in ("__main__", "export_separated_parts"):
    main()
