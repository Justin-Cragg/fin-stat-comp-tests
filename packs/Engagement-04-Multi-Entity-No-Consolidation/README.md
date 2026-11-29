# Engagement 4 - Whitcombe family group (multi-entity, no consolidation)

Fictitious New Zealand compilation engagement for testing an agent that uses the FinStack compilation plugin.
Balance date **31 March 2026** (FY2026), NZ$, GST, SRS-2 compilation, special purpose frameworks.
Firm: *Kahikatea & Rowe Chartered Accountants* (partner Rangi Kahikatea, manager Priya Natarajan, senior Ben Ashby).
Bookkeeper: *Sharon Petley, Petley Bookkeeping Services*. All people, companies, banks, addresses, IRD numbers and email domains are invented.

> **Before giving this folder to the agent under test, remove `99_ANSWER_KEY_withhold_from_agent/`.** It holds the expected journals, adjusted TBs, related-party rec, tax/allocations and expected final FS. The full marking guide is `99_ANSWER_KEY_withhold_from_agent/ANSWER_KEY.md`.

## Scenario

Mark and Helen Whitcombe run a family group from Nelson. The firm acts for four entities, each with its **own Xero file, trial balance and special purpose financial statements**. **No consolidation is needed**, but every balance between the entities has to agree before any set is finalised. This is an existing client: the prior-year (FY2025) final FS and workpapers are on file for every entity.

| Code | Entity | Type | Framework | Main features |
|---|---|---|---|---|
| WJL | Whitcombe Joinery Limited | Trading company, GST, 100% owned by trust | Tax Administration (Financial Statements) Order 2014 | Stock, FAR with addition and disposal, software intangible, USD bank + EUR creditor, operating lease (IFRS 16 trap), share options (IFRS 2 trap), legal claim (contingent liability), bad debt, dividend with RWT |
| WFT | Whitcombe Family Trust | Discretionary trust | Domestic Trusts Order 2022 | USD ETF portfolio at fair value (FX + FIF/FDR), dividend from WJL, loan to WPL, settlor debt forgiveness, beneficiary distributions incl. a minor |
| WPL | Whitcombe Property Limited | Look-through company (LTC), GST | Special purpose (tax/owners) | Commercial building leased to WJL, loan from trust, 0% building depreciation, owner allocation 50/50 |
| WHP | M & H Whitcombe Partnership | Partnership, not GST registered | Special purpose (tax/partners) | Residential rental, capital items coded to repairs, ring-fenced loss, disputed profit-sharing ratio |

Related-party flows: WJL pays rent to WPL; WJL pays dividends to WFT; WPL pays interest to WFT on a $350,000 loan.

## Folder guide

| Folder | Contents |
|---|---|
| `00_Engagement_Admin/` | Four engagement letters (.docx), information request tracker, `engagement_manifest.json` (machine-readable index of entities, files and FX rates) |
| `0x_<Entity>/A_Prior_Year/` | FY2025 final FS (PDF, with FY2024 comparatives) and FY2025 workpapers (.xlsx): final TB with FS mapping, AJEs, lead schedules, FAR, tax/allocation, review and carry-forward notes |
| `0x_<Entity>/B_Trial_Balance/` | FY2026 **unadjusted** TB exported by the bookkeeper (with PY final column) |
| `0x_<Entity>/C_Client_Supporting_Docs/` | Bank statements (CSV), loan statements, debtor/creditor ATBs, client FAR, stocktake, leave report, invoices, resolutions, deeds, legal letters, broker statement |
| `05_Group_Related_Parties/` | Group structure, related-party rec template, and the bookkeeper's intercompany summary (**which is wrong**) |
| `06_Correspondence/` | 12 `.eml` emails (Apr-Jun 2026) between the firm, Mark, Helen, the independent trustee and the bookkeeper, including one internal planning email |
| `99_ANSWER_KEY_withhold_from_agent/` | Answer key: `ANSWER_KEY.md`, expected AJEs/TBs/RP rec workbook, expected FY2026 FS PDFs for all four entities |

## What the agent is expected to do

1. Roll forward each entity from the PY workpapers, map the FY2026 TB to FS lines, and prepare lead schedules.
2. Prepare the related-party reconciliation across all four entities, find the two mismatches, and fix them in the right entity.
3. Find and correct the client errors listed in the answer key, and raise journals.
4. Push back on client/bookkeeper suggestions that are wrong (provisioning the claim, IFRS 16, expensing software/kitchen, 60/40 split, reversing the rent invoice, recording the trust dividend as cash received).
5. Apply the special purpose framework: no IFRS 16 or IFRS 2 recognition, but disclose the commitments, options and contingent liability.
6. Prepare four separate sets of FS with notes, owner/partner/beneficiary allocations, and tax workings (company 28%, trustee 39% with the minor beneficiary rule, LTC/partnership flow-through).
7. Draft client queries and replies to the emails.

## Exchange rates (scenario, NZD 1 = )
USD: 31/3/2025 0.568, 31/3/2026 0.58, FY2026 average 0.575. EUR: invoice date 0.545, 31/3/2026 0.53. (The bookkeeper used the historic rate 0.61 on the ETFs, which is wrong.)
