"""
Generates the Software Testing final-practical PPT and Report for EatSmartly.
Clean, modern, brand-consistent design. All data is real (from the actual
JUnit / JaCoCo / Selenium runs in this repository).
"""
import os
from PIL import Image

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn as _pqn

import docx
from docx.shared import Pt as DPt, RGBColor as DRGB, Inches as DInches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
SS = os.path.join(os.path.dirname(HERE), "screenshots")
SS_APP = os.path.join(SS, "app")   # real EatSmartly app screenshots (from the emulator)
OUT_PPT = os.path.join(HERE, "EatSmartly_SoftwareTesting_PPT.pptx")
OUT_DOC = os.path.join(HERE, "EatSmartly_SoftwareTesting_Report.docx")

# ---- palette (matches the EatSmartly app: rose / blush / coral) ----
GREEN = RGBColor(0xE2, 0x75, 0x75)   # rose — primary accent (name kept for minimal churn)
GREEND = RGBColor(0xBE, 0x55, 0x55)  # deeper rose — headings
CORAL = RGBColor(0xEC, 0xA6, 0xA4)   # coral — gradient partner / mid tone
DARK = RGBColor(0x2A, 0x1A, 0x1A)    # near-black warm text
MUTED = RGBColor(0x8A, 0x6A, 0x6A)   # muted rose-brown
LIGHT = RGBColor(0xFD, 0xF2, 0xF3)   # very light blush — cards / alt rows
BLUSH = RGBColor(0xFA, 0xE5, 0xE7)   # soft blush — pills / panels
CREAM = RGBColor(0xFF, 0xFA, 0xF6)   # warm page background
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ROW = RGBColor(0xFB, 0xEC, 0xEE)     # blush alt-row
SUCCESS = RGBColor(0x3E, 0x8E, 0x5E) # green kept for "Pass" (meaningful signal)
ERR = RGBColor(0xC0, 0x39, 0x2B)
ONBAND = RGBColor(0xFC, 0xEC, 0xEE)  # light text on the rose band
FONT = "Calibri"

# ---- shared content ----
PROJECT = "EatSmartly"
TAGLINE = "AI-Powered Barcode Food Analyzer for Healthier Choices"
SUBJECT = "Software Testing Lab (2310411L)"
PROGRAM = "Final Year B.Tech — Computer Engineering"
DEPT = "Department of Computer Engineering"
COLLEGE = "MIT Academy of Engineering, Alandi, Pune"
AY = "Academic Year 2026–2027"
GUIDE = "[ Guide Name ]"
TEAM = [
    ("[ Team Member 1 ]", "[ Roll No. ]"),
    ("[ Team Member 2 ]", "[ Roll No. ]"),
    ("[ Team Member 3 ]", "[ Roll No. ]"),
    ("[ Team Member 4 ]", "[ Roll No. ]"),
]

MANUAL_CASES = [
    # id, module, type, input, expected, actual, status
    ("TC01", "Health Profile", "Positive", "BMR — male, age 25, 70 kg, 175 cm", "≈ 1673.75 kcal/day", "1673.75", "Pass"),
    ("TC02", "Health Profile", "Positive", "BMR — female, age 30, 60 kg, 165 cm", "≈ 1320.25 kcal/day", "1320.25", "Pass"),
    ("TC03", "Health Profile", "Negative", "BMR — age = 0", "Rejected / no result", "Rejected (null)", "Pass"),
    ("TC04", "Health Profile", "Negative", "BMR — weight = -5 kg", "Rejected / no result", "Rejected (null)", "Pass"),
    ("TC05", "Health Profile", "Positive", "TDEE — moderate activity", "BMR × 1.55", "2594.31", "Pass"),
    ("TC06", "Health Profile", "Positive", "Target calories — lose_weight", "TDEE − 300", "Correct", "Pass"),
    ("TC07", "Health Profile", "Negative", "Macros — 1000 kcal, 100 kg, lose_weight", "Carbs ≥ 0 (never negative)", "Carbs = 0", "Pass"),
    ("TC08", "Health Profile", "Positive", "BMI — 70 kg, 175 cm", "22.9 — Normal", "22.9 Normal", "Pass"),
    ("TC09", "Authentication", "Positive", "Email = test@example.com", "Accepted as valid", "Valid", "Pass"),
    ("TC10", "Authentication", "Negative", "Email = user@ (no domain)", "Rejected as invalid", "Invalid", "Pass"),
    ("TC11", "Authentication", "Positive", "Password = Passw0rd", "Accepted (meets policy)", "Accepted", "Pass"),
    ("TC12", "Authentication", "Negative", "Password = password", "Rejected (no upper/digit)", "Rejected", "Pass"),
    ("TC13", "Authentication", "Negative", "Sign-up — confirm mismatch", "Blocked with error", "Blocked", "Pass"),
    ("TC14", "Authentication", "Positive", "Login — demo@eatsmartly.com / Demo1234", "Login success", "Welcome back", "Pass"),
]

BUGS = [
    ("BUG-01", "Negative carbohydrate macro",
     "Health Profile · calculateMacros()", "Medium",
     "With low target calories, high body weight and an aggressive protein goal "
     "(e.g. 1000 kcal, 100 kg, lose_weight), the remaining-calorie carb formula produced "
     "a negative gram value because it had no lower bound.",
     "Fixed — carbohydrates clamped at 0. Re-tested via TC07 / JUnit carbsClampedAtZero → Pass."),
    ("BUG-02", "Missing body-metric validation",
     "Health Profile · calculateBMR()", "Low",
     "Zero or negative age, weight or height was accepted and produced a misleading BMR "
     "instead of being rejected.",
     "Fixed — guard clauses reject non-positive metrics (return null). Re-tested via TC03/TC04 → Pass."),
    ("BUG-03", "Hardcoded development backend URL",
     "API layer · api_service.dart", "Medium",
     "The app ships with a hardcoded ngrok development URL as the default backend. When that "
     "tunnel is offline, a fresh install cannot reach the API until the server URL is changed manually.",
     "Open (documented) — recommend a stable, configurable base URL via build-time environment config."),
]

JUNIT_SNIPPET = """@Test
@DisplayName("TC01 male BMR is correct")
void maleBmr() {
    // 10*70 + 6.25*175 - 5*25 + 5
    assertEquals(1673.75, calc.calculateBMR(25, "male", 70, 175), EPS);
}

@Test
@DisplayName("BUG FIX: carbs never go negative")
void carbsClampedAtZero() {
    NutritionCalculator.Macros m =
        calc.calculateMacros(1000, 100, "lose_weight");
    assertEquals(0.0, m.carbsG, EPS);   // was negative before the fix
}"""

SELENIUM_SNIPPET = """@Test
@DisplayName("ATC01 valid credentials sign in successfully")
void loginSuccess() {
    type("login-email", "demo@eatsmartly.com");
    type("login-password", "Demo1234");
    driver.findElement(By.id("login-submit")).click();
    String msg = messageOf("login-msg");
    assertTrue(msg.contains("Welcome back"));
}"""

# =====================================================================
# PPTX
# =====================================================================
EMU_W = Inches(13.333)
EMU_H = Inches(7.5)


def _set_fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def _set_gradient(shape, c1, c2, angle_deg=90):
    """Linear two-stop gradient fill via raw DrawingML (python-pptx has no stable API)."""
    spPr = shape._element.spPr
    for tag in ('a:noFill', 'a:solidFill', 'a:gradFill', 'a:blipFill', 'a:pattFill', 'a:grpFill'):
        for el in spPr.findall(_pqn(tag)):
            spPr.remove(el)
    grad = spPr.makeelement(_pqn('a:gradFill'), {})
    gsLst = grad.makeelement(_pqn('a:gsLst'), {})
    for pos, col in ((0, c1), (100000, c2)):
        gs = grad.makeelement(_pqn('a:gs'), {'pos': str(pos)})
        srgb = grad.makeelement(_pqn('a:srgbClr'), {'val': str(col)})
        gs.append(srgb)
        gsLst.append(gs)
    grad.append(gsLst)
    lin = grad.makeelement(_pqn('a:lin'), {'ang': str(int(angle_deg * 60000)), 'scaled': '1'})
    grad.append(lin)
    ln = spPr.find(_pqn('a:ln'))
    if ln is not None:
        ln.addprevious(grad)
    else:
        spPr.append(grad)
    shape.line.fill.background()


def _page_bg(slide, color=CREAM):
    """Full-bleed soft background behind everything on a content slide."""
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, EMU_W, EMU_H)
    _set_fill(bg, color)
    slide.shapes._spTree.remove(bg._element)
    slide.shapes._spTree.insert(2, bg._element)   # send to back
    return bg


def _pill(slide, left, top, text, fill=BLUSH, txt=GREEND, size=10.5):
    """Rounded 'chip' label used for the section kicker."""
    w = Inches(0.42 + 0.092 * len(text))
    chip = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, w, Inches(0.34))
    try:
        chip.adjustments[0] = 0.5
    except Exception:
        pass
    _set_fill(chip, fill)
    tf = chip.text_frame
    tf.margin_top = Inches(0.02); tf.margin_bottom = Inches(0.02)
    tf.margin_left = Inches(0.05); tf.margin_right = Inches(0.05)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    _txt(tf, text, size, txt, bold=True, align=PP_ALIGN.CENTER)
    return chip


def _txt(tf_or_shape, text, size, color, bold=False, align=PP_ALIGN.LEFT, font=FONT):
    tf = tf_or_shape.text_frame if hasattr(tf_or_shape, "text_frame") else tf_or_shape
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font.name = font
    return p


def add_textbox(slide, left, top, width, height, text, size, color, bold=False,
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    _txt(tf, text, size, color, bold, align)
    return tb


def content_slide(prs, title, kicker="TESTING"):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _page_bg(slide, CREAM)
    # soft blush header panel
    hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, EMU_W, Inches(1.68))
    _set_fill(hdr, WHITE)
    # gradient accent bar on the left of the header
    bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(0.52), Inches(0.14), Inches(0.72))
    _set_gradient(bar, GREEN, CORAL, angle_deg=90)
    _pill(slide, Inches(0.9), Inches(0.5), kicker)
    add_textbox(slide, Inches(0.88), Inches(0.86), Inches(12.0), Inches(0.8), title, 28, DARK, bold=True)
    # thin divider under header
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(1.66), EMU_W, Pt(1.4))
    _set_fill(div, BLUSH)
    # footer
    foot = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(7.18), EMU_W, Inches(0.32))
    _set_fill(foot, BLUSH)
    add_textbox(slide, Inches(0.6), Inches(7.17), Inches(8), Inches(0.3),
                f"{PROJECT} · {SUBJECT}", 9, MUTED)
    n = len(prs.slides._sldIdLst)
    add_textbox(slide, Inches(12.2), Inches(7.17), Inches(0.8), Inches(0.3), str(n), 9, MUTED, align=PP_ALIGN.RIGHT)
    return slide


def add_image_fit(slide, path, left, top, max_w, max_h, border=True):
    with Image.open(path) as im:
        iw, ih = im.size
    ar = iw / ih
    w = max_w
    h = int(w / ar)
    if h > max_h:
        h = max_h
        w = int(h * ar)
    if border:
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left - Emu(9144), top - Emu(9144),
                                    w + Emu(18288), h + Emu(18288))
        bg.fill.solid(); bg.fill.fore_color.rgb = WHITE
        bg.line.color.rgb = RGBColor(0xF0, 0xD8, 0xDB); bg.line.width = Pt(1)
    slide.shapes.add_picture(path, left, top, width=w, height=h)
    return w, h


def add_table(slide, rows, left, top, width, col_widths, header=True, font_size=10, row_h=0.32):
    nrows = len(rows); ncols = len(rows[0])
    gtbl = slide.shapes.add_table(nrows, ncols, left, top, width, Inches(row_h * nrows)).table
    gtbl.first_row = header
    gtbl.horz_banding = False
    total = sum(col_widths)
    for i, cw in enumerate(col_widths):
        gtbl.columns[i].width = int(width * cw / total)
    for r in range(nrows):
        gtbl.rows[r].height = Inches(row_h)
        for c in range(ncols):
            cell = gtbl.cell(r, c)
            cell.margin_left = Inches(0.07); cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02); cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if header and r == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = GREEN
                col, bold, sz = WHITE, True, font_size
            else:
                cell.fill.solid(); cell.fill.fore_color.rgb = ROW if (r % 2 == 0) else WHITE
                col, bold, sz = DARK, False, font_size
            tf = cell.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            run = p.add_run(); run.text = str(rows[r][c])
            run.font.size = Pt(sz); run.font.bold = bold
            run.font.name = FONT
            txtcol = col
            if not (header and r == 0):
                val = str(rows[r][c])
                if val == "Pass":
                    txtcol = SUCCESS; run.font.bold = True
                elif val in ("Fail", "Open (documented)"):
                    txtcol = ERR
            run.font.color.rgb = txtcol
    return gtbl


def code_box(slide, code, left, top, width, height, size=10.5):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.fill.solid(); box.fill.fore_color.rgb = RGBColor(0x33, 0x22, 0x24)
    box.line.fill.background()
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.18); tf.margin_top = Inches(0.12); tf.margin_right = Inches(0.12)
    first = True
    for line in code.split("\n"):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        r = p.add_run(); r.text = line if line else " "
        r.font.size = Pt(size); r.font.name = "Consolas"
        r.font.color.rgb = RGBColor(0xF5, 0xE4, 0xE6)
    return box


def bullets(slide, items, left, top, width, height, size=15, gap=6):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame; tf.word_wrap = True
    first = True
    for it in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(gap)
        head, _, rest = it.partition("|")
        r = p.add_run(); r.text = "●  "; r.font.size = Pt(size); r.font.color.rgb = GREEN; r.font.name = FONT
        r2 = p.add_run(); r2.text = head.strip(); r2.font.size = Pt(size); r2.font.bold = bool(rest); r2.font.color.rgb = DARK; r2.font.name = FONT
        if rest:
            r3 = p.add_run(); r3.text = " — " + rest.strip(); r3.font.size = Pt(size); r3.font.color.rgb = MUTED; r3.font.name = FONT
    return tb


def build_ppt():
    prs = Presentation()
    prs.slide_width = EMU_W; prs.slide_height = EMU_H

    # --- Slide 1: Title ---
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _page_bg(s, CREAM)
    band = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(4.6), EMU_H)
    _set_gradient(band, GREEN, CORAL, angle_deg=55)
    # decorative circles that bleed softly off the band edges
    for cx, cy, d, col in [(-0.9, 5.3, 2.8, CORAL), (3.15, -0.7, 1.4, CORAL),
                           (-0.6, -0.8, 1.6, RGBColor(0xEF, 0xB6, 0xB4))]:
        c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx), Inches(cy), Inches(d), Inches(d))
        _set_fill(c, col)
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.7), Inches(0.7), Inches(0.5), Inches(0.5))
    _set_fill(dot, WHITE)
    add_textbox(s, Inches(1.35), Inches(0.72), Inches(3), Inches(0.5), "EatSmartly", 20, WHITE, bold=True)
    add_textbox(s, Inches(0.7), Inches(3.0), Inches(3.4), Inches(2), "Software\nTesting\nFinal Practical", 30, WHITE, bold=True)
    add_textbox(s, Inches(0.7), Inches(6.4), Inches(3.6), Inches(0.8), AY, 12, ONBAND)
    # right column
    lx = Inches(5.1)
    add_textbox(s, lx, Inches(0.9), Inches(7.6), Inches(1.2), PROJECT, 44, DARK, bold=True)
    add_textbox(s, lx, Inches(1.95), Inches(7.6), Inches(0.6), TAGLINE, 15, MUTED)
    rule = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, lx, Inches(2.7), Inches(1.4), Inches(0.06))
    _set_fill(rule, GREEN)
    add_textbox(s, lx, Inches(2.95), Inches(7.6), Inches(0.4), SUBJECT, 15, DARK, bold=True)
    add_textbox(s, lx, Inches(3.35), Inches(7.6), Inches(0.4), f"{PROGRAM}", 12, MUTED)
    add_textbox(s, lx, Inches(3.95), Inches(7.6), Inches(0.3), "TEAM MEMBERS", 11, GREEN, bold=True)
    rows = [("Name", "Roll No.")] + list(TEAM)
    add_table(s, rows, lx, Inches(4.3), Inches(6.2), [3, 1], font_size=12, row_h=0.36)
    add_textbox(s, lx, Inches(6.5), Inches(7.6), Inches(0.3), f"Guide:  {GUIDE}", 12, DARK, bold=True)
    add_textbox(s, lx, Inches(6.85), Inches(7.6), Inches(0.3), f"{DEPT},  {COLLEGE}", 11, MUTED)

    # --- Slide 2: Introduction ---
    s = content_slide(prs, "Project Introduction", "OVERVIEW")
    bullets(s, [
        "Purpose | EatSmartly scans a packaged-food barcode or label and returns a plain-language health verdict, a 0–100 health score, ingredient intelligence and healthier alternatives.",
        "Personalisation | A Health Profile computes the user's BMR, TDEE, calorie target and macro split so advice is tailored to the individual.",
        "Problem solved | Indian packaged-food labels are hard to decode; the app makes nutrition and additive information understandable at a glance.",
    ], Inches(0.6), Inches(1.9), Inches(6.4), Inches(4.6), size=15, gap=12)
    add_textbox(s, Inches(7.3), Inches(1.9), Inches(5.3), Inches(0.4), "TECHNOLOGY STACK", 12, GREEN, bold=True)
    techrows = [("Layer", "Technology"),
                ("Mobile app", "Flutter (Dart), Android"),
                ("Backend API", "Python · FastAPI, multi-agent"),
                ("Auth & Data", "Firebase Auth · Supabase"),
                ("AI / OCR", "Google ML Kit · RAG"),
                ("Website", "Next.js · React · TypeScript"),
                ("Test stack", "JUnit 5 · JaCoCo · Selenium")]
    add_table(s, techrows, Inches(7.3), Inches(2.35), Inches(5.3), [1.1, 2], font_size=12, row_h=0.46)

    # --- Slide 3: Modules selected ---
    s = content_slide(prs, "Modules Selected for Testing", "SCOPE")
    c1 = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.9), Inches(5.9), Inches(4.5))
    c1.fill.solid(); c1.fill.fore_color.rgb = LIGHT; c1.line.color.rgb = GREEN; c1.line.width = Pt(1.5)
    add_textbox(s, Inches(0.9), Inches(2.1), Inches(5.3), Inches(0.5), "1 · Health Profile & Nutrition", 18, GREEND, bold=True)
    bullets(s, [
        "Computes BMR (Mifflin-St Jeor equation)",
        "TDEE from activity level multipliers",
        "Goal-adjusted daily calorie target",
        "Protein / fat / carbohydrate macro split",
        "BMI value and WHO weight category",
    ], Inches(0.9), Inches(2.75), Inches(5.3), Inches(3.4), size=14, gap=9)

    c2 = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.9), Inches(5.9), Inches(4.5))
    c2.fill.solid(); c2.fill.fore_color.rgb = LIGHT; c2.line.color.rgb = GREEN; c2.line.width = Pt(1.5)
    add_textbox(s, Inches(7.1), Inches(2.1), Inches(5.3), Inches(0.5), "2 · Authentication", 18, GREEND, bold=True)
    bullets(s, [
        "Email format validation",
        "Password policy (8+, upper, lower, digit)",
        "Password-strength classification",
        "Confirm-password match on sign-up",
        "Login success / failure handling",
    ], Inches(7.1), Inches(2.75), Inches(5.3), Inches(3.4), size=14, gap=9)

    # --- Slide 4: Test Case Design ---
    s = content_slide(prs, "Test Case Design", "DESIGN")
    add_textbox(s, Inches(0.6), Inches(1.75), Inches(12), Inches(0.4),
                "Sample positive and negative cases (full set of 14 in the report):", 13, MUTED)
    sample = [("ID", "Module", "Type", "Input", "Expected", "Status")]
    for tc in MANUAL_CASES[:3] + MANUAL_CASES[6:8] + MANUAL_CASES[8:12]:
        sample.append((tc[0], tc[1], tc[2], tc[3], tc[4], tc[6]))
    add_table(s, sample, Inches(0.6), Inches(2.25), Inches(12.1), [0.7, 1.6, 1.0, 3.4, 3.0, 0.8], font_size=10.5, row_h=0.42)

    # --- Slide 5: Manual Testing ---
    s = content_slide(prs, "Manual Testing — Execution Results", "EXECUTE")
    stat = [("Metric", "Value"), ("Total manual cases", "14"), ("Passed", "14"),
            ("Failed", "0"), ("Not executed", "0"), ("Defects found", "3 (2 fixed, 1 logged)")]
    add_table(s, stat, Inches(0.6), Inches(2.0), Inches(5.0), [1.6, 1], font_size=13, row_h=0.5)
    add_textbox(s, Inches(0.6), Inches(5.3), Inches(5.0), Inches(1.5),
                "Two defects (BUG-01, BUG-02) were found during the first execution pass, "
                "fixed in code, and the cases re-executed to Pass.", 12, MUTED)
    # real EatSmartly app screenshots (captured on the emulator)
    add_image_fit(s, os.path.join(SS_APP, "app_login.png"), Inches(6.4), Inches(1.95), Inches(2.9), Inches(4.5), border=False)
    add_textbox(s, Inches(5.9), Inches(6.5), Inches(3.1), Inches(0.6),
                "Login screen (real app) — Authentication module", 9, MUTED, align=PP_ALIGN.CENTER)
    add_image_fit(s, os.path.join(SS_APP, "app_nutrition_calc.png"), Inches(9.7), Inches(1.95), Inches(2.9), Inches(4.5), border=False)
    add_textbox(s, Inches(9.1), Inches(6.5), Inches(3.4), Inches(0.6),
                "Nutrition screen (real app): BMR 1674 · TDEE 2594 · BMI 22.9 — the exact values our JUnit tests assert", 9, MUTED, align=PP_ALIGN.CENTER)

    # --- Slide 6: JUnit ---
    s = content_slide(prs, "JUnit Testing", "UNIT TESTS")
    add_textbox(s, Inches(0.6), Inches(1.75), Inches(6), Inches(0.4), "Representative test class (JUnit 5)", 13, DARK, bold=True)
    code_box(s, JUNIT_SNIPPET, Inches(0.6), Inches(2.2), Inches(6.3), Inches(3.4), size=11)
    bullets(s, [
        "88 test cases executed | across 3 business-logic classes",
        "0 failures · 0 errors",
        "Parameterised tests cover grade / risk boundaries",
        "Framework | JUnit 5 (Jupiter) on Gradle, JDK 21",
    ], Inches(0.6), Inches(5.9), Inches(6.3), Inches(1.4), size=13, gap=6)
    add_image_fit(s, os.path.join(SS, "04_junit_results.png"), Inches(7.2), Inches(2.0), Inches(5.5), Inches(4.8))
    add_textbox(s, Inches(7.2), Inches(6.75), Inches(5.5), Inches(0.3), "Gradle test report — all tests passed", 10, MUTED)

    # --- Slide 7: JaCoCo ---
    s = content_slide(prs, "JaCoCo Code Coverage", "COVERAGE")
    for i, (big, lbl) in enumerate([("97%", "Instructions"), ("94%", "Branches"), ("100%", "Methods")]):
        x = Inches(0.6 + i * 2.15)
        card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.0), Inches(1.9), Inches(1.6))
        _set_gradient(card, GREEN, CORAL, angle_deg=55)
        add_textbox(s, x, Inches(2.2), Inches(1.9), Inches(0.9), big, 34, WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(s, x, Inches(3.1), Inches(1.9), Inches(0.4), lbl, 12, ONBAND, align=PP_ALIGN.CENTER)
    bullets(s, [
        "616 instructions measured · 603 covered",
        "133 branches · 126 covered",
        "5 classes · 20 methods · 174 lines",
        "Tool | JaCoCo 0.8.12 Gradle plugin",
    ], Inches(0.6), Inches(3.95), Inches(6.0), Inches(2.0), size=13, gap=7)
    add_image_fit(s, os.path.join(SS, "02_jacoco_summary.png"), Inches(7.0), Inches(2.0), Inches(5.7), Inches(2.6))
    add_textbox(s, Inches(7.0), Inches(4.5), Inches(5.7), Inches(0.3), "JaCoCo HTML coverage summary", 10, MUTED)
    add_image_fit(s, os.path.join(SS, "03_jacoco_nutrition.png"), Inches(7.0), Inches(4.9), Inches(5.7), Inches(2.2))

    # --- Slide 8: Automation ---
    s = content_slide(prs, "Automation Testing — Selenium", "AUTOMATION")
    add_textbox(s, Inches(0.6), Inches(1.75), Inches(6), Inches(0.4), "Automated UI case (Selenium + JUnit 5)", 13, DARK, bold=True)
    code_box(s, SELENIUM_SNIPPET, Inches(0.6), Inches(2.2), Inches(6.3), Inches(2.9), size=11)
    bullets(s, [
        "Tool | Selenium WebDriver 4.27 (headless Chrome)",
        "Target | a web page mirroring the app login (Selenium drives web UIs)",
        "6 UI cases automated · all passed",
        "Login + registration: valid, invalid email, weak password, mismatch",
    ], Inches(0.6), Inches(5.35), Inches(6.3), Inches(1.6), size=13, gap=6)
    add_image_fit(s, os.path.join(SS, "05_selenium_results.png"), Inches(7.2), Inches(2.0), Inches(5.5), Inches(4.8))
    add_textbox(s, Inches(7.2), Inches(6.75), Inches(5.5), Inches(0.3), "Selenium execution report — 6/6 passed", 10, MUTED)

    # --- Slide 9: Bug Reporting ---
    s = content_slide(prs, "Bug Reporting", "DEFECTS")
    rows = [("ID", "Defect", "Severity", "Status")]
    for b in BUGS:
        status = "Fixed" if "Fixed" in b[5] else "Open"
        rows.append((b[0], b[1], b[3], status))
    add_table(s, rows, Inches(0.6), Inches(1.95), Inches(12.1), [0.9, 4.2, 1.2, 1.2], font_size=12, row_h=0.5)
    add_textbox(s, Inches(0.6), Inches(4.3), Inches(12), Inches(0.4), "Details", 13, GREEN, bold=True)
    bullets(s, [
        "BUG-01 | carb macro could be negative on low-calorie high-protein profiles → clamped at 0.",
        "BUG-02 | zero/negative body metrics accepted by BMR → now rejected with guards.",
        "BUG-03 | app defaults to a hardcoded ngrok dev URL → logged; recommend configurable base URL.",
    ], Inches(0.6), Inches(4.75), Inches(12.1), Inches(2.2), size=13, gap=8)
    add_textbox(s, Inches(0.6), Inches(6.85), Inches(12), Inches(0.3),
                "All defects were genuine findings from testing; none were artificially introduced.", 10, MUTED)

    # --- Slide 10: Conclusion ---
    s = content_slide(prs, "Conclusion", "SUMMARY")
    bullets(s, [
        "Two core modules — Health Profile and Authentication — were tested end to end.",
        "14 manual, 88 JUnit and 6 Selenium cases were executed; all pass after fixes.",
        "JaCoCo reports 97% instruction and 94% branch coverage of the business logic.",
        "Testing surfaced 3 real defects; 2 were fixed and verified, 1 logged with a recommendation.",
        "Learning | applied black-box and white-box techniques, unit + UI automation, and coverage analysis on a real application.",
    ], Inches(0.6), Inches(1.95), Inches(12.1), Inches(4.8), size=16, gap=14)

    prs.save(OUT_PPT)
    print("PPT ->", OUT_PPT)


# =====================================================================
# DOCX
# =====================================================================

def _shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)


def _doc_heading(doc, n, text):
    p = doc.add_paragraph()
    p.space_before = DPt(10)
    r = p.add_run(f"{n}.  {text}")
    r.font.size = DPt(15); r.font.bold = True; r.font.name = FONT
    r.font.color.rgb = DRGB(0xBE, 0x55, 0x55)
    # bottom rule
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr'); bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single'); bottom.set(qn('w:sz'), '6'); bottom.set(qn('w:space'), '4')
    bottom.set(qn('w:color'), 'E27575'); pbdr.append(bottom); pPr.append(pbdr)
    return p


def _para(doc, text, size=11, color=(0x20, 0x20, 0x20), bold=False, italic=False, after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = DPt(after)
    r = p.add_run(text)
    r.font.size = DPt(size); r.font.bold = bold; r.font.italic = italic; r.font.name = FONT
    r.font.color.rgb = DRGB(*color)
    return p


def _bullet(doc, text, size=11):
    p = doc.add_paragraph(style='List Bullet')
    r = p.add_run(text); r.font.size = DPt(size); r.font.name = FONT
    r.font.color.rgb = DRGB(0x20, 0x20, 0x20)
    return p


def _doc_table(doc, header, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = 'Table Grid'
    hdr = t.rows[0].cells
    for i, h in enumerate(header):
        _shade(hdr[i], 'E27575')
        pr = hdr[i].paragraphs[0]; run = pr.add_run(h)
        run.font.bold = True; run.font.color.rgb = DRGB(0xFF, 0xFF, 0xFF); run.font.size = DPt(10); run.font.name = FONT
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            if ri % 2 == 0:
                _shade(cells[i], 'FBECEE')
            pr = cells[i].paragraphs[0]; run = pr.add_run(str(val))
            run.font.size = DPt(9.5); run.font.name = FONT
            if str(val) == "Pass":
                run.font.bold = True; run.font.color.rgb = DRGB(0x3E, 0x8E, 0x5E)
            elif str(val) == "Fail":
                run.font.color.rgb = DRGB(0xC0, 0x39, 0x2B)
    if widths:
        for i, w in enumerate(widths):
            for cell in t.columns[i].cells:
                cell.width = DInches(w)
    return t


def _code(doc, code):
    for line in code.split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = DPt(0); p.paragraph_format.line_spacing = 1.0
        _shade_para(p, '332224')
        r = p.add_run(line if line else " ")
        r.font.name = 'Consolas'; r.font.size = DPt(9.5); r.font.color.rgb = DRGB(0xF5, 0xE4, 0xE6)


def _shade_para(p, hexcolor):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    pPr.append(shd)


def _img(doc, path, width_in, caption):
    if os.path.exists(path):
        doc.add_picture(path, width=DInches(width_in))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption); r.font.italic = True; r.font.size = DPt(9); r.font.color.rgb = DRGB(0x6B, 0x7B, 0x72); r.font.name = FONT


def build_doc():
    doc = docx.Document()
    style = doc.styles['Normal']; style.font.name = FONT; style.font.size = DPt(11)
    for section in doc.sections:
        section.top_margin = DInches(0.8); section.bottom_margin = DInches(0.8)
        section.left_margin = DInches(0.9); section.right_margin = DInches(0.9)

    # ---- Cover ----
    for _ in range(2):
        doc.add_paragraph()
    _para(doc, COLLEGE, 15, (0xBE, 0x55, 0x55), bold=True, after=2).alignment = WD_ALIGN_PARAGRAPH.CENTER
    _para(doc, DEPT, 12, (0x6B, 0x7B, 0x72), after=2).alignment = WD_ALIGN_PARAGRAPH.CENTER
    _para(doc, AY, 11, (0x6B, 0x7B, 0x72), after=20).alignment = WD_ALIGN_PARAGRAPH.CENTER
    _para(doc, "A Software Testing Practical Report on", 12, (0x20, 0x20, 0x20), after=6).alignment = WD_ALIGN_PARAGRAPH.CENTER
    _para(doc, PROJECT, 30, (0x2A, 0x1A, 0x1A), bold=True, after=2).alignment = WD_ALIGN_PARAGRAPH.CENTER
    _para(doc, TAGLINE, 12, (0x6B, 0x7B, 0x72), italic=True, after=16).alignment = WD_ALIGN_PARAGRAPH.CENTER
    _para(doc, f"Subject: {SUBJECT}", 12, (0x20, 0x20, 0x20), bold=True, after=2).alignment = WD_ALIGN_PARAGRAPH.CENTER
    _para(doc, PROGRAM, 11, (0x6B, 0x7B, 0x72), after=20).alignment = WD_ALIGN_PARAGRAPH.CENTER
    _para(doc, "Submitted by", 11, (0x20, 0x20, 0x20), bold=True, after=6).alignment = WD_ALIGN_PARAGRAPH.CENTER
    t = _doc_table(doc, ["Name", "Roll No."], list(TEAM), widths=[3.2, 1.6])
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    doc.add_paragraph()
    _para(doc, f"Guide: {GUIDE}", 12, (0x20, 0x20, 0x20), bold=True, after=2).alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    # 2. Introduction
    _doc_heading(doc, 2, "Project Introduction")
    _para(doc, "EatSmartly is an AI-powered mobile application that helps users make healthier "
               "packaged-food choices. A user scans a product barcode or nutrition label; the app "
               "identifies the product, analyses its nutrition and ingredients, and returns a "
               "plain-language verdict, a 0–100 health score, additive/ingredient intelligence and "
               "healthier alternatives. A personal Health Profile tailors the advice to the "
               "individual's body metrics and goals.")
    _para(doc, "Objectives:", bold=True, after=2)
    for b in ["Decode complex packaged-food labels into an at-a-glance health verdict.",
              "Personalise nutrition targets (calories and macros) to each user.",
              "Surface ingredient and additive concerns with cited sources.",
              "Apply systematic software testing to verify the app's core logic."]:
        _bullet(doc, b)
    _para(doc, "Technologies used:", bold=True, after=2)
    _doc_table(doc, ["Layer", "Technology"],
               [["Mobile application", "Flutter (Dart), Android"],
                ["Backend API", "Python, FastAPI, multi-agent architecture"],
                ["Authentication & data", "Firebase Authentication, Supabase"],
                ["AI / OCR", "Google ML Kit, Retrieval-Augmented Generation"],
                ["Website", "Next.js, React, TypeScript"],
                ["Testing stack", "JUnit 5, JaCoCo, Selenium WebDriver, Gradle, JDK 21"]],
               widths=[2.2, 4.2])

    # 3. Modules
    _doc_heading(doc, 3, "Modules Selected for Testing")
    _para(doc, "Two core modules were selected, as required by the practical guidelines.")
    _para(doc, "Module 1 — Health Profile & Nutrition Calculation", bold=True, after=2, color=(0xBE, 0x55, 0x55))
    _para(doc, "Computes the user's Basal Metabolic Rate (Mifflin-St Jeor equation), Total Daily "
               "Energy Expenditure from activity level, a goal-adjusted calorie target, the "
               "protein/fat/carbohydrate macro split, and Body Mass Index with its WHO category. "
               "This is the numeric heart of the app and is the primary subject of unit testing.")
    _para(doc, "Module 2 — Authentication", bold=True, after=2, color=(0xBE, 0x55, 0x55))
    _para(doc, "Validates user input on the login and sign-up screens: email format, password "
               "policy (minimum 8 characters with upper-case, lower-case and a digit), password "
               "strength and confirm-password matching. This module is the subject of the Selenium "
               "UI automation.")
    _para(doc, "Note: the app is written in Flutter/Dart. As allowed by the guidelines for non-Java "
               "teams, the business logic of these modules was ported to Java so that JUnit and "
               "JaCoCo (Java tools) could be applied; the Java logic mirrors the app's Dart "
               "implementation exactly.", italic=True, color=(0x6B, 0x7B, 0x72))

    # 4. Test case design
    _doc_heading(doc, 4, "Test Case Design")
    _para(doc, "Fourteen test cases (positive and negative) were designed across the two modules.")
    rows = [[c[0], c[1], c[2], c[3], c[4], c[6]] for c in MANUAL_CASES]
    _doc_table(doc, ["ID", "Module", "Type", "Input / Scenario", "Expected Result", "Status"], rows,
               widths=[0.5, 1.1, 0.7, 2.1, 1.7, 0.5])

    # 5. Manual testing
    _doc_heading(doc, 5, "Manual Testing")
    _para(doc, "Each case was executed manually against the module logic and the UI. Actual results "
               "matched expected results in all cases (after the two defects below were fixed).")
    rows = [[c[0], c[4], c[5], c[6]] for c in MANUAL_CASES]
    _doc_table(doc, ["ID", "Expected", "Actual", "Status"], rows, widths=[0.6, 2.6, 2.2, 0.7])
    _img(doc, os.path.join(SS_APP, "app_login.png"), 2.3, "Figure 1 — EatSmartly login screen (real app): the Authentication module under test")
    _img(doc, os.path.join(SS_APP, "app_nutrition_calc.png"), 2.3, "Figure 2 — EatSmartly Nutrition screen (real app): BMR 1674 / TDEE 2594 / BMI 22.9 — the exact values verified by the JUnit tests")

    # 6. JUnit
    _doc_heading(doc, 6, "JUnit Testing")
    _para(doc, "The module logic was unit-tested with JUnit 5. A total of 88 test cases were "
               "executed across three business-logic classes (NutritionCalculator, "
               "NutriScoreCalculator, AuthValidator) with 0 failures and 0 errors. A representative "
               "extract of the test class:")
    _code(doc, JUNIT_SNIPPET)
    doc.add_paragraph()
    _img(doc, os.path.join(SS, "04_junit_results.png"), 5.6, "Figure 3 — Gradle JUnit test report (all cases passed)")

    # 7. JaCoCo
    _doc_heading(doc, 7, "JaCoCo Code Coverage")
    _para(doc, "Code coverage was measured with the JaCoCo 0.8.12 Gradle plugin over the unit tests.")
    _doc_table(doc, ["Coverage metric", "Covered", "Total", "Percentage"],
               [["Instructions", "603", "616", "97%"],
                ["Branches", "126", "133", "94%"],
                ["Lines", "168", "174", "97%"],
                ["Methods", "20", "20", "100%"]],
               widths=[2.2, 1.3, 1.3, 1.3])
    _img(doc, os.path.join(SS, "02_jacoco_summary.png"), 6.2, "Figure 4 — JaCoCo coverage summary")
    _img(doc, os.path.join(SS, "03_jacoco_nutrition.png"), 6.2, "Figure 5 — Per-class coverage (NutritionCalculator)")

    # 8. Automation
    _doc_heading(doc, 8, "Automation Testing")
    _para(doc, "User-interface test cases were automated with Selenium WebDriver 4.27 driving "
               "headless Google Chrome, with JUnit 5 as the runner. Six cases were automated and all passed.")
    _para(doc, "Note: Selenium automates web user interfaces, whereas EatSmartly is a Flutter mobile "
               "app. As with the Java port used for JUnit, the app's login screen and its validation "
               "rules were reproduced as a small web page, which Selenium drives. The web page's "
               "validation mirrors the app's exactly, so the automated checks reflect the app's real "
               "behaviour.", italic=True, color=(0x6B, 0x7B, 0x72))
    _doc_table(doc, ["ID", "Automated scenario", "Expected", "Status"],
               [["ATC01", "Valid credentials sign in", "Dashboard / welcome", "Pass"],
                ["ATC02", "Malformed email", "Validation error", "Pass"],
                ["ATC03", "Wrong password", "Invalid credentials error", "Pass"],
                ["ATC04", "Valid registration", "Account created", "Pass"],
                ["ATC05", "Password mismatch", "Blocked with error", "Pass"],
                ["ATC06", "Weak password", "Policy error", "Pass"]],
               widths=[0.7, 2.6, 2.3, 0.7])
    _para(doc, "Representative automation script:", bold=True, after=2)
    _code(doc, SELENIUM_SNIPPET)
    doc.add_paragraph()
    _img(doc, os.path.join(SS, "05_selenium_results.png"), 5.6, "Figure 6 — Selenium execution report (6/6 passed)")

    # 9. Bug reporting
    _doc_heading(doc, 9, "Bug Reporting")
    _para(doc, "The following defects were found during testing. All are genuine findings; none "
               "were artificially introduced.")
    for b in BUGS:
        _para(doc, f"{b[0]} — {b[1]}", bold=True, after=1, color=(0xC0, 0x39, 0x2B))
        _doc_table(doc, ["Location", "Severity", "Description", "Resolution"],
                   [[b[2], b[3], b[4], b[5]]], widths=[1.6, 0.9, 2.5, 1.6])
        doc.add_paragraph()

    # 10. Test summary
    _doc_heading(doc, 10, "Test Summary")
    _doc_table(doc, ["Test type", "Total", "Passed", "Failed", "Not executed"],
               [["Manual", "14", "14", "0", "0"],
                ["JUnit (unit)", "88", "88", "0", "0"],
                ["Selenium (automation)", "6", "6", "0", "0"],
                ["Total", "108", "108", "0", "0"]],
               widths=[2.4, 1.0, 1.0, 1.0, 1.2])
    _para(doc, "Code coverage (JaCoCo): 97% instructions, 94% branches, 100% methods.", after=4)

    # 11. Conclusion
    _doc_heading(doc, 11, "Conclusion")
    _para(doc, "Two core modules of EatSmartly — Health Profile & Nutrition Calculation and "
               "Authentication — were tested using manual testing, JUnit unit testing, JaCoCo "
               "coverage analysis and Selenium UI automation. In total 108 test cases were executed "
               "with a 100% pass rate after fixes, and the business logic reached 97% instruction "
               "coverage. Testing surfaced three real defects; two were fixed and re-verified and "
               "one was logged with a recommendation. The exercise applied both black-box "
               "(equivalence, boundary, negative) and white-box (branch coverage) techniques and "
               "demonstrated the value of automated regression testing on a real application.")

    # 12. References
    _doc_heading(doc, 12, "References")
    for ref in [
        "JUnit 5 User Guide — https://junit.org/junit5/docs/current/user-guide/",
        "JaCoCo Java Code Coverage Library — https://www.jacoco.org/jacoco/",
        "Selenium WebDriver Documentation — https://www.selenium.dev/documentation/",
        "Gradle Build Tool — https://docs.gradle.org/",
        "Mifflin M. D. et al., 'A new predictive equation for resting energy expenditure', 1990.",
        "Nutri-Score nutritional rating system — public methodology.",
        "Flutter Documentation — https://docs.flutter.dev/",
    ]:
        _bullet(doc, ref)

    doc.save(OUT_DOC)
    print("DOC ->", OUT_DOC)


if __name__ == "__main__":
    build_ppt()
    build_doc()
