"""Contract checks for the read-only postflight integrity gate."""

import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from verify_postflight import digest,verify


class PostflightTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.movie=self.root/'film.mp4'
        self.movie.write_bytes(b'example-h264-payload')
        self.qa=self.root/'qa.json'
        self.qa.write_text(json.dumps({'sha256':digest(self.movie)}))
        self.bundle=self.root/'source.zip'
        with zipfile.ZipFile(self.bundle,'x') as z:
            z.writestr('source/render.py','print("hello")\n')
            z.writestr('source/character.png',b'approved-2d-painting')

    def tearDown(self):
        self.tmp.cleanup()

    def test_good_release(self):
        result=verify(self.movie,self.bundle,self.qa,(
            'source/render.py','source/character.png'))
        self.assertEqual(result['source_zip_crc'],'PASS')
        self.assertEqual(result['archive_entries'],2)

    def test_modified_video_is_rejected(self):
        self.movie.write_bytes(self.movie.read_bytes()+b'corrupt')
        with self.assertRaisesRegex(AssertionError,'SHA-256'):
            verify(self.movie,self.bundle,self.qa)

    def test_missing_source_is_rejected(self):
        with self.assertRaisesRegex(AssertionError,'Missing source'):
            verify(self.movie,self.bundle,self.qa,('source/sound.wav',))

    def test_path_traversal_is_rejected(self):
        self.bundle.unlink()
        with zipfile.ZipFile(self.bundle,'x') as z:
            z.writestr('../escape.txt',b'bad')
        with self.assertRaisesRegex(ValueError,'Unsafe'):
            verify(self.movie,self.bundle,self.qa)


if __name__=='__main__':
    unittest.main()
