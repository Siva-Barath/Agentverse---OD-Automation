"""Render the project reference Markdown as a readable, standalone PDF."""

from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
)


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "OD_Sync_Project_Details.md"
OUTPUT = ROOT / "OD_Sync_Project_Details.pdf"
PAGE_WIDTH, PAGE_HEIGHT = A4
CONTENT_WIDTH = PAGE_WIDTH - 96
NAVY = colors.HexColor("#14354A")
TEAL = colors.HexColor("#087F8C")

styles = {
    "title": ParagraphStyle(
        "Title", fontName="Helvetica-Bold", fontSize=24, leading=29,
        textColor=NAVY, spaceAfter=15, keepWithNext=True,
    ),
    "heading": ParagraphStyle(
        "Heading", fontName="Helvetica-Bold", fontSize=13, leading=17,
        textColor=NAVY, spaceBefore=17, spaceAfter=8, keepWithNext=True,
    ),
    "body": ParagraphStyle(
        "Body", fontName="Helvetica", fontSize=9.5, leading=14,
        textColor=colors.HexColor("#233543"), spaceAfter=7,
        allowWidows=0, allowOrphans=0,
    ),
    "list": ParagraphStyle(
        "List", fontName="Helvetica", fontSize=9.5, leading=14,
        leftIndent=12, firstLineIndent=-9, spaceAfter=6,
    ),
    "cell": ParagraphStyle(
        "Cell", fontName="Helvetica", fontSize=8.3, leading=11.6,
        alignment=TA_LEFT, textColor=colors.HexColor("#233543"),
    ),
    "cell_header": ParagraphStyle(
        "CellHeader", fontName="Helvetica-Bold", fontSize=8.4, leading=11.6,
        textColor=colors.white,
    ),
    "reference": ParagraphStyle(
        "Reference", fontName="Helvetica", fontSize=8.4, leading=11.5,
        textColor=colors.HexColor("#233543"), spaceAfter=5,
        allowWidows=0, allowOrphans=0,
    ),
}


def inline(value):
    value = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", value)
    value = escape(value)
    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', value)
    return value


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D8E3E8"))
    canvas.line(48, 44, PAGE_WIDTH - 48, 44)
    canvas.setFillColor(NAVY)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(48, 30, "OD Sync | Project reference | 19 November 2026")
    canvas.drawRightString(PAGE_WIDTH - 48, 30, str(doc.page))
    canvas.restoreState()


def make_table(lines):
    rows = []
    for line in lines:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        cell_style = styles["cell_header"] if not rows else styles["cell"]
        rows.append([Paragraph(inline(c), cell_style) for c in cells])
    count = len(rows[0])
    fractions = {
        2: [0.30, 0.70],
        3: [0.24, 0.44, 0.32],
        4: [0.13, 0.29, 0.29, 0.29],
    }.get(count, [1 / count] * count)
    table = Table(
        rows, colWidths=[CONTENT_WIDTH * v for v in fractions],
        repeatRows=1, hAlign="LEFT",
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.HexColor("#F1F6F8"), colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LINEBELOW", (0, 0), (-1, 0), 1, TEAL),
        ("LINEBELOW", (0, 1), (-1, -1), 0.35, colors.HexColor("#DAE3E8")),
    ]))
    return table


def build():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    story = []
    index = 0
    in_references = False
    while index < len(lines):
        line = lines[index].strip()
        if not line:
            index += 1
            continue
        if line.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index])
                index += 1
            story.extend([make_table(table_lines), Spacer(1, 8)])
            continue
        if line.startswith("# "):
            story.append(Paragraph(inline(line[2:]), styles["title"]))
        elif line.startswith("## "):
            in_references = line.startswith("## 21.")
            story.append(Paragraph(inline(line[3:]), styles["heading"]))
        elif line.startswith("- "):
            style = styles["reference"] if in_references else styles["list"]
            story.append(Paragraph("&#8226; " + inline(line[2:]), style))
        elif re.match(r"\d+\. ", line):
            story.append(Paragraph(inline(line), styles["list"]))
        else:
            style = styles["reference"] if in_references else styles["body"]
            story.append(Paragraph(inline(line), style))
        index += 1

    document = SimpleDocTemplate(
        str(OUTPUT), pagesize=A4, leftMargin=48, rightMargin=48,
        topMargin=43, bottomMargin=59,
        title="OD Sync: Complete Project Details",
        author="OD Sync project documentation",
        subject="Technology, models, methodology, implementation and future work",
    )
    document.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Created {OUTPUT.name}")


if __name__ == "__main__":
    build()
