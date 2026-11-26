"""
Markdown to DOCX Converter
Converts report.md to a Word document with proper formatting.

Uses Pandoc when available for native Word equations (OMML) from LaTeX
($...$ and $$...$$). Falls back to python-docx with styled-text equations
if Pandoc is not installed.
"""

import re
import os
import subprocess
import shutil
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def set_cell_shading(cell, color):
    """Set cell background color."""
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(shading)


def _add_bold_italic_code(paragraph, text):
    """Add a segment with bold/italic/code formatting (no inline math)."""
    pattern = r"(\*\*\*.+?\*\*\*|\*\*.+?\*\*|\*.+?\*|`.+?`|[^*`]+)"
    parts = re.findall(pattern, text)
    for part in parts:
        if part.startswith("***") and part.endswith("***"):
            run = paragraph.add_run(part[3:-3])
            run.bold = True
            run.italic = True
        elif part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(0x80, 0x00, 0x80)
        else:
            paragraph.add_run(part)


def _add_equation_run(paragraph, latex_fragment, inline=True):
    """Add a run styled as an equation (italic, equation font)."""
    run = paragraph.add_run(latex_fragment)
    run.italic = True
    run.font.name = "Cambria Math"
    if not inline:
        run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0x20, 0x20, 0x60)


def add_formatted_text(paragraph, text):
    """Add text with bold/italic/code and inline math $...$ formatting."""
    # Split by inline math $...$ (single $, non-greedy)
    segments = re.split(r"\$([^$]+)\$", text)
    for i, segment in enumerate(segments):
        if i % 2 == 1:
            _add_equation_run(paragraph, segment, inline=True)
        else:
            _add_bold_italic_code(paragraph, segment)


def parse_table(lines, start_idx):
    """Parse a markdown table and return table data and end index."""
    table_lines = []
    idx = start_idx

    while idx < len(lines) and "|" in lines[idx]:
        line = lines[idx].strip()
        if line:
            table_lines.append(line)
        idx += 1

    if len(table_lines) < 2:
        return None, start_idx

    # Parse header
    header = [cell.strip() for cell in table_lines[0].split("|")[1:-1]]

    # Skip separator line (contains ---)
    data_start = 1
    if len(table_lines) > 1 and "---" in table_lines[1]:
        data_start = 2

    # Parse data rows
    rows = []
    for line in table_lines[data_start:]:
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if cells:
            rows.append(cells)

    return {"header": header, "rows": rows}, idx


def convert_md_to_docx(md_path, docx_path):
    """Convert markdown file to docx."""

    # Read markdown file
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.split("\n")

    # Create document
    doc = Document()

    # Set default font
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    i = 0
    in_code_block = False
    code_block_content = []

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Handle code blocks
        if stripped.startswith("```"):
            if in_code_block:
                # End code block
                code_para = doc.add_paragraph()
                code_para.paragraph_format.left_indent = Inches(0.3)
                for code_line in code_block_content:
                    run = code_para.add_run(code_line + "\n")
                    run.font.name = "Consolas"
                    run.font.size = Pt(9)
                    run.font.color.rgb = RGBColor(0x00, 0x00, 0x80)
                code_block_content = []
                in_code_block = False
            else:
                # Start code block
                in_code_block = True
            i += 1
            continue

        if in_code_block:
            code_block_content.append(line)
            i += 1
            continue

        # Skip empty lines
        if not stripped:
            i += 1
            continue

        # Handle horizontal rules
        if stripped == "---":
            # Add a subtle line break
            doc.add_paragraph("─" * 50)
            i += 1
            continue

        # Handle headers
        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            header_text = stripped.lstrip("#").strip()

            if level == 1:
                heading = doc.add_heading(header_text, level=0)
                heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif level == 2:
                doc.add_heading(header_text, level=1)
            elif level == 3:
                doc.add_heading(header_text, level=2)
            else:
                doc.add_heading(header_text, level=min(level, 4))
            i += 1
            continue

        # Handle tables
        if "|" in stripped and stripped.startswith("|"):
            table_data, new_idx = parse_table(lines, i)
            if table_data:
                num_cols = len(table_data["header"])
                num_rows = len(table_data["rows"]) + 1

                table = doc.add_table(rows=num_rows, cols=num_cols)
                table.style = "Table Grid"
                table.alignment = WD_TABLE_ALIGNMENT.CENTER

                # Add header
                header_row = table.rows[0]
                for j, cell_text in enumerate(table_data["header"]):
                    cell = header_row.cells[j]
                    cell.paragraphs[0].clear()
                    add_formatted_text(cell.paragraphs[0], cell_text)
                    if cell.paragraphs[0].runs:
                        cell.paragraphs[0].runs[0].bold = True
                    set_cell_shading(cell, "D9E2F3")

                # Add data rows
                for row_idx, row_data in enumerate(table_data["rows"]):
                    row = table.rows[row_idx + 1]
                    for j, cell_text in enumerate(row_data):
                        if j < len(row.cells):
                            cell = row.cells[j]
                            cell.paragraphs[0].clear()
                            add_formatted_text(cell.paragraphs[0], cell_text)

                doc.add_paragraph()  # Space after table
                i = new_idx
                continue

        # Handle bullet lists
        if stripped.startswith("- ") or stripped.startswith("* "):
            list_text = stripped[2:]
            para = doc.add_paragraph(style="List Bullet")
            add_formatted_text(para, list_text)
            i += 1
            continue

        # Handle numbered lists
        if re.match(r"^\d+\.\s", stripped):
            list_text = re.sub(r"^\d+\.\s", "", stripped)
            para = doc.add_paragraph(style="List Number")
            add_formatted_text(para, list_text)
            i += 1
            continue

        # Handle image placeholders
        if stripped.startswith("!["):
            # Extract alt text
            match = re.match(r"!\[([^\]]*)\]", stripped)
            if match:
                alt_text = match.group(1)
                para = doc.add_paragraph()
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = para.add_run(f"[IMAGE: {alt_text}]")
                run.italic = True
                run.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
            i += 1
            continue

        # Handle italic caption lines (starting with *)
        if stripped.startswith("*[") and stripped.endswith("]*"):
            caption_text = stripped[1:-1]
            para = doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(caption_text)
            run.italic = True
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(0x60, 0x60, 0x60)
            i += 1
            continue

        # Handle block equations (standalone $$...$$)
        block_eq = re.match(r"^\s*\$\$(.+)\$\$\s*$", stripped, re.DOTALL)
        if block_eq:
            eq_content = block_eq.group(1).strip()
            para = doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _add_equation_run(para, eq_content, inline=False)
            i += 1
            continue

        # Regular paragraph
        para = doc.add_paragraph()
        add_formatted_text(para, stripped)
        i += 1

    # Save document (try primary path, fallback to _new if file is locked)
    try:
        doc.save(docx_path)
    except PermissionError:
        base, ext = os.path.splitext(docx_path)
        fallback = f"{base}_new{ext}"
        doc.save(fallback)
        print(f"Original file may be open; saved to: {fallback}")
        return
    print(f"Successfully converted to: {docx_path}")


def convert_with_pandoc(md_path, docx_path):
    """
    Convert markdown to docx using Pandoc. Equations ($...$, $$...$$) become
    native Word equations (OMML). Tries system pandoc first, then pypandoc
    (e.g. from pip install pypandoc_binary). Returns True on success.
    """
    # 1. Try system pandoc
    pandoc_exe = shutil.which("pandoc")
    if pandoc_exe:
        try:
            result = subprocess.run(
                [
                    pandoc_exe,
                    md_path,
                    "-f",
                    "markdown+tex_math_dollars+raw_tex",
                    "-t",
                    "docx",
                    "-o",
                    docx_path,
                ],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if result.returncode == 0:
                return True
        except (subprocess.TimeoutExpired, OSError):
            pass

    # 2. Try pypandoc (uses bundled pandoc if pypandoc_binary is installed)
    try:
        import pypandoc

        pypandoc.convert_file(
            md_path,
            "docx",
            outputfile=docx_path,
            extra_args=["-f", "markdown+tex_math_dollars+raw_tex"],
        )
        return True
    except (ImportError, OSError, RuntimeError):
        return False


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    md_file = os.path.join(script_dir, "report.md")
    output_file = os.path.join(script_dir, "report_converted.docx")

    if not os.path.exists(md_file):
        print(f"Error: {md_file} not found!")
        return

    print(f"Converting: {md_file}")
    print(f"Output: {output_file}")

    # Prefer Pandoc for native Word equations
    if convert_with_pandoc(md_file, output_file):
        print("Done (Pandoc). Equations are native Word equations.")
        return
    # If output file is locked, try alternate path
    base, ext = os.path.splitext(output_file)
    fallback = f"{base}_new{ext}"
    if convert_with_pandoc(md_file, fallback):
        print(f"Original file may be open; saved to: {fallback}")
        return

    # Fallback: python-docx (equations as styled text)
    print("Pandoc not found; using python-docx (equations as styled text).")
    print("For native Word equations, install: pip install pypandoc_binary")
    print("Or install Pandoc: https://pandoc.org/installing.html")
    convert_md_to_docx(md_file, output_file)


if __name__ == "__main__":
    main()
