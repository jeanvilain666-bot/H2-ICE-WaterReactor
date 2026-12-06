"""Generate high-resolution technical diagrams and performance charts for the H2-ICE Manual."""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor\manual_figures"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#334155"
plt.rcParams["axes.linewidth"] = 0.9

NAVY = "#0F172A"
SLATE = "#334155"
BLUE = "#0284C7"
CYAN = "#0891B2"
RED = "#DC2626"
AMBER = "#D97706"
GREEN = "#16A34A"
PURPLE = "#7C3AED"
BG = "#F8FAFC"


def draw_ortho(ax, pts, col, lw=1.8, ls="-", arrow_end=True, lbl="", lx=0, ly=0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if arrow_end and len(pts) >= 2:
        if len(pts) > 2:
            ax.plot(xs[:-1], ys[:-1], color=col, lw=lw, linestyle=ls, solid_capstyle="round")
        arr = FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>,head_length=5,head_width=3",
                              color=col, lw=lw, linestyle=ls, mutation_scale=1.05)
        ax.add_patch(arr)
    else:
        ax.plot(xs, ys, color=col, lw=lw, linestyle=ls, solid_capstyle="round")
    if lbl:
        ax.text(lx, ly, lbl, color=col, fontsize=6.2, fontweight="bold",
                ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.16", fc="white", ec=col, lw=0.5, alpha=0.95))


def make_system_pid():
    fig, ax = plt.subplots(figsize=(11.5, 6.8), dpi=240, facecolor="white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 65)
    ax.axis("off")

    # Title banner
    ax.add_patch(FancyBboxPatch((1, 59.5), 98, 4.5, boxstyle="round,pad=0.3", fc=NAVY, ec=NAVY))
    ax.text(50, 61.8, "SYSTEM PROCESS & INSTRUMENTATION DIAGRAM (P&ID) — DUAL-SOURCE H2-ICE + Al-H2O REACTOR",
            color="white", fontsize=10.2, fontweight="bold", ha="center", va="center")

    # Zone boxes
    ax.add_patch(FancyBboxPatch((1.5, 2.0), 40.5, 55.5, boxstyle="round,pad=0.4",
                                fc="#EFF6FF", ec="#93C5FD", lw=1.2, ls="--"))
    ax.text(21.75, 55.8, "REACTOR BAY (RIGHT OF 316L THERMAL BULKHEAD)",
            color="#1E40AF", fontsize=8.3, fontweight="bold", ha="center")

    ax.add_patch(FancyBboxPatch((44.5, 2.0), 54.0, 55.5, boxstyle="round,pad=0.4",
                                fc="#F8FAFC", ec="#94A3B8", lw=1.2, ls="--"))
    ax.text(71.5, 55.8, "ENGINE & MEYER FLOW-CONTROL BAY (LEFT OF BULKHEAD)",
            color=NAVY, fontsize=8.3, fontweight="bold", ha="center")

    # Bulkhead
    ax.add_patch(Rectangle((42.7, 2.0), 1.1, 55.5, fc="#475569", ec=NAVY, lw=1.0))
    ax.text(43.25, 29.5, "316L THERMAL BULKHEAD", rotation=90, color="white",
            fontsize=7.2, fontweight="bold", ha="center", va="center")

    def node(x, y, w, h, title, sub, fc="white", ec=NAVY, title_c=NAVY):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35",
                                    fc=fc, ec=ec, lw=1.3, zorder=4))
        ax.text(x + w / 2, y + h * 0.66, title, color=title_c, fontsize=7.5,
                fontweight="bold", ha="center", va="center", zorder=5)
        ax.text(x + w / 2, y + h * 0.28, sub, color=SLATE, fontsize=6.2,
                ha="center", va="center", zorder=5)

    # Reactor bay nodes (arranged cleanly on grid)
    node(3.0, 42.5, 16.0, 9.5, "Any-Water Tank", "14 L | Tap / Rain / Sea", fc="#E0F2FE", ec=BLUE)
    node(3.0, 27.5, 16.0, 9.0, "50 µm Filter + Pump", "12V Diaphragm Metering", fc="#E0F2FE", ec=BLUE)
    node(23.5, 36.0, 17.0, 16.0, "Al-H2O Reactor Vessel", "316L Ø210 | 4.5 kg Al\n6.0 bar Op | 8.0 bar PRV", fc="#DCFCE7", ec=GREEN)
    node(23.5, 21.0, 17.0, 9.0, "Moisture Condenser", "Finned 316L H2 Dryer", fc="#F1F5F9", ec=SLATE)
    node(12.0, 6.0, 21.0, 9.5, "3-Way Selector + QD", "SAE J2600 (350 bar Ext Port)", fc="#FEE2E2", ec=RED)

    # Engine bay nodes
    node(46.5, 42.5, 16.0, 9.5, "DI H2 Booster", "15 bar Rail Regulator", fc="#ECFDF5", ec=GREEN)
    node(46.5, 28.5, 16.0, 8.5, "Flame Arrestor #1", "Sintered Bronze Core", fc="#FEF3C7", ec=AMBER)
    node(46.5, 14.5, 16.0, 9.0, "Meyer Linear Valve", "US4389981A Tapered Pin\n+ Vacuum Solenoid", fc="#FEF3C7", ec=AMBER)
    node(66.5, 41.0, 16.0, 11.0, "Upper-Trap Plenum", "Sight Collar + Cone\n+ Top Rupture PRV", fc="#E0F2FE", ec=BLUE)
    node(66.5, 24.5, 16.0, 9.0, "Cooled EGR Exchanger", "15% EGR + Arrestor #2", fc="#F1F5F9", ec=SLATE)
    node(85.5, 21.5, 11.5, 29.0, "1.6 L Flat-4\nH2-ICE\n\n85.5x69 mm\n12.0:1 CR\n15 bar DI H2\n8 bar H2O-Mist\n65 kW @ 4800", "", fc="#FFF1F2", ec=RED)
    node(46.5, 3.5, 50.5, 7.5, "ECU & Safety Interlock Controller",
         "Crank-Angle Post-IVC Timing | λ = 2.2 Wideband O2 + EGR | Catalytic H2 Leak Sensors -> Solenoid Cutout",
         fc="#F3E8FF", ec=PURPLE, title_c=PURPLE)

    # Clean orthogonal fluid paths (none crossing node boxes!)
    # 1. Tank -> Filter/Pump
    draw_ortho(ax, [(11.0, 42.3), (11.0, 36.8)], BLUE, lbl="H2O", lx=7.8, ly=39.5)
    # 2. Filter/Pump -> Reactor Vessel
    draw_ortho(ax, [(19.2, 33.5), (21.5, 33.5), (21.5, 44.0), (23.3, 44.0)], BLUE, lbl="Dosed\nH2O", lx=21.2, ly=38.8)
    # 3. Reactor -> Condenser
    draw_ortho(ax, [(32.0, 35.8), (32.0, 30.3)], CYAN, lbl="Wet H2", lx=35.5, ly=33.0)
    # 4. Condenser -> 3-Way Selector
    draw_ortho(ax, [(32.0, 20.8), (32.0, 18.0), (22.5, 18.0), (22.5, 15.8)], CYAN, lbl="Dry H2 (6 bar)", lx=27.2, ly=18.2)
    # 5. 3-Way Selector -> Bulkhead Grommet #1 -> DI H2 Booster (routed along bottom-to-gap channel X=41.2)
    draw_ortho(ax, [(33.3, 10.8), (41.2, 10.8), (41.2, 47.2), (46.3, 47.2)], GREEN,
               lbl="6 bar H2", lx=37.3, ly=12.4)
    # 6. Pump -> Bulkhead Grommet #2 -> Water-Mist Rail (routed cleanly at Y=19.2 channel)
    draw_ortho(ax, [(11.0, 27.3), (11.0, 19.2), (44.8, 19.2), (44.8, 25.8), (64.5, 25.8), (64.5, 22.8), (85.3, 22.8)],
               BLUE, lw=1.6, ls="-.")
    ax.text(16.0, 20.4, "8 bar Water-Mist Supply", color=BLUE, fontsize=6.1, fontweight="bold",
            ha="center", bbox=dict(boxstyle="round,pad=0.14", fc="white", ec=BLUE, lw=0.4))
    ax.text(54.5, 26.8, "8 bar Water-Mist (CA2067735A1)", color=BLUE, fontsize=5.8, fontweight="bold",
            ha="center", bbox=dict(boxstyle="round,pad=0.12", fc="white", ec=BLUE, lw=0.4))

    # 7. DI H2 Booster -> Flame Arrestor #1 -> Meyer Linear Valve -> Plenum
    draw_ortho(ax, [(54.5, 42.3), (54.5, 37.3)], GREEN, lbl="Reg. H2", lx=58.2, ly=39.8)
    draw_ortho(ax, [(54.5, 28.3), (54.5, 23.8)], AMBER)
    draw_ortho(ax, [(62.7, 19.0), (64.6, 19.0), (64.6, 44.5), (66.3, 44.5)], GREEN,
               lbl="Metered\nH2", lx=64.6, ly=35.5)

    # 8. DI Booster direct high-pressure feed -> Engine DI Rails (above Plenum at Y=53.8)
    draw_ortho(ax, [(54.5, 52.2), (54.5, 54.0), (91.2, 54.0), (91.2, 50.8)], GREEN,
               lbl="15 bar Post-IVC DI H2 Rails", lx=74.0, ly=54.0)

    # 9. Plenum -> Engine Intake Runners
    draw_ortho(ax, [(82.7, 46.5), (85.3, 46.5)], BLUE, lbl="Air+EGR", lx=84.0, ly=49.5)

    # 10. Exhaust Tap -> Cooled EGR -> Plenum
    draw_ortho(ax, [(85.3, 29.0), (82.7, 29.0)], RED, lbl="Exh.", lx=84.0, ly=30.6)
    draw_ortho(ax, [(74.5, 33.7), (74.5, 40.8)], SLATE, lbl="15% Cooled EGR", lx=74.5, ly=37.3)

    # 11. ECU Dashed Control Lines (routed cleanly at Y=11.5..14)
    draw_ortho(ax, [(54.5, 11.2), (54.5, 14.3)], PURPLE, lw=1.2, ls="--")
    draw_ortho(ax, [(91.2, 11.2), (91.2, 21.3)], PURPLE, lw=1.2, ls="--")
    draw_ortho(ax, [(46.3, 5.5), (4.5, 5.5), (4.5, 27.3)], PURPLE, lw=1.2, ls="--")
    ax.text(71.5, 12.6, "ECU Solenoid, Injector & Sensor Bus", color=PURPLE, fontsize=6.2,
            fontweight="bold", ha="center")

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "fig_system_pid.png")
    fig.savefig(out, dpi=240, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


def make_performance_curves():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=240, facecolor="white")

    # Left: True Peak Torque 142 Nm @ 3200 RPM, Rated Power 65.0 kW @ 4800 RPM (129.3 Nm)
    rpm = np.linspace(1000, 5200, 160)
    torque = np.zeros_like(rpm)
    for i, r in enumerate(rpm):
        if r <= 3200.0:
            # Smooth rise from ~82 Nm @ 1000 RPM to exact peak 142.0 Nm @ 3200 RPM
            u = (3200.0 - r) / 2200.0
            torque[i] = 142.0 - 60.0 * (u ** 1.85)
        else:
            # Smooth decay from 142.0 Nm @ 3200 RPM to 129.31 Nm @ 4800 RPM (65.0 kW)
            u = (r - 3200.0) / 1600.0
            torque[i] = 142.0 - 12.69 * (u ** 1.65)
    power_kw = torque * rpm * (2.0 * np.pi / 60.0) / 1000.0

    ax1.set_facecolor(BG)
    l1 = ax1.plot(rpm, torque, color=BLUE, lw=2.5, label="Brake Torque (N·m)")
    ax1.scatter([3200], [142.0], color=BLUE, zorder=5, s=48)
    ax1.annotate("Peak Torque: 142 N·m\n@ 3,200 RPM", xy=(3200, 142.0), xytext=(1550, 152),
                 fontsize=7.8, fontweight="bold", color=BLUE,
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.1))
    ax1.set_xlabel("Engine Speed (RPM)", fontsize=9, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Brake Torque (N·m)", fontsize=9, fontweight="bold", color=BLUE)
    ax1.set_ylim(50, 172)
    ax1.set_xlim(1000, 5200)
    ax1.grid(True, linestyle=":", alpha=0.6)

    ax1b = ax1.twinx()
    l2 = ax1b.plot(rpm, power_kw, color=RED, lw=2.5, label="Brake Power (kW)")
    ax1b.scatter([4800], [65.0], color=RED, zorder=5, s=48)
    ax1b.annotate("Rated Power: 65.0 kW (87 hp)\n@ 4,800 RPM (39% BTE)", xy=(4800, 65.0), xytext=(2800, 72.5),
                  fontsize=7.8, fontweight="bold", color=RED,
                  arrowprops=dict(arrowstyle="->", color=RED, lw=1.1))
    ax1b.set_ylabel("Brake Power (kW)", fontsize=9, fontweight="bold", color=RED)
    ax1b.set_ylim(0, 84)
    ax1.set_title("1.6 L Flat-4 H2-ICE Brake Torque & Power Map (λ = 2.2)",
                  fontsize=9.3, fontweight="bold", color=NAVY, pad=10)
    lines = l1 + l2
    ax1.legend(lines, [l.get_label() for l in lines], loc="lower right", fontsize=7.8, framealpha=0.95)

    # Right: 720-deg Crank-Angle Timing with cleanly positioned external/aligned labels
    ax2.set_facecolor(BG)
    ax2.set_xlim(0, 720)
    ax2.set_ylim(0, 10.5)
    ax2.set_xlabel("Crank Angle (deg CAD — 4-Stroke Cycle)", fontsize=9, fontweight="bold", color=NAVY)
    ax2.set_title("Post-IVC Direct H2 & Water-Mist Timing Strategy",
                  fontsize=9.3, fontweight="bold", color=NAVY, pad=10)
    ax2.set_xticks([0, 180, 360, 540, 720])
    ax2.set_xticklabels(["0°\nTDC", "180°\nBDC", "360°\nTDC\n(Comb.)", "540°\nBDC", "720°\nTDC"])
    ax2.set_yticks([])

    strokes = [(0, 180, "#DBEAFE", "INTAKE\n(Air + 15% EGR)"),
               (180, 360, "#FEF3C7", "COMPRESSION\n(12.0 : 1)"),
               (360, 540, "#FEE2E2", "POWER\n(Lean λ=2.2)"),
               (540, 720, "#E2E8F0", "EXHAUST\n(H2O + N2)")]
    for x0, x1, col, txt in strokes:
        ax2.axvspan(x0, x1, color=col, alpha=0.55)
        ax2.text((x0 + x1) / 2, 9.8, txt, ha="center", va="top", fontsize=6.8, fontweight="bold", color=NAVY)

    ax2.axvline(215, color=NAVY, ls="--", lw=1.0)
    ax2.text(222, 8.2, "IVC (215°)", fontsize=7.0, fontweight="bold", color=NAVY)

    # Bars with side labels so nothing clips!
    events = [
        (0, 215, 6.7, 0.95, BLUE, "Intake Valve Open (0°–215°)", "right", 225),
        (225, 330, 5.1, 0.95, GREEN, "Post-IVC DI H2 (15 bar, 225°–330°)", "right", 340),
        (285, 345, 3.5, 0.95, CYAN, "Water-Mist DI (8 bar, 285°–345°)", "right", 355),
        (348, 365, 1.9, 0.95, RED, "Cold Spark (~10° BTDC)", "right", 375),
        (515, 720, 0.4, 0.95, SLATE, "Exhaust Valve Open (515°–720°)", "left", 505),
    ]
    for x0, x1, y0, h, col, lbl, side, lx in events:
        ax2.add_patch(FancyBboxPatch((x0, y0), x1 - x0, h, boxstyle="round,pad=0.04", fc=col, ec=NAVY, lw=0.7))
        ha = "left" if side == "right" else "right"
        ax2.text(lx, y0 + h / 2, lbl, ha=ha, va="center", fontsize=7.1, fontweight="bold", color=col)

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "fig_performance_curves.png")
    fig.savefig(out, dpi=240, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


def make_stoichiometry_energy():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.5), dpi=240, facecolor="white")

    ax1.set_facecolor(BG)
    cats = ["Reactants\n(Input Mass = 3.00 kg)", "Products\n(Output Mass = 3.00 kg)"]
    ax1.bar([0], [1.00], width=0.45, color="#64748B", edgecolor=NAVY)
    ax1.bar([0], [2.00], bottom=[1.00], width=0.45, color=BLUE, edgecolor=NAVY)
    ax1.bar([1], [2.889], width=0.45, color="#CBD5E1", edgecolor=NAVY)
    ax1.bar([1], [0.111], bottom=[2.889], width=0.45, color=GREEN, edgecolor=NAVY)

    ax1.text(0, 0.5, "1.00 kg\nAl Alloy", ha="center", va="center", color="white", fontsize=8, fontweight="bold")
    ax1.text(0, 2.0, "2.00 L\nH2O", ha="center", va="center", color="white", fontsize=8, fontweight="bold")
    ax1.text(1, 1.45, "2.89 kg\nAl(OH)3\n(Recyclable)", ha="center", va="center", color=NAVY, fontsize=8, fontweight="bold")
    ax1.annotate("0.111 kg H2\n(1.24 Nm³ | 13.3 MJ LHV)", xy=(1.22, 2.95), xytext=(1.32, 2.55),
                 fontsize=7.6, fontweight="bold", color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2))
    ax1.set_xticks([0, 1])
    ax1.set_xticklabels(cats, fontsize=8.2, fontweight="bold", color=NAVY)
    ax1.set_xlim(-0.5, 1.98)
    ax1.set_ylim(0, 3.55)
    ax1.set_ylabel("Mass (kg)", fontsize=9, fontweight="bold", color=NAVY)
    ax1.set_title("Stoichiometric Mass Balance: 2Al + 6H2O → 2Al(OH)3 + 3H2",
                  fontsize=9.2, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="y", linestyle=":", alpha=0.6)

    ax2.set_facecolor(BG)
    loads_kw = np.array([5.0, 10.0, 15.0, 25.0, 40.0, 65.0])
    h2_rate = 1.18 * (loads_kw / 15.0)
    al_rate = h2_rate / 0.111
    runtime_min = (4.5 / al_rate) * 60.0

    ax2.bar(np.arange(len(loads_kw)) - 0.18, al_rate, width=0.34, color=SLATE, edgecolor=NAVY, label="Al Consumption (kg/hr)")
    ax2.set_xticks(np.arange(len(loads_kw)))
    ax2.set_xticklabels([f"{int(k)} kW" for k in loads_kw], fontsize=8.2, fontweight="bold", color=NAVY)
    ax2.set_ylabel("Activated Al Consumption (kg/hr)", fontsize=9, fontweight="bold", color=SLATE)
    ax2.set_ylim(0, 56)
    ax2.grid(axis="y", linestyle=":", alpha=0.6)

    ax2b = ax2.twinx()
    ax2b.plot(np.arange(len(loads_kw)) + 0.18, runtime_min, color=AMBER, marker="o", lw=2.2, label="4.5 kg Cartridge Runtime (min)")
    ax2b.set_ylabel("Single 4.5 kg Cartridge Autonomy (min)", fontsize=9, fontweight="bold", color=AMBER)
    ax2b.set_ylim(0, 90)
    for i, rt in enumerate(runtime_min):
        ax2b.text(i + 0.18, rt + 2.8, f"{rt:.0f}m", ha="center", fontsize=7.4, fontweight="bold", color=AMBER)

    ax2.set_title("Engine Power vs. Al Rate & 4.5 kg Cartridge Autonomy",
                  fontsize=9.2, fontweight="bold", color=NAVY, pad=10)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper center", fontsize=7.4, framealpha=0.95)

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "fig_stoichiometry_energy.png")
    fig.savefig(out, dpi=240, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    make_system_pid()
    make_performance_curves()
    make_stoichiometry_energy()
