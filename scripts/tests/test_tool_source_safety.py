"""CLI regressions: conversion and GLB tooling must preserve input data."""
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class SourceSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.source = self.folder / 'source'
        self.source.mkdir()
        self.output = self.folder / 'output'
        fake = self.folder / 'fake'
        fake.mkdir()
        (fake / 'markitdown.py').write_text(
            'from pathlib import Path\nfrom types import SimpleNamespace\n'
            'class MarkItDown:\n'
            ' def convert_local(self, path):\n'
            '  text = Path(path).read_text()\n'
            '  return SimpleNamespace(markdown=text, text_content=text)\n'
            ' convert = convert_local\n')
        self.env = {**os.environ, 'PYTHONPATH': str(fake)}

    def convert(self):
        return subprocess.run([sys.executable, str(ROOT / 'scripts/convert-to-markdown.py'),
                               str(self.source), str(self.output)],
                              env=self.env, capture_output=True, text=True)

    def test_conversion_preserves_source_and_existing_output(self):
        nested = self.source / 'nested'
        nested.mkdir()
        original = nested / 'guide.html'
        original.write_text('source document')
        self.assertEqual(self.convert().returncode, 0)
        target = self.output / 'nested/guide.md'
        self.assertEqual(target.read_text(), 'source document')
        target.write_text('edited output')
        self.assertEqual(self.convert().returncode, 0)
        self.assertEqual(target.read_text(), 'edited output')
        self.assertEqual(original.read_text(), 'source document')

    def test_converter_does_not_read_external_symlink(self):
        outside = self.folder / 'private.html'
        outside.write_text('outside sentinel')
        (self.source / 'linked.html').symlink_to(outside)
        self.convert()
        self.assertFalse((self.output / 'linked.md').exists())
        self.assertEqual(outside.read_text(), 'outside sentinel')

    def test_converter_rejects_symlinked_output_directory(self):
        (self.source / 'guide.html').write_text('source document')
        outside = self.folder / 'outside'
        outside.mkdir()
        self.output.symlink_to(outside, target_is_directory=True)
        self.assertNotEqual(self.convert().returncode, 0)
        self.assertFalse((outside / 'guide.md').exists())

    def test_converter_preserves_broken_output_symlink(self):
        (self.source / 'guide.html').write_text('source document')
        self.output.mkdir()
        target = self.output / 'guide.md'
        target.symlink_to(self.source / 'created.md')
        self.convert()
        self.assertTrue(target.is_symlink())
        self.assertFalse((self.source / 'created.md').exists())

    def test_converter_rejects_output_inside_source(self):
        self.output = self.source / 'output'
        self.assertNotEqual(self.convert().returncode, 0)
        self.assertFalse(self.output.exists())

    def make_asset(self):
        binary = struct.pack('<9f', 0, 0, 0, 1, 0, 0, 0, 1, 0)
        doc = {'asset': {'version': '2.0'}, 'buffers': [{'byteLength': len(binary)}],
               'bufferViews': [{'buffer': 0, 'byteLength': len(binary)}],
               'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': 3, 'type': 'VEC3'}],
               'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}]}
        raw = json.dumps(doc).encode()
        raw += b' ' * (-len(raw) % 4)
        chunks = struct.pack('<I4s', len(raw), b'JSON') + raw
        chunks += struct.pack('<I4s', len(binary), b'BIN' + bytes([0])) + binary
        path = self.folder / 'asset.glb'
        path.write_bytes(b'glTF' + struct.pack('<II', 2, len(chunks) + 12) + chunks)
        return path

    def aliases(self, source):
        symbolic = self.folder / 'symbolic.glb'
        symbolic.symlink_to(source)
        hard = self.folder / 'hard.glb'
        os.link(source, hard)
        return [str(source), str(source.parent) + '/./' + source.name, str(symbolic), str(hard)]

    def test_glb_manifest_rejects_all_input_aliases(self):
        source = self.make_asset()
        original = source.read_bytes()
        for alias in self.aliases(source):
            with self.subTest(alias=alias):
                result = subprocess.run([sys.executable, str(ROOT / 'scripts/glb-asset-qa.py'),
                                         str(source), '--manifest', alias], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(source.read_bytes(), original)

    def test_distinct_glb_manifest_contains_source_digest(self):
        source = self.make_asset()
        manifest = self.folder / 'manifest.json'
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/glb-asset-qa.py'),
                                 str(source), '--manifest', str(manifest)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(manifest.read_text())['sha256'],
                         hashlib.sha256(source.read_bytes()).hexdigest())

    def optimizer(self, source, target):
        binary = self.folder / 'bin'
        binary.mkdir(exist_ok=True)
        npm = binary / 'npm'
        npm.write_text('#!/bin/sh\nexit 91\n')
        npm.chmod(0o755)
        return subprocess.run(['bash', str(ROOT / 'scripts/optimize-glb-web.sh'), str(source), target],
                              env={**os.environ, 'PATH': str(binary) + os.pathsep + os.environ['PATH']},
                              capture_output=True, text=True)

    def test_optimizer_rejects_aliases_before_dependency_execution(self):
        source = self.make_asset()
        original = source.read_bytes()
        for alias in self.aliases(source):
            with self.subTest(alias=alias):
                result = self.optimizer(source, alias)
                self.assertNotIn(result.returncode, (0, 91))
                self.assertEqual(source.read_bytes(), original)

    def test_optimizer_accepts_distinct_output_path(self):
        source = self.make_asset()
        result = self.optimizer(source, str(self.folder / 'optimized.glb'))
        self.assertEqual(result.returncode, 91, result.stderr)


if __name__ == '__main__':
    unittest.main()
