"""
Complete Technical Reference, Manufacturing, Assembly & Operations Manual PDF Generator
for the 1.6 L Direct-Injection H2-ICE + On-Board Any-Water Al-H2O Reactor Powertrain.

Output:
  d:\\Patented Work\\H2_ICE_WaterReactor\\H2_ICE_WaterReactor_Complete_Manual.pdf
"""

import os
import json
import matplotlib
from PIL import Image as PILImage

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, NextPageTemplate,
    Paragraph, Spacer, Table, TableStyle, Image, PageBreak,
    KeepTogether, HRFlowable
)

# ---------------------------------------------------------------------------
# PATHS & FONT REGISTRATION
# ---------------------------------------------------------------------------
BASE_DIR = r"d:\Patented Work\H2_ICE_WaterReactor"
SPECS_PATH = os.path.join(BASE_DIR, "H2_ICE_Engineering_Specs.json")
SHOT_DIR = os.path.join(BASE_DIR, "freecad_screenshots")
FIG_DIR = os.path.join(BASE_DIR, "manual_figures")
OUT_PDF = os.path.join(BASE_DIR, "H2_ICE_WaterReactor_Complete_Manual.pdf")

TTF_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
pdfmetrics.registerFont(TTFont("DV", os.path.join(TTF_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", os.path.join(TTF_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DVI", os.path.join(TTF_DIR, "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("DVBI", os.path.join(TTF_DIR, "DejaVuSans-BoldOblique.ttf")))
pdfmetrics.registerFont(TTFont("DVM", os.path.join(TTF_DIR, "DejaVuSansMono.ttf")))
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVBI")

# Color Palette
C_NAVY = colors.HexColor("#0F172A")
C_BLUE = colors.HexColor("#0369A1")
C_CYAN = colors.HexColor("#0891B2")
C_SLATE = colors.HexColor("#334155")
C_MUTED = colors.HexColor("#64748B")
C_LIGHT = colors.HexColor("#F1F5F9")
C_PALE_BLUE = colors.HexColor("#EFF6FF")
C_PALE_AMBER = colors.HexColor("#FEF3C7")
C_AMBER = colors.HexColor("#B45309")
C_PALE_RED = colors.HexColor("#FEE2E2")
C_RED = colors.HexColor("#B91C1C")
C_PALE_GREEN = colors.HexColor("#DCFCE7")
C_GREEN = colors.HexColor("#15803D")
C_BORDER = colors.HexColor("#CBD5E1")

PAGE_W, PAGE_H = letter
MARGIN = 0.65 * inch
CONTENT_W = PAGE_W - 2 * MARGIN


# ---------------------------------------------------------------------------
# NUMBERED CANVAS & PAGE TEMPLATES
# ---------------------------------------------------------------------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_page_chrome(num_pages)
            super().showPage()
        super().save()

    def _draw_page_chrome(self, page_count):
        pnum = self._pageNumber
        if pnum == 1:
            return  # Cover page has custom full-bleed styling
        self.saveState()
        # Header bar
        self.setStrokeColor(C_BLUE)
        self.setLineWidth(1.0)
        self.line(MARGIN, PAGE_H - 0.48 * inch, PAGE_W - MARGIN, PAGE_H - 0.48 * inch)
        self.setFont("DVB", 7.3)
        self.setFillColor(C_NAVY)
        self.drawString(MARGIN, PAGE_H - 0.40 * inch,
                        "1.6 L DI H₂-ICE + Al–H₂O REACTOR POWERTRAIN")
        self.setFont("DV", 7.2)
        self.setFillColor(C_MUTED)
        self.drawRightString(PAGE_W - MARGIN, PAGE_H - 0.40 * inch,
                             "ENGINEERING, ASSEMBLY & OPERATIONS MANUAL | REV 1.0")

        # Footer bar
        self.setStrokeColor(C_BORDER)
        self.setLineWidth(0.7)
        self.line(MARGIN, 0.48 * inch, PAGE_W - MARGIN, 0.48 * inch)
        self.setFont("DV", 7.5)
        self.setFillColor(C_MUTED)
        self.drawString(MARGIN, 0.32 * inch,
                        "CAD Reference: H2_ICE_WaterReactor_Powertrain.FCStd  |  1240 × 840 × 538 mm")
        self.setFont("DVB", 7.8)
        self.setFillColor(C_NAVY)
        self.drawRightString(PAGE_W - MARGIN, 0.32 * inch, f"Page {pnum} of {page_count}")
        self.restoreState()


def draw_cover_bg(canvas_obj, doc):
    canvas_obj.saveState()
    # Dark Navy Top Hero Band
    canvas_obj.setFillColor(C_NAVY)
    canvas_obj.rect(0, PAGE_H - 3.60 * inch, PAGE_W, 3.60 * inch, stroke=0, fill=1)
    # Cyan Accent Stripe
    canvas_obj.setFillColor(C_CYAN)
    canvas_obj.rect(0, PAGE_H - 3.68 * inch, PAGE_W, 0.08 * inch, stroke=0, fill=1)
    # Bottom Document Control Strip
    canvas_obj.setFillColor(C_LIGHT)
    canvas_obj.rect(0, 0, PAGE_W, 0.85 * inch, stroke=0, fill=1)
    canvas_obj.setStrokeColor(C_BORDER)
    canvas_obj.line(0, 0.85 * inch, PAGE_W, 0.85 * inch)
    canvas_obj.setFont("DV", 8.0)
    canvas_obj.setFillColor(C_SLATE)
    canvas_obj.drawString(MARGIN, 0.48 * inch,
                          "Workspace: d:\\Patented Work\\H2_ICE_WaterReactor\\  |  FreeCAD 26.3 AP214 STEP & HLR Blueprints")
    canvas_obj.drawString(MARGIN, 0.28 * inch,
                          "Design Basis: 4-Stroke Flat-4 Direct-Injection H₂-ICE + Meyer US4389981A / CA2067735A1 + ASME Al–H₂O Reactor")
    canvas_obj.restoreState()


# ---------------------------------------------------------------------------
# STYLES & HELPERS
# ---------------------------------------------------------------------------
def build_styles():
    ss = getSampleStyleSheet()
    styles = {
        "CoverKicker": ParagraphStyle(
            "CoverKicker", fontName="DVB", fontSize=10, textColor=colors.HexColor("#38BDF8"),
            leading=14, spaceAfter=8
        ),
        "CoverTitle": ParagraphStyle(
            "CoverTitle", fontName="DVB", fontSize=21, textColor=colors.white,
            leading=26, spaceAfter=10
        ),
        "CoverSub": ParagraphStyle(
            "CoverSub", fontName="DV", fontSize=10.5, textColor=colors.HexColor("#CBD5E1"),
            leading=15, spaceAfter=6
        ),
        "ChapterNum": ParagraphStyle(
            "ChapterNum", fontName="DVB", fontSize=9.5, textColor=C_BLUE,
            leading=12, spaceBefore=4, spaceAfter=2
        ),
        "H1": ParagraphStyle(
            "H1", fontName="DVB", fontSize=16.5, textColor=C_NAVY,
            leading=21, spaceBefore=2, spaceAfter=8
        ),
        "H2": ParagraphStyle(
            "H2", fontName="DVB", fontSize=12.2, textColor=C_BLUE,
            leading=16, spaceBefore=12, spaceAfter=5, keepWithNext=True
        ),
        "H3": ParagraphStyle(
            "H3", fontName="DVB", fontSize=10.3, textColor=C_NAVY,
            leading=14, spaceBefore=8, spaceAfter=3, keepWithNext=True
        ),
        "Body": ParagraphStyle(
            "Body", fontName="DV", fontSize=9.3, textColor=C_SLATE,
            leading=13.8, spaceAfter=6, alignment=TA_JUSTIFY
        ),
        "Bullet": ParagraphStyle(
            "Bullet", fontName="DV", fontSize=9.1, textColor=C_SLATE,
            leading=13.2, leftIndent=14, firstLineIndent=-10, spaceAfter=3.5
        ),
        "Equation": ParagraphStyle(
            "Equation", fontName="DVB", fontSize=10.0, textColor=C_NAVY,
            leading=14, alignment=TA_CENTER, spaceBefore=4, spaceAfter=4
        ),
        "Caption": ParagraphStyle(
            "Caption", fontName="DVI", fontSize=8.2, textColor=C_MUTED,
            leading=11.5, alignment=TA_CENTER, spaceBefore=3, spaceAfter=9
        ),
        "TableHdr": ParagraphStyle(
            "TableHdr", fontName="DVB", fontSize=8.0, textColor=colors.white,
            leading=10.5, alignment=TA_LEFT
        ),
        "TableCell": ParagraphStyle(
            "TableCell", fontName="DV", fontSize=7.9, textColor=C_NAVY,
            leading=10.5, alignment=TA_LEFT
        ),
        "TableMono": ParagraphStyle(
            "TableMono", fontName="DVM", fontSize=6.8, textColor=C_NAVY,
            leading=9.6, alignment=TA_LEFT
        ),
        "CalloutTitle": ParagraphStyle(
            "CalloutTitle", fontName="DVB", fontSize=9.0, textColor=C_NAVY,
            leading=12, spaceAfter=2
        ),
        "CalloutBody": ParagraphStyle(
            "CalloutBody", fontName="DV", fontSize=8.6, textColor=C_SLATE,
            leading=12.2
        ),
    }
    return styles


def p(txt, style):
    return Paragraph(txt, style)


def bullet(txt, st):
    return Paragraph(f"•  {txt}", st["Bullet"])


def chapter_banner(num_str, title_str, st):
    return [
        Paragraph(num_str, st["ChapterNum"]),
        Paragraph(title_str, st["H1"]),
        HRFlowable(width="100%", thickness=1.5, color=C_BLUE, spaceBefore=0, spaceAfter=10),
    ]


def callout(title, body_html, kind, st):
    palette = {
        "info":    (C_PALE_BLUE, C_BLUE),
        "warn":    (C_PALE_AMBER, C_AMBER),
        "danger":  (C_PALE_RED, C_RED),
        "success": (C_PALE_GREEN, C_GREEN),
    }
    bg, accent = palette.get(kind, (C_LIGHT, C_NAVY))
    t_style = ParagraphStyle("CT_" + kind, parent=st["CalloutTitle"], textColor=accent)
    tbl = Table(
        [[[Paragraph(title, t_style), Paragraph(body_html, st["CalloutBody"])]]],
        colWidths=[CONTENT_W]
    )
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3.5, accent),
        ("BOX", (0, 0), (-1, -1), 0.5, C_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    return KeepTogether([tbl, Spacer(1, 7)])


def make_table(headers, rows, col_widths, st, mono_cols=None):
    mono_cols = set(mono_cols or [])
    data = [[Paragraph(h, st["TableHdr"]) for h in headers]]
    for r in rows:
        row_cells = []
        for idx, val in enumerate(r):
            s = st["TableMono"] if idx in mono_cols else st["TableCell"]
            row_cells.append(Paragraph(str(val), s))
        data.append(row_cells)

    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl_style = [
        ("BACKGROUND", (0, 0), (-1, 0), C_NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.45, C_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5.5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            tbl_style.append(("BACKGROUND", (0, i), (-1, i), C_LIGHT))
    tbl.setStyle(TableStyle(tbl_style))
    return tbl


def fitted_image(img_path, max_w, max_h):
    with PILImage.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / float(ih)
    w = max_w
    h = w / aspect
    if h > max_h:
        h = max_h
        w = h * aspect
    return Image(img_path, width=w, height=h)


def figure_block(img_path, caption_html, st, max_w=CONTENT_W, max_h=3.6 * inch):
    im = fitted_image(img_path, max_w, max_h)
    im.hAlign = "CENTER"
    return KeepTogether([im, Paragraph(caption_html, st["Caption"])])


# ---------------------------------------------------------------------------
# DOCUMENT CONTENT BUILDER
# ---------------------------------------------------------------------------
def build_manual():
    with open(SPECS_PATH, "r", encoding="utf-8") as fp:
        specs = json.load(fp)
    params = specs["params"]
    sub_meta = specs["subassemblies"]
    sep_path = os.path.join(BASE_DIR, "separated_parts_catalog.json")
    with open(sep_path, "r", encoding="utf-8") as fp:
        sep_cat = json.load(fp)
    lc_path = os.path.join(BASE_DIR, "landcruiser_swap_results.json")
    with open(lc_path, "r", encoding="utf-8") as fp:
        lc_res = json.load(fp)

    st = build_styles()
    doc = BaseDocTemplate(
        OUT_PDF,
        pagesize=letter,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="1.6 L Direct-Injection H2-ICE + On-Board Any-Water Al-H2O Reactor Manual",
        author="Antigravity Engineering CAD Documentation",
    )

    cover_frame = Frame(MARGIN, 0.95 * inch, CONTENT_W, PAGE_H - 1.35 * inch, id="cover_f")
    body_frame = Frame(MARGIN, 0.62 * inch, CONTENT_W, PAGE_H - 1.24 * inch, id="body_f")

    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[cover_frame], onPage=draw_cover_bg),
        PageTemplate(id="Body", frames=[body_frame]),
    ])

    story = []

    # =======================================================================
    # COVER PAGE
    # =======================================================================
    story.append(Spacer(1, 0.15 * inch))
    story.append(p("COMPLETE TECHNICAL REFERENCE, MANUFACTURING, ASSEMBLY &amp; OPERATIONS MANUAL", st["CoverKicker"]))
    story.append(p("1.6 L Direct-Injection Hydrogen ICE (H₂-ICE)<br/>+ On-Board Any-Water Al–H₂O Reactor Powertrain", st["CoverTitle"]))
    story.append(p(
        "Horizontally-Opposed Flat-4 Boxer Architecture  •  Post-IVC 15 bar Direct Hydrogen &amp; 8 bar Water-Mist Injection  •  "
        "Stanley Meyer US4389981A Flow Control, Cooled EGR &amp; Flashback Arrestors  •  Dual-Source 6 bar Al–H₂O / 350 bar SAE J2600 Feed",
        st["CoverSub"]
    ))
    story.append(Spacer(1, 0.45 * inch))

    hero_img = os.path.join(FIG_DIR, "cover_hero_clean.png")
    story.append(figure_block(
        hero_img,
        "<b>Figure 0.1</b> — Full Powertrain Isometric View (FreeCAD 26.3 Master Assembly: "
        f"1240 × 820 × 538 mm, 7 Subassemblies, {sum(v['parts'] for v in sub_meta.values())} CAD Objects / {sep_cat['total_separated_parts']} Separated Individual Parts).",
        st, max_w=CONTENT_W, max_h=3.25 * inch
    ))

    # Cover Summary Key-Metric Box (wrapped in Paragraphs so cells wrap cleanly)
    lbl_s = ParagraphStyle("CovLbl", parent=st["TableCell"], fontName="DVB", fontSize=7.6)
    val_s = ParagraphStyle("CovVal", parent=st["TableCell"], fontName="DV", fontSize=7.6)
    cover_rows = [
        [p("Engine Architecture", lbl_s), p("1.585 L Flat-4 Boxer, 4-Stroke SI (Rev 2.0 Turbo)", val_s),
         p("Rated Performance", lbl_s), p("88.0 kW (118 hp) @ 4,800 RPM | 205 N·m (65 kW NA)", val_s)],
        [p("Bore × Stroke / CR", lbl_s), p("Ø85.5 × 69.0 mm | 136.0 mm Rods | 12.0 : 1 CR", val_s),
         p("Thermal Efficiency", lbl_s), p("~39% Brake Thermal Eff. (λ = 2.2 + 15% Cooled EGR)", val_s)],
        [p("On-Board H₂ Reactor", lbl_s), p("2Al + 6H₂O → 2Al(OH)₃ + 3H₂ + 836 kJ (Liquid Cooled)", val_s),
         p("Rev 2.0 Safeguards", lbl_s), p("1.5 L Buffer + Exh. H₂O Condenser + 2 L Clean Mist", val_s)],
    ]
    ctbl = Table(cover_rows, colWidths=[1.30 * inch, 2.30 * inch, 1.30 * inch, 2.30 * inch])
    ctbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (0, -1), C_LIGHT),
        ("BACKGROUND", (2, 0), (2, -1), C_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.5, C_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(ctbl)
    story.append(NextPageTemplate("Body"))
    story.append(PageBreak())

    # =======================================================================
    # TABLE OF CONTENTS & ENGINEERING SCOPE
    # =======================================================================
    story.extend(chapter_banner("DOCUMENT MAP", "Contents &amp; Engineering Scope", st))
    story.append(p(
        "This manual serves as the complete, self-contained engineering reference for the <b>1.6 L Direct-Injection "
        "Hydrogen Internal Combustion Engine (H₂-ICE) + On-Board Any-Water Aluminum–Water (Al–H₂O) Reactor Powertrain</b>. "
        "Every geometric coordinate, wall thickness, material grade, stoichiometric rate, and assembly step in this document "
        "is derived directly from the parametric FreeCAD 26.3 CAD assembly (<font face='DVM'>H2_ICE_WaterReactor_Powertrain.FCStd</font>) "
        "and its companion AP214 STEP exports and OpenCASCADE HLR blueprints.", st["Body"]
    ))

    toc_rows = [
        ["Chapter 1", "General Overview: What This Machine Is &amp; What It Does",
         "Plain-language &amp; physics-grounded explanation of the integrated powertrain, how hydrogen is produced on demand from "
         "any filtered water + recyclable aluminum alloy, how Meyer US4389981A &amp; CA2067735A1 mechanical inventions prevent "
         "backfire and knock, and full System P&amp;ID."],
        ["Chapter 2", "Master Technical Specifications, Thermodynamics &amp; Performance",
         "Complete engine parameters, brake torque/power map, 720° crank-angle post-IVC injection timing, Al–H₂O stoichiometric "
         "mass/energy balance, and 4.5 kg cartridge runtime across load points."],
        ["Chapter 3", f"Complete Part-by-Part Engineering Breakdown ({sum(v['parts'] for v in sub_meta.values())} Objects / {sep_cat['total_separated_parts']} Parts)",
         "Exhaustive component catalog across all 7 CAD subassemblies (01_TestStand_Subframe through 07_Exhaust_And_Piping_Manifolds) "
         "with exact coordinates, dimensions, materials, flow-fix audit, Blueprint plates, and Full Exploded View."],
        ["Chapter 4", "Manufacturing, Machining Tolerances &amp; Pressure-Vessel Standards",
         "Industrial fabrication tolerances, Nikasil cylinder honing, 316L TIG welding, ASME BPVC Section VIII Div. 1 pressure "
         "testing, Viton/PTFE seal glands, sintered-bronze arrestor specs, and activated-Al alloy preparation."],
        ["Chapter 5", "Step-by-Step Mechanical Assembly &amp; Pre-Commissioning",
         "7-stage shop assembly sequence, bearing &amp; piston-ring clearances, fastener torque schedules, bulkhead sealing, "
         "and mandatory hydrostatic + helium/nitrogen leak-check procedures."],
        ["Chapter 6", "ECU Controls, Operations, Cartridge Service &amp; Troubleshooting",
         "Post-IVC &amp; wideband λ = 2.2 control loops, startup/dual-source switching/shutdown SOPs, Al(OH)₃ slurry draining &amp; "
         "recycling workflow, preventive maintenance intervals, and fault-response matrix."],
        ["Chapter 7", "Stress-Test Simulation, Engine Benchmark &amp; Pros / Cons",
         "Coupled thermo-fluid stress tests across 5 real-world failure modes (thermal runaway, 65 kW step droop, -10 °C cold "
         "start, seawater salt fouling), quantitative comparison vs. 1.6 L Turbo-Diesel &amp; Gasoline engines, and full Pros &amp; Cons."],
        ["Chapter 8", "Vehicle Proof-of-Concept: Toyota Land Cruiser 79 Pickup &amp; Action Plan",
         "Frame-bay engine mounting, R151F bellhousing adapter, bed-mounted reactor skid packaging, 0–100 km/h &amp; gradeability "
         "simulation vs. stock 1HZ Diesel, cartridge/350-bar range, and step-by-step build checklist."],
        ["Appendix A", f"Complete Separated Individual Part Catalog ({sep_cat['total_separated_parts']} Components)",
         "Every individual physical part decomposed into step_parts_individual/ with ID, exact dimensions, solid volume/mass, material, and spec."],
    ]
    story.append(make_table(["SECTION", "TITLE", "COVERAGE SUMMARY"], toc_rows,
                            [0.95 * inch, 2.25 * inch, 4.0 * inch], st))
    story.append(Spacer(1, 10))
    story.append(callout(
        "ENGINEERING &amp; SAFETY COMPLIANCE NOTICE",
        "This powertrain integrates an ASME-rated pressurized chemical hydrogen generator (6.0 bar nominal, 8.0 bar relief) "
        "with a 15.0 bar direct-injection internal combustion engine. All physical fabrication, pressure-vessel welding, "
        "and hydrogen piping must be performed by qualified technicians in accordance with <b>ASME BPVC Section VIII</b>, "
        "<b>ISO 19880 / SAE J2600</b> (hydrogen fueling), and <b>NFPA 2</b> ventilation and gas-detection codes. "
        "Never operate in an unventilated enclosure or without calibrated catalytic H₂ leak sensors interlocked to the "
        "vacuum shutoff solenoid.",
        "danger", st
    ))

    # =======================================================================
    # CHAPTER 1: GENERAL OVERVIEW
    # =======================================================================
    story.append(PageBreak())
    story.extend(chapter_banner("CHAPTER 1", "General Overview: What This Machine Is &amp; What It Does", st))

    story.append(p("1.1 The Big Picture — What This Machine Is", st["H2"]))
    story.append(p(
        "This machine is a self-contained, skid-mounted <b>65 kW (87 hp) Hydrogen Powertrain</b> that combines two major "
        "engineering systems on a single 1240 × 840 mm steel test subframe, separated by a stainless-steel thermal safety bulkhead:",
        st["Body"]
    ))
    story.append(bullet(
        "<b>Left Bay — 1.6 L Horizontally-Opposed (Flat-4) Direct-Injection Hydrogen Engine (H₂-ICE):</b> "
        "A four-cylinder, four-stroke spark-ignited boxer engine inspired by Volkswagen air-cooled flat-4 geometry "
        "(85.5 mm bore × 69.0 mm stroke = 1584.5 cc), engineered specifically for clean hydrogen combustion using "
        "<b>15 bar post-IVC direct in-cylinder H₂ injection</b>, <b>8 bar direct water-mist charge cooling</b>, "
        "<b>15% cooled Exhaust Gas Recirculation (EGR)</b>, and ultra-lean <b>λ = 2.2</b> air-fuel operation.",
        st
    ))
    story.append(bullet(
        "<b>Right Bay — On-Board Any-Water + Recyclable Aluminum (Al–H₂O) Hydrogen Reactor Module:</b> "
        "A compact, pressurized 316L stainless-steel chemical gas generator that produces pure, dry hydrogen gas on demand "
        "at <b>6.0 bar</b> by reacting ordinary filtered water (tap, rain, brackish, or seawater passed through a 50 µm filter) "
        "with replaceable cartridges of <b>activated aluminum alloy pellets</b>. A 3-way selector manifold with an SAE J2600 "
        "quick-disconnect port also lets the engine run directly from a standard external 350 bar regulated compressed H₂ tank.",
        st
    ))

    story.append(p("1.2 What It Does — End-to-End Operating Principle", st["H2"]))
    story.append(p(
        "In simple terms, the machine converts stored chemical energy (either activated aluminum + any water on board, or "
        "external compressed H₂) into smooth shaft horsepower with <b>zero carbon dioxide (CO₂), zero unburned hydrocarbons, "
        "and zero particulate soot</b> at the tailpipe. Its exhaust consists of water vapor (H₂O), excess air (N₂/O₂), and "
        "trace oxides of nitrogen (NOₓ) suppressed to ultra-low levels by water-mist cooling and cooled EGR.",
        st["Body"]
    ))
    story.append(p(
        "Rather than storing large volumes of cryogenic liquid H₂ or heavy 700 bar carbon-fiber tanks, the on-board reactor "
        "module stores dense solid aluminum fuel cartridges (4.5 kg each) and liquid water (14 L tank). When the ECU calls for "
        "hydrogen, a 12V diaphragm metering pump doses filtered water into the 316L reactor vessel. Water contacts the activated "
        "aluminum pellets inside the perforated basket, liberating H₂ gas and forming solid, benign aluminum hydroxide "
        "(<b>Al(OH)₃</b>) slurry that settles into the bottom cone for periodic draining and industrial recycling back into metal. "
        "Warm wet H₂ rises into the finned moisture condenser, passes through the 3-way selector, crosses the 316L thermal "
        "bulkhead, is boosted/regulated to 15 bar for direct injection (and metered via the Meyer tapered-pin valve for pilot/trim), "
        "passes through sintered-bronze flame arrestors, and enters the cylinders after the intake valves close.",
        st["Body"]
    ))

    story.append(p("1.3 Physics Grounding &amp; Integration of Stanley Meyer Patents", st["H2"]))
    story.append(p(
        "This design carefully preserves the genuinely valid mechanical, fluidic, and safety innovations from Stanley Meyer's "
        "patents (<b>US4389981A</b> and <b>CA2067735A1</b>) while obeying strict conservation of energy and modern combustion physics:",
        st["Body"]
    ))
    pat_rows = [
        ["US4389981A\n(Cooled EGR Loop)", "Taps 15% exhaust gas through a finned 316L tube-in-shell heat exchanger back into the mixing plenum.",
         "Moderates hydrogen's extremely fast laminar flame speed (~2.9 m/s vs. ~0.4 m/s for gasoline), cutting peak flame temperature, eliminating knock, and slashing NOₓ."],
        ["US4389981A\n(Upper-Trap Mixing Plenum)", "Cylindrical plenum with clear sight collar, internal downward-deflecting brass cone (Claims 7–8), and top rupture valve.",
         "Because H₂ is 14× lighter than air, it naturally pools at the top; the diffuser cone mixes H₂ downward into incoming air + EGR, while the top relief protects against overpressure."],
        ["US4389981A\n(Linear Tapered-Pin Valve)", "Machined 316L body with linear tapered brass metering pin (#73), pushrod (#71), idle-stop nuts, and vacuum shutoff solenoid.",
         "Provides smooth, progressive flow metering across wide dynamic range and failsafe instant shutoff if intake vacuum or safety interlocks drop."],
        ["US4389981A\n(Dual Flame Arrestors)", "Inline sintered-bronze porous metal quenching cores on both the main H₂ supply line and the cooled EGR return line.",
         "Quenches any upstream flame front below hydrogen's narrow 0.64 mm quenching distance, preventing flashback propagation into the fuel system."],
        ["CA2067735A1\n(Direct Water-Mist Injection)", "Parallel 8 bar micro-injectors spraying ~20% water-to-H₂ mass directly into the combustion chamber.",
         "High latent heat of vaporization (2,257 kJ/kg) absorbs compression heat, eliminates pre-ignition/knock at 12.0:1 CR, and suppresses thermal NOₓ."],
        ["Honest Energy Balance\n(Al–H₂O Reactor)", "Replaces thermodynamically impossible 'water-as-fuel' claims with real aluminum-water oxidation: 2Al + 6H₂O → 2Al(OH)₃ + 3H₂.",
         "Water provides the hydrogen atoms, while metallic aluminum supplies the net chemical energy (ΔH) needed to split the O–H bonds—100% physically valid."],
    ]
    story.append(make_table(["INNOVATION SOURCE", "MECHANICAL IMPLEMENTATION IN CAD", "THERMODYNAMIC / SAFETY FUNCTION"],
                            pat_rows, [1.55 * inch, 2.55 * inch, 3.10 * inch], st))
    story.append(Spacer(1, 8))

    story.append(figure_block(
        os.path.join(FIG_DIR, "fig_system_pid.png"),
        "<b>Figure 1.1</b> — Complete System Process &amp; Instrumentation Diagram (P&amp;ID) illustrating the Reactor Bay, "
        "316L Thermal Safety Bulkhead, Dual-Source H₂ Selector, Meyer Flow-Control Hardware, and 1.6 L Flat-4 H₂-ICE.",
        st, max_w=CONTENT_W, max_h=4.1 * inch
    ))

    # =======================================================================
    # CHAPTER 2: TECHNICAL SPECIFICATIONS & THERMODYNAMICS
    # =======================================================================
    story.append(PageBreak())
    story.extend(chapter_banner("CHAPTER 2", "Master Technical Specifications, Thermodynamics &amp; Performance", st))

    story.append(p("2.1 Parametric Design Baseline", st["H2"]))
    story.append(p(
        "All numerical values below match the embedded <font face='DVM'>Parameters</font> spreadsheet inside "
        "<font face='DVM'>H2_ICE_WaterReactor_Powertrain.FCStd</font> and <font face='DVM'>H2_ICE_Engineering_Specs.json</font>.",
        st["Body"]
    ))

    spec_rows = [
        ["Engine Configuration", "4-Cyl Horizontally-Opposed Flat-4 Boxer, 4-Stroke SI", "Firing Order", "1 – 4 – 3 – 2 (180° Boxer Phasing)"],
        ["Bore × Stroke", f"{params['Bore_mm']:.1f} mm × {params['Stroke_mm']:.1f} mm", "Swept Displacement", f"{params['Displacement_cc']:.1f} cc (1.585 L)"],
        ["Connecting Rod Length", f"{params['ConRod_Length_mm']:.1f} mm (Rod/Stroke = 1.97)", "Compression Ratio", f"{params['Compression_Ratio']:.1f} : 1"],
        ["Rated Brake Power", f"{params['Rated_Power_kW']:.1f} kW (118 hp Turbo) / {params.get('Rev1_NA_Power_kW', 65.0):.0f} kW NA", "Peak Brake Torque", f"{params['Peak_Torque_Nm']:.1f} N·m Turbo ({params.get('Rev1_NA_Torque_Nm', 142.0):.0f} N·m NA)"],
        ["Brake Thermal Efficiency", f"{params['Brake_Thermal_Eff']*100:.0f}% (at peak efficiency island)", "Air-Fuel Equivalence (λ)", f"λ = {params['Lambda_LeanBurn']:.1f} (Ultra-Lean Burn)"],
        ["H₂ Direct Injection Rail", f"{params['DI_H2_Rail_Bar']:.1f} bar (Post-IVC, 316L SS)", "Water-Mist DI Rail", f"{params['WaterMist_Rail_Bar']:.1f} bar ({params['Water_to_H2_Mass']*100:.0f}% H₂O/H₂ mass)"],
        ["Cooled EGR Fraction", f"{params['Cooled_EGR_Pct']:.0f}% (Finned 316L Heat Exchanger)", "Crank Axis Datum (Z)", f"{params['Crank_Center_Z_mm']:.1f} mm above subframe floor"],
        ["Reactor Vessel Size", f"Ø{params['Reactor_OD_mm']:.0f} mm OD × {params['Reactor_Wall_mm']:.0f} mm Wall (316L SS)", "Reactor Press. / PRV", f"{params['Reactor_Press_Bar']:.1f} bar Nominal / {params['Reactor_PRV_Bar']:.1f} bar ASME PRV"],
        ["Any-Water Reservoir", f"{params['Water_Tank_Liters']:.1f} L Translucent Tank + 50 µm Filter", "Al Fuel Cartridge", f"{params['Al_Cartridge_kg']:.1f} kg Activated Al Pellet Charge"],
        ["Overall Envelope (L×W×H)", "1240.0 × 840.0 × 538.0 mm", "Subframe Footprint", f"{params['Frame_Length_mm']:.0f} × {params['Frame_Width_mm']:.0f} mm (Top Rail Z={params['Frame_Top_Z_mm']:.0f} mm)"],
    ]
    story.append(make_table(["PARAMETER", "VALUE", "PARAMETER", "VALUE"], spec_rows,
                            [1.55 * inch, 2.05 * inch, 1.55 * inch, 2.05 * inch], st))
    story.append(Spacer(1, 8))

    story.append(p("2.2 Combustion Strategy: Why Post-IVC Direct Injection Matters", st["H2"]))
    story.append(p(
        "Conventional port-fuel-injected (PFI) hydrogen engines suffer from two severe drawbacks: (1) hydrogen gas displaces "
        "~29.5% of intake air volume at stoichiometry, reducing volumetric power density, and (2) hot exhaust valves or residual "
        "hot spots can trigger intake-manifold backfire when hydrogen enters during the intake stroke. This engine solves both "
        "problems simultaneously by injecting <b>15 bar hydrogen directly into the cylinder after Intake Valve Closure (IVC, ~215° CAD)</b>. "
        "Because only fresh air and cooled inert EGR pass through the intake runners, there is zero combustible mixture in the intake "
        "manifold during valve overlap. Direct water-mist injection at 8 bar (285°–345° CAD) then cools the compressed charge just "
        "before the cold-range spark plug fires at ~10° BTDC.",
        st["Body"]
    ))

    story.append(figure_block(
        os.path.join(FIG_DIR, "fig_performance_curves.png"),
        "<b>Figure 2.1</b> — Left: Predicted 1.6 L Flat-4 H₂-ICE Brake Torque &amp; Power Curves (142 N·m @ 3,200 RPM, "
        "65.0 kW @ 4,800 RPM). Right: 720° Crank-Angle Post-IVC Direct H₂ Injection &amp; Water-Mist Timing Diagram.",
        st, max_w=CONTENT_W, max_h=3.1 * inch
    ))

    story.append(p("2.3 Reactor Chemistry, Stoichiometry &amp; Energy Balance", st["H2"]))
    story.append(p(
        "Inside the 316L stainless-steel reactor vessel, activated aluminum alloy pellets react cleanly with metered liquid water "
        "(H₂O) according to the exothermic hydrolysis reaction:", st["Body"]
    ))
    story.append(Paragraph("2 Al (s)  +  6 H₂O (l)  →  2 Al(OH)₃ (s)  +  3 H₂ (g)  +  836 kJ  (per 2 mol Al)", st["Equation"]))
    story.append(p(
        "From molar masses (Al = 26.98 g/mol, H₂O = 18.015 g/mol, H₂ = 2.016 g/mol, Al(OH)₃ = 78.00 g/mol): "
        "reacting <b>1.00 kg of aluminum</b> requires exactly <b>2.00 kg (2.00 L) of stoichiometric water</b> and yields "
        "<b>0.111 kg of H₂</b> (1.24 Nm³ at STP, carrying <b>13.3 MJ Lower Heating Value</b>) plus <b>2.89 kg of solid "
        "Al(OH)₃</b> (gibbsite/bayerite), which is drained from the bottom cone valve and recycled via the Hall–Héroult smelter loop. "
        "In addition, ~15.5 MJ/kg-Al of reaction heat is rejected through the reactor's radial cooling fins and moisture condenser.",
        st["Body"]
    ))
    story.append(p(
        "At a steady <b>15.0 kW cruise load</b> (at 39% brake thermal efficiency and H₂ LHV = 120 MJ/kg), the engine consumes "
        "<b>1.18 kg H₂/hr</b>, corresponding to <b>10.6 kg Al/hr</b> and <b>21.2 L H₂O/hr</b> (plus 0.24 L/hr for the 20% "
        "direct water-mist rail). A single <b>4.5 kg activated-Al cartridge</b> produces <b>0.50 kg H₂</b> (60 MJ fuel energy), "
        "delivering ~25 minutes of continuous 15 kW cruise operation or ~76 minutes at 5 kW generator idle before quick-swap.",
        st["Body"]
    ))

    story.append(figure_block(
        os.path.join(FIG_DIR, "fig_stoichiometry_energy.png"),
        "<b>Figure 2.2</b> — Left: Conservation of Mass per 1.0 kg Al + 2.0 L H₂O. Right: Engine Load vs. Aluminum "
        "Consumption Rate and Single 4.5 kg Cartridge Runtime.",
        st, max_w=CONTENT_W, max_h=3.0 * inch
    ))

    # =======================================================================
    # CHAPTER 3: PART-BY-PART ENGINEERING BREAKDOWN
    # =======================================================================
    total_cad_objs = sum(v["parts"] for v in sub_meta.values())
    story.append(PageBreak())
    story.extend(chapter_banner("CHAPTER 3", f"Complete Part-by-Part Engineering Breakdown ({total_cad_objs} Objects / {sep_cat['total_separated_parts']} Parts)", st))

    story.append(p(
        "The FreeCAD assembly is partitioned into <b>7 hierarchical subassemblies</b> (<font face='DVM'>App::Part</font> groups), "
        f"containing <b>{total_cad_objs} modeled CAD objects</b> further decomposed into <b>{sep_cat['total_separated_parts']} individual separated "
        "components</b> exported into <font face='DVM'>step_parts_individual/</font> with per-part CAD thumbnails in <b>Appendix A</b>. Table 3.1 "
        "summarizes the spatial envelope and STEP payload of each subassembly.",
        st["Body"]
    ))

    sub_rows = []
    for k, v in sub_meta.items():
        sub_rows.append([
            k, str(v["parts"]), f"{v['step_bytes']:,} B",
            f"[{v['X'][0]}, {v['X'][1]}]", f"[{v['Y'][0]}, {v['Y'][1]}]", f"[{v['Z'][0]}, {v['Z'][1]}]"
        ])
    story.append(make_table(
        ["SUBASSEMBLY GROUP", "QTY", "STEP SIZE", "X RANGE (mm)", "Y RANGE (mm)", "Z RANGE (mm)"],
        sub_rows,
        [2.65 * inch, 0.45 * inch, 0.85 * inch, 1.10 * inch, 1.10 * inch, 1.05 * inch],
        st, mono_cols={0, 1, 2, 3, 4, 5}
    ))
    story.append(Spacer(1, 8))

    # Embed Blueprint Sheet 1 & Sheet 2
    story.append(figure_block(
        os.path.join(BASE_DIR, "H2_ICE_Blueprint_Sheet1_Master.png"),
        "<b>Figure 3.1</b> — Blueprint Sheet 1: OpenCASCADE HLR Orthographic Master Views (Front Elevation, Top Plan, "
        "Boxer End View, and Upright Isometric Assembly).",
        st, max_w=CONTENT_W, max_h=4.3 * inch
    ))
    story.append(figure_block(
        os.path.join(BASE_DIR, "H2_ICE_Blueprint_Sheet2_Details_BOM.png"),
        "<b>Figure 3.2</b> — Blueprint Sheet 2: Detail Views (Cutaway Cyl #1, Meyer US4389981A Plenum &amp; Valve, "
        "Al–H₂O Reactor) + Master Bill of Materials.",
        st, max_w=CONTENT_W, max_h=4.3 * inch
    ))

    # --- SUBASSEMBLY 01 ---
    story.append(p("3.1 Subassembly 01 — Welded Steel Test-Stand Subframe &amp; Thermal Bulkhead (8 Objects)", st["H2"]))
    s01_rows = [
        ["Subframe_RubberFeet", "Elastomer (60 Shore A)", "6× Ø68 mm × 24 mm H at X=(-580,0,+580), Y=±375", "Vibration isolation feet supporting full skid at Z=0..24 mm."],
        ["Subframe_SteelChassis", "ASTM A36 50×50×3 mm Tube", "1240 × 820 mm perimeter, 5 cross-members, 4 sub-rails", "Rigid welded frame; top rail datum at Z=74 mm."],
        ["Subframe_EngineDeck", "A36 Steel Plate (6 mm)", "640 × 680 × 6 mm at X=-260, Z=74..80 mm", "Oil containment drip pan beneath engine crankcase."],
        ["Subframe_ReactorDeck", "316L Stainless (6 mm)", "445 × 710 × 6 mm at X=+372, Z=74..80 mm", "Corrosion-resistant containment tray for water &amp; slurry."],
        ["Engine_MountBrackets", "A36 Steel Box Pedestals", "4× 36 × 36 × 72 mm at X=(-335,-65), Y=±125", "Rigid weldments elevating crankcase to Z=250 mm axis."],
        ["Engine_RubberMounts", "Neoprene Bushings", "4× Ø44 × 22 mm H (Z=152..174 mm)", "Torque-absorbing elastomeric engine mounts."],
        ["Thermal_Safety_Bulkhead", "316L SS Plate (8 mm)", "8 × 740 × 290 mm at X=+112 mm, Z=80..370 mm", "Firewall separating flywheel from reactor; has Ø44, Ø32 &amp; Ø48 bores."],
        ["Thermal_Bulkhead_Grommets", "60A Neoprene Elastomer", "3× flanged pass-through collars at X=+112 mm", "Seals H₂ Booster, Water-Mist &amp; Exhaust pipes cleanly through firewall."],
    ]
    story.append(make_table(["CAD PART NAME", "MATERIAL", "KEY DIMENSIONS / LOCATION", "ENGINEERING FUNCTION"],
                            s01_rows, [1.55 * inch, 1.25 * inch, 2.05 * inch, 2.35 * inch], st, mono_cols={0}))
    story.append(Spacer(1, 6))

    # --- SUBASSEMBLY 02 ---
    story.append(p("3.2 Subassembly 02 — Flat-4 Crankcase &amp; Finned Cylinder Barrels (7 Parts)", st["H2"]))
    s02_rows = [
        ["Crankcase_CastAlu", "356-T6 Cast Aluminum", "380 × 210 × 164 mm (X=-385..-5, Zc=250), Ø132 bore", "Horizontally-split crankcase w/ Ø284 bellhousing &amp; 12 seam ribs."],
        ["OilSump_FinnedAlu", "356-T6 Cast Aluminum", "350 × 186 × 54 mm (Z=114..168) + 14 bottom fins", "Deep wet-sump reservoir with convective cooling fins."],
        ["Cyl1_Barrel_Cutaway", "6061/356 Alu + Nikasil", "Ø85.5 bore × Ø104 OD × 128 mm L, 9× Ø128 fins", "Front-right (-Y, X=-305) barrel with upper-front section cutaway."],
        ["Cyl1_Cutaway_Highlight", "Section Paint Marker", "5 × 126 × 10 mm rim along Cyl 1 cut plane", "Visual section-plane indicator on CAD cutaway edge."],
        ["Cyl2_Barrel", "Alu + Nikasil Liner", "Ø85.5 bore × 128 mm L at X=-155, -Y (Y=-105..-233)", "Rear-right cylinder barrel with 9× 3.6 mm cooling fins."],
        ["Cyl3_Barrel", "Alu + Nikasil Liner", "Ø85.5 bore × 128 mm L at X=-255, +Y (Y=+105..+233)", "Front-left cylinder barrel (staggered 50 mm from Cyl 1)."],
        ["Cyl4_Barrel", "Alu + Nikasil Liner", "Ø85.5 bore × 128 mm L at X=-105, +Y (Y=+105..+233)", "Rear-left cylinder barrel completing 4-cylinder boxer bank."],
    ]
    story.append(make_table(["CAD PART NAME", "MATERIAL", "KEY DIMENSIONS / LOCATION", "ENGINEERING FUNCTION"],
                            s02_rows, [1.55 * inch, 1.25 * inch, 2.05 * inch, 2.35 * inch], st, mono_cols={0}))
    story.append(Spacer(1, 6))

    # --- SUBASSEMBLY 03 ---
    story.append(p("3.3 Subassembly 03 — Rotating Assembly: Crankshaft, Flywheel, Pistons &amp; Rods (8 Parts)", st["H2"]))
    s03_rows = [
        ["Crankshaft_ForgedSteel", "4340 Forged Steel", "480 mm L (X=-435..+45), Ø44 mains, 4× Ø40 pins", "180° boxer 4-throw crank (34.5 mm throw radius = 69 mm stroke) + 8 counterweights."],
        ["Flywheel_ToothedIron", "Nodular Ductile Iron", "Ø260 × 24 mm at X=+16..+42, 36 starter teeth", "Inertia flywheel with 6 lightening holes &amp; Ø92 hub flange."],
        ["Front_CrankPulley", "7075-T6 Anodized Alu", "Ø124 × 34 mm at X=-432..-398, V-belt groove", "Front harmonic damper &amp; accessory drive pulley."],
        ["Piston_Cyl1_Cutaway", "4032-T6 Forged Alu", "Ø84.8 × 52 mm L, Ø48×6 bowl, Ø21×64 steel wrist pin", "High-CR (12.0:1) piston with 3× 2.2 mm ring grooves (Cyl 1 live cutaway)."],
        ["PistonRings_Cyl1_Cutaway", "Nitrided Steel / Bronze", "3 rings (2 compression + 1 oil) at 6/11.5/17 mm", "Gas-tight combustion sealing &amp; cylinder oil control."],
        ["ConRod_Cyl1_Cutaway", "4340 Forged H-Beam", "136.0 mm C-to-C, Ø40.4 big end, Ø21.2 small end", "Links Cyl 1 crank throw to wrist pin (R/S ratio = 1.97)."],
        ["Pistons_Cyl234", "4032-T6 Forged Alu", "3× identical pistons + steel wrist pins (Cyl 2,3,4)", "Balanced reciprocating piston set for remaining 3 cylinders."],
        ["ConRods_Cyl234", "4340 Forged H-Beam", "3× 136.0 mm H-beam rods (Cyl 2,3,4)", "Matched weight-balanced connecting rods."],
    ]
    story.append(make_table(["CAD PART NAME", "MATERIAL", "KEY DIMENSIONS / LOCATION", "ENGINEERING FUNCTION"],
                            s03_rows, [1.55 * inch, 1.25 * inch, 2.05 * inch, 2.35 * inch], st, mono_cols={0}))
    story.append(Spacer(1, 6))

    story.append(figure_block(
        os.path.join(SHOT_DIR, "freecad_02_cutaway_cylinder.png"),
        "<b>Figure 3.3</b> — Close-Up of Cutaway Cylinder #1 exposing the forged piston, 3 brass rings, H-beam connecting rod, "
        "intake/exhaust poppet valves, cold-range spark plug, 15 bar DI H₂ injector (stainless), and 8 bar DI water-mist injector (blue).",
        st, max_w=CONTENT_W, max_h=3.2 * inch
    ))

    # --- SUBASSEMBLY 04 ---
    story.append(p("3.4 Subassembly 04 — Cylinder Heads, Valvetrain &amp; Dual Direct-Injection Rails (14 Objects)", st["H2"]))
    s04_rows = [
        ["CylinderHead_Right_Cutaway", "356-T6 Cast Alu", "290 × 72 × 140 mm (-Y bank), 5 fin slots, Cyl 1 cutaway", "Houses Cyl 1 &amp; 2 chambers, valve guides, spark &amp; injector bosses."],
        ["ValveCover_Right_Cyl2", "Anodized Cast Alu", "148 × 34 × 124 mm at Y=-322 (covers Cyl 2 only)", "Half-cover sealing Cyl 2 rocker bay while exposing Cyl 1 cutaway."],
        ["CylinderHead_Left", "356-T6 Cast Alu", "290 × 72 × 140 mm (+Y bank, X=-325..-35)", "Houses Cyl 3 &amp; 4 chambers, ports, and cooling fins."],
        ["ValveCover_Left", "Anodized Cast Alu", "286 × 34 × 124 mm at Y=+322", "Full left-bank rocker cover with elastomer perimeter gasket."],
        ["IntakeValve_Cyl1", "316L / Inconel 751", "Ø33 mm head × Ø7 mm stem × 64 mm L, spring + retainer", "Fresh air + 15% cooled EGR admission into Cyl 1 (0°–215° CAD)."],
        ["ExhaustValve_Cyl1", "Inconel 751 SS", "Ø33 mm head × Ø7 mm stem × 64 mm L, spring + retainer", "Exhaust discharge (515°–720° CAD) with sodium-cooled margin."],
        ["Direct_H2_Injectors_316L", "316L SS Solenoid/Piezo", "4× Ø18 body / Ø8.4 tip, 15 bar post-IVC rated", "Outward-opening gas injectors firing directly into chamber after IVC."],
        ["Direct_WaterMist_Injectors", "Anodized Alu / 316L", "4× Ø15 body / Ø7 tip, 8 bar micro-atomizer", "CA2067735A1 direct water-mist injectors (20% water-to-H₂ mass)."],
        ["ColdRange_SparkPlugs", "Alumina / Platinum", "4× M14 cold-range (heat range 8–9), non-platinum/iridium tip*", "Zero-hot-spot cold plugs preventing hydrogen surface pre-ignition."],
        ["CoilOnPlug_Packs", "Epoxy / Silicon Steel", "4× 24 × 18 × 24 mm high-energy inductive coils", "Individual ECU-triggered ignition coils per cylinder."],
        ["H2_DI_FuelRails_316L", "316L Seamless Tube", "2× Ø22 × 250–255 mm manifolds + hex end plugs &amp; tee blocks", "15 bar hydrogen distribution rails feeding all 4 DI injectors."],
        ["H2_Rail_PressureSensor", "316L Stainless (0–25 bar)", "Ø25 hex boss + Ø19 body on right H₂ rail (X=-322)", "Piezo/strain fuel-rail transducer feeding ECU pressure trim."],
        ["H2_Rail_Sensor_Connector", "Epoxy / Glass-Filled Nylon", "16 × 15 × 14 mm 3-pin plug atop H₂ rail transducer", "Sealed Deutsch/Bosch harness plug transmitting rail pressure signal."],
        ["WaterMist_DI_Rails", "6061-T6 Anodized Alu", "2× Ø16 × 250–255 mm manifolds + hex end plugs &amp; tee blocks", "8 bar filtered water distribution rails for charge cooling."],
    ]
    story.append(make_table(["CAD PART NAME", "MATERIAL", "KEY DIMENSIONS / LOCATION", "ENGINEERING FUNCTION"],
                            s04_rows, [1.55 * inch, 1.25 * inch, 2.05 * inch, 2.35 * inch], st, mono_cols={0}))
    story.append(Spacer(1, 6))

    # --- SUBASSEMBLY 05 ---
    story.append(p("3.5 Subassembly 05 — Meyer US4389981A Mixing Plenum, Turbo, EGR &amp; Linear Valve (18 Objects)", st["H2"]))
    s05_rows = [
        ["Meyer_MixingPlenum_Housing", "6061-T6 Machined Alu", "Ø140 mm × 173 mm total H (Z=365..510, X=-205, Y=0)", "Upper-trap mixing chamber receiving air, EGR, and pilot H₂."],
        ["Plenum_PressureReliefValve", "Brass / SS Spring", "Ø24 × 28 mm at top dome (Z=510..538 mm)", "Emergency overpressure vent valve on top of plenum dome."],
        ["Meyer_Plenum_SightCollar", "Clear Polycarbonate", "Ø132 OD × Ø120 ID × 66 mm H (Z=399..465 mm)", "360° visual inspection band revealing internal diffuser cone."],
        ["Meyer_UpperTrap_DiffuserCone", "C36000 Brass", "Ø28→Ø88 mm cone × 38 mm H (Z=424..462 mm)", "US4389981A Claim 7–8 cone deflecting buoyant H₂ downward into airstream."],
        ["Turbo_ChargeAir_Intercooler", "6061-T6 Alu Fin Core", "66 × 170 × 88 mm + 7 fins (X=-365, Z=435)", "Rev 2.0 air-to-air bar-and-plate charge cooler ahead of throttle."],
        ["Turbocharger_Compressor_Assy", "Cast/Machined Alu", "Ø72 mm compressor + duct (X=-465, Y=+125, Z=365)", "Rev 2.0 0.6 bar centrifugal compressor overcoming λ=2.2 lean dilution."],
        ["Turbocharger_Turbine_Hot", "304/316L Exhaust SS", "Ø68 mm turbine wheel/housing + center cartridge", "Exhaust-driven turbine powered by left-bank header collector."],
        ["AirFilter_IntakeCone", "Pleated Cotton / Red Alu", "Ø96→Ø72 mm × 88 mm L (X=-555, Y=+125, Z=365)", "High-flow pleated intake air filter upstream of compressor."],
        ["AirIntake_ThrottleBody", "6061-T6 Alu", "Ø64 × 36 mm neck (X=-305..-269, Z=435)", "Butterfly air throttle controlling boosted air + EGR mass flow."],
        ["Intake_Runners_Alu", "356-T6 Cast/Bent Alu", "4× Ø33 mm OD swept runners to Cyl 1–4 heads", "Equal-length distribution runners from plenum base."],
        ["Meyer_LinearValve_Body", "316L Stainless Steel", "96 × 46 × 48 mm cutaway block at (-72, -120, 455)", "US4389981A Fig. 3 precision flow body with Ø32 mm bore &amp; end caps."],
        ["Vacuum_Shutoff_Solenoid", "12V Sealed Coil", "Ø40 × 46 mm vertical actuator on valve body", "Failsafe normally-closed shutoff tied to vacuum &amp; H₂ leak interlock."],
        ["LinearValve_TaperedPin_Assy", "C36000 Brass", "Ø5→Ø23 mm × 36 mm cone + Ø9×86 mm rod + 2 nuts", "Live-sliding tapered metering pin (#73) &amp; idle-stop knurled locknuts."],
        ["H2_FlameArrestor_Housing", "316L Stainless Steel", "Ø42 hex fittings at X=+10..+78, Y=-120, Z=455", "Pressure housing for main H₂ line flashback arrestor #1."],
        ["H2_FlameArrestor_SinteredBronze", "Sintered Bronze (20 µm)", "Ø35 × 36 mm porous quenching core", "Extinguishes flame propagation before reaching selector or reactor."],
        ["Cooled_EGR_HeatExchanger", "316L Stainless Steel", "Ø60 shell × 200 mm L w/ 14× Ø84 cooling fins (Z=448)", "Cools 15% tapped exhaust gas prior to mixing plenum admission."],
        ["EGR_FlameArrestor_Bronze", "Sintered Bronze", "Ø32 × 36 mm inline at (-276..-240, +135, 448)", "Secondary flame arrestor coaxially isolating EGR cooler from plenum."],
        ["EGR_Return_Tube", "304/316L SS Tube", "Ø24 mm OD swept return pipe (Z=448)", "Routes cooled, arrested EGR gas into plenum side port."],
    ]
    story.append(make_table(["CAD PART NAME", "MATERIAL", "KEY DIMENSIONS / LOCATION", "ENGINEERING FUNCTION"],
                            s05_rows, [1.60 * inch, 1.25 * inch, 2.00 * inch, 2.35 * inch], st, mono_cols={0}))
    story.append(Spacer(1, 6))

    story.append(figure_block(
        os.path.join(SHOT_DIR, "freecad_03_meyer_egr_valve.png"),
        "<b>Figure 3.4</b> — Close-Up of Meyer US4389981A Upper-Trap Mixing Plenum (brass diffuser cone visible inside clear "
        "collar), Cutaway Linear Tapered-Pin Flow Valve, Sintered-Bronze Flame Arrestor #1, and Finned Cooled-EGR Heat Exchanger.",
        st, max_w=CONTENT_W, max_h=3.1 * inch
    ))

    # --- SUBASSEMBLY 06 ---
    story.append(p("3.6 Subassembly 06 — On-Board Any-Water + Al–H₂O Reactor Module (22 Objects)", st["H2"]))
    s06_rows = [
        ["AnyWater_Tank_Shell", "Translucent HDPE/PC", "180 × 240 × 310 mm (X=+465, Y=-205), 14 L net", "Stores tap, rain, brackish, or seawater; includes Ø56 quick-fill neck."],
        ["AnyWater_FillCap", "Anodized 6061-T6", "Ø64 × 18 mm vented cap w/ Viton O-ring", "Prevents slosh spill while maintaining atmospheric tank vent."],
        ["AnyWater_LiquidVolume", "Process Fluid (H₂O)", "162 × 222 × 232 mm (CAD 78% fill display)", "Visual liquid-level indicator in CAD &amp; animation."],
        ["Water_50um_InlineFilter", "Clear PC + 316L Mesh", "Ø48 × 96 mm vertical bowl at (+320, -235, 92)", "Captures sand, silt, algae, and particulates from any raw water source."],
        ["Water_FilterCap_Pump", "12V Diaphragm Pump", "Ø64×92 motor + 42×58×58 head (8+ bar rated)", "ECU-PWM-controlled positive-displacement metering pump for reactor &amp; mist."],
        ["Al_H2O_Reactor_Vessel_316L", "316L SS (ASME SA-240)", "Ø210 OD × 6 mm wall + Ø236 liquid jacket", "6.0 bar operating vessel w/ bottom Al(OH)₃ slurry cone &amp; sight slot."],
        ["AlOH3_Slurry_DrainValve", "C36000 Brass Ball Valve", "Ø32 × 26 mm valve + 52 mm lever at bottom cone", "Manual/service drain for solid Al(OH)₃ recyclable byproduct slurry."],
        ["Reactor_12V_PreHeater", "Anodized Alu / Incoloy", "Ø20×48 mm probe + Ø32 cap (150W, 12V)", "Rev 2.0 thermostatic sump heater eliminating -10 °C cold-start stall."],
        ["Reactor_LiquidCool_Radiator", "6061-T6 Finned Core", "64 × 196 × 230 mm core + 14 fins + hoses (650 W/K)", "Rev 2.0 closed-loop liquid radiator holding reactor steady at ~96 °C."],
        ["Reactor_Cooling_FanShroud", "ABS / 12V Axial Fan", "176 × 180 mm shroud + Ø152 mm 12V fan", "Forces cooling air through reactor radiator core."],
        ["Reactor_SightWindow_Glass", "Borosilicate Glass", "76 × 8 × 204 mm bolted pane (PTFE gasket)", "High-pressure sight window exposing pellet cartridge &amp; H₂ bubbling."],
        ["Al_Pellet_Cartridge_Basket", "316L Perforated + Al", "Ø152 OD × 210 mm basket + 4.5 kg Al pellets", "Quick-lift removable cartridge loaded with activated aluminum pellets."],
        ["Reactor_TopLid_Assy", "316L SS Flange/Dome", "Ø254 flange × 16 mm + 12× M12 bolts + dome", "Bolted pressure closure with Viton/PTFE spiral-wound seal."],
        ["Reactor_PRV_And_Gauge", "Brass / 316L SS", "8.0 bar ASME spring PRV + Ø48 pressure gauge", "Mandatory mechanical overpressure protection &amp; local pressure readout."],
        ["H2_MoistureCondenser_Column", "316L SS Finned Column", "Ø96 × 290 mm + 12× Ø124 cooling fins", "Condenses entrained steam/water vapor out of raw reactor H₂ gas."],
        ["DualSource_H2_SelectorBlock", "6061-T6 Machined Alu", "64 × 72 × 64 mm 3-way L-port manifold", "Selects H₂ feed from On-Board Reactor OR External Tank."],
        ["External_H2_QuickDisconnect", "Anodized Red / SAE J2600", "Ø32 × 48 mm QD nozzle + selector lever", "Accepts regulated feed from an external 350 bar compressed H₂ cylinder."],
        ["H2_DI_Booster_Regulator", "Anodized Alu / 316L", "Ø68 × 96 mm pneumatic/electric booster-reg", "Steps 6 bar reactor H₂ up to 15 bar DI rail (or steps down external tank)."],
        ["H2_15bar_Buffer_Accumulator", "316L SS ASME Vessel", "Ø108 × 295 mm dome buffer + top tee (1.5 L, 15 bar)", "Rev 2.0 transient pressure buffer holding >=4.18 bar on 88 kW step loads."],
        ["Clean_WaterMist_2L_Tank", "Clear Acrylic / PC", "110 × 96 × 175 mm (X=+285, Y=-335, 2.0 L)", "Rev 2.0 isolated pure distilled water-mist reservoir (zero salt/minerals)."],
        ["Clean_WaterMist_Liquid", "Distilled H₂O", "94 × 80 × 128 mm internal condensate level", "Distilled exhaust-condenser water feeding 8 bar DI mist rails."],
        ["Clean_WaterMist_Cap", "Anodized 6061-T6", "Ø44 × 14 mm sealed top cap", "Seals pure water-mist tank against dust or seawater contamination."],
    ]
    story.append(make_table(["CAD PART NAME", "MATERIAL", "KEY DIMENSIONS / LOCATION", "ENGINEERING FUNCTION"],
                            s06_rows, [1.65 * inch, 1.25 * inch, 1.95 * inch, 2.35 * inch], st, mono_cols={0}))
    story.append(Spacer(1, 6))

    story.append(figure_block(
        os.path.join(SHOT_DIR, "freecad_04_al_h2o_reactor.png"),
        "<b>Figure 3.5</b> — Reactor Bay Close-Up showing the 14 L Any-Water Tank, 50 µm Filter &amp; 12V Pump, "
        "Ø210 mm 316L Reactor Vessel with Borosilicate Sight Window &amp; Activated-Al Cartridge, Moisture Condenser, "
        "and Dual-Source 3-Way Selector with Red SAE J2600 Port.",
        st, max_w=CONTENT_W, max_h=3.1 * inch
    ))

    # --- SUBASSEMBLY 07 ---
    story.append(p("3.7 Subassembly 07 — Exhaust Headers, Muffler &amp; Process Piping (3 Compound Parts)", st["H2"]))
    s07_rows = [
        ["Exhaust_Headers_Muffler_SS", "304/316L Stainless", "Ø34 mm OD headers, Ø92×170 muffler, Ø42 tailpipe + Ø24 EGR tap", "Merges all 4 cylinders under sump into rear muffler &amp; feeds EGR exchanger."],
        ["H2_Stainless_SupplyPiping", "316L Seamless Tube", "Ø14–Ø18 mm OD tangent-arc bent tubing w/ Swagelok fittings", "High-purity H₂ lines: Reactor→Condenser→Selector→Booster→Arrestor→Valve→Plenum/DI Rails."],
        ["Water_And_WaterMist_Piping", "Anodized Alu / Braided", "Ø12–Ø14 mm OD tubing crossing bulkhead at Z=290 mm", "Routes filtered water to Reactor dosing inlet and 8 bar Water-Mist DI Rails."],
    ]
    story.append(make_table(["CAD PART NAME", "MATERIAL", "KEY DIMENSIONS / LOCATION", "ENGINEERING FUNCTION"],
                            s07_rows, [1.65 * inch, 1.25 * inch, 2.00 * inch, 2.30 * inch], st, mono_cols={0}))
    story.append(Spacer(1, 6))

    story.append(figure_block(
        os.path.join(SHOT_DIR, "freecad_00_full_ui.png"),
        "<b>Figure 3.6</b> — Master FreeCAD 26.3 Parametric Model Tree &amp; ShowcaseStudio Storyboard Workspace "
        "showing all 7 subassemblies and animated physics tracks.",
        st, max_w=CONTENT_W, max_h=3.0 * inch
    ))
    story.append(Spacer(1, 6))
    story.append(figure_block(
        os.path.join(SHOT_DIR, "freecad_05_exploded_parts.png"),
        f"<b>Figure 3.7</b> — Exploded 3D Separation View (<font face='DVM'>H2_ICE_WaterReactor_Exploded.FCStd</font>): "
        f"all <b>{sep_cat['total_separated_parts']} individually separated components</b> exported cleanly into "
        "<font face='DVM'>step_parts_individual/</font> (full itemized list with CAD thumbnails &amp; specifications in <b>Appendix A</b>).",
        st, max_w=CONTENT_W, max_h=3.4 * inch
    ))

    story.append(p("3.8 Flow Path Integrity Audit &amp; Custom FluidPipeStudio FreeCAD Addon", st["H2"]))
    story.append(p(
        "A point-by-point B-Rep fluid-continuity audit using the custom-built <b>FluidPipeStudio</b> FreeCAD 26.3 Workbench "
        "(<font face='DVM'>%APPDATA%\\FreeCAD\\Mod\\FluidPipeStudio</font>) verified <b>0 FAILs across all 19 pipe segments</b> "
        "(0 mid-span wall clashes, 0 open air gaps, 0 kinked bends &lt; 1.15×OD, and 0 unsealed firewall crossings): "
        "(1) routed the 15 bar H₂ booster line cleanly above the <font face='DVM'>H2_15bar_Buffer_Accumulator</font> dome into a machined "
        "3-port top tee block and coaxially into the Flame Arrestor collar; (2) elevated the Meyer pilot H₂ line above the brass diffuser cone "
        "into the upper-trap dome and aligned the DI riser directly out of <font face='DVM'>Meyer_LinearValve_Body</font>; "
        "(3) cleared the <font face='DVM'>H2_MoistureCondenser_Column</font> fins, pump motor body, and SAE J2600 QD nozzle; "
        "(4) added a flush Cyl #1 cutaway intake port flange collar and concentric EGR arrestor; and (5) sealed all three bulkhead crossings "
        "with neoprene grommets. The installed <b>FluidPipeStudio</b> addon provides three integrated tools:",
        st["Body"]
    ))
    story.append(bullet("<b>Parametric Port-Mate &amp; Tee-Branch Router (<font face='DVM'>port_router.py</font>):</b> Attaches local fluid ports to parts and auto-recomputes orthogonal tangent-arc pipes, compression glands, and multi-branch tee manifolds whenever vessels or rails move.", st))
    story.append(bullet("<b>B-Rep Fluid-Path Continuity &amp; Clash Auditor (<font face='DVM'>flow_auditor.py</font>):</b> Inspects OpenCASCADE toroidal/cylindrical faces and end caps to flag air gaps, mid-span wall clashes, tight bend radii, and unsealed bulkheads, with optional 3D viewport markers.", st))
    story.append(bullet("<b>Pure-Headless Coin3D BOM Thumbnailer (<font face='DVM'>bom_thumbnailer.py</font> + <font face='DVM'>fluidpipe.bat</font>):</b> Renders anti-aliased orthographic PNG thumbnails plus JSON, CSV, and HTML visual BOM catalogs directly from <font face='DVM'>freecadcmd.exe</font> via <font face='DVM'>SoOffscreenRenderer</font> with no GUI window.", st))

    # =======================================================================
    # CHAPTER 4: MANUFACTURING, MACHINING & PRESSURE-VESSEL STANDARDS
    # =======================================================================
    story.append(PageBreak())
    story.extend(chapter_banner("CHAPTER 4", "Manufacturing, Machining Tolerances &amp; Pressure-Vessel Standards", st))

    story.append(p("4.1 Hydrogen Material Compatibility (Embrittlement Prevention)", st["H2"]))
    story.append(p(
        "Atomic hydrogen can diffuse into high-strength carbon steels and untempered martensitic alloys, causing delayed "
        "hydrogen embrittlement cracking. All wetted hydrogen components in this powertrain strictly follow <b>NASA/ISO 11114-4</b> "
        "material selection rules:", st["Body"]
    ))
    story.append(bullet("<b>Pressurized H₂ Vessels, Rails &amp; Tubing:</b> Solution-annealed <b>316L austenitic stainless steel</b> (high nickel content ≥10–14% resists H₂ embrittlement) with orbital TIG welds or double-ferrule compression fittings.", st))
    story.append(bullet("<b>Machined Flow Bodies &amp; Intake Plenum:</b> <b>6061-T6</b> or <b>356-T6 aluminum</b> (FCC lattice immune to H₂ embrittlement) and <b>C36000 free-machining brass</b> (tapered valve pin &amp; diffuser cone).", st))
    story.append(bullet("<b>Elastomers &amp; Dynamic Seals:</b> Fluorocarbon (<b>Viton FKM</b>) or PTFE/EPDM O-rings for H₂ and water-mist service; avoid natural rubber on pressurized H₂ seals.", st))

    story.append(p("4.2 Precision Engine Machining &amp; Tolerance Schedule", st["H2"]))
    mach_rows = [
        ["Cylinder Bores (4×)", "Ø85.500 +0.015 / -0.000 mm", "Nikasil electroplated / plateau-honed Ra 0.25–0.40 µm (45° crosshatch)", "Cylindricity ≤ 0.008 mm; deck flatness ≤ 0.03 mm."],
        ["Forged Pistons (4×)", "Ø85.430 ±0.010 mm (skirt)", "4032-T6 low-expansion alloy w/ thermal barrier crown coat", "Piston-to-wall clearance: 0.065–0.080 mm."],
        ["Crankshaft Journals", "Mains Ø44.000 -0.015/-0.030\nPins Ø40.000 -0.015/-0.030", "4340 forged steel, induction-hardened 52–56 HRC, micro-polished Ra ≤ 0.15 µm", "Dynamic balance to ISO 1940 G2.5 w/ flywheel &amp; pulley."],
        ["Con-Rod Big / Small End", "Big Ø40.045 H6 / Small Ø21.015 H6", "4340 H-beam forged, shot-peened, weight-matched ±1.5 g", "Center-to-center: 136.00 ±0.05 mm."],
        ["Meyer Tapered Pin &amp; Seat", "Concentricity ≤ 0.015 mm", "C36000 brass pin (Ø5.0→Ø23.0 mm over 36 mm) in 316L honed bore", "Polished seat Ra 0.2 µm; viton stem lip seal."],
        ["Valve Guides &amp; Seats", "Stem clearance 0.03–0.05 mm", "Phosphor-bronze guides; beryllium-copper or sintered hard seats", "3-angle valve job (30°/45°/60°) for dry H₂ durability."],
    ]
    story.append(make_table(["COMPONENT", "TARGET DIMENSION / TOLERANCE", "MATERIAL &amp; SURFACE FINISH", "CRITICAL QC REQUIREMENT"],
                            mach_rows, [1.45 * inch, 1.85 * inch, 2.05 * inch, 1.85 * inch], st, mono_cols={1}))
    story.append(Spacer(1, 8))

    story.append(p("4.3 Al–H₂O Reactor Pressure Vessel Fabrication &amp; Testing (ASME BPVC Sec. VIII)", st["H2"]))
    story.append(p(
        "Although nominal reactor pressure is <b>6.0 bar (87 psi)</b> and the ASME relief valve is set at <b>8.0 bar (116 psi)</b>, "
        "the Ø210 mm × 6.0 mm wall 316L vessel must be fabricated to <b>ASME Boiler &amp; Pressure Vessel Code Section VIII, Division 1</b> "
        "standards with a minimum 4:1 design safety factor (burst &gt; 32 bar):", st["Body"]
    ))
    story.append(bullet("<b>Shell &amp; Flange Welding:</b> Full-penetration 316L TIG welds using ER316L filler with 100% argon back-purge to prevent internal sugar-oxidation corrosion sites.", st))
    story.append(bullet("<b>Borosilicate Sight Window:</b> Tempered borosilicate glass pane (76 × 204 × 8 mm) recessed in a CNC-machined 316L bezel with dual PTFE/Viton cushion gaskets and uniform 10-bolt torque.", st))
    story.append(bullet("<b>Mandatory Hydrostatic Proof Test:</b> Prior to first assembly with aluminum or hydrogen, fill the completed vessel and condenser completely with water (zero air pockets) and hydrostatically pressurize to <b>1.5 × MAWP = 12.0 bar (174 psi)</b> for 30 minutes. Zero weeping, permanent deformation, or pressure decay is permitted.", st))
    story.append(bullet("<b>Flame Arrestors:</b> Both inline arrestors use <b>20 µm nominal pore-size sintered bronze</b> elements (≤ 0.1 mm effective channel diameter—well below hydrogen's 0.64 mm quenching distance) brazed/retained inside 316L housings.", st))

    story.append(p("4.4 Activated Aluminum Alloy Pellet Specification", st["H2"]))
    story.append(p(
        "Pure aluminum rapidly forms a passivating Al₂O₃ oxide skin in water that halts the reaction. For controlled on-demand "
        "H₂ generation with neutral tap/rain/seawater, industrial <b>activated aluminum pellets</b> (typically Al alloyed with "
        "small controlled fractions of Ga–In–Sn or Bi–Sn eutectic grain-boundary activators, ~1–3 wt%, cast into Ø12–23 mm pellets) "
        "are loaded into the perforated 316L cartridge basket (4.5 kg net charge). Water dosing rate from the 12V metering pump "
        "governs the H₂ generation rate directly—stopping water flow and venting excess steam to the condenser halts reaction.",
        st["Body"]
    ))

    # =======================================================================
    # CHAPTER 5: STEP-BY-STEP MECHANICAL ASSEMBLY SEQUENCE
    # =======================================================================
    story.append(PageBreak())
    story.extend(chapter_banner("CHAPTER 5", "Step-by-Step Mechanical Assembly &amp; Inspection Sequence", st))

    story.append(p(
        "Follow Stages 1 through 7 in strict numerical order. Clean all machined bores with lint-free wipes and isopropyl alcohol "
        "before assembly. Use calibrated torque wrenches and verify every clearance listed in Table 5.1.", st["Body"]
    ))

    stages = [
        ("Stage 1 — Subframe &amp; Thermal Bulkhead Installation (Subassembly 01)", [
            "Level the welded 50×50 mm steel subframe on a flat shop floor using the 6 elastomer isolation feet (<font face='DVM'>Subframe_RubberFeet</font>).",
            "Bolt down the steel engine drip pan (<font face='DVM'>Subframe_EngineDeck</font>) and 316L stainless reactor containment deck (<font face='DVM'>Subframe_ReactorDeck</font>).",
            "Install the 4 steel mounting pedestals and neoprene engine mounts at X = -335 / -65 mm, Y = ±125 mm.",
            "Mount the 8 mm 316L <font face='DVM'>Thermal_Safety_Bulkhead</font> at X = +112 mm; press high-temp silicone/Viton grommets into the Ø44 mm H₂ and Ø32 mm water-mist pass-through ports.",
        ]),
        ("Stage 2 — Crankcase, Rotating Assembly &amp; Piston/Rod Build (Subassemblies 02 &amp; 03)", [
            "Clean the split <font face='DVM'>Crankcase_CastAlu</font> halves and check main bearing saddle alignment (bore Ø48.00 mm w/ 2.0 mm tri-metal shells → Ø44.00 mm journal).",
            "Install the 4340 forged crankshaft (<font face='DVM'>Crankshaft_ForgedSteel</font>) with assembly lube; verify crank end-play of <b>0.08–0.14 mm</b> and main oil clearance of <b>0.035–0.055 mm</b>.",
            "Install the 4 forged connecting rods (<font face='DVM'>ConRod_Cyl1..4</font>) onto crank pins with Plastigage verification (<b>0.035–0.050 mm</b> rod clearance); torque rod cap bolts to <b>48 N·m + 60° angle</b>.",
            "Seal crankcase halves with anaerobic flange sealant, torque perimeter M8/M10 studs evenly from center outward to <b>32 N·m / 45 N·m</b>, and bolt on <font face='DVM'>OilSump_FinnedAlu</font> (<b>18 N·m</b>).",
            "Fit piston rings onto the 4 forged pistons with staggered 120° ring gaps (top gap <b>0.35 mm</b>, second gap <b>0.45 mm</b>); secure wrist pins with dual circlips. Slide <font face='DVM'>Cyl1..4</font> finned barrels over compressed rings onto crankcase studs.",
            "Mount <font face='DVM'>Flywheel_ToothedIron</font> to rear flange (<b>85 N·m</b> + Loctite 243; dial-indicator runout ≤ 0.05 mm) and <font face='DVM'>Front_CrankPulley</font> (<b>95 N·m</b>). Lower engine onto the 4 subframe mounts.",
        ]),
        ("Stage 3 — Cylinder Heads, Valvetrain &amp; Dual Direct Injectors (Subassembly 04)", [
            "Place multi-layer steel (MLS) head gaskets over cylinder decks and seat <font face='DVM'>CylinderHead_Right</font> and <font face='DVM'>CylinderHead_Left</font>.",
            "Torque cylinder head nuts in 3 cross-pattern passes (20 → 40 → <b>58 N·m</b>). Set cold valve lash: Intake <b>0.15 mm</b>, Exhaust <b>0.20 mm</b>.",
            "Install cold-range spark plugs (<font face='DVM'>ColdRange_SparkPlugs</font>, torque <b>22 N·m</b>) and push on <font face='DVM'>CoilOnPlug_Packs</font>.",
            "Install Viton/PTFE combustion tip seals on all 4 <font face='DVM'>Direct_H2_Injectors_316L</font> and 4 <font face='DVM'>Direct_WaterMist_Injectors</font>; seat into head bosses and bolt down the <font face='DVM'>H2_DI_FuelRails_316L</font> and <font face='DVM'>WaterMist_DI_Rails</font> (<b>24 N·m</b>).",
        ]),
        ("Stage 4 — Meyer US4389981A Mixing Plenum, EGR &amp; Linear Valve (Subassembly 05)", [
            "Assemble <font face='DVM'>Meyer_UpperTrap_DiffuserCone</font> inside <font face='DVM'>Meyer_Plenum_SightCollar</font> with upper/lower Viton O-rings between the aluminum plenum base and dome.",
            "Install <font face='DVM'>Plenum_PressureReliefValve</font> on top dome, <font face='DVM'>AirIntake_ThrottleBody</font> + <font face='DVM'>AirFilter_IntakeCone</font> on front snout, and bolt the 4 swept <font face='DVM'>Intake_Runners_Alu</font> to cylinder head intake ports.",
            "Assemble <font face='DVM'>LinearValve_TaperedPin_Assy</font> inside <font face='DVM'>Meyer_LinearValve_Body</font>, attach <font face='DVM'>Vacuum_Shutoff_Solenoid</font>, and couple upstream to <font face='DVM'>H2_FlameArrestor_Housing</font> (w/ sintered-bronze core #1).",
            "Mount <font face='DVM'>Cooled_EGR_HeatExchanger</font> on +Y upper brackets and connect <font face='DVM'>EGR_FlameArrestor_Bronze</font> + <font face='DVM'>EGR_Return_Tube</font> into the mixing plenum.",
        ]),
        ("Stage 5 — Reactor Module, Condenser &amp; Dual-Source Manifold (Subassembly 06)", [
            "Bolt the <font face='DVM'>AnyWater_Tank_Shell</font>, <font face='DVM'>Water_50um_InlineFilter</font>, and 12V diaphragm metering pump onto the 316L reactor deck.",
            "Anchor the hydro-tested <font face='DVM'>Al_H2O_Reactor_Vessel_316L</font>, install the <font face='DVM'>AlOH3_Slurry_DrainValve</font> with PTFE tape, and torque the <font face='DVM'>Reactor_SightWindow_Glass</font> bezel uniformly to <b>14 N·m</b>.",
            "Insert the empty <font face='DVM'>Al_Pellet_Cartridge_Basket</font> for dry fit-check, seat the spiral-wound PTFE flange gasket, and torque the 12× M12 lid bolts in star sequence to <b>45 N·m</b>. Fit the calibrated <b>8.0 bar ASME PRV</b> and pressure gauge.",
            "Mount <font face='DVM'>H2_MoistureCondenser_Column</font>, <font face='DVM'>DualSource_H2_SelectorBlock</font> (with red SAE J2600 port), and <font face='DVM'>H2_DI_Booster_Regulator</font>.",
        ]),
        ("Stage 6 — Exhaust Headers &amp; Final Fluid Piping (Subassembly 07)", [
            "Bolt the stainless exhaust headers (<font face='DVM'>Exhaust_Headers_Muffler_SS</font>) to cylinder head exhaust ports with copper/graphite gaskets (<b>25 N·m</b>) and route the EGR takeoff line to the finned heat exchanger.",
            "Bend and fit all 316L <font face='DVM'>H2_Stainless_SupplyPiping</font> lines through the bulkhead grommet using double-ferrule stainless compression fittings (tighten 1-1/4 turns past finger-tight per Swagelok spec).",
            "Connect all <font face='DVM'>Water_And_WaterMist_Piping</font> lines from the metering pump to both the reactor dosing inlet and the left/right 8 bar water-mist rails.",
        ]),
        ("Stage 7 — Mandatory Pre-Commissioning Leak &amp; Interlock Audit", [
            "<b>Nitrogen Pressure-Decay Test:</b> With an empty reactor basket, pressurize the entire H₂ circuit from Reactor to DI Rails with dry nitrogen (N₂) to <b>7.5 bar</b> (reactor side) and <b>16.5 bar</b> (DI rail side). Isolate supply and monitor for 30 minutes; maximum allowable pressure drop is <b>≤ 0.05 bar</b>. Snoop all joints with leak-detection fluid.",
            "<b>Safety Interlock Bench Test:</b> Power the ECU (12V DC), verify catalytic H₂ leak sensors trigger instant closure of the <font face='DVM'>Vacuum_Shutoff_Solenoid</font> and water pump cutoff within &lt; 200 ms.",
        ]),
    ]

    for title, bullets in stages:
        items = [p(title, st["H2"])]
        for b in bullets:
            items.append(bullet(b, st))
        items.append(Spacer(1, 3))
        story.append(KeepTogether(items))

    story.append(p("5.1 Master Assembly Clearance &amp; Torque Quick-Reference", st["H3"]))
    tq_rows = [
        ["Crankshaft Main Bearings", "0.035–0.055 mm oil", "Crankcase M10 Studs: 45 N·m", "Plastigage + free hand spin"],
        ["Connecting Rod Big End", "0.035–0.050 mm oil", "Con-Rod Cap Bolts: 48 N·m + 60°", "Check side play 0.15–0.30 mm"],
        ["Piston Rings (Ø85.5 Bore)", "Top 0.35 / 2nd 0.45 mm", "Cylinder Head Nuts: 58 N·m (3-step)", "Stagger gaps 120° apart"],
        ["Valve Lash (Cold)", "Int 0.15 / Exh 0.20 mm", "Rocker Locknuts: 22 N·m", "Set at TDC compression per cyl"],
        ["Flywheel / Crank Pulley", "Runout ≤ 0.05 mm", "FW: 85 N·m | Pulley: 95 N·m", "Medium-strength threadlocker"],
        ["Reactor Top Flange (12× M12)", "Flatness ≤ 0.10 mm", "Star pattern: 45 N·m", "New PTFE spiral gasket each open"],
        ["Sight Window Bezel (10× M6)", "Uniform compression", "Cross pattern: 14 N·m", "Dual PTFE/Viton cushion pads"],
    ]
    story.append(make_table(["SUBSYSTEM / JOINT", "TARGET CLEARANCE", "TORQUE SPECIFICATION", "VERIFICATION METHOD"],
                            tq_rows, [1.65 * inch, 1.55 * inch, 2.05 * inch, 1.95 * inch], st))

    # =======================================================================
    # CHAPTER 6: CONTROLS, OPERATIONS & MAINTENANCE MANUAL
    # =======================================================================
    story.append(PageBreak())
    story.extend(chapter_banner("CHAPTER 6", "Controls, ECU Timing, Operations &amp; Maintenance Manual", st))

    story.append(p("6.1 ECU Control Architecture &amp; Closed-Loop Maps", st["H2"]))
    story.append(p(
        "The Electronic Control Unit (ECU) coordinates four real-time loops using a 36-1 crank trigger wheel, cam phase sensor, "
        "wideband exhaust O₂ sensor, manifold pressure/temperature (MAP/MAT), and H₂ rail pressure transducer:", st["Body"]
    ))
    story.append(bullet("<b>Post-IVC Direct H₂ Injection Map:</b> Start of Injection (SOI) begins at <b>225° CAD</b> (10° after Intake Valve Closure) at 15.0 bar rail pressure. Pulse width scales linearly with torque demand while holding wideband equivalence ratio <b>λ = 2.0–2.4</b> (nominal 2.2) to keep peak combustion temperature below the thermal NOₓ threshold.", st))
    story.append(bullet("<b>Direct Water-Mist Map (CA2067735A1):</b> At loads above 30%, the 8.0 bar water-mist injectors pulse between <b>285°–345° CAD</b>, dosing <b>20% water mass relative to injected H₂</b> (e.g., 0.24 kg H₂O/hr at 15 kW cruise). Zero water mist is injected below 15% load or coolant temp &lt; 50 °C to prevent oil dilution.", st))
    story.append(bullet("<b>Cooled EGR &amp; Meyer Tapered-Pin Valve Trim:</b> At mid-load cruise, up to <b>15% cooled EGR</b> is admitted into the mixing plenum; the Meyer linear tapered-pin valve meters supplemental H₂ trim/idle stability and snaps shut instantaneously via the vacuum solenoid on overrun or fault.", st))
    story.append(bullet("<b>Reactor Water-Dosing PID Loop:</b> The 12V diaphragm pump PWM duty cycle regulates reactor vessel pressure at <b>6.0 ± 0.3 bar</b> by metering filtered water onto the activated Al pellets only as H₂ is consumed.", st))

    story.append(p("6.2 Standard Operating Procedures (SOPs)", st["H2"]))
    story.append(p("<b>A. Pre-Start Checklist (Perform Before Every Run):</b>", st["H3"]))
    story.append(bullet("Verify open-air or forced-exhaust test bay ventilation (≥ 6 air changes/hr) and confirm catalytic H₂ leak monitors show 0 ppm.", st))
    story.append(bullet("Check engine crankcase oil level (15W-50 synthetic ashless H₂-ICE oil) and verify 50 µm water filter bowl is clear of sediment.", st))
    story.append(bullet("Fill the 14 L <font face='DVM'>AnyWater_Tank_Shell</font> with filtered tap, rain, brackish, or seawater; confirm <font face='DVM'>AlOH3_Slurry_DrainValve</font> is closed.", st))
    story.append(bullet("Confirm fuel source position on <font face='DVM'>DualSource_H2_SelectorBlock</font>: <i>ON-BOARD REACTOR</i> or <i>EXTERNAL 350-BAR TANK</i>.", st))

    story.append(p("<b>B. Cartridge Loading &amp; Reactor Startup:</b>", st["H3"]))
    story.append(bullet("Ensure reactor pressure gauge reads <b>0.0 bar</b>. Unbolt the 12× M12 lid bolts, lift <font face='DVM'>Reactor_TopLid_Assy</font>, and drop in a fresh <b>4.5 kg activated-Al pellet cartridge</b>.", st))
    story.append(bullet("Inspect the PTFE/Viton flange seal, replace the lid, and star-torque bolts to <b>45 N·m</b>.", st))
    story.append(bullet("Power on ECU &amp; interlocks. Command <i>REACTOR PRIME</i>: the 12V metering pump injects an initial 0.25 L water charge. Observe H₂ bubble evolution through <font face='DVM'>Reactor_SightWindow_Glass</font> until the reactor pressure stabilizes at <b>6.0 bar</b> (typically 15–30 seconds).", st))
    story.append(bullet("Energize the <font face='DVM'>H2_DI_Booster_Regulator</font> to charge the 316L DI fuel rails to <b>15.0 bar</b>, crank starter on flywheel ring gear, and allow 90-second warm-up at 1,100 RPM idle.", st))

    story.append(p("<b>C. Normal Shutdown, Depressurization &amp; Al(OH)₃ Recycling:</b>", st["H3"]))
    story.append(bullet("Drop engine load to idle; ECU stops the reactor water metering pump first so residual H₂ in the reactor is consumed down to ~1.5 bar.", st))
    story.append(bullet("Command <i>SHUTDOWN</i>: ECU closes the <font face='DVM'>Vacuum_Shutoff_Solenoid</font>, disables DI injectors and coils, and vents residual line pressure safely to the outdoor purge stack.", st))
    story.append(bullet("Once reactor vessel cools below 45 °C and reads 0.0 bar, open <font face='DVM'>AlOH3_Slurry_DrainValve</font> into a collection drum to recover the white <b>Al(OH)₃ slurry</b> for closed-loop aluminum smelting/recycling, and flush the basket with clean water.", st))

    story.append(p("6.3 Preventive Maintenance Schedule &amp; Troubleshooting Matrix", st["H2"]))
    maint_rows = [
        ["Every Run / Cartridge Swap", "Drain Al(OH)₃ slurry; rinse perforated basket; inspect 50 µm water filter bowl; verify 0 ppm H₂ leak check."],
        ["Every 25 Operating Hours", "Check oil condition (inspect for water emulsification from mist); inspect spark plug electrodes; drain condenser moisture trap."],
        ["Every 100 Operating Hours", "Clean sintered-bronze Flame Arrestors #1 &amp; #2 ultrasonically in isopropyl alcohol; verify cold valve lash (0.15 / 0.20 mm)."],
        ["Every 250 Operating Hours", "Change H₂-ICE synthetic oil &amp; filter; clean Cooled EGR finned tubes; calibrate 8.0 bar ASME PRV &amp; wideband O₂ sensor."],
    ]
    story.append(make_table(["INTERVAL", "REQUIRED MAINTENANCE ACTION"], maint_rows, [1.80 * inch, 5.40 * inch], st))
    story.append(Spacer(1, 8))

    trb_rows = [
        ["Reactor pressure fails to reach 6.0 bar", "Clogged 50 µm water filter, passivated Al pellets, or open slurry drain valve", "Clean filter bowl; verify pump prime; confirm drain valve closed; swap fresh Al cartridge."],
        ["Reactor pressure climbs above 7.2 bar", "Excessive water dosing or downstream H₂ blockage", "ECU cuts pump PWM; check condenser &amp; arrestor #1 for ice/moisture plug; verify 8 bar PRV."],
        ["Intake backfire or rough idle", "Plugged DI injector, incorrect spark heat range, or air leak in plenum", "Check post-IVC timing (225° CAD); verify cold-range plugs; inspect plenum sight-collar O-rings."],
        ["Engine shuts down immediately (Fault)", "Catalytic H₂ sensor trip (&gt; 25% LEL) or vacuum solenoid loss", "Do NOT restart; ventilate area, nitrogen-purge, and snoop-test all 316L compression joints."],
    ]
    story.append(make_table(["SYMPTOM", "PROBABLE ROOT CAUSE", "CORRECTIVE ENGINEERING ACTION"],
                            trb_rows, [1.80 * inch, 2.35 * inch, 3.05 * inch], st))

    # =======================================================================
    # CHAPTER 7: DYNAMIC STRESS TEST, ENGINE BENCHMARK & PROS / CONS
    # =======================================================================
    story.append(PageBreak())
    story.extend(chapter_banner("CHAPTER 7", "Stress-Test Simulation, Engine Benchmark &amp; Pros / Cons", st))

    story.append(p("7.1 Coupled Dynamic Stress-Test Simulation &amp; Real-World Failure Modes", st["H2"]))
    story.append(p(
        "To uncover operational bottlenecks before hardware fabrication, a coupled thermo-fluid and reaction-kinetics "
        "simulation (<font face='DVM'>simulate_h2_ice_stress_test.py</font>) was executed across four severe real-world "
        "operating regimes using the exact reactor geometry (7.5 L gas headspace, 4.5 kg Al cartridge, 14 L water tank) "
        "and engine consumption parameters.", st["Body"]
    ))

    story.append(figure_block(
        os.path.join(FIG_DIR, "fig_stress_test_sim.png"),
        "<b>Figure 7.1</b> — Coupled Dynamic Stress-Test Results: (A) Passive Fins vs. Liquid-Cooled Jacket at 15 kW; "
        "(B) 15→65 kW Step-Load Sag &amp; Post-Dump Oscillation; (C) -10 °C Cold-Start Starvation; (D) Cartridge Depletion, "
        "Al(OH)₃ Slurry &amp; Seawater NaCl Accumulation.",
        st, max_w=CONTENT_W, max_h=4.35 * inch
    ))

    sim_rows = [
        ["1. Reactor Thermal Runaway\n(15 kW Cruise)", "Rev 1.0 passive fins (42 W/K) boil at 161.9 °C in &lt;1 min due to 45.5 kW Al–H₂O heat.", "<b>REV 2.0 IMPLEMENTED:</b> 316L liquid-cooled jacket + radiator (650 W/K) holds steady <b>95.5–97.3 °C</b>."],
        ["2. Transient Step-Load Sag\n(15→88 kW Sprint)", "Rev 1.0 drops to 2.17 bar (below 2.2 bar booster floor) at 65 kW step load.", "<b>REV 2.0 IMPLEMENTED:</b> 15 bar H₂ buffer accumulator holds min pressure at <b>4.18 bar</b> even at 88 kW."],
        ["3. Cold-Weather Start\n(-10 °C Ambient)", "Rev 1.0 sub-zero kinetics stall at 1.03 bar for 175 s (~2.9 min).", "<b>REV 2.0 IMPLEMENTED:</b> 12V 150W reactor sump pre-heater achieves <b>0 s cold-start delay</b>."],
        ["4. Seawater / Brackish Feed\n(35,000 ppm NaCl)", "Rev 1.0 50 µm filter passes NaCl into 8 bar cylinder water-mist injectors (4.82 g salt).", "<b>REV 2.0 IMPLEMENTED:</b> Exhaust condenser + isolated 2 L distilled tank cuts mist salt to <b>0.0 g</b> &amp; saves <b>3.77 L</b>/cartridge."],
        ["5. Specific Power vs. Diesel\n(65 kW NA vs 85 kW)", "Ultra-lean λ = 2.2 naturally-aspirated air dilution caps Rev 1.0 at 65 kW / 142 N·m.", "<b>REV 2.0 IMPLEMENTED:</b> Compact 0.6 bar turbocharger + intercooler raises output to <b>88.0 kW / 205 N·m</b>."],
    ]
    story.append(make_table(["STRESS SCENARIO", "SIMULATED REAL-WORLD PROBLEM", "REQUIRED ENGINEERING MITIGATION"],
                            sim_rows, [1.55 * inch, 2.85 * inch, 2.80 * inch], st))
    story.append(Spacer(1, 8))

    story.append(p("7.2 Benchmark Comparison vs. Equivalent 1.6 L Automotive Engines", st["H2"]))
    story.append(p(
        "Table 7.2 compares our 1.6 L Direct-Injection H₂-ICE (both in On-Board Al–H₂O Reactor mode and External 350 bar "
        "Tank mode) directly against production 1.6 L Common-Rail Turbo-Diesel (CRDi/TDI) and 1.6 L Naturally-Aspirated "
        "Gasoline automotive engines.", st["Body"]
    ))

    bench_rows = [
        ["Peak Power / Torque", "85 kW / 250 N·m", "85 kW / 155 N·m", "65 kW / 142 N·m", "65 kW / 142 N·m"],
        ["Peak Brake Thermal Eff.", "40–42%", "33–36%", "~39% (λ=2.2 + Mist)", "~39% (λ=2.2 + Mist)"],
        ["Tailpipe CO₂ / Soot (PM)", "~640 g/kWh / Filter req.", "~740 g/kWh / Low PM", "0 g CO₂ / 0 Soot", "0 g CO₂ / 0 Soot"],
        ["Fuel + Storage Mass\n(for 30 kWh Shaft Work)", "~12.2 kg (6.2 kg Diesel\n+ 6 kg steel tank)", "~13.0 kg (7.0 kg Gas\n+ 6 kg tank)", "~44.3 kg (2.3 kg H₂\n+ 42 kg Type-IV tank)", "~81.9 kg carrying H₂O\n(~39.3 kg w/ local H₂O*)"],
        ["Refuel / Recharge Time", "2–3 min liquid pump", "2–3 min liquid pump", "3–5 min (at H₂ station)", "~5–8 min cartridge swap\n+ slurry drain"],
        ["Fuel Cost / Energy Basis", "Lowest (~$0.14–0.22/kWh)", "Low (~$0.18–0.28/kWh)", "Moderate ($0.35–0.65/kWh)", "High unless Al recycled\n(~13–15 kWh elec/kg Al)"],
        ["Cold-Start (-15 °C)", "Instant (glow plugs)", "Instant", "Instant", "Needs pre-heat / buffer"],
        ["Infrastructure Needed", "Global diesel stations", "Global gas stations", "Scarce 350/700 bar H₂", "Zero H₂ grid (any H₂O\n+ shelf-stable Al)"],
    ]
    story.append(make_table(
        ["METRIC", "1.6 L TURBO DIESEL", "1.6 L GASOLINE", "1.6 L H₂-ICE (350 BAR)", "1.6 L H₂-ICE (Al–H₂O)"],
        bench_rows, [1.55 * inch, 1.35 * inch, 1.35 * inch, 1.45 * inch, 1.50 * inch], st
    ))
    story.append(Spacer(1, 6))

    story.append(figure_block(
        os.path.join(FIG_DIR, "fig_engine_benchmark.png"),
        "<b>Figure 7.2</b> — Quantitative Comparison vs. 1.6 L Diesel and Gasoline Engines: Brake Thermal Efficiency &amp; "
        "Tailpipe CO₂ (Left) and Total Fuel + Storage Mass Required for 30 kWh Mechanical Shaft Work (Right).",
        st, max_w=CONTENT_W, max_h=2.9 * inch
    ))

    story.append(p("7.3 Comprehensive Engineering Pros &amp; Cons", st["H2"]))
    pc_rows = [
        [
            "• <b>Zero Tailpipe CO₂, CO, HC &amp; Soot:</b> Exhaust is clean water vapor, excess air, and ultra-low NOₓ thanks to λ = 2.2 lean burn, 15% cooled EGR, and 8 bar water-mist charge cooling.<br/>"
            "• <b>High Diesel-Class Efficiency (~39% BTE):</b> 12.0:1 compression ratio + unthrottled lean operation beats naturally-aspirated gasoline engines.<br/>"
            "• <b>Backfire-Proof Direct Injection:</b> Post-IVC 15 bar DI keeps hydrogen completely out of the intake manifold.<br/>"
            "• <b>Ambient-Pressure Solid Fuel Storage:</b> Activated Al cartridges have zero boil-off, zero high-pressure tank leak risk, and work with any filtered water source.<br/>"
            "• <b>Dual-Source Flexibility:</b> Red SAE J2600 port enables instant switchover to a standard 350 bar H₂ tank for high-power sprints.<br/>"
            "• <b>Recyclable Byproduct Loop:</b> Al(OH)₃ slurry is non-toxic and infinitely recyclable back into aluminum.",
            "• <b>Heavy Reactor Thermal Rejection:</b> Al–H₂O releases ~45.5 kW of waste heat at 15 kW cruise, requiring liquid cooling rather than passive fins alone.<br/>"
            "• <b>High Mass &amp; Consumption Penalty:</b> Delivering 30 kWh shaft work takes ~21.3 kg Al + 42.6 L H₂O (~82 kg w/ hardware) vs. ~12.2 kg for Diesel.<br/>"
            "• <b>Frequent Cartridge &amp; Slurry Service:</b> A 4.5 kg cartridge lasts ~25 min at 15 kW (~6 min at 65 kW) and generates ~13 kg of wet Al(OH)₃ slurry to drain.<br/>"
            "• <b>Lower Specific Power vs. 1.6 L Turbo-Diesel:</b> 65 kW / 142 N·m vs. 85 kW / 250 N·m due to ultra-lean λ = 2.2 air dilution and natural aspiration.<br/>"
            "• <b>Cold-Weather &amp; Raw-Water Sensitivity:</b> Sluggish &lt;0 °C reactor start; seawater cannot be fed to the 8 bar cylinder water-mist injectors.<br/>"
            "• <b>Round-Trip Smelting Cost:</b> Re-smelting Al(OH)₃ consumes ~13–15 kWh electricity per ~1.41 kWh shaft work (~10% grid-to-shaft efficiency)."
        ]
    ]
    story.append(make_table(
        ["ADVANTAGES (PROS)", "LIMITATIONS &amp; TRADEOFFS (CONS)"],
        pc_rows, [3.60 * inch, 3.60 * inch], st
    ))
    story.append(Spacer(1, 6))
    story.append(callout(
        "RECOMMENDED REAL-WORLD USE CASES",
        "Because Diesel wins overwhelmingly on long-haul road weight and fuel cost, this powertrain is best suited for "
        "<b>zero-emission remote/off-grid generators, emergency disaster-relief power, maritime/expedition craft with "
        "abundant local water, and dual-fuel H₂ research platforms</b> where shelf-stable, non-pressurized fuel logistics "
        "and zero carbon emissions outweigh fuel-mass and smelting-cost penalties.",
        "info", st
    ))

    # =======================================================================
    # CHAPTER 8: VEHICLE INTEGRATION — TOYOTA LAND CRUISER 79 PICKUP & ACTION PLAN
    # =======================================================================
    story.append(PageBreak())
    story.extend(chapter_banner("CHAPTER 8", "Vehicle Integration: Toyota Land Cruiser 79 Pickup &amp; Roadmap", st))

    story.append(p("8.1 Why a Toyota Land Cruiser 79 Pickup Works as a Prototype Testbed", st["H2"]))
    story.append(p(
        "A classic <b>Toyota Land Cruiser 79-Series (J70) Single-Cab 4×4 Pickup</b> (~2,150 kg curb mass, <b>~2,420 kg test mass</b> "
        "with drivetrain + bed reactor skid) is an ideal rolling test mule for proving this engine outside a test stand because "
        "of its heavy steel ladder-frame chassis, manual transmission/transfer case (<b>R151F 5-speed + BF1B 2.488:1 4-Low</b>), "
        "and <b>~2.4 m open steel rear cargo bed</b>:",
        st["Body"]
    ))
    lc_fit_rows = [
        ["Front Engine Bay\n(Between Frame Rails)", "Remove stationary test-stand subframe (~95 kg savings); mount only the <b>1.6 L Flat-4 Boxer (410 × 714 × 538 mm, ~115 kg)</b> on custom weld-in steel frame-rail cross-cradles above the LC79 rails (~860 mm outer width) so cylinder heads &amp; coil packs clear steering shafts.",
         "Mate engine rear flywheel flange to factory <b>Toyota R151F 5-speed bellhousing</b> via a CNC 22 mm 7075-T6 adapter plate, stepped pilot bushing hub, and 240 mm sprung organic clutch; upgrade axle differentials from 4.30:1 to <b>4.88:1</b> to match higher 4,800 RPM powerband."],
        ["Rear Open Pickup Bed\n(Front-of-Bed Skid)", "Bolt <b>Thermal_Safety_Bulkhead</b> + entire <b>Al–H₂O Reactor Module (567 × 680 × 430 mm)</b> directly behind the cab against the bed headboard in open exterior airflow.",
         "Keeps H₂ pressure vessels &amp; 45.5 kW reaction heat completely outside the cab, gives the 650 W/K reactor radiator full ram-air flow, makes waist-high cartridge swaps &amp; Al(OH)₃ draining trivial, and leaves <b>~1.8 m of open bed</b> free."],
        ["Frame-Rail Fluid Conduit\n&amp; Dual-Source Option", "Route 316L double-ferrule 15 bar H₂ feed and 8 bar clean water-mist tubing inside a protective C-channel along the passenger ladder rail.",
         "Plug an optional bed rack with <b>2× 5 kg 350-bar Type-IV compressed H₂ tanks</b> into the red SAE J2600 port for highway trials while keeping the Al–H₂O reactor ready for off-grid water operation."],
    ]
    story.append(make_table(["VEHICLE ZONE", "PACKAGING &amp; MOUNTING SOLUTION", "ENGINEERING ADAPTATION"],
                            lc_fit_rows, [1.45 * inch, 2.85 * inch, 2.90 * inch], st))
    story.append(Spacer(1, 8))

    story.append(figure_block(
        os.path.join(FIG_DIR, "fig_landcruiser_swap.png"),
        "<b>Figure 8.1</b> — Simulated Toyota Land Cruiser 79 Pickup (2,420 kg) Swap Performance (<font face='DVM'>simulate_landcruiser_swap.py</font>): "
        "(A) Engine Bay + Open-Bed Split; (B) 0–100 km/h Acceleration vs. Stock 1HZ 4.2L Diesel; (C) Steady-Speed Cruise Power &amp; Range per 4.5 kg Al Cartridge; "
        "(D) Steep Gradeability (1st High vs. 4-Low 2.488:1).",
        st, max_w=CONTENT_W, max_h=4.2 * inch
    ))

    story.append(p("8.2 Simulated Driving Performance, Gradeability &amp; Range Comparison", st["H2"]))
    eng_lc = lc_res["engines"]
    d_stock = eng_lc["Stock_LC79_1HZ_Diesel"]
    d_r1 = eng_lc["H2_Rev1_NA_430"]
    d_r2 = eng_lc["H2_Rev2_Turbo_488"]
    lc_perf_rows = [
        ["Stock 4.2 L 1HZ NA Diesel (4.30:1)", "96 kW / 285 N·m", f"{d_stock['zero_to_80_s']} s / {d_stock['zero_to_100_s']} s", f"{d_stock['top_speed_kmh']} km/h", f"{d_stock['max_grade_1st_high_pct']}% / {d_stock['max_grade_1st_4low_pct']}%*", "Baseline utility pickup benchmark"],
        ["Rev 1.0 1.6 L H₂-ICE NA (4.30:1)", "65 kW / 142 N·m", f"{d_r1['zero_to_80_s']} s / N/A (&lt;100)", f"{d_r1['top_speed_kmh']} km/h", f"{d_r1['max_grade_1st_high_pct']}% / {d_r1['max_grade_1st_4low_pct']}%", "Sluggish highway merge; tall gearing"],
        ["Rev 2.0 1.6 L H₂-ICE Turbo (4.88:1)", "88 kW / 205 N·m", f"{d_r2['zero_to_80_s']} s / {d_r2['zero_to_100_s']} s", f"{d_r2['top_speed_kmh']} km/h", f"{d_r2['max_grade_1st_high_pct']}% / {d_r2['max_grade_1st_4low_pct']}%*", "Matches ~92% of 1HZ power; zero CO₂"],
    ]
    story.append(make_table(
        ["POWERTRAIN IN LC79 (2,420 kg)", "OUTPUT", "0–80 / 0–100 KM/H", "TOP SPEED", "MAX GRADE (1H / 4L)", "ASSESSMENT"],
        lc_perf_rows, [1.75 * inch, 1.00 * inch, 1.05 * inch, 0.75 * inch, 1.05 * inch, 1.60 * inch], st
    ))
    story.append(Spacer(1, 6))

    story.append(p("8.3 Steady-State Cartridge Range vs. External 350-bar Dual-Source Mode", st["H2"]))
    cruise_rows = []
    for cr in lc_res["cruise_table"]:
        cruise_rows.append([
            f"{cr['speed_kmh']} km/h",
            f"{cr['engine_power_kw']:.1f} kW",
            f"{cr['cartridge_runtime_min']:.1f} min",
            f"{cr['cartridge_range_km']:.1f} km",
            f"{cr['h2_kg_per_100km']:.2f} kg/100km",
            f"{int(cr['ext_10kg_350bar_range_km'])} km",
        ])
    story.append(make_table(
        ["CRUISE SPEED", "REQ. ENGINE POWER", "4.5 KG AL RUNTIME", "RANGE / CARTRIDGE", "H₂ CONSUMPTION", "EXT. 10 KG 350-BAR RANGE"],
        cruise_rows, [1.00 * inch, 1.25 * inch, 1.20 * inch, 1.25 * inch, 1.20 * inch, 1.30 * inch], st
    ))
    story.append(Spacer(1, 6))
    story.append(callout(
        "CRITICAL RANGE FINDING FOR ROAD USE",
        "Because a boxy 2.4-ton Land Cruiser burns <b>~13.6 kW at 60 km/h</b> and <b>~37.1 kW at 100 km/h</b>, a single 4.5 kg Al cartridge yields "
        "<b>~28.7 km @ 60 km/h</b> or <b>~17.5 km @ 100 km/h</b>. Therefore, for road driving, pair the on-board Al–H₂O reactor (for "
        "off-grid emergency/trail water refueling) with a <b>10 kg (2× 5 kg) 350-bar compressed H₂ rack</b> in the bed giving <b>~350–575 km road range</b>.",
        "warn", st
    ))

    story.append(p("8.4 Immediate Execution Roadmap — What to Do Right Now", st["H2"]))
    act_rows = [
        ["Phase 1 (Weeks 1–4)\nSingle-Cyl &amp; Bench Hot-Fire", "DO NOT cut a Land Cruiser yet. Machine 1 air-cooled Flat-4 test cylinder + DI H₂/mist injectors + Meyer valve on a static dyno cart.", "Verify zero backfire post-IVC timing (225° CAD), confirm λ = 2.2 + 20% mist combustion stability, and pass 12 bar hydrostatic vessel test."],
        ["Phase 2 (Weeks 5–8)\nFull 4-Cyl Test-Stand Dyno", "Assemble complete 4-cylinder Rev 2.0 turbo engine + Al–H₂O reactor + 15 bar buffer on the 1240×820 mm test skid.", "Map full 88 kW / 205 N·m torque curve, tune 650 W/K reactor loop at ~96 °C, and validate &lt;200 ms H₂ leak solenoid trip."],
        ["Phase 3 (Weeks 9–12)\nLC79 Donor &amp; Adapter Machining", "Source rolling Land Cruiser 79 Single-Cab chassis (dead 1HZ engine ok); pull stock diesel + radiator.", "CNC-machine 22 mm 7075-T6 R151F bellhousing adapter, install 4.88:1 diff ring/pinions, weld engine cradle &amp; rear bed firewall skid."],
        ["Phase 4 (Weeks 13–16)\nBed Reactor + Dual-Source Trials", "Plumb shielded frame-rail 316L H₂/mist lines, mount catalytic H₂ sniffers (underhood + bed + cab), and load 350-bar bed tanks + Al reactor.", "Conduct low-speed closed-track &amp; 4-Low hill-climb shakedown before public road homologation inspection (NFPA 2 / ISO 19880)."],
    ]
    story.append(make_table(["BUILD PHASE", "CONCRETE ENGINEERING WORK", "GO / NO-GO ACCEPTANCE GATE"],
                            act_rows, [1.55 * inch, 2.85 * inch, 2.80 * inch], st))

    # =======================================================================
    # APPENDIX A: COMPLETE SEPARATED PART-BY-PART INVENTORY (WITH CAD IMAGES!)
    # =======================================================================
    story.append(PageBreak())
    story.extend(chapter_banner("APPENDIX A", f"Complete Separated Individual Part List ({sep_cat['total_separated_parts']} Components w/ CAD Images)", st))
    story.append(p(
        f"Every compound group in <font face='DVM'>H2_ICE_WaterReactor_Powertrain.FCStd</font> has been decomposed into "
        f"<b>{sep_cat['total_separated_parts']} discrete physical parts</b> (<font face='DVM'>export_separated_parts.py</font>), each "
        "exported as an individual AP214 STEP model inside <font face='DVM'>step_parts_individual/</font> and rendered as an isolated "
        "orthographic isometric CAD thumbnail inside <font face='DVM'>part_thumbnails/</font>. Solid CAD envelope volume sum corresponds to <b>"
        f"{sep_cat['total_estimated_solid_mass_kg']:.2f} kg</b> raw B-Rep solids (real hollow-cast / tubular fabricated dry weight is ~255 kg).",
        st["Body"]
    ))

    # Visual Illustrated BOM Table: Image | ID & CAD Part Name | Material & Envelope | Specification & Designation
    hdr_a = ParagraphStyle("HdrA", parent=st["TableHdr"], fontSize=6.9, leading=8.5)
    cel_a = ParagraphStyle("CelA", parent=st["TableCell"], fontSize=6.7, leading=8.5)
    mon_a = ParagraphStyle("MonA", parent=cel_a, fontName="DVM", fontSize=6.4, leading=8.2)
    sep_table_data = [[
        p("IMAGE", hdr_a), p("ID &amp; CAD PART NAME", hdr_a),
        p("MATERIAL &amp; ENVELOPE", hdr_a), p("DESIGNATION &amp; SPECIFICATION", hdr_a)
    ]]
    for pt in sep_cat["parts"]:
        sub_short = pt["subassembly"].split("_", 2)[1] if "_" in pt["subassembly"] else pt["subassembly"]
        sz = f"{pt['size_mm'][0]:.0f} × {pt['size_mm'][1]:.0f} × {pt['size_mm'][2]:.0f} mm"
        vm = f"{pt['volume_cm3']:.1f} cm³ | {pt['mass_kg']:.2f} kg"
        thumb_rel = pt.get("thumbnail", f"part_thumbnails/{pt['id']}.png")
        thumb_abs = os.path.join(BASE_DIR, thumb_rel)
        if os.path.exists(thumb_abs):
            img_cell = Image(thumb_abs, width=0.72 * inch, height=0.54 * inch)
        else:
            img_cell = p("—", mon_a)

        name_html = (
            f"<font face='DVB' size='7.2' color='#0D223A'>{pt['id']}</font> "
            f"<font face='DVM' size='6.2' color='#475569'>[Sub {sub_short}]</font><br/>"
            f"<font face='DVM' size='6.5'>{pt['name']}</font>"
        )
        mat_html = (
            f"<font face='DVB' size='6.5'>{pt['material']}</font><br/>"
            f"<font face='DVM' size='6.2'>{sz}</font><br/>"
            f"<font face='DVM' size='6.1' color='#334155'>{vm}</font>"
        )
        sep_table_data.append([
            img_cell,
            Paragraph(name_html, cel_a),
            Paragraph(mat_html, cel_a),
            p(pt["spec"], cel_a),
        ])
    sep_tbl = Table(
        sep_table_data,
        colWidths=[0.82 * inch, 1.78 * inch, 1.50 * inch, 3.10 * inch],
        repeatRows=1
    )
    sep_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, C_LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.35, C_BORDER),
        ("ALIGN", (0, 1), (0, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.0),
        ("LEFTPADDING", (0, 0), (-1, -1), 4.0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4.0),
    ]))
    story.append(sep_tbl)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[SUCCESS] Generated complete manual PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")


if __name__ == "__main__":
    build_manual()
