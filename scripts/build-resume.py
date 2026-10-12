"""Render the editable Markdown resume to a two-page PDF.

Usage:
    uv run --with reportlab --with pillow python3 scripts/build-resume.py
    RESUME_PHOTO=0 uv run --with reportlab python3 scripts/build-resume.py   # omits the portrait

Fonts: static Geist weights live in scripts/fonts (generated from the variable
font bundled with @fontsource-variable/geist). If they are missing, run
    uv run --with reportlab --with fonttools --with brotli python3 scripts/build-resume.py
and they are regenerated from node_modules.

Markdown conventions understood by this script:
    # Name                       first line, followed by title and two contact lines
    ## Section                   section label with a rule
    ### Company | Role           role heading, next line "Dates | Location"
    > context                    one-line role context under a role heading
    - **Lead.** rest             bullet; the bold lead is what a skimmer reads
    ## Highlights                bullets of "**value** | label" render as a stat strip
    ## Technical skills          lines of "**Label:** values" render as a label/value table
    <!-- pagebreak -->           forces page two, which gets a compact header
"""
from pathlib import Path
import os
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Flowable, Frame, NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/pdf'
FONT_DIR = ROOT / 'scripts/fonts'
VARIABLE_FONT = ROOT / 'node_modules/@fontsource-variable/geist/files/geist-latin-wght-normal.woff2'
WEIGHTS = {'Regular': 400, 'Medium': 500, 'SemiBold': 600, 'Bold': 700}
SHOW_PHOTO = os.environ.get('RESUME_PHOTO', '1') not in ('0', 'false')
PHOTO = ROOT / 'src/assets/avatar.png'


def ensure_fonts():
    if all((FONT_DIR / f'Geist-{name}.ttf').exists() for name in WEIGHTS):
        return
    from fontTools.ttLib import TTFont as FTFont
    from fontTools.varLib import instancer
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    for name, weight in WEIGHTS.items():
        font = FTFont(VARIABLE_FONT)
        font.flavor = None
        static = instancer.instantiateVariableFont(font, {'wght': weight})
        # ReportLab caches faces by the font's internal name, so each weight needs its own.
        for record in static['name'].names:
            if record.nameID in (1, 3, 4, 6):
                record.string = {1: f'Geist {name}', 3: f'Geist-{name}', 4: f'Geist {name}', 6: f'Geist-{name}'}[record.nameID]
            elif record.nameID == 2:
                record.string = 'Regular'
        static.save(FONT_DIR / f'Geist-{name}.ttf')


ensure_fonts()
for name in WEIGHTS:
    pdfmetrics.registerFont(TTFont(f'Geist-{name}', str(FONT_DIR / f'Geist-{name}.ttf')))
pdfmetrics.registerFontFamily('Geist-Regular', normal='Geist-Regular', bold='Geist-SemiBold', italic='Geist-Regular', boldItalic='Geist-SemiBold')
pdfmetrics.registerFontFamily('Geist-Medium', normal='Geist-Medium', bold='Geist-SemiBold', italic='Geist-Medium', boldItalic='Geist-SemiBold')

INK = colors.HexColor('#1c2420')
MUTED = colors.HexColor('#5b6a61')
GREEN = colors.HexColor('#1f6b45')
DARK = colors.HexColor('#122a20')
MINT = colors.HexColor('#9be1af')
LINE = colors.HexColor('#d5e0d8')
TINT = colors.HexColor('#f1f6f2')
PAGE_W, PAGE_H = A4
MARGIN = 42
BAND_1 = 132
BAND_N = 54

styles = {
    'name': ParagraphStyle('name', fontName='Geist-SemiBold', fontSize=27, leading=31, textColor=colors.white, spaceAfter=3),
    'title': ParagraphStyle('title', fontName='Geist-Medium', fontSize=11.5, leading=15, textColor=MINT, spaceAfter=9),
    'contact': ParagraphStyle('contact', fontName='Geist-Regular', fontSize=8.6, leading=12, textColor=colors.HexColor('#d8e6dc'), spaceAfter=1),
    'body': ParagraphStyle('body', fontName='Geist-Regular', fontSize=9.9, leading=13.9, textColor=INK, spaceAfter=4),
    'bullet': ParagraphStyle('bullet', fontName='Geist-Regular', fontSize=9.7, leading=13.4, textColor=INK, leftIndent=11, bulletIndent=0, spaceAfter=4.2, bulletColor=GREEN, bulletFontName='Geist-SemiBold'),
    'context': ParagraphStyle('context', fontName='Geist-Regular', fontSize=9.3, leading=12.8, textColor=MUTED, spaceAfter=5),
    'role': ParagraphStyle('role', fontName='Geist-Regular', fontSize=9.4, leading=12.5, textColor=MUTED),
    'meta': ParagraphStyle('meta', fontName='Geist-Regular', fontSize=8.6, leading=11, textColor=MUTED, alignment=2),
    'skill-label': ParagraphStyle('skill-label', fontName='Geist-SemiBold', fontSize=8.8, leading=12, textColor=GREEN),
    'skill-value': ParagraphStyle('skill-value', fontName='Geist-Regular', fontSize=9.5, leading=12.8, textColor=INK),
    'stat-value': ParagraphStyle('stat-value', fontName='Geist-SemiBold', fontSize=16, leading=18, textColor=DARK),
    'stat-label': ParagraphStyle('stat-label', fontName='Geist-Regular', fontSize=8.4, leading=11, textColor=MUTED),
    'links': ParagraphStyle('links', fontName='Geist-Regular', fontSize=9, leading=12.6, textColor=MUTED),
}


def inline(text, link_color='#1f6b45'):
    text = escape(text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', rf'<a href="\2" color="{link_color}">\1</a>', text)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)


class SectionTitle(Flowable):
    def __init__(self, title):
        super().__init__()
        self.title = title.upper()
        self.height = 14
        self.spaceBefore = 13
        self.spaceAfter = 6
        self.keepWithNext = True

    def wrap(self, width, height):
        self.width = width
        return width, self.height

    def draw(self):
        c = self.canv
        c.setFillColor(GREEN)
        text = c.beginText(0, 3)
        text.setFont('Geist-SemiBold', 8.4)
        text.setCharSpace(1.3)
        text.textOut(self.title)
        c.drawText(text)
        start = pdfmetrics.stringWidth(self.title, 'Geist-SemiBold', 8.4) + len(self.title) * 1.3 + 12
        c.setStrokeColor(LINE)
        c.setLineWidth(.7)
        c.line(start, 6, self.width, 6)


class RoleHeading(Flowable):
    """Employer and role on the left, dates and location on the right."""
    def __init__(self, title, meta):
        super().__init__()
        self.company, self.role = title.split(' | ', 1)
        self.dates, _, self.location = meta.partition(' | ')
        self.height = 32
        self.spaceBefore = 6
        self.spaceAfter = 2
        self.keepWithNext = True

    def wrap(self, width, height):
        self.width = width
        return width, self.height

    def draw(self):
        c = self.canv
        c.setFillColor(INK)
        c.setFont('Geist-SemiBold', 12.5)
        c.drawString(0, 19, self.company)
        p = Paragraph(inline(self.role), styles['role'])
        p.wrap(self.width * .6, 20)
        p.drawOn(c, 0, 3)
        c.setFillColor(MUTED)
        c.setFont('Geist-Medium', 8.8)
        c.drawRightString(self.width, 21, self.dates)
        if self.location:
            meta = Paragraph(inline(self.location), styles['meta'])
            meta.wrap(self.width * .4, 20)
            meta.drawOn(c, self.width * .6, 4)


def highlights_table(items, width):
    cells = []
    for item in items:
        value, _, label = item.partition(' | ')
        cells.append([Paragraph(inline(value).replace('<b>', '').replace('</b>', ''), styles['stat-value']), Paragraph(inline(label), styles['stat-label'])])
    columns = len(cells)
    data = [[cell[0] for cell in cells], [cell[1] for cell in cells]]
    table = Table(data, colWidths=[width / columns] * columns, rowHeights=[22, 24])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), TINT),
        ('VALIGN', (0, 0), (-1, 0), 'BOTTOM'),
        ('VALIGN', (0, 1), (-1, 1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 4),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 1),
        ('TOPPADDING', (0, 1), (-1, 1), 1),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 6),
        ('LINEBEFORE', (1, 0), (-1, -1), .7, LINE),
        ('LINEABOVE', (0, 0), (-1, 0), 1.2, MINT),
    ]))
    table.spaceAfter = 4
    return table


def skills_table(rows, width):
    data = []
    for row in rows:
        label, _, value = row.partition(':** ')
        data.append([Paragraph(label.lstrip('*') + ':', styles['skill-label']), Paragraph(inline(value), styles['skill-value'])])
    table = Table(data, colWidths=[108, width - 108])
    table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 1.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
    ]))
    return table


def draw_photo(canvas):
    size = 78
    x = PAGE_W - MARGIN - size
    y = PAGE_H - 26 - size
    canvas.saveState()
    path = canvas.beginPath()
    path.circle(x + size / 2, y + size / 2, size / 2)
    canvas.clipPath(path, stroke=0)
    from io import BytesIO
    from PIL import Image
    from reportlab.lib.utils import ImageReader
    photo = Image.open(PHOTO).convert('RGB')
    photo.thumbnail((320, 320))  # 320px prints crisply at this size and keeps the PDF small
    buffer = BytesIO()
    photo.save(buffer, format='JPEG', quality=88)
    buffer.seek(0)
    canvas.drawImage(ImageReader(buffer), x, y, size, size)
    canvas.restoreState()
    canvas.setStrokeColor(MINT)
    canvas.setLineWidth(1.5)
    canvas.circle(x + size / 2, y + size / 2, size / 2, stroke=1, fill=0)


def page_frame(canvas, doc):
    canvas.saveState()
    band = BAND_1 if doc.page == 1 else BAND_N
    canvas.setFillColor(DARK)
    canvas.rect(0, PAGE_H - band, PAGE_W, band, fill=1, stroke=0)
    canvas.setFillColor(MINT)
    canvas.rect(0, PAGE_H - 3, PAGE_W, 3, fill=1, stroke=0)
    if doc.page == 1 and SHOW_PHOTO:
        draw_photo(canvas)
    if doc.page > 1:
        canvas.setFont('Geist-SemiBold', 13)
        canvas.setFillColor(colors.white)
        canvas.drawString(MARGIN, PAGE_H - 34, 'Dean van Niekerk')
        canvas.setFont('Geist-Regular', 9)
        canvas.setFillColor(MINT)
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 33, 'Senior Full-Stack Engineer  ·  dean@vanniekerk.online')
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(.5)
    canvas.line(MARGIN, 36, PAGE_W - MARGIN, 36)
    canvas.setFillColor(MUTED)
    canvas.setFont('Geist-Regular', 8)
    canvas.drawString(MARGIN, 23, 'Dean van Niekerk  ·  vanniekerk.online  ·  dean@vanniekerk.online')
    canvas.drawRightString(PAGE_W - MARGIN, 23, f'{doc.page} / 2')
    canvas.restoreState()


lines = [line.strip() for line in (OUT / 'Dean-van-Niekerk-Resume.md').read_text().splitlines() if line.strip()]
content_width = PAGE_W - 2 * MARGIN
story = []
section = ''
pending = []
i = 0


def flush():
    global pending
    if not pending:
        return
    if section == 'Highlights':
        story.append(highlights_table(pending, content_width))
    elif section == 'Technical skills':
        story.append(skills_table(pending, content_width))
    pending = []


while i < len(lines):
    line = lines[i]
    if line.startswith('# '):
        story.append(Paragraph(inline(line[2:]), styles['name']))
        story.append(Paragraph(inline(lines[i + 1]), styles['title']))
        for contact in lines[i + 2:i + 4]:
            story.append(Paragraph(inline(contact, '#d8e6dc'), styles['contact']))
        story.append(Spacer(1, 16))
        i += 4
        continue
    if line == '<!-- pagebreak -->':
        flush()
        story.append(PageBreak())
    elif line.startswith('## '):
        flush()
        section = line[3:]
        story.append(SectionTitle(section))
    elif line.startswith('### '):
        story.append(RoleHeading(line[4:], lines[i + 1]))
        i += 1
    elif line.startswith('> '):
        story.append(Paragraph(inline(line[2:]), styles['context']))
    elif section == 'Highlights' and line.startswith('- '):
        pending.append(line[2:])
    elif section == 'Technical skills':
        pending.append(line)
    elif line.startswith('- '):
        story.append(Paragraph(inline(line[2:]), styles['bullet'], bulletText='•'))
    else:
        story.append(Paragraph(inline(line), styles['links' if section == 'Links' else 'body']))
    i += 1
flush()

output = OUT / 'Dean-van-Niekerk-Senior-Full-Stack-Engineer.pdf'
doc = BaseDocTemplate(str(output), pagesize=A4, title='Dean van Niekerk - Senior Full-Stack Engineer', author='Dean van Niekerk',
                      subject='Senior full-stack engineer: React, TypeScript, Node.js, PostgreSQL, React Native',
                      keywords='senior full-stack engineer, React, TypeScript, Node.js, PostgreSQL, React Native, remote')
BOTTOM = 48
first = Frame(MARGIN, BOTTOM, content_width, PAGE_H - BOTTOM - 24, id='first', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
later = Frame(MARGIN, BOTTOM, content_width, PAGE_H - BOTTOM - BAND_N - 14, id='later', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id='first', frames=[first], onPage=page_frame, autoNextPageTemplate='later'),
                      PageTemplate(id='later', frames=[later], onPage=page_frame)])
doc.build(story)
print(output)
