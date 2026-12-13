"""Exercise the packaging wrappers with synthetic ZIP/plist fixtures, never signing."""
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile
import unittest
import zipfile


BUILD = Path(__file__).resolve().parents[2]
PLIST = 'Payload/CustomGram.app/Info.plist'


class CustomGramIPATests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        system = self.root / 'build-system'
        (system / 'Make').mkdir(parents=True)
        for script in ('WGBuildRelease.sh', 'WGBuildResign.sh', 'CustomGramIPA.py'):
            shutil.copyfile(BUILD / script, system / script)
        for signing in ('wraithgram-codesigning', 'WGResignCodesigning'):
            for folder in ('certs', 'profiles'):
                (system / signing / folder).mkdir(parents=True)
        for stub in ('WGConfigCheck.py', 'WGSimProfiles.py', 'WGBuild.sh'):
            (system / stub).touch()
        (system / 'wraithgram-configuration.json').write_text(json.dumps({'bundle_id': 'test.app'}))
        (self.root / 'versions.json').write_text(json.dumps({'app': '42.3'}))
        (system / 'Make/Make.py').write_text("""
from pathlib import Path
import shutil, sys
out = Path(sys.argv[sys.argv.index('--outputBuildArtifactsPath') + 1])
if Path('fixture.zip').exists():
    shutil.copyfile('fixture.zip', out / 'Telegram.ipa')
    (out / 'Telegram.DSYMs.zip').write_bytes(b'test symbols')
""")
        self.output = self.root / 'build-output/ipa'
        self.output.mkdir(parents=True)
        self.release = self.output / 'CustomGram.ipa'
        self.release.write_bytes(b'previous release')

    def build(self, mode='Release'):
        env = {k: v for k, v in os.environ.items() if not k.startswith('WG_')}
        env.update(WG_BUILD_LOG='test.log', WG_BAZEL_CACHE='')
        return subprocess.run(['bash', f'build-system/WGBuild{mode}.sh', '17'],
                              cwd=self.root, env=env, capture_output=True, encoding='utf8')

    def test_no_new_output_does_not_publish_stale_ipa(self):
        stale = self.output / 'Telegram.ipa'
        stale.write_bytes(b'previous build')
        result = self.build()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn('BUILD OK', result.stdout)
        self.assertEqual(stale.read_bytes(), b'previous build')
        self.assertEqual(self.release.read_bytes(), b'previous release')
    def fixture(self, fmt=plistlib.FMT_BINARY, **changes):
        info = dict(CFBundleName='CustomGram', CFBundleDisplayName='CustomGram',
                    CFBundleShortVersionString='42.3', CFBundleVersion='17')
        info.update(changes)
        path = self.root / 'fixture.zip'
        with zipfile.ZipFile(path, 'w') as archive:
            archive.writestr(PLIST, plistlib.dumps(info, fmt=fmt))
            archive.writestr('Payload/CustomGram.app/Watch/Test.app/Info.plist', b'unrelated')
        return path

    def test_release(self):
        fixture = self.fixture()
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.release.read_bytes(), fixture.read_bytes())
        self.assertTrue((self.output / 'Telegram.DSYMs.zip').is_file())
        self.assertFalse(list(self.output.glob('.build.*')))

    def test_wrong_metadata(self):
        for field in ('CFBundleDisplayName', 'CFBundleName', 'CFBundleShortVersionString', 'CFBundleVersion'):
            with self.subTest(field=field):
                self.fixture(**{field: 'wrong'})
                result = self.build()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(field, result.stderr)
                self.assertNotIn('BUILD OK', result.stdout)
                self.assertEqual(self.release.read_bytes(), b'previous release')

    def test_resign_keeps_release(self):
        fixture = self.fixture(plistlib.FMT_XML)
        result = self.build('Resign')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.output / 'CustomGram-for-resign.ipa').read_bytes(), fixture.read_bytes())
        self.assertEqual(self.release.read_bytes(), b'previous release')

    def test_resign_publish_failure(self):
        self.fixture()
        (self.output / 'CustomGram-for-resign.ipa').mkdir()
        result = self.build('Resign')
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('BUILD OK', result.stdout)
        self.assertNotIn('IPA for re-signing:', result.stdout)
        self.assertEqual(self.release.read_bytes(), b'previous release')
    def test_bad_zip_and_ambiguous_plist(self):
        path = self.root / 'fixture.zip'
        path.write_bytes(b'not a zip')
        for case in ('invalid zip', 'multiple apps', 'invalid plist'):
            with self.subTest(case=case):
                if case == 'multiple apps':
                    with zipfile.ZipFile(self.fixture(), 'a') as archive:
                        archive.writestr('Payload/Other.app/Info.plist', archive.read(PLIST))
                elif case == 'invalid plist':
                    with zipfile.ZipFile(path, 'w') as archive:
                        archive.writestr(PLIST, b'invalid')
                result = self.build()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('IPA publication failed', result.stderr)
                self.assertEqual(self.release.read_bytes(), b'previous release')
