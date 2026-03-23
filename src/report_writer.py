# src/report_writer.py
# Purpose: Export all analysis into a formatted multi-sheet Excel report

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side
)
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from datetime import datetime


# ── Color constants ───────────────────────────────────────────
NAVY        = "1F4E79"   # header background
WHITE       = "FFFFFF"   # header text
LIGHT_BLUE  = "D6E4F0"   # alternate row
RED_BG      = "FFCCCC"   # high severity alert
YELLOW_BG   = "FFF2CC"   # medium severity alert
GREEN_BG    = "C6EFCE"   # positive / good
DARK_TEXT   = "000000"   # body text
TITLE_COLOR = "1F4E79"   # section titles


# ── Reusable style helpers ────────────────────────────────────

def _header_style():
    return Font(bold=True, color=WHITE, name="Arial", size=11)

def _title_style():
    return Font(bold=True, color=TITLE_COLOR, name="Arial", size=14)

def _body_style():
    return Font(name="Arial", size=10)

def _thin_border():
    side = Side(style="thin")
    return Border(left=side, right=side, top=side, bottom=side)

def _fill(hex_color):
    return PatternFill("solid", start_color=hex_color)


def _style_header_row(ws, row_num, num_cols):
    """Apply navy background + white bold text to header row."""
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row_num, column=col)
        cell.fill      = _fill(NAVY)
        cell.font      = _header_style()
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border    = _thin_border()


def _style_data_rows(ws, start_row, end_row, num_cols):
    """Apply alternating row colors + borders to data rows."""
    for row in range(start_row, end_row + 1):
        # Alternate between light blue and white
        bg = LIGHT_BLUE if row % 2 == 0 else WHITE
        for col in range(1, num_cols + 1):
            cell = ws.cell(row=row, column=col)
            cell.fill      = _fill(bg)
            cell.font      = _body_style()
            cell.border    = _thin_border()
            cell.alignment = Alignment(vertical="center")


def _auto_column_width(ws, min_width=10, max_width=40):
    """Auto-size columns based on content length."""
    for col in ws.columns:
        max_len = max(
            len(str(cell.value or "")) for cell in col
        )
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = min(
            max(max_len + 2, min_width), max_width
        )


def _write_dataframe(ws, df, title="", start_row=1):
    """
    Write a DataFrame to a worksheet with full formatting.
    Returns the next empty row number after the table.
    """
    r = start_row

    # Write title if provided
    if title:
        cell = ws.cell(row=r, column=1, value=title)
        cell.font = _title_style()
        r += 1

    # Write column headers
    headers = list(df.columns)
    for c, header in enumerate(headers, 1):
        ws.cell(row=r, column=c, value=header)
    _style_header_row(ws, r, len(headers))
    header_row = r
    r += 1

    # Write data rows
    for row_data in dataframe_to_rows(df, index=False, header=False):
        for c, value in enumerate(row_data, 1):
            ws.cell(row=r, column=c, value=value)
        r += 1

    # Apply alternating colors to data
    _style_data_rows(ws, header_row + 1, r - 1, len(headers))

    # Freeze top rows so headers stay visible when scrolling
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)

    # Auto-size columns
    _auto_column_width(ws)

    return r


# ── Individual sheet writers ──────────────────────────────────

def _write_cover(wb, df, quality_report):
    """Cover sheet with project summary and data quality stats."""
    ws = wb.create_sheet("📋 Cover", 0)
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 30

    # Title
    ws["A1"] = "🧾 Smart Expense Analyzer Report"
    ws["A1"].font = Font(
        bold=True, color=TITLE_COLOR, name="Arial", size=18
    )

    ws["A2"] = f"Generated on: {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
    ws["A2"].font = Font(italic=True, color="808080", name="Arial", size=10)

    # Section header
    ws["A4"] = "DATA QUALITY SUMMARY"
    ws["A4"].font = Font(bold=True, name="Arial", size=12, color=TITLE_COLOR)

    # Stats rows
    stats = [
        ("Original Rows",        quality_report.get("original_rows", "-")),
        ("Rows Removed (Amount)",quality_report.get("removed_bad_amount", 0)),
        ("Rows Removed (Date)",  quality_report.get("removed_bad_date", 0)),
        ("Duplicates Removed",   quality_report.get("duplicates_removed", 0)),
        ("Final Clean Rows",     quality_report.get("final_rows", "-")),
        ("Date Range",           quality_report.get("date_range", "-")),
        ("Total Spend",          f"₹{df['Amount'].sum():,.2f}"),
        ("Total Transactions",   len(df)),
        ("Categories Found",     df["Category"].nunique()),
        ("Months Covered",       df["Month"].nunique()),
    ]

    for i, (label, value) in enumerate(stats, start=5):
        label_cell = ws.cell(row=i, column=1, value=label)
        value_cell = ws.cell(row=i, column=2, value=str(value))
        label_cell.font = Font(bold=True, name="Arial", size=10)
        value_cell.font = Font(name="Arial", size=10)
        # Alternate row colors
        bg = LIGHT_BLUE if i % 2 == 0 else WHITE
        label_cell.fill = _fill(bg)
        value_cell.fill = _fill(bg)

    # Sheets guide
    ws["A16"] = "REPORT SHEETS"
    ws["A16"].font = Font(bold=True, name="Arial", size=12, color=TITLE_COLOR)

    sheets_guide = [
        ("📋 Cover",           "This summary page"),
        ("🧹 Cleaned Data",    "All transactions after cleaning"),
        ("📊 Monthly Summary", "Month-wise spend by category"),
        ("🏷️ Categories",      "Total spend per category"),
        ("💡 Insights",        "Auto-generated financial insights"),
        ("⚠️ Alerts",          "Overspending alerts by severity"),
        ("💳 Payments",        "Spend by payment method"),
        ("🏪 Merchants",       "Top 10 merchants by spend"),
    ]

    for i, (sheet, desc) in enumerate(sheets_guide, start=17):
        ws.cell(row=i, column=1, value=sheet).font = Font(
            bold=True, name="Arial", size=10
        )
        ws.cell(row=i, column=2, value=desc).font = Font(
            name="Arial", size=10
        )


def _write_cleaned_data(wb, df):
    """Sheet with all cleaned and categorized transactions."""
    ws = wb.create_sheet("🧹 Cleaned Data")

    # Drop helper columns user doesn't need to see
    display_cols = [
        "Date", "Description", "Amount",
        "Category", "Auto_Tagged", "Payment Method", "Notes",
        "Month", "Day_of_Week"
    ]
    # Only keep columns that exist
    cols = [c for c in display_cols if c in df.columns]
    _write_dataframe(ws, df[cols], title="All Cleaned Transactions")


def _write_monthly(wb, monthly_df):
    """Sheet with month × category pivot."""
    ws = wb.create_sheet("📊 Monthly Summary")
    _write_dataframe(ws, monthly_df, title="Monthly Spend by Category")


def _write_categories(wb, category_df):
    """Sheet with category-wise totals."""
    ws = wb.create_sheet("🏷️ Categories")
    _write_dataframe(ws, category_df, title="Spend by Category")


def _write_insights(wb, insights):
    """Sheet with all generated insights grouped by section."""
    ws = wb.create_sheet("💡 Insights")
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 85

    # Title
    ws["A1"] = "💡 Smart Financial Insights"
    ws["A1"].font = _title_style()

    # Header row
    ws["A2"] = "Section"
    ws["B2"] = "Insight"
    _style_header_row(ws, 2, 2)

    # Write each insight
    for i, item in enumerate(insights, start=3):
        section_cell = ws.cell(row=i, column=1, value=item["Section"])
        insight_cell = ws.cell(row=i, column=2, value=item["Insight"])

        section_cell.font = Font(bold=True, name="Arial", size=10)
        insight_cell.font = Font(name="Arial", size=10)

        # Wrap long insight text
        insight_cell.alignment = Alignment(wrap_text=True)

        # Alternate row colors
        bg = LIGHT_BLUE if i % 2 == 0 else WHITE
        section_cell.fill = _fill(bg)
        insight_cell.fill = _fill(bg)

        section_cell.border = _thin_border()
        insight_cell.border = _thin_border()

        ws.row_dimensions[i].height = 22


def _write_alerts(wb, alerts_df):
    """Sheet with overspending alerts — color coded by severity."""
    ws = wb.create_sheet("⚠️ Alerts")

    if alerts_df is None or alerts_df.empty:
        ws["A1"] = "✅ No overspending detected!"
        ws["A1"].font = Font(
            bold=True, color="00B050", name="Arial", size=14
        )
        return

    _write_dataframe(ws, alerts_df, title="⚠️ Overspending Alerts")

    # Color code rows by severity (start at row 3 — row 1=title, row 2=header)
    sev_col_idx = list(alerts_df.columns).index("Severity") + 1
    num_cols    = len(alerts_df.columns)

    for row in range(3, len(alerts_df) + 3):
        sev_cell = ws.cell(row=row, column=sev_col_idx)
        if sev_cell.value == "High":
            bg = RED_BG
        elif sev_cell.value == "Medium":
            bg = YELLOW_BG
        else:
            bg = WHITE

        for col in range(1, num_cols + 1):
            ws.cell(row=row, column=col).fill = _fill(bg)


def _write_payments(wb, payment_df):
    """Sheet with payment method breakdown."""
    ws = wb.create_sheet("💳 Payments")
    _write_dataframe(ws, payment_df, title="Spend by Payment Method")


def _write_merchants(wb, merchant_df):
    """Sheet with top merchants."""
    ws = wb.create_sheet("🏪 Merchants")
    _write_dataframe(ws, merchant_df, title="Top 10 Merchants by Spend")

def _write_predictions(wb, pred_df, explanation):
    """Sheet with ML predictions and model explanation."""
    ws = wb.create_sheet("🔮 Predictions")

    # Write title
    ws["A1"] = "🔮 Next Month Expense Predictions"
    ws["A1"].font = _title_style()

    # Write model explanation box
    ws["A2"] = "ℹ️ Model Info"
    ws["A2"].font = Font(bold=True, name="Arial", size=10,
                         color=TITLE_COLOR)

    explanations = [
        f"Model: {explanation['Model']}  |  "
        f"Logic: {explanation['Logic']}  |  "
        f"Note: {explanation['Limitation']}"
    ]
    ws["B2"] = explanations[0]
    ws["B2"].font = Font(italic=True, name="Arial",
                         size=9, color="808080")
    ws["B2"].alignment = Alignment(wrap_text=True)
    ws.row_dimensions[2].height = 30

    if pred_df.empty:
        ws["A4"] = "⚠️ Not enough data for predictions (need 2+ months)."
        return

    # Write predictions table starting at row 4
    _write_dataframe(ws, pred_df, start_row=4)

    # Color code trend column
    trend_col_idx = list(pred_df.columns).index("Trend") + 1
    num_cols      = len(pred_df.columns)

    for row in range(5, len(pred_df) + 5):
        trend_cell = ws.cell(row=row, column=trend_col_idx)
        if trend_cell.value and "Rising" in str(trend_cell.value):
            bg = YELLOW_BG    # Rising = caution
        elif trend_cell.value and "Falling" in str(trend_cell.value):
            bg = GREEN_BG     # Falling = good
        else:
            bg = WHITE

        for col in range(1, num_cols + 1):
            ws.cell(row=row, column=col).fill = _fill(bg)
# ── Master report generator ───────────────────────────────────

def generate_report(
    output_path,
    df,
    monthly_df,
    category_df,
    insights,
    alerts_df,
    payment_df,
    merchant_df,
    quality_report,
    pred_df=None,
    explanation=None,
):
    """
    Creates the full Excel workbook with all sheets.
    Saves to output_path.
    """
    print("\n📝 Writing Excel report...")

    # Create workbook and remove default empty sheet
    wb = Workbook()
    wb.remove(wb.active)

    # Write each sheet
    _write_cover(wb, df, quality_report)
    print("   ✅ Cover sheet")

    _write_cleaned_data(wb, df)
    print("   ✅ Cleaned Data sheet")

    _write_monthly(wb, monthly_df)
    print("   ✅ Monthly Summary sheet")

    _write_categories(wb, category_df)
    print("   ✅ Categories sheet")

    _write_insights(wb, insights)
    print("   ✅ Insights sheet")

    _write_alerts(wb, alerts_df)
    print("   ✅ Alerts sheet")

    _write_payments(wb, payment_df)
    print("   ✅ Payments sheet")

    _write_merchants(wb, merchant_df)
    print("   ✅ Merchants sheet")
    _write_merchants(wb, merchant_df)
    print("   ✅ Merchants sheet")

    # ── NEW: Predictions sheet ────────────────────────────────
    if pred_df is not None:
        _write_predictions(wb, pred_df, explanation or {})
        print("   ✅ Predictions sheet")
    # Save the workbook
    wb.save(output_path)
    print(f"\n   💾 Report saved → {output_path}")
    