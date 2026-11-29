# Engagement 03 - Totara Point group (consolidated, multi-entity, foreign subsidiary)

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

Headline expected results (answer key): group revenue $10,023,120, profit for the year $364,318, total assets $7,182,475, total equity $4,468,647 (NCI $145,963).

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
