"""Tests for WGConfigCheck.

Run: python3 -m unittest discover -s build-system/Make/tests -v
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, '..', '..', 'WGConfigCheck.py')

TELEGRAM = {
    'api_id': '8',
    'api_hash': '7245de8e747a0d6fbe11f7cc14fcc0bb',
    'bundle_id': 'ph.telegra.Telegraph',
}
OWN = {
    'api_id': '12345',
    'api_hash': '0123456789abcdef0123456789abcdef',
    'bundle_id': 'com.example.customgram',
}


class WGConfigCheckTests(unittest.TestCase):
    def run_check(self, config, *args):
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as file:
            json.dump(config, file)
            path = file.name
        try:
            return subprocess.run(
                [sys.executable, os.path.abspath(CHECK), path] + list(args),
                capture_output=True,
                text=True,
            )
        finally:
            os.unlink(path)

    def test_simulator_accepts_telegram_values_with_a_warning(self):
        result = self.run_check(TELEGRAM)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('WARNING', result.stderr)

    def test_device_rejects_telegram_api_id(self):
        result = self.run_check(dict(TELEGRAM, bundle_id='com.example.customgram'), '--device')
        self.assertEqual(result.returncode, 1)
        self.assertIn("Telegram's own api_id", result.stderr)

    def test_device_rejects_telegram_api_hash_even_with_another_id(self):
        config = dict(OWN, api_hash=TELEGRAM['api_hash'])
        result = self.run_check(config, '--device')
        self.assertEqual(result.returncode, 1)
        self.assertIn("Telegram's own api_id", result.stderr)

    def test_device_rejects_telegram_bundle_id(self):
        config = dict(OWN, bundle_id=TELEGRAM['bundle_id'])
        result = self.run_check(config, '--device')
        self.assertEqual(result.returncode, 1)
        self.assertIn("bundle_id", result.stderr)

    def test_device_accepts_own_identity(self):
        result = self.run_check(OWN, '--device')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unreadable_file_stops(self):
        result = subprocess.run(
            [sys.executable, os.path.abspath(CHECK), os.path.join(HERE, 'does-not-exist.json')],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn('cannot read', result.stderr)


if __name__ == '__main__':
    unittest.main()
