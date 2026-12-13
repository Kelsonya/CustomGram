import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]


class CustomGramBrandTests(unittest.TestCase):
    def test_bundle_and_icon(self):
        build = (ROOT / 'Telegram/BUILD').read_text('utf8')
        self.assertTrue('bundle_name = "CustomGram"' in build)
        self.assertTrue('primary_app_icon = "CustomGram"' in build)
        self.assertFalse('<string>Wraithgram</string>' in build)
        icon = ROOT / 'Telegram/Telegram-iOS/CustomGram.icon'
        for group in json.loads((icon / 'icon.json').read_text('utf8'))['groups']:
            for layer in group['layers']:
                self.assertTrue((icon / 'Assets' / layer['image-name']).is_file())

    def test_settings(self):
        for lang in ('en', 'ru', 'uk', 'ar'):
            menu = json.loads((ROOT / 'Wraithgram/Strings' / lang / 'menu.json').read_text('utf8'))
            self.assertEqual(menu['menu.title'], 'CustomGram')
            self.assertIn('Kelsonya', menu['menu.root.footer'])

    def test_artifact(self):
        for path in ('build-system/WGBuildResign.sh', '.github/workflows/build.yml'):
            self.assertTrue('build-output/ipa/CustomGram-for-resign.ipa' in (ROOT / path).read_text('utf8'))

    def test_no_upstream_tracking_or_promotions(self):
        app = (ROOT / 'submodules/TelegramUI/Sources/AppDelegate.swift').read_text('utf8')
        settings = (ROOT / 'submodules/SettingsUI/Sources/GhostBase/GhostBaseSettingsController.swift').read_text('utf8')
        for marker in ('jerkgram-telemetry', 'JerkgramTelemetry', 'telemetryToggle', 'JerkgramApp"', 'JerkgramCommunity'):
            self.assertFalse(marker in app + settings, marker)
