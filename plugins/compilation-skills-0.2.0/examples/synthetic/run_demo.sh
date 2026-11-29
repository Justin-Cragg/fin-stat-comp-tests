#!/usr/bin/env bash
# End-to-end demo on synthetic data. Usage: run_demo.sh <work folder>
# Walks the whole engagement: rejected TB, missing entity, revised schedules, PY roll journal,
# eliminations, a client late journal and a firm correcting journal, with a new version each time.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
WORK="${1:-/tmp/kowhai-demo}"
C="$WORK/client"
E="$WORK/Kowhai Joinery Group FY2026"
comp() { python3 "$ROOT/engine/comp.py" "$@"; }
quiet() { comp "$@" > /dev/null; }

rm -rf "$WORK"; mkdir -p "$WORK"
python3 "$HERE/make_kowhai.py" "$C" > /dev/null

echo "== 1. Setup from prior year"
quiet --who "Alex Preparer" init "$E" --client "Kōwhai Joinery Group" --balance-date 2026-03-31 \
  --framework special-purpose --entities "KJL=Kōwhai Joinery Ltd;KJI=Kōwhai Installations Ltd" --parent KJL --materiality 50000
quiet --who "Alex Preparer" py-load "$E" "$C/py_figures.csv"
quiet --who "agent:client-request-list" requests "$E" build

echo "== 2. First TB arrives and doesn't balance"
comp --who "agent:document-intake" intake "$E" "$C/KJL_TB_31Mar2026_v1.xlsx" --family "Kōwhai Joinery Ltd TB" --type tb --entity KJL --received 2026-08-12 | grep -E '"warnings"|does not balance' || true
quiet --who "Alex Preparer" doc-status "$E" D001 v1 rejected --reason "Out of balance by 1,240. Client queried."
quiet --who "agent:document-intake" intake "$E" "$C/KJL_TB_31Mar2026_v2.xlsx" --family "Kōwhai Joinery Ltd TB" --type tb --entity KJL --received 2026-08-19

echo "== 3. Map accounts and check the TB"
quiet --who "agent:tb-cleanse" map-suggest "$E" --apply
quiet --who "Alex Preparer" map-set "$E" 1150 bs.ar --name "Intercompany receivable - KJI" --note-line "Intercompany receivable"
quiet --who "Alex Preparer" map-set "$E" 2150 bs.ap --name "Intercompany payable - KJL" --note-line "Intercompany payable"
quiet --who "Alex Preparer" map-set "$E" 6300 pl.other_exp --name "Subcontractors"
quiet --who "Alex Preparer" map-set "$E" 6400 pl.other_exp --name "Rent"
quiet --who "Alex Preparer" map-set "$E" 6500 pl.other_exp --name "Other operating expenses"
quiet --who "Alex Preparer" map-set "$E" 5000 pl.cos --name "Cost of sales - materials"
quiet --who "Alex Preparer" map-set "$E" 1200 bs.inventory --name "Inventory"
quiet --who "Alex Preparer" map-set "$E" 3100 bs.re --name "Retained earnings" --cf-role re_opening
quiet --who "Alex Preparer" map-set "$E" 3200 bs.re --name "Dividends paid" --cf-role dividends
quiet --who "Alex Preparer" map-set "$E" 2500 bs.borrowings_nc --name "ANZ term loan"
comp --who "agent:tb-cleanse" tb-check "$E" | python3 -c "import json,sys; d=json.load(sys.stdin); print('   queries:'); [print('   -', q) for q in d['queries']]; print('   unmapped:', [u['account']+' '+u['name'] for u in d['unmapped']])"

echo "== 4. PY roll: last year's depreciation adjustment was never posted by the client, so propose and approve AJE-01"
quiet --who "agent:py-roll" journal "$E" add --type correcting --reason "Post FY2025 depreciation adjustment not posted by client" \
  --evidence "FY2025 signed statements, PPE note" --line "KJL:3100:4200" --line "KJL:1510:-4200:Prior year depreciation adjustment"
quiet --who "Sam Reviewer" journal "$E" approve --id AJE-01

echo "== 5. Schedules arrive (debtors ATB v1 is from the wrong date, FA register v1 is missing an addition)"
quiet intake "$E" "$C/KJL_Debtors_ATB_28Mar2026.xlsx" --family "Kōwhai Joinery Ltd debtors ATB" --type schedule --schedule-type debtors_atb --entity KJL --period-end 2026-03-28 --received 2026-08-19
quiet intake "$E" "$C/KJL_Fixed_Asset_Register_v1.xlsx" --family "Kōwhai Joinery Ltd fixed asset register" --type schedule --schedule-type fixed_asset_register --entity KJL --received 2026-08-19
quiet intake "$E" "$C/KJL_Creditors_ATB_31Mar2026.xlsx" --family "Kōwhai Joinery Ltd creditors ATB" --type schedule --schedule-type creditors_atb --entity KJL --received 2026-08-19
quiet intake "$E" "$C/Bank_balances_KJL.csv" --family "Kōwhai Joinery Ltd bank balances" --type schedule --schedule-type bank_balances --entity KJL --received 2026-08-22

echo "== 6. Run v1 with what we have (KJI TB still missing)"
comp --who "agent:run" run "$E" --label "partial draft" | python3 -c "import json,sys; d=json.load(sys.stdin); print('  ', d['run'], d['checks'])"

echo "== 7. The rest arrives: KJI TB, revised schedules, KJI schedules, loan and contingency confirmations"
quiet intake "$E" "$C/KJL_Debtors_ATB_31Mar2026.xlsx" --family "Kōwhai Joinery Ltd debtors ATB" --type schedule --schedule-type debtors_atb --entity KJL --received 2026-08-26
quiet doc-status "$E" D002 v1 rejected --reason "Dated 28 March, 8,400 short of TB. Replaced by v2."
quiet intake "$E" "$C/KJL_Fixed_Asset_Register_v2.xlsx" --family "Kōwhai Joinery Ltd fixed asset register" --type schedule --schedule-type fixed_asset_register --entity KJL --received 2026-09-02
quiet intake "$E" "$C/KJI_TB_31Mar2026.csv" --family "Kōwhai Installations Ltd TB" --type tb --entity KJI --received 2026-09-03
quiet --who "agent:tb-cleanse" map-suggest "$E" --apply
quiet intake "$E" "$C/KJI_Debtors_ATB_31Mar2026.xlsx" --family "Kōwhai Installations Ltd debtors ATB" --type schedule --schedule-type debtors_atb --entity KJI --received 2026-09-03
quiet intake "$E" "$C/KJI_Creditors_ATB_31Mar2026.xlsx" --family "Kōwhai Installations Ltd creditors ATB" --type schedule --schedule-type creditors_atb --entity KJI --received 2026-09-03
quiet intake "$E" "$C/KJI_Fixed_Asset_Register.xlsx" --family "Kōwhai Installations Ltd fixed asset register" --type schedule --schedule-type fixed_asset_register --entity KJI --received 2026-09-03
quiet intake "$E" "$C/Bank_balances_KJI.csv" --family "Kōwhai Installations Ltd bank balances" --type schedule --schedule-type bank_balances --entity KJI --received 2026-09-03
quiet intake "$E" "$C/ANZ_loan_confirmation.csv" --family "ANZ loan confirmation" --type schedule --schedule-type loan_schedule --entity KJL --received 2026-09-04
quiet intake "$E" "$C/Contingencies_nil_confirmation.txt" --family "Directors' contingencies confirmation" --type evidence --schedule-type contingencies_confirmation --entity KJL --received 2026-08-20

echo "== 8. Consolidation: eliminate intercompany"
quiet --who "agent:consolidation" journal "$E" add --type elimination --reason "Eliminate intercompany installation charges" --evidence "Intercompany accounts in D001 and D006" \
  --line "KJI:4000:26000:Installation income" --line "KJL:6300:-26000:Subcontractors"
quiet --who "agent:consolidation" journal "$E" add --type elimination --reason "Eliminate intercompany balance" --evidence "Intercompany accounts in D001 and D006" \
  --line "KJI:2150:26000" --line "KJL:1150:-26000"
quiet --who "Sam Reviewer" journal "$E" approve --id EJ-01
quiet --who "Sam Reviewer" journal "$E" approve --id EJ-02
comp --who "agent:run" run "$E" --label "draft" | python3 -c "import json,sys; d=json.load(sys.stdin); print('  ', d['run'], d['checks'], 'moved:', d['moved']); [print('   fail:', f) for f in d['failing']]"

echo "== 9. Client posts a late journal"
quiet intake "$E" "$C/Late_journal_email.txt" --family "Client late journal: staff bonus" --type journal --entity KJL --received 2026-10-14
LJ=$(comp docs "$E" | python3 -c "import json,sys; print([d['doc_id'] for d in json.load(sys.stdin) if d['family'].startswith('Client late')][0])")
quiet --who "Alex Preparer" journal "$E" add --type client_late --reason "Year-end staff bonus not accrued" --evidence "$LJ" --line "KJL:6100:24000" --line "KJL:2100:-24000"
quiet --who "Sam Reviewer" journal "$E" approve --id CJ-01
comp --who "agent:run" run "$E" --label "late journal" | python3 -c "import json,sys; d=json.load(sys.stdin); print('  ', d['run'], d['checks'], 'moved:', d['moved'])"

echo "== 10. Reviewer spots an error: firm correcting journal"
quiet intake "$E" "$C/Insurance_invoice.txt" --family "Vero insurance invoice" --type evidence --entity KJL --received 2026-10-16
INV=$(comp docs "$E" | python3 -c "import json,sys; print([d['doc_id'] for d in json.load(sys.stdin) if d['family'].startswith('Vero')][0])")
quiet --who "Alex Preparer" journal "$E" add --type correcting --reason "Insurance for April to June 2026 expensed in error" --evidence "$INV" --line "KJL:1300:12600" --line "KJL:6500:-12600"
quiet --who "Sam Reviewer" journal "$E" approve --id AJE-02
quiet --who "Sam Reviewer" explain "$E" proof.placeholders "Template wording to be completed at final review"
comp --who "agent:run" run "$E" --label "firm adjustments" | python3 -c "import json,sys; d=json.load(sys.stdin); print('  ', d['run'], d['checks'], 'moved:', d['moved']); print('   review page:', d['review_page']); print('   change report:', d['change_report'])"
comp --who "agent:journals" journal "$E" report | python3 -c "import json,sys; print('   client journal report:', json.load(sys.stdin)['report'])"
echo "Done: $E"
