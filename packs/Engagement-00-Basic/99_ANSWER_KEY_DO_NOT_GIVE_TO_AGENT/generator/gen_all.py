"""Rebuild the whole Engagement 00 pack: python gen_all.py (E00_ROOT overrides the output folder)."""
import gen_files, gen_emails, gen_key

for f in ("xero_tb", "py_workpapers", "aged_ar", "aged_ap", "stocktake", "leave_report", "april_payments",
          "py_fs_pdf", "bank_statement_pdf", "loan_statement_pdf", "gst_return_pdf", "oven_invoice_pdf", "engagement_letter"):
    getattr(gen_files, f)()
gen_emails.make()
for f in ("key_xlsx", "answer_key", "rubric", "brief", "readme", "manifest"):
    getattr(gen_key, f)()
print("Engagement 00 rebuilt")
