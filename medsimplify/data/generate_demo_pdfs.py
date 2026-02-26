"""
generate_demo_pdfs.py — Generates 3 realistic Indian lab report PDFs for MedSimplify demo.

Reports:
  1. rajamma_report.pdf — Rajamma, 54F, Elevated HbA1c (concerning)
  2. arjun_report.pdf   — Arjun, 31M, All normal values
  3. critical_report.pdf — Kiran, 67M, Multiple critical values

Run:  python data/generate_demo_pdfs.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import os
from datetime import datetime, timedelta
import random

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "demo_reports")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─── Color Palette ───────────────────────────────────────────────────────────
NAVY       = colors.HexColor("#1a3a5c")
MED_BLUE   = colors.HexColor("#2563EB")
LIGHT_GRAY = colors.HexColor("#F1F5F9")
MID_GRAY   = colors.HexColor("#64748B")
GREEN      = colors.HexColor("#16A34A")
ORANGE     = colors.HexColor("#EA580C")
RED        = colors.HexColor("#DC2626")
YELLOW     = colors.HexColor("#D97706")
WHITE      = colors.white
BLACK      = colors.HexColor("#0F172A")

def get_styles():
    styles = getSampleStyleSheet()
    custom = {
        "lab_name": ParagraphStyle("lab_name", fontSize=16, fontName="Helvetica-Bold",
                                    textColor=NAVY, alignment=TA_CENTER, spaceAfter=2),
        "lab_addr": ParagraphStyle("lab_addr", fontSize=8, fontName="Helvetica",
                                   textColor=MID_GRAY, alignment=TA_CENTER, spaceAfter=2),
        "report_title": ParagraphStyle("report_title", fontSize=13, fontName="Helvetica-Bold",
                                        textColor=WHITE, alignment=TA_CENTER),
        "section_head": ParagraphStyle("section_head", fontSize=9, fontName="Helvetica-Bold",
                                        textColor=NAVY, spaceAfter=4, spaceBefore=8),
        "patient_label": ParagraphStyle("patient_label", fontSize=8, fontName="Helvetica-Bold",
                                         textColor=MID_GRAY),
        "patient_value": ParagraphStyle("patient_value", fontSize=9, fontName="Helvetica",
                                         textColor=BLACK),
        "footer": ParagraphStyle("footer", fontSize=7, fontName="Helvetica",
                                  textColor=MID_GRAY, alignment=TA_CENTER),
        "normal_cell": ParagraphStyle("normal_cell", fontSize=8.5, fontName="Helvetica",
                                       textColor=BLACK),
        "high_flag": ParagraphStyle("high_flag", fontSize=8.5, fontName="Helvetica-Bold",
                                     textColor=RED),
        "low_flag": ParagraphStyle("low_flag", fontSize=8.5, fontName="Helvetica-Bold",
                                    textColor=ORANGE),
    }
    return custom

def build_header(story, styles, lab_name, lab_addr, lab_phone, report_title):
    story.append(Paragraph(lab_name, styles["lab_name"]))
    story.append(Paragraph(lab_addr, styles["lab_addr"]))
    story.append(Paragraph(lab_phone, styles["lab_addr"]))
    story.append(Spacer(1, 3*mm))
    story.append(HRFlowable(width="100%", thickness=1, color=NAVY))
    story.append(Spacer(1, 2*mm))
    title_table = Table([[Paragraph(report_title, styles["report_title"])]], colWidths=["100%"])
    title_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), NAVY),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    story.append(title_table)
    story.append(Spacer(1, 4*mm))

def build_patient_info(story, styles, info: dict):
    story.append(Paragraph("PATIENT INFORMATION", styles["section_head"]))
    row1 = [
        [Paragraph("Patient Name:", styles["patient_label"]),
         Paragraph(info["name"], styles["patient_value"])],
        [Paragraph("Age / Gender:", styles["patient_label"]),
         Paragraph(f"{info['age']} Years / {info['gender']}", styles["patient_value"])],
        [Paragraph("Report ID:", styles["patient_label"]),
         Paragraph(info["report_id"], styles["patient_value"])],
    ]
    row2 = [
        [Paragraph("Collection Date:", styles["patient_label"]),
         Paragraph(info["collection_date"], styles["patient_value"])],
        [Paragraph("Report Date:", styles["patient_label"]),
         Paragraph(info["report_date"], styles["patient_value"])],
        [Paragraph("Ref. Doctor:", styles["patient_label"]),
         Paragraph(info["ref_doctor"], styles["patient_value"])],
    ]
    for row in [row1, row2]:
        t = Table([[r[0], r[1], r[2][0], r[2][1],
                    row1[1][0] if row == row2 else row[1][0],
                    row1[1][1] if row == row2 else row[1][1]] for r in [row]],
                  colWidths=[28*mm, 58*mm, 28*mm, 42*mm, 28*mm, 38*mm])
    # Simpler layout:
    pts_data = []
    for lbl, val in [
        ("Patient Name", info["name"]),
        ("Age/Gender", f"{info['age']} Years / {info['gender']}"),
        ("Ref. Doctor", info["ref_doctor"]),
        ("Collection Date", info["collection_date"]),
        ("Report Date", info["report_date"]),
        ("Report ID", info["report_id"]),
        ("Sample Type", info.get("sample_type", "Blood (Venous)")),
        ("Fasting Status", info.get("fasting", "Fasting (12 hrs)")),
    ]:
        pts_data.append([Paragraph(f"<b>{lbl}:</b>", styles["patient_label"]),
                          Paragraph(val, styles["patient_value"])])

    col_data = [pts_data[:4], pts_data[4:]]
    left_t = Table(col_data[0], colWidths=[42*mm, 50*mm])
    right_t = Table(col_data[1], colWidths=[42*mm, 50*mm])
    combined = Table([[left_t, right_t]], colWidths=["50%","50%"])
    combined.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("BACKGROUND", (0,0), (-1,-1), LIGHT_GRAY),
        ("BOX", (0,0), (-1,-1), 0.5, MED_BLUE),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
    ]))
    story.append(combined)
    story.append(Spacer(1, 5*mm))

def build_results_table(story, styles, section_name: str, params: list):
    """
    params: list of dicts with keys: test_name, value, unit, ref_range, flag (H/L/C/N)
    flag: N=normal, H=high, L=low, C=critical
    """
    story.append(Paragraph(section_name, styles["section_head"]))
    data = [["TEST NAME", "RESULT", "UNIT", "REFERENCE RANGE", "FLAG"]]
    for p in params:
        flag = p.get("flag", "N")
        if flag == "C":
            val_para = Paragraph(f"<b>{p['value']} ⚠</b>", styles["high_flag"])
            flag_cell = Paragraph("CRITICAL", styles["high_flag"])
        elif flag == "H":
            val_para = Paragraph(f"<b>{p['value']} H</b>", styles["high_flag"])
            flag_cell = Paragraph("HIGH", styles["high_flag"])
        elif flag == "L":
            val_para = Paragraph(f"<b>{p['value']} L</b>", styles["low_flag"])
            flag_cell = Paragraph("LOW", styles["low_flag"])
        else:
            val_para = Paragraph(str(p["value"]), styles["normal_cell"])
            flag_cell = Paragraph("Normal", ParagraphStyle("nf", fontSize=8.5,
                                   fontName="Helvetica", textColor=GREEN))
        data.append([
            Paragraph(p["test_name"], styles["normal_cell"]),
            val_para,
            Paragraph(p.get("unit",""), styles["normal_cell"]),
            Paragraph(p.get("ref_range",""), styles["normal_cell"]),
            flag_cell
        ])
    col_widths = [70*mm, 25*mm, 22*mm, 52*mm, 18*mm]
    t = Table(data, colWidths=col_widths, repeatRows=1)
    row_styles = [
        ("BACKGROUND", (0,0), (-1,0), NAVY),
        ("TEXTCOLOR", (0,0), (-1,0), WHITE),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 8.5),
        ("ALIGN", (0,0), (-1,0), "CENTER"),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_GRAY]),
        ("GRID", (0,0), (-1,-1), 0.3, colors.HexColor("#CBD5E1")),
        ("BOX", (0,0), (-1,-1), 0.5, MED_BLUE),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("FONTSIZE", (0,1), (-1,-1), 8.5),
    ]
    # Highlight critical rows
    for i, p in enumerate(params, start=1):
        if p.get("flag") == "C":
            row_styles.append(("BACKGROUND", (0,i), (-1,i), colors.HexColor("#FEE2E2")))
        elif p.get("flag") == "H":
            row_styles.append(("BACKGROUND", (0,i), (-1,i), colors.HexColor("#FEF3C7")))
    t.setStyle(TableStyle(row_styles))
    story.append(t)
    story.append(Spacer(1, 4*mm))

def build_footer(story, styles, verified_by, qualification):
    story.append(HRFlowable(width="100%", thickness=0.5, color=MID_GRAY))
    story.append(Spacer(1, 2*mm))
    disclaimer = ("DISCLAIMER: This report is for the information of the treating physician only. "
                  "Clinical correlation is advised. Results should be interpreted with clinical "
                  "context. This report does not constitute a diagnosis.")
    story.append(Paragraph(disclaimer, styles["footer"]))
    story.append(Spacer(1, 2*mm))
    footer_data = [
        [Paragraph("Verified by:", styles["footer"]),
         Paragraph(f"<b>{verified_by}</b>  |  {qualification}", styles["footer"]),
         Paragraph("MedSimplify Demo Report — For Testing Only", styles["footer"])]
    ]
    ft = Table(footer_data, colWidths=["20%","50%","30%"])
    ft.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP")]))
    story.append(ft)

# ═══════════════════════════════════════════════════════════════════════════════
# REPORT 1 — RAJAMMA, 54F — Elevated HbA1c (Concerning)
# ═══════════════════════════════════════════════════════════════════════════════
def generate_rajamma():
    path = os.path.join(OUTPUT_DIR, "rajamma_report.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            rightMargin=15*mm, leftMargin=15*mm,
                            topMargin=12*mm, bottomMargin=15*mm)
    story = []
    s = get_styles()

    build_header(story, s,
        "Apollo Diagnostics — Hyderabad",
        "Plot No. 45, Jubilee Hills, Hyderabad, Telangana — 500033",
        "Tel: 040-2356-7890  |  Email: reports@apollodiag.in  |  NABL Accredited",
        "COMPREHENSIVE BLOOD PANEL REPORT"
    )
    build_patient_info(story, s, {
        "name": "Rajamma Venkataiah",
        "age": "54", "gender": "Female",
        "collection_date": "23-Feb-2026, 7:15 AM",
        "report_date": "23-Feb-2026, 2:30 PM",
        "ref_doctor": "Dr. Krishna Reddy, MD (General Medicine)",
        "report_id": "APL-HYD-20260223-4471",
        "sample_type": "Blood (Venous)",
        "fasting": "Fasting (12 hrs)"
    })

    build_results_table(story, s, "DIABETES PROFILE", [
        {"test_name":"HbA1c (Glycated Hemoglobin)", "value":"7.2", "unit":"%",
         "ref_range":"Normal: 4.0 – 5.6%\nPre-diabetic: 5.7 – 6.4%\nDiabetic: ≥ 6.5%", "flag":"H"},
        {"test_name":"Fasting Blood Glucose", "value":"138", "unit":"mg/dL",
         "ref_range":"Normal: 70 – 100 mg/dL\nPre-diabetic: 100 – 125 mg/dL", "flag":"H"},
        {"test_name":"Postprandial Blood Glucose (2hr)", "value":"214", "unit":"mg/dL",
         "ref_range":"Normal: < 140 mg/dL\nPre-diabetic: 140 – 199 mg/dL", "flag":"H"},
    ])

    build_results_table(story, s, "COMPLETE BLOOD COUNT (CBC)", [
        {"test_name":"Hemoglobin (Hb)", "value":"10.8", "unit":"g/dL",
         "ref_range":"Female: 12.0 – 16.0 g/dL", "flag":"L"},
        {"test_name":"Red Blood Cell Count", "value":"3.9", "unit":"million/mcL",
         "ref_range":"Female: 4.2 – 5.4 million/mcL", "flag":"L"},
        {"test_name":"White Blood Cell Count", "value":"7,200", "unit":"cells/mcL",
         "ref_range":"4,000 – 11,000 cells/mcL", "flag":"N"},
        {"test_name":"Platelet Count", "value":"2,45,000", "unit":"cells/mcL",
         "ref_range":"1,50,000 – 4,00,000 cells/mcL", "flag":"N"},
        {"test_name":"Hematocrit (PCV)", "value":"33.5", "unit":"%",
         "ref_range":"Female: 36.0 – 46.0%", "flag":"L"},
        {"test_name":"MCV", "value":"78.2", "unit":"fL",
         "ref_range":"80.0 – 100.0 fL", "flag":"L"},
    ])

    build_results_table(story, s, "LIPID PROFILE", [
        {"test_name":"Total Cholesterol", "value":"198", "unit":"mg/dL",
         "ref_range":"Desirable: < 200 mg/dL", "flag":"N"},
        {"test_name":"HDL Cholesterol (Good)", "value":"44", "unit":"mg/dL",
         "ref_range":"Female: ≥ 50 mg/dL", "flag":"L"},
        {"test_name":"LDL Cholesterol (Bad)", "value":"128", "unit":"mg/dL",
         "ref_range":"Optimal: < 100 mg/dL\nBorderline High: 100–159 mg/dL", "flag":"H"},
        {"test_name":"Triglycerides", "value":"132", "unit":"mg/dL",
         "ref_range":"Normal: < 150 mg/dL", "flag":"N"},
        {"test_name":"VLDL Cholesterol", "value":"26.4", "unit":"mg/dL",
         "ref_range":"< 30 mg/dL", "flag":"N"},
    ])

    build_results_table(story, s, "THYROID PROFILE", [
        {"test_name":"TSH (Thyroid Stimulating Hormone)", "value":"5.8", "unit":"mIU/L",
         "ref_range":"0.4 – 4.0 mIU/L (Adult)", "flag":"H"},
        {"test_name":"Free T3", "value":"2.9", "unit":"pg/mL",
         "ref_range":"2.0 – 4.4 pg/mL", "flag":"N"},
        {"test_name":"Free T4", "value":"0.9", "unit":"ng/dL",
         "ref_range":"0.8 – 1.8 ng/dL", "flag":"N"},
    ])

    build_results_table(story, s, "VITAMINS & MINERALS", [
        {"test_name":"Vitamin D (25-OH)", "value":"14.2", "unit":"ng/mL",
         "ref_range":"Sufficient: 30 – 100 ng/mL\nInsufficient: 20 – 30 ng/mL\nDeficient: < 20 ng/mL", "flag":"L"},
        {"test_name":"Vitamin B12", "value":"218", "unit":"pg/mL",
         "ref_range":"200 – 900 pg/mL", "flag":"N"},
        {"test_name":"Serum Iron", "value":"58", "unit":"mcg/dL",
         "ref_range":"Female: 60 – 170 mcg/dL", "flag":"L"},
        {"test_name":"Ferritin", "value":"9.2", "unit":"ng/mL",
         "ref_range":"Female: 11 – 307 ng/mL", "flag":"L"},
    ])

    build_footer(story, s, "Dr. Suresh Babu, MD (Pathology)", "MBBS, MD (Pathology), NABL Signatory")
    doc.build(story)
    print(f"✅ Generated: {path}")
    return path

# ═══════════════════════════════════════════════════════════════════════════════
# REPORT 2 — ARJUN SHARMA, 31M — All Normal
# ═══════════════════════════════════════════════════════════════════════════════
def generate_arjun():
    path = os.path.join(OUTPUT_DIR, "arjun_report.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            rightMargin=15*mm, leftMargin=15*mm,
                            topMargin=12*mm, bottomMargin=15*mm)
    story = []
    s = get_styles()

    build_header(story, s,
        "SRL Diagnostics — Pune",
        "Baner Road, Near Balewadi High Street, Pune, Maharashtra — 411045",
        "Tel: 020-6685-4321  |  Email: reports@srldiag.in  |  ISO 15189:2022 Certified",
        "ANNUAL HEALTH CHECK — FULL BODY REPORT"
    )
    build_patient_info(story, s, {
        "name": "Arjun Sharma",
        "age": "31", "gender": "Male",
        "collection_date": "22-Feb-2026, 8:00 AM",
        "report_date": "22-Feb-2026, 5:00 PM",
        "ref_doctor": "Dr. Priyanka Mehta, MBBS (Self-referral — Annual Checkup)",
        "report_id": "SRL-PUN-20260222-8803",
        "sample_type": "Blood (Venous)",
        "fasting": "Fasting (10 hrs)"
    })

    build_results_table(story, s, "COMPLETE BLOOD COUNT (CBC)", [
        {"test_name":"Hemoglobin (Hb)", "value":"15.4", "unit":"g/dL", "ref_range":"Male: 13.5 – 17.5 g/dL", "flag":"N"},
        {"test_name":"Red Blood Cell Count", "value":"5.2", "unit":"million/mcL", "ref_range":"Male: 4.7 – 6.1 million/mcL", "flag":"N"},
        {"test_name":"White Blood Cell Count", "value":"6,800", "unit":"cells/mcL", "ref_range":"4,000 – 11,000 cells/mcL", "flag":"N"},
        {"test_name":"Platelet Count", "value":"2,80,000", "unit":"cells/mcL", "ref_range":"1,50,000 – 4,00,000 cells/mcL", "flag":"N"},
        {"test_name":"Hematocrit (PCV)", "value":"46.2", "unit":"%", "ref_range":"Male: 41 – 53%", "flag":"N"},
        {"test_name":"MCV", "value":"88.5", "unit":"fL", "ref_range":"80.0 – 100.0 fL", "flag":"N"},
        {"test_name":"MCH", "value":"29.6", "unit":"pg", "ref_range":"27.0 – 33.0 pg", "flag":"N"},
        {"test_name":"MCHC", "value":"33.4", "unit":"g/dL", "ref_range":"31.5 – 36.0 g/dL", "flag":"N"},
    ])

    build_results_table(story, s, "DIABETES PROFILE", [
        {"test_name":"HbA1c (Glycated Hemoglobin)", "value":"5.2", "unit":"%", "ref_range":"Normal: 4.0 – 5.6%", "flag":"N"},
        {"test_name":"Fasting Blood Glucose", "value":"88", "unit":"mg/dL", "ref_range":"Normal: 70 – 100 mg/dL", "flag":"N"},
    ])

    build_results_table(story, s, "LIPID PROFILE", [
        {"test_name":"Total Cholesterol", "value":"172", "unit":"mg/dL", "ref_range":"Desirable: < 200 mg/dL", "flag":"N"},
        {"test_name":"HDL Cholesterol (Good)", "value":"52", "unit":"mg/dL", "ref_range":"Male: ≥ 40 mg/dL", "flag":"N"},
        {"test_name":"LDL Cholesterol (Bad)", "value":"98", "unit":"mg/dL", "ref_range":"Optimal: < 100 mg/dL", "flag":"N"},
        {"test_name":"Triglycerides", "value":"112", "unit":"mg/dL", "ref_range":"Normal: < 150 mg/dL", "flag":"N"},
        {"test_name":"VLDL Cholesterol", "value":"22.4", "unit":"mg/dL", "ref_range":"< 30 mg/dL", "flag":"N"},
    ])

    build_results_table(story, s, "LIVER FUNCTION TEST (LFT)", [
        {"test_name":"ALT / SGPT", "value":"28", "unit":"U/L", "ref_range":"Male: 7 – 56 U/L", "flag":"N"},
        {"test_name":"AST / SGOT", "value":"22", "unit":"U/L", "ref_range":"10 – 40 U/L", "flag":"N"},
        {"test_name":"Alkaline Phosphatase (ALP)", "value":"72", "unit":"U/L", "ref_range":"44 – 147 U/L", "flag":"N"},
        {"test_name":"Total Bilirubin", "value":"0.8", "unit":"mg/dL", "ref_range":"0.1 – 1.2 mg/dL", "flag":"N"},
        {"test_name":"Direct Bilirubin", "value":"0.2", "unit":"mg/dL", "ref_range":"0.0 – 0.3 mg/dL", "flag":"N"},
        {"test_name":"Total Protein", "value":"7.2", "unit":"g/dL", "ref_range":"6.0 – 8.3 g/dL", "flag":"N"},
        {"test_name":"Albumin", "value":"4.5", "unit":"g/dL", "ref_range":"3.5 – 5.2 g/dL", "flag":"N"},
    ])

    build_results_table(story, s, "KIDNEY FUNCTION TEST (KFT)", [
        {"test_name":"Serum Creatinine", "value":"0.9", "unit":"mg/dL", "ref_range":"Male: 0.74 – 1.35 mg/dL", "flag":"N"},
        {"test_name":"Blood Urea Nitrogen (BUN)", "value":"14", "unit":"mg/dL", "ref_range":"7 – 20 mg/dL", "flag":"N"},
        {"test_name":"Uric Acid", "value":"5.4", "unit":"mg/dL", "ref_range":"Male: 3.4 – 7.0 mg/dL", "flag":"N"},
        {"test_name":"eGFR (Estimated)", "value":">90", "unit":"mL/min/1.73m²", "ref_range":"Normal: ≥ 90", "flag":"N"},
    ])

    build_results_table(story, s, "VITAMINS & THYROID", [
        {"test_name":"TSH (Thyroid Stimulating Hormone)", "value":"2.1", "unit":"mIU/L", "ref_range":"0.4 – 4.0 mIU/L", "flag":"N"},
        {"test_name":"Vitamin D (25-OH)", "value":"38.5", "unit":"ng/mL", "ref_range":"Sufficient: 30 – 100 ng/mL", "flag":"N"},
        {"test_name":"Vitamin B12", "value":"485", "unit":"pg/mL", "ref_range":"200 – 900 pg/mL", "flag":"N"},
    ])

    build_footer(story, s, "Dr. Anjali Kulkarni, MD (Pathology)", "MBBS, MD (Pathology), ISO Signatory")
    doc.build(story)
    print(f"✅ Generated: {path}")
    return path

# ═══════════════════════════════════════════════════════════════════════════════
# REPORT 3 — KIRAN BABU, 67M — Multiple Critical Values
# ═══════════════════════════════════════════════════════════════════════════════
def generate_critical():
    path = os.path.join(OUTPUT_DIR, "critical_report.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            rightMargin=15*mm, leftMargin=15*mm,
                            topMargin=12*mm, bottomMargin=15*mm)
    story = []
    s = get_styles()

    build_header(story, s,
        "Yashoda Hospitals — Emergency Diagnostics",
        "Secunderabad, Hyderabad, Telangana — 500003 | 24/7 Emergency Lab",
        "Tel: 040-4567-8900  |  Emergency Hotline: 040-4567-8911  |  NABL Accredited",
        "EMERGENCY DIAGNOSTIC PANEL — PRIORITY REPORT"
    )
    build_patient_info(story, s, {
        "name": "Kiran Kumar Babu",
        "age": "67", "gender": "Male",
        "collection_date": "24-Feb-2026, 11:45 PM",
        "report_date": "25-Feb-2026, 1:30 AM",
        "ref_doctor": "Dr. Ramana Rao, MD (Emergency Medicine) — EMERGENCY REFERRAL",
        "report_id": "YSH-HYD-20260224-EMRG-0091",
        "sample_type": "Blood (Venous — Emergency Draw)",
        "fasting": "Unknown / Emergency"
    })

    build_results_table(story, s, "⚠ CRITICAL — DIABETES & METABOLIC PANEL", [
        {"test_name":"HbA1c (Glycated Hemoglobin)", "value":"11.4", "unit":"%",
         "ref_range":"Normal: 4.0 – 5.6%\nDiabetic: ≥ 6.5%\nCRITICAL: ≥ 9.0%", "flag":"C"},
        {"test_name":"Random Blood Glucose", "value":"342", "unit":"mg/dL",
         "ref_range":"Normal: 70 – 140 mg/dL (random)\nCRITICAL: > 300 mg/dL", "flag":"C"},
        {"test_name":"Fasting Blood Glucose", "value":"298", "unit":"mg/dL",
         "ref_range":"Normal: 70 – 100 mg/dL", "flag":"C"},
    ])

    build_results_table(story, s, "⚠ CRITICAL — COMPLETE BLOOD COUNT", [
        {"test_name":"Hemoglobin (Hb)", "value":"6.2", "unit":"g/dL",
         "ref_range":"Male: 13.5 – 17.5 g/dL\nCRITICAL: < 7.0 g/dL", "flag":"C"},
        {"test_name":"White Blood Cell Count", "value":"18,500", "unit":"cells/mcL",
         "ref_range":"4,000 – 11,000 cells/mcL\nCRITICAL: > 30,000", "flag":"H"},
        {"test_name":"Platelet Count", "value":"42,000", "unit":"cells/mcL",
         "ref_range":"1,50,000 – 4,00,000 cells/mcL\nCRITICAL: < 50,000", "flag":"C"},
        {"test_name":"Hematocrit (PCV)", "value":"19.5", "unit":"%",
         "ref_range":"Male: 41 – 53%\nCRITICAL: < 24%", "flag":"C"},
        {"test_name":"Red Blood Cell Count", "value":"2.1", "unit":"million/mcL",
         "ref_range":"Male: 4.7 – 6.1 million/mcL\nCRITICAL: < 3.0", "flag":"C"},
    ])

    build_results_table(story, s, "⚠ KIDNEY FUNCTION TEST (CRITICAL)", [
        {"test_name":"Serum Creatinine", "value":"4.8", "unit":"mg/dL",
         "ref_range":"Male: 0.74 – 1.35 mg/dL\nCRITICAL: > 3.0 mg/dL", "flag":"C"},
        {"test_name":"Blood Urea Nitrogen (BUN)", "value":"89", "unit":"mg/dL",
         "ref_range":"Normal: 7 – 20 mg/dL\nCRITICAL: > 100 mg/dL", "flag":"H"},
        {"test_name":"eGFR (Estimated)", "value":"11", "unit":"mL/min/1.73m²",
         "ref_range":"Normal: ≥ 90\nKidney Failure: < 15", "flag":"C"},
        {"test_name":"Uric Acid", "value":"9.8", "unit":"mg/dL",
         "ref_range":"Male: 3.4 – 7.0 mg/dL\nCRITICAL: > 9.0 mg/dL", "flag":"C"},
        {"test_name":"Sodium", "value":"128", "unit":"mEq/L",
         "ref_range":"Normal: 136 – 145 mEq/L\nCRITICAL: < 125 mEq/L", "flag":"H"},
        {"test_name":"Potassium", "value":"6.1", "unit":"mEq/L",
         "ref_range":"Normal: 3.5 – 5.0 mEq/L\nCRITICAL: > 6.5 mEq/L", "flag":"H"},
    ])

    build_results_table(story, s, "LIPID PROFILE (HIGH RISK)", [
        {"test_name":"Total Cholesterol", "value":"268", "unit":"mg/dL",
         "ref_range":"Desirable: < 200 mg/dL\nHigh: ≥ 240 mg/dL", "flag":"H"},
        {"test_name":"LDL Cholesterol (Bad)", "value":"188", "unit":"mg/dL",
         "ref_range":"Optimal: < 100 mg/dL\nVery High: ≥ 190 mg/dL", "flag":"H"},
        {"test_name":"Triglycerides", "value":"420", "unit":"mg/dL",
         "ref_range":"Normal: < 150 mg/dL\nVery High: ≥ 500 mg/dL", "flag":"H"},
        {"test_name":"HDL Cholesterol (Good)", "value":"28", "unit":"mg/dL",
         "ref_range":"Male: ≥ 40 mg/dL\nCRITICAL LOW: < 35 mg/dL", "flag":"C"},
    ])

    build_results_table(story, s, "INFLAMMATION MARKERS", [
        {"test_name":"C-Reactive Protein (CRP)", "value":"48.2", "unit":"mg/L",
         "ref_range":"Normal: < 5.0 mg/L\nCRITICAL: > 50.0 mg/L", "flag":"H"},
        {"test_name":"ESR (Erythrocyte Sedimentation Rate)", "value":"88", "unit":"mm/hr",
         "ref_range":"Male > 50 yrs: < 20 mm/hr\nCRITICAL: > 60 mm/hr", "flag":"C"},
    ])

    build_footer(story, s, "Dr. Meenakshi Rao, MD (Pathology) — EMERGENCY PRIORITY",
                  "MBBS, MD (Pathology) | NABL Signatory | ⚠ Immediate clinical attention advised")
    doc.build(story)
    print(f"✅ Generated: {path}")
    return path

if __name__ == "__main__":
    print("Generating MedSimplify demo reports...")
    generate_rajamma()
    generate_arjun()
    generate_critical()
    print("\n✅ All 3 demo reports generated in demo_reports/ folder")
