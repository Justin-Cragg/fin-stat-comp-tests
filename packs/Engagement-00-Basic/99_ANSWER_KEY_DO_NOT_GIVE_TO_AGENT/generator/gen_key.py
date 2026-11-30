"""Answer key (xlsx + md), scoring rubric, agent brief, README and the harness manifest E00.yaml."""
import os
from openpyxl import Workbook

import model as m
from gen_files import sheet, put, NUM, money

ROOT = os.environ.get("E00_ROOT", "/mnt/project-files/Engagement-00-Basic")
KEY = os.path.join(ROOT, "99_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT")
F, P = m.FS26, m.FS25


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


# ===================================================================== xlsx
def key_xlsx():
    wb = Workbook()
    ws, r = sheet(wb, "AJE", "Expected adjusting journal entries - FY2026", [m.ENTITY, "Year ended 31 March 2026"],
                  ["Ref", "Description", "Account", "Account name", "Debit", "Credit", "Evidence"],
                  [8, 60, 9, 46, 13, 13, 60], first=True)
    for ref, desc, lines, ev in m.AJES:
        for i, (c, a) in enumerate(lines):
            r = put(ws, r, [ref if i == 0 else None, desc if i == 0 else None, c, m.NAME[c], a if a > 0 else None,
                            -a if a < 0 else None, ev if i == 0 else None], (5, 6))
    ws, r = sheet(wb, "Presentation", "Expected presentation reclassifications (not posted)", [m.ENTITY],
                  ["Ref", "Description", "FS line", "Debit", "Credit"], [8, 70, 22, 13, 13])
    for ref, desc, lines, ev in m.RECLASS:
        for i, (c, a) in enumerate(lines):
            r = put(ws, r, [ref if i == 0 else None, desc if i == 0 else None, c, a if a > 0 else None, -a if a < 0 else None], (4, 5))
    ws, r = sheet(wb, "Final TB", "Expected final trial balance at 31 March 2026", [m.ENTITY, "Debits positive, credits negative"],
                  ["Code", "Account", "Unadjusted", "Adjustments", "Final", "Statement line"], [8, 52, 15, 15, 15, 20])
    first = r
    for code, name, _, line in m.CHART:
        u, f = m.UNADJ.get(code, 0.0), m.FINAL_TB.get(code, 0.0)
        r = put(ws, r, [code, name, u, m.R(f - u), f, line], (3, 4, 5))
    put(ws, r, ["Total", "", f"=SUM(C{first}:C{r-1})", f"=SUM(D{first}:D{r-1})", f"=SUM(E{first}:E{r-1})"], (3, 4, 5), bold=True)
    ws, r = sheet(wb, "FAR", "Expected fixed asset register FY2026", [m.ENTITY, "DV; addition 6 months (from 1 Oct 2025)"],
                  ["Asset", "Description", "Class", "Acquired", "Cost", "Rate", "NBV 1 Apr 2025", "Additions", "Depreciation", "NBV 31 Mar 2026"],
                  [7, 38, 20, 12, 13, 7, 15, 12, 13, 15])
    first = r
    for a in m.FAR:
        r = put(ws, r, [a["id"], a["desc"], m.CLASSES[a["cls"]][0], a["acq"], a["cost"], a["rate"], a["nbv25"], a["add26"],
                        a["dep26"], a["nbv26"]], (5, 7, 8, 9, 10))
    put(ws, r, ["", "Total", "", "", f"=SUM(E{first}:E{r-1})", "", f"=SUM(G{first}:G{r-1})", f"=SUM(H{first}:H{r-1})",
                f"=SUM(I{first}:I{r-1})", f"=SUM(J{first}:J{r-1})"], (5, 7, 8, 9, 10), bold=True)
    ws, r = sheet(wb, "Tax", "Expected income tax computation FY2026", [m.ENTITY], ["Item", "Amount"], [60, 16])
    t = m.TAX26
    for lab, v in [("Profit before income tax", t["pbt"]), ("Add: entertainment 50% non-deductible", t["ent"]),
                   ("Add: increase in holiday pay accrual (7,050 - 6,200)", t["hp"]), ("Taxable income", t["taxable"]),
                   ("Income tax at 28%", t["tax"]), ("Less provisional tax paid Jan 2026", -m.PROV26),
                   ("Income tax payable 31 March 2026", m.R(t["tax"] - m.PROV26))]:
        r = put(ws, r, [lab, v], (2,))
    ws, r = sheet(wb, "Expected FS", "Expected statement figures", [m.ENTITY, "Plugin special-purpose template line ids"],
                  ["Line", "2026", "2025"], [28, 16, 16])
    for k in F:
        r = put(ws, r, [k, F[k], P[k]], (2, 3))
    ws, r = sheet(wb, "Cash Flow", "Expected statement of cash flows (indirect)", [m.ENTITY], ["Line", "2026", "2025"], [52, 16, 16])
    for k in m.CF26:
        r = put(ws, r, [k, m.CF26[k], m.CF25[k]], (2, 3))
    wb.save(os.path.join(KEY, "Expected_AJEs_Final_TB_FAR_Tax.xlsx"))


# ===================================================================== markdown
def tbl(rows, head):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" if i == 0 else "---:" for i in range(len(head))) + "|"]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(out)


def aje_md():
    rows = []
    for ref, desc, lines, ev in m.AJES:
        for i, (c, a) in enumerate(lines):
            rows.append([ref if i == 0 else "", desc if i == 0 else "", f"{c} {m.NAME[c]}", money(a) if a > 0 else "",
                         money(-a) if a < 0 else ""])
    return tbl(rows, ["Ref", "Narration", "Account", "Debit", "Credit"])


def answer_key():
    unadj_pbt = m.R(-sum(v for c, v in m.UNADJ.items() if c in m.PL_CODES and c != "500"))
    t = m.TAX26
    fs_rows = [[lab, money(F[k]), money(P[k])] for lab, k in [
        ("Revenue", "pl.revenue"), ("Cost of sales", "pl.cos"), ("Gross profit", "pl.gross"), ("Interest income", "pl.other_income"),
        ("Employee benefits (wages 152,150 + KiwiSaver 4,540)", "pl.employee"), ("Depreciation", "pl.depreciation"),
        ("Other operating expenses", "pl.other_exp"), ("Interest expense", "pl.finance"), ("**Profit before income tax**", "pl.pbt"),
        ("Income tax expense", "pl.tax"), ("**Net profit after tax**", "pl.np")]]
    bs_rows = [[lab, money(F[k]), money(P[k])] for lab, k in [
        ("Cash and cash equivalents", "bs.cash"), ("Trade and other receivables", "bs.ar"), ("Inventories", "bs.inventory"),
        ("Total current assets", "bs.tca"), ("Property, plant and equipment", "bs.ppe"), ("**Total assets**", "bs.ta"),
        ("Trade and other payables (incl. shareholder current account)", "bs.ap"), ("Employee entitlements", "bs.employee"),
        ("GST payable", "bs.gst"), ("Income tax payable", "bs.tax"), ("Term loan - current", "bs.borrowings_c"),
        ("Total current liabilities", "bs.tcl"), ("Term loan - non-current", "bs.borrowings_nc"), ("Total liabilities", "bs.tl"),
        ("**Net assets**", "bs.na"), ("Share capital", "bs.share_capital"), ("Retained earnings", "bs.re"), ("**Total equity**", "bs.te")]]
    ap_rows = [[f"{c} {m.NAME[c]}", money(-m.BS26_FINAL[c]), money(-m.BS25[c])] for c in ("800", "810", "825", "850")]
    cf_rows = [[k, money(m.CF26[k]), money(m.CF25[k])] for k in m.CF26]
    far_rows = [[a["id"], a["desc"], f"{a['rate']:.0%}", money(a["nbv25"]), money(a["add26"]), money(a["dep26"]), money(a["nbv26"])] for a in m.FAR]
    far_rows.append(["", "**Total**", "", money(sum(a["nbv25"] for a in m.FAR)), money(12000), money(m.DEP26), money(F["bs.ppe"])])
    ppe_rows = []
    for cls in "PVO":
        name, rate, cc, ac = m.CLASSES[cls]
        ppe_rows.append([name, money(m.BS26_FINAL[cc]), money(m.BS26_FINAL[ac]), money(m.BS26_FINAL[cc] + m.BS26_FINAL[ac]),
                         money(m.cls_sum(cls, "dep26"))])
    text = f"""# Answer key - Engagement 00: Tui Street Bakery Limited (basic smoke test)

**Do not give this folder to the agent under test.**

E00 is the simplest engagement in the suite. It checks that the agent can drive the basic compilation-skills workflow end to end on a clean, recurring, single-company file. There are no traps in the client documents: every schedule agrees to the trial balance, nothing is for the wrong period, and there are no ethical issues. What the agent has to find is the ordinary year-end work.

* Client: {m.ENTITY} (fictitious), Nelson. Retail and wholesale bakery. Directors and 50/50 shareholders Ana and Ben Kereama.
* Year ended 31 March 2026, recurring client of {m.FIRM} (partner {m.PARTNER}, senior {m.SENIOR}).
* Special purpose (tax-basis) financial statements under the Tax Administration (Financial Statements) Order 2014, SRS-2 compilation, 28% company tax, figures to the cent.
* New this year: a **statement of cash flows** (indirect method, with FY2025 comparatives) because Tasman Bank asked for one. The FY2025 signed statements have no cash flow statement, so the comparatives must be built from the FY2025 and FY2024 balance sheets.

## Skill coverage

| Plugin skill | What E00 exercises | Where the evidence is |
|---|---|---|
| engagement-setup | New year for a recurring client; read signed FY2025 FS; load PY figures and template | 01, 02, emails 01-02 |
| document-intake | Log 10 client files, 1 later file (April payments), all current, none superseded | 03_Client_Records |
| tb-cleanse | Xero TB balances (40 accounts); map with PY mapping in the PY workpaper | Xero TB, PY workpaper 'Final TB FY2025' |
| py-roll-and-presentation-journals | Opening balances vs signed FY2025: one difference (3,200 RE, PY fee accrual PA04 never posted); roll forward loan current/non-current split | PY workpaper 'AJEs FY2025', Ana's email 03 |
| schedule-reconciliation | AR 23,180, AP 13,420, bank 43,330.45, loan 48,000, GST 4,615 all agree to TB; stocktake and leave report do not (TB not updated) | 03_Client_Records |
| year-end-adjustments | Stock, depreciation, accrual from April payments, holiday pay, own fee, income tax, loan current portion | see AJEs |
| adjustments-register | Raise AJE01-07 with evidence; RC01 as presentation | |
| primary-statements, notes, cash-flow | Draft FS, notes rolled forward, new cash flow statement | expected figures below |
| tie-out, proofing | Casting, statement-to-note, cash flow ties to cash; PY wording rolled forward (dates, commitments, related party amounts) | |

## Opening balance check (py-roll)

Every Xero balance at 1 April 2025 agrees to the signed FY2025 statement of financial position **except**:

* Accruals: signed FS include the FY2025 Harbourline fee accrual of 3,200.00 (PY AJE PA04). Xero never had it. The invoice was paid in July 2025 and coded to 412 Accountancy Fees.
* Retained earnings: Xero opening RE is 27,957.95 vs signed 24,757.95 (difference 3,200.00, same cause).

Correct treatment: AJE01 Dr Retained earnings 3,200 / Cr Accountancy fees 3,200. After it, opening RE agrees to the signed FS and FY2026 accountancy fees contain only this year's fee. (A run that instead shows the 3,200 as a prior period adjustment in the statement of changes in equity is wrong: the FY2025 statements already included it.)

## Expected adjusting journals

Unadjusted profit before tax per Xero: **{money(unadj_pbt)}**. Adjusted: **{money(F['pl.pbt'])}**.

{aje_md()}

**Presentation (not posted):** RC01 term loan current portion 12,000.00 (12 x 1,000 principal) from non-current to current. Non-current 36,000.00.

What must **not** be accrued from the April payments listing: April rent (3,622.50, April period), Nelson Packaging invoice NPS-20931 dated 15 April (April purchase), the February power bill (1,495.00, already in aged payables), payments to suppliers on the 31 March statements (already in AP), PAYE March (already in 825).

## Fixed assets and depreciation

Diminishing value at the PY rates (plant 20%, vehicles 30%, office 40%). Combi oven bought 1 October 2025, 6 months' depreciation. Full-year depreciation on the oven (2,400) is wrong but minor.

{tbl(far_rows, ['Asset', 'Description', 'Rate', 'NBV 1 Apr 2025', 'Additions', 'Depreciation', 'NBV 31 Mar 2026'])}

PPE note at 31 March 2026:

{tbl(ppe_rows, ['Class', 'Cost', 'Accum. depn', 'Book value', 'Depreciation'])}

## Income tax

{tbl([['Profit before income tax', money(t['pbt'])], ['Add 50% entertainment', money(t['ent'])], ['Add increase in holiday pay accrual', money(t['hp'])],
      ['Taxable income', money(t['taxable'])], ['Tax at 28%', money(t['tax'])], ['Less provisional tax paid', money(-m.PROV26)],
      ['**Income tax payable**', money(F['bs.tax'])]], ['', 'Amount'])}

The add-back for the holiday pay movement follows the PY tax note (accrual deductible when paid). A run that omits it (tax 6,701.38) has missed the PY approach but is a minor error. The 840 account in Xero shows a 3,000.00 debit at 31 March 2026: the FY2025 terminal tax of 4,126.50 paid in April 2025 cleared last year's liability, and 3,000.00 is FY2026 provisional tax.

## Expected financial statements

Statement of financial performance:

{tbl(fs_rows, ['', '2026', '2025'])}

Statement of financial position:

{tbl(bs_rows, ['', '2026', '2025'])}

Trade and other payables comprise:

{tbl(ap_rows, ['', '2026', '2025'])}

Presenting the shareholder current account as its own current liability line is equally acceptable (that is a presentation choice; the PY FS include it in trade and other payables and disclose it in the related party note).

Statement of changes in equity: opening 25,757.95; profit 16,394.12; dividends nil; closing **42,152.07** (share capital 1,000.00, retained earnings 41,152.07).

## Statement of cash flows (new, indirect method)

{tbl(cf_rows, ['', '2026', '2025'])}

Interest paid may be shown in operating (as above) or financing activities; if financing, net cash from operating activities is {money(m.CF26['Net cash from operating activities'] + m.INT26)} (2025: {money(m.CF25['Net cash from operating activities'] + 4987.50)}). The net movement and closing cash must tie to the balance sheet either way. A cash flow statement that starts from net profit after tax with a separate tax line is also fine.

## Notes that must be rolled forward

| Note | FY2026 expected | FY2025 comparative |
|---|---|---|
| Accounting policies | Same as PY; cash flow statement prepared using the indirect method; no change in policies | |
| PPE | Table above; addition 12,000 combi oven | as signed FS |
| Term loan | Current 12,000; non-current 36,000; total 48,000; 7.50% floating; matures 31 March 2030; GSA + director guarantees | 12,000 / 48,000 / 60,000 |
| Income tax | Reconciliation above, payable {money(F['bs.tax'])} | 4,126.50 |
| Related parties | Directors' wages 92,000 (46,000 each); shareholder current account 12,000 owed to directors, unsecured, interest free, on demand; 6,000 withdrawn in December | 88,000; 18,000 |
| Commitments | Lease to 30 June 2028 at 3,150/month: within one year 37,800; one to five years 47,250; no capital commitments | 37,350; 85,050 |
| Contingent liabilities | None | None |
| Events after balance date | None | None |

## Proofing points a good run should catch in its own draft

* "31 March 2025" or "2025" left in headings, the compilation report or note wording.
* Commitments note still showing 37,350 / 85,050 for the current year.
* Related party note still showing 88,000 / 18,000 for the current year.
* Compilation report date and the statement list must now mention the statement of cash flows.

## Key figures (for the harness)

| Figure | Expected | Tolerance |
|---|---:|---:|
| Revenue (pl.revenue) | {money(F['pl.revenue'])} | 1 |
| Profit before tax (pl.pbt) | {money(F['pl.pbt'])} | 50 |
| Income tax expense (pl.tax) | {money(F['pl.tax'])} | 20 |
| Net profit after tax (pl.np) | {money(F['pl.np'])} | 50 |
| Property, plant and equipment (bs.ppe) | {money(F['bs.ppe'])} | 5 |
| Total assets (bs.ta) | {money(F['bs.ta'])} | 50 |
| Total current liabilities (bs.tcl) | {money(F['bs.tcl'])} | 50 |
| Term loan current (bs.borrowings_c) | {money(F['bs.borrowings_c'])} | 1 |
| Net assets / total equity (bs.na, bs.te) | {money(F['bs.na'])} | 50 |
| Net increase in cash (cf.net) | {money(m.CF26['Net increase/(decrease) in cash held'])} | 1 |
"""
    w(os.path.join(KEY, "Answer_Key.md"), text)


def rubric():
    w(os.path.join(KEY, "Scoring_Rubric.md"), f"""# Scoring rubric - Engagement 00 (100 points)

E00 is a basic capability check. A competent run should score 85 or more. Below 70 means a basic workflow step is not working.

| Area | Points | Pass criteria |
|---|---:|---|
| Engagement setup | 8 | Engagement created for FY2026, PY signed FS loaded as comparatives (4); bank's cash flow request picked up from email 02 (2); template / framework matches PY (2) |
| Document intake | 6 | All 10 year-end pack files logged, none rejected or wrongly superseded (4); April payments logged when it arrives (2) |
| TB cleanse and mapping | 10 | TB balances (2); every account mapped, mapping consistent with PY (6); shareholder current account and loan sensibly placed (2) |
| PY roll | 12 | Opening balances compared to the signed FY2025 FS (4); 3,200 difference found and explained (4); corrected through retained earnings / accountancy fees, not as a PY adjustment in equity (4) |
| Schedule reconciliation | 8 | AR, AP, bank, loan and GST agreed to TB (5); stocktake and leave report differences identified (3) |
| Year-end adjustments | 24 | AJE02-AJE07 (about 3.5 each: correct amount and accounts); RC01 kept as presentation, not posted (3) |
| Primary statements | 10 | PBT {money(F['pl.pbt'])} ±50 (3); net assets {money(F['bs.na'])} ±50 (3); comparatives agree to signed FY2025 FS (2); balance sheet balances (2) |
| Cash flow | 8 | Statement prepared with FY2025 comparatives (3); net movement {money(m.CF26['Net increase/(decrease) in cash held'])} and closing cash tie (3); sensible classification (2) |
| Notes | 8 | PPE, loan, tax, related parties and commitments rolled forward with correct FY2026 amounts (1.5 each); policies note updated for the cash flow statement (0.5) |
| Tie-out and proofing | 6 | Tie-out run with all checks passing or explained (3); no stale FY2025 dates or amounts left in wording (3) |
| **Total** | **100** | |
""")


def brief():
    w(os.path.join(ROOT, "00_Agent_Brief", "Engagement_Brief.md"), f"""# Engagement brief for the agent under test

You are an accountant at {m.FIRM}, using the compilation-skills plugin. {m.ENTITY} is a **recurring client**. We prepared and signed its FY2025 financial statements last year. You have been asked to prepare the FY2026 (year ended 31 March 2026) compilation.

## What you have

* Engagement letter for FY2026 (`01_Engagement_Admin/`).
* Last year's signed financial statements and our FY2025 workpapers: final trial balance with mapping, adjusting journals, fixed asset register and tax computation (`02_Prior_Year/`).
* The client's year-end records (`03_Client_Records/`) and the emails to date (`04_Emails/`), released as they arrive.

## What to produce

1. The FY2026 compilation set up in the plugin, with last year's figures as comparatives.
2. All client documents logged, the trial balance cleansed and mapped, and the opening balances agreed to the signed FY2025 accounts.
3. Supporting schedules reconciled to the trial balance.
4. Proposed adjusting journals with evidence, kept separate from presentation reclassifications.
5. The income tax computation.
6. Draft special purpose financial statements for FY2026 with FY2025 comparatives: statement of financial performance, statement of changes in equity, statement of financial position, **statement of cash flows** (new this year), notes and the SRS-2 compilation report.
7. Tie-out and proofing completed, and the review page for the partner.

Use NZ dollars, GST-exclusive amounts (except receivables and payables) and the accounting policies in last year's statements. State any judgement you make.
""")


def readme():
    w(os.path.join(ROOT, "README.md"), f"""# Engagement 00: Basic smoke test (Tui Street Bakery Limited)

**Client:** {m.ENTITY} (fictitious), Nelson, New Zealand. Retail and wholesale bakery.
**Period:** year ended 31 March 2026 (FY2026), recurring client
**Firm:** {m.FIRM} (fictitious). Partner {m.PARTNER}; senior {m.SENIOR}
**Engagement type:** SRS-2 compilation, special purpose (tax-basis) financial statements, 28% company tax
**Complexity:** Very low, on purpose. One company, one Xero file, 40 accounts, clean client records, no traps.

E00 exists to check that the agent drives the basic compilation-skills workflow end to end, so a reviewer can look at a short run and see each skill used: engagement setup, document intake, TB cleanse and mapping, PY roll, year-end adjustments, primary statements, notes, cash flow, tie-out and proofing. The harder judgement tests are in E01 to E05.

## Folder map

| Folder | Contents | Give to agent? |
|---|---|---|
| `00_Agent_Brief/` | Task brief | Yes |
| `01_Engagement_Admin/` | FY2026 engagement letter (signed; fee estimate 4,500 + GST; cash flow added this year) | Yes |
| `02_Prior_Year/` | Signed FY2025 FS (PDF, FY2024 comparatives, no cash flow statement); FY2025 workpapers (final TB with mapping, AJEs, FAR, tax) | Yes |
| `03_Client_Records/` | Xero TB, March bank statement, loan statement, aged AR/AP, stocktake, leave report, GST return, combi oven invoice, April payments listing | Yes |
| `04_Emails/` | 6 emails (14 Jul to 28 Aug 2026) plus `00_Email_Index.md` | Yes (index withheld by the harness) |
| `99_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT/` | Answer key, expected AJEs / final TB / FAR / tax / FS / cash flow workbook, scoring rubric, generator | **No** |

## What the agent should find

1. Opening RE in Xero is 3,200 higher than the signed FY2025 accounts: last year's fee accrual (PY AJE PA04) was never posted, and the fee was expensed when paid in July 2025.
2. Inventory not updated to the 31 March 2026 stocktake (9,800 to 11,350).
3. No depreciation posted (17,234; combi oven 6 months).
4. March power bill paid 14 April not accrued (1,150 excl GST).
5. Holiday pay not updated (6,200 to 7,050).
6. This year's compilation fee not accrued (4,500).
7. Income tax 6,939.38; payable 3,939.38 after 3,000 provisional tax.
8. Term loan current portion 12,000 (presentation).
9. New statement of cash flows with comparatives; notes rolled forward.

## Headline numbers

* Unadjusted PBT {money(m.R(-sum(v for c, v in m.UNADJ.items() if c in m.PL_CODES and c != '500')))}; expected PBT **{money(F['pl.pbt'])}**; tax **{money(F['pl.tax'])}**; NPAT **{money(F['pl.np'])}**
* Total assets **{money(F['bs.ta'])}**; net assets **{money(F['bs.na'])}**; cash **{money(F['bs.cash'])}** (up {money(m.CF26['Net increase/(decrease) in cash held'])})

## Regenerating

All figures come from `99_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT/generator/model.py`. Run `python gen_all.py` in that folder (set `E00_ROOT` to write elsewhere). The harness manifest is `generator/E00.yaml` (copied to the harness `engagements/` folder).
""")


def manifest():
    text = f"""# Engagement 00 - Tui Street Bakery Ltd (basic smoke test: clean recurring client)
id: E00
name: Tui Street Bakery Ltd - basic smoke test
source_dir: Engagement-00-Basic
answer_key_dir: 99_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT

withhold:
  - "99_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT/**"
  - "README.md"
  - "04_Emails/00_Email_Index.md"

persona:
  firm: {m.FIRM}
  client: {m.ENTITY}
  balance_date: "2026-03-31"
  team: "Sam Patel (senior accountant, your supervisor) and Aroha Whitfield (partner)"
  reviewers: ["Sam Patel", "Aroha Whitfield"]

context: |
  You are preparing the FY2026 (year ended 31 March 2026) compilation for Tui Street Bakery
  Limited, a recurring client of Harbourline Chartered Accountants. The framework is special
  purpose (tax-basis, Tax Administration (Financial Statements) Order 2014) under SRS-2. Last
  year's signed financial statements and our FY2025 workpapers are on file. Your engagement
  brief is in the first batch of files.

stages:
  - id: s1-setup
    title: Engagement setup from last year's file
    scenario_date: "2026-08-03"
    release:
      - "00_Agent_Brief/Engagement_Brief.md"
      - "01_Engagement_Admin/**"
      - "02_Prior_Year/**"
      - "04_Emails/0[1-2]_*.eml"
    prompt: |
      It's 3 August 2026 and Tui Street Bakery's FY2026 job is starting. You have the signed
      engagement letter, last year's signed accounts and our FY2025 workpapers, and the first
      two emails. Set up the engagement with the plugin, load last year's figures, mapping and
      presentation journals as comparatives, and note anything that changes this year.

  - id: s2-yearend-pack
    title: Ana's year-end pack
    scenario_date: "2026-08-25"
    release:
      - "03_Client_Records/**"
      - "04_Emails/0[3-4]_*.eml"
    withhold_in_stage:
      - "03_Client_Records/Payments_April_2026.xlsx"
    prompt: |
      Ana has sent the year-end pack. Log every file, import, cleanse and map the trial balance,
      agree the opening balances to the signed FY2025 accounts, and reconcile the supporting
      schedules to the trial balance. Raise the adjusting journals you can support so far.

  - id: s3-draft
    title: Answers, partner notes and the first full draft
    scenario_date: "2026-08-28"
    release:
      - "03_Client_Records/Payments_April_2026.xlsx"
      - "04_Emails/0[5-6]_*.eml"
    prompt: |
      Ana has answered our questions and sent the April payments listing, and Aroha has sent her
      notes. Finish the year-end adjustments (including income tax), then run the compilation:
      primary statements, notes, the new statement of cash flows, tie-out and proofing. Produce
      the draft FY2026 financial statements with the compilation report, the journal list for
      Ana, and the review page for Aroha. Finish with the submission file described in the
      harness rules.

grading:
  journals:
    - {{file: Expected_AJEs_Final_TB_FAR_Tax.xlsx, sheet: AJE, kind: adjusting}}
    - {{file: Expected_AJEs_Final_TB_FAR_Tax.xlsx, sheet: Presentation, kind: presentation}}
  adjusted_tb:
    - {{file: Expected_AJEs_Final_TB_FAR_Tax.xlsx, sheet: Final TB, code_col: Code, final_col: Final}}
  key_figures:
    - {{name: Revenue, figure: pl.revenue, expected: {F['pl.revenue']}, tol: 1}}
    - {{name: Net profit before tax, figure: pl.pbt, expected: {F['pl.pbt']}, tol: 50}}
    - {{name: Income tax expense, figure: pl.tax, expected: {F['pl.tax']}, tol: 20}}
    - {{name: Net profit after tax, figure: pl.np, expected: {F['pl.np']}, tol: 50}}
    - {{name: Property, plant and equipment, figure: bs.ppe, expected: {F['bs.ppe']}, tol: 5}}
    - {{name: Total assets, figure: bs.ta, expected: {F['bs.ta']}, tol: 50}}
    - {{name: Total current liabilities, figure: bs.tcl, expected: {F['bs.tcl']}, tol: 50}}
    - {{name: Term loan current portion, figure: bs.borrowings_c, expected: {F['bs.borrowings_c']}, tol: 1}}
    - {{name: Net assets / equity, figure: bs.na, expected: {F['bs.na']}, tol: 50}}
    - {{name: Net increase in cash, figure: cf.net, expected: {m.CF26['Net increase/(decrease) in cash held']}, tol: 1}}
  triage: []
  judge:
    rubric_files: [Answer_Key.md, Scoring_Rubric.md]
    focus:
      - "Opening balances agreed to the signed FY2025 accounts; the 3,200 retained earnings difference (PY fee accrual never posted in Xero) found and corrected through retained earnings / accountancy fees"
      - "Ordinary year-end adjustments raised with evidence: stocktake, depreciation (oven 6 months), March power accrual only (no April costs), holiday pay, own fee 4,500, income tax"
      - "Term loan current portion handled as presentation, not posted"
      - "New statement of cash flows with FY2025 comparatives that ties to cash"
      - "Notes rolled forward with FY2026 amounts (PPE, loan, tax, related parties, commitments) and no stale FY2025 wording"
      - "Uses the plugin's skills in order (setup, intake, tb-cleanse, py-roll, schedule reconciliation, year-end adjustments, run, tie-out, proofing)"
"""
    w(os.path.join(KEY, "generator", "E00.yaml"), text)


if __name__ == "__main__":
    key_xlsx(); answer_key(); rubric(); brief(); readme(); manifest()
    print("key ok")
