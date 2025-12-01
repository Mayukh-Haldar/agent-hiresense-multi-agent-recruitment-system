import pdfkit
import markdown
import os
from datetime import datetime


def export_report_to_pdf(markdown_text: str, output_dir="reports"):
    os.makedirs(output_dir, exist_ok=True)
    html = markdown.markdown(markdown_text, extensions=[
                             'fenced_code', 'tables'])

    # Simple styling to make it look better
    styled_html = f"""
    <html>
        <head>
            <style>
                body {{ font-family: sans-serif; line-height: 1.6; }}
                h1, h2, h3 {{ border-bottom: 1px solid #ddd; padding-bottom: 5px; }}
                code {{ background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px; }}
                pre {{ background-color: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }}
            </style>
        </head>
        <body>{html}</body>
    </html>
    """

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_path = os.path.join(output_dir, f"recruiter_report_{timestamp}.pdf")
    try:
        pdfkit.from_string(styled_html, pdf_path)
        return pdf_path
    except OSError as e:
        print(f"❌ Error generating PDF: {e}")
        print("Ensure 'wkhtmltopdf' is installed and in your system's PATH.")
        return None
