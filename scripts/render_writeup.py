"""Render reports/writeup.md to reports/writeup.pdf (markdown -> HTML -> headless Chrome).

Run:  uv run --with markdown python scripts/render_writeup.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = """
@page { size: A4; margin: 11mm 15mm; }
body { font-family: Georgia, serif; font-size: 9.9pt; line-height: 1.32; color: #111; }
h1 { font-size: 16pt; margin: 0 0 2pt; }
h2 { font-size: 10.5pt; margin: 5pt 0 2pt; font-family: Helvetica, Arial, sans-serif; }
p { margin: 3pt 0; }
ul { margin: 2pt 0; padding-left: 14pt; }
li { margin: 1pt 0; }
img { width: 100%; display: block; margin: 3pt auto 0; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0; font-size: 9.4pt; }
th, td { border-bottom: 0.5pt solid #999; padding: 1.5pt 5pt; text-align: left; }
th:first-child { width: 32%; }
th { border-bottom: 1pt solid #111; font-family: Helvetica, Arial, sans-serif; }
.refs { font-size: 7.8pt; color: #333; margin-top: 5pt; }
"""


def main() -> None:
    src = ROOT / "reports" / "writeup.md"
    body = markdown.markdown(src.read_text(), extensions=["tables", "md_in_html"])
    html = ROOT / "reports" / "writeup.html"
    html.write_text(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>{body}")
    pdf = ROOT / "reports" / "writeup.pdf"
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)
    print(f"saved {pdf.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
