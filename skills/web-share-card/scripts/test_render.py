import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

import delivery
import render


class CardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.output = self.base / 'card' / delivery.NAME
        self.data = {'url': 'https://example.org', 'description': '教学 & 研究',
                     'highlights': [{'label': '工具', 'text': '课程资料'}]}

    def run_cli(self, success=True):
        source = self.base / 'input.json'
        source.write_text(json.dumps(self.data))
        result = subprocess.run([sys.executable, '-B', render.__file__, source, self.output],
                                capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_revision_and_layout(self):
        self.run_cli()
        old = self.output.read_bytes()
        stamp = self.output.stat().st_mtime_ns
        self.run_cli()
        self.assertEqual(stamp, self.output.stat().st_mtime_ns)
        self.assertFalse((self.output.parent / 'history').exists())
        self.data['highlights'][0]['text'] = '教' * 24
        self.run_cli()
        self.assertEqual((self.output.parent / 'history/001' / delivery.NAME).read_bytes(), old)
        current = ElementTree.parse(self.output).getroot()
        self.assertEqual(current.get('width'), '912')
        self.assertEqual(int(current.get('height')) - int(ElementTree.fromstring(old).get('height')), 56)
        self.assertFalse((self.output.parent / '.work').exists())

    def test_mixed_type_measurement(self):
        self.data['description'] = '教学 AI'
        self.data['highlights'] = [{'label': 'AI', 'text': 'Windows Linux'}]
        calls = []

        def measure(text, weight):
            calls.append((text, weight))
            return len(text) * (50 if weight == 700 else 45)

        root = ElementTree.fromstring(render.render(self.data, measure=measure))
        nodes = {node.text: node for node in root.findall('.//{*}text')}
        self.assertIn(('教学 AI', 700), calls)
        self.assertEqual(nodes['教学 AI'].get('font-weight'), '700')
        self.assertEqual(nodes['Windows Linux'].get('font-weight'), '400')
        self.assertEqual(float(nodes['Windows Linux'].get('x')), 273)
        self.assertEqual(nodes['Mrered Cio'].get('font-size'), '34')

    def test_hermes_png_overwrites_existing_preview(self):
        source = self.base / 'input.json'
        source.write_text(json.dumps(self.data))
        png = self.base / 'preview.png'
        png.write_bytes(b'old')

        class FakePng:
            def save(self, output, format):
                output.write(b'new')

        with patch.object(sys, 'argv', [str(render.__file__), str(source), str(self.output), '--hermes-png', str(png)]):
            with patch.dict(sys.modules, {'hermes_png': type('HermesPng', (), {
                'measure': staticmethod(lambda text, weight: len(text) * 20),
                'rasterize': staticmethod(lambda card: FakePng()),
            })}):
                render.main()

        self.assertEqual(png.read_bytes(), b'new')

    def test_unknown_and_symlink(self):
        self.output.parent.mkdir()
        unknown = self.output.parent / 'other'
        unknown.touch()
        self.run_cli(False)
        unknown.unlink()
        self.output.symlink_to(unknown)
        self.run_cli(False)
        self.assertFalse(unknown.exists())

    def test_rollback(self):
        self.run_cli()
        old = self.output.read_bytes()
        validate = delivery.validate

        def fail_after_replace(path):
            if path == self.output and path.read_bytes() != old:
                raise OSError('postflight error')
            return validate(path)

        with patch.object(delivery, 'validate', fail_after_replace), self.assertRaises(OSError):
            delivery.publish(self.output.parent, old + b'\n')
        self.assertEqual(self.output.read_bytes(), old)
        self.assertEqual(list(self.output.parent.iterdir()), [self.output])

    def test_invalid_inputs(self):
        for fields in [{'url': 'file:///a'}, {'description': ''}, {'domain': 'wrong.org'}]:
            with self.assertRaises(ValueError):
                render.render({**self.data, **fields})
        with self.assertRaises(ValueError):
            render.render(self.data, b'bad')

    def test_sentence_punctuation_is_removed(self):
        fields = {
            **self.data,
            'description': '一句总结。',
            'highlights': [{'label': '功能：', 'text': '支持预览。'}],
        }
        svg = render.render(fields)
        self.assertNotIn('一句总结。', svg)
        self.assertNotIn('支持预览。', svg)
        self.assertIn('一句总结', svg)
        self.assertIn('支持预览', svg)

    def test_wrapped_lines_do_not_start_with_punctuation(self):
        value = '标签：' + '甲' * 22 + '，乙' * 4 + '。'
        rows = render.highlight_lines('', value, 861 - 123)
        self.assertGreater(len(rows), 1)
        self.assertTrue(all(not render.is_punctuation(row[0]) for row in rows if row))
        self.assertFalse(any(row.startswith(('，', '。', ',', '.', '：', ':')) for row in rows))
