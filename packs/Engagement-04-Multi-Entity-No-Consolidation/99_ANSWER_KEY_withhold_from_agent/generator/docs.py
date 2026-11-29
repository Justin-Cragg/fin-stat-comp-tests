from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm

_ss = getSampleStyleSheet()
LH = ParagraphStyle("lh", parent=_ss["Heading2"], fontSize=13, textColor=colors.HexColor("#1F3864"), spaceAfter=2)
SUB = ParagraphStyle("sub", parent=_ss["BodyText"], fontSize=8, textColor=colors.grey, leading=10)
TT = ParagraphStyle("tt", parent=_ss["Heading3"], fontSize=11.5, spaceBefore=10, spaceAfter=6)
BP = ParagraphStyle("bp", parent=_ss["BodyText"], fontSize=9.2, leading=12.5)

def money(v, dp=0):
    if v is None or v == "": return ""
    if isinstance(v, str): return v
    s = f"{abs(v):,.{dp}f}"
    return f"({s})" if v < 0 else s

def pdf(path, letterhead, address, title, paras, table=None, col_widths=None, after=None, stamp=None):
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=16*mm, bottomMargin=16*mm, title=title)
    st = [Paragraph(letterhead, LH), Paragraph(address, SUB), Spacer(1, 6)]
    if stamp: st.append(Paragraph(f"<font color='#b00020'><b>{stamp}</b></font>", BP))
    st.append(Paragraph(title, TT))
    for p in paras: st += [Paragraph(p, BP), Spacer(1, 3)]
    if table:
        data = [[Paragraph(str(c), BP) if isinstance(c, str) and len(c) > 25 else c for c in r] for r in table]
        t = Table(data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([("FONT",(0,0),(-1,-1),"Helvetica",8.8),("FONT",(0,0),(-1,0),"Helvetica-Bold",8.8),
            ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#E8ECF4")),("GRID",(0,0),(-1,-1),0.3,colors.lightgrey),
            ("ALIGN",(1,1),(-1,-1),"RIGHT"),("VALIGN",(0,0),(-1,-1),"TOP")]))
        st += [Spacer(1,4), t]
    for p in (after or []): st += [Spacer(1,4), Paragraph(p, BP)]
    doc.build(st)
