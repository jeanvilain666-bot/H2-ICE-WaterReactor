# 1.6 L Direct-Injection Hydrogen ICE (H₂-ICE) + On-Board Any-Water Al–H₂O Reactor Powertrain

[![License: MIT + CC BY 4.0](https://img.shields.io/badge/License-MIT%20%2B%20CC%20BY%204.0-brightgreen.svg)](LICENSE)
[![FreeCAD 26.3](https://img.shields.io/badge/CAD-FreeCAD%2026.3%20%7C%20AP214%20STEP-blue)](H2_ICE_WaterReactor_Powertrain.FCStd)
[![Blender 5.0](https://img.shields.io/badge/Render-Blender%205.0%20Cycles%20%7C%20GLB-orange)](H2_ICE_WaterReactor_Powertrain.glb)
[![Sketchfab 3D](https://img.shields.io/badge/3D%20Viewer-Sketchfab%20Free%20Download-1CAAD9)](https://sketchfab.com/3d-models/16l-di-hydrogen-ice-on-board-al-h2o-reactor-f4c9f23543114e93a10bad17a248fd9f)
[![Flow Audit](https://img.shields.io/badge/FluidPipeStudio%20Audit-0%20FAILs%20%2F%2019%20Segments-success)](https://github.com/jeanvilain666-bot/FluidPipeStudio)

An open-source, fully parametric **1.6 L Horizontally-Opposed (Flat-4) Direct-Injection Hydrogen Internal Combustion Engine** integrated on a `1240 × 820 × 538 mm` test skid with an **on-board 6 bar 316L stainless Aluminum–Water (`Al–H₂O`) on-demand hydrogen generator**, **dual-source SAE J2600 350-bar external tank selector**, and **exhaust steam-recovery water-mist loop**.

![1.6 L DI H2-ICE + On-Board Al-H2O Reactor Infographic](H2_ICE_WaterReactor_Infographic.png)

> **Open Call for Expert Feedback & Peer Review:** We published the entire parametric CAD assembly, all **147 separated individual STEP parts**, coupled thermo-fluid stress-test scripts, vehicle swap simulation, HLR blueprints, and the **43-page engineering manual** openly to invite critique and collaboration from **hydrogen combustion engineers, pressure-vessel fabricators, materials scientists, and open-source hardware builders**. Please open an **Issue** or **Pull Request** with suggestions, corrections, or improvements!

---

## Honest Physics Grounding

This architecture **strictly obeys conservation of energy** — it is **not** a "water-as-fuel" perpetual motion claim:

- **Where the chemical energy comes from:** Metallic activated aluminum supplies the net enthalpy needed to split water's O–H bonds via exothermic hydrolysis inside the 6 bar ASME 316L reactor:
  $$2\,\text{Al}\,(s) + 6\,\text{H}_2\text{O}\,(l) \longrightarrow 2\,\text{Al(OH)}_3\,(s) + 3\,\text{H}_2\,(g) + 836\text{ kJ}$$
  Reacting `1.0 kg` activated aluminum + `2.0 L` ordinary filtered water yields `0.111 kg H₂` (`13.3 MJ LHV`) + `2.89 kg` benign, solid aluminum hydroxide (`Al(OH)₃`) slurry for closed-loop Hall–Héroult smelting/recycling.
- **What is preserved from Stanley Meyer patents (`US4389981A` & `CA2067735A1`):** The genuinely valid *mechanical, fluidic, and safety* hardware — cooled EGR moderation (`15%`), dual `20 µm` sintered-bronze flashback arrestors (`< 0.64 mm` H₂ quenching distance), linear tapered-pin metering valve with failsafe vacuum shutoff solenoid, upper-trap mixing plenum with downward brass diffuser cone, and `8 bar` direct water-mist charge cooling — paired with modern **post-IVC `15 bar` direct in-cylinder H₂ injection** (`225° CAD` SOI) to eliminate intake-manifold backfire.

---

## Key Technical Specifications (Rev 2.0 Turbo)

| Parameter | Specification |
| :--- | :--- |
| **Engine Core** | `1.585 L` Flat-4 Boxer (`Ø85.5 × 69.0 mm`, `136.0 mm` rods, `12.0:1` CR, 4-Stroke SI) |
| **Rated Output (Rev 2.0 Turbo)** | **`88.0 kW` (`118 hp`) @ 4,800 RPM** \| **`205 N·m` @ 3,200 RPM** (`65 kW / 142 N·m` NA) |
| **Combustion Strategy** | Post-IVC `15 bar` Direct H₂ Injection + `8 bar` Distilled Water-Mist (`20% H₂O/H₂`) + `15%` Cooled EGR + Ultra-Lean `λ = 2.2` |
| **Estimated Thermal Efficiency** | `~39%` Brake Thermal Efficiency \| **`0 g` tailpipe CO₂, CO, HC, or soot** |
| **On-Board H₂ Reactor** | `Ø210 × 6 mm` wall 316L SS ASME vessel (`6.0 bar` op, `8.0 bar` PRV), `4.5 kg` activated-Al cartridge, `650 W/K` liquid-cooled jacket (~96 °C steady), `150 W` 12V cold-start pre-heater |
| **Transient & Water Safeguards** | `1.5 L` `15 bar` ASME H₂ buffer accumulator (`>= 4.18 bar` on 88 kW step loads), exhaust steam condenser (`~9.5 L/hr` recovery), isolated `2.0 L` pure distilled water-mist tank (`0.0 g` salt) |
| **Dual-Source Fueling** | `3-way` L-port selector + red **SAE J2600** port for optional external `350 bar` regulated H₂ tank |
| **CAD & Flow Integrity** | `80` parametric CAD objects / `147` individually separated STEP parts (`1240 × 820 × 538 mm`), verified **`0` FAILs** across all `19` pipe segments via [FluidPipeStudio](https://github.com/jeanvilain666-bot/FluidPipeStudio) |

---

## What's Inside This Repository

| Deliverable | Path | Description |
| :--- | :--- | :--- |
| **Complete 43-Page Manual** | [H2_ICE_WaterReactor_Complete_Manual.pdf](H2_ICE_WaterReactor_Complete_Manual.pdf) | Full thermodynamics, 7-subassembly breakdown, tolerances, assembly SOPs, coupled stress tests, Toyota Land Cruiser 79 swap roadmap, and **illustrated 147-part Appendix A catalog**. |
| **Blender 5.0 Infographic** | [H2_ICE_WaterReactor_Infographic.png](H2_ICE_WaterReactor_Infographic.png) | `2400 × 1600` Cycles OptiX studio render with 3D-projected callouts & 4-step energy flow. |
| **Interactive 3D Models (Sketchfab)** | [Master GLB](H2_ICE_WaterReactor_Powertrain.glb) + `glb_subassemblies/` | Explore & download free (CC Attribution) in 3D: **[Master Powertrain](https://sketchfab.com/3d-models/16l-di-hydrogen-ice-on-board-al-h2o-reactor-f4c9f23543114e93a10bad17a248fd9f)** • **[Cutaway Flat-4 H₂ Engine](https://sketchfab.com/3d-models/16l-flat-4-boxer-h2-engine-cutaway-cyl-1-969bfddc309547588da4767384ed0e37)** • **[Meyer Plenum, Turbo & EGR](https://sketchfab.com/3d-models/h2-mixing-plenum-06-bar-turbo-meyer-valve-5b4b305cc701434b9a72b53cb4f71327)** • **[6 bar Al–H₂O Reactor Module](https://sketchfab.com/3d-models/6-bar-on-board-al-h2o-hydrogen-reactor-module-4f326bbe53ef422aa8bae9b643c9f6ac)** |
| **Native Blender 5.0 Scene** | [H2_ICE_WaterReactor_Infographic.blend](H2_ICE_WaterReactor_Infographic.blend) | Full PBR studio scene with 7 subassembly collections, Cycles materials, lighting & camera. |
| **FreeCAD 26.3 Master CAD** | [H2_ICE_WaterReactor_Powertrain.FCStd](H2_ICE_WaterReactor_Powertrain.FCStd) / [.step](H2_ICE_WaterReactor_Powertrain.step) | Parametric master assembly (`build_h2_ice_freecad.py`) + AP214 STEP export. |
| **147 Separated Individual Parts** | `step_parts_individual/` + [separated_parts_catalog.json](separated_parts_catalog.json) | Every discrete physical part (`P-001`–`P-147`) as an individual `.step` + isolated thumbnail in `part_thumbnails/`. |
| **Engineering Blueprints (HLR)** | [H2_ICE_WaterReactor_Blueprints.pdf](H2_ICE_WaterReactor_Blueprints.pdf) | OpenCASCADE Hidden-Line-Removal orthographic master & detail blueprint sheets. |
| **Thermo-Fluid Stress Test** | [simulate_h2_ice_stress_test.py](simulate_h2_ice_stress_test.py) | Coupled dynamic simulation of thermal runaway, 88 kW transient droop, `-10 °C` cold start, and seawater salt isolation (`Rev 1.0` vs `Rev 2.0`). |
| **Vehicle Swap Simulation** | [simulate_landcruiser_swap.py](simulate_landcruiser_swap.py) | Full-throttle acceleration, `4-Low` gradeability, and cartridge vs. 350-bar range inside a `2,420 kg` Toyota Land Cruiser 79 pickup. |
| **Companion FreeCAD Addon** | [jeanvilain666-bot/FluidPipeStudio](https://github.com/jeanvilain666-bot/FluidPipeStudio) | Custom FreeCAD 26.3 workbench built for this project: parametric port-mate pipe routing, B-Rep flow/clash auditing, and headless Coin3D BOM thumbnails. |

---

## Reproducing the Build & Simulations

```powershell
# 1. Rebuild parametric FreeCAD 26.3 assembly & STEP files
freecadcmd.exe build_h2_ice_freecad.py

# 2. Decompose into 147 individual STEP parts & exploded assembly
freecadcmd.exe export_separated_parts.py

# 3. Run coupled thermo-fluid stress test & Land Cruiser 79 swap simulations
python simulate_h2_ice_stress_test.py
python simulate_landcruiser_swap.py

# 4. Regenerate HLR blueprints & 43-page complete engineering manual PDF
freecadcmd.exe generate_h2_ice_blueprints.py
python generate_complete_manual_pdf.py
```

---

## Specific Areas Where We Welcome Expert Critique
1. **Post-IVC H₂ Direct Injectors (`15 bar`) & Oil Dilution:** Real-world durability of outward-opening gas injectors at `15 bar` paired with `20%` water-mist injection (`285°–345° CAD`) and crankcase moisture management.
2. **Activated-Al Pellet Kinetics & Slurry Handling:** Practical metering-pump control stability against `Al(OH)₃` gelation/caking inside the perforated `316L` basket and bottom drain ball valve.
3. **ASME Sec. VIII Thermal-Jacket Fabrication & Sight Window:** Optimizing `76 × 204 × 8 mm` borosilicate viewport retention under cyclic `6 bar / 96 °C` alkaline-free neutral-water operation.
4. **Single-Cylinder Bench Prototype (Phase 1):** Feedback on our single-cylinder hot-fire validation plan before committing to the full 4-cylinder block and Land Cruiser 79 R151F bellhousing adapter.

---

## Safety & License
- **Code & Simulations:** [MIT License](LICENSE)
- **3D CAD, Renders, Blueprints & Manual:** [CC BY 4.0](LICENSE)
- **Safety Notice:** Pressurized hydrogen and exothermic metal-water reactors carry serious explosion and burn hazards. Follow **ASME BPVC Sec. VIII**, **ISO 19880 / SAE J2600**, and **NFPA 2** before building or testing any hardware.
