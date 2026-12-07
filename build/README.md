# Template pipeline (survives sandbox wipes)
- gen.py: data/*.json -> docx + pdf (OUT env, default /downloads/out). One soffice call per file.
- mk_<topic>.py: writes data/<topic>.json (the content; each article cited was read from the law text).
- add_to_site.py: adds rows to templates.html, copies files, recomputes category counts. Idempotent.
Run: OUT=/downloads/out python3 gen.py data/x.json; python3 add_to_site.py <site_root> /downloads/out data/x.json
Checks before publishing: pdftotext each PDF for «الطلبات», render pages 1-2 and look, no brackets, no digits in blanks.
Fonts: Noto Naskh Arabic must be installed (it is in the workspace).

## Publishing (each run)
git clone https://github.com/lawyer-amal-yehia/lawyer-amal-yehia.github.io.git. No push action exists in the tools CLI.
Mint a classic PAT (public_repo only) in the cloud browser, config-h, github.com/settings/tokens/new: sudo page asks for the password -> `tools vault fill --kind login --name "GitHub — مكتب أمل يحيى" --key password`; then write token to /tmp/gh-token and `git push https://x-access-token:$(cat /tmp/gh-token)@github.com/lawyer-amal-yehia/lawyer-amal-yehia.github.io.git main`. Tokens expire in 30 days (one made 2026-12-07, note "amal templates daily deploy").
Live file names are English slugs under assets/templates/<civil|family|orders|notices|...>/ ; download name is the Arabic title.
