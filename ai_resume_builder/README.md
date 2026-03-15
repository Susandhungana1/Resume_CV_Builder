# AI Resume & CV Builder

## PDF Generation
For `modern` and `attractive` styles, the app uses `wkhtmltopdf` via `pdfkit` to convert HTML templates to PDF. Ensure `wkhtmltopdf` is installed at C:\\Program Files\\wkhtmltopdf\\bin\\wkhtmltopdf.exe.

For the `professional` style, the app converts Markdown directly to PDF using Pandoc + XeLaTeX. This avoids HTML templates entirely and styles the Markdown using a LaTeX template.

### Professional (Markdown → Pandoc/XeLaTeX → PDF)
- Install Pandoc: https://pandoc.org/installing.html
- Install a LaTeX distribution with XeLaTeX (recommended: MiKTeX on Windows): https://miktex.org/download
- Ensure pandoc.exe exists at C:\\Program Files\\Pandoc\\pandoc.exe (or in your user AppData path).
- The LaTeX template is at backend/templates/professional_pandoc.tex. It uses the Calibri font; on Windows this font is available by default.

If Pandoc or XeLaTeX are not installed, professional PDF generation will fail with an informative error.

## Running the App
1. Install dependencies: `pip install -r requirements.txt`
2. Start the UI: `streamlit run frontend/streamlit_app.py`

### Notes
- wkhtmltopdf must be installed for HTML-to-PDF conversion.
- Pandoc and XeLaTeX (MiKTeX) must be installed for professional Markdown-to-PDF conversion.
