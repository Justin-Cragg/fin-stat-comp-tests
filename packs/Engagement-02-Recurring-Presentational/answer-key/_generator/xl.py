from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from datetime import date, datetime

NUM = '#,##0.00;(#,##0.00);"-"'
BOLD = Font(bold=True)
HDR_FILL = PatternFill("solid", fgColor="DDE6F0")
TOTAL_BORDER = Border(top=Side(style="thin"), bottom=Side(style="double"))
TITLE = Font(bold=True, size=13)

class Book:
    def __init__(self):
        self.wb = Workbook()
        self._first = True

    def sheet(self, name, title_lines=(), header=None, rows=(), widths=None, totals=None, num_cols=None, notes=()):
        if self._first:
            ws = self.wb.active; ws.title = name; self._first = False
        else:
            ws = self.wb.create_sheet(name)
        r = 1
        for i, t in enumerate(title_lines):
            ws.cell(r, 1, t).font = TITLE if i == 0 else BOLD
            r += 1
        if title_lines:
            r += 1
        hdr_row = None
        if header:
            for c, h in enumerate(header, 1):
                cell = ws.cell(r, c, h); cell.font = BOLD; cell.fill = HDR_FILL
                cell.alignment = Alignment(wrap_text=True, vertical="top")
            hdr_row = r
            r += 1
        for row in rows:
            bold = False
            if isinstance(row, dict):
                bold = row.get("bold", False); row = row["v"]
            for c, v in enumerate(row, 1):
                cell = ws.cell(r, c, v)
                if isinstance(v, float) or (isinstance(v, int) and not isinstance(v, bool) and (num_cols and c in num_cols)):
                    cell.number_format = NUM
                if isinstance(v, (date, datetime)):
                    cell.number_format = "dd/mm/yyyy"
                if bold: cell.font = BOLD
            r += 1
        if totals:
            for c, v in enumerate(totals, 1):
                cell = ws.cell(r, c, v); cell.font = BOLD
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    cell.number_format = NUM; cell.border = TOTAL_BORDER
            r += 1
        if notes:
            r += 1
            for n in notes:
                ws.cell(r, 1, n).alignment = Alignment(wrap_text=False)
                r += 1
        if widths:
            for i, w in enumerate(widths, 1):
                ws.column_dimensions[get_column_letter(i)].width = w
        if hdr_row:
            ws.freeze_panes = ws.cell(hdr_row + 1, 1)
        return ws

    def save(self, path):
        self.wb.save(path)

def dc(v):
    """split signed (debit +) into debit, credit columns"""
    return (round(v, 2) if v > 0.004 else None, round(-v, 2) if v < -0.004 else None)
