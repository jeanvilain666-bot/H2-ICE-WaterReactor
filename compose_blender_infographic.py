"""Composite a crisp, publication-grade engineering infographic over the Blender 5.0 Cycles render."""

import json
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
HERO_PNG = os.path.join(OUT_DIR, "blender_export", "H2_ICE_Blender_Hero_Render.png")
ANCHORS_JSON = os.path.join(OUT_DIR, "blender_export", "callout_anchors_2d.json")
FINAL_PNG = os.path.join(OUT_DIR, "H2_ICE_WaterReactor_Infographic.png")

FONT_DIR = r"C:\Windows\Fonts"


def load_font(candidates, size):
    for fn in candidates:
        p = os.path.join(FONT_DIR, fn)
        if os.path.isfile(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_TITLE = load_font(["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"], 42)
F_SUB = load_font(["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"], 22)
F_BADGE = load_font(["segoeuib.ttf", "arialbd.ttf"], 22)
F_CARD_H = load_font(["segoeuib.ttf", "arialbd.ttf"], 21)
F_CARD_B = load_font(["segoeui.ttf", "arial.ttf"], 17)
F_MONO = load_font(["consolab.ttf", "consola.ttf", "arialbd.ttf"], 17)
F_STEP_H = load_font(["segoeuib.ttf", "arialbd.ttf"], 19)
F_STEP_B = load_font(["segoeui.ttf", "arial.ttf"], 16)
F_KPI_V = load_font(["segoeuib.ttf", "arialbd.ttf"], 24)
F_KPI_L = load_font(["segoeui.ttf", "arial.ttf"], 14)


def draw_rounded_panel(overlay, box, fill, outline, radius=14, width=2):
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_wrapped(draw, text, x, y, max_w, font, fill, line_h=23):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    cy = y
    for ln in lines:
        draw.text((x, cy), ln, font=font, fill=fill)
        cy += line_h
    return cy


def main():
    hero = Image.open(HERO_PNG).convert("RGBA")
    W, H_HERO = hero.size  # 2400 x 1350
    H_FOOTER = 250
    H_TOTAL = H_HERO + H_FOOTER

    canvas = Image.new("RGBA", (W, H_TOTAL), (10, 15, 26, 255))
    canvas.paste(hero, (0, 0))

    # Overlay layer for translucent glass cards & anti-aliased graphics
    ov = Image.new("RGBA", (W, H_TOTAL), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Top soft vignette banner behind title
    for yy in range(140):
        alpha = int(205 * (1.0 - yy / 140.0))
        d.line([(0, yy), (W, yy)], fill=(8, 13, 24, alpha))

    # Accent top stripe
    d.rectangle([0, 0, W, 6], fill=(56, 189, 248, 255))

    # Header Title & Subtitle
    d.text((48, 22), "1.6 L DIRECT-INJECTION HYDROGEN ICE  +  ON-BOARD Al–H₂O REACTOR", font=F_TITLE, fill=(248, 250, 252, 255))
    d.text((50, 76), "How It Works: Ordinary Filtered Water + Recyclable Aluminum Cartridges  →  88 kW Zero-Carbon Mechanical Power", font=F_SUB, fill=(148, 197, 245, 255))

    # Top-right badge pill
    draw_rounded_panel(ov, (1930, 24, 2354, 102), fill=(15, 23, 42, 210), outline=(56, 189, 248, 180), radius=12, width=2)
    d.text((1954, 36), "REV 2.0  |  BLENDER 5.0 CYCLES", font=F_MONO, fill=(56, 189, 248, 255))
    d.text((1954, 64), "1240 × 820 × 538 mm  |  80 CAD Parts", font=F_CARD_B, fill=(203, 213, 225, 255))

    anchors = json.load(open(ANCHORS_JSON, "r", encoding="utf-8"))["anchors"]

    # Color accents by subsystem fluid role
    C_WATER = (56, 189, 248, 255)      # Sky Cyan - Raw Water
    C_H2    = (52, 211, 153, 255)      # Emerald - Pressurized H2
    C_MEYER = (251, 191, 36, 255)      # Gold/Amber - Meyer Control & EGR
    C_ENG   = (248, 113, 113, 255)     # Coral Red - Boxer Engine Core
    C_MIST  = (96, 165, 250, 255)      # Cobalt Blue - Pure Distilled Mist

    # 8 Callout Cards carefully positioned in clean dark margins with zero crossing leaders
    # Each entry: (num, title, body, accent, card_box, anchor_xy, elbow_xy, exit_xy)
    cards = [
        (
            "1", "Any-Water Tank (14 L) + Filter",
            "Holds tap, rain, brackish, or seawater. A 50 µm strainer & 12V diaphragm pump dose water on demand to govern H₂ output.",
            C_WATER,
            (1915, 425, 2360, 585),
            (anchors["1_any_water_tank"]["px"], anchors["1_any_water_tank"]["py"]),
            (1835, 505),
            (1915, 505),
        ),
        (
            "2", "Al–H₂O Reactor Vessel (6 bar, 316L)",
            "Water reacts with 4.5 kg activated-Al pellets: 2Al + 6H₂O → 2Al(OH)₃ + 3H₂. Liquid-cooled jacket holds ~96 °C; benign slurry drains for recycling.",
            C_H2,
            (1365, 138, 1955, 295),
            (anchors["2_al_h2o_reactor"]["px"], anchors["2_al_h2o_reactor"]["py"]),
            (1530, 355),
            (1530, 295),
        ),
        (
            "3", "Condenser & Dual-Source 350-bar Port",
            "Finned 316L column dries warm wet H₂ gas. 3-way selector + red SAE J2600 port also accepts an external 350 bar H₂ tank.",
            C_H2,
            (1260, 1170, 1835, 1322),
            (1424, 782),  # Red QD & condenser/booster cluster
            (1424, 1110),
            (1480, 1170),
        ),
        (
            "4", "15 bar Booster & 1.5 L Buffer",
            "Steps 6 bar reactor H₂ up to 15 bar DI pressure. ASME dome accumulator absorbs 88 kW throttle spikes so rail pressure never sags.",
            C_H2,
            (635, 1170, 1215, 1322),
            (anchors["4_buffer_booster"]["px"], 835),
            (1251, 1110),
            (1160, 1170),
        ),
        (
            "5", "Flashback Arrestors & Meyer Valve",
            "20 µm sintered-bronze cores quench H₂ flames (<0.64 mm gap). Tapered brass pin meters trim H₂; vacuum solenoid snaps shut on fault.",
            C_MEYER,
            (720, 138, 1320, 295),
            (anchors["5_arrestor_meyer_valve"]["px"], anchors["5_arrestor_meyer_valve"]["py"]),
            (1143, 350),
            (1143, 295),
        ),
        (
            "6", "Meyer Plenum, 0.6 bar Turbo & EGR",
            "0.6 bar turbo + intercooler boost lean air (λ = 2.2). 15% cooled EGR & brass upper-trap cone tame H₂ flame speed and cut NOₓ.",
            C_MEYER,
            (44, 165, 555, 325),
            (anchors["6_plenum_turbo_egr"]["px"], anchors["6_plenum_turbo_egr"]["py"]),
            (665, 250),
            (555, 250),
        ),
        (
            "7", "1.6 L Flat-4 Boxer (Cutaway Cyl #1)",
            "Post-IVC 15 bar direct H₂ injection keeps fuel out of the intake (zero backfire). 8 bar water-mist cools the 12:1 compression charge.",
            C_ENG,
            (44, 545, 515, 715),
            (anchors["7_cutaway_boxer_di"]["px"], anchors["7_cutaway_boxer_di"]["py"]),
            (735, 635),
            (515, 635),
        ),
        (
            "8", "Exhaust Steam Recovery → 2 L Mist",
            "Finned rear exhaust condenser recovers ~9.5 L/hr pure distilled H₂O vapor into an isolated tank, keeping salt out of cylinder mist injectors.",
            C_MIST,
            (1915, 730, 2360, 900),
            (anchors["8_clean_mist_tank"]["px"], anchors["8_clean_mist_tank"]["py"]),
            (1820, 815),
            (1915, 815),
        ),
    ]

    # Draw leader lines first (so cards & anchor dots render cleanly on top)
    for num, title, body, acc, box, anch, elbow, exit_pt in cards:
        # Subtle dark drop shadow behind leader line for readability on metallic surfaces
        pts = [exit_pt, elbow, anch]
        d.line(pts, fill=(8, 13, 24, 200), width=6)
        d.line(pts, fill=(acc[0], acc[1], acc[2], 235), width=3)
        # Anchor target ring + solid center dot
        ax, ay = anch
        d.ellipse([ax - 11, ay - 11, ax + 11, ay + 11], fill=(8, 13, 24, 210), outline=acc, width=3)
        d.ellipse([ax - 5, ay - 5, ax + 5, ay + 5], fill=(255, 255, 255, 255))

    # Draw Callout Cards
    for num, title, body, acc, box, anch, elbow, exit_pt in cards:
        x0, y0, x1, y1 = box
        draw_rounded_panel(ov, box, fill=(11, 18, 32, 224), outline=(acc[0], acc[1], acc[2], 190), radius=12, width=2)
        # Left vertical accent bar
        d.rounded_rectangle([x0 + 2, y0 + 10, x0 + 8, y1 - 10], radius=3, fill=acc)
        # Numbered circle badge
        bx, by = x0 + 20, y0 + 14
        d.ellipse([bx, by, bx + 32, by + 32], fill=acc)
        tw = d.textlength(num, font=F_BADGE)
        d.text((bx + (32 - tw) / 2, by + 1), num, font=F_BADGE, fill=(10, 15, 26, 255))
        # Title & wrapped description
        d.text((bx + 42, by + 3), title, font=F_CARD_H, fill=(248, 250, 252, 255))
        draw_wrapped(d, body, x0 + 22, y0 + 54, (x1 - x0) - 38, F_CARD_B, (203, 213, 225, 255), line_h=22)

    # Compact Color-Coded Fluid Circuit Legend (Bottom-Left clean space)
    leg_box = (44, 835, 515, 1055)
    draw_rounded_panel(ov, leg_box, fill=(11, 18, 32, 218), outline=(71, 85, 105, 190), radius=12, width=2)
    d.text((66, 852), "FLUID & THERMAL CIRCUITS", font=F_MONO, fill=(148, 163, 184, 255))
    legend_rows = [
        (C_WATER, "Raw Feed Water (Any Filtered H₂O)", "14 L tank → 50 µm filter → reactor"),
        (C_H2,    "Pressurized H₂ Gas (6 → 15 bar)", "316L reactor → condenser → buffer → DI"),
        (C_MIST,  "Pure Distilled Mist (8 bar, 0 g salt)", "Exhaust recovery → 2 L tank → cylinders"),
        (C_MEYER, "15% Cooled EGR + 0.6 bar Boost", "Tames H₂ flame speed & suppresses NOₓ"),
    ]
    ly = 884
    for col, lname, lsub in legend_rows:
        d.rounded_rectangle([66, ly + 5, 86, ly + 21], radius=4, fill=col)
        d.text((98, ly), lname, font=F_CARD_B, fill=(241, 245, 249, 255))
        d.text((98, ly + 20), lsub, font=F_KPI_L, fill=(148, 163, 184, 255))
        ly += 42

    # -----------------------------------------------------------------------
    # BOTTOM ENGINEERING FOOTER: "HOW IT WORKS IN 4 STEPS" + KEY SPECS BAR
    # -----------------------------------------------------------------------
    fy = H_HERO
    d.rectangle([0, fy, W, H_TOTAL], fill=(10, 15, 26, 255))
    d.line([(0, fy), (W, fy)], fill=(56, 189, 248, 220), width=3)

    d.text((48, fy + 16), "HOW THE SYSTEM WORKS  (END-TO-END ENERGY FLOW)", font=F_MONO, fill=(56, 189, 248, 255))

    steps = [
        ("STEP 1  |  WATER + Al REACT", "Filtered tap, rain, or seawater doses onto 4.5 kg activated-Al pellets, generating pure 6 bar H₂ gas + recyclable Al(OH)₃.", C_WATER),
        ("STEP 2  |  DRY, BOOST & BUFFER", "Condenser strips steam; booster raises H₂ to 15 bar inside the 1.5 L accumulator. Optional 350 bar tank plugs into red QD.", C_H2),
        ("STEP 3  |  ARREST & METER", "Dual sintered-bronze arrestors block flashback; Meyer tapered valve + cooled EGR + 0.6 bar turbo prepare cool lean air.", C_MEYER),
        ("STEP 4  |  ZERO-CARBON POWER", "Post-IVC 15 bar H₂ + 8 bar distilled mist burn cleanly at λ = 2.2 (88 kW / 205 N·m). Exhaust steam condenses back to water.", C_ENG),
    ]
    sx = 48
    card_w = 548
    gap = 36
    for idx, (st_t, st_b, st_c) in enumerate(steps):
        bx0 = sx + idx * (card_w + gap)
        by0 = fy + 48
        bx1 = bx0 + card_w
        by1 = fy + 168
        draw_rounded_panel(ov, (bx0, by0, bx1, by1), fill=(17, 26, 44, 255), outline=(st_c[0], st_c[1], st_c[2], 150), radius=10, width=2)
        d.text((bx0 + 16, by0 + 12), st_t, font=F_STEP_H, fill=st_c)
        draw_wrapped(d, st_b, bx0 + 16, by0 + 42, card_w - 32, F_STEP_B, (215, 225, 238, 255), line_h=21)
        if idx < 3:
            # Clean arrow chevron between steps
            ax = bx1 + 8
            ay = (by0 + by1) // 2
            d.polygon([(ax, ay - 9), (ax + 18, ay), (ax, ay + 9)], fill=(100, 116, 139, 255))

    # Bottom KPI Metric Strip
    kpis = [
        ("88.0 kW (118 hp)", "TURBO RATED OUTPUT"),
        ("205 N·m", "PEAK TORQUE @ 3,200 RPM"),
        ("~39% BTE", "THERMAL EFFICIENCY (12:1 CR)"),
        ("0 g CO₂ / SOOT", "CLEAN WATER-VAPOR EXHAUST"),
        ("λ = 2.2", "ULTRA-LEAN + 15% COOLED EGR"),
        ("2Al + 6H₂O → 3H₂", "RECYCLABLE Al(OH)₃ BYPRODUCT"),
    ]
    kx = 48
    kw = (W - 96 - 5 * 18) // 6
    ky0 = fy + 182
    ky1 = H_TOTAL - 14
    for idx, (kv, kl) in enumerate(kpis):
        x0 = kx + idx * (kw + 18)
        draw_rounded_panel(ov, (x0, ky0, x0 + kw, ky1), fill=(15, 23, 42, 255), outline=(51, 65, 85, 220), radius=8, width=1)
        vw = d.textlength(kv, font=F_KPI_V)
        lw = d.textlength(kl, font=F_KPI_L)
        d.text((x0 + (kw - vw) / 2, ky0 + 6), kv, font=F_KPI_V, fill=(248, 250, 252, 255))
        d.text((x0 + (kw - lw) / 2, ky0 + 34), kl, font=F_KPI_L, fill=(148, 163, 184, 255))

    out = Image.alpha_composite(canvas, ov).convert("RGB")
    out.save(FINAL_PNG, "PNG")
    print(f"[Infographic] Saved {FINAL_PNG} ({out.width}x{out.height}, {os.path.getsize(FINAL_PNG):,} bytes)", flush=True)


if __name__ == "__main__":
    main()
