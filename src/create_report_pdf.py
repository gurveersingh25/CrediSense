
from pathlib import Path

import re

from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether
)


ROOT = Path(__file__).resolve().parent.parent

SOURCE = ROOT / "reports" / "project_report.md"

OUTPUT = ROOT / "reports" / "project_report.pdf"

CHART_DIR = ROOT / "outputs" / "charts"


NAVY = colors.HexColor("#10243A")

NAVY_LIGHT = colors.HexColor("#193B59")

TEAL = colors.HexColor("#16B8A6")

PALE = colors.HexColor("#EAF2F7")

TEXT = colors.HexColor("#263746")

MUTED = colors.HexColor("#64788A")

WHITE = colors.white


styles = getSampleStyleSheet()


styles.add(ParagraphStyle(
    name="CoverTitle", fontName="Helvetica-Bold",
    fontSize=27, leading=34, alignment=TA_CENTER,
    textColor=WHITE, spaceAfter=16
))

styles.add(ParagraphStyle(
    name="CoverSub", fontName="Helvetica",
    fontSize=12, leading=19, alignment=TA_CENTER,
    textColor=colors.HexColor("#B9D8E2"), spaceAfter=8
))

# Student name on the cover
styles.add(ParagraphStyle(
    name="StudentName", fontName="Helvetica-Bold",
    fontSize=19, leading=24, alignment=TA_CENTER,
    textColor=WHITE, spaceAfter=7
))

# Student and faculty information
styles.add(ParagraphStyle(
    name="CoverDetails", fontName="Helvetica",
    fontSize=9.5, leading=15, alignment=TA_CENTER,
    textColor=WHITE, spaceAfter=3
))

styles.add(ParagraphStyle(
    name="Section", fontName="Helvetica-Bold",
    fontSize=15, leading=19, textColor=NAVY,
    spaceBefore=13, spaceAfter=8, keepWithNext=True
))

styles.add(ParagraphStyle(
    name="SubSection", fontName="Helvetica-Bold",
    fontSize=11.5, leading=15, textColor=TEAL,
    spaceBefore=9, spaceAfter=5, keepWithNext=True
))

styles.add(ParagraphStyle(
    name="BodyModern", fontName="Helvetica",
    fontSize=9.3, leading=14, textColor=TEXT, spaceAfter=7
))

styles.add(ParagraphStyle(
    name="SmallModern", fontName="Helvetica",
    fontSize=8, leading=10, textColor=TEXT, spaceAfter=2
))

styles.add(ParagraphStyle(
    name="CaptionModern", fontName="Helvetica-Oblique",
    fontSize=8.5, leading=12, alignment=TA_CENTER,
    textColor=MUTED, spaceBefore=3, spaceAfter=12
))

styles.add(ParagraphStyle(
    name="ChartHeading", fontName="Helvetica-Bold",
    fontSize=11, leading=14, alignment=TA_CENTER,
    textColor=NAVY, spaceBefore=8, spaceAfter=4
))


def inline_markup(value):

    value = escape(value.strip())

    value = re.sub(
        r"`([^`]+)`",
        r'<font name="Courier" color="#176B70">\1</font>',
        value
    )

    value = re.sub(
        r"\*\*(.+?)\*\*",
        r"<b>\1</b>",
        value
    )

    value = re.sub(
        r"\*(.+?)\*",
        r"<i>\1</i>",
        value
    )

    return value


def cover_page(canvas, doc):

    canvas.saveState()

    width, height = A4

    canvas.setFillColor(NAVY)

    canvas.rect(0, 0, width, height, fill=1, stroke=0)


    canvas.setFillColor(NAVY_LIGHT)

    canvas.circle(
        width + 8 * mm,
        height - 22 * mm,
        66 * mm,
        fill=1,
        stroke=0
    )

    canvas.setFillColor(colors.HexColor("#14516A"))

    canvas.circle(
        -15 * mm,
        12 * mm,
        65 * mm,
        fill=1,
        stroke=0
    )


    canvas.setFillColor(TEAL)

    canvas.roundRect(
        25 * mm,
        height - 48 * mm,
        24 * mm,
        2.2 * mm,
        1 * mm,
        fill=1,
        stroke=0
    )

    canvas.setStrokeColor(colors.HexColor("#2C526B"))

    canvas.setLineWidth(0.7)

    canvas.line(
        25 * mm,
        25 * mm,
        width - 25 * mm,
        25 * mm
    )

    canvas.setFillColor(colors.HexColor("#B9D8E2"))

    canvas.setFont("Helvetica", 8)

    canvas.drawCentredString(
        width / 2,
        17 * mm,
        "ACADEMIC PROJECT REPORT  •  CA2"
    )

    canvas.restoreState()


def content_page(canvas, doc):

    canvas.saveState()

    width, height = A4

    canvas.setFillColor(NAVY)

    canvas.rect(
        0,
        height - 7 * mm,
        width,
        7 * mm,
        fill=1,
        stroke=0
    )

    canvas.setFillColor(TEAL)

    canvas.rect(
        18 * mm,
        height - 7 * mm,
        25 * mm,
        1.2 * mm,
        fill=1,
        stroke=0
    )

    canvas.setStrokeColor(colors.HexColor("#D8E1E8"))

    canvas.line(
        18 * mm,
        15 * mm,
        width - 18 * mm,
        15 * mm
    )

    canvas.setFont("Helvetica", 8)

    canvas.setFillColor(MUTED)

    canvas.drawString(
        18 * mm,
        10 * mm,
        "MUDRA LOAN DEFAULT RISK ANALYSIS"
    )

    canvas.drawRightString(
        width - 18 * mm,
        10 * mm,
        f"PAGE {doc.page}"
    )

    canvas.restoreState()


def make_table(lines):

    rows = []

    for line in lines:

        if re.match(r"^\s*\|?[\s:|-]+\|?\s*$", line):
            continue

        cells = [
            x.strip()
            for x in line.strip().strip("|").split("|")
        ]

        rows.append([
            Paragraph(inline_markup(x), styles["SmallModern"])
            for x in cells
        ])


    if not rows:
        return None


    count = max(len(row) for row in rows)

    for row in rows:
        row.extend([""] * (count - len(row)))


    width = A4[0] - 36 * mm

    widths = [width / count] * count

    table = Table(
        rows,
        colWidths=widths,
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C8D5DF")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    return table


# --------------------------------------------------
# Add all five updated charts to the PDF
# --------------------------------------------------
def add_charts(story):

    charts = [

        (
            "default_distribution.png",
            "Figure 1. Default and non-default distribution",
            "The sample contains 718 non-default records and 282 default records."
        ),

        (
            "model_comparison.png",
            "Figure 2. Classification model comparison",
            "Random Forest performs better on the primary classification metrics in this test split."
        ),

        (
            "confusion_matrices.png",
            "Figure 3. Confusion Matrix Comparison",
            "Shows correct predictions and classification errors for both models, including missed default cases."
        ),

        (
            "roc_curve.png",
            "Figure 4. Receiver Operating Characteristic (ROC) Curve",
            "Compares both models across different classification thresholds. A higher AUC indicates better class separation."
        ),

        (
            "feature_importance.png",
            "Figure 5. Random Forest Feature Importance",
            "Displays the ten most important processed input features according to the Random Forest model. Feature importance does not imply causation."
        ),

    ]


    for filename, title, caption in charts:

        path = CHART_DIR / filename

        if not path.exists():
            raise FileNotFoundError(
                f"Required chart is missing: {path}"
            )


        story.append(
            Paragraph(title, styles["ChartHeading"])
        )

        img = Image(
            str(path),
            width=170 * mm,
            height=88 * mm,
            kind="proportional"
        )

        img._restrictSize(170 * mm, 88 * mm)

        story.append(img)

        story.append(
            Paragraph(caption, styles["CaptionModern"])
        )


def build_story(markdown):

    lines = markdown.splitlines()

    story = []

    i = 0

    cover_done = False

    charts_added = False


    while i < len(lines):

        line = lines[i].strip()


        if not line or line == "---":

            story.append(Spacer(1, 3))

            i += 1

            continue


        if line.startswith("# ") and not cover_done:

            story.extend([

                Spacer(1, 35 * mm),

                Paragraph("MUDRA LOAN", styles["CoverTitle"]),

                Paragraph("DEFAULT RISK ANALYSIS", styles["CoverTitle"]),

                Spacer(1, 5 * mm),

                Paragraph(
                    "MongoDB  •  PyMongo  •  Machine Learning",
                    styles["CoverSub"]
                ),

                Spacer(1, 10 * mm),

                Paragraph(
                    "CA2 PROJECT REPORT",
                    styles["CoverSub"]
                ),

                Spacer(1, 7 * mm),

                Paragraph(
                    "SUBMITTED BY",
                    styles["CoverSub"]
                ),

                Paragraph(
                    "Gurveer Singh",
                    styles["StudentName"]
                ),

                Spacer(1, 3 * mm),

                Paragraph(
                    "<b>Registration Number:</b> 12310286",
                    styles["CoverDetails"]
                ),

                Paragraph(
                    "<b>Programme:</b> B.Tech – Computer Science and Engineering",
                    styles["CoverDetails"]
                ),

                Paragraph(
                    "<b>Batch:</b> 2027",
                    styles["CoverDetails"]
                ),

                Paragraph(
                    "<b>University:</b> Lovely Professional University",
                    styles["CoverDetails"]
                ),

                Spacer(1, 7 * mm),

                Paragraph(
                    "SUBMITTED TO",
                    styles["CoverSub"]
                ),

                Paragraph(
                    "Kondapalli Pravallika",
                    styles["CoverDetails"]
                ),

                Spacer(1, 8 * mm),

                Paragraph(
                    "Data preparation, database operations,<br/>classification and model evaluation",
                    styles["CoverSub"]
                ),

                PageBreak()

            ])

            cover_done = True

            i += 1

            continue


        if line.startswith("# ") or line.startswith("## "):

            heading = line.lstrip("#").strip()

            if heading == "CA2 Project Report":

                i += 1

                continue

            story.append(
                Paragraph(
                    inline_markup(heading),
                    styles["Section"]
                )
            )

            if (
                heading.startswith("13. Data Visualisation")
                and not charts_added
            ):

                add_charts(story)

                charts_added = True

            i += 1

            continue


        if line.startswith("### "):

            story.append(
                Paragraph(
                    inline_markup(line[4:]),
                    styles["SubSection"]
                )
            )

            i += 1

            continue


        if line.startswith("|"):

            table_lines = []

            while (
                i < len(lines)
                and lines[i].strip().startswith("|")
            ):

                table_lines.append(lines[i].strip())

                i += 1

            table = make_table(table_lines)

            if table:

                story.extend([
                    Spacer(1, 3),
                    table,
                    Spacer(1, 8)
                ])

            continue


        if line.startswith("- "):

            while (
                i < len(lines)
                and lines[i].strip().startswith("- ")
            ):

                item = lines[i].strip()[2:]

                # Skip old chart filename bullets.
                if not item.startswith("outputs/charts/"):

                    story.append(
                        Paragraph(
                            "• " + inline_markup(item),
                            styles["BodyModern"]
                        )
                    )

                i += 1

            continue


        if re.match(r"^\d+\.\s", line):

            item = re.sub(r"^\d+\.\s*", "", line)

            story.append(
                Paragraph(
                    "• " + inline_markup(item),
                    styles["BodyModern"]
                )
            )

            i += 1

            continue


        story.append(
            Paragraph(
                inline_markup(line),
                styles["BodyModern"]
            )
        )

        i += 1


    if not charts_added:

        raise ValueError(
            "The Data Visualisation section was not found in the Markdown report."
        )


    return story


def main():

    if not SOURCE.exists():

        raise FileNotFoundError(
            f"Report not found: {SOURCE}"
        )


    markdown = SOURCE.read_text(encoding="utf-8")

    doc = SimpleDocTemplate(

        str(OUTPUT),

        pagesize=A4,

        rightMargin=18 * mm,

        leftMargin=18 * mm,

        topMargin=17 * mm,

        bottomMargin=22 * mm,

        title="Mudra Loan Default Risk Analysis - CA2 Report",

        author="CA2 Project"

    )


    doc.build(

        build_story(markdown),

        onFirstPage=cover_page,

        onLaterPages=content_page

    )


    print(f"Modern PDF created: {OUTPUT}")

    print(f"PDF size: {OUTPUT.stat().st_size:,} bytes")

    print("Embedded charts: 5")


if __name__ == "__main__":

    main()
