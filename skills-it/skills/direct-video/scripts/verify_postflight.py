"""Read-only integrity gate before deleting a video project's scratch media.

This utility does not delete or publish anything. It proves that a retained
movie matches its checked QA receipt, and that the editable source ZIP can
be opened and contains the requested original source components.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import stat
import zipfile
from pathlib import Path


def digest(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()


def verify(movie: Path,bundle: Path,qa_file: Path,
           required_members: tuple[str,...]=()) -> dict:
    if not movie.is_file() or not bundle.is_file() or not qa_file.is_file():
        raise FileNotFoundError('Movie, source ZIP and QA report are required')
    if any(p.is_symlink() for p in (movie,bundle,qa_file)):
        raise ValueError('Symlink in protected release inputs')
    qa=json.loads(qa_file.read_text())
    expected=qa.get('sha256') or qa.get('movie_sha256')
    if not expected or len(expected)!=64 or digest(movie)!=expected:
        raise AssertionError('Released movie does not match the QA SHA-256')
    with zipfile.ZipFile(bundle) as archive:
        if archive.testzip() is not None:
            raise AssertionError('Source ZIP has a corrupt member')
        members=archive.infolist()
        if not members:
            raise AssertionError('Source ZIP is empty')
        names=[member.filename for member in members]
        for item in members:
            parts=Path(item.filename).parts
            if item.filename.startswith('/') or '..' in parts:
                raise ValueError('Unsafe source ZIP member path')
            # Reject symlinks; source bundles must restore as regular
            # files/directories and must not escape their extraction root.
            if stat.S_IFMT(item.external_attr>>16)==stat.S_IFLNK:
                raise ValueError('Symlink stored in source ZIP')
        for suffix in required_members:
            if not any(x.endswith(suffix) for x in names):
                raise AssertionError('Missing source bundle entry: '+suffix)
        result={
            'state':'POSTFLIGHT_INTEGRITY_PASS',
            'movie_sha256':expected,
            'movie_bytes':movie.stat().st_size,
            'source_zip_sha256':digest(bundle),
            'source_zip_bytes':bundle.stat().st_size,
            'source_zip_crc':'PASS',
            'archive_entries':len(members),
            'required_members_verified':list(required_members),
            'limit':'This integrity check does not assess acting, voice taste, or grant publication permission'
        }
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--movie',type=Path,required=True)
    parser.add_argument('--bundle',type=Path,required=True)
    parser.add_argument('--qa',type=Path,required=True)
    parser.add_argument('--require-member',action='append',default=[])
    args=parser.parse_args()
    print('POSTFLIGHT_VERIFY='+json.dumps(verify(
        args.movie,args.bundle,args.qa,tuple(args.require_member))))


if __name__=='__main__':
    main()
