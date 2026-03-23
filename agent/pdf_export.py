# agent/pdf_export.py
# Purpose: Generate PDF using ReportLab (stable, no font issues)

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import pandas as pd


# ── Color constants ───────────────────────────────────────────
NAVY        = colors.HexColor("#1F4E79")
LIGHT_BLUE  = colors.HexColor("#D6E4F0")
WHITE       = colors.white
RED_LIGHT   = colors.HexColor("#FFCCCC")
YELLOW_LIGHT= colors.HexColor("#FFF2CC")
GREEN_LIGHT = colors.HexColor("#C6EFCE")
GREY_TEXT   = colors.HexColor("#666666")


def _clean(text):
    """Remove emojis and non-ASCII characters safely."""
    if not isinstance(text, str):
        text = str(text)
    # Replace common special chars
    replacements = {
        "\u2014": "-", "\u2013": "-",
        "\u20b9": "Rs.", "\u2b06": "",
        "\u2b07": "", "\u27a1": "",
        "\u2705": "", "\u26a0": "",
        "\u2714": "", "\u2018": "'",
        "\u2019": "'", "\u201c": '"',
        "\u201d": '"',
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    # Remove anything non-ASCII
    return text.encode("ascii", "ignore").decode("ascii").strip()


def _get_styles():
    """Create all paragraph styles."""
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent    = styles["Title"],
        fontSize  = 18,
        textColor = NAVY,
        spaceAfter= 4,
        alignment = TA_CENTER,
    )
    subtitle_style = ParagraphStyle(
        "SubTitle",
        parent    = styles["Normal"],
        fontSize  = 9,
        textColor = GREY_TEXT,
        spaceAfter= 8,
        alignment = TA_CENTER,
    )
    section_style = ParagraphStyle(
        "SectionHead",
        parent     = styles["Heading2"],
        fontSize   = 12,
        textColor  = NAVY,
        spaceBefore= 12,
        spaceAfter = 4,
        borderPad  = 4,
    )
    body_style = ParagraphStyle(
        "Body",
        parent    = styles["Normal"],
        fontSize  = 9,
        textColor = colors.black,
        spaceAfter= 2,
    )
    insight_style = ParagraphStyle(
        "Insight",
        parent     = styles["Normal"],
        fontSize   = 9,
        textColor  = colors.black,
        leftIndent = 12,
        spaceAfter = 3,
    )
    section_sub_style = ParagraphStyle(
        "SectionSub",
        parent     = styles["Normal"],
        fontSize   = 10,
        textColor  = NAVY,
        spaceBefore= 8,
        spaceAfter = 2,
        fontName   = "Helvetica-Bold",
    )

    return {
        "title":       title_style,
        "subtitle":    subtitle_style,
        "section":     section_style,
        "body":        body_style,
        "insight":     insight_style,
        "section_sub": section_sub_style,
    }


def _table_style_base():
    """Base table style used for all tables."""
    return [
        # Header row
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR",  (0, 0), (-1, 0), WHITE),
        ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",   (0, 0), (-1, 0), 8),
        ("ALIGN",      (0, 0), (-1, 0), "CENTER"),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        # Data rows
        ("FONTNAME",   (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",   (0, 1), (-1, -1), 8),
        ("GRID",       (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [WHITE, LIGHT_BLUE]),
        ("TOPPADDING",    (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING",   (0, 0), (-1, -1), 4),
    ]


def generate_pdf(
    output_path,
    df,
    monthly_df,
    category_df,
    insights,
    alerts_df,
    pred_df,
    quality_report,
):
    """
    Generates a full PDF report using ReportLab.
    Saves to output_path. Returns the path.
    """

    # Page width usable = 210 - 20 - 20 = 170mm
    doc = SimpleDocTemplate(
        output_path,
        pagesize    = A4,
        leftMargin  = 20 * mm,
        rightMargin = 20 * mm,
        topMargin   = 20 * mm,
        bottomMargin= 20 * mm,
    )

    styles  = _get_styles()
    story   = []   # List of all PDF elements
    page_w  = 170 * mm   # usable width

    # ── Title ────────────────────────────────────────────────
    story.append(Paragraph(
        "Smart Expense Analyzer", styles["title"]
    ))
    story.append(Paragraph(
        f"Summary Report | "
        f"Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
        styles["subtitle"]
    ))
    story.append(Spacer(1, 8 * mm))

    # ════════════════════════════════════════════
    #  SECTION 1 — DATA QUALITY
    # ════════════════════════════════════════════
    story.append(Paragraph(
        "1. Data Quality Summary", styles["section"]
    ))

    q_data = [
        ["Metric", "Value"],
        ["Original Rows",
         str(quality_report.get("original_rows", "-"))],
        ["Rows Removed (Amount)",
         str(quality_report.get("removed_bad_amount", 0))],
        ["Rows Removed (Date)",
         str(quality_report.get("removed_bad_date", 0))],
        ["Duplicates Removed",
         str(quality_report.get("duplicates_removed", 0))],
        ["Final Clean Rows",
         str(quality_report.get("final_rows", "-"))],
        ["Date Range",
         _clean(str(quality_report.get("date_range", "-")))],
    ]
    q_table = Table(
        q_data,
        colWidths=[90 * mm, 80 * mm]
    )
    q_table.setStyle(TableStyle(_table_style_base()))
    story.append(q_table)
    story.append(Spacer(1, 6 * mm))

    # ════════════════════════════════════════════
    #  SECTION 2 — OVERALL SUMMARY
    # ════════════════════════════════════════════
    story.append(Paragraph(
        "2. Overall Expense Summary", styles["section"]
    ))

    total_spend = df["Amount"].sum()
    total_txn   = len(df)
    days        = (
        df["Date"].max() - df["Date"].min()
    ).days + 1
    daily_avg   = total_spend / max(days, 1)
    top_cat     = category_df.iloc[0]["Category"]
    top_amt     = category_df.iloc[0]["Total_Spent"]

    s_data = [
        ["Metric",             "Value"],
        ["Total Spend",        f"Rs.{total_spend:,.2f}"],
        ["Total Transactions", str(total_txn)],
        ["Period Covered",     f"{days} days"],
        ["Daily Average",      f"Rs.{daily_avg:,.2f}"],
        ["Top Category",
         f"{_clean(top_cat)} (Rs.{top_amt:,.0f})"],
        ["Categories Found",   str(df["Category"].nunique())],
        ["Months Covered",     str(df["Month"].nunique())],
        ["Overspending Alerts",str(
            len(alerts_df)
            if alerts_df is not None and not alerts_df.empty
            else 0
        )],
    ]
    s_table = Table(
        s_data,
        colWidths=[90 * mm, 80 * mm]
    )
    s_table.setStyle(TableStyle(_table_style_base()))
    story.append(s_table)
    story.append(Spacer(1, 6 * mm))

    # ════════════════════════════════════════════
    #  SECTION 3 — CATEGORY BREAKDOWN
    # ════════════════════════════════════════════
    story.append(Paragraph(
        "3. Category Wise Breakdown", styles["section"]
    ))

    # colWidths must add to 170mm
    # 50 + 35 + 30 + 35 + 20 = 170
    cat_data = [["Category", "Total Spent",
                 "Txns", "Avg/Txn", "% Total"]]
    for _, row in category_df.iterrows():
        cat_data.append([
            _clean(str(row["Category"])),
            f"Rs.{row['Total_Spent']:,.0f}",
            str(int(row["Num_Transactions"])),
            f"Rs.{row['Avg_Transaction']:,.0f}",
            f"{row['Pct_of_Total']}%",
        ])
    cat_table = Table(
        cat_data,
        colWidths=[
            50*mm, 35*mm, 25*mm, 35*mm, 25*mm
        ]
    )
    cat_table.setStyle(TableStyle(_table_style_base()))
    story.append(cat_table)
    story.append(Spacer(1, 6 * mm))

    # ════════════════════════════════════════════
    #  SECTION 4 — MONTHLY SUMMARY
    # ════════════════════════════════════════════
    story.append(Paragraph(
        "4. Monthly Summary", styles["section"]
    ))

    # 40 + 45 + 45 + 40 = 170
    mon_data = [["Month", "Total Spend",
                 "Transactions", "Avg/Txn"]]
    for _, row in monthly_df.iterrows():
        mon_data.append([
            _clean(str(row["Month"])),
            f"Rs.{row['Total']:,.0f}",
            str(int(row["Num_Transactions"])),
            f"Rs.{row['Avg_Transaction']:,.0f}",
        ])
    mon_table = Table(
        mon_data,
        colWidths=[40*mm, 45*mm, 45*mm, 40*mm]
    )
    mon_table.setStyle(TableStyle(_table_style_base()))
    story.append(mon_table)

    # ── Page break before insights ────────────────────────────
    story.append(PageBreak())

    # ════════════════════════════════════════════
    #  SECTION 5 — INSIGHTS
    # ════════════════════════════════════════════
    story.append(Paragraph(
        "5. Smart Financial Insights", styles["section"]
    ))

    current_section = ""
    for item in insights:
        sec = item["Section"]
        if sec != current_section:
            current_section = sec
            story.append(Paragraph(
                _clean(sec), styles["section_sub"]
            ))
        story.append(Paragraph(
            f"- {_clean(item['Insight'])}",
            styles["insight"]
        ))
    story.append(Spacer(1, 6 * mm))

    # ════════════════════════════════════════════
    #  SECTION 6 — OVERSPENDING ALERTS
    # ════════════════════════════════════════════
    story.append(Paragraph(
        "6. Overspending Alerts", styles["section"]
    ))

    if alerts_df is None or alerts_df.empty:
        story.append(Paragraph(
            "No overspending detected - great financial discipline!",
            styles["body"]
        ))
    else:
        # 28 + 32 + 28 + 28 + 28 + 26 = 170
        alert_data = [
            ["Month", "Category", "Spent",
             "Limit", "Over By", "Severity"]
        ]
        for _, row in alerts_df.iterrows():
            alert_data.append([
                _clean(str(row["Month"])),
                _clean(str(row["Category"])),
                f"Rs.{row['Amount_Spent']:,.0f}",
                f"Rs.{row['Safe_Limit']:,.0f}",
                f"Rs.{row['Excess_Amount']:,.0f}",
                _clean(str(row["Severity"])),
            ])

        alert_table = Table(
            alert_data,
            colWidths=[
                28*mm, 32*mm, 28*mm,
                28*mm, 28*mm, 26*mm
            ]
        )
        # Base style
        alert_style = _table_style_base()

        # Add red/yellow for severity rows
        for i, row in enumerate(
            alerts_df.itertuples(), start=1
        ):
            if row.Severity == "High":
                alert_style.append((
                    "BACKGROUND",
                    (0, i), (-1, i),
                    RED_LIGHT
                ))
            else:
                alert_style.append((
                    "BACKGROUND",
                    (0, i), (-1, i),
                    YELLOW_LIGHT
                ))

        alert_table.setStyle(TableStyle(alert_style))
        story.append(alert_table)

    story.append(Spacer(1, 6 * mm))

    # ════════════════════════════════════════════
    #  SECTION 7 — ML PREDICTIONS
    # ════════════════════════════════════════════
    story.append(Paragraph(
        "7. Next Month ML Predictions", styles["section"]
    ))

    story.append(Paragraph(
        "Model: Linear Regression | "
        "Predicts based on monthly spend trend.",
        styles["body"]
    ))
    story.append(Spacer(1, 3 * mm))

    if pred_df is None or pred_df.empty:
        story.append(Paragraph(
            "Not enough data for predictions (need 2+ months).",
            styles["body"]
        ))
    else:
        # 42 + 33 + 33 + 38 + 24 = 170
        pred_data = [
            ["Category", "Last Month",
             "Predicted", "Trend", "vs Avg"]
        ]
        for _, row in pred_df.iterrows():
            trend = (
                str(row["Trend"])
                .replace("📈 ", "").replace("📉 ", "")
                .replace("➡️ ", "").strip()
            )
            pred_data.append([
                _clean(str(row["Category"])),
                f"Rs.{row['Last_Month_Actual']:,.0f}",
                f"Rs.{row['Predicted_Next_Month']:,.0f}",
                _clean(trend),
                _clean(str(row["Change_vs_Avg"])),
            ])

        # Total row
        total_pred = pred_df["Predicted_Next_Month"].sum()
        pred_data.append([
            "TOTAL PREDICTED", "",
            f"Rs.{total_pred:,.0f}", "", ""
        ])

        pred_table = Table(
            pred_data,
            colWidths=[
                42*mm, 33*mm, 33*mm,
                38*mm, 24*mm
            ]
        )
        pred_style = _table_style_base()

        # Style total row
        last_row = len(pred_data) - 1
        pred_style += [
            ("BACKGROUND",
             (0, last_row), (-1, last_row), NAVY),
            ("TEXTCOLOR",
             (0, last_row), (-1, last_row), WHITE),
            ("FONTNAME",
             (0, last_row), (-1, last_row),
             "Helvetica-Bold"),
        ]

        # Color trend cells
        trend_col = 3
        for i, row in enumerate(pred_df.itertuples(), start=1):
            trend_str = str(row.Trend)
            if "Rising" in trend_str:
                pred_style.append((
                    "BACKGROUND",
                    (trend_col, i), (trend_col, i),
                    YELLOW_LIGHT
                ))
            elif "Falling" in trend_str:
                pred_style.append((
                    "BACKGROUND",
                    (trend_col, i), (trend_col, i),
                    GREEN_LIGHT
                ))

        pred_table.setStyle(TableStyle(pred_style))
        story.append(pred_table)

    story.append(Spacer(1, 10 * mm))

    # ── Build PDF ─────────────────────────────────────────────
    doc.build(story)
    return output_path