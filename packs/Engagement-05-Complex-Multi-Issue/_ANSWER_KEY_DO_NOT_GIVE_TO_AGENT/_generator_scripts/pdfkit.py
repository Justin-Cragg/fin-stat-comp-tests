from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

SS = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=SS["Heading1"], fontSize=15, spaceAfter=6)
H2 = ParagraphStyle("h2", parent=SS["Heading2"], fontSize=12, spaceAfter=4, spaceBefore=8)
H3 = ParagraphStyle("h3", parent=SS["Heading3"], fontSize=10.5, spaceAfter=2, spaceBefore=6)
P = ParagraphStyle("p", parent=SS["BodyText"], fontSize=9.5, leading=12.5, spaceAfter=5)
SM = ParagraphStyle("sm", parent=P, fontSize=8, leading=10, textColor=colors.HexColor("#444444"))
LH = ParagraphStyle("lh", parent=P, fontSize=9, leading=11, textColor=colors.HexColor("#1F3A5F"))

def money(v, dash=True, dp=0):
    if v is None: return ""
    if abs(v) < 0.005 and dash: return "-"
    s = f"{abs(v):,.{dp}f}"
    return f"({s})" if v < 0 else s

def table(data, widths, bold_rows=(), num_from=1, header=True, lines_above=()):
    t = Table(data, colWidths=[w * mm for w in widths])
    st = [("FONT", (0, 0), (-1, -1), "Helvetica", 8.8), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("ALIGN", (num_from, 0), (-1, -1), "RIGHT"), ("BOTTOMPADDING", (0, 0), (-1, -1), 2), ("TOPPADDING", (0, 0), (-1, -1), 2)]
    if header:
        st += [("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8.8), ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black)]
    for r in bold_rows:
        st.append(("FONT", (0, r), (-1, r), "Helvetica-Bold", 8.8))
    for r in lines_above:
        st.append(("LINEABOVE", (num_from, r), (-1, r), 0.5, colors.black))
    t.setStyle(TableStyle(st))
    return t

def para_table(data, widths):
    data = [[Paragraph(str(c), SM) for c in row] for row in data]
    t = Table(data, colWidths=[w * mm for w in widths])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.3, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EDF3"))]))
    return t

def build(path, story, footer=""):
    def on_page(c, d):
        c.saveState(); c.setFont("Helvetica", 7); c.setFillColor(colors.grey)
        c.drawString(18 * mm, 10 * mm, footer)
        c.drawRightString(192 * mm, 10 * mm, f"Page {d.page}")
        c.restoreState()
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=18 * mm)
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)

def letterhead(name, lines, color="#1F3A5F"):
    return [Paragraph(f'<font size="14" color="{color}"><b>{name}</b></font>', P), Paragraph(" | ".join(lines), SM), Spacer(1, 6)]

def paras(text):
    out = []
    for blk in text.strip().split("\n\n"):
        blk = blk.strip()
        if blk.startswith("## "): out.append(Paragraph(blk[3:], H2))
        elif blk.startswith("### "): out.append(Paragraph(blk[4:], H3))
        else: out.append(Paragraph(blk.replace("\n", "<br/>"), P))
    return out
