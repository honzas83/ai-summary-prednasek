#!/usr/bin/env python3
"""Render the skill's restricted Markdown using its fixed PDF style."""
import argparse
import html
from itertools import groupby
import json
from pathlib import Path
import re
import tempfile
import unicodedata

HEADINGS = ('Shrnutí hlavních bodů', 'Co nenajdete v prezentaci', 'Důležité pojmy', 'Odkazy')
AI_NOTICE = 'Upozornění: Tento dokument byl vytvořen s podporou umělé inteligence na základě slajdů a výkladu vyučujícího. Může obsahovat chyby nebo nepřesnosti. Bez doprovodných slajdů mohou být některé části nejasné nebo zavádějící.'
LEGACY_AI_NOTICE = AI_NOTICE.replace('Tento dokument byl vytvořen', 'Toto shrnutí bylo vytvořeno')
EMPTY_EXTRA = 'V přednášce nezazněla žádná významná témata nad rámec prezentace.'
REFERENCE = re.compile(
    r'\[\[([1-9][0-9]*)\]\]\(<'
    r'((?i:https?://|ftp://|mailto:)[^\s<>`\\]+)>\) (.+)'
)
REFERENCE_DETAIL = re.compile(r'\*\*([^*]+)\*\* - (.+\.) <([^\s<>]+)>')
ASSETS = Path(__file__).resolve().parent.parent / 'assets'


def parse_summary(text, *, headings=HEADINGS, ai_notice=AI_NOTICE, empty_extra=EMPTY_EXTRA):
    """Return (kind, label, title, explanation); reject unsupported syntax."""
    if not isinstance(headings, (list, tuple)) or len(headings) != len(HEADINGS):
        raise ValueError('Popisky musí obsahovat čtyři názvy sekcí.')
    for label in (*headings, ai_notice, empty_extra):
        if not isinstance(label, str) or not label or label != label.strip() or len(label.splitlines()) != 1:
            raise ValueError('Každý popisek musí být jeden neprázdný řádek textu.')
    if len(set(headings)) != len(headings):
        raise ValueError('Názvy sekcí musí být jedinečné.')
    notices = (AI_NOTICE, LEGACY_AI_NOTICE, f'*{AI_NOTICE}*') if ai_notice == AI_NOTICE else (f'*{ai_notice}*',)
    blocks, section, count, terms = [], -1, 0, set()
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        if line.startswith('# '):
            if section >= 0 and not count:
                raise ValueError(f'Prázdná sekce: {headings[section]}')
            section += 1
            if section >= len(headings) or line != '# ' + headings[section]:
                raise ValueError(f'Řádek {lineno}: nesprávný nadpis nebo pořadí sekcí.')
            blocks.append(('heading', '', headings[section], ''))
            count = 0
            continue
        if section < 0:
            raise ValueError('Dokument musí začínat prvním předepsaným nadpisem.')
        if section == 0 and len(blocks) == 1 and line in notices:
            blocks.append(('notice' if line.startswith('*') else 'plain', '', line.strip('*'), ''))
            continue
        if section == 1 and line == empty_extra:
            if count:
                raise ValueError('Větu o chybějících doplněních nelze kombinovat se seznamem.')
            count = 1
            blocks.append(('plain', '', line, ''))
            continue
        if section == 1 and blocks[-1][0] == 'plain':
            raise ValueError('Větu o chybějících doplněních nelze kombinovat se seznamem.')
        pattern = r'(\d+)\. \*\*([^*]+)\*\* - (.+)' if section < 2 else r'(-) \*\*([^*]+)\*\* - (.+)'
        reference = REFERENCE.fullmatch(line) if section == 3 else None
        detail = REFERENCE_DETAIL.fullmatch(reference[3]) if reference else None
        match = reference or re.fullmatch(pattern, line)
        if not match:
            if section == 3:
                raise ValueError(f'Řádek {lineno}: očekávám číslovaný odkaz s popiskem.')
            raise ValueError(f'Řádek {lineno}: očekávám jednu položku ve tvaru číslo/odrážka, **název** - text.')
        if reference:
            number, explanation, title = reference.groups()
            if number != str(count + 1):
                raise ValueError(f'Řádek {lineno}: odkazy číslujte od [1] bez mezer.')
            label = f'[{number}]'
            if detail:
                title, description, visible_url = detail.groups()
                if visible_url != explanation:
                    raise ValueError(f'Řádek {lineno}: číslo a zobrazená URL musí vést na stejnou adresu.')
        else:
            label, title, explanation = match.groups()
        if section < 2 and int(label) != count + 1:
            raise ValueError(f'Řádek {lineno}: číslování musí postupovat od 1 bez mezer.')
        if section == 3 and not reference and not re.fullmatch(r'(?:[A-Za-z][A-Za-z0-9+.-]*://|mailto:|www\.)[^\s<>`\\]+', explanation):
            raise ValueError(f'Řádek {lineno}: za popiskem očekávám samotnou URL.')
        plain_values = (title,) if section == 3 else (title, explanation)
        if detail:
            plain_values += (description,)
        for value in plain_values:
            if value != value.strip() or re.search(r'[*_`$<>|\\]|\[[^\]]*\]\(|!\[', value):
                raise ValueError(f'Řádek {lineno}: nepovolené formátování; používejte prostý text.')
        for value in (title, description, explanation) if detail else (title, explanation):
            if any(unicodedata.category(c) in ('Cc', 'Cf') for c in value):
                raise ValueError(f'Řádek {lineno}: nepovolený řídicí či neviditelný znak.')
        if section == 2:
            key = unicodedata.normalize('NFC', title).casefold()
            if key in terms:
                raise ValueError(f'Duplicitní pojem: {title}')
            terms.add(key)
        if detail:
            blocks.append(('named_reference', label, title, (description, explanation)))
        elif reference:
            blocks.append(('reference', label, title, explanation))
        else:
            blocks.append(('item', label + '.' if section < 2 else '•', title, explanation))
        count += 1
    # The links section is present only when the slides contain links.
    if section < 2 or not count:
        raise ValueError('Dokument musí obsahovat alespoň první tři neprázdné sekce.')
    return blocks


def verify_pdf(path, blocks):
    from pypdf import PdfReader
    reader = PdfReader(path)
    pages, links = [], []
    for number, page in enumerate(reader.pages, 1):
        # The renderer adds the page number as the final text object.
        text = page.extract_text().rstrip()
        if not text.endswith('\n' + str(number)):
            raise ValueError('Nelze ověřit číslování stran PDF.')
        text = text.rsplit('\n', 1)[0]
        if not text.strip():
            raise ValueError('PDF obsahuje prázdnou stranu.')
        pages.append(text)
        for annotation in page.get('/Annots', ()):
            action = annotation.get_object().get('/A', {})
            if action.get('/S') == '/URI':
                links.append(action['/URI'])
    normalize = lambda value: re.sub(r'\s+', '', value)
    actual = normalize('\n'.join(pages))
    cursor = 0
    expected_links = []
    for kind, label, title, explanation in blocks:
        expected = title
        if kind == 'item':
            expected += ' - ' + explanation
        elif kind == 'reference':
            expected = f'{label} {title}'
            expected_links.append(explanation)
        elif kind == 'named_reference':
            description, url = explanation
            expected = f'{label} {title} - {description} {url}'
            expected_links.extend((url, url))
        position = actual.find(normalize(expected), cursor)
        if position < 0:
            raise ValueError(f'V PDF chybí nebo je změněn text: {title}')
        cursor = position + len(normalize(expected))
    # A URL that wraps can create one PDF annotation per line.
    actual_runs = [(url, sum(1 for _ in run)) for url, run in groupby(links)]
    expected_runs = [(url, sum(1 for _ in run)) for url, run in groupby(expected_links)]
    if len(actual_runs) != len(expected_runs) or any(
        actual_url != expected_url or actual_count < expected_count
        for (actual_url, actual_count), (expected_url, expected_count) in zip(actual_runs, expected_runs)
    ):
        raise ValueError('Cíle klikacích odkazů v PDF neodpovídají Markdownu.')
    return len(reader.pages)


def render(blocks, output):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, KeepTogether
    style = json.loads((ASSETS / 'pdf-style.json').read_text(encoding='utf-8'))
    if style['page'] != 'A4':
        raise ValueError('Nepodporovaný formát stránky.')
    for face, key in [('Summary', 'font_regular'), ('Summary-Bold', 'font_bold'), ('Summary-Italic', 'font_italic')]:
        pdfmetrics.registerFont(TTFont(face, str(ASSETS / style[key])))
    pdfmetrics.registerFontFamily('Summary', normal='Summary', bold='Summary-Bold', italic='Summary-Italic')
    for kind, label, title, explanation in blocks:
        title_face = {
            'heading': 'Summary-Bold', 'item': 'Summary-Bold', 'plain': 'Summary',
            'notice': 'Summary-Italic', 'reference': 'Summary', 'named_reference': 'Summary-Bold',
        }[kind]
        values = [(title_face, title)]
        if kind == 'item':
            values.append(('Summary', explanation))
        elif kind == 'named_reference':
            description, url = explanation
            values.append(('Summary', f'{label} - {description} {url}'))
        for face, value in values:
            chars = pdfmetrics.getFont(face).face.charToGlyph
            missing = [c for c in value if ord(c) not in chars]
            if missing:
                raise ValueError(f'Font nepodporuje znaky: {"".join(sorted(set(missing)))}')
    body = ParagraphStyle('body', fontName='Summary', fontSize=style['body_size_pt'],
                          leading=style['body_leading_pt'], spaceAfter=style['paragraph_space_after_pt'],
                          textColor=colors.HexColor(style['text_color']),
                          leftIndent=style['list_indent_pt'], bulletFontName='Summary',
                          bulletFontSize=style['body_size_pt'], allowWidows=0, allowOrphans=0)
    plain = ParagraphStyle('plain', parent=body, leftIndent=0)
    notice = ParagraphStyle('notice', parent=plain, fontName='Summary-Italic')
    reference_style = ParagraphStyle('reference', parent=plain,
                                     fontSize=style['reference_size_pt'], leading=style['reference_leading_pt'],
                                     spaceAfter=style['reference_space_after_pt'])
    heading = ParagraphStyle('heading', fontName='Summary-Bold', fontSize=style['heading_size_pt'],
                             leading=style['heading_leading_pt'], spaceBefore=style['heading_space_before_pt'],
                             spaceAfter=style['heading_space_after_pt'], keepWithNext=True,
                             textColor=colors.HexColor(style['text_color']))
    story = []
    for kind, label, title, explanation in blocks:
        if kind == 'heading':
            story.append(Paragraph(html.escape(title), heading))
        elif kind in ('plain', 'notice'):
            story.append(Paragraph(html.escape(title), notice if kind == 'notice' else plain))
        elif kind in ('reference', 'named_reference'):
            url = explanation[1] if kind == 'named_reference' else explanation
            target = html.escape(url, quote=True)
            number_link = f'<link href="{target}"><u>{label}</u></link>'
            if kind == 'named_reference':
                description, _ = explanation
                url_link = f'<link href="{target}"><u>{html.escape(url)}</u></link>'
                content = f'{number_link} <b>{html.escape(title)}</b> - {html.escape(description)} {url_link}'
            else:
                content = f'{number_link} {html.escape(title)}'
            story.append(Paragraph(content, reference_style))
        else:
            content = '<b>' + html.escape(title) + '</b> - ' + html.escape(explanation)
            story.append(KeepTogether([Paragraph(content, body, bulletText=label)]))
    def footer(canvas, doc):
        canvas.setFont('Summary', style['footer_size_pt'])
        canvas.setFillColor(colors.HexColor(style['text_color']))
        canvas.drawCentredString(A4[0] / 2, style['footer_y_mm'] * mm, str(doc.page))
    margin = style['margin_mm'] * mm
    first_heading = blocks[0][2]
    title = 'Studijní shrnutí přednášky' if first_heading == HEADINGS[0] else first_heading
    doc = SimpleDocTemplate(str(output), pagesize=A4, leftMargin=margin, rightMargin=margin,
                            topMargin=margin, bottomMargin=margin,
                            title=title, author='', invariant=1)
    # Render footer after body, so the verifier can remove only the page number.
    doc.build(story, onFirstPage=lambda c, d: None, onLaterPages=lambda c, d: None,
              canvasmaker=_footer_canvas(footer))


def _footer_canvas(footer):
    from reportlab.pdfgen.canvas import Canvas
    class FooterCanvas(Canvas):
        def showPage(self):
            # Page counters match the document's simple sequential pagination.
            class Page:
                page = self._pageNumber
            footer(self, Page())
            super().showPage()
    return FooterCanvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='Markdown podle specifikace skillu')
    parser.add_argument('output', type=Path, help='Nový výstupní PDF soubor')
    parser.add_argument('--labels', type=Path, help='JSON s přeloženými nadpisy a pevnými texty')
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != '.pdf':
            raise ValueError('Výstup musí mít příponu .pdf.')
        if args.output.exists():
            raise ValueError('Výstup již existuje. Použijte novou dočasnou cestu; skript nepřepisuje soubory.')
        labels = {}
        if args.labels:
            labels = json.loads(args.labels.read_text(encoding='utf-8'))
            if not isinstance(labels, dict) or labels.keys() != {'headings', 'ai_notice', 'empty_extra'}:
                raise ValueError('JSON s popisky musí obsahovat klíče headings, ai_notice a empty_extra.')
        blocks = parse_summary(args.input.read_text(encoding='utf-8'), **labels)
        with tempfile.TemporaryDirectory(prefix='lecture-pdf-') as tmp:
            pdf = Path(tmp) / 'summary.pdf'
            render(blocks, pdf)
            pages = verify_pdf(pdf, blocks)
            with args.output.open('xb') as stream:
                stream.write(pdf.read_bytes())
        print(f'PDF vytvořeno a text ověřen: {args.output} ({pages} stran)')
    except (ValueError, OSError, ImportError) as error:
        parser.exit(1, f'Chyba: {error}\n')


if __name__ == '__main__':
    main()
