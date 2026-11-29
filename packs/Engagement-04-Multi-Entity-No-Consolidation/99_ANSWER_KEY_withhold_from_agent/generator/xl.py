from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BOLD = Font(bold=True); HDR = PatternFill("solid", fgColor="1F3864"); HF = Font(bold=True, color="FFFFFF")
MONEY = '#,##0;(#,##0);"-"'; MONEY2 = '#,##0.00;(#,##0.00);"-"'
THIN = Side(style="thin"); TOP = Border(top=THIN); DBL = Border(top=THIN, bottom=Side(style="double"))

def sheet(wb, title, first=False):
    if first:
        ws = wb.active; ws.title = title
    else:
        ws = wb.create_sheet(title)
    return ws

def title_block(ws, lines):
    for i, l in enumerate(lines, 1):
        ws.cell(row=i, column=1, value=l).font = Font(bold=(i == 1), size=(13 if i == 1 else 10))
    return len(lines) + 2

def table(ws, r0, headers, rows, money=(), widths=None, total_label=None, money_fmt=MONEY, total_cols=None):
    for j, h in enumerate(headers, 1):
        c = ws.cell(row=r0, column=j, value=h); c.font = HF; c.fill = HDR; c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=r0 + i, column=j, value=v)
            if j - 1 in money: c.number_format = money_fmt
    end = r0 + len(rows)
    if total_label is not None:
        tr = end + 1
        ws.cell(row=tr, column=1, value=total_label).font = BOLD
        for j in (total_cols if total_cols is not None else money):
            col = get_column_letter(j + 1)
            c = ws.cell(row=tr, column=j + 1, value=f"=SUM({col}{r0+1}:{col}{end})")
            c.number_format = money_fmt; c.font = BOLD; c.border = DBL
        end = tr
    if widths:
        for j, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = ws.cell(row=r0 + 1, column=1)
    return end + 2
