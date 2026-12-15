"""WCAG color pairs and theme role integrity; no third-party dependencies."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'skills/ui-ux-design/scripts/palette_system.py'
spec = importlib.util.spec_from_file_location('aco_color_system', SOURCE)
color = importlib.util.module_from_spec(spec)
spec.loader.exec_module(color)
LIBRARY = json.loads(color.LIBRARY.read_text())


class ColorPaletteSystemTests(unittest.TestCase):
    def test_five_original_role_based_palettes_are_complete_and_accessible(self):
        result = color.audit(LIBRARY)
        self.assertEqual(len(result['palettes']), 5)
        self.assertEqual({x['id'] for x in result['palettes']}, {
            'lavender-apricot', 'sage-blush', 'coastal-peach',
            'butterberry', 'dark-orchid'})
        self.assertTrue(all(x['pass'] for x in result['palettes']), result)
        self.assertTrue(all(len(x['checks']) == 18 for x in result['palettes']))
        self.assertEqual(sum(len(x['checks']) for x in result['palettes']), 90)
        self.assertEqual(len([p for p in LIBRARY['palettes'] if p['theme'] == 'dark']), 1)

    def test_known_wcag_contrast_examples(self):
        self.assertAlmostEqual(color.contrast('#000000', '#ffffff'), 21.0, places=5)
        self.assertAlmostEqual(color.contrast('#FFFFFF', '#FFFFFF'), 1.0, places=5)
        self.assertAlmostEqual(color.contrast('#777777', '#FFFFFF'), 4.48, delta=0.02)

    def test_failure_for_pastel_white_text(self):
        sample = copy.deepcopy(LIBRARY['palettes'][0])
        sample['roles']['action'] = '#F5C8B5'
        sample['roles']['onAction'] = '#FFFFFF'
        result = color.validate(sample)
        self.assertFalse(result['pass'])
        self.assertTrue(any('onAction on action:' in error for error in result['errors']))

    def test_missing_role_and_translucent_color_are_rejected(self):
        sample = copy.deepcopy(LIBRARY['palettes'][0])
        del sample['roles']['borderStrong']
        self.assertFalse(color.validate(sample)['pass'])
        sample['roles']['borderStrong'] = '#12345678'
        self.assertFalse(color.validate(sample)['pass'])
        sample['roles']['borderStrong'] = 'transparent'
        self.assertFalse(color.validate(sample)['pass'])

    def test_strong_border_must_be_visible(self):
        sample = copy.deepcopy(LIBRARY['palettes'][0])
        sample['roles']['borderStrong'] = sample['roles']['surface']
        result = color.validate(sample)
        self.assertFalse(result['pass'])
        self.assertTrue(any('borderStrong on surface' in issue
                            for issue in result['errors']))

    def test_duplicate_palette_ids_rejected(self):
        duplicate = copy.deepcopy(LIBRARY)
        duplicate['palettes'].append(copy.deepcopy(duplicate['palettes'][0]))
        with self.assertRaisesRegex(ValueError, 'Duplicate palette id'):
            color.audit(duplicate)

    def test_css_export_semantic_names_not_orphan_hex_classes(self):
        text = color.css_variables(LIBRARY['palettes'][0])
        self.assertIn('--color-on-action: #FFFFFF;', text)
        self.assertIn('--color-surface-subtle: #EEEAF9;', text)
        self.assertIn('--color-chart-running: #59449B;', text)
        invalid = copy.deepcopy(LIBRARY['palettes'][0])
        invalid['roles']['onAction'] = invalid['roles']['action']
        with self.assertRaisesRegex(ValueError, 'inaccessible'):
            color.css_variables(invalid)

    def test_palette_gallery_renders_real_ui_role_examples(self):
        content = color.preview_html(LIBRARY)
        self.assertIn('Lavender Atelier', content)
        self.assertIn('Dark Orchid', content)
        self.assertIn('Pastels support, ink leads', content)
        self.assertIn('prefers-reduced-motion', content)
        self.assertIn('name="viewport"', content)


if __name__ == '__main__':
    unittest.main()
