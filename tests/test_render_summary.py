"""Behavioral checks; run with the bundled runtime Python and unittest."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/render_summary.py'
spec = importlib.util.spec_from_file_location('renderer', SCRIPT)
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)


def summary(prose='Příliš žluťoučký kůň úpěl ďábelské ódy. A & B.', extra=None, notice=True):
    extra = renderer.EMPTY_EXTRA if extra is None else extra
    opening = f'*{renderer.AI_NOTICE}*\n\n' if notice else ''
    return f'# {renderer.HEADINGS[0]}\n\n{opening}1. **Síť** - {prose}\n\n# {renderer.HEADINGS[1]}\n\n{extra}\n\n# {renderer.HEADINGS[2]}\n\n- **Pojem** - Česká definice.\n'


class RendererTests(unittest.TestCase):
    def test_notice_is_italic_and_does_not_change_numbering(self):
        blocks = renderer.parse_summary(summary())
        self.assertEqual(blocks[1], ('notice', '', renderer.AI_NOTICE, ''))
        self.assertEqual(blocks[2][1], '1.')
        self.assertEqual(renderer.parse_summary(summary(notice=False))[1][0], 'item')

    def test_notice_is_only_allowed_once_after_first_heading(self):
        text = summary()
        notice = f'*{renderer.AI_NOTICE}*'
        for invalid in [text.replace(notice, notice + '\n' + notice),
                        text.replace(notice + '\n\n', '') + notice,
                        text.replace(notice + '\n\n', '').replace('\n\n# ', '\n\n' + notice + '\n\n# ', 1),
                        text.replace('1. **Síť** - Příliš žluťoučký kůň úpěl ďábelské ódy. A & B.', '')]:
            with self.subTest(text=invalid), self.assertRaises(ValueError):
                renderer.parse_summary(invalid)

    def test_legacy_plain_notice_remains_supported(self):
        for notice in (renderer.LEGACY_AI_NOTICE, renderer.AI_NOTICE):
            blocks = renderer.parse_summary(summary().replace(f'*{renderer.AI_NOTICE}*', notice))
            self.assertEqual(blocks[1], ('plain', '', notice, ''))

    def test_pdf_notice_uses_italic_font(self):
        from pypdf import PdfReader
        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / 'notice.pdf'
            blocks = renderer.parse_summary(summary())
            renderer.render(blocks, pdf)
            italic = []
            def visit(text, cm, tm, font, size):
                if font and 'DejaVuSans-Oblique' in font.get('/BaseFont', ''):
                    italic.append(text)
            for page in PdfReader(pdf).pages:
                page.extract_text(visitor_text=visit)
            self.assertEqual(''.join(''.join(italic).split()), ''.join(renderer.AI_NOTICE.split()))

    def test_rejects_unsupported_markup(self):
        for markup in ['`kód`', '*kurzíva*', '**tučně**', '[odkaz](https://example.com)', '<b>HTML</b>', '$x$', 'a | b', r'\LaTeX', 'x_y']:
            with self.subTest(markup=markup), self.assertRaises(ValueError):
                renderer.parse_summary(summary(markup))

    def test_rejects_broken_structure(self):
        for text in [summary().replace('1. **', '2. **'), summary().replace('# Důležité pojmy', '# Jiný nadpis'),
                     summary() + '- **pojem** - Duplicita.\n', summary().replace('1. **Síť** - ', '    1. **Síť** - '),
                     summary().replace('Česká definice.', 'První řádek.\nPokračování.')]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                renderer.parse_summary(text)

    def test_empty_extra_cannot_be_combined_with_list(self):
        with self.assertRaises(ValueError):
            renderer.parse_summary(summary(extra=renderer.EMPTY_EXTRA + '\n1. **Navíc** - Text.'))
        renderer.parse_summary(summary(extra='1. **Navíc** - Text.'))

    def test_czech_text_and_deterministic_pdf(self):
        with tempfile.TemporaryDirectory() as directory:
            blocks = renderer.parse_summary(summary())
            a, b = Path(directory) / 'a.pdf', Path(directory) / 'b.pdf'
            renderer.render(blocks, a)
            renderer.render(blocks, b)
            self.assertEqual(renderer.verify_pdf(a, blocks), 1)
            self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_slide_links_preserve_urls_and_order_in_pdf(self):
        urls = [
            'https://example.org/z_dokumentace?x=$foo&v=1#detail',
            'https://example.org/api_' + 'dlouhy_usek_' * 25 + '#popis',
        ]
        text = summary() + '\n# Odkazy\n\n' + '\n'.join(
            f'- **Popisek {index}** - {url}' for index, url in enumerate(urls, 1)
        )
        blocks = renderer.parse_summary(text)
        self.assertEqual([block[3] for block in blocks[-2:]], urls)
        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / 'links.pdf'
            renderer.render(blocks, pdf)
            self.assertEqual(renderer.verify_pdf(pdf, blocks), 1)

    def test_numbered_references_are_compact_and_keep_their_targets(self):
        from pypdf import PdfReader
        url = 'https://example.org/osl(1)?chapter=3&format=xml#network'
        description = 'Příručka k nastavení sítě, která vysvětluje filtrování na rozhraní.'
        text = summary() + f'\n# Odkazy\n\n[[1]](<{url}>) {description}\n'
        blocks = renderer.parse_summary(text)
        self.assertEqual(blocks[-1], ('reference', '[1]', description, url))
        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / 'links.pdf'
            renderer.render(blocks, pdf)
            self.assertEqual(renderer.verify_pdf(pdf, blocks), 1)
            reader = PdfReader(pdf)
            self.assertNotIn(url, reader.pages[0].extract_text())
            self.assertEqual(reader.pages[0]['/Annots'][0].get_object()['/A']['/URI'], url)

    def test_named_reference_displays_and_links_the_full_url_even_when_wrapped(self):
        from pypdf import PdfReader
        url = 'https://example.org/data(' + 'segment_' * 45 + ')?view=raw&size=full#details'
        name = 'Data ze síťového měření'
        description = 'Podklady k příkladu filtrování na rozhraní.'
        text = summary() + f'\n# Odkazy\n\n[[1]](<{url}>) **{name}** - {description} <{url}>\n'
        blocks = renderer.parse_summary(text)
        self.assertEqual(blocks[-1], ('named_reference', '[1]', name, (description, url)))
        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / 'links.pdf'
            renderer.render(blocks, pdf)
            self.assertEqual(renderer.verify_pdf(pdf, blocks), 1)
            page = PdfReader(pdf).pages[0]
            self.assertIn(url, ''.join(page.extract_text().split()))
            targets = [annot.get_object()['/A']['/URI'] for annot in page['/Annots']]
            self.assertGreater(len(targets), 2)
            self.assertEqual(set(targets), {url})

    def test_slide_links_section_is_omitted_when_empty(self):
        text = summary()
        self.assertEqual([block[2] for block in renderer.parse_summary(text) if block[0] == 'heading'],
                         list(renderer.HEADINGS[:3]))
        heading = text + '\n# Odkazy\n\n'
        for invalid in ('', 'Prezentace neobsahuje žádné odkazy.',
                        '- **Dokumentace** - [odkaz](https://example.org/)',
                        '[[2]](<https://example.org/>) Dokumentace.',
                        '[[1]](<file:///private.txt>) Místní soubor.',
                        '[[1]](<https://example.org/>) **Popisek** - Text. <https://example.com/>',
                        '[[1]](<https://example.org/>) **Popisek** - Text <https://example.org/>'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                renderer.parse_summary(heading + invalid)

    def test_cli_renders_localized_summary(self):
        labels = {
            'headings': ['Key Points', 'Beyond the Slides', 'Key Terms', 'Links'],
            'ai_notice': 'This document was prepared with AI assistance.',
            'empty_extra': 'The lecture did not cover any significant topics beyond the slides.',
        }
        text = f'''# Key Points

*{labels['ai_notice']}*

1. **Networks** - A lecture on networks.

# Beyond the Slides

{labels['empty_extra']}

# Key Terms

- **API** - A software interface.

# Links

[[1]](<https://example.org/networks>) **Network Documentation** - The reference for the routing example. <https://example.org/networks>
'''
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            md, pdf, translations = (directory / name for name in ('input.md', 'output.pdf', 'labels.json'))
            md.write_text(text, encoding='utf-8')
            translations.write_text(json.dumps(labels), encoding='utf-8')
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(md), str(pdf), '--labels', str(translations)],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            blocks = renderer.parse_summary(text, **labels)
            self.assertEqual(blocks[1], ('notice', '', labels['ai_notice'], ''))
            self.assertEqual(renderer.verify_pdf(pdf, blocks), 1)

    def test_long_paragraph_across_pages_preserves_all_text(self):
        with tempfile.TemporaryDirectory() as directory:
            blocks = renderer.parse_summary(summary(('Dlouhý český text vysvětlující síťovou komunikaci. ' * 300).strip()))
            pdf = Path(directory) / 'long.pdf'
            renderer.render(blocks, pdf)
            self.assertGreater(renderer.verify_pdf(pdf, blocks), 1)

    def test_cli_does_not_overwrite_or_publish_invalid_input(self):
        with tempfile.TemporaryDirectory() as directory:
            md, pdf = Path(directory) / 'input.md', Path(directory) / 'output.pdf'
            md.write_text(summary(), encoding='utf-8')
            pdf.write_bytes(b'existing user file')
            result = subprocess.run([sys.executable, str(SCRIPT), str(md), str(pdf)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(pdf.read_bytes(), b'existing user file')
            pdf.unlink()
            md.write_text(summary('`unsupported`'), encoding='utf-8')
            result = subprocess.run([sys.executable, str(SCRIPT), str(md), str(pdf)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(pdf.exists())


if __name__ == '__main__':
    unittest.main()
