"""Focused passive-SVG URL regression; no browser or generated-file writes."""
import html
import tempfile
import unittest
from pathlib import Path

from build_embedded_html import inline_svg


class SVGReferences(unittest.TestCase):
    attributes = ('fill', 'stroke', 'filter', 'clip-path', 'mask', 'marker',
                  'marker-start', 'marker-mid', 'marker-end')

    def convert(self, content):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'fixture.svg'
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'+content+'</svg>')
            return inline_svg(path, 'Reference fixture', 'wide')

    def test_external_presentation_urls_rejected(self):
        for attribute in self.attributes:
            for target in ('https://example.invalid/paint.svg#x',
                           '//example.invalid/paint.svg#x', '../paint.svg#x',
                           'data:image/svg+xml,external'):
                for value in (f'url({target})', f'url( "{target}" )'):
                    with self.subTest(attribute=attribute, value=value):
                        with self.assertRaisesRegex(ValueError, 'External SVG URL reference'):
                            self.convert(f'<rect {attribute}="{html.escape(value, quote=True)}"/>')

    def test_local_presentation_urls_preserved(self):
        for attribute in self.attributes:
            for value in ('url(#local)', 'url( "#local" )', "url( '#local' )"):
                with self.subTest(attribute=attribute, value=value):
                    markup=f'<rect {attribute}="{html.escape(value, quote=True)}"/>'
                    self.assertIn(markup, self.convert(markup))

    def test_css_uses_same_external_url_guard(self):
        for content in ('<style>rect{fill:url(https://example.invalid/p.svg#x)}</style>',
                        '<rect style="filter:url(https://example.invalid/p.svg#x)"/>'):
            with self.subTest(content=content):
                with self.assertRaisesRegex(ValueError, 'External SVG URL reference'):
                    self.convert(content)
        self.assertIn('url(#local)', self.convert('<style>rect{fill:url(#local)}</style>'))

    def test_embedded_fonts_remain_css_only(self):
        font='data:font/woff2;base64,d09GMg=='
        css=f'<style>@font-face{{font-family:fixture;src:url("{font}")}}</style>'
        self.assertIn(css, self.convert(css))
        with self.assertRaisesRegex(ValueError, 'External SVG URL reference'):
            self.convert(f'<rect fill="url({font})"/>')


if __name__ == '__main__':
    unittest.main()
