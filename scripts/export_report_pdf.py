#!/usr/bin/env python3
"""Export the final Markdown report to styled HTML and PDF.

This intentionally avoids a full LaTeX toolchain so the Chinese report can be
rendered in a lightweight project-local Python environment.
"""

from __future__ import annotations

import argparse
import html
from pathlib import Path
from urllib.parse import quote

import markdown
from pypdf import PdfReader
from weasyprint import HTML


ROOT = Path(__file__).resolve().parents[1]


def file_uri(path: Path) -> str:
    return "file://" + quote(str(path.resolve()))


def first_existing(paths: list[Path]) -> Path | None:
    for path in paths:
        if path.exists():
            return path
    return None


def font_face_css() -> str:
    regular = first_existing(
        [
            Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
            Path("/mnt/c/Windows/Fonts/Noto Sans SC.ttf"),
            Path("/mnt/c/Windows/Fonts/NotoSansSC-VF.ttf"),
            Path("/mnt/c/Windows/Fonts/msyh.ttc"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        ]
    )
    bold = first_existing(
        [
            Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
            Path("/mnt/c/Windows/Fonts/NotoSansSC-Medium.otf"),
            Path("/mnt/c/Windows/Fonts/msyhbd.ttc"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        ]
    )

    if regular is None:
        return ""

    css = [
        "@font-face {",
        "  font-family: 'ReportCJK';",
        f"  src: url('{file_uri(regular)}');",
        "  font-weight: 400;",
        "}",
    ]
    if bold is not None:
        css.extend(
            [
                "@font-face {",
                "  font-family: 'ReportCJK';",
                f"  src: url('{file_uri(bold)}');",
                "  font-weight: 700;",
                "}",
            ]
        )
    return "\n".join(css)


def build_css() -> str:
    return f"""
{font_face_css()}
@page {{
  size: A4;
  margin: 15mm 14mm 17mm 14mm;
  @bottom-center {{
    content: counter(page);
    font-size: 9pt;
    color: #666;
  }}
}}
body {{
  font-family: 'ReportCJK', 'Noto Sans SC', 'Microsoft YaHei', 'DejaVu Sans', sans-serif;
  color: #1f2933;
  font-size: 10.5pt;
  line-height: 1.58;
  overflow-wrap: anywhere;
}}
h1 {{
  font-size: 21pt;
  line-height: 1.2;
  margin: 0 0 0.7em;
  text-align: center;
  color: #162331;
  padding-bottom: 0.28em;
  border-bottom: 2px solid #7b8794;
}}
h2 {{
  font-size: 15pt;
  margin: 1.15em 0 0.45em;
  border-bottom: 1px solid #d7dde4;
  padding-bottom: 0.15em;
}}
h3 {{
  font-size: 12.5pt;
  margin: 1em 0 0.35em;
}}
p {{
  margin: 0.45em 0;
}}
blockquote {{
  margin: 0.7em 0;
  padding: 0.45em 0.8em;
  border-left: 3px solid #7b8794;
  background: #f7f9fb;
  color: #384452;
}}
table {{
  width: 100%;
  border-collapse: collapse;
  margin: 0.85em 0;
  font-size: 8.7pt;
  page-break-inside: avoid;
}}
th, td {{
  border: 1px solid #cad2dc;
  padding: 0.28em 0.38em;
  vertical-align: top;
  overflow-wrap: anywhere;
}}
th {{
  background: #eef2f6;
  font-weight: 700;
}}
tr:nth-child(even) td {{
  background: #fafbfc;
}}
code {{
  font-family: 'DejaVu Sans Mono', monospace;
  font-size: 0.92em;
  background: #f2f4f7;
  padding: 0.05em 0.22em;
  border-radius: 3px;
}}
pre {{
  white-space: pre-wrap;
  background: #f2f4f7;
  border: 1px solid #d7dde4;
  padding: 0.6em;
  border-radius: 4px;
}}
img {{
  display: block;
  max-width: 92%;
  max-height: 105mm;
  margin: 0.65em auto 0.35em;
  page-break-inside: avoid;
}}
a {{
  color: #1f5f99;
  text-decoration: none;
}}
ul, ol {{
  margin-top: 0.35em;
  margin-bottom: 0.55em;
}}
li {{
  margin: 0.15em 0;
}}
hr {{
  border: none;
  border-top: 1px solid #d7dde4;
  margin: 1em 0;
}}
"""


def convert_markdown(md_path: Path) -> str:
    text = md_path.read_text(encoding="utf-8")
    body = markdown.markdown(
        text,
        extensions=[
            "extra",
            "tables",
            "fenced_code",
            "sane_lists",
            "toc",
        ],
        output_format="html5",
    )
    title = "复杂背景下无人机小目标检测与跟踪报告"
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>{html.escape(title)}</title>
  <style>{build_css()}</style>
</head>
<body>
{body}
</body>
</html>
"""


def export_report(md_path: Path, html_path: Path, pdf_path: Path) -> None:
    html_text = convert_markdown(md_path)
    html_path.write_text(html_text, encoding="utf-8")
    HTML(string=html_text, base_url=str(md_path.parent.resolve())).write_pdf(pdf_path)

    reader = PdfReader(str(pdf_path))
    pages = len(reader.pages)
    if pages < 1:
        raise RuntimeError(f"PDF has no pages: {pdf_path}")
    if pdf_path.stat().st_size < 50_000:
        raise RuntimeError(f"PDF seems too small: {pdf_path} ({pdf_path.stat().st_size} bytes)")

    print(f"HTML: {html_path}")
    print(f"PDF: {pdf_path}")
    print(f"Pages: {pages}")
    print(f"Size: {pdf_path.stat().st_size} bytes")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "paper" / "REPORT_FINAL.md")
    parser.add_argument("--html", type=Path, default=ROOT / "paper" / "REPORT_FINAL.html")
    parser.add_argument("--pdf", type=Path, default=ROOT / "paper" / "REPORT_FINAL.pdf")
    args = parser.parse_args()

    md_path = args.input.resolve()
    html_path = args.html.resolve()
    pdf_path = args.pdf.resolve()
    html_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    export_report(md_path, html_path, pdf_path)


if __name__ == "__main__":
    main()
