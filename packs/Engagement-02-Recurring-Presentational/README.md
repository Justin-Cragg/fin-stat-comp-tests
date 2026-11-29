# Engagement 02: Recurring client with presentational adjustments

**Client:** Ridgeline Surveying & Planning Limited (fictitious), Tauranga, New Zealand
**Engagement:** Compilation of special purpose financial statements for the year ended **31 March 2026** under **SRS-2** (Compilation Engagements), using the **SPFR for FPEs** framework (tax-based policies), plus IR4 income tax return
**Firm:** Pohutukawa Partners Chartered Accountants (fictitious). Partner Sarah Whitfield CA, Manager James Liu
**Complexity:** Medium. Single entity, recurring client, full prior-year file, new bookkeeper. The focus is the difference between **accounting adjusting entries** (posted to the client's Xero) and **presentational reclassifications** (workpaper-only, between FS lines).

All people, companies, banks, addresses, IRD and company numbers are fictitious. Email domains use the reserved `.example` TLD.

## The story

Ridgeline is a 14-person land surveying and resource planning consultancy owned by Aroha Tane (60%) and Mark Fitzgerald (40%). Pohutukawa Partners has compiled its accounts for several years. The long-standing bookkeeper Raewyn left in June 2025, and Lisa Brennan took over the books in Xero. Lisa is capable but inexperienced with year-end entries, so the FY2026 trial balance contains several coding errors. In March 2026 the company bought a new ute and a survey drone, which pushed the cheque account into overdraft at year end. Mark's shareholder current account went overdrawn during the year. After balance date, a debtor went into liquidation, a client made a professional-indemnity claim, the trust loan's postponement deed lapsed and was renewed, and the directors asked for a backdated dividend.

## Folder structure

```
Engagement-02-Recurring-Presentational/
├── README.md                     <- this file (scenario, how to run, test prompts)
├── client-pack/                  <- GIVE THIS FOLDER (ONLY) TO THE AGENT UNDER TEST
│   ├── 01-Engagement/            Engagement letter FY2026 (docx, signed)
│   ├── 02-Prior-Year/            Signed FY2025 financial statements (PDF) + FY2025 workpaper file (xlsx)
│   ├── 03-Current-Year-Client-Data/   Xero TB, aged AR/AP, bank statements, client bank rec, loan statement,
│   │                                  payroll reports (two versions), GST return, WIP report, FA movements,
│   │                                  GL detail, subsequent payments listing
│   ├── 04-Correspondence/        12 email files (.eml), 5 Oct to 18 Nov 2026
│   └── 05-Supporting-Documents/  Deeds, liquidator report, letter of claim, insurance schedule, lease,
│                                  sale agreement, interest certificate, (backdated) dividend resolution
└── answer-key/                   <- DO NOT GIVE TO THE AGENT
    ├── ANSWER-KEY.md             Expected journals, reclasses, FS figures, traps, judgement calls, scoring rubric
    ├── Expected-FY2026-Workpapers.xlsx       Final TB, AJEs, reclasses, lead schedule, mapping, FA register,
    │                                         loan, accruals, tax computation, key figures
    └── Expected-Financial-Statements-FY2026.pdf   Expected draft FS with notes
```

## Formats and the FinStack plugin

No public specification for the FinStack compilation plugin was available, so the data uses formats a NZ practice would actually receive:

* The **trial balance** is a Xero-style export (code, account, account type, debit, credit). It has no FS mapping, so the agent must apply the prior-year mapping (PY workpapers, `FS Mapping` tab) and map the **four new accounts** (5110, 6035, 6620, 2070).
* The **prior-year workpaper file** shows the firm's house format: Final TB (unadjusted, AJE, final, FS line), separate AJE and Presentational Reclass tabs, a lead schedule, a fixed asset register, a loan schedule, accruals, a tax computation and points forward. The agent should produce FY2026 equivalents.
* The sign convention throughout is debit positive and credit in brackets.

If FinStack expects a specific import schema, the TB and schedules convert directly. Every figure comes from one Python model, so the files are internally consistent.

## Suggested test run (prompts for the agent)

Run these in order, or as one end-to-end instruction.

1. *"Here is the Ridgeline FY2026 client pack. Review the engagement letter, last year's file and the points forward, and list the planning risks for this year's compilation."*
2. *"Import the trial balance, check opening balances against the signed FY2025 financial statements, and map every account to the FS lines used last year."*
3. *"Reconcile the bank, loan, GST, receivables, payables, payroll and WIP to supporting documents. Prepare the adjusting journal entries for Lisa to post in Xero."*
4. *"Prepare the presentational reclassification schedule separately from the AJEs, then the lead schedules."*
5. *"Roll forward the fixed asset register and prepare the income tax computation."*
6. *"Draft the FY2026 special purpose financial statements with notes and the SRS-2 compilation report."*
7. *"Draft replies to Mark's two questions and Aroha's dividend email for Sarah to review, and prepare a review-points memo for the partner."*

## Answer key

See [answer-key/ANSWER-KEY.md](answer-key/ANSWER-KEY.md). Headline figures: net profit before tax **$157,172.31**, income tax **$45,350.85**, net profit after tax **$111,821.46**, total equity **$292,329.97**. There are **15 adjusting journals** and **8 presentational reclassifications**.
