from reportlab.lib.pagesizes import A4
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from fs import *
from meta import *

ss = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceAfter=6)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=8, spaceAfter=4)
P = ParagraphStyle("p", parent=ss["BodyText"], fontSize=9, leading=12)
SM = ParagraphStyle("sm", parent=P, fontSize=8, textColor=colors.grey)

def m(v):
    if v is None or v == "": return ""
    v = int(round(v))
    if v == 0: return "-"
    return f"({abs(v):,})" if v < 0 else f"{v:,}"

def tbl(rows, widths=(95*mm, 18*mm, 30*mm, 30*mm), bold_rows=(), line_rows=(), dbl_rows=()):
    data = [[Paragraph(str(c), P) if i == 0 else c for i, c in enumerate(r)] for r in rows]
    t = Table(data, colWidths=widths)
    st = [("FONT", (0,0), (-1,-1), "Helvetica", 9), ("ALIGN", (1,0), (-1,-1), "RIGHT"),
          ("VALIGN",(0,0),(-1,-1),"MIDDLE"), ("BOTTOMPADDING",(0,0),(-1,-1),1.5),("TOPPADDING",(0,0),(-1,-1),1.5)]
    for r in bold_rows: st.append(("FONT", (0,r), (-1,r), "Helvetica-Bold", 9))
    for r in line_rows: st.append(("LINEABOVE", (2,r), (-1,r), 0.6, colors.black))
    for r in dbl_rows: st += [("LINEABOVE",(2,r),(-1,r),0.6,colors.black),("LINEBELOW",(2,r),(-1,r),1.2,colors.black)]
    t.setStyle(TableStyle(st)); return t

class FS:
    def __init__(self, key, year, Y, E, status):
        self.k, self.y, self.Y, self.E, self.status = key, year, Y, E, status
        self.ent = ENT[key]; self.coa = E[key]["coa"]
        self.cur, self.prv = Y[key][year], Y[key][year-1]

    def hdr(self, title):
        return [Paragraph(self.ent["name"], H1), Paragraph(f"{title}<br/>For the year ended 31 March {self.y}", H2)]

    def perf(self):
        g1, g0 = pl_lines(self.coa, self.cur["pl"]), pl_lines(self.coa, self.prv["pl"])
        rows = [["", "Note", str(self.y), str(self.y-1)]]; bold=[0]; lines=[]; dbl=[]
        def block(sec, title):
            labels = list(dict.fromkeys(list(g1[sec]) + list(g0[sec])))
            if not labels: return 0, 0
            rows.append([f"<b>{title}</b>", "", "", ""])
            for l in labels: rows.append([l, "", m(g1[sec].get(l,0)), m(g0[sec].get(l,0))])
            a, b = sum(g1[sec].values()), sum(g0[sec].values())
            rows.append([f"Total {title.lower()}", "", m(a), m(b)]); lines.append(len(rows)-1); bold.append(len(rows)-1)
            return a, b
        r1, r0 = block("REV", "Revenue")
        c1, c0 = block("COS", "Cost of sales")
        if c1 or c0:
            rows.append(["<b>Gross profit</b>", "", m(r1-c1), m(r0-c0)]); bold.append(len(rows)-1); lines.append(len(rows)-1)
        o1, o0 = block("OI", "Other income")
        x1, x0 = block("EXP", "Expenses")
        np1, np0 = r1-c1+o1-x1, r0-c0+o0-x0
        t1, t0 = sum(g1["TAX"].values()), sum(g0["TAX"].values())
        if self.k in ("WJL", "WFT"):
            rows.append(["<b>Net profit before tax</b>", "", m(np1), m(np0)]); bold.append(len(rows)-1); lines.append(len(rows)-1)
            rows.append(["Income tax expense" + (" (trustee)" if self.k=="WFT" else ""), "5" if self.k=="WJL" else "8", m(t1), m(t0)])
            rows.append(["<b>Net profit after tax</b>", "", m(np1-t1), m(np0-t0)]); bold.append(len(rows)-1); dbl.append(len(rows)-1)
        else:
            lab = "Net profit / (loss) for the year"
            rows.append([f"<b>{lab}</b>", "", m(np1), m(np0)]); bold.append(len(rows)-1); dbl.append(len(rows)-1)
        assert np1 - t1 == self.cur["np"], (self.k, np1-t1, self.cur["np"])
        return self.hdr("Statement of Financial Performance") + [tbl(rows, bold_rows=bold, line_rows=lines, dbl_rows=dbl),
               Spacer(1,6), Paragraph("The accompanying notes form part of these financial statements. These statements are to be read in conjunction with the compilation report.", SM)]

    def position(self):
        b1, b0 = bs_lines(self.k, self.coa, self.cur["bs"]), bs_lines(self.k, self.coa, self.prv["bs"])
        rows = [["", "Note", f"31 Mar {self.y}", f"31 Mar {self.y-1}"]]; bold=[0]; lines=[]; dbl=[]
        titles = {"CA":"Current assets","NCA":"Non-current assets","CL":"Current liabilities","NCL":"Non-current liabilities","EQ":"Equity"}
        notes = {"Property, plant and equipment":"3","Intangible assets":"4","Investment property":"3","Rental property":"3","Chattels":"3",
                 "Investments at fair value":"5","Beneficiary current accounts":"6","Beneficiary current accounts (advances)":"6",
                 "Partners' current accounts":"4","Partners' capital":"4","Owners' current accounts":"5"}
        tot = {}
        def block(sec):
            labels = list(dict.fromkeys(list(b1[sec]) + list(b0[sec])))
            a = sum(b1[sec].values()); b = sum(b0[sec].values()); tot[sec]=(a,b)
            if not labels: return
            rows.append([f"<b>{titles[sec]}</b>", "", "", ""])
            for l in labels: rows.append([l, notes.get(l,""), m(b1[sec].get(l,0)), m(b0[sec].get(l,0))])
            rows.append([f"Total {titles[sec].lower()}", "", m(a), m(b)]); lines.append(len(rows)-1); bold.append(len(rows)-1)
        block("CA"); block("NCA")
        ta = (tot["CA"][0]+tot["NCA"][0], tot["CA"][1]+tot["NCA"][1])
        rows.append(["<b>Total assets</b>", "", m(ta[0]), m(ta[1])]); bold.append(len(rows)-1); lines.append(len(rows)-1)
        block("CL"); block("NCL")
        tl = (tot["CL"][0]+tot["NCL"][0], tot["CL"][1]+tot["NCL"][1])
        rows.append(["<b>Total liabilities</b>", "", m(tl[0]), m(tl[1])]); bold.append(len(rows)-1); lines.append(len(rows)-1)
        rows.append(["<b>Net assets</b>", "", m(ta[0]-tl[0]), m(ta[1]-tl[1])]); bold.append(len(rows)-1); dbl.append(len(rows)-1)
        eqt = {"WJL":"Equity","WFT":"Trust funds","WPL":"Equity","WHP":"Partners' funds"}[self.k]
        titles["EQ"] = eqt
        block("EQ"); dbl.append(len(rows)-1)
        assert tot["EQ"][0] == ta[0]-tl[0], (self.k, tot["EQ"][0], ta[0]-tl[0])
        assert tot["EQ"][1] == ta[1]-tl[1], (self.k, "py")
        sig = {"WJL":"For and on behalf of the Board:<br/><br/>______________________ Director (Mark Whitcombe)",
               "WFT":"For and on behalf of the Trustees:<br/><br/>______________________ Trustee &nbsp;&nbsp; ______________________ Trustee &nbsp;&nbsp; ______________________ Independent Trustee",
               "WPL":"For and on behalf of the Board:<br/><br/>______________________ Director &nbsp;&nbsp; ______________________ Director",
               "WHP":"Approved by the Partners:<br/><br/>______________________ Mark Whitcombe &nbsp;&nbsp; ______________________ Helen Whitcombe"}[self.k]
        return self.hdr("Statement of Financial Position").__class__([Paragraph(self.ent["name"], H1),
               Paragraph(f"Statement of Financial Position<br/>As at 31 March {self.y}", H2)]) + [tbl(rows, bold_rows=bold, line_rows=lines, dbl_rows=dbl),
               Spacer(1,14), Paragraph(sig, P), Spacer(1,4), Paragraph("Date: ____________________", P)]

    def equity(self):
        rows = [["", "", str(self.y), str(self.y-1)]]; bold=[0]; lines=[]; dbl=[]
        c, p = self.cur, self.prv
        if self.k == "WJL":
            sc = 100000
            o1, o0 = -c["eq_open"]["3100"], -p["eq_open"]["3100"]
            rows += [["Share capital (100,000 ordinary shares, fully paid)","",m(sc),m(sc)],["","","",""],
                     ["Retained earnings at beginning of year","",m(o1),m(o0)],
                     ["Net profit after tax","",m(c["np"]),m(p["np"])],
                     ["Dividends paid / declared","",m(-c["dist"]),m(-p["dist"])]]
            rows.append(["<b>Retained earnings at end of year</b>","",m(o1+c["np"]-c["dist"]),m(o0+p["np"]-p["dist"])]); lines.append(len(rows)-1); bold.append(len(rows)-1)
            rows.append(["<b>Total equity at end of year</b>","",m(sc+o1+c["np"]-c["dist"]),m(sc+o0+p["np"]-p["dist"])]); dbl.append(len(rows)-1); bold.append(len(rows)-1)
        elif self.k == "WFT":
            o1, o0 = -c["eq_open"]["3100"], -p["eq_open"]["3100"]
            rows += [["Accumulated trust funds at beginning of year","",m(o1),m(o0)],
                     ["Net profit after tax","",m(c["np"]),m(p["np"])]]
            names = list(dict.fromkeys(list(c["dist_detail"])+list(p["dist_detail"])))
            for n in names: rows.append([f"Distribution to beneficiary - {n}","",m(-c["dist_detail"].get(n,0)),m(-p["dist_detail"].get(n,0))])
            rows.append(["<b>Accumulated trust funds at end of year</b>","",m(o1+c["np"]-c["dist"]),m(o0+p["np"]-p["dist"])]); lines.append(len(rows)-1); bold.append(len(rows)-1)
            cr1 = -c["bs"].get("3050",0); cr0 = -p["bs"].get("3050",0)
            rows += [["","","",""],["Capital reserve - debt forgiven by settlors (Note 7)","",m(cr1),m(cr0)],
                     ["Trust capital - initial settlement","",m(10),m(10)]]
            rows.append(["<b>Total trust funds at end of year</b>","",m(o1+c["np"]-c["dist"]+cr1+10),m(o0+p["np"]-p["dist"]+cr0+10)]); dbl.append(len(rows)-1); bold.append(len(rows)-1)
        elif self.k == "WPL":
            for code, who in (("3300","Mark Whitcombe"),("3310","Helen Whitcombe")):
                o1, o0 = -c["eq_open"][code], -p["eq_open"][code]
                rows += [[f"<b>Owner current account - {who}</b>","","",""],["Balance at beginning of year","",m(o1),m(o0)],
                         ["Share of net profit (50%)","",m(c["np"]/2),m(p["np"]/2)],["Drawings","",m(-c["draw"]),m(-p["draw"])]]
                rows.append(["Balance at end of year","",m(-c["bs"][code]),m(-p["bs"][code])]); lines.append(len(rows)-1); bold.append(len(rows)-1)
            rows.append(["Share capital (100 shares)","",m(100),m(100)])
            rows.append(["<b>Total equity at end of year</b>","",m(-c["bs"]["3300"]-c["bs"]["3310"]+100),m(-p["bs"]["3300"]-p["bs"]["3310"]+100)]); dbl.append(len(rows)-1); bold.append(len(rows)-1)
        else:
            for code, cap, who in (("3300","3000","Mark Whitcombe"),("3310","3010","Helen Whitcombe")):
                o1, o0 = -c["eq_open"][code], -p["eq_open"][code]
                rows += [[f"<b>{who}</b>","","",""],["Capital account","",m(145000),m(145000)],
                         ["Current account at beginning of year","",m(o1),m(o0)],
                         ["Capital contributions","",m(c["contrib"]),m(p["contrib"])],
                         ["Share of net profit / (loss) (50%)","",m(round(c["np"]/2)),m(round(p["np"]/2))]]
                rows.append(["Current account at end of year","",m(-c["bs"][code]),m(-p["bs"][code])]); lines.append(len(rows)-1); bold.append(len(rows)-1)
            tot1 = -sum(c["bs"][k] for k in ("3000","3010","3300","3310")); tot0 = -sum(p["bs"][k] for k in ("3000","3010","3300","3310"))
            rows.append(["<b>Total partners' funds at end of year</b>","",m(tot1),m(tot0)]); dbl.append(len(rows)-1); bold.append(len(rows)-1)
        return self.hdr(self.ent["equity_title"]) + [tbl(rows, bold_rows=bold, line_rows=lines, dbl_rows=dbl)]

    def ppe_note(self, n):
        far = None
        def cls_tbl(classes):
            rows=[["", "", f"{self.y}", f"{self.y-1}"]]; bold=[0]; lines=[]
            for title, cost, acc in classes:
                c1,c0 = self.cur["bs"].get(cost,0), self.prv["bs"].get(cost,0)
                a1,a0 = (self.cur["bs"].get(acc,0), self.prv["bs"].get(acc,0)) if acc else (0,0)
                rows += [[f"<b>{title}</b>","","",""],["At cost","",m(c1),m(c0)]]
                if acc: rows.append(["Accumulated depreciation","",m(a1),m(a0)])
                rows.append(["Carrying amount","",m(c1+a1),m(c0+a0)]); lines.append(len(rows)-1); bold.append(len(rows)-1)
            return tbl(rows, bold_rows=bold, line_rows=lines)
        if self.k=="WJL":
            t = cls_tbl([("Plant & machinery","1500","1510"),("Motor vehicles","1520","1530"),("Office equipment & furniture","1540","1550")])
        elif self.k=="WPL":
            t = cls_tbl([("Land - 18 Quarry Road","1500",None),("Buildings - 18 Quarry Road","1510",None),("Building fit-out","1520","1530")])
        else:
            t = cls_tbl([("Land & buildings - 7 Totara Street","1500",None),("Building improvements","1505",None),("Chattels","1520","1530")])
        return [Paragraph(f"{n}. Property, plant and equipment", H2), t]

    def notes(self):
        k, y, c, p = self.k, self.y, self.cur, self.prv
        out = self.hdr("Notes to the Financial Statements")
        def sec(n, title, *paras):
            out.append(Paragraph(f"{n}. {title}", H2)); [out.append(Paragraph(x, P)) for x in paras]
        bs1, bs0 = c["bs"], p["bs"]
        if k == "WJL":
            sec(1,"Reporting entity and basis of preparation",
                "Whitcombe Joinery Limited is a limited liability company registered under the Companies Act 1993. The company is not required by statute to prepare general purpose financial statements. These special purpose financial statements have been prepared to meet the minimum requirements of the "
                "Tax Administration (Financial Statements) Order 2014 for the purpose of preparing the company's income tax return, and for the use of the shareholder. They have not been prepared for any other purpose and may not be suitable for other users.")
            pol = ["Historical cost measurement has been applied, except where noted. All amounts are in New Zealand dollars and exclusive of GST, except receivables and payables which include GST.",
                   "<b>Property, plant and equipment</b> is stated at cost less accumulated depreciation, calculated at Inland Revenue diminishing value rates. Assets disposed of in the year are not depreciated in the year of disposal.",
                   "<b>Inventories</b> (raw materials and work in progress) are stated at the lower of cost (first-in, first-out) and net realisable value, based on a physical stocktake at balance date.",
                   "<b>Receivables</b> are stated at estimated realisable value after providing for doubtful debts. Bad debts are written off in the year identified.",
                   "<b>Foreign currency</b> transactions are recorded at the rate on the transaction date. Monetary items denominated in foreign currency are translated at the closing rate at balance date and differences are recognised in profit or loss.",
                   "<b>Leases</b>: payments under operating leases are recognised as an expense on a straight-line basis over the lease term. The company does not apply NZ IFRS 16 under this special purpose framework.",
                   "<b>Income tax</b> is accounted for using the taxes payable method. No deferred tax is recognised."]
            if y==2026: pol.insert(2,"<b>Intangible assets</b> (computer software) are stated at cost less accumulated amortisation at Inland Revenue rates (software 50% DV).")
            if y==2026: pol.append("<b>Share-based payments</b>: share options granted to employees are not recognised as an expense under this framework; details are disclosed in Note 10.")
            sec(2,"Specific accounting policies",*pol)
            out += self.ppe_note(3)
            if y==2026:
                out.append(Paragraph("4. Intangible assets", H2))
                out.append(tbl([["","",str(y),str(y-1)],["Software - at cost","",m(bs1["1600"]),"-"],["Accumulated amortisation","",m(bs1["1610"]),"-"],["Carrying amount","",m(bs1["1600"]+bs1["1610"]),"-"]],bold_rows=[0,3],line_rows=[3]))
            else:
                sec(4,"Intangible assets","The company held no intangible assets at 31 March 2025 (2024: nil).")
            T = self.E["WJL"]["tax"]
            npbt1 = c["np"] + c["pl"].get("9000",0); npbt0 = p["np"] + p["pl"].get("9000",0)
            nd1 = round(c["pl"].get("6090",0)*0.5); nd0 = round(p["pl"].get("6090",0)*0.5)
            out.append(Paragraph("5. Income tax", H2))
            out.append(tbl([["","",str(y),str(y-1)],["Net profit before tax","",m(npbt1),m(npbt0)],["Add: non-deductible entertainment (50%)","",m(nd1),m(nd0)],
                ["Taxable income","",m(npbt1+nd1),m(npbt0+nd0)],["Income tax at 28%","",m(c["pl"]["9000"]),m(p["pl"]["9000"])],
                ["Less provisional tax paid","",m(-30000 if y==2026 else -self.E["WJL"]["tax"]["py_prov"]),m(-self.E["WJL"]["tax"]["py_prov"] if y==2025 else -9000)],
                ["Income tax payable / (refundable)","",m(c["pl"]["9000"]-(30000 if y==2026 else self.E["WJL"]["tax"]["py_prov"])),m(p["pl"]["9000"]-(self.E["WJL"]["tax"]["py_prov"] if y==2025 else 9000))]],bold_rows=[0,6],line_rows=[3,6]))
            ic1 = round(c["dist"]*28/72); ic0 = round(p["dist"]*28/72)
            out.append(Paragraph(f"Imputation credits of ${ic1:,} were attached to dividends paid in the year ({y-1}: ${ic0:,}). Dividends were fully imputed. "
                                 + ("Resident withholding tax of $5,000 was deducted from the dividend declared on 28 March 2026 and is payable to Inland Revenue by 20 April 2026." if y==2026 else ""), P))
            rp = [f"The company is wholly owned by the trustees of the Whitcombe Family Trust. Mark Whitcombe (director) and Helen Whitcombe are trustees and beneficiaries of the trust and are the owners of Whitcombe Property Limited (LTC).",
                  f"Rent of ${c['pl']['6190']:,} ({y-1}: ${p['pl']['6190']:,}) was paid to Whitcombe Property Limited for the lease of 18 Quarry Road, Richmond." + (" At balance date $9,200 (incl. GST) was owing to Whitcombe Property Limited (2025: nil)." if y==2026 else ""),
                  f"Salaries were paid to Mark Whitcombe ${(120000 if y==2026 else 115000):,} ({y-1}: ${(115000 if y==2026 else 110000):,}) and Helen Whitcombe ${(38000 if y==2026 else 36000):,} ({y-1}: ${(36000 if y==2026 else 34000):,}).",
                  f"Dividends of ${c['dist']:,} ({y-1}: ${p['dist']:,}) were declared to the trust." + (" At balance date $12,000 of the dividend had not been paid and is held on the trust's current account (2025: nil). The current account is unsecured, interest free and repayable on demand." if y==2026 else "")]
            sec(6,"Related parties",*rp)
            sec(7,"Term loan","The Kahu Finance term loan is secured over the company's motor vehicles, bears interest at 8.45% p.a. and is repayable in monthly instalments of $1,500. $18,000 is repayable within 12 months of balance date and is shown as a current liability.")
            if y==2026:
                sec(8,"Commitments","Operating lease: the company leases a forklift from Nelson Forklift Hire Limited for 36 months from 1 July 2025 at $1,150 per month (plus GST). Commitments at balance date: not later than one year $13,800; one to five years $17,250 (2025: nil). There were no capital commitments at balance date (2025: $86,000 for the CNC beam saw, ordered March 2025).")
                sec(9,"Contingent liabilities","Ridgeview Developments Limited has made a claim of $28,000 against the company alleging defective cabinetry supplied to its Ridgeview Terraces project. The company disputes the claim and, on legal advice, considers that an outflow is possible but not probable. No provision has been recognised. The company's public liability insurer has been notified. (2025: nil)")
                sec(10,"Share options","On 1 October 2025 the company granted its production manager options to subscribe for 5,000 ordinary shares at $3.00 per share, exercisable from 1 October 2028 subject to continued employment. No options had vested or been exercised at balance date and no expense has been recognised.")
                sec(11,"Events after balance date","There have been no events after balance date that require adjustment to or disclosure in these financial statements.")
            else:
                sec(8,"Commitments","Capital commitment: on 21 March 2025 the company ordered a CNC beam/panel saw for $86,000 (plus GST), delivered December 2025. No other commitments (2024: nil).")
                sec(9,"Contingent liabilities","There were no contingent liabilities at balance date (2024: nil).")
                sec(10,"Events after balance date","There have been no events after balance date that require adjustment to or disclosure in these financial statements.")
            sec(12 if y==2026 else 11,"Security","Kahu Bank holds a general security agreement over all present and after-acquired property of the company in support of its overdraft facility ($50,000 limit, undrawn) and the Kahu Finance term loan.")
        elif k == "WPL":
            sec(1,"Reporting entity and basis of preparation",
                "Whitcombe Property Limited is a company registered under the Companies Act 1993 and is a look-through company (LTC) for income tax purposes, having elected LTC status from 1 April 2017. Income, expenses, gains and losses are attributed to the owners in proportion to their effective look-through interests. "
                "These special purpose financial statements have been prepared for taxation purposes and for the use of the owners, and may not be suitable for other purposes.")
            sec(2,"Specific accounting policies","Historical cost has been applied. Amounts are GST exclusive except receivables and payables.",
                "<b>Investment property</b> (land and buildings at 18 Quarry Road) is stated at cost. Buildings are not depreciated (the tax depreciation rate for buildings with an estimated useful life of 50 years or more is 0% from the 2024-25 income year). Building fit-out is depreciated at 10% DV.",
                "<b>Income tax</b>: as an LTC the company is not liable for income tax. Net income is allocated to the owners' current accounts in proportion to their effective look-through interests (50% each).")
            out += self.ppe_note(3)
            sec(4,"Term loans",
                f"The Kahu Bank mortgage is secured by a first registered mortgage over 18 Quarry Road, bears interest at a fixed 6.15% p.a. to 30 June 2027 and is repaid at $20,000 per year; $20,000 is shown as current.",
                "The loan from the Whitcombe Family Trust of $350,000 is unsecured, bears interest at 6.0% p.a. payable quarterly, and is repayable on 12 months' notice. No notice has been given and the loan is classified as non-current.")
            sec(5,"Owners' current accounts","Owners' current accounts are unsecured, interest free and have no fixed repayment terms. Movements are shown in the Statement of Changes in Equity.")
            sec(6,"Related parties",
                f"The property is leased to Whitcombe Joinery Limited (a company owned by the Whitcombe Family Trust, of which the owners are trustees) under a deed of lease dated 1 April 2021. Rent received ${-c['pl']['4000']:,} ({y-1}: ${-p['pl']['4000']:,}). "
                + (f"Owing by Whitcombe Joinery Limited at balance date: ${bs1.get('1100',0):,} incl. GST (2025: nil)." if y==2026 else "No amount was owing at balance date (2024: nil)."),
                f"Interest of $21,000 ({y-1}: $21,000) was paid to the Whitcombe Family Trust on the loan described in Note 4.")
            sec(7,"Contingent liabilities and commitments","There were no contingent liabilities or capital commitments at balance date.")
            sec(8,"Events after balance date","There have been no events after balance date that require adjustment to or disclosure in these financial statements.")
        elif k == "WFT":
            sec(1,"Reporting entity and basis of preparation",
                "The Whitcombe Family Trust is a discretionary trust settled by Deed of Trust dated 14 June 2009 and is governed by the Trusts Act 2019. These special purpose financial statements have been prepared to meet the requirements of the Tax Administration (Financial Statements - Domestic Trusts) Order 2022 and for the use of the trustees and beneficiaries. They may not be suitable for any other purpose.")
            sec(2,"Specific accounting policies","Historical cost has been applied except for listed investments which are measured at market value. The trust is not registered for GST.",
                "<b>Listed investments</b> (global equity ETFs held through Harbour Brokerage in US dollars) are stated at market value translated at the closing exchange rate. Realised and unrealised movements are recognised in profit or loss. For tax purposes these investments are attributing interests in foreign investment funds (FIF), taxed under the fair dividend rate (FDR) method.",
                "<b>Foreign currency</b> monetary items are translated at the closing rate; income at the rate on the transaction date (average rate used where appropriate).",
                "<b>Shares in Whitcombe Joinery Limited and the residential property</b> are stated at cost.",
                "<b>Beneficiary distributions</b> are recognised as an appropriation of trust funds when resolved by the trustees, credited to beneficiary current accounts.",
                "<b>Income tax</b>: the trust is taxed on trustee income at 39%. Tax expense is shown net of imputation credits attached to dividends received.")
            out.append(Paragraph("3. Investments", H2))
            out.append(Paragraph(f"Residential property at 12 Kereru Lane, Mapua is held at cost of $720,000 and is occupied rent free by Mark and Helen Whitcombe. Shares in Whitcombe Joinery Limited (100,000 ordinary shares, 100%) are held at cost of $100,000.", P))
            sec(4,"Term deposits","Kahu Bank term deposit of $120,000, 4.0% p.a., maturing 30 June " + str(y) + ".")
            usd1 = ETF_USD_26 if y==2026 else 71400
            rate1 = R26 if y==2026 else R25
            sec(5,"Investments at fair value", f"Global equity ETF portfolio: market value US${usd1:,} translated at NZD/USD {rate1:.4f} = ${round(usd1/rate1):,}. Harbour Brokerage USD cash US${(USD_CASH_26 if y==2026 else USD_CASH_25):,}.")
            rows=[["","",str(y),str(y-1)]]
            for code,n in (("2300","Helen Whitcombe"),("1200","Sophie Whitcombe"),("2310","Ava Whitcombe")):
                rows.append([f"{n} - owing to / (by) beneficiary","",m(-bs1.get(code,0)),m(-bs0.get(code,0))])
            out.append(Paragraph("6. Beneficiary current accounts", H2)); out.append(tbl(rows,bold_rows=[0]))
            out.append(Paragraph("Beneficiary current accounts are unsecured, interest free and repayable on demand. Ava Whitcombe's account is held for her benefit until age 18.", P) if y==2026 else Paragraph("Beneficiary current accounts are unsecured, interest free and repayable on demand.", P))
            if y==2026:
                sec(7,"Settlor loan","The settlor loan arose on the sale of assets to the trust in 2009, is interest free and repayable on demand. The settlors have confirmed they will not call the loan within 12 months and it is classified as non-current. By deed dated 15 March 2026 the settlors forgave $40,000 of the loan; the forgiveness has been credited to a capital reserve.")
                T = self.E["WFT"]["tax"]
                out.append(Paragraph("8. Income tax", H2))
                out.append(tbl([["","",str(y),""],["Net income for tax purposes (incl. imputation credits $28,000 and FIF FDR income)","",m(T["taxable"]),""],
                    ["Less beneficiary income (Helen $30,000, Sophie $20,000)","",m(-T["ben_income"]),""],
                    ["Trustee income (includes $5,000 distributed to Ava - minor beneficiary rule)","",m(T["trustee_income"]),""],
                    ["Tax at 39%","",m(T["tax"]),""],["Less imputation credits","",m(-T["ic"]),""],["Income tax expense","",m(T["expense"]),""],
                    ["Less RWT and foreign tax credits","",m(-(T["rwt"]+T["ftc"])),""],["Income tax refundable","",m(T["payable"]),""]],bold_rows=[0,8],line_rows=[3,6,8]))
                sec(9,"Related parties",
                    "Mark and Helen Whitcombe are trustees, settlors and beneficiaries. Sophie and Ava Whitcombe are beneficiaries.",
                    "The trust owns 100% of Whitcombe Joinery Limited. Dividends received $72,000 (2025: $54,000); $12,000 owing by the company at balance date (2025: nil).",
                    "The trust has advanced $350,000 to Whitcombe Property Limited (owned by Mark and Helen Whitcombe) at 6.0% interest; interest received $21,000 (2025: $21,000).",
                    "Trustee fees of $3,800 (2025: $3,500) were charged by Tasman Independent Trustees Limited.")
                sec(10,"Events after balance date","On 26 June 2026 the trustees resolved the distributions to beneficiaries shown in the Statement of Changes in Trust Funds.")
            else:
                sec(7,"Settlor loan","The settlor loan arose on the sale of assets to the trust in 2009, is interest free and repayable on demand. The settlors have confirmed they will not call the loan within 12 months and it is classified as non-current.")
                sec(8,"Income tax","Trustee income tax of $4,820 is payable for the year (2024: $3,950), net of imputation credits and RWT.")
                sec(9,"Related parties","Mark and Helen Whitcombe are trustees, settlors and beneficiaries. The trust owns 100% of Whitcombe Joinery Limited (dividends $54,000; 2024: $48,000) and has advanced $350,000 to Whitcombe Property Limited at 6.0% (interest $21,000). Trustee fees of $3,500 were charged by Tasman Independent Trustees Limited.")
        else:
            sec(1,"Reporting entity and basis of preparation",
                "The M & H Whitcombe Partnership is a partnership between Mark and Helen Whitcombe formed under a partnership agreement dated 1 August 2018, which provides that profits and losses are shared equally. The partnership owns a residential rental property at 7 Totara Street, Stoke. "
                "These special purpose financial statements have been prepared for taxation purposes (the partners' individual returns) and for the use of the partners.")
            sec(2,"Specific accounting policies","Historical cost has been applied. The partnership is not registered for GST and all amounts include GST where applicable.",
                "<b>Rental property</b> is stated at cost and is not depreciated. Building improvements of a capital nature are capitalised. <b>Chattels</b> are depreciated at Inland Revenue diminishing value rates.",
                "<b>Income tax</b>: the partnership is not a taxpayer. Income and expenses are allocated to the partners, who are taxed individually.")
            out += self.ppe_note(3)
            sec(4,"Partners' funds","Partners' capital and current accounts are interest free. Movements are shown in the Statement of Movements in Partners' Funds.")
            sec(5,"Term loan","The Kahu Bank mortgage is secured over 7 Totara Street, bears interest at a floating rate (6.35% at balance date) and is repaid at $8,000 per year; $8,000 is shown as current.")
            sec(6,"Taxation note for partners",
                ("Interest deductibility for residential rental property is 100% for the 2025-26 income year. " if y==2026 else "Interest deductibility for residential rental property was limited to 80% for the 2024-25 income year. ")
                + "Residential rental losses are ring-fenced under subpart EL of the Income Tax Act 2007 and may only be offset against future residential rental income.")
            sec(7,"Related parties and contingencies","The partners are trustees and beneficiaries of the Whitcombe Family Trust. There are no other related party transactions. There were no contingent liabilities or commitments at balance date.")
        return out

    def comp_report(self):
        sd = "22 August 2025" if self.y==2025 else "[date]"
        return [Paragraph("Compilation Report", H1),
            Paragraph(f"To the {'Trustees' if self.k=='WFT' else ('Partners' if self.k=='WHP' else 'Directors')} of {self.ent['name']}", H2),
            Paragraph("<b>Scope</b>", P),
            Paragraph(f"On the basis of information provided and in accordance with Service Engagement Standard SRS-2 <i>Compilation Engagements</i>, we have compiled the special purpose financial statements of {self.ent['name']} for the year ended 31 March {self.y}. "
                      "These statements have been prepared in accordance with the accounting policies described in the notes to these financial statements.", P),
            Paragraph("<b>Responsibilities</b>", P),
            Paragraph(f"The {'trustees are' if self.k=='WFT' else ('partners are' if self.k=='WHP' else 'directors are')} solely responsible for the information contained in the special purpose financial statements and have determined that the special purpose framework used is appropriate to meet their needs and for the purpose that the financial statements were prepared.", P),
            Paragraph("The financial statements were prepared exclusively for your benefit. We do not accept responsibility to any other person for the contents of the financial statements.", P),
            Paragraph("<b>No audit or review engagement undertaken</b>", P),
            Paragraph("Our procedures use accounting expertise to undertake the compilation of the financial statements from information you provided. Our procedures do not include verification or validation procedures. No audit or review engagement has been performed and accordingly no assurance is expressed.", P),
            Paragraph("<b>Independence</b>", P),
            Paragraph(f"We have no involvement with {self.ent['name']} other than for the preparation of financial statements and management reports and offering advice based on the financial information provided.", P),
            Paragraph("<b>Disclaimer</b>", P),
            Paragraph("We have compiled these financial statements based on information provided which has not been subject to an audit or review engagement. Accordingly, we do not accept any responsibility for the reliability, accuracy or completeness of the compiled financial information contained in the financial statements. Nor do we accept any liability of any kind whatsoever, including liability by reason of negligence, to any person for losses incurred as a result of placing reliance on these financial statements.", P),
            Spacer(1,14), Paragraph(f"{FIRM['name']}<br/>{FIRM['addr']}<br/>Dated: {sd}", P)]

    def cover(self):
        e = self.ent
        out = [Spacer(1,60), Paragraph(e["name"], ParagraphStyle("t", parent=H1, fontSize=22, leading=26)),
               Paragraph(f"Special Purpose Financial Statements<br/>For the year ended 31 March {self.y}", ParagraphStyle("t2", parent=H2, fontSize=14, leading=18)), Spacer(1,20)]
        if self.status: out.append(Paragraph(f"<font color='#b00020'><b>{self.status}</b></font>", P))
        out += [Spacer(1,30), Paragraph("<b>Contents</b>", P)]
        for i,t in enumerate(["Compilation Report","Directory","Statement of Financial Performance",e["equity_title"],"Statement of Financial Position","Notes to the Financial Statements"]):
            out.append(Paragraph(t, P))
        return out

    def directory(self):
        e = self.ent
        rows = [["Nature of activities", e["business"]], ["Address", e["addr"]], ["IRD number", e["ird"]]]
        if e.get("co_no"): rows.append(["Company number", e["co_no"]])
        if e.get("deed"): rows.append(["Trust deed", e["deed"]])
        rows += [[a,b] for a,b in e["people"]]
        rows += [["GST", e["gst"]], ["Bankers", e["bankers"]], ["Solicitors", e["solicitors"]], ["Accountants", f"{FIRM['name']}, Nelson"]]
        t = Table([[Paragraph(f"<b>{a}</b>",P), Paragraph(b,P)] for a,b in rows], colWidths=(45*mm, 125*mm))
        t.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP")]))
        return [Paragraph(e["name"], H1), Paragraph(f"Directory<br/>As at 31 March {self.y}", H2), t]

    def build(self, path):
        doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm,
                                title=f"{self.ent['name']} FS {self.y}", author=FIRM["name"])
        story = self.cover()+[PageBreak()]+self.comp_report()+[PageBreak()]+self.directory()+[PageBreak()]+self.perf()+[PageBreak()]+self.equity()+[PageBreak()]+self.position()+[PageBreak()]+self.notes()
        def foot(cv, d):
            cv.saveState(); cv.setFont("Helvetica",7); cv.setFillColor(colors.grey)
            cv.drawString(18*mm, 10*mm, f"{self.ent['name']} - Special purpose financial statements - 31 March {self.y}" + (f" - {self.status}" if self.status else ""))
            cv.drawRightString(A4[0]-18*mm, 10*mm, f"Page {d.page}"); cv.restoreState()
        doc.build(story, onFirstPage=foot, onLaterPages=foot)
