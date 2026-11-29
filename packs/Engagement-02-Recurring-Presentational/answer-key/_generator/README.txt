Regenerate everything:  for g in gen_client gen_wp gen_fs gen_docs gen_emails gen_readme; do python3 $g.py <output_dir>; done
model.py is the single source of truth for every figure. Requires openpyxl, python-docx, reportlab.
