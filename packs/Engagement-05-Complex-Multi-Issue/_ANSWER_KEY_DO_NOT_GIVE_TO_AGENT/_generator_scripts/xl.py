from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

BOLD = Font(bold=True)
HDR_FILL = PatternFill("solid", fgColor="DDE4EE")
NUM = '#,##0.00;(#,##0.00);"-"'
THIN = Side(style="thin", color="999999")

def new_wb():
    wb = Workbook(); wb.remove(wb.active); return wb

def sheet(wb, title, header_lines, columns, rows, widths=None, num_cols=None, total_cols=None, total_label="Total", freeze=True):
    ws = wb.create_sheet(title[:31])
    r = 1
    for i, h in enumerate(header_lines):
        ws.cell(r, 1, h).font = Font(bold=(i == 0), size=12 if i == 0 else 10)
        r += 1
    if header_lines: r += 1
    hr = r
    for c, name in enumerate(columns, 1):
        cell = ws.cell(r, c, name); cell.font = BOLD; cell.fill = HDR_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
    first = r
    for row in rows:
        for c, v in enumerate(row, 1):
            cell = ws.cell(r, c, v)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and (num_cols is None or c in num_cols):
                cell.number_format = NUM
            if isinstance(v, str) and v.startswith("="):
                cell.number_format = NUM
        r += 1
    last = r - 1
    if total_cols:
        ws.cell(r, 1, total_label).font = BOLD
        for c in total_cols:
            col = get_column_letter(c)
            cell = ws.cell(r, c, f"=SUM({col}{first}:{col}{last})")
            cell.font = BOLD; cell.number_format = NUM; cell.border = Border(top=THIN, bottom=Side(style="double"))
        r += 1
    widths = widths or [14] + [40] + [16] * (len(columns) - 2)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    if freeze: ws.freeze_panes = ws.cell(hr + 1, 1)
    return ws, first, last, r
