"""
Longitudinal Vehicle Dynamics, Gradeability, Cartridge Autonomy & Dual-Source Range Simulation
for installing the 1.6 L Flat-4 Direct-Injection H2-ICE + On-Board Al-H2O Reactor Powertrain
into a Toyota Land Cruiser 79-Series (J70) Single-Cab 4x4 Pickup.
"""

import os
import json
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
FIG_OUT = os.path.join(BASE_DIR, "manual_figures", "fig_landcruiser_swap.png")
JSON_OUT = os.path.join(BASE_DIR, "landcruiser_swap_results.json")

# Vehicle parameters: Toyota Land Cruiser 79 Series Single-Cab 4x4 Pickup
VEH = {
    "name": "Toyota Land Cruiser 79 Single-Cab 4x4 Pickup",
    "mass_kg": 2420.0,         # ~2150 kg chassis/cab + 115 kg engine + ~155 kg bed reactor skid/water/driver
    "cd": 0.52,                # Boxy utility pickup aerodynamics
    "area_m2": 3.15,           # Frontal area
    "crr": 0.015,              # All-terrain 265/75R16 tire rolling resistance on asphalt
    "rho_air": 1.20,
    "wheel_r_m": 0.402,        # 265/75R16 (~31.6" OD)
    "drivetrain_eff": 0.87,
    "acc_kw": 1.5,             # Cooling fan, pump, alternator parasitic
    "r151f_gears": [4.313, 2.330, 1.436, 1.000, 0.838],
    "low_range": 2.488,        # BF1B transfer case low-range ratio
}


def torque_curve(rpm, peak_tq, peak_rpm, rated_pwr_kw, rated_rpm, max_rpm):
    """Smooth physical torque curve matching peak torque and rated power."""
    if rpm < 750.0:
        return peak_tq * 0.45
    # Piecewise smooth bell around peak_rpm hitting exact rated torque at rated_rpm
    tq_rated = (rated_pwr_kw * 1000.0) / (rated_rpm * 2.0 * math.pi / 60.0)
    if rpm <= peak_rpm:
        u = (rpm - 800.0) / max(1.0, peak_rpm - 800.0)
        return peak_tq * (0.62 + 0.38 * math.sin(0.5 * math.pi * max(0.0, min(1.0, u))))
    elif rpm <= rated_rpm:
        u = (rpm - peak_rpm) / max(1.0, rated_rpm - peak_rpm)
        return peak_tq + (tq_rated - peak_tq) * (u ** 1.25)
    else:
        u = (rpm - rated_rpm) / max(1.0, max_rpm - rated_rpm)
        return max(0.0, tq_rated * (1.0 - 0.35 * u))


ENGINES = {
    "Stock_LC79_1HZ_Diesel": {
        "label": "Stock 4.2L 1HZ Diesel (96 kW / 285 Nm)",
        "peak_tq": 285.0, "peak_rpm": 2200.0,
        "rated_kw": 96.0, "rated_rpm": 3800.0, "max_rpm": 4400.0, "shift_rpm": 4000.0,
        "bte": 0.38, "axle": 4.30, "color": "#475569",
    },
    "H2_Rev1_NA_430": {
        "label": "Rev 1.0 1.6L H2 NA (65 kW / 142 Nm, 4.30:1)",
        "peak_tq": 142.0, "peak_rpm": 3200.0,
        "rated_kw": 65.0, "rated_rpm": 4800.0, "max_rpm": 5600.0, "shift_rpm": 5000.0,
        "bte": 0.39, "axle": 4.30, "color": "#F59E0B",
    },
    "H2_Rev2_Turbo_488": {
        "label": "Rev 2.0 1.6L H2 Turbo (88 kW / 205 Nm, 4.88:1)",
        "peak_tq": 205.0, "peak_rpm": 3200.0,
        "rated_kw": 88.0, "rated_rpm": 4800.0, "max_rpm": 5600.0, "shift_rpm": 5000.0,
        "bte": 0.39, "axle": 4.88, "color": "#0284C7",
    },
}


def road_load_power_kw(v_kmh, grade_pct=0.0):
    v = v_kmh / 3.6
    theta = math.atan(grade_pct / 100.0)
    f_aero = 0.5 * VEH["rho_air"] * VEH["cd"] * VEH["area_m2"] * v * v
    f_roll = VEH["mass_kg"] * 9.81 * VEH["crr"] * math.cos(theta)
    f_grade = VEH["mass_kg"] * 9.81 * math.sin(theta)
    p_wheel_w = (f_aero + f_roll + f_grade) * v
    p_eng_kw = p_wheel_w / (1000.0 * VEH["drivetrain_eff"]) + VEH["acc_kw"]
    return p_eng_kw, (f_aero + f_roll + f_grade)


def sim_accel(eng, max_t=35.0, dt=0.05):
    t = 0.0
    v = 0.5  # m/s clutch launch
    gear_idx = 0
    gears = VEH["r151f_gears"]
    axle = eng["axle"]
    rw = VEH["wheel_r_m"]
    ts, vs_kmh = [], []
    t80 = None
    t100 = None
    vmax = 0.0

    while t <= max_t:
        v_kmh = v * 3.6
        ts.append(t)
        vs_kmh.append(v_kmh)
        vmax = max(vmax, v_kmh)
        if t80 is None and v_kmh >= 80.0:
            t80 = t
        if t100 is None and v_kmh >= 100.0:
            t100 = t

        ratio = gears[gear_idx] * axle
        rpm = max(1200.0, (v / (2.0 * math.pi * rw)) * 60.0 * ratio)
        if rpm >= eng["shift_rpm"] and gear_idx < len(gears) - 1:
            gear_idx += 1
            ratio = gears[gear_idx] * axle
            rpm = (v / (2.0 * math.pi * rw)) * 60.0 * ratio

        if rpm > eng["max_rpm"]:
            tq = 0.0
        else:
            tq = torque_curve(rpm, eng["peak_tq"], eng["peak_rpm"], eng["rated_kw"], eng["rated_rpm"], eng["max_rpm"])

        f_trac = (tq * ratio * VEH["drivetrain_eff"]) / rw
        f_drag = 0.5 * VEH["rho_air"] * VEH["cd"] * VEH["area_m2"] * v * v + VEH["mass_kg"] * 9.81 * VEH["crr"]
        a = (f_trac - f_drag) / (VEH["mass_kg"] * 1.06)  # rotational inertia factor
        v = max(0.5, v + a * dt)
        t += dt

    return ts, vs_kmh, t80, t100, vmax


def max_grade_pct(eng, low_range=False):
    ratio = VEH["r151f_gears"][0] * eng["axle"] * (VEH["low_range"] if low_range else 1.0)
    f_trac_max = (eng["peak_tq"] * ratio * VEH["drivetrain_eff"]) / VEH["wheel_r_m"]
    # Limit to tire traction mu=0.80 on dry dirt/asphalt
    f_trac_eff = min(f_trac_max, 0.80 * VEH["mass_kg"] * 9.81)
    # Solve sin(theta) + crr*cos(theta) = f_trac_eff / (m*g)
    req = f_trac_eff / (VEH["mass_kg"] * 9.81)
    best_g = 0.0
    for g_test in np.linspace(0.0, 120.0, 1201):
        th = math.atan(g_test / 100.0)
        if math.sin(th) + VEH["crr"] * math.cos(th) <= req:
            best_g = g_test
    return round(float(best_g), 1)


def main():
    results = {"vehicle": VEH, "engines": {}, "cruise_table": []}

    # 1. Acceleration & Gradeability per Engine
    accel_curves = {}
    for k, eng in ENGINES.items():
        ts, vs, t80, t100, vmax = sim_accel(eng)
        g_hi = max_grade_pct(eng, low_range=False)
        g_lo = max_grade_pct(eng, low_range=True)
        accel_curves[k] = (ts, vs)
        results["engines"][k] = {
            "label": eng["label"],
            "zero_to_80_s": round(t80, 1) if t80 else None,
            "zero_to_100_s": round(t100, 1) if t100 else None,
            "top_speed_kmh": round(vmax, 1),
            "max_grade_1st_high_pct": g_hi,
            "max_grade_1st_4low_pct": g_lo,
        }

    # 2. Steady-state Cruise Power, H2 / Al Consumption & Cartridge Range (Rev 2.0 39% BTE)
    # 1 cartridge (4.5 kg Al) yields 0.50 kg H2 = 60.0 MJ chemical -> 60 * 0.39 = 23.4 MJ = 6.50 kWh shaft work!
    cartridge_shaft_kwh = 4.5 * 0.111 * (120.0 / 3.6) * 0.39  # 6.4935 kWh
    # Optional Dual-Source external 10 kg (2x 5 kg) 350-bar H2 tanks: 10 kg * 33.33 kWh/kg * 0.39 = 130.0 kWh shaft
    ext_10kg_shaft_kwh = 10.0 * (120.0 / 3.6) * 0.39

    speeds = [40, 50, 60, 70, 80, 90, 100]
    for sp in speeds:
        p_eng, f_tot = road_load_power_kw(sp, 0.0)
        cart_hrs = cartridge_shaft_kwh / p_eng
        cart_min = cart_hrs * 60.0
        cart_km = sp * cart_hrs
        h2_kg_100km = (p_eng / (0.39 * 33.333)) * (100.0 / sp)
        ext_km = sp * (ext_10kg_shaft_kwh / p_eng)
        results["cruise_table"].append({
            "speed_kmh": sp,
            "engine_power_kw": round(p_eng, 1),
            "cartridge_runtime_min": round(cart_min, 1),
            "cartridge_range_km": round(cart_km, 1),
            "h2_kg_per_100km": round(h2_kg_100km, 2),
            "ext_10kg_350bar_range_km": round(ext_km, 0),
        })

    with open(JSON_OUT, "w", encoding="utf-8") as fp:
        json.dump(results, fp, indent=2)

    # 3. Render 4-Panel Land Cruiser 79 Swap Engineering Figure
    fig = plt.figure(figsize=(12.2, 7.6), dpi=180)
    fig.patch.set_facecolor("white")

    # Panel A: Pickup Bed Packaging & Fitment Schematic
    ax1 = fig.add_subplot(2, 2, 1)
    ax1.set_xlim(0, 520)
    ax1.set_ylim(-6, 200)
    ax1.axis("off")
    ax1.set_title("A. Land Cruiser 79 Pickup Packaging & Dual-Bay Split", fontsize=10.5, fontweight="bold", pad=8)

    # Ladder chassis rails
    ax1.add_patch(patches.Rectangle((20, 46), 480, 13, facecolor="#334155", edgecolor="#0F172A"))
    # Front wheels & Rear wheels
    for wx in (88, 408):
        ax1.add_patch(patches.Circle((wx, 42), 30, facecolor="#1E293B", edgecolor="#0F172A", lw=2))
        ax1.add_patch(patches.Circle((wx, 42), 15, facecolor="#CBD5E1", edgecolor="#475569"))
    # Cab + Hood outline
    ax1.add_patch(patches.Polygon([(28, 59), (138, 59), (145, 112), (242, 112), (242, 166), (158, 166), (138, 118), (28, 108)],
                                  closed=True, facecolor="#E2E8F0", edgecolor="#334155", lw=1.6))
    # Rear pickup bed
    ax1.add_patch(patches.Rectangle((250, 59), 246, 52, facecolor="#F1F5F9", edgecolor="#334155", lw=1.6))
    # Engine bay: 1.6L Flat-4 Boxer + R151F Transmission
    ax1.add_patch(patches.Rectangle((48, 66), 72, 42, facecolor="#0284C7", alpha=0.88, edgecolor="#0369A1", lw=1.5))
    ax1.text(84, 87, "1.6L Flat-4\n88 kW H2", ha="center", va="center", color="white", fontsize=6.8, fontweight="bold")
    ax1.add_patch(patches.Rectangle((126, 68), 66, 26, facecolor="#64748B", edgecolor="#334155"))
    ax1.text(159, 81, "Adapter\n+ R151F", ha="center", va="center", color="white", fontsize=6.4, fontweight="bold")
    # Bed Front Skid: 316L Firewall + Al-H2O Reactor + Condenser + 14L Water
    ax1.add_patch(patches.Rectangle((254, 61), 6, 75, facecolor="#94A3B8", edgecolor="#1E293B"))
    ax1.add_patch(patches.Rectangle((262, 63), 68, 72, facecolor="#0D9488", alpha=0.88, edgecolor="#115E59", lw=1.5))
    ax1.text(296, 99, "Al-H2O\nReactor\n(Open Bed)", ha="center", va="center", color="white", fontsize=6.8, fontweight="bold")
    # Spare Cargo / 350-bar Rack
    ax1.add_patch(patches.Rectangle((336, 63), 152, 44, facecolor="#FEF3C7", edgecolor="#D97706", linestyle="--", lw=1.2))
    ax1.text(412, 85, "1.8 m Cargo Bed:\nSpare Al / 350b H2", ha="center", va="center", color="#92400E", fontsize=6.6, fontweight="bold")
    # Shielded H2 + Mist line along frame
    ax1.plot([262, 240, 120, 84], [65, 52, 52, 66], color="#DC2626", lw=2.2)
    ax1.text(255, 2, "Shielded Frame-Rail 15 bar H2 & 8 bar Mist Conduit", ha="center", color="#B91C1C", fontsize=7.2, fontweight="bold")

    # Panel B: 0-100 km/h Acceleration Comparison
    ax2 = fig.add_subplot(2, 2, 2)
    for k, eng in ENGINES.items():
        ts, vs = accel_curves[k]
        ax2.plot(ts, vs, label=eng["label"], color=eng["color"], lw=2.2)
    ax2.axhline(80, color="#94A3B8", ls=":", lw=1.0)
    ax2.axhline(100, color="#94A3B8", ls="--", lw=1.0)
    ax2.set_title("B. LC79 Pickup (2,420 kg) Full-Throttle Acceleration", fontsize=10.5, fontweight="bold")
    ax2.set_xlabel("Time (s)", fontsize=9)
    ax2.set_ylabel("Road Speed (km/h)", fontsize=9)
    ax2.set_xlim(0, 35)
    ax2.set_ylim(0, 130)
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=7.5, loc="lower right")

    # Panel C: Cruise Speed vs Wheel Power & Single 4.5 kg Al Cartridge Range
    ax3 = fig.add_subplot(2, 2, 3)
    sp_x = [r["speed_kmh"] for r in results["cruise_table"]]
    pw_y = [r["engine_power_kw"] for r in results["cruise_table"]]
    rg_y = [r["cartridge_range_km"] for r in results["cruise_table"]]
    b1 = ax3.bar(sp_x, rg_y, width=5.5, color="#0EA5E9", alpha=0.82, label="Range / 4.5 kg Al Cartridge (km)")
    for rect, r in zip(b1, results["cruise_table"]):
        ax3.text(rect.get_x() + rect.get_width() / 2.0, rect.get_height() - 3.2,
                 f"{r['cartridge_range_km']:.0f}km", ha="center", va="center", fontsize=7.2, fontweight="bold", color="white")
    ax3.set_title("C. Steady Cruise: Engine Load & Cartridge Range", fontsize=10.5, fontweight="bold")
    ax3.set_xlabel("Cruise Speed (km/h)", fontsize=9)
    ax3.set_ylabel("Range per 4.5 kg Al Cartridge (km)", fontsize=9, color="#0369A1")
    ax3.set_ylim(0, 42)
    ax3.grid(True, axis="y", alpha=0.3)

    ax3_r = ax3.twinx()
    ax3_r.plot(sp_x, pw_y, color="#DC2626", marker="o", lw=2.2, label="Required Engine Power (kW)")
    ax3_r.set_ylabel("Required Engine Power (kW)", fontsize=9, color="#DC2626")
    ax3_r.set_ylim(0, 52)

    # Panel D: Max Gradeability Comparison (1st High vs 4-Low)
    ax4 = fig.add_subplot(2, 2, 4)
    labels = ["Stock 1HZ\n4.2L Diesel", "Rev 1.0 NA\n(4.30 Axle)", "Rev 2.0 Turbo\n(4.88 Axle)"]
    hi_vals = [results["engines"][k]["max_grade_1st_high_pct"] for k in ENGINES]
    lo_vals = [results["engines"][k]["max_grade_1st_4low_pct"] for k in ENGINES]
    x = np.arange(len(labels))
    w = 0.34
    bars_h = ax4.bar(x - w/2, hi_vals, width=w, color="#64748B", label="1st Gear High (Asphalt)")
    bars_l = ax4.bar(x + w/2, lo_vals, width=w, color="#16A34A", label="1st Gear 4-Low (2.488:1)")
    for b in list(bars_h) + list(bars_l):
        ax4.text(b.get_x() + b.get_width()/2, b.get_height() + 1.2, f"{b.get_height():.0f}%", ha="center", va="bottom", fontsize=7.5, fontweight="bold")
    ax4.set_title("D. Steep Hill Gradeability (2,420 kg Pickup)", fontsize=10.5, fontweight="bold")
    ax4.set_xticks(x)
    ax4.set_xticklabels(labels, fontsize=8.5)
    ax4.set_ylabel("Maximum Climbable Grade (%)", fontsize=9)
    ax4.set_ylim(0, 148)
    ax4.grid(True, axis="y", alpha=0.3)
    ax4.legend(fontsize=7.6, loc="upper center")

    fig.tight_layout(pad=1.6)
    fig.savefig(FIG_OUT, dpi=180)
    print(f"[Saved Figure] {FIG_OUT}")
    print(json.dumps(results["engines"], indent=2))
    print("Cruise summary:", results["cruise_table"])


if __name__ == "__main__":
    main()
