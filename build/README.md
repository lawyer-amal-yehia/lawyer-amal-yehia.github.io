# Template pipeline (survives sandbox wipes)
- gen.py: data/*.json -> docx + pdf (OUT env, default /downloads/out). One soffice call per file.
- mk_<topic>.py: writes data/<topic>.json (the content; each article cited was read from the law text).
- add_to_site.py: adds rows to templates.html, copies files, recomputes category counts. Idempotent.
Run: OUT=/downloads/out python3 gen.py data/x.json; python3 add_to_site.py <site_root> /downloads/out data/x.json
Checks before publishing: pdftotext each PDF for «الطلبات», render pages 1-2 and look, no brackets, no digits in blanks.
Fonts: Noto Naskh Arabic must be installed (it is in the workspace).
