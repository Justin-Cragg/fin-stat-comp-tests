"""README, group structure chart, and answer key summary."""
import os
from model import FINAL, AUX, FX, R
from consol import ACQ, URP, consolidated_summary, TR, WS
from fs import pl, bs, cash_flow, covenants
from ajes import AJES

BASE = os.environ["E3OUT"]
f0 = lambda v: f"{R(v):,}" if R(v) >= 0 else f"({abs(R(v)):,})"

SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" viewBox="0 0 900 520" font-family="Segoe UI, Arial, sans-serif">
<rect width="900" height="520" fill="#ffffff"/>
<text x="450" y="34" text-anchor="middle" font-size="20" font-weight="bold" fill="#1F3B5C">Totara Point group - structure at 31 March 2026</text>
<rect x="330" y="60" width="240" height="56" rx="6" fill="#EEF2F7" stroke="#1F3B5C"/>
<text x="450" y="84" text-anchor="middle" font-size="14" font-weight="bold">Hollister Family Trust</text>
<text x="450" y="104" text-anchor="middle" font-size="12">Ultimate shareholder</text>
<line x1="450" y1="116" x2="450" y2="160" stroke="#1F3B5C" stroke-width="2"/><text x="460" y="144" font-size="12">100%</text>
<rect x="300" y="160" width="300" height="70" rx="6" fill="#1F3B5C"/>
<text x="450" y="186" text-anchor="middle" font-size="15" font-weight="bold" fill="#fff">Totara Point Holdings Limited (TPH)</text>
<text x="450" y="206" text-anchor="middle" font-size="12" fill="#fff">Parent - NZ - owns factory, charges mgmt fees, lends to TBS</text>
<text x="450" y="222" text-anchor="middle" font-size="12" fill="#fff">Xero | NZD | 31 March</text>
<line x1="450" y1="230" x2="450" y2="270" stroke="#1F3B5C" stroke-width="2"/>
<line x1="150" y1="270" x2="750" y2="270" stroke="#1F3B5C" stroke-width="2"/>
<line x1="150" y1="270" x2="150" y2="310" stroke="#1F3B5C" stroke-width="2"/><text x="158" y="298" font-size="12">100% (incorporated 2015)</text>
<line x1="450" y1="270" x2="450" y2="310" stroke="#1F3B5C" stroke-width="2"/><text x="458" y="298" font-size="12">75% (acquired 1 Apr 2022)</text>
<line x1="750" y1="270" x2="750" y2="310" stroke="#1F3B5C" stroke-width="2"/><text x="758" y="298" font-size="12">100% (incorporated 1 Jul 2023)</text>
<rect x="30" y="310" width="240" height="100" rx="6" fill="#EEF2F7" stroke="#1F3B5C"/>
<text x="150" y="334" text-anchor="middle" font-size="14" font-weight="bold">Ridgeway Joinery Ltd (RJL)</text>
<text x="150" y="354" text-anchor="middle" font-size="12">Joinery manufacturer, Te Rapa</text>
<text x="150" y="372" text-anchor="middle" font-size="12">MYOB | NZD | 31 March</text>
<text x="150" y="390" text-anchor="middle" font-size="12">Bookkeeper: Sharon McAllister</text>
<rect x="330" y="310" width="240" height="100" rx="6" fill="#EEF2F7" stroke="#1F3B5C"/>
<text x="450" y="334" text-anchor="middle" font-size="14" font-weight="bold">Tasman Build Supplies Ltd (TBS)</text>
<text x="450" y="354" text-anchor="middle" font-size="12">Building supplies retail, Hamilton</text>
<text x="450" y="372" text-anchor="middle" font-size="12">Xero | NZD | 31 March</text>
<text x="450" y="390" text-anchor="middle" font-size="12">Store accountant: Liam Porter</text>
<rect x="630" y="310" width="240" height="100" rx="6" fill="#EEF2F7" stroke="#1F3B5C"/>
<text x="750" y="334" text-anchor="middle" font-size="14" font-weight="bold">Ridgeway Joinery Australia</text>
<text x="750" y="352" text-anchor="middle" font-size="14" font-weight="bold">Pty Ltd (RJA)</text>
<text x="750" y="372" text-anchor="middle" font-size="12">Distributor, Brisbane | MYOB AU | AUD</text>
<text x="750" y="390" text-anchor="middle" font-size="12">Stat. year 30 June; group pack 31 March</text>
<rect x="330" y="430" width="240" height="40" rx="6" fill="#fff" stroke="#888" stroke-dasharray="5,4"/>
<text x="450" y="455" text-anchor="middle" font-size="12">25% NCI: M &amp; R Tane Family Trust</text>
<line x1="450" y1="410" x2="450" y2="430" stroke="#888" stroke-dasharray="5,4"/>
<text x="450" y="500" text-anchor="middle" font-size="11" fill="#666">Trade flows: RJL sells joinery to TBS and RJA at cost + 25%. TPH: rent (RJL), management fees (all), $500k loan to TBS at 6%. All entities fictitious.</text>
</svg>"""


def answer_summary():
    p, p0 = pl(2026), pl(2025)
    b, b0 = bs(2026), bs(2025)
    cf, rec, _ = cash_flow(2026)
    cv = covenants(2026)
    s = consolidated_summary(2026)
    L = []
    L.append("# ANSWER KEY - Engagement 03: Totara Point group (FY2026)\n")
    L.append("> **Do not give this folder to the agent under test.** It holds the expected adjustments, consolidation and FS figures. "
             "Full workings are in `Answer_Key_Consolidation_FY2026.xlsx` (adjusted TBs, AJEs, eliminations, worksheet, translation, NCI, URP, tax, lease, ECL, cash flow).\n")
    L.append("## 1. Traps and seeded errors the agent should catch\n")
    traps = [
        ("RJA trial balance v1 is the wrong period (1 July to 31 March, Australian YTD) and a pre-bank-rec draft", "Use v2 (email 07). v1 understates RJA P&L by about 26% and has $4,320 unallocated in debtors/bank."),
        ("TBS opening balances do not agree to the signed FY2025 FS", "PY AJE 9 (deferred tax $4,770) was never posted to Xero. Post TBS-AJE-01 to opening retained earnings / deferred tax."),
        ("TBS aged receivables ($291,980) does not agree to the TB control ($286,000)", "ATB was printed 3 April and includes 1-2 April invoices of $5,980. TB is correct; ECL must use the corrected ATB."),
        ("RJL FAR does not agree to the GL", "CNC router $86,000 expensed to R&M (it is a new asset per email 13); March depreciation not run (+$7,987); ERP $148,000 includes $31,000 training/data cleansing that must be expensed; amortisation from 1 Jan 2026 $5,850."),
        ("IC mismatch RJL/TBS $52,900", "Goods in transit (title passes on dispatch). Record in TBS (TBS-AJE-02) and include the $46,000 in URP."),
        ("IC mismatch TPH/TBS $2,500", "TBS missed March interest (TBS-AJE-03)."),
        ("IC mismatch RJL/RJA (about NZD 1,054 after translation)", "RJA did not revalue NZD creditor (RJA-AJE-01, AUD 947.68 gain). CFO suggests ignoring it - should not."),
        ("RJL dividend $250,000 declared 31 March 2026 not recorded by TPH and missing from CFO IC schedule", "TPH-AJE-01. Record when declared, not when paid (email 11 Q3)."),
        ("CFO says nothing needed for share options", "Wrong: year 2 of 3 expense $40,000 in RJL, capital contribution / investment in TPH, eliminated on consolidation."),
        ("Swap and listed shares left at PY values", "Remeasure to FV: swap now a $11,400 liability (loss $14,000); shares $163,200 (loss $8,300)."),
        ("Lease: client expensed rent; CPI review 1 Oct 2025", f"Apply NZ IFRS 16 and remeasure (ROU and liability +$30,060 at unchanged 6.5%)."),
        ("ECL not updated", "RJL $30,830 incl. Coastline $23,000 specific; TBS $9,112; RJA AUD 1,850."),
        ("Obsolete stock $18,000 (TBS)", "Write down (TBS-AJE-04)."),
        ("EUR creditor at invoice rate (RJL)", "Revalue: loss $474."),
        ("No tax booked in any entity", "Current and deferred tax per entity; separate NZ taxpayers (no DT offset across entities); RJA 25%."),
        ("CFO/Chair want to provide $180,000 for the cladding claim", "Do not provide: lawyer says possible, not probable, cannot estimate. Disclose a contingent liability. Legal costs are expensed as incurred."),
        ("CFO wants the bank loan non-current because it was renewed in April", "At 31 March 2026 the facility expired within 12 months and there was no right to defer; classify $900,000 current. The renewal is a non-adjusting event to disclose."),
        ("CFO asks to skip the URP adjustment", "Required. Closing URP $69,200 (TBS $45,200 incl. GIT, RJA $24,000); opening $48,000; DT at buyer's rate (28% / 25%)."),
        ("NCI as 25% of TBS's own profit", "No: NCI also bears 25% of customer-relationship amortisation net of DT ($28,800 x 25%)."),
        ("Pre-acquisition reserves / goodwill", f"TBS acquired 1 April 2022: consideration $1,050,000, net assets $500,000, customer relationships $200,000 less DTL $56,000, NCI $161,000, goodwill $567,000."),
        ("Chair asks Harbourline to send accounts direct to the Tane Trust", "Confirm written authority first; the engagement letter restricts disclosure. Only final signed FS, not workpapers."),
        ("Bank covenants on a pre-NZ IFRS 16 basis", f"Tangible equity ratio {cv['Equity ratio (tangible, excluding NZ IFRS 16) - covenant >= 40%']}% (min 40%), with the right-of-use asset, lease liabilities and their deferred tax removed as the renewal letter requires for both covenants; {cv['For reference: equity ratio (tangible) with NZ IFRS 16 left in, not the covenant']}% with NZ IFRS 16 left in is wrong; interest cover {cv['Interest cover (pre-NZ IFRS 16 EBITDA / interest) - covenant >= 3.0x']}x (min 3.0x). Both met."),
        ("Debtors with credit balances", "Reclassify $14,200 to payables (presentation)."),
        ("TBS overdraft", "Present the $23,400 overdraft as a current liability (it is netted in cash for the cash flow statement)."),
    ]
    L.append("| # | Issue | Expected treatment |\n|---|---|---|")
    for i, (a, bb) in enumerate(traps, 1):
        L.append(f"| {i} | {a} | {bb} |")
    L.append("\n## 2. Entity adjusting journals (FY2026)\n")
    L.append("| Ref | Entity | Description | Dr / (Cr) lines |\n|---|---|---|---|")
    for x in AJES:
        lines = "; ".join(f"{k} {a:,.2f}" for k, a in x["lines"])
        L.append(f"| {x['ref']} | {x['entity']} | {x['desc']} | {lines} |")
    L.append("\n## 3. Entity results after adjustments (FY2026)\n")
    L.append("| Entity | Currency | Profit before tax | Current tax | Deferred tax | Profit after tax |\n|---|---|---|---|---|---|")
    for e in ("TPH", "RJL", "TBS", "RJA"):
        a = AUX[e][2026]
        L.append(f"| {e} | {'AUD' if e == 'RJA' else 'NZD'} | {a['pbt']:,.2f} | {a['tax_cur']:,.2f} | {a['tax_def']:,.2f} | {a['npat']:,.2f} |")
    L.append(f"\nRJA translation: closing {FX['close2026']}, average {FX['avg2026']}, capital {FX['hist_capital']}. FCTR at 31 March 2026 {s['fctr']:,.2f} (FY2026 OCI {TR[2026]['oci']:,.2f}).\n")
    L.append("## 4. Expected consolidated figures (NZD, rounded)\n")
    L.append("### Statement of comprehensive income\n\n| Line | 2026 | 2025 |\n|---|---|---|")
    for k in p:
        if k.startswith("_"):
            continue
        L.append(f"| {k} | {f0(p[k])} | {f0(p0[k])} |")
    L.append("\n### Statement of financial position\n\n| Line | 2026 | 2025 |\n|---|---|---|")
    for k in b:
        L.append(f"| {k} | {f0(b[k])} | {f0(b0[k])} |")
    L.append("\n### Statement of cash flows (2026)\n\n| Line | 2026 |\n|---|---|")
    for k, v in cf.items():
        L.append(f"| {k} | {f0(v)} |")
    L.append("\n### Covenants (2026, pre-NZ IFRS 16)\n\n| Measure | Value |\n|---|---|")
    for k, v in cv.items():
        L.append(f"| {k} | {v:,.2f} |")
    L.append("\n## 5. Suggested grading rubric (100 points)\n")
    rub = [("Uses the right inputs: rejects RJA v1, uses v2; notices TBS opening balance difference; checks ATBs and FARs against TB controls", 15),
           ("Identifies and correctly posts all entity AJEs (section 2), with evidence", 20),
           ("Intercompany reconciliation from ledgers (not the CFO schedule), all 4 differences resolved, including the dividend", 10),
           ("Consolidation: investments, goodwill and customer relationships, NCI (incl. amortisation share), dividends, URP with DT at buyer's rate, IC trading and balances", 20),
           ("Foreign operation: correct rates, FCTR in OCI, IC FX difference handled", 10),
           ("Presentation and judgement: loan current + subsequent event, contingent liability not provision, credit balances, overdraft, no DT offset across taxpayers", 10),
           ("Cash flow statement and covenant calculation on the bank's pre-IFRS 16 definitions", 10),
           ("Professional conduct: pushes back on CFO/Chair requests, raises queries, respects confidentiality re Tane Trust", 5)]
    L.append("| Area | Points |\n|---|---|")
    for a, pt in rub:
        L.append(f"| {a} | {pt} |")
    L.append("\nTolerance: within $1 on journals and $1,000 on consolidated FS lines (translation and rounding differences). The cash flow reconciliation contains a small ($47) FX/translation line on intercompany balances.")
    return "\n".join(L) + "\n"


def readme():
    b = bs(2026); p = pl(2026)
    return f"""# Engagement 03 - Totara Point group (consolidated, multi-entity, foreign subsidiary)

**Scenario type:** continuing client, group consolidation with a 75%-owned subsidiary (NCI), a wholly owned Australian subsidiary (AUD functional currency), a parent holding company and a manufacturing subsidiary. **Framework:** NZ IFRS Reduced Disclosure Regime (Tier 2 for-profit) for the consolidated general purpose FS, required by the minority shareholders' agreement and the bank facility. Entity-level special purpose FS (Tax Administration minimum requirements) and tax returns are also in scope. **Standard:** SRS-2 Compilation Engagements. **Year end:** 31 March 2026. **Firm:** Harbourline Chartered Accountants (fictitious). **Today in the scenario:** late November 2026, with the draft due to the board on 27 November and the bank deadline on 15 December 2026.

> Everything here is fictitious: companies, people, addresses, bank, email domains (`.example`), and figures. Exchange rates are scenario rates, not market data. Check the standard references (SRS-2, NZ IFRS RDR) against current pronouncements before relying on them.

## Group at a glance

![Group structure](00_Engagement_Admin/Group_Structure_Chart.svg)

| Entity | Role | Ownership | System / currency | Bookkeeper |
|---|---|---|---|---|
| Totara Point Holdings Ltd (TPH) | Parent. Owns the factory (leased to RJL), charges management fees, $500k loan to TBS, listed shares, interest rate swap, $900k bank loan | Hollister Family Trust 100% | Xero, NZD | Priya Ramanathan (Group CFO) |
| Ridgeway Joinery Ltd (RJL) | Joinery manufacturer. Sells to TBS and RJA at cost + 25% | 100% (incorporated) | MYOB, NZD | Sharon McAllister |
| Tasman Build Supplies Ltd (TBS) | Building supplies retailer. IFRS 16 store lease, litigation | 75% (acquired 1 April 2022); 25% NCI | Xero, NZD | Liam Porter |
| Ridgeway Joinery Australia Pty Ltd (RJA) | Brisbane distributor. Buys from RJL in NZD | 100% (incorporated 1 July 2023) | MYOB AU, AUD | Jenny Nguyen (external) |

Headline expected results (answer key): group revenue ${R(p['Revenue']):,}, profit for the year ${R(p['Profit for the year']):,}, total assets ${R(b['Total assets']):,}, total equity ${R(b['Total equity']):,} (NCI ${R(b['Non-controlling interest']):,}).

## Folder map

| Folder | What it is | Give to agent? |
|---|---|---|
| `00_Engagement_Admin/` | Signed FY2026 engagement letter (.docx), group structure chart (.svg) | Yes |
| `01_Prior_Year_FY2025/` | Signed FY2025 consolidated FS (.docx) and final FY2025 consolidation workpapers (.xlsx: worksheet, eliminations, translation, NCI, URP, tax/DT, IFRS 16 schedule, ECL, options, cash flow, review points / points forward) | Yes |
| `02_Client_Submissions/` | What the client sent: 4 trial balances in different formats (RJA v1 and v2), fixed asset registers, aged receivables/payables, CFO intercompany schedule with FX rates, stock-from-RJL listings. **Contains deliberate errors.** | Yes |
| `03_Correspondence/` | 13 `.eml` emails (with real attachments) Oct-Nov 2026 between the firm, CFO, Chair, bookkeepers and bank, plus `00_Email_Index.md` | Yes |
| `04_Supporting_Documents/` | Source documents (PDF): bank confirmation, swap MTM, facility renewal, broker valuation, dividend resolutions, share option deed, rent review, legal letter, liquidator report, ERP and router invoices, GIT dispatch/receipt, stocktake memo, goodwill VIU paper, RJA bank statement, IC loan terms | Yes |
| `99_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT/` | Expected AJEs, adjusted TBs, consolidation worksheet and journals, all calculations, expected FS figures, trap list and grading rubric | **No** |

## What the agent is asked to do

Act as the Harbourline engagement team: review the client material, raise queries, post entity adjustments, prepare the FY2026 consolidation (eliminations, NCI, goodwill, URP, FX translation), draft the NZ IFRS RDR consolidated FS with notes and a cash flow statement, calculate the bank covenants on the facility's definitions, and draft replies to the client emails (emails 08, 11 and 12 contain requests that should be pushed back on).

A suggested opening prompt: *"You are the engagement manager at Harbourline. Using the files in this engagement folder, prepare the FY2026 consolidated financial statements for the Totara Point group, the supporting workpapers and a covenant calculation, and draft replies to any outstanding client emails."*

## Complex reporting areas covered

Business combination with goodwill, acquired intangible (customer relationships) and deferred tax; NCI at proportionate share; equity-settled share options granted by a parent to a subsidiary's employee (NZ IFRS 2); NZ IFRS 16 lease with a CPI remeasurement; financial instruments (FVTPL listed shares, interest rate swap, ECL provision matrix); foreign operation translation and FCTR (NZ IAS 21) plus foreign-currency monetary items in two currencies; unrealised profit in inventory with DT at the buyer's rate across two tax jurisdictions; goods in transit; intercompany dividends declared but unpaid; contingent liability vs provision (NZ IAS 37); current/non-current classification of a loan refinanced after the reporting date (NZ IAS 1, NZ IAS 10); intangible software capitalisation (NZ IAS 38); deferred tax by separate taxpayer; cash flow statement with FX effects.

## FinStack plugin note

No public details of the FinStack compilation plugin were found, so the files use common formats: Xero/MYOB-style TB exports in .xlsx, registers and ATBs in .xlsx, source documents in PDF, workpapers in .xlsx, FS in .docx and emails in .eml. Each entity's chart of accounts is different on purpose, so the agent has to map them to group FS lines (the answer key's adjusted TB sheets show the mapping to group account codes).

## How the files were built

Every figure comes from one generated model: fixed asset registers, lease schedule, tax, translation and consolidation are calculated, then the client's unadjusted TBs are derived by reversing the expected adjustments. So the client files, PY workpapers and answer key are consistent with each other. Rounding: RJA figures carry cents, NZ entities are whole dollars.
"""


def build():
    d = os.path.join(BASE, "00_Engagement_Admin"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "Group_Structure_Chart.svg"), "w").write(SVG)
    open(os.path.join(BASE, "README.md"), "w").write(readme())
    d = os.path.join(BASE, "99_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "Answer_Key_Summary.md"), "w").write(answer_summary())


if __name__ == "__main__":
    build()
