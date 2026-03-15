import os
import markdown
import pdfkit
import subprocess
from jinja2 import Environment, FileSystemLoader

def generate_pdf(markdown_content: str, template_name: str, output_path: str) -> str:
    """
    Converts Markdown to styled PDF.

    For 'professional', renders Markdown directly to HTML with inline CSS
    (no Jinja template file) and converts to PDF. For other templates,
    continues to render via Jinja2 HTML templates.

    Args:
        markdown_content (str): The optimized resume content in Markdown.
        template_name (str): 'professional', 'modern', or 'attractive'.
        output_path (str): The file path where the PDF will be saved.

    Returns:
        str: The path to the generated PDF.
    """

    # For 'professional', use Pandoc + XeLaTeX to convert Markdown directly to PDF
    if template_name == 'professional':
        # Sanitize Markdown for LaTeX (strip emojis/surrogates that break xelatex)
        replacements = {
            '📧': 'Email',
            '📞': 'Phone',
            '🌐': 'Web',
        }
        clean_md = markdown_content
        for k, v in replacements.items():
            clean_md = clean_md.replace(k, v)
        # Drop any remaining non-ASCII chars to avoid font errors
        clean_md = clean_md.encode('ascii', errors='ignore').decode('ascii')

        # Write markdown to a temporary file
        md_temp = os.path.splitext(output_path)[0] + '.md'
        with open(md_temp, 'w', encoding='utf-8') as f:
            f.write(clean_md)

        # Locate Pandoc executable
        pandoc_candidates = [
            r'C:\Program Files\Pandoc\pandoc.exe',
            os.path.expandvars(r'C:\Users\%USERNAME%\AppData\Local\Pandoc\pandoc.exe'),
        ]
        pandoc_path = None
        for candidate in pandoc_candidates:
            if os.path.exists(candidate):
                pandoc_path = candidate
                break
        if not pandoc_path:
            raise Exception(
                "Pandoc not found. Install from https://pandoc.org/installing.html and ensure pandoc.exe is in 'C:\\Program Files\\Pandoc' or user AppData."
            )

        # Template path for professional LaTeX styling
        template_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'professional_pandoc.tex')
        if not os.path.exists(template_path):
            raise Exception(f"Pandoc LaTeX template missing at {template_path}.")

        # Ensure MikTeX binaries are on PATH for Pandoc call
        env = os.environ.copy()
        # Add MiKTeX bin directory to PATH
        miktex_bin = r'C:\Users\grand\AppData\Local\Programs\MiKTeX\miktex\bin\x64'
        env['PATH'] = miktex_bin + os.pathsep + env.get('PATH', '')

        # Build pandoc command (uses xelatex for Calibri font)
        cmd = [
            pandoc_path,
            md_temp,
            '-o', output_path,
            '--pdf-engine=xelatex',
            '--template', template_path,
            '--verbose',
            '--pdf-engine-opt=-interaction=nonstopmode',
            '--pdf-engine-opt=-file-line-error',
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True, env=env)
        except subprocess.CalledProcessError as e:
            err_out = (e.stdout or '') + '\n' + (e.stderr or '')
            log_path = os.path.splitext(output_path)[0] + '.log'
            log_snip = ''
            if os.path.exists(log_path):
                try:
                    with open(log_path, 'r', encoding='utf-8', errors='ignore') as lf:
                        log_content = lf.read()
                        log_snip = '\n--- xelatex log ---\n' + log_content[-4000:]
                except Exception:
                    pass
            raise Exception(
                f"Error generating PDF via Pandoc (exit {e.returncode}): {err_out.strip()}" + log_snip
            )
        finally:
            try:
                os.remove(md_temp)
            except Exception:
                pass
        return output_path
    
    # For 'modern', also use Pandoc + XeLaTeX with modern.tex template
    if template_name == 'modern':
        # Sanitize Markdown for LaTeX (strip emojis/surrogates that break xelatex)
        replacements = {
            '📧': 'Email',
            '📞': 'Phone',
            '🌐': 'Web',
        }
        clean_md = markdown_content
        for k, v in replacements.items():
            clean_md = clean_md.replace(k, v)
        # Drop any remaining non-ASCII chars to avoid font errors
        clean_md = clean_md.encode('ascii', errors='ignore').decode('ascii')

        # Write markdown to a temporary file
        md_temp = os.path.splitext(output_path)[0] + '.md'
        with open(md_temp, 'w', encoding='utf-8') as f:
            f.write(clean_md)

        # Locate Pandoc executable
        pandoc_candidates = [
            r'C:\Program Files\Pandoc\pandoc.exe',
            os.path.expandvars(r'C:\Users\%USERNAME%\AppData\Local\Pandoc\pandoc.exe'),
        ]
        pandoc_path = None
        for candidate in pandoc_candidates:
            if os.path.exists(candidate):
                pandoc_path = candidate
                break
        if not pandoc_path:
            raise Exception(
                "Pandoc not found. Install from https://pandoc.org/installing.html and ensure pandoc.exe is in 'C:\\Program Files\\Pandoc' or user AppData."
            )

        # Template path for modern LaTeX styling
        template_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'modern.tex')
        if not os.path.exists(template_path):
            raise Exception(f"Pandoc LaTeX template (modern.tex) missing at {template_path}.")

        # Ensure MikTeX binaries are on PATH for Pandoc call
        env = os.environ.copy()
        # Add MiKTeX bin directory to PATH
        miktex_bin = r'C:\Users\grand\AppData\Local\Programs\MiKTeX\miktex\bin\x64'
        env['PATH'] = miktex_bin + os.pathsep + env.get('PATH', '')

        # Build pandoc command (uses xelatex for custom fonts)
        cmd = [
            pandoc_path,
            md_temp,
            '-o', output_path,
            '--pdf-engine=xelatex',
            '--template', template_path,
            '--verbose',
            '--pdf-engine-opt=-interaction=nonstopmode',
            '--pdf-engine-opt=-file-line-error',
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True, env=env)
        except subprocess.CalledProcessError as e:
            err_out = (e.stdout or '') + '\n' + (e.stderr or '')
            log_path = os.path.splitext(output_path)[0] + '.log'
            log_snip = ''
            if os.path.exists(log_path):
                try:
                    with open(log_path, 'r', encoding='utf-8', errors='ignore') as lf:
                        log_content = lf.read()
                        log_snip = '\n--- xelatex log ---\n' + log_content[-4000:]
                except Exception:
                    pass
            raise Exception(
                f"Error generating PDF via Pandoc (exit {e.returncode}): {err_out.strip()}" + log_snip
            )
        finally:
            try:
                os.remove(md_temp)
            except Exception:
                pass
        return output_path
    
    # Otherwise (attractive), convert Markdown to HTML and use HTML templates + wkhtmltopdf
    html_content = markdown.markdown(markdown_content, extensions=['extra'])
    template_dir = os.path.join(os.path.dirname(__file__), '..', 'templates')
    env = Environment(loader=FileSystemLoader(template_dir))
    try:
        template = env.get_template(f"{template_name}.html")
    except Exception:
        print(f"Template '{template_name}' not found. Falling back to 'attractive'.")
        template = env.get_template("attractive.html")
        template_name = "attractive"
    rendered_html = template.render(resume_content=html_content)

    # Configure PDF Options
    options = {
        'page-size': 'Letter',
        'encoding': "UTF-8",
        'no-outline': None,
        'enable-local-file-access': None,
        'margin-top': '0.75in',
        'margin-right': '0.75in',
        'margin-bottom': '0.75in',
        'margin-left': '0.75in',
    }

    # Dynamic Adjustment for attractive template
    if template_name == 'attractive':
        options['margin-top'] = '0in'
        options['margin-left'] = '0.5in'
        options['margin-right'] = '0.5in'

    # Convert HTML to PDF
    wkhtmltopdf_path = r'C:\\Program Files\\wkhtmltopdf\\bin\\wkhtmltopdf.exe'

    # Verify the executable exists
    if not os.path.exists(wkhtmltopdf_path):
        raise Exception(
            f"wkhtmltopdf not found at {wkhtmltopdf_path}. Please install wkhtmltopdf from https://wkhtmltopdf.org/downloads.html"
        )

    config = pdfkit.configuration(wkhtmltopdf=wkhtmltopdf_path)

    try:
        pdfkit.from_string(rendered_html, output_path, options=options, configuration=config)
    except Exception as e:
        raise Exception(f"Error generating PDF: {str(e)}")

    return output_path