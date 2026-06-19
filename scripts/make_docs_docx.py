from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'docs' / 'UAV-AgentLab-Documentation.docx'
DOC_FILES = [
    ROOT / 'README.md',
    ROOT / 'docs' / 'quickstart.md',
    ROOT / 'docs' / 'mission_dsl.md',
    ROOT / 'docs' / 'benchmark.md',
    ROOT / 'docs' / 'model_benchmark.md',
    ROOT / 'docs' / 'ollama_setup.md',
    ROOT / 'docs' / 'local_ollama_models.md',
    ROOT / 'docs' / 'dashboard.md',
    ROOT / 'docs' / 'demo_and_leaderboard.md',
    ROOT / 'docs' / 'release_checklist.md',
]


def add_markdown(doc: Document, text: str) -> None:
    in_code = False
    code_lines: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith('```'):
            if in_code:
                para = doc.add_paragraph('\n'.join(code_lines))
                para.style = doc.styles['Intense Quote']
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
            doc.add_heading(line[2:].strip(), level=1)
        elif line.startswith('## '):
            doc.add_heading(line[3:].strip(), level=2)
        elif line.startswith('### '):
            doc.add_heading(line[4:].strip(), level=3)
        elif line.startswith('- '):
            doc.add_paragraph(line[2:].strip(), style='List Bullet')
        elif line.startswith('1. ') or line.startswith('2. ') or line.startswith('3. ') or line.startswith('4. '):
            doc.add_paragraph(line[3:].strip(), style='List Number')
        elif line.startswith('|'):
            continue
        else:
            doc.add_paragraph(line)


def main() -> None:
    doc = Document()
    doc.styles['Normal'].font.name = 'Calibri'
    doc.styles['Normal'].font.size = Pt(10.5)
    title = doc.add_paragraph('UAV-AgentLab Documentation')
    title.style = doc.styles['Title']
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph('Open-source release documentation package.')
    if (ROOT / 'results' / 'formal_dashboard.png').exists():
        doc.add_heading('Dashboard Preview', level=1)
        doc.add_picture(str(ROOT / 'results' / 'formal_dashboard.png'), width=Inches(6.5))
    for file in DOC_FILES:
        if file.exists():
            doc.add_page_break()
            add_markdown(doc, file.read_text(encoding='utf-8'))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == '__main__':
    main()
