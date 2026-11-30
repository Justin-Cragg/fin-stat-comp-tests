# Engagement 00: Basic smoke test (Tui Street Bakery Limited)

**Client:** Tui Street Bakery Limited (fictitious), Nelson, New Zealand. Retail and wholesale bakery.
**Period:** year ended 31 March 2026 (FY2026), recurring client
**Firm:** Harbourline Chartered Accountants Limited (fictitious). Partner Aroha Whitfield; senior Sam Patel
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

* Unadjusted PBT 42,317.50; expected PBT **23,333.50**; tax **6,939.38**; NPAT **16,394.12**
* Total assets **140,106.45**; net assets **42,152.07**; cash **43,330.45** (up 4,806.00)

## Regenerating

All figures come from `99_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT/generator/model.py`. Run `python gen_all.py` in that folder (set `E00_ROOT` to write elsewhere). The harness manifest is `generator/E00.yaml` (copied to the harness `engagements/` folder).
