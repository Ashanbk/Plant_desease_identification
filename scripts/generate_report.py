"""
Generates the VTU / T. John Institute of Technology Mini Project Report
for AgriShield AI (Plant Disease Identification Using Deep Learning and Web-Based Image Classification)
in both print-ready PDF and editable DOCX formats, matching the academic structure and layout.
"""

import json
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    Image as RLImage,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
    Frame,
)
from reportlab.platypus.doctemplate import BaseDocTemplate
from reportlab.platypus.tableofcontents import TableOfContents

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRICS_PATH = os.path.join(BASE_DIR, "models", "evaluation_metrics.json")
TMP_DIR = os.path.join(BASE_DIR, ".tmp", "report_assets")
os.makedirs(TMP_DIR, exist_ok=True)

PDF_OUT = os.path.join(BASE_DIR, "AgriShield_AI_Mini_Project_Report.pdf")
DOCX_OUT = os.path.join(BASE_DIR, "AgriShield_AI_Mini_Project_Report.docx")

# Load exact evaluation metrics
with open(METRICS_PATH, "r", encoding="utf-8") as f:
    METRICS = json.load(f)


def generate_charts():
    """Generate crisp Matplotlib charts from models/evaluation_metrics.json."""
    hist = METRICS["history"]
    epochs = [1, 2, 3, 4]

    # 1. Learning curves
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.6), dpi=220)
    ax1.plot(epochs, hist["train_loss"], marker="o", color="#15803d", linewidth=2.2, label="Train Loss")
    ax1.plot(epochs, hist["val_loss"], marker="s", color="#0284c7", linewidth=2.2, linestyle="--", label="Validation Loss")
    ax1.set_title("Cross-Entropy Loss Across Epochs", fontsize=10.5, fontweight="bold", color="#1b365d")
    ax1.set_xlabel("Epoch", fontsize=9)
    ax1.set_ylabel("Loss", fontsize=9)
    ax1.set_xticks(epochs)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(fontsize=8.5)

    ax2.plot(epochs, hist["train_acc"], marker="o", color="#15803d", linewidth=2.2, label="Train Accuracy (%)")
    ax2.plot(epochs, hist["val_acc"], marker="s", color="#0284c7", linewidth=2.2, linestyle="--", label="Validation Accuracy (%)")
    ax2.set_title("Classification Accuracy Across Epochs", fontsize=10.5, fontweight="bold", color="#1b365d")
    ax2.set_xlabel("Epoch", fontsize=9)
    ax2.set_ylabel("Accuracy (%)", fontsize=9)
    ax2.set_xticks(epochs)
    ax2.set_ylim(45, 100)
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend(fontsize=8.5)

    plt.tight_layout()
    curves_path = os.path.join(TMP_DIR, "learning_curves.png")
    fig.savefig(curves_path, bbox_inches="tight")
    plt.close(fig)

    # 2. Confusion matrix heatmap
    cm = np.array(METRICS["confusion_matrix"])
    short_labels = [
        "Pep_Bact", "Pep_Hlth", "Pot_EB", "Pot_LB", "Pot_Hlth",
        "Tom_Bact", "Tom_EB", "Tom_LB", "Tom_Mold", "Tom_Sept",
        "Tom_Mite", "Tom_Targ", "Tom_TYLCV", "Tom_ToMV", "Tom_Hlth"
    ]
    fig, ax = plt.subplots(figsize=(8.6, 6.2), dpi=220)
    im = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Greens)
    ax.figure.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set(
        xticks=np.arange(len(short_labels)),
        yticks=np.arange(len(short_labels)),
        xticklabels=short_labels,
        yticklabels=short_labels,
        title="15-Class Confusion Matrix on Held-Out Test Set (n = 360)",
        ylabel="Actual True Class",
        xlabel="Predicted Class",
    )
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor", fontsize=7.5)
    plt.setp(ax.get_yticklabels(), fontsize=7.5)

    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            val = cm[i, j]
            if val > 0:
                ax.text(
                    j, i, str(val),
                    ha="center", va="center", fontsize=7.5, fontweight="bold",
                    color="white" if val > thresh else "#14291d",
                )

    plt.tight_layout()
    cm_path = os.path.join(TMP_DIR, "confusion_matrix.png")
    fig.savefig(cm_path, bbox_inches="tight")
    plt.close(fig)

    return curves_path, cm_path


# Colors matching the reference VTU report palette
NAVY = colors.HexColor("#1B3B5F")
SLATE = colors.HexColor("#334155")
LIGHT_HEADER_BG = colors.HexColor("#D9EAF5")
CODE_BG = colors.HexColor("#F1F5F9")
BORDER_GRAY = colors.HexColor("#94A3B8")
DARK_TEXT = colors.HexColor("#1E293B")
MUTED_TEXT = colors.HexColor("#64748B")


class ReportDocTemplate(BaseDocTemplate):
    """Custom BaseDocTemplate with cover template (no header/footer) and body template."""

    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        frame_cover = Frame(
            self.leftMargin, self.bottomMargin, self.width, self.height, id="cover_frame"
        )
        frame_body = Frame(
            self.leftMargin, self.bottomMargin, self.width, self.height, id="body_frame"
        )
        self.addPageTemplates([
            PageTemplate(id="cover", frames=[frame_cover], onPage=self._draw_cover),
            PageTemplate(id="body", frames=[frame_body], onPage=self._draw_body),
        ])

    def _draw_cover(self, canvas, doc):
        pass

    def _draw_body(self, canvas, doc):
        canvas.saveState()
        # Running Header
        canvas.setFont("Helvetica", 7.8)
        canvas.setFillColor(MUTED_TEXT)
        canvas.drawCentredString(
            A4[0] / 2.0,
            A4[1] - 18 * mm,
            "T. JOHN INSTITUTE OF TECHNOLOGY | DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING",
        )
        # Bottom-left page number matching sample report
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(DARK_TEXT)
        canvas.drawString(self.leftMargin, 15 * mm, str(doc.page))
        canvas.restoreState()

    def afterFlowable(self, flowable):
        """Register chapter headings, subheadings, figures, and tables for TOC."""
        if isinstance(flowable, Paragraph):
            text = flowable.getPlainText()
            style_name = flowable.style.name
            if style_name == "ChapterTitle":
                self.notify("TOCEntry", (0, text, self.page))
            elif style_name == "FrontTitle":
                self.notify("TOCEntry", (0, text, self.page))
            elif style_name == "SectionHeading":
                self.notify("TOCEntry", (1, text, self.page))
            elif style_name == "FigureCaption":
                self.notify("LOFEntry", (0, text, self.page))
            elif style_name == "TableCaption":
                self.notify("LOTEntry", (0, text, self.page))


class CaptionsIndex(TableOfContents):
    """Reusable TOC-like index for Figures or Tables notifications."""

    def __init__(self, notify_kind="LOFEntry", **kwargs):
        super().__init__(**kwargs)
        self._notify_kind = notify_kind

    def notify(self, kind, stuff):
        if kind == self._notify_kind:
            self.addEntry(*stuff)


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="CoverUni", fontName="Times-Bold", fontSize=14, leading=18,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name="CoverSub", fontName="Times-Roman", fontSize=10.5, leading=14,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name="CoverInst", fontName="Times-Bold", fontSize=12.5, leading=16,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name="CoverDept", fontName="Times-Bold", fontSize=10.5, leading=14,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceAfter=14
    ))
    styles.add(ParagraphStyle(
        name="CoverMini", fontName="Times-Roman", fontSize=12, leading=15,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceAfter=8
    ))
    styles.add(ParagraphStyle(
        name="CoverProject", fontName="Helvetica-Bold", fontSize=22, leading=26,
        alignment=TA_CENTER, textColor=NAVY, spaceAfter=8
    ))
    styles.add(ParagraphStyle(
        name="CoverProjectSub", fontName="Times-Bold", fontSize=11.5, leading=15,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceAfter=14
    ))
    styles.add(ParagraphStyle(
        name="CoverBody", fontName="Times-Roman", fontSize=10.5, leading=14,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CoverBold", fontName="Times-Bold", fontSize=11, leading=15,
        alignment=TA_CENTER, textColor=DARK_TEXT, spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name="DraftNote", fontName="Times-Roman", fontSize=8.5, leading=12,
        alignment=TA_CENTER, textColor=SLATE, spaceBefore=10
    ))

    # Front Matter & Chapter Titles
    styles.add(ParagraphStyle(
        name="FrontTitle", fontName="Helvetica-Bold", fontSize=16, leading=20,
        alignment=TA_CENTER, textColor=NAVY, spaceBefore=4, spaceAfter=14
    ))
    styles.add(ParagraphStyle(
        name="ChapterTitle", fontName="Helvetica-Bold", fontSize=16, leading=20,
        alignment=TA_CENTER, textColor=NAVY, spaceBefore=4, spaceAfter=14
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading", fontName="Helvetica-Bold", fontSize=12, leading=16,
        alignment=TA_LEFT, textColor=NAVY, spaceBefore=12, spaceAfter=5, keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        name="ReportBody", fontName="Times-Roman", fontSize=10.5, leading=15,
        alignment=TA_JUSTIFY, textColor=DARK_TEXT, spaceAfter=7
    ))
    styles.add(ParagraphStyle(
        name="ReportBullet", fontName="Times-Roman", fontSize=10.5, leading=14.5,
        alignment=TA_LEFT, textColor=DARK_TEXT, leftIndent=18, firstLineIndent=-10, spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name="TableHeader", fontName="Times-Bold", fontSize=9.5, leading=12,
        alignment=TA_CENTER, textColor=DARK_TEXT
    ))
    styles.add(ParagraphStyle(
        name="TableCell", fontName="Times-Roman", fontSize=9.2, leading=12.5,
        alignment=TA_LEFT, textColor=DARK_TEXT
    ))
    styles.add(ParagraphStyle(
        name="TableCellCenter", fontName="Times-Roman", fontSize=9.2, leading=12.5,
        alignment=TA_CENTER, textColor=DARK_TEXT
    ))
    styles.add(ParagraphStyle(
        name="FigureCaption", fontName="Times-Roman", fontSize=9.5, leading=13,
        alignment=TA_LEFT, textColor=DARK_TEXT, spaceBefore=4, spaceAfter=10
    ))
    styles.add(ParagraphStyle(
        name="TableCaption", fontName="Times-Bold", fontSize=9.5, leading=13,
        alignment=TA_LEFT, textColor=DARK_TEXT, spaceBefore=8, spaceAfter=4, keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        name="CodeBlock", fontName="Courier", fontSize=8.5, leading=11.5,
        textColor=DARK_TEXT, backColor=CODE_BG, borderColor=BORDER_GRAY,
        borderWidth=0.5, borderPadding=6
    ))
    styles.add(ParagraphStyle(
        name="RefItem", fontName="Times-Roman", fontSize=9.8, leading=13.8,
        alignment=TA_LEFT, textColor=DARK_TEXT, leftIndent=22, firstLineIndent=-22, spaceAfter=5
    ))
    return styles


def make_table(data, col_widths, styles, center_cols=None):
    """Build a crisp academic table matching the light-blue/slate style of the reference PDF."""
    center_cols = set(center_cols or [])
    formatted = []
    for r_idx, row in enumerate(data):
        row_cells = []
        for c_idx, val in enumerate(row):
            if r_idx == 0:
                row_cells.append(Paragraph(str(val), styles["TableHeader"]))
            else:
                st_name = "TableCellCenter" if c_idx in center_cols else "TableCell"
                row_cells.append(Paragraph(str(val), styles[st_name]))
        formatted.append(row_cells)

    tbl = Table(formatted, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT_HEADER_BG),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ]))
    return tbl


def make_diagram_box(lines_text, styles):
    """Render an ASCII architecture/sequence diagram inside a shaded bordered box."""
    pre = Preformatted(lines_text, ParagraphStyle(
        name="DiagPre", fontName="Courier", fontSize=8.3, leading=11.5, textColor=DARK_TEXT
    ))
    tbl = Table([[pre]], colWidths=[470])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("LINEBEFORE", (0, 0), (0, -1), 3, BORDER_GRAY),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    return tbl


def build_pdf(curves_path, cm_path):
    styles = build_styles()
    doc = ReportDocTemplate(
        PDF_OUT,
        pagesize=A4,
        leftMargin=22 * mm,
        rightMargin=22 * mm,
        topMargin=25 * mm,
        bottomMargin=22 * mm,
    )

    story = []

    # ==================== PAGE 1: COVER PAGE ====================
    story.append(Spacer(1, 8))
    story.append(Paragraph("VISVESVARAYA TECHNOLOGICAL UNIVERSITY", styles["CoverUni"]))
    story.append(Paragraph("Jnana Sangama, Belagavi - 590018, Karnataka, India", styles["CoverSub"]))
    story.append(Spacer(1, 8))
    story.append(Paragraph("T. JOHN INSTITUTE OF TECHNOLOGY", styles["CoverInst"]))
    story.append(Paragraph(
        "(Affiliated to Visvesvaraya Technological University)<br/>"
        "No. 86/1, Gottigere, Bannerghatta Road, Bengaluru - 560083",
        styles["CoverSub"],
    ))
    story.append(Spacer(1, 8))
    story.append(Paragraph("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", styles["CoverDept"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph("MINI PROJECT REPORT ON", styles["CoverMini"]))
    story.append(Paragraph("AGRISHIELD AI", styles["CoverProject"]))
    story.append(Paragraph(
        "PLANT DISEASE IDENTIFICATION USING DEEP LEARNING AND WEB-BASED IMAGE CLASSIFICATION",
        styles["CoverProjectSub"],
    ))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "Submitted in partial fulfillment of the requirements for the award of the degree of",
        styles["CoverBody"],
    ))
    story.append(Paragraph(
        "BACHELOR OF ENGINEERING IN<br/>COMPUTER SCIENCE AND ENGINEERING",
        styles["CoverBold"],
    ))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Submitted by", styles["CoverBody"]))
    story.append(Paragraph(
        "AASHRITHA RAJENDRA &nbsp;&nbsp;(USN: [To be completed])<br/>"
        "ASHAN B KADADI &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(USN: [To be completed])<br/>"
        "ANKITA PATRA &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(USN: [To be completed])<br/>"
        "ANKESH VERMA &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(USN: [To be completed])",
        styles["CoverBold"],
    ))
    story.append(Spacer(1, 14))
    story.append(Paragraph(
        "Under the guidance of<br/><b>[Project Guide Name]</b><br/>"
        "[Designation], Department of Computer Science and Engineering",
        styles["CoverBody"],
    ))
    story.append(Spacer(1, 16))
    story.append(Paragraph("Academic Year 2026-2027", styles["CoverBody"]))
    story.append(Spacer(1, 14))
    story.append(Paragraph(
        "DRAFT FOR ACADEMIC REVIEW — institutional details, USNs, signatures and approval must be verified by the department.",
        styles["DraftNote"],
    ))

    story.append(NextPageTemplate("body"))
    story.append(PageBreak())

    # ==================== PAGE 2: CERTIFICATE ====================
    story.append(Paragraph("CERTIFICATE", styles["FrontTitle"]))
    story.append(Paragraph(
        "Certified that the mini project report entitled <b>“AGRISHIELD AI — PLANT DISEASE "
        "IDENTIFICATION USING DEEP LEARNING AND WEB-BASED IMAGE CLASSIFICATION”</b> is the "
        "bonafide work carried out by <b>Aashritha Rajendra</b>, <b>Ashan B Kadadi</b>, "
        "<b>Ankita Patra</b>, and <b>Ankesh Verma</b>, students of the Department of Computer "
        "Science and Engineering, T. John Institute of Technology, Bengaluru, in partial fulfillment "
        "for the award of Bachelor of Engineering in Computer Science and Engineering from "
        "Visvesvaraya Technological University, Belagavi, during academic year 2026-2027.",
        styles["ReportBody"],
    ))
    story.append(Paragraph(
        "This is a draft for academic review, not institutional approval. Completion, corrections, "
        "USNs, signatures and acceptance must be confirmed by the project guide and department.",
        styles["ReportBody"],
    ))
    story.append(Spacer(1, 14))

    cert_table = Table(
        [
            [
                Paragraph("<b>Project Guide</b><br/><br/>Name: [To be completed]<br/>Signature: _____________", styles["TableCell"]),
                Paragraph("<b>Project Coordinator</b><br/><br/>Name: [To be completed]<br/>Signature: _____________", styles["TableCell"]),
                Paragraph("<b>Head of Department</b><br/><br/>Name: [To be completed]<br/>Signature: _____________", styles["TableCell"]),
            ]
        ],
        colWidths=[156, 156, 156],
    )
    cert_table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER_GRAY),
        ("INNERGRID", (0, 0), (-1, -1), 0.6, BORDER_GRAY),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(cert_table)
    story.append(Spacer(1, 14))
    place_tbl = Table(
        [[Paragraph("Place:<br/>Date: ___________________", styles["TableCell"]),
          Paragraph("Bengaluru", ParagraphStyle("R", parent=styles["TableCell"], alignment=TA_RIGHT))]],
        colWidths=[234, 234],
    )
    story.append(place_tbl)
    story.append(PageBreak())

    # ==================== PAGE 3: DECLARATION ====================
    story.append(Paragraph("DECLARATION", styles["FrontTitle"]))
    story.append(Paragraph(
        "We, <b>Aashritha Rajendra</b>, <b>Ashan B Kadadi</b>, <b>Ankita Patra</b>, and "
        "<b>Ankesh Verma</b>, declare that this mini project report, entitled <b>“AGRISHIELD AI "
        "— PLANT DISEASE IDENTIFICATION USING DEEP LEARNING AND WEB-BASED IMAGE CLASSIFICATION”</b>, "
        "is prepared for academic submission in partial fulfillment of the requirements for the degree "
        "of Bachelor of Engineering in Computer Science and Engineering from Visvesvaraya Technological "
        "University, Belagavi.",
        styles["ReportBody"],
    ))
    story.append(Paragraph(
        "The implementation, model evaluation metrics, and test outcomes described in this draft are "
        "based directly on the project repository and the validation commands recorded herein. External "
        "research and dataset material are identified in the references. This declaration is for the "
        "students to review and sign; it does not assert independent institutional verification.",
        styles["ReportBody"],
    ))
    story.append(Spacer(1, 36))
    decl_place = Table(
        [[Paragraph("Place:<br/>Date:", styles["TableCell"]),
          Paragraph("Bengaluru<br/>___________________", ParagraphStyle("R2", parent=styles["TableCell"], alignment=TA_RIGHT))]],
        colWidths=[234, 234],
    )
    story.append(decl_place)
    story.append(Spacer(1, 30))
    sig_tbl = Table(
        [[Paragraph("Signatures:<br/><br/>1. Aashritha Rajendra<br/>2. Ashan B Kadadi<br/>3. Ankita Patra<br/>4. Ankesh Verma", styles["TableCell"]),
          Paragraph("<br/><br/>___________________<br/>___________________<br/>___________________<br/>___________________", ParagraphStyle("R3", parent=styles["TableCell"], alignment=TA_RIGHT))]],
        colWidths=[234, 234],
    )
    story.append(sig_tbl)
    story.append(PageBreak())

    # ==================== PAGE 4: ABSTRACT ====================
    story.append(Paragraph("ABSTRACT", styles["FrontTitle"]))
    story.append(Paragraph(
        "AgriShield AI is a locally hosted deep learning and web-based plant disease identification "
        "prototype developed to assist preliminary crop-health screening and treatment planning. Using "
        "the PlantVillage leaf image repository (20,639 curated images extracted from the project archive "
        "across 15 classes spanning Bell Pepper, Potato, and Tomato), the system classifies uploaded or "
        "camera-captured leaf photographs into specific healthy and diseased categories. The solution "
        "provides dual browser interfaces—a clean green-and-white multipage Streamlit application with "
        "top navigation and an alternate FastAPI + Tailwind HTML5 web client—paired with an SQLite "
        "database for persistent scan history.",
        styles["ReportBody"],
    ))
    story.append(Paragraph(
        "The classification engine adapts a pre-trained MobileNetV2 convolutional neural network via "
        "PyTorch transfer learning, freezing early feature extraction layers and fine-tuning upper "
        "convolutional blocks alongside a custom fully connected classifier head. Input images are "
        "resized to 224 x 224 pixels, normalized using ImageNet channel statistics, and mapped to "
        "top-3 probability predictions. Each predicted class is linked to an offline agronomic "
        "knowledge base specifying pathogen identity, severity, visible symptoms, biological causes, "
        "organic remedies, targeted chemical treatments, and preventive cultural measures.",
        styles["ReportBody"],
    ))
    story.append(Paragraph(
        "Trained on a balanced split of 1,440 images (96 per class) for 4 epochs and evaluated on 360 "
        "held-out test images (24 per class), the fine-tuned model achieved 94.17% overall accuracy, "
        "94.36% macro precision, 94.17% macro recall, and 94.16% macro F1-score. Automated FastAPI "
        "endpoint tests and Streamlit Agent API checks across all five application pages completed "
        "without runtime errors. AgriShield AI is an educational prototype intended to support, rather "
        "than replace, laboratory testing or professional agricultural extension diagnosis.",
        styles["ReportBody"],
    ))
    story.append(Paragraph(
        "<b>Keywords:</b> Plant Disease Identification, Deep Learning, Convolutional Neural Networks, "
        "Transfer Learning, MobileNetV2, PlantVillage Dataset, Streamlit, FastAPI, SQLite.",
        styles["ReportBody"],
    ))
    story.append(PageBreak())

    # ==================== PAGE 5: ACKNOWLEDGEMENT ====================
    story.append(Paragraph("ACKNOWLEDGEMENT", styles["FrontTitle"]))
    story.append(Paragraph(
        "We express our sincere gratitude to the faculty and staff of the Department of Computer Science "
        "and Engineering, T. John Institute of Technology, for providing the academic environment, "
        "encouragement, and technical guidance that made this mini project possible. We are thankful "
        "to our project guide and project coordinator for their continuous review and constructive "
        "suggestions; their names should be completed after confirmation with the department.",
        styles["ReportBody"],
    ))
    story.append(Paragraph(
        "We gratefully acknowledge the PlantVillage open-access initiative (Hughes and Salathé, 2015; "
        "Mohanty et al., 2016) for curating and sharing the plant health image repository, as well as "
        "the maintainers of PyTorch, Torchvision, Streamlit, FastAPI, Scikit-learn, and SQLite. We also "
        "thank our families and peers for their steady support throughout the project.",
        styles["ReportBody"],
    ))
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "<b>AASHRITHA RAJENDRA<br/>ASHAN B KADADI<br/>ANKITA PATRA<br/>ANKESH VERMA</b>",
        styles["CoverBold"],
    ))
    story.append(PageBreak())

    # ==================== PAGES 6-7: TABLE OF CONTENTS ====================
    story.append(Paragraph("TABLE OF CONTENTS", styles["FrontTitle"]))
    toc = TableOfContents()
    toc.dotsMinLevel = 0
    toc.levelStyles = [
        ParagraphStyle(fontName="Times-Bold", fontSize=10.5, name="TOC0", leftIndent=0, firstLineIndent=0, spaceBefore=4, leading=14),
        ParagraphStyle(fontName="Times-Roman", fontSize=10, name="TOC1", leftIndent=18, firstLineIndent=0, spaceBefore=1, leading=13),
    ]
    story.append(toc)
    story.append(PageBreak())

    # ==================== PAGE 8: LIST OF FIGURES AND TABLES ====================
    story.append(Paragraph("LIST OF FIGURES AND TABLES", styles["FrontTitle"]))
    story.append(Paragraph("<b>Figures</b>", styles["SectionHeading"]))
    lof = CaptionsIndex(notify_kind="LOFEntry")
    lof.dotsMinLevel = 0
    lof.levelStyles = [
        ParagraphStyle(fontName="Times-Roman", fontSize=10, name="LOF0", leftIndent=0, firstLineIndent=0, spaceBefore=2, leading=13.5),
    ]
    story.append(lof)
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Tables</b>", styles["SectionHeading"]))
    lot = CaptionsIndex(notify_kind="LOTEntry")
    lot.dotsMinLevel = 0
    lot.levelStyles = [
        ParagraphStyle(fontName="Times-Roman", fontSize=10, name="LOT0", leftIndent=0, firstLineIndent=0, spaceBefore=2, leading=13.5),
    ]
    story.append(lot)
    story.append(PageBreak())

    # ==================== CHAPTER 1 — INTRODUCTION ====================
    story.append(Paragraph("CHAPTER 1 — INTRODUCTION", styles["ChapterTitle"]))

    story.append(Paragraph("1.1 Background", styles["SectionHeading"]))
    story.append(Paragraph(
        "Agriculture underpins food security and rural livelihoods, yet infectious plant diseases "
        "regularly reduce potential crop yields by substantial margins when left undetected. Traditional "
        "field diagnosis relies on human visual inspection of spots, discoloration, mold growth, or "
        "leaf distortion, or on laboratory assays that are slow and costly to access. Recent advances "
        "in convolutional neural networks (CNNs) enable automated visual screening directly from leaf "
        "photographs captured by everyday smartphones and webcams.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("1.2 Motivation", styles["SectionHeading"]))
    story.append(Paragraph(
        "While raw image classifiers output only a category label, growers and students also need "
        "understandable guidance on what the detected condition means and how to respond safely. This "
        "project pairs a lightweight transfer-learning CNN (MobileNetV2) with an accessible web UI, "
        "structured symptom explanations, organic and chemical control options, and a persistent "
        "diagnostic history—while clearly documenting real-world generalization boundaries.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("1.3 Objectives", styles["SectionHeading"]))
    objectives = [
        "Extract and organize the PlantVillage leaf dataset (20,639 images across 15 classes) from archive.zip.",
        "Train and evaluate a MobileNetV2 transfer learning classifier on balanced training and held-out test splits.",
        "Build a Python inference engine returning predicted condition, confidence score, and top-3 differential matches.",
        "Link every supported class to a curated agronomic knowledge base detailing symptoms, causes, and remedies.",
        "Provide an easy-to-use Streamlit top-navigation web app and a FastAPI REST backend with SQLite scan history.",
        "Evaluate the classifier using overall accuracy, precision, recall, F1-score, and a 15-class confusion matrix.",
    ]
    for obj in objectives:
        story.append(Paragraph(f"• {obj}", styles["ReportBullet"]))

    story.append(Paragraph("1.4 Scope", styles["SectionHeading"]))
    story.append(Paragraph(
        "The system covers 15 leaf health and disease categories across three major crops: Bell Pepper "
        "(2 classes), Potato (3 classes), and Tomato (10 classes). Features include image upload, "
        "browser camera capture, one-click demo sample testing, top-3 confidence visualization, "
        "downloadable diagnostic text prescriptions, a searchable disease encyclopedia, SQLite scan "
        "logging, and an evaluation metrics dashboard. Excluded are real-time field drone telemetry, "
        "multi-user authentication, soil nutrient spectroscopy, and autonomous pesticide dosing.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("1.5 System Overview", styles["SectionHeading"]))
    story.append(Paragraph(
        "A user selects or captures a leaf image in the Streamlit frontend (or FastAPI web client). "
        "The image is resized to 224 x 224 pixels, normalized, and passed through the cached PyTorch "
        "MobileNetV2 model. The predicted label is enriched with structured remedies from the local "
        "knowledge dictionary, persisted to SQLite (data/scans_history.db), and rendered alongside "
        "confidence bars and downloadable prescription notes.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("1.6 Report Organization", styles["SectionHeading"]))
    story.append(Paragraph(
        "Chapter 2 surveys prior literature and platforms; Chapter 3 defines the problem statement and "
        "feasibility; Chapter 4 specifies requirements; Chapter 5 presents architecture, modules, and "
        "data flow; Chapter 6 details implementation; Chapter 7 documents testing; Chapter 8 discusses "
        "experimental results; and Chapter 9 concludes with limitations and future enhancements.",
        styles["ReportBody"],
    ))
    story.append(PageBreak())

    # ==================== CHAPTER 2 — LITERATURE SURVEY ====================
    story.append(Paragraph("CHAPTER 2 — LITERATURE SURVEY", styles["ChapterTitle"]))

    story.append(Paragraph("2.1 Automated Plant Disease Identification and PlantVillage", styles["SectionHeading"]))
    story.append(Paragraph(
        "Hughes and Salathé (2015) introduced the PlantVillage open-access repository of over 50,000 "
        "expert-curated leaf images collected under controlled conditions across 14 crop species [1]. "
        "Earlier computer vision pipelines relied on hand-crafted texture or color features (such as "
        "SIFT, HOG, or SURF) paired with support vector machines, which struggled to scale across "
        "diverse pathogens and leaf morphologies [2].",
        styles["ReportBody"],
    ))

    story.append(Paragraph("2.2 Convolutional Neural Networks and Transfer Learning", styles["SectionHeading"]))
    story.append(Paragraph(
        "Mohanty, Hughes, and Salathé (2016) demonstrated end-to-end deep CNN classification on "
        "PlantVillage using AlexNet and GoogLeNet, showing that ImageNet transfer learning consistently "
        "outperforms training from scratch and converges rapidly [2]. They also observed a critical "
        "domain-shift limitation: accuracy drops noticeably when models trained on uniform lab "
        "backgrounds are tested on uncontrolled field photographs. Sandler et al. (2018) introduced "
        "MobileNetV2 using inverted residuals and linear bottlenecks, achieving strong feature "
        "representation with a compact footprint suited to CPU and mobile inference [3].",
        styles["ReportBody"],
    ))

    story.append(Paragraph("2.3 Web Deployment and Agronomic Advisory Systems", styles["SectionHeading"]))
    story.append(Paragraph(
        "Translating a trained neural network into a practical educational prototype requires consistent "
        "image preprocessing between training and inference, responsive web APIs, and careful UX "
        "presentation so probabilistic scores are never mistaken for guaranteed clinical diagnoses [4]. "
        "Pairing predictions with structured symptom descriptions and integrated pest management "
        "(IPM) guidance makes model outputs actionable for preliminary screening.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("2.4 Comparison of Approaches", styles["SectionHeading"]))
    story.append(Paragraph("Table 2.1: Comparison of plant disease identification approaches", styles["TableCaption"]))
    t21_data = [
        ["Approach", "Strength", "Limitation", "Relevance"],
        ["Manual visual inspection", "No hardware required", "Slow; requires specialist pathology expertise", "Baseline motivating automation"],
        ["Hand-crafted features + SVM", "Low data needs for single crops", "Brittle feature engineering across lighting/species", "Superseded by CNNs"],
        ["Deep CNN from scratch (AlexNet)", "Learns spatial features automatically", "High parameter count; slower convergence", "Historical benchmark [2]"],
        ["MobileNetV2 Transfer Learning + Web Advisor (AgriShield AI)", "Fast CPU inference, compact weights, cures + history UI", "Trained on controlled PlantVillage backgrounds", "Implemented educational prototype"],
    ]
    story.append(make_table(t21_data, [115, 115, 125, 113], styles))

    story.append(Paragraph("2.5 Summary", styles["SectionHeading"]))
    story.append(Paragraph(
        "Transfer learning with MobileNetV2 provides an effective balance between classification "
        "accuracy and CPU inference latency for student prototypes, provided predictions are accompanied "
        "by confidence transparency, curated management guidance, and clear dataset limitations.",
        styles["ReportBody"],
    ))
    story.append(PageBreak())

    # ==================== CHAPTER 3 — PROBLEM STATEMENT ====================
    story.append(Paragraph("CHAPTER 3 — PROBLEM STATEMENT", styles["ChapterTitle"]))

    story.append(Paragraph("3.1 Existing Practice and Limitations", styles["SectionHeading"]))
    story.append(Paragraph(
        "Small-scale growers and students often lack immediate access to plant pathologists. Searching "
        "online images manually is error-prone because fungal, bacterial, viral, and mite symptoms "
        "frequently overlap visually (for example, Early Blight vs. Septoria Leaf Spot in tomatoes). "
        "Conversely, raw academic notebooks offer no accessible upload UI or remedy guidance.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("3.2 Problem Statement", styles["SectionHeading"]))
    story.append(Paragraph(
        "Design and implement an accessible, end-to-end web application that trains a transfer-learning "
        "image classifier on the PlantVillage dataset archive (archive.zip), accepts user-uploaded or "
        "camera-captured leaf photos, predicts the crop-disease class with confidence scores, provides "
        "actionable organic, chemical, and preventive treatment guidance, and logs scan history locally.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("3.3 Proposed System", styles["SectionHeading"]))
    story.append(Paragraph(
        "AgriShield AI combines a PyTorch MobileNetV2 inference engine with a clean green-and-white "
        "Streamlit multipage application (with top navigation) and an optional FastAPI + HTML5 REST "
        "server. It stores scan records in SQLite and serves an offline knowledge dictionary covering "
        "all 15 Bell Pepper, Potato, and Tomato classes.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("3.4 Feasibility", styles["SectionHeading"]))
    story.append(Paragraph(
        "<b>Technical:</b> Uses mature open-source Python libraries (PyTorch, Torchvision, Streamlit, "
        "FastAPI, SQLite) capable of training and inference on a standard CPU workstation. "
        "<b>Operational:</b> One-click batch launchers (run_streamlit.bat, run_app.bat) and built-in "
        "demo leaf samples allow immediate testing without external cloud dependencies. "
        "<b>Economic:</b> Zero licensing cost using free open-source tooling and the public PlantVillage "
        "dataset. <b>Ethical/Safety:</b> Displays clear disclaimers advising verification with agricultural "
        "officers before chemical pesticide application.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("3.5 Expected Outcomes", styles["SectionHeading"]))
    story.append(Paragraph(
        "A functional, documented web application achieving over 90% classification accuracy on held-out "
        "test images, complete with disease encyclopedia, persistent scan logging, downloadable text "
        "prescriptions, and a reproducible evaluation metrics dashboard.",
        styles["ReportBody"],
    ))
    story.append(PageBreak())

    # ==================== CHAPTER 4 — SYSTEM REQUIREMENTS ====================
    story.append(Paragraph("CHAPTER 4 — SYSTEM REQUIREMENTS", styles["ChapterTitle"]))

    story.append(Paragraph("4.1 Users and Roles", styles["SectionHeading"]))
    story.append(Paragraph("Table 4.1: System user roles and interactions", styles["TableCaption"]))
    t41 = [
        ["Role", "Responsibilities", "Boundary"],
        ["Grower / End User", "Upload or capture leaf photos, test demo samples, read diagnosis and remedies, download reports", "Browser UI interactions and local scan history"],
        ["Student / Evaluator", "Inspect model accuracy, loss curves, per-class metrics, confusion matrix, and disease guide", "Read-only model evaluation and encyclopedia views"],
        ["Developer / Trainer", "Extract archive.zip, run MobileNetV2 training script, verify API and Streamlit endpoints", "Local CLI environment and model artifact generation"],
    ]
    story.append(make_table(t41, [110, 218, 140], styles))

    story.append(Paragraph("4.2 Functional Requirements", styles["SectionHeading"]))
    story.append(Paragraph("Table 4.2: Functional requirements specification", styles["TableCaption"]))
    t42 = [
        ["ID", "Requirement"],
        ["FR-01", "Extract and organize 15 PlantVillage classes from archive.zip into data/dataset/ and sample previews."],
        ["FR-02", "Train a fine-tuned MobileNetV2 classifier and save weights, class indices, and evaluation metrics JSON."],
        ["FR-03", "Accept leaf images via file upload (JPEG, PNG, WebP), webcam capture, or 1-click demo sample selector."],
        ["FR-04", "Preprocess uploaded images identically to validation transforms (224 x 224 RGB, ImageNet mean/std)."],
        ["FR-05", "Predict primary disease class, overall confidence percentage, and top-3 differential predictions."],
        ["FR-06", "Display pathogen name, severity, symptoms, cause, organic remedies, chemical controls, and prevention."],
        ["FR-07", "Persist diagnostic records in SQLite (data/scans_history.db) and allow listing or deleting records."],
        ["FR-08", "Provide searchable 15-class disease encyclopedia, downloadable .txt prescription, and metrics dashboard."],
    ]
    story.append(make_table(t42, [65, 403], styles, center_cols={0}))

    story.append(Paragraph("4.3 Non-functional Requirements", styles["SectionHeading"]))
    nfrs = [
        "<b>Usability:</b> Clean green-and-white Streamlit UI with top navigation and step-by-step diagnosis flow.",
        "<b>Performance:</b> Lazy PyTorch loading and @st.cache_resource caching keep page switches instant.",
        "<b>Reliability:</b> Explicit image validation and error handling for invalid or empty uploads.",
        "<b>Maintainability:</b> Modular separation across backend (model, data, DB, API) and app_pages/ UI.",
        "<b>Portability:</b> Self-contained Python virtual environment (.venv) with requirements.txt and batch launchers.",
    ]
    for n in nfrs:
        story.append(Paragraph(f"• {n}", styles["ReportBullet"]))

    story.append(Paragraph("4.4 Hardware and Software Requirements", styles["SectionHeading"]))
    story.append(Paragraph("Table 4.3: Hardware and software requirements", styles["TableCaption"]))
    t43 = [
        ["Category", "Specification"],
        ["Hardware", "x64 Windows workstation, 8 GB+ RAM, 2 GB+ free disk space (optional CUDA GPU)"],
        ["Operating System", "Windows 10 / 11 (compatible with Linux/macOS)"],
        ["Runtime & ML", "Python 3.11, PyTorch 2.x, Torchvision, Pillow, NumPy, Scikit-learn, Pandas"],
        ["Frontend & API", "Streamlit 1.67 (top navigation), FastAPI, Uvicorn, Tailwind CSS (HTML5 client)"],
        ["Storage", "SQLite 3 (local scans_history.db), JSON/PTH model artifacts"],
    ]
    story.append(make_table(t43, [120, 348], styles))
    story.append(PageBreak())

    # ==================== CHAPTER 5 — SYSTEM DESIGN ====================
    story.append(Paragraph("CHAPTER 5 — SYSTEM DESIGN", styles["ChapterTitle"]))

    story.append(Paragraph("5.1 Design Goals and Architecture", styles["SectionHeading"]))
    story.append(Paragraph(
        "The architecture enforces strict preprocessing consistency between training and inference, "
        "caches the loaded MobileNetV2 model in memory to avoid repeated disk reads, and separates "
        "presentation (Streamlit / HTML5) from model inference, disease knowledge, and SQLite storage.",
        styles["ReportBody"],
    ))
    story.append(make_diagram_box(
        "User Browser (Upload / Camera / Demo Sample)\n"
        "     |--> Streamlit App (streamlit_app.py + app_pages/*) [Port 8501]\n"
        "     |--> FastAPI + HTML5 Client (backend/app.py + frontend/*) [Port 8000]\n"
        "            |\n"
        "            v\n"
        "  Inference Engine (backend/model.py : MobileNetV2 + 224x224 Transform)\n"
        "     |--> Disease Knowledge Base (backend/diseases_data.py : 15 Classes)\n"
        "     |--> SQLite Persistence (backend/database.py -> data/scans_history.db)",
        styles,
    ))
    story.append(Paragraph(
        "Figure 5.1: High-level system architecture and persistence flow.",
        styles["FigureCaption"],
    ))

    story.append(Paragraph("5.2 Module Design", styles["SectionHeading"]))
    story.append(Paragraph("Table 5.1: Software module decomposition", styles["TableCaption"]))
    t51 = [
        ["Module", "Purpose", "Key Files"],
        ["Dataset Preparation", "Extracts unique PlantVillage/ directory from archive.zip and samples", "backend/prepare_dataset.py"],
        ["Model Training", "Balanced 80/20 split, MobileNetV2 fine-tuning, confusion matrix export", "backend/train.py"],
        ["Inference Engine", "Loads trained weights, transforms images, computes softmax top-3", "backend/model.py"],
        ["Knowledge Base", "Stores symptoms, pathogen, cause, organic/chemical/preventive cures", "backend/diseases_data.py"],
        ["Database Layer", "Initializes scan_history table, inserts, lists, deletes, aggregates stats", "backend/database.py"],
        ["Web Interfaces", "Multipage Streamlit top-nav UI and FastAPI REST + static web UI", "streamlit_app.py, backend/app.py"],
    ]
    story.append(make_table(t51, [110, 218, 140], styles))

    story.append(Paragraph("5.3 Data Model", styles["SectionHeading"]))
    story.append(Paragraph("Table 5.2: SQLite scan_history schema and model artifacts", styles["TableCaption"]))
    t52 = [
        ["Entity / Artifact", "Fields / Structure"],
        ["scan_history (SQLite)", "id (PK), timestamp, filename, image_url, predicted_class, plant_name, condition, category, confidence, is_healthy, top3_json"],
        ["DISEASE_INFO (Dict)", "class_id -> plant, condition, category, is_healthy, pathogen, severity, symptoms[], cause, organic_remedies[], chemical_treatments[], preventive_measures[]"],
        ["evaluation_metrics.json", "overall_accuracy, macro_precision, macro_recall, macro_f1_score, history, per_class_metrics[], confusion_matrix[15][15]"],
    ]
    story.append(make_table(t52, [130, 338], styles))

    story.append(Paragraph("5.4 Classification and Knowledge Mapping Pipeline", styles["SectionHeading"]))
    story.append(make_diagram_box(
        "Leaf Image Bytes --> PIL RGB --> Resize(224x224) --> Tensor + ImageNet Norm\n"
        "     --> MobileNetV2 (Features + Dropout/512-Linear/ReLU/15-Linear)\n"
        "     --> Softmax Probabilities --> Argsort Top-3 Indices\n"
        "     --> Lookup DISEASE_INFO[top_class] --> Save Scan in SQLite --> Render UI",
        styles,
    ))
    story.append(Paragraph(
        "Figure 5.2: End-to-end leaf classification and remedy lookup pipeline.",
        styles["FigureCaption"],
    ))

    story.append(Paragraph("5.5 Prediction and History Workflows", styles["SectionHeading"]))
    story.append(make_diagram_box(
        "Diagnose Flow : Select Upload/Camera/Sample -> SHA-256 cache check -> Engine.predict()\n"
        "                -> Store image in uploads/ -> Insert row in SQLite -> Show Cure Tabs\n"
        "History Flow  : Query get_stats() & get_all_scans(50) -> Render KPI + Progress Table\n"
        "                -> Optional Delete by Scan ID -> delete_scan(id) -> Refresh View",
        styles,
    ))
    story.append(Paragraph(
        "Figure 5.3: Diagnosis caching and SQLite scan history management workflows.",
        styles["FigureCaption"],
    ))

    story.append(Paragraph("5.6 Input Validation and Confidence Handling", styles["SectionHeading"]))
    story.append(Paragraph(
        "The FastAPI endpoint verifies image MIME types and non-empty byte payloads before decoding "
        "via Pillow (`convert('RGB')`), returning HTTP 400 on malformed files. Both interfaces display "
        "top-3 candidate probabilities alongside the winning confidence score so borderline predictions "
        "can be inspected transparently rather than treated as infallible clinical certainty.",
        styles["ReportBody"],
    ))
    story.append(PageBreak())

    # ==================== CHAPTER 6 — IMPLEMENTATION ====================
    story.append(Paragraph("CHAPTER 6 — IMPLEMENTATION", styles["ChapterTitle"]))

    story.append(Paragraph("6.1 Technology Stack", styles["SectionHeading"]))
    story.append(Paragraph("Table 6.1: Implemented technology stack", styles["TableCaption"]))
    t61 = [
        ["Layer", "Technology", "Role in Project"],
        ["Deep Learning", "PyTorch 2.x, Torchvision (MobileNetV2)", "Transfer learning training and CPU/GPU inference"],
        ["Primary Web UI", "Streamlit 1.67 (.streamlit/config.toml)", "Green-and-white top-navigation web application"],
        ["Alternate API/UI", "FastAPI, Uvicorn, HTML5, Tailwind CSS", "REST API (/api/predict, /api/diseases) and static frontend"],
        ["Database", "SQLite 3 (data/scans_history.db)", "Persistent storage for scan history and summary stats"],
        ["Evaluation", "Scikit-learn, NumPy, Pandas", "Precision, recall, F1-score, and 15x15 confusion matrix"],
    ]
    story.append(make_table(t61, [105, 175, 188], styles))

    story.append(Paragraph("6.2 Dataset Preparation and Transfer Learning Pipeline", styles["SectionHeading"]))
    story.append(Paragraph(
        "Inspection of archive.zip revealed 41,278 total zip entries containing both a top-level "
        "PlantVillage/ directory (20,639 images across 15 classes) and a nested duplicate lowercase "
        "plantvillage/PlantVillage/ folder. backend/prepare_dataset.py filters strictly for the "
        "canonical PlantVillage/ prefix so no duplicate images leak across classes, saving 20,639 images "
        "to data/dataset/ and 15 representative sample thumbnails to frontend/samples/.",
        styles["ReportBody"],
    ))
    story.append(Paragraph(
        "In backend/train.py, up to 120 images per class (seed=42) are sampled and split 80/20 into "
        "1,440 training images and 360 held-out test images. Training applies random horizontal flips, "
        "15-degree random rotations, and mild brightness/contrast jitter. Pre-trained MobileNetV2 "
        "feature layers 0–13 are frozen; upper layers (14+) are fine-tuned at lr=0.0001 while the new "
        "classifier head (Dropout -> Linear(1280, 512) -> ReLU -> Dropout -> Linear(512, 15)) trains "
        "at lr=0.001 using Adam (weight_decay=1e-4) and StepLR (step_size=2, gamma=0.5) for 4 epochs.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("6.3 Inference Engine and Disease Knowledge Base", styles["SectionHeading"]))
    story.append(Paragraph(
        "backend/model.py defines PlantDiseaseInferenceEngine, which loads models/class_indices.json "
        "and models/plant_disease_mobilenetv2.pth (11.8 MB) without re-downloading ImageNet weights "
        "when local weights exist. Each prediction returns the top-1 class, softmax confidence, top-3 "
        "candidates, and full agronomic guidance retrieved from backend/diseases_data.py.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("6.4 Web Applications and SQLite Persistence", styles["SectionHeading"]))
    story.append(Paragraph(
        "streamlit_app.py configures a light green-and-white theme via .streamlit/config.toml and "
        "routes across five pages in app_pages/ (diagnose.py, library.py, history.py, metrics.py, "
        "about.py) using st.navigation(..., position='top'). Diagnose results are hashed with SHA-256 "
        "in session state to prevent duplicate SQLite inserts on widget reruns. An alternate FastAPI "
        "server (backend/app.py) exposes /api/predict, /api/diseases, /api/samples, /api/history, "
        "/api/stats, and /api/metrics.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("6.5 Implementation Challenges", styles["SectionHeading"]))
    story.append(Paragraph(
        "Key engineering challenges included deduplicating the nested folder inside archive.zip, "
        "managing class imbalance (Potato___healthy has 152 images while Tomato Yellow Leaf Curl Virus "
        "has 3,209) via balanced per-class sampling, avoiding Windows App Execution Alias stubs for "
        "Python by provisioning a clean Python 3.11 virtual environment via uv, and lazy-importing PyTorch "
        "in utils/shared.py so Streamlit page navigation remains instantaneous.",
        styles["ReportBody"],
    ))
    story.append(PageBreak())

    # ==================== CHAPTER 7 — TESTING ====================
    story.append(Paragraph("CHAPTER 7 — TESTING", styles["ChapterTitle"]))

    story.append(Paragraph("7.1 Strategy and Environment", styles["SectionHeading"]))
    story.append(Paragraph(
        "Verification combined offline model evaluation on 360 held-out test images (backend/train.py), "
        "automated FastAPI endpoint testing via Starlette TestClient (backend/test_api.py), isolated "
        "multi-class inference checks, Python syntax compilation (py_compile), and headless Streamlit "
        "Agent API verification across all five top-navigation pages.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("7.2 Test Cases and Outcomes", styles["SectionHeading"]))
    story.append(Paragraph("Table 7.1: Recorded test cases and validation outcomes", styles["TableCaption"]))
    t71 = [
        ["Test Case", "Expected Behavior", "Recorded Outcome"],
        ["Held-out model evaluation (train.py, n=360)", "Compute accuracy, precision, recall, F1, confusion matrix", "Passed (94.17% acc, 94.16% macro F1)"],
        ["GET /api/diseases & /api/samples (test_api.py)", "Return all 15 supported classes and 15 sample URLs", "Passed (HTTP 200; 15 items each)"],
        ["GET /api/metrics (test_api.py)", "Return MobileNetV2 evaluation JSON metrics", "Passed (HTTP 200; 94.17% accuracy)"],
        ["POST /api/predict (Potato___Early_blight.jpg)", "Classify Early Blight, return remedies, log to SQLite", "Passed (99.57% confidence; 21 DB rows)"],
        ["Multi-class sample inference (CPU)", "Correctly classify Late Blight, Healthy, Bact. Spot, TYLCV", "Passed (96.81%, 94.84%, 78.01%, 99.96%)"],
        ["Syntax & theme config check (py_compile)", "All Streamlit pages and config.toml parse without errors", "Passed (exit code 0)"],
        ["Streamlit Agent API across 5 pages", "All pages and demo-sample inference render with 0 exceptions", "Passed (status: ready, ex: [], 0 warnings)"],
        ["Interactive browser camera & visual layout", "Verify live webcam stream and green/white styling in browser", "Manual browser verification recommended"],
    ]
    story.append(make_table(t71, [160, 165, 143], styles))

    story.append(Paragraph("7.3 Observations and Limitations", styles["SectionHeading"]))
    story.append(Paragraph(
        "The recorded checks verify model accuracy on PlantVillage test splits, API serialization, "
        "SQLite persistence, and error-free Streamlit rendering. Visual appearance in a live browser, "
        "webcam hardware permissions, and robustness on uncontrolled farm photography require "
        "real-world field evaluation outside the PlantVillage benchmark.",
        styles["ReportBody"],
    ))
    story.append(PageBreak())

    # ==================== CHAPTER 8 — RESULTS AND DISCUSSION ====================
    story.append(Paragraph("CHAPTER 8 — RESULTS AND DISCUSSION", styles["ChapterTitle"]))

    story.append(Paragraph("8.1 Prototype Outcome", styles["SectionHeading"]))
    story.append(Paragraph(
        "The completed AgriShield AI repository delivers a trained MobileNetV2 checkpoint "
        "(models/plant_disease_mobilenetv2.pth), a clean green-and-white Streamlit web application "
        "(streamlit_app.py + app_pages/), a FastAPI REST backend with an alternate HTML5 UI, a "
        "15-class agronomic knowledge dictionary, and SQLite scan tracking.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("8.2 Training Progression and Classification Metrics", styles["SectionHeading"]))
    story.append(Paragraph(
        "Across 4 training epochs (301.9 seconds total on CPU), training loss fell from 1.6705 to "
        "0.2266 while validation accuracy rose steadily from 85.28% (Epoch 1) to 90.28% (Epoch 2), "
        "92.50% (Epoch 3), and 94.17% (Epoch 4), with validation loss dropping from 0.5642 to 0.1979 "
        "and no signs of overfitting.",
        styles["ReportBody"],
    ))

    story.append(KeepTogether([
        RLImage(curves_path, width=460, height=180),
        Paragraph(
            "Figure 8.1: Cross-entropy loss and accuracy progression over 4 fine-tuning epochs.",
            styles["FigureCaption"],
        ),
    ]))

    story.append(Paragraph("Table 8.1: Per-class test performance on held-out split (24 samples per class, n = 360)", styles["TableCaption"]))
    t81 = [["Class Name", "Prec. (%)", "Rec. (%)", "F1 (%)", "Supp."]]
    for row in METRICS["per_class_metrics"]:
        t81.append([
            row["display_name"],
            f"{row['precision']:.2f}",
            f"{row['recall']:.2f}",
            f"{row['f1_score']:.2f}",
            str(row["support"]),
        ])
    t81.append([
        "<b>Macro Average / Overall</b>",
        f"<b>{METRICS['macro_precision']:.2f}</b>",
        f"<b>{METRICS['macro_recall']:.2f}</b>",
        f"<b>{METRICS['macro_f1_score']:.2f}</b>",
        "<b>360</b>",
    ])
    story.append(make_table(t81, [248, 55, 55, 55, 55], styles, center_cols={1, 2, 3, 4}))
    story.append(Spacer(1, 10))

    story.append(KeepTogether([
        RLImage(cm_path, width=430, height=310),
        Paragraph(
            "Figure 8.2: 15-class confusion matrix evaluated on 360 held-out test images.",
            styles["FigureCaption"],
        ),
    ]))

    story.append(Paragraph("8.3 Operational and Remedy Workflows", styles["SectionHeading"]))
    story.append(Paragraph(
        "In end-to-end sample inference, Potato Early Blight achieved 99.57% confidence, Tomato Yellow "
        "Leaf Curl Virus achieved 99.96%, Tomato Late Blight achieved 96.81%, Healthy Bell Pepper "
        "achieved 94.84%, and Tomato Bacterial Spot achieved 78.01%. Each result renders top-3 "
        "probability bars, four structured remedy tabs, and a downloadable plain-text prescription.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("8.4 Discussion", styles["SectionHeading"]))
    story.append(Paragraph(
        "Perfect 100% F1-scores were achieved on Potato Early Blight and Tomato Mosaic Virus, and "
        "97.87–97.96% on Bell Pepper classes, Tomato Bacterial Spot, and Spider Mites. Most "
        "misclassifications occurred between visually similar fungal blights (e.g., 3 Potato Late "
        "Blight samples predicted as Tomato Late Blight—both caused by Phytophthora infestans—and "
        "2 Tomato Leaf Mold samples predicted as Tomato Late Blight). This confirms the model learns "
        "pathogen-relevant lesions while illustrating why crop context and top-3 scores are valuable.",
        styles["ReportBody"],
    ))
    story.append(PageBreak())

    # ==================== CHAPTER 9 — CONCLUSION AND FUTURE SCOPE ====================
    story.append(Paragraph("CHAPTER 9 — CONCLUSION AND FUTURE SCOPE", styles["ChapterTitle"]))

    story.append(Paragraph("9.1 Conclusion", styles["SectionHeading"]))
    story.append(Paragraph(
        "AgriShield AI demonstrates a practical, end-to-end educational system for automated plant-leaf "
        "disease identification and treatment guidance. By combining a fine-tuned PyTorch MobileNetV2 "
        "classifier (94.17% test accuracy across 15 classes) with a clean green-and-white Streamlit "
        "interface, FastAPI REST endpoints, an agronomic remedy library, and SQLite scan history, "
        "the prototype bridges deep learning classification and grower-friendly decision support.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("9.2 Limitations", styles["SectionHeading"]))
    story.append(Paragraph(
        "The model is trained exclusively on 15 Bell Pepper, Potato, and Tomato classes from the "
        "PlantVillage dataset, whose leaves are photographed individually against uniform backgrounds. "
        "Performance can degrade on cluttered field backgrounds, unfamiliar crops, mixed infections, "
        "or extreme lighting. Furthermore, raw softmax scores are not calibrated diagnostic probabilities.",
        styles["ReportBody"],
    ))

    story.append(Paragraph("9.3 Future Scope", styles["SectionHeading"]))
    future_items = [
        "Expand training data with uncontrolled in-field farm photographs and additional crop species.",
        "Integrate Grad-CAM visual heatmaps to highlight diseased leaf regions driving each prediction.",
        "Add confidence calibration and out-of-distribution rejection for non-leaf or unsupported photos.",
        "Train on the full 20,639-image dataset with GPU acceleration and class-weighted loss.",
        "Add multilingual agricultural remedy translations and mobile ONNX / TFLite offline export.",
    ]
    for item in future_items:
        story.append(Paragraph(f"• {item}", styles["ReportBullet"]))
    story.append(PageBreak())

    # ==================== REFERENCES ====================
    story.append(Paragraph("REFERENCES", styles["FrontTitle"]))
    refs = [
        "[1] Hughes, D. P., & Salathé, M. (2015). “An open access repository of images on plant health to enable the development of mobile disease diagnostics.” arXiv:1511.08060. https://arxiv.org/abs/1511.08060",
        "[2] Mohanty, S. P., Hughes, D. P., & Salathé, M. (2016). “Using deep learning for image-based plant disease detection.” Frontiers in Plant Science, 7, 1419. https://doi.org/10.3389/fpls.2016.01419",
        "[3] Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018). “MobileNetV2: Inverted residuals and linear bottlenecks.” IEEE/CVF CVPR, 4510–4520. https://doi.org/10.1109/CVPR.2018.00474",
        "[4] PyTorch Documentation, “torchvision.models — MobileNetV2,” https://pytorch.org/vision/stable/models.html",
        "[5] Streamlit Documentation, “st.navigation & Theming,” https://docs.streamlit.io/",
        "[6] FastAPI Documentation, “FastAPI Framework,” https://fastapi.tiangolo.com/",
        "[7] Scikit-learn Documentation, “Classification Metrics,” https://scikit-learn.org/stable/modules/model_evaluation.html",
        "[8] SQLite Documentation, “SQLite C/Python Database Engine,” https://www.sqlite.org/docs.html",
        "[9] Project Proposal: “Plant Disease Identification Using Deep Learning and Web-Based Image Classification,” T. John Institute of Technology (2026–2027).",
        "[10] AgriShield AI repository: streamlit_app.py, app_pages/, backend/model.py, backend/train.py, backend/diseases_data.py, backend/database.py, backend/app.py.",
    ]
    for r in refs:
        story.append(Paragraph(r, styles["RefItem"]))
    story.append(PageBreak())

    # ==================== APPENDIX A — LOCAL DEMONSTRATION GUIDE ====================
    story.append(Paragraph("APPENDIX A — LOCAL DEMONSTRATION GUIDE", styles["FrontTitle"]))
    story.append(Paragraph(
        "<b>Prerequisites:</b> Windows workstation with the project Python 3.11 virtual environment "
        "(.venv) and trained model artifacts in models/.",
        styles["ReportBody"],
    ))
    steps = [
        "1. Optional dataset extraction & training: run <b>.venv\\Scripts\\python.exe backend/prepare_dataset.py</b> and <b>.venv\\Scripts\\python.exe backend/train.py</b>.",
        "2. Launch the Streamlit application: double-click <b>run_streamlit.bat</b> or run <b>.venv\\Scripts\\streamlit.exe run streamlit_app.py --server.port 8501</b>.",
        "3. Open <b>http://localhost:8501</b> in any modern web browser.",
        "4. On the <b>Diagnose plant</b> page, choose <i>Upload photo</i>, <i>Camera</i>, or <i>Demo sample</i> to classify a leaf and inspect top-3 confidence bars and treatment tabs.",
        "5. Click <b>Download diagnostic report</b> to save the plain-text prescription.",
        "6. Switch via the top navigation bar to <b>Disease guide</b>, <b>Past scans</b>, <b>AI metrics</b>, or <b>About</b>.",
        "7. Optional FastAPI + Tailwind server: double-click <b>run_app.bat</b> and visit <b>http://127.0.0.1:8000</b>.",
    ]
    for s in steps:
        story.append(Paragraph(s, styles["ReportBullet"]))
    story.append(PageBreak())

    # ==================== APPENDIX B — VALIDATION RECORD ====================
    story.append(Paragraph("APPENDIX B — VALIDATION RECORD", styles["FrontTitle"]))
    story.append(Paragraph("Model training & evaluation command:", styles["ReportBody"]))
    story.append(make_diagram_box(".venv\\Scripts\\python.exe backend/train.py", styles))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Recorded result: 1,440 training images, 360 test images across 15 classes; 4 epochs in "
        "301.9 seconds on CPU; Overall Accuracy = 94.17%, Macro Precision = 94.36%, Macro Recall = "
        "94.17%, Macro F1-Score = 94.16%. Saved weights to models/plant_disease_mobilenetv2.pth and "
        "metrics to models/evaluation_metrics.json.",
        styles["ReportBody"],
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("FastAPI & model inference test command:", styles["ReportBody"]))
    story.append(make_diagram_box(".venv\\Scripts\\python.exe backend/test_api.py", styles))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Recorded result: GET /api/diseases returned 15 classes; GET /api/metrics returned 94.17% "
        "accuracy; GET /api/samples returned 15 demo images; POST /api/predict on "
        "Potato___Early_blight.jpg returned Potato (Solanum tuberosum) - Early Blight at 99.57% "
        "confidence; GET /api/history confirmed 21 logged records in SQLite.",
        styles["ReportBody"],
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Streamlit syntax, theme config & Agent API verification:", styles["ReportBody"]))
    story.append(make_diagram_box(
        ".venv\\Scripts\\python.exe -m py_compile streamlit_app.py utils/shared.py app_pages/*.py\n"
        "streamlit run streamlit_app.py --server.port=8765 --server.enableAgentApi=true",
        styles,
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Recorded result: Initial diagnose page, sample inference interaction, library, history, "
        "metrics, and about pages all returned status 'ready' with zero exceptions and zero server "
        "console warnings.",
        styles["ReportBody"],
    ))

    doc.multiBuild(story)
    print(f"PDF generated: {PDF_OUT}")


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def build_docx(curves_path, cm_path):
    """Also create an editable Word (.docx) version so students can edit USNs/Guide names."""
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.9)
        sec.right_margin = Inches(0.9)
        hdr = sec.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = hdr.add_run("T. JOHN INSTITUTE OF TECHNOLOGY | DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING")
        r.font.size = Pt(8)
        r.font.color.rgb = RGBColor(100, 116, 139)

    def add_heading_navy(text, size=15, center=True):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor(27, 59, 95)
        return p

    def add_body(text, bold=False, center=False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
        run = p.add_run(text)
        run.bold = bold
        run.font.size = Pt(11)
        return p

    # Cover Page
    add_heading_navy("VISVESVARAYA TECHNOLOGICAL UNIVERSITY", 14)
    add_body("Jnana Sangama, Belagavi - 590018, Karnataka, India", center=True)
    add_heading_navy("T. JOHN INSTITUTE OF TECHNOLOGY", 13)
    add_body("(Affiliated to Visvesvaraya Technological University)\nNo. 86/1, Gottigere, Bannerghatta Road, Bengaluru - 560083", center=True)
    add_body("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", bold=True, center=True)
    add_body("\nMINI PROJECT REPORT ON", center=True)
    add_heading_navy("AGRISHIELD AI", 22)
    add_body("PLANT DISEASE IDENTIFICATION USING DEEP LEARNING AND WEB-BASED IMAGE CLASSIFICATION", bold=True, center=True)
    add_body("\nSubmitted in partial fulfillment of the requirements for the award of the degree of\nBACHELOR OF ENGINEERING IN COMPUTER SCIENCE AND ENGINEERING", center=True)
    add_body("\nSubmitted by\nAASHRITHA RAJENDRA (USN: [To be completed])\nASHAN B KADADI (USN: [To be completed])\nANKITA PATRA (USN: [To be completed])\nANKESH VERMA (USN: [To be completed])", bold=True, center=True)
    add_body("\nUnder the guidance of\n[Project Guide Name]\n[Designation], Department of Computer Science and Engineering", center=True)
    add_body("\nAcademic Year 2026-2027", center=True)
    doc.add_page_break()

    # Certificate & Declaration
    add_heading_navy("CERTIFICATE", 16)
    add_body(
        "Certified that the mini project report entitled “AGRISHIELD AI — PLANT DISEASE IDENTIFICATION "
        "USING DEEP LEARNING AND WEB-BASED IMAGE CLASSIFICATION” is the work carried out by Aashritha Rajendra, "
        "Ashan B Kadadi, Ankita Patra, and Ankesh Verma, students of the Department of Computer Science and "
        "Engineering, T. John Institute of Technology, Bengaluru, during academic year 2026-2027."
    )
    tbl = doc.add_table(rows=1, cols=3)
    tbl.style = "Table Grid"
    for i, role in enumerate(["Project Guide", "Project Coordinator", "Head of Department"]):
        tbl.rows[0].cells[i].text = f"{role}\n\nName: [To be completed]\nSignature: _____________"
    doc.add_page_break()

    add_heading_navy("DECLARATION", 16)
    add_body(
        "We, Aashritha Rajendra, Ashan B Kadadi, Ankita Patra, and Ankesh Verma, declare that this mini "
        "project report entitled “AGRISHIELD AI — PLANT DISEASE IDENTIFICATION USING DEEP LEARNING AND "
        "WEB-BASED IMAGE CLASSIFICATION” is prepared for academic submission in partial fulfillment of the "
        "requirements for the degree of Bachelor of Engineering in Computer Science and Engineering from "
        "Visvesvaraya Technological University, Belagavi."
    )
    doc.add_page_break()

    # Abstract
    add_heading_navy("ABSTRACT", 16)
    add_body(
        "AgriShield AI is a locally hosted web application prototype for automated plant-leaf disease "
        "identification and treatment advisory built upon the PlantVillage dataset (20,639 images across "
        "15 classes of Bell Pepper, Potato, and Tomato). It utilizes a MobileNetV2 convolutional neural "
        "network fine-tuned via PyTorch transfer learning, achieving 94.17% test accuracy and 94.16% macro "
        "F1-score on 360 held-out test images. Dual web interfaces (a clean green-and-white Streamlit app "
        "and a FastAPI + Tailwind REST interface) deliver top-3 confidence scores, organic and chemical "
        "remedies, preventive measures, and persistent SQLite scan history."
    )
    doc.add_page_break()

    # Key Chapters Summary + Tables + Charts
    chapters = [
        ("CHAPTER 1 — INTRODUCTION",
         "Early plant disease identification protects crop yields and reduces unnecessary chemical usage. "
         "AgriShield AI automates preliminary leaf screening using MobileNetV2 transfer learning across "
         "15 classes (Bell Pepper, Potato, Tomato) and pairs predictions with structured agronomic remedies "
         "and SQLite scan logging."),
        ("CHAPTER 2 — LITERATURE SURVEY",
         "Hughes & Salathé (2015) curated PlantVillage; Mohanty et al. (2016) proved CNN transfer learning "
         "achieves high accuracy on controlled leaf datasets while noting domain shift on field photos; "
         "Sandler et al. (2018) introduced MobileNetV2 for lightweight inference."),
        ("CHAPTER 3 — PROBLEM STATEMENT",
         "Manual diagnosis requires specialist knowledge and raw models lack treatment advice. AgriShield AI "
         "delivers instant image classification, confidence transparency, actionable cures, and scan history."),
        ("CHAPTER 4 — SYSTEM REQUIREMENTS",
         "Built with Python 3.11, PyTorch, Torchvision, Streamlit 1.67, FastAPI, Scikit-learn, and SQLite 3."),
        ("CHAPTER 5 — SYSTEM DESIGN",
         "Modular architecture separating streamlit_app.py / app_pages/, backend/model.py (MobileNetV2), "
         "backend/diseases_data.py (15-class remedy dictionary), and backend/database.py (SQLite)."),
        ("CHAPTER 6 — IMPLEMENTATION",
         "Balanced training on 1,440 images (96/class, 4 epochs, Adam + StepLR) and evaluation on 360 test "
         "images (24/class), producing models/plant_disease_mobilenetv2.pth and evaluation_metrics.json."),
        ("CHAPTER 7 — TESTING",
         "Verified via backend/train.py evaluation (94.17% accuracy), backend/test_api.py (all endpoints "
         "passed, 99.57% confidence on Potato Early Blight), py_compile, and Streamlit Agent API across all 5 pages."),
        ("CHAPTER 8 — RESULTS AND DISCUSSION",
         "Overall Accuracy: 94.17% | Macro Precision: 94.36% | Macro Recall: 94.17% | Macro F1-Score: 94.16%."),
    ]
    for title, body in chapters:
        add_heading_navy(title, 15, center=False)
        add_body(body)

    doc.add_picture(curves_path, width=Inches(6.2))
    doc.add_picture(cm_path, width=Inches(5.8))

    # Per-class table in DOCX
    add_heading_navy("Per-Class Evaluation Metrics (n = 360)", 13, center=False)
    dt = doc.add_table(rows=1, cols=5)
    dt.style = "Table Grid"
    headers = ["Class Name", "Precision (%)", "Recall (%)", "F1-Score (%)", "Support"]
    for i, h in enumerate(headers):
        cell = dt.rows[0].cells[i]
        cell.text = h
        set_cell_shading(cell, "D9EAF5")
    for row in METRICS["per_class_metrics"]:
        r_cells = dt.add_row().cells
        r_cells[0].text = row["display_name"]
        r_cells[1].text = f"{row['precision']:.2f}"
        r_cells[2].text = f"{row['recall']:.2f}"
        r_cells[3].text = f"{row['f1_score']:.2f}"
        r_cells[4].text = str(row["support"])

    add_heading_navy("CHAPTER 9 — CONCLUSION AND FUTURE SCOPE", 15, center=False)
    add_body(
        "AgriShield AI provides an accessible educational prototype for plant leaf screening. Future "
        "work includes in-field dataset expansion, Grad-CAM explainability, confidence calibration, "
        "and multilingual remedy support."
    )

    doc.save(DOCX_OUT)
    print(f"DOCX generated: {DOCX_OUT}")


if __name__ == "__main__":
    curves_img, cm_img = generate_charts()
    build_pdf(curves_img, cm_img)
    build_docx(curves_img, cm_img)
