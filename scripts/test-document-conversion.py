#!/usr/bin/env python3
"""Exercise the pinned real Markdown engine and source/output preservation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    tool = Path(__file__).with_name('convert-to-markdown.py')
    with tempfile.TemporaryDirectory(prefix='document-conversion-') as folder:
        root = Path(folder)
        source = root / 'source'
        source.mkdir()
        document = source / 'guide.html'
        content = '<html><body><h1>Source safety</h1><p>Preserve the original.</p></body></html>'
        document.write_text(content, encoding='utf-8')
        output = root / 'markdown'
        args = [sys.executable, str(tool), str(source), str(output)]
        subprocess.run(args, check=True, capture_output=True, text=True)
        target = output / 'guide.md'
        converted = target.read_text(encoding='utf-8')
        if '# Source safety' not in converted or 'Preserve the original.' not in converted:
            raise RuntimeError('Real HTML conversion did not retain document content')
        target.write_text('edited output', encoding='utf-8')
        subprocess.run(args, check=True, capture_output=True, text=True)
        if document.read_text(encoding='utf-8') != content or target.read_text() != 'edited output':
            raise RuntimeError('Conversion changed source or existing output')
        print(json.dumps({'result': 'PASS', 'real_engine': True, 'html_to_markdown': True,
                          'source_preserved': True, 'existing_output_preserved': True}))


if __name__ == '__main__':
    main()
