"""Regression: a default resume package targets all 44 layouts in one PDF."""
from pathlib import Path
import json
import re
import unittest

SKILL_ROOT = Path(__file__).resolve().parent.parent


class DefaultPackageContractTests(unittest.TestCase):
    def test_catalog_contains_44_unique_styles(self):
        rows = json.loads((SKILL_ROOT / 'templates/visual-styles/catalog.json').read_text(encoding='utf-8'))
        self.assertEqual(len(rows), 44)
        self.assertEqual(len({row['id'] for row in rows}), 44)
        self.assertEqual(sum(row['engine'] == 'canonical' for row in rows), 3)
        self.assertEqual(sum(row['engine'] == 'visual' for row in rows), 41)

    def test_skill_names_default_single_pdf_and_full_catalog(self):
        text = (SKILL_ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertRegex(text, r'(?s)默认.{0,120}简历包.{0,80}(?:一个|一份).{0,30}PDF')
        self.assertIn('44 款', text)
        self.assertIn('其余 41 款', text)
        self.assertIn('不得在三个基础主题完成后停止', text)
        self.assertRegex(text, r'(?s)ZIP.{0,160}不合格')


if __name__ == '__main__':
    unittest.main()
