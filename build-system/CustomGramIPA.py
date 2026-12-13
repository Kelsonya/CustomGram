"""Validate the main app in a staged Make.py IPA before atomic publication."""
import argparse
import json
from pathlib import Path
import plistlib
import re
import sys
from xml.parsers.expat import ExpatError
import zipfile
import zlib


def validate(source, build_number):
    version = json.loads(Path('versions.json').read_text(encoding='utf8'))['app']
    expected = {
        'CFBundleName': 'CustomGram',
        'CFBundleDisplayName': 'CustomGram',
        'CFBundleShortVersionString': version,
        'CFBundleVersion': build_number,
    }
    with zipfile.ZipFile(source) as archive:
        plists = [name for name in archive.namelist()
                  if re.fullmatch(r'Payload/[^/]+\.app/Info\.plist', name)]
        if len(plists) != 1:
            raise ValueError(f'Expected one main app Info.plist, found {len(plists)}')
        info = plistlib.loads(archive.read(plists[0]))
        if not isinstance(info, dict):
            raise ValueError('Main app Info.plist is not a dictionary')
        for key, value in expected.items():
            if not value or info.get(key) != value:
                raise ValueError(f'{key}: expected {value!r}, got {info.get(key)!r}')
        damaged = archive.testzip()
        if damaged is not None:
            raise ValueError(f'Corrupt archive member: {damaged}')


def publish(stage, destination, build_number):
    source = stage / 'Telegram.ipa'
    if source.is_symlink() or not source.is_file():
        raise ValueError(f'Missing or invalid staged IPA: {source}')
    validate(source, build_number)
    symbols = stage / 'Telegram.DSYMs.zip'
    if symbols.is_file():
        symbols.replace(destination.parent / symbols.name)
    # The stage is inside the output directory, so replace is atomic.
    source.replace(destination)
    if not destination.is_file():
        raise ValueError(f'Missing published IPA: {destination}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('build_number')
    args = parser.parse_args()
    try:
        publish(args.stage, args.destination, args.build_number)
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, ExpatError,
            plistlib.InvalidFileException, zipfile.BadZipFile, zlib.error) as error:
        sys.exit(f'IPA publication failed: {error}')
