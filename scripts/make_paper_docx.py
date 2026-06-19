from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / 'paper' / 'draft.md'
OUTPUT = ROOT / 'paper' / 'draft.docx'
FIGURES = [
    ROOT / 'paper' / 'experiments' / 'suite_standard_success_rate.png',
    ROOT / 'paper' / 'experiments' / 'suite_standard_path_length.png',
    ROOT / 'paper' / 'experiments' / 'ablation_success_rate.png',
    ROOT / 'paper' / 'experiments' / 'ablation_path_length.png',
]


def ensure_styles(doc: Document) -> None:
    styles = doc.styles
    styles['Normal'].font.name = 'Times New Roman'
    styles['Normal'].font.size = Pt(11)
    for name, size in [('Title', 18), ('Heading 1', 15), ('Heading 2', 13), ('Heading 3', 12)]:
        styles[name].font.name = 'Times New Roman'
        styles[name].font.size = Pt(size)


def add_markdown(doc: Document, text: str) -> None:
    in_code = False
    code_lines: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith('```'):
            if in_code:
                paragraph = doc.add_paragraph('\n'.join(code_lines))
                paragraph.style = doc.styles['Intense Quote']
                code_lines = []
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_lines.append(line)
            continue
        if not line:
            continue
        if line.startswith('# '):
            paragraph = doc.add_paragraph(line[2:].strip(), style='Title')
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif line.startswith('## '):
            doc.add_heading(line[3:].strip(), level=1)
        elif line.startswith('### '):
            doc.add_heading(line[4:].strip(), level=2)
        elif line.startswith('- '):
            doc.add_paragraph(line[2:].strip(), style='List Bullet')
        elif line.startswith('1. ') or line.startswith('2. ') or line.startswith('3. ') or line.startswith('4. '):
            doc.add_paragraph(line[3:].strip(), style='List Number')
        elif line.startswith('|'):
            continue
        else:
            paragraph = doc.add_paragraph(line)
            paragraph.paragraph_format.space_after = Pt(6)


def add_figures(doc: Document) -> None:
    captions = [
        'Figure 1. Standard benchmark success rates by task group.',
        'Figure 2. Standard benchmark average path length by task group.',
        'Figure 3. Ablation success rates across execution and replanning modes.',
        'Figure 4. Ablation average path length across execution and replanning modes.',
    ]
    doc.add_heading('Figures', level=1)
    for figure, caption in zip(FIGURES, captions):
        if figure.exists():
            doc.add_picture(str(figure), width=Inches(6.5))
            para = doc.add_paragraph(caption)
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER


def main() -> None:
    doc = Document()
    ensure_styles(doc)
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)
    add_markdown(doc, DRAFT.read_text(encoding='utf-8'))
    add_figures(doc)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == '__main__':
    main()
