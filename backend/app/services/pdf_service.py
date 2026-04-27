from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.schemas import EarningsSummaryResponse


def _bullet_lines(items: list[str]) -> str:
    return "".join(f"<br/>- {item}" for item in items)


def build_pdf(summary: EarningsSummaryResponse) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, leftMargin=40, rightMargin=40)
    styles = getSampleStyleSheet()
    body = ParagraphStyle("Body", parent=styles["BodyText"], leading=14)

    elements = [
        Paragraph(
            f"<b>{summary.company_name} ({summary.ticker}) Earnings Summary</b>",
            styles["Title"],
        ),
        Paragraph(f"Report Date: {summary.as_of_date.isoformat()}", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("<b>Executive Summary</b>", styles["Heading3"]),
        Paragraph(summary.summary, body),
        Spacer(1, 12),
        Paragraph("<b>Metrics</b>", styles["Heading3"]),
    ]

    metrics_data = [["Metric", "Value"]] + [[m.label, m.value] for m in summary.metrics]
    table = Table(metrics_data, colWidths=[250, 230])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ]
        )
    )
    elements.extend([table, Spacer(1, 12)])

    elements.extend(
        [
            Paragraph("<b>Highlights</b>", styles["Heading3"]),
            Paragraph(_bullet_lines(summary.highlights), body),
            Spacer(1, 12),
            Paragraph("<b>Watchpoints</b>", styles["Heading3"]),
            Paragraph(_bullet_lines(summary.watchpoints), body),
            Spacer(1, 12),
            Paragraph("<b>Sources</b>", styles["Heading3"]),
        ]
    )

    for source in summary.sources:
        elements.append(Paragraph(f"- {source.label}: {source.url}", body))

    elements.extend(
        [
            Spacer(1, 16),
            Paragraph("Internal Use Only", styles["Italic"]),
        ]
    )

    doc.build(elements)
    return buffer.getvalue()
