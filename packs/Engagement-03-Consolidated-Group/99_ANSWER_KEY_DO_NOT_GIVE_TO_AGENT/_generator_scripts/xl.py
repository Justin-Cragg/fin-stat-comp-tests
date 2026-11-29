"""openpyxl helpers"""
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

BOLD = Font(bold=True)
HDR_FILL = PatternFill("solid", fgColor="DDE4EE")
TITLE = Font(bold=True, size=13)
THIN = Side(style="thin", color="999999")
TOPLINE = Border(top=THIN)
NUM = '#,##0;(#,##0);"-"'
NUM2 = '#,##0.00;(#,##0.00);"-"'
PCT = '0.00%'
DATE = 'dd/mm/yyyy'


def new_wb():
    wb = Workbook()
    wb.remove(wb.active)
    return wb


def title(ws, lines, row=1):
    for i, l in enumerate(lines):
        c = ws.cell(row=row + i, column=1, value=l)
        c.font = TITLE if i == 0 else Font(italic=(i > 1), size=10 if i > 1 else 11, bold=(i == 1))
    return row + len(lines) + 1


def header(ws, row, cols, widths=None):
    for j, h in enumerate(cols, 1):
        c = ws.cell(row=row, column=j, value=h)
        c.font = BOLD; c.fill = HDR_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(j)].width = w
    return row + 1


def put(ws, row, values, fmt=None, bold=False, cents=False, fmts=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            c.number_format = (fmts[j - 1] if fmts and fmts[j - 1] else (NUM2 if cents else NUM))
        if hasattr(v, "year") and not isinstance(v, (int, float)):
            c.number_format = DATE
        if bold:
            c.font = BOLD
    return row + 1


def total_row(ws, row, label_col, label, first_row, last_row, cols, cents=False):
    ws.cell(row=row, column=label_col, value=label).font = BOLD
    for col in cols:
        L = get_column_letter(col)
        c = ws.cell(row=row, column=col, value=f"=SUM({L}{first_row}:{L}{last_row})")
        c.font = BOLD; c.border = TOPLINE; c.number_format = NUM2 if cents else NUM
    return row + 1


def widths(ws, ws_widths):
    for j, w in enumerate(ws_widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
