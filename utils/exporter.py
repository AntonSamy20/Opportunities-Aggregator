"""
utils/exporter.py
Exports a cleaned DataFrame to a professionally formatted Excel workbook
with two sheets: Opportunities and Summary.
"""

import logging
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import (
    Alignment,
    Font,
    GradientFill,
    PatternFill,
    Border,
    Side,
)
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.worksheet.filters import AutoFilter

logger = logging.getLogger(__name__)

# ------------------------------------------------------------------ #
#  Colour palette                                                      #
# ------------------------------------------------------------------ #
BRAND_BLUE    = "1F4E79"   # dark header
ACCENT_BLUE   = "2E75B6"   # secondary header / summary section
LIGHT_BLUE    = "DEEAF1"   # alternating row tint
WHITE         = "FFFFFF"
GOLD          = "C9A227"   # summary values
DARK_TEXT     = "1A1A1A"

OPPORTUNITY_TYPE_COLORS = {
    "Internship":       "D6E4F0",
    "Scholarship":      "D5F5E3",
    "Competition":      "FCF3CF",
    "Hackathon":        "FDEDEC",
    "Training Program": "EBF5FB",
    "Other":            "F2F3F4",
}

# ------------------------------------------------------------------ #
#  Public entry point                                                  #
# ------------------------------------------------------------------ #

def export_to_excel(df: pd.DataFrame, output_path: str | Path) -> None:
    """
    Write df to an Excel file at output_path with:
      - Sheet 1 "Opportunities": full data, formatted table.
      - Sheet 2 "Summary": automatic statistics.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    wb.remove(wb.active)  # remove default blank sheet

    _build_opportunities_sheet(wb, df)
    _build_summary_sheet(wb, df)

    wb.save(str(output_path))
    logger.info("Excel file saved to %s", output_path)


# ------------------------------------------------------------------ #
#  Sheet 1 – Opportunities                                             #
# ------------------------------------------------------------------ #

def _build_opportunities_sheet(wb: Workbook, df: pd.DataFrame) -> None:
    ws = wb.create_sheet("Opportunities")

    columns = list(df.columns)
    n_cols  = len(columns)
    n_rows  = len(df)

    # --- header row ---
    _write_header_row(ws, columns, row=1, fill_hex=BRAND_BLUE)

    # --- data rows ---
    type_col_idx = columns.index("Type") + 1 if "Type" in columns else None

    for r_idx, row_data in enumerate(dataframe_to_rows(df, index=False, header=False), start=2):
        opp_type = str(row_data[type_col_idx - 1]) if type_col_idx else "Other"
        bg = OPPORTUNITY_TYPE_COLORS.get(opp_type, "F9F9F9")

        for c_idx, value in enumerate(row_data, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)
            cell.font      = Font(name="Calibri", size=10, color=DARK_TEXT)
            cell.fill      = PatternFill("solid", fgColor=bg)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            _apply_thin_border(cell)

    # --- freeze pane & filters ---
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(n_cols)}{n_rows + 1}"

    # --- column widths ---
    _auto_width(ws, df, columns)

    # --- row heights for data rows ---
    for row in ws.iter_rows(min_row=2, max_row=n_rows + 1):
        ws.row_dimensions[row[0].row].height = 30

    # --- title banner above the table ---
    ws.insert_rows(1)
    ws.insert_rows(1)
    ws.merge_cells(f"A1:{get_column_letter(n_cols)}1")
    banner = ws["A1"]
    banner.value     = "🎓 Student Opportunities Aggregator"
    banner.font      = Font(name="Calibri", size=16, bold=True, color=WHITE)
    banner.fill      = PatternFill("solid", fgColor=BRAND_BLUE)
    banner.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 32

    ws.merge_cells(f"A2:{get_column_letter(n_cols)}2")
    sub = ws["A2"]
    sub.value     = f"Total Opportunities: {len(df)}  |  Sources: {df['Source'].nunique()}  |  Date Scraped: {df['Date Scraped'].iloc[0] if len(df) else 'N/A'}"
    sub.font      = Font(name="Calibri", size=10, italic=True, color=WHITE)
    sub.fill      = PatternFill("solid", fgColor=ACCENT_BLUE)
    sub.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 20


# ------------------------------------------------------------------ #
#  Sheet 2 – Summary                                                   #
# ------------------------------------------------------------------ #

def _build_summary_sheet(wb: Workbook, df: pd.DataFrame) -> None:
    ws = wb.create_sheet("Summary")
    ws.sheet_view.showGridLines = False

    row = 1

    # ---- Banner ----
    ws.merge_cells("A1:D1")
    banner = ws["A1"]
    banner.value     = "📊 Opportunities Summary Dashboard"
    banner.font      = Font(name="Calibri", size=14, bold=True, color=WHITE)
    banner.fill      = PatternFill("solid", fgColor=BRAND_BLUE)
    banner.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 32
    row = 3

    # ---- Section: Overall Statistics ----
    row = _section_header(ws, "Overall Statistics", row, span=4)
    stat_labels = [
        ("Total Opportunities",  len(df)),
        ("Total Internships",    int((df["Type"] == "Internship").sum())),
        ("Total Scholarships",   int((df["Type"] == "Scholarship").sum())),
        ("Total Competitions",   int((df["Type"] == "Competition").sum())),
        ("Total Hackathons",     int((df["Type"] == "Hackathon").sum())),
        ("Total Training Programs", int((df["Type"] == "Training Program").sum())),
        ("Other / Uncategorised", int((df["Type"] == "Other").sum())),
    ]
    for label, value in stat_labels:
        row = _stat_row(ws, label, value, row)
    row += 1

    # ---- Section: By Source ----
    row = _section_header(ws, "Opportunities by Source", row, span=4)
    by_source = df.groupby("Source").size().sort_values(ascending=False)
    for src, count in by_source.items():
        row = _stat_row(ws, str(src), int(count), row)
    row += 1

    # ---- Section: By Category ----
    row = _section_header(ws, "Opportunities by Category", row, span=4)
    by_cat = df.groupby("Category").size().sort_values(ascending=False)
    for cat, count in by_cat.items():
        row = _stat_row(ws, str(cat), int(count), row)
    row += 1

    # ---- Section: By Location (top 10) ----
    row = _section_header(ws, "Top Locations", row, span=4)
    by_loc = df.groupby("Location").size().sort_values(ascending=False).head(10)
    for loc, count in by_loc.items():
        row = _stat_row(ws, str(loc), int(count), row)

    # ---- Column widths ----
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 42
    ws.column_dimensions["C"].width = 16
    ws.column_dimensions["D"].width = 4


# ------------------------------------------------------------------ #
#  Helpers                                                             #
# ------------------------------------------------------------------ #

def _write_header_row(ws, columns: list[str], row: int, fill_hex: str) -> None:
    for c_idx, col_name in enumerate(columns, start=1):
        cell = ws.cell(row=row, column=c_idx, value=col_name)
        cell.font      = Font(name="Calibri", size=11, bold=True, color=WHITE)
        cell.fill      = PatternFill("solid", fgColor=fill_hex)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        _apply_thin_border(cell)
    ws.row_dimensions[row].height = 22


def _section_header(ws, title: str, row: int, span: int = 4) -> int:
    ws.merge_cells(f"B{row}:D{row}")
    cell = ws.cell(row=row, column=2, value=title)
    cell.font      = Font(name="Calibri", size=11, bold=True, color=WHITE)
    cell.fill      = PatternFill("solid", fgColor=ACCENT_BLUE)
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 22
    return row + 1


def _stat_row(ws, label: str, value: int, row: int) -> int:
    # label cell
    lc = ws.cell(row=row, column=2, value=label)
    lc.font      = Font(name="Calibri", size=10, color=DARK_TEXT)
    lc.fill      = PatternFill("solid", fgColor=LIGHT_BLUE)
    lc.alignment = Alignment(horizontal="left", vertical="center", indent=2)
    _apply_thin_border(lc)

    # value cell
    vc = ws.cell(row=row, column=3, value=value)
    vc.font      = Font(name="Calibri", size=10, bold=True, color=BRAND_BLUE)
    vc.fill      = PatternFill("solid", fgColor=LIGHT_BLUE)
    vc.alignment = Alignment(horizontal="center", vertical="center")
    _apply_thin_border(vc)

    ws.row_dimensions[row].height = 18
    return row + 1


def _apply_thin_border(cell) -> None:
    thin = Side(style="thin", color="D0D0D0")
    cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)


def _auto_width(ws, df: pd.DataFrame, columns: list[str]) -> None:
    """Auto-adjust column widths with sensible min/max bounds."""
    col_widths = {col: len(col) + 2 for col in columns}
    for _, row_data in df.iterrows():
        for col in columns:
            val = str(row_data[col]) if row_data[col] else ""
            col_widths[col] = max(col_widths[col], min(len(val), 60))

    override = {
        "Title":            40,
        "Description":      55,
        "Application Link": 45,
        "Organization":     28,
        "Category":         25,
        "Location":         22,
        "Deadline":         18,
        "Date Scraped":     16,
        "Source":           16,
        "Type":             18,
    }

    for c_idx, col in enumerate(columns, start=1):
        width = override.get(col, max(col_widths[col], 12))
        ws.column_dimensions[get_column_letter(c_idx)].width = width
